"""Vector inscriptions in the architectural model; campus-name curves are
read from the original, unmodified hustvisual archive distributed on CTAN.
The school's identity is used on building signage only.
"""
from mesh import *
from inventory import seed
import zipfile, re, cv2
from PIL import ImageFont,ImageDraw,Image
from shapely.affinity import translate,scale
from shapely.ops import unary_union
from shapely import make_valid

FONTS={'kai':'simkai.ttf','song':'simsun.ttc','hei':'msyhbd.ttc','sans':'arialbd.ttf','serif':'timesbd.ttf','light':'msyh.ttc'}

@lru_cache(None)
def font(key,size):
    return ImageFont.truetype('C:/Windows/Fonts/'+FONTS[key],size)
def norm(g):
    x0,y0,x1,y1=g.bounds
    return scale(translate(g,-(x0+x1)/2,-(y0+y1)/2),1/(x1-x0),1/(y1-y0),origin=(0,0))
def ringspoly(rings):
    gs=[]
    for ring in rings:
        if len(ring)<3:continue
        p=Polygon(ring)
        if not p.is_valid:p=p.buffer(0)
        if p.area>1.e-10:gs.append(p)
    if not gs:return Polygon()
    result=Polygon()
    for p in sorted(gs,key=lambda f:-f.area):
        result=result.symmetric_difference(p)
    return result

@lru_cache(None)
def identity(mode='name'):
    if mode=='mark':
        return norm(unary_union([p for p in parts(identity('seal').intersection(box(-.235,-.101,.229,.22))) if p.area>.0015]))
    text=zipfile.ZipFile(SRC/'refs/hustvisual.zip').read('hustvisual/hustvisual-vi.dtx').decode('utf-8')
    tag={'name':'horizontal-name-zh','mark':'emblem','seal':'emblem'}[mode]
    text=text.split('%<*'+tag+'>')[1].split('%</'+tag+'>')[0]
    groups=[]
    for part in text.split('\\path[')[1:]:
        head,body=part.split(']',1)
        if mode=='seal' and 'arg_ii_tl' in head:continue
        a,b,c,d,x0,y0=map(float,re.findall(r'[-+]?\d+(?:\.\d+)?',head.split('cm=')[1])[:6])
        q=body.split(';',1)[0].strip()
        rings=[];path=[]
        for line in q.splitlines():
            ps=[(float(x)*a+float(y)*c+x0,float(x)*b+float(y)*d+y0) for x,y in re.findall(r'\(\s*([-\d.]+),\s*([-\d.]+)\s*\)',line)]
            if not ps:continue
            if 'controls' in line:
                p0=path[-1];p1,p2,p3=ps[:3]
                for t in np.linspace(.0625,1,16) if len(q)<2500 else (.2,.4,.6,.8,1.):
                    u=1-t
                    path.append(tuple(u**3*p0[i]+3*t*u*u*p1[i]+3*t*t*u*p2[i]+t**3*p3[i] for i in [0,1]))
                ps=ps[3:]
            elif '--' in line:
                path.append(ps[0]);ps=ps[1:]
            for pt in ps:
                if path:rings.append(path)
                path=[pt]
        if path:rings.append(path)
        groups.append(ringspoly(rings))
    return norm(unary_union(groups)).simplify(.00038,preserve_topology=True)

def mono(text,key='hei',gap=0,vert=False,size=185):
    face=font(key,size)
    h=size+round(size*.28);w=round(max(size,face.getlength(text)+size*(len(text)+1)*gap)+size*.6)
    img=Image.new('L',(h if vert else w,h*len(text) if vert else h),0)
    draw=ImageDraw.Draw(img)
    if vert:
        for i,ch in enumerate(text):draw.text((h/2,h*(i+.5)),ch,fill=255,font=face,anchor='mm')
    elif not gap:draw.text((w*.5,h*.49),text,fill=255,font=face,anchor='mm')
    else:
        offset=size*.25
        for ch in text:
            draw.text((offset,h*.49),ch,fill=255,font=face,anchor='lm')
            offset+=face.getlength(ch)+size*gap
    return np.asarray(img)

@lru_cache(maxsize=144)
def strokes(text,key,gap,vert):
    if text=='@name':return identity()
    if text=='@mark':return identity('mark')
    if text=='@seal':return identity('seal')
    a=mono(text,key,gap,vert,256)
    shape=cv2.findContours(a.copy(),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0]
    paths=[]
    for c in shape:
        p=cv2.approxPolyDP(c,1.15,True)[:,0].astype(float)
        if len(p)>=3:paths.append(p*[1,-1])
    return norm(ringspoly(paths))
def lettering(m,f,text,x,y,z,width,height,col='e8ca82',depth=.045,key='kai',gap=.12,vert=False,mat='Signs',solid=True):
    if not text:return
    if not solid:
        # Alpha masks for very small writing. Avoid loading system fonts at runtime.
        tex='Sign_'+str(seed(str((text,key,gap,vert))))
        if not (TEX/(tex+'.png')).is_file():
            mask=mono(text,key,gap,vert,136)
            yy,xx=np.where(mask>10)
            if not len(xx):return
            mask=mask[max(0,yy.min()-3):yy.max()+4,max(0,xx.min()-3):xx.max()+4]
            if max(mask.shape)>2048:
                mask=cv2.resize(mask,None,fx=2048/max(mask.shape),fy=2048/max(mask.shape),interpolation=cv2.INTER_AREA)
            img=np.empty((*mask.shape,4),dtype='uint8');img[:,:,:3]=255;img[:,:,3]=mask
            Image.fromarray(img).save(TEX/(tex+'.png'))
        f.plane(m,x,y-depth,z,width,height,col,tex)
        return
    glyph=strokes(text,key,gap,vert)
    col2=tint(col,.69)
    for p in parts(orient_polygons(glyph)):
        pts,idx=triangulate(p)
        if not len(idx):continue
        q=np.array([f.p(x+u*width,y-depth,z+v*height) for u,v in pts])
        m.raw(q,f.vector(0,-1,0),(0,0),col,idx,mat)
        if depth>.0001:
            for ring in [p.exterior,*p.interiors]:
                pts=[f.p(x+u*width,y-depth,z+v*height) for u,v in ring.coords]
                off=f.vector(0,depth,0)
                for a,b in zip(pts,pts[1:]):
                    m.quad(add(a,off),add(b,off),b,a,col2,mat)
