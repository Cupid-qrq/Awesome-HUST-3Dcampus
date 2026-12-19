"""True orthographic references of each exported GLB with source textures.
Runs entirely on the CPU. Uses the GLBs inside models/HUST-Library.zip.
A single projection matrix applies to all points of a view, including the ruler.
"""
import numpy as np, cv2,json, zipfile,struct, math,os,sys,ctypes as C,subprocess,shutil,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/'viewer/orthos'
MEDIA.mkdir(exist_ok=True,parents=True)
SRC=ROOT/'pipeline/ortho.cpp'
LIB=ROOT/'.work'/('ortho.dll' if os.name=='nt' else 'ortho.so')
LIB.parent.mkdir(exist_ok=True)
if not LIB.exists() or LIB.stat().st_mtime<SRC.stat().st_mtime:
    subprocess.run(['g++','-O3','-std=c++17','-shared',*(['-static']if os.name=='nt'else['-fPIC']),'-o',str(LIB),str(SRC)],check=True,cwd=ROOT)
lib=C.CDLL(str(LIB));P=C.c_void_p;I=C.c_int;F=C.c_float
lib.draw.argtypes=[P,P,I,P,I,I,F,P,P,I,I,P,I,F];lib.draw.restype=None
lib.lines.argtypes=[P,P,I,I,F];lib.lines.restype=None
cv2.setNumThreads(1)
def ptr(a):return a.ctypes.data if a is not None else None
default=np.full((1,1,4),255,'uint8')
@lru_cache(maxsize=64)
def texture(b):
    im=cv2.imdecode(np.frombuffer(b,'u1'),cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA if im.shape[2]==4 else cv2.COLOR_BGR2RGBA)
def basis(azimuth,el):
    a=math.radians(azimuth);e=math.radians(el)
    sa,ca,se,ce=math.sin(a),math.cos(a),math.sin(e),math.cos(e)
    return np.array([[ca,-0.,-sa],[se*sa,-ce,se*ca],[ce*sa,se,ce*ca]],np.float32).T.copy()
def read_glb(buf):
    n=struct.unpack_from('<I',buf,12)[0]
    d=json.loads(buf[20:20+n])
    data=memoryview(buf)[28+n:]
    def area(i):
        q=d['bufferViews'][i];s=q.get('byteOffset',0)
        return data[s:s+q['byteLength']]
    def acc(k):
        a=d['accessors'][k]
        return np.frombuffer(area(a['bufferView']),dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    out=[]
    for g in d['meshes'][0]['primitives']:
        m=d['materials'][g['material']]
        mat=m['pbrMetallicRoughness'];attr=g['attributes']
        pos=acc(attr['POSITION']);norm=acc(attr['NORMAL'])
        col=acc(attr['COLOR_0'])[:,:3].astype(np.float32)/255
        col*=np.array(mat.get('baseColorFactor',[1,1,1,1])[:3],dtype=np.float32)
        if 'baseColorTexture'in mat:
            ix=mat['baseColorTexture']['index']
            img=d['images'][d['textures'][ix]['source']]
            tex=texture(area(img['bufferView']).tobytes())
            uv=acc(attr['TEXCOORD_0'])
        else:tex=default;uv=np.zeros((len(pos),2),'f4')
        cut=m.get('alphaCutoff',.5)*255 if m.get('alphaMode')=='MASK'else 0
        tris=acc(g['indices']).astype('uint32').ravel()
        assert len(tris)%3==0 and max(tris)<len(pos) and np.isfinite(pos).all()
        out.append((pos,norm,col,uv,tex,cut,tris))
    return out
def bounds(p):
    return p.min(axis=0),p.max(axis=0)
L=basis(-36,49)
light=L[:,2]
def illuminate(parts,points):
    div=1792
    depth=np.full((div,div),-1e8,'f4')
    lo,hi=bounds(points@L)
    scale=(div-10)/max(hi[:2]-lo[:2])
    raster=[]
    for pos,norm,col,uv,tex,cut,tris in parts:
        a=np.empty((len(pos),14),'f4')
        q=pos@L;q[:,:2]=(q[:,:2]-lo[:2])*scale+5
        a[:,:3]=a[:,9:12]=q;a[:,3]=pos[:,1]
        a[:,4:7]=col;a[:,7:9]=uv
        a[:,12]=np.maximum(0,norm@light);a[:,13]=.864+.173*norm[:,1]
        lib.draw(ptr(a),ptr(tris),tris.size,ptr(tex),tex.shape[1],tex.shape[0],cut,ptr(depth),None,div,div,None,0,0.)
        raster.append((a,pos,tris,tex,cut))
    return depth,div,1.17/scale,raster
def render(key,suffix,points,prep,az,el,bw,bh,aa=2):
    shadow,div,bias,raster=prep
    transform=basis(az,el)
    lo,hi=bounds(points@transform)
    span=hi[:2]-lo[:2]
    assert min(span)>.01
    scale=min((bw-8)/span[0],(bh-8)/span[1])
    w,h=map(int,np.ceil(span*scale)+8)
    shift=(np.array([w,h])-span*scale)*.5
    depth=np.full((aa*h,aa*w),-1e8,'f4')
    color=np.full((aa*h,aa*w,3),255,'uint8')
    for a,pos,tris,tex,cut in raster:
        q=pos@transform
        q[:,:2]=((q[:,:2]-lo[:2])*scale+shift)*aa-.5
        a[:,:3]=q
        lib.draw(ptr(a),ptr(tris),tris.size,ptr(tex),tex.shape[1],tex.shape[0],cut,ptr(depth),ptr(color),
                 w*aa,h*aa,ptr(shadow),div,bias)
    lib.lines(ptr(depth),ptr(color),w*aa,h*aa,scale*aa)
    img=cv2.resize(color,(w,h),interpolation=cv2.INTER_AREA)
    im=cv2.cvtColor(img,cv2.COLOR_RGB2BGR)
    assert cv2.mean(im)[0]<254.7,(key,suffix)
    cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,94,cv2.IMWRITE_JPEG_OPTIMIZE,1])[1].tofile(MEDIA/f'{key}-{suffix}.jpg')
    if suffix=='a':
        r=min(358/w,243/h)
        sm=cv2.resize(im,(round(w*r),round(h*r)),interpolation=cv2.INTER_AREA)
        cv2.imencode('.jpg',sm,[cv2.IMWRITE_JPEG_QUALITY,91,cv2.IMWRITE_JPEG_OPTIMIZE,1])[1].tofile(MEDIA/f'{key}.jpg')
    # Rectangle's world width and height including neutral border, and the
    # offset from its bottom to Y=0 for drawing a shared elevation datum.
    return [round(float(x),5) for x in (w/scale,h/scale,(h-shift[1])/scale+lo[1])]
