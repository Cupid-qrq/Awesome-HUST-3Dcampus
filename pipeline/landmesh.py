"""Draped landscape, clipped relief, shoreline and section edge geometry."""
from landscape import *
import time, gc

def normals(grid):
    dn,de=np.gradient(grid,STEP)
    n=np.dstack((-de,-dn,np.ones_like(dn)))
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    return n.astype('f')
def texture(hard,region,key,ao,scale=2):
    # 2 samples per metre on the land, additional high-frequency grain is tiled by the viewer.
    x0,y0,x1,y1=region.bounds
    seedvalue=seed(key)
    random=np.random.default_rng(seedvalue)
    pad=4.
    x0-=pad;x1+=pad;y0-=pad;y1+=pad
    step=1./scale
    res=(round((y1-y0)*scale),round((x1-x0)*scale))
    gx,gy=region_grid(x0,x1,y0,y1,2.)
    base=hard.g.field(hard.g.ndvi,gx,gy)
    canopy=hard.g.field(hard.g.chm,gx,gy)
    w=smoothstep(.18,.84,base)
    green=np.zeros((*gx.shape,3),dtype='f')
    # Mottled grass, mulch and bare soil in the shadows of high canopy.
    for j,(soil,turf) in enumerate(zip([162,149,108],[87,122,62])):
        green[:,:,j]=soil+(turf-soil)*w
    k=soft_noise(w.shape,16,random)*.045+soft_noise(w.shape,3,random)*.038
    green*=np.maximum(.56,.99+k-.17*smoothstep(3,18,canopy))[:,:,None]
    tmp=cv2.resize(green.astype('uint8'),res[::-1],interpolation=cv2.INTER_CUBIC)
    code=np.zeros(res,dtype='uint8')
    loc=np.array([x0,y1]);unit=np.array([step,-step])
    paint={'grass':0,'wood':0,'lawn':1,'construction':2,'plaza':3,'apron':4,'road':5,'parking':5,'trail':6,'sidewalk':6,
           'sports':7,'water':8,'bank':1,'context':9,'residential':10,'footing':11}
    for ob in hard.nearby(region):
        if ob.kind in ('wood','grass','residential'):continue
        if ob.kind!='context':
            stamp(tmp,ob.g,loc,unit,ob.color,ob.width)
        stamp(code,ob.g,loc,unit,paint[ob.kind],ob.width)
    bg=(code==9)
    tmp[bg]=np.uint8(tmp[bg].astype('f')*.36+np.array([155,155,133])*.64)
    # Damp patches, aggregate and joints. Randomness is keyed per chunk.
    noise=(soft_noise(res,29*scale,random)*.036+soft_noise(res,5*scale,random)*.037+
           soft_noise(res,1.25*scale,random)*.038+random.standard_normal(res,dtype='f')*.05)
    noise*=np.where((code==0)|(code==1),1.15,.63).astype('f')
    pavement=(code==3)|(code==4)|(code==6)
    iy,ix=np.ogrid[0:res[0],0:res[1]]
    x=ix.astype('f')*step+x0;y=y1-iy.astype('f')*step
    joints=(np.abs((x*.995-y*.099)%3.0-1.5)<.14)|(np.abs((x*.099+y*.995)%3.0-1.5)<.14)
    noise[pavement&joints]-=.064
    # Centre, edge and turning markings are drawn as separate draped meshes.
    # Soft occlusion near curbs and walls.
    kern=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    vehicle=(code==5).astype('uint8')
    border=cv2.morphologyEx(vehicle,cv2.MORPH_GRADIENT,kern)
    noise-=.16*cv2.GaussianBlur(border.astype('f'),(0,0),1.5)
    AO=np.ones(res,'f')
    # Sample the shared metre map directly at pixel centres to avoid seams.
    xs=np.broadcast_to((x-X0+.25).astype('f'),res);ys=np.broadcast_to((Y1-y+.25).astype('f'),res)
    AO=cv2.remap(ao,xs,ys,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    factor=((1+noise)*AO).clip(.36,1.26)
    # Subtle edge variation based on the red-edge vegetation index.
    tmp=np.clip(tmp*factor[:,:,None],0,255).astype('uint8')
    Image.fromarray(tmp).save(TEX/(key+'.jpg'),quality=90,subsampling=0,optimize=False)
    return lambda xy: np.column_stack(((xy[:,0]-x0)/(x1-x0),(y1-xy[:,1])/(y1-y0)))

def piece(g,normals,hard,bounds,ao,key,scale):
    """Exact polygon clip for cells which cross the edge. Shared metric grid elsewhere."""
    x0,y0,x1,y1=bounds
    j0=(x0-X0)//STEP;i0=(y0-Y0)//STEP
    j1=(x1-X0)//STEP;i1=(y1-Y0)//STEP
    region=box(*bounds)
    if not region.intersects(g.c.land):return None
    uv=texture(hard,region,key,ao,scale=scale)
    m=Mesh(key,layer='terrain')
    xs=g.x[i0:i1+1,j0:j1+1]
    ys=g.y[i0:i1+1,j0:j1+1]
    ns=normals[i0:i1+1,j0:j1+1]
    zs=g.h[i0:i1+1,j0:j1+1]
    nw=xs.shape[1]
    inside=shapely.contains_xy(g.c.land,xs,ys)
    cnt=inside[:-1,:-1].astype(np.uint8)+inside[1:,:-1]+inside[:-1,1:]+inside[1:,1:]
    border=geometry_mask(g.c.land.boundary,x0+2,y0+2,STEP,nw-1,xs.shape[0]-1,stroke=6)
    whole=(cnt==4)&(border==0)
    a,b=np.nonzero(whole)
    vi=(a*nw+b).astype('uint32')
    idx=np.concatenate((np.column_stack((vi,vi+1,vi+nw)),np.column_stack((vi+1,vi+nw+1,vi+nw))),axis=0)
    if len(idx)>0:
        select,fill=np.unique(idx.ravel(),return_inverse=True)
        xyz=np.column_stack([ar.ravel()[select] for ar in (xs,ys,zs)])
        m.raw(xyz,ns.reshape(-1,3)[select],uv(xyz[:,:2]),WHITE,fill.reshape(-1,3),key)
    rows,cols=np.nonzero(((cnt>0)&(cnt<4))|(border>0))
    x=xs[rows,cols];y=ys[rows,cols]
    cells=shapely.box(x,y,x+STEP,y+STEP)
    # A local cut reduces the size of each intersection.
    local=g.c.land.intersection(region.buffer(1.0))
    clipped=shapely.intersection(cells,local)
    dst=[];idx=[];k=0
    for cell in clipped:
        for p in parts(cell):
            if p.area<.0001:continue
            pts,faces=triangulate(p)
            if not len(faces):continue
            dst.append(pts);idx.append(k+faces);k+=len(pts)
    if dst:
        xy=np.concatenate(dst);x,y=xy.T
        z=g.sample(x,y)
        ns=np.column_stack([g.field(normals[:,:,i],x,y) for i in range(3)])
        ns/=np.linalg.norm(ns,axis=1,keepdims=True)
        m.raw(np.column_stack((xy,z)),ns,uv(xy),WHITE,np.concatenate(idx),key)
    return m

def baseplate(g):
    """Closed perimeter with a recessed foot, fine brass reveal and layered cut."""
    c=g.c;m=Mesh('Campus · terrain section',layer='base')
    s=shapely.segmentize(orient_polygons(c.land),2.0)
    coords=np.array(s.exterior.coords)
    zs=g.sample(coords[:,0],coords[:,1])
    # Split at regular height intervals to resemble a cut through earth.
    for i,(p,q) in enumerate(zip(coords,coords[1:])):
        a,b=zs[i]+.05,zs[i+1]+.05
        l=math.dist(p,q)
        if l<.001:continue
        for z,zz,k,kk in [(0,2.0,'2b3336','303f42'),(2,2.6,'ae884c','d9b971'),(2.6,9.5,'485255','596464'),(9.5,10.1,'968875','a69882'),(10.1,13.7,'6b6a5d','817e6d')]:
            m.quad((*p,z),(*q,z),(*q,zz),(*p,zz),k,'Plinth',cols=(k,k,kk,kk))
        m.quad((*p,13.7),(*q,13.7),(*q,b-.8),(*p,a-.8),'84765e','Earth',
              uv=((i*.33,0),((i+1)*.33,0),((i+1)*.33,-(b-14.5)/8),(i*.33,-(a-14.5)/8)),cols=('746b56','746b56','92815f','92815f'))
        m.quad((*p,a-.8),(*q,b-.8),(*q,b),(*p,a),'727f55','Plinth')
    m.flat(c.land,0,'2b3336','Plinth',down=True)
    return m
def watermesh(g):
    gl=BinaryGLTF('Lakes and streams')
    for f in g.c.water:
        k=f.id;p=f.g
        h=g.waters[k]
        name=f.name or ('湖溪河' if k=='w944515200' else '水面')
        m=Mesh(name+' '+k,layer='water',feature=k,level=h)
        color={'r20203998':'4d8589','w944515200':'48716c','r13705236':'49827b','w102161269':'516f50',
               'w1013088576':'526e55','w103495730':'427870','r13709657':'47786c'}.get(k,'55807a')
        m.flat(p,h,color,WATER,8)
        # Shallow inset shelf; only the outer band is light at the surface.
        band=p.difference(p.buffer(-1.35,quad_segs=3))
        m.flat(band,h+.017,blend(color,'c1bc92',.21),WATER,6)
        m.walls(p,h-2.25,h,tint(color,.74),WATER)
        bank=p.buffer(.63,quad_segs=2,join_style=2,mitre_limit=1.5).difference(p)
        if p.area<100000:
            m.extrude(bank,h-.76,h+.22,'928c75',DEF,capcol='b6ae91',base=False)
        else:
            m.extrude(bank,h-.82,h+.085,'8f8c63',DEF,capcol='9f9969',base=False)
        gl.mesh(m)
    gl.write(OUT/'water.glb')

def build(g):
    print('Drawing terrain',flush=True)
    hard=Hardscape(g);ao=hard.maps()
    ns=normals(g.h)
    js=BinaryGLTF('Yujiashan · metric terrain')
    for iy,(i0,i1) in enumerate(((0,235),(235,470),(470,NY-1))):
        for ix in range(4):
            j0=ix*236;j1=j0+236
            b=X0+j0*STEP,Y0+i0*STEP,X0+j1*STEP,Y0+i1*STEP
            m=piece(g,ns,hard,b,ao,'Land_'+str(iy)+str(ix),2 if iy<2 else 1)
            if m:
                js.mesh(m)
                print(m.name,m.tris,flush=True)
            del m;gc.collect()
    js.mesh(baseplate(g))
    js.write(OUT/'terrain.glb')
    watermesh(g)
if __name__=='__main__':build(ground())
