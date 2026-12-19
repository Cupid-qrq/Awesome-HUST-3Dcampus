"""Exact subdivision of hardscape against the same piecewise-linear terrain as
the display meshes. All height offsets are metres, never a vertical exaggeration.
"""
from landscape import *
import time

def elevations(g,xy):
    """Vectorized twin of Ground.z(), retaining the mesh diagonal."""
    j,i=(np.asarray(xy)-np.array([X0,Y0])).T/STEP
    u=np.clip(np.int32(j),0,NX-2);v=np.clip(np.int32(i),0,NY-2)
    a=j-u;b=i-v
    h=g.h
    return np.where(a+b<1,h[v,u]*(1-a-b)+h[v,u+1]*a+h[v+1,u]*b,
                    h[v+1,u+1]*(a+b-1)+h[v,u+1]*(1-b)+h[v+1,u]*(1-a))

def normals(g,xy):
    if not hasattr(g,'surface_grad'):
        g.surface_grad=np.gradient(gaussian_filter(g.h,.46),STEP,STEP)
    dy,dx=g.surface_grad
    ns=np.column_stack([-g.field(dx,*xy.T),-g.field(dy,*xy.T),np.ones(len(xy))])
    return ns/np.linalg.norm(ns,axis=1)[:,None]

@lru_cache(maxsize=6)
def cell_polys(N):
    y,x=np.mgrid[:N,:N]
    corner=np.column_stack((x.ravel(),y.ravel()))
    return np.concatenate([corner[:,None,:]+np.array(w) for w in [((0,0),(1,0),(0,1)),((1,1),(0,1),(1,0))]],axis=0)*STEP

def planar_faces(items):
    """Triangulate the ordinary convex clipped polygons in bulk. Concave edges
    and holes are treated independently so a narrow traffic island stays empty."""
    p=shapely.get_parts(items)
    p=p[shapely.get_type_id(p)==3]
    if not len(p):return None
    p=shapely.orient_polygons(p)
    p=p[shapely.area(p)>.00006]
    if not len(p):return None
    rings,ix=shapely.get_rings(p,return_index=True)
    has_hole=shapely.get_num_interior_rings(p)!=0
    lengths=shapely.get_num_points(rings)
    lengths0=np.bincount(ix,weights=lengths).astype(np.int32)
    xy=shapely.get_coordinates(rings)
    begin=np.cumsum(lengths0)-lengths0
    perpoly=np.where(has_hole,0,lengths0-3)
    total=np.cumsum(perpoly)
    owner=np.repeat(np.arange(len(p)),perpoly)
    first=begin[owner];middle=first+np.arange(len(owner))-(total-perpoly)[owner]+1
    triangles=np.column_stack((first,middle,middle+1))
    a=xy[middle]-xy[first];b=xy[middle+1]-xy[first]
    signed=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    special=has_hole.copy()
    special[owner[signed<-.000001]]=True
    result=[triangles[~special[owner] & (signed>1.e-7)]]
    for i in np.nonzero(special)[0]:
        if has_hole[i]:
            idx=np.where(ix==i)[0];n0=begin[i];v=xy[n0:n0+lengths0[i]]
            ind=earcut.triangulate_float64(np.ascontiguousarray(v),np.cumsum(lengths[idx],dtype='uint32'))
        else:
            n0=begin[i];v=xy[n0:n0+lengths0[i]-1]
            ind=earcut.triangulate_float64(np.ascontiguousarray(v),np.array([len(v)],'uint32'))
        if len(ind):result.append(ind.reshape(-1,3)+n0)
    if not any(len(v) for v in result):return None
    return xy,np.concatenate(result)

def compress_mesh(xy,idx):
    # Weld the coincident boundaries of neighbouring cells to 0.5 mm.
    key=np.rint(xy*2048.).astype('i8')
    key=(key[:,0]<<27)+key[:,1]
    _,sel,ids=np.unique(key,return_index=True,return_inverse=True)
    return xy[sel],ids[idx]

def write(m,g,xy,idx,z,col,mat,scale,angle=0,merge=True):
    if merge:xy,idx=compress_mesh(xy,idx)
    z0=elevations(g,xy)
    z0+=z(xy) if callable(z) else z
    sn=sin(angle)/scale;cs=cos(angle)/scale
    uv=xy@np.array([[cs,sn],[sn,-cs]])
    uv-=np.floor(uv[0])
    m.raw(np.column_stack([xy,z0]),normals(g,xy),uv,col,idx,mat)

def surface(m,g,p,z,col,mat=DEF,scale=5.5,angle=0,size=32):
    """Grid triangles are clipped against each local polygon; shared edges
    match terrain even on steep banks and around the hillside steps."""
    if p.is_empty or p.area<.001:return
    span=size*STEP
    x0,y0,x1,y1=p.bounds
    cells=cell_polys(size)
    shapely.prepare(p)
    for y in np.arange(math.floor(y0/span)*span,y1,span):
        for x in np.arange(math.floor(x0/span)*span,x1,span):
            tile=box(x,y,x+span,y+span)
            if not p.intersects(tile):continue
            region=shapely.clip_by_rect(p,x,y,x+span,y+span)
            if not region.is_valid:region=region.buffer(0)
            if region.is_empty or region.area<.0004:continue
            a,b,u,v=region.bounds
            local=cells+[x,y]
            lo=local.min(axis=1);hi=local.max(axis=1)
            valid=(lo[:,0]<u)&(lo[:,1]<v)&(hi[:,0]>a)&(hi[:,1]>b)
            triangles=shapely.polygons(local[valid])
            shapely.prepare(region)
            keep=shapely.intersects(region,triangles)
            pieces=triangles[keep]
            edge=~shapely.contains_properly(region,pieces)
            pieces[edge]=shapely.intersection(pieces[edge],region)
            result=planar_faces(pieces)
            if result is not None:write(m,g,*result,z,col,mat,scale,angle)