def draw(name):
    k=name.split('/')[-1].split('_')[0]
    d=items[k]
    parts=read_glb(z.read(name))
    pt=np.vstack([p[0]for p in parts]);pt[:,1]=np.maximum(pt[:,1],0.)
    box=pt.max(axis=0)-pt.min(axis=0)
    prep=illuminate(parts,pt)
    row={s:d.get(s,'')for s in ('id','title','zone','group','py','alias','levels','height','evidence','geometry','area','custom','x','y')}
    row.update(known=bool(d.get('name')),size=[round(float(t),3)for t in (box[0],box[2],pt[:,1].max())],tris=sum(p[-1].size//3 for p in parts))
    row['a']=render(k,'a',pt,prep,29,29,1016,739)
    for key,az in (('s',0),('e',90),('n',180),('w',-90)):
        row[key]=render(k,key,pt,prep,az,0,1360,740)
    row['p']=render(k,'p',pt,prep,0,90,1000,890)
    return row
if __name__=='__main__':
    begin=time.monotonic()
    d=json.loads((ROOT/'viewer/data/catalog.json').read_text(encoding='utf8'))
    items={p['id']:p for p in d['places']}
    priority={a['feature']:i for i,a in enumerate(d['poses']) if a.get('feature')}
    def sort_order(name):
        k=name.split('/')[-1].split('_')[0];p=items[k]
        return (priority.get(k,1000),not bool(p.get('custom')),not bool(p.get('name')),p['zone'],p['x'])
    rows=[]
    cache=ROOT/'.work/ortho-rows'
    cache.mkdir(exist_ok=True)
    def task(name):
        k=name.split('/')[-1].split('_')[0];path=cache/(k+'.json')
        if path.exists() and path.stat().st_mtime>max(newest,SRC.stat().st_mtime,Path(__file__).stat().st_mtime):
            if all((MEDIA/(k+ext+'.jpg')).exists()for ext in ('','-a','-s','-e','-n','-w','-p')):
                return json.loads(path.read_text(encoding='utf8'))
        row=draw(name)
        path.write_text(json.dumps(row,ensure_ascii=False),encoding='utf8')
        return row
    newest=max((ROOT/'models/HUST-Library.zip').stat().st_mtime,(ROOT/'viewer/data/catalog.json').stat().st_mtime)
    with zipfile.ZipFile(ROOT/'models/HUST-Library.zip')as z:
        paths=sorted([s for s in z.namelist()if s.endswith('.glb')],key=sort_order)
        if len(sys.argv)>1:paths=paths[:int(sys.argv[1])]
        with ThreadPoolExecutor(max_workers=4)as pool:
            for i,p in enumerate(pool.map(task,paths),1):
                rows.append(p)
                if i%20==0 or i==len(paths) or i==1:print(i,round(time.monotonic()-begin,2),p['title'],p['id'],flush=True)
    if len(sys.argv)==1:
        assert len(rows)==len(set(a['id']for a in rows))==638 and sum(a['tris']for a in rows)==1009136
        (ROOT/'viewer/ortho-data.js').write_text('window.BUILDINGS='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    print('Finished in',round(time.monotonic()-begin,2),'s',flush=True)