def refined(path,diagonals=True):
    """Split a path exactly where it meets a grid edge or triangle diagonal."""
    v=np.asarray(path.coords)[:,:2];w=v[:-1];d=np.diff(v,axis=0)
    candidates=[np.arange(len(w)+1,dtype='f8')]
    for a,b in [(w[:,0],d[:,0]),(w[:,1],d[:,1])]+([(w.sum(axis=1),d.sum(axis=1))] if diagonals else []):
        lo=np.minimum(a,a+b);mx=np.maximum(a,a+b)
        lower=np.floor(lo/STEP)+1.
        counts=np.int32(np.maximum(0,np.ceil(mx/STEP)-lower))
        k=np.repeat(np.arange(len(w)),counts)
        if not len(k):continue
        div=(np.arange(len(k))-(np.cumsum(counts)-counts)[k]+lower[k])*STEP
        t=(div-a[k])/b[k]
        candidates.append(k+t)
    t=np.sort(np.concatenate(candidates))
    t=t[np.r_[True,np.diff(t)>1.e-6]]
    i=np.clip(np.int32(t),0,len(w)-1)
    xy=w[i]+d[i]*(t-i)[:,None]
    return xy[np.r_[True,np.linalg.norm(np.diff(xy,axis=0),axis=1)>.00021]]

def edges(p):
    for poly in polygons(shapely.orient_polygons(p)):
        for ring in (poly.exterior,*poly.interiors):yield LineString(ring.coords)

def wall(m,g,ls,z1,z2,col,mat=DEF):
    xy=refined(ls)
    if len(xy)<2:return
    n=len(xy)
    delta=np.diff(xy,axis=0)
    tangent=np.concatenate([delta[:1],delta]);tangent[:-1]+=delta
    N=np.column_stack([tangent[:,1],-tangent[:,0],np.zeros(n)])
    N/=np.maximum(.0001,np.linalg.norm(N,axis=1,keepdims=True))
    z=elevations(g,xy)
    low=np.column_stack([xy,z+z1]);hi=np.column_stack([xy,z+z2])
    uv=np.column_stack([np.r_[0,np.cumsum(np.linalg.norm(delta,axis=1))]/4.,np.ones(n)])
    i=np.arange(n-1,dtype=np.uint32)
    idx=np.vstack([np.column_stack([i,i+1,i+n]),np.column_stack([i+1,i+n+1,i+n])])
    m.raw(np.concatenate([low,hi]),np.tile(N,(2,1)),np.concatenate([uv,uv-[0,(z2-z1)/4.]]),col,idx,mat)

def line_mesh(m,g,ls,width,z,col,mat=DEF,texscale=6.2,exact=True):
    """Narrow ribbons such as lane lines, curbs, garden edging and rail beds."""
    if ls.is_empty or ls.length<.023:return
    xy=refined(ls) if exact else np.asarray(shapely.segmentize(ls,3.21).coords)
    if len(xy)<2:return
    d=np.diff(xy,axis=0)
    d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-8)
    t=np.concatenate([d[:1],d]);t[:-1]+=d
    if np.linalg.norm(xy[0]-xy[-1])<.011:t[0]=t[-1]=d[0]+d[-1]
    t/=np.maximum(1.e-9,np.linalg.norm(t,axis=1,keepdims=True))
    fac=np.sum(np.concatenate([d,d[-1:]])*t,axis=1)
    side=np.column_stack([t[:,1],-t[:,0]])*(width*.5/np.maximum(fac,.67))[:,None]
    n=len(xy);i=np.arange(n-1,dtype=np.int32)
    idx=np.vstack([np.column_stack([i,i+1,i+n]),np.column_stack([i+1,i+n+1,i+n])])
    write(m,g,np.concatenate([xy+side,xy-side]),idx,z,col,mat,texscale,merge=False)

def test(g):
    p=unary_union([f.g.buffer(rdwidth(f)*.5) for f in g.c.roads if f.g.intersects(box(-1600,-600,-1321,-370))]).intersection(box(-1600,-600,-1321,-370))
    m=Mesh('test')
    surface(m,g,p,.13,'ffffff')
    a,n,t,c,tri=m.groups[DEF].assemble()
    b=a[tri[:,1]]-a[tri[:,0]];c=a[tri[:,2]]-a[tri[:,0]]
    area=np.sum(np.cross(b,c)[:,2])*.5
    print('triangles',len(tri),'area',area,'reference',p.area,'max_vertical_error',np.max(abs(np.array([g.z(x,y) for x,y,z in a])+.13-a[:,2])))
if __name__=='__main__':test(ground())
