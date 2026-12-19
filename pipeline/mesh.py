"""Lightweight offline geometry builder. Drawings are in local E/N/up metres.
No renderer is needed to generate the portable glTF 2.0 files.
"""
from site_data import *
from math import sin,cos,tan,pi,radians,atan2,hypot,sqrt
from array import array
import struct, mapbox_earcut as earcut
from functools import lru_cache
from PIL import Image
from shapely import orient_polygons
from shapely.affinity import affine_transform
from collections import defaultdict

TEX=WORK/'materials'
TEX.mkdir(parents=True,exist_ok=True)
DEF='Stone'
GLASS='Glazing'
STEEL='Metal'
ROOF='Membrane'
WATER='Water'
BLACK='292e30'
WHITE='ffffff'
UP=(0.,0.,1.)
TWO_PI=2*pi

def clamp(a,lo,hi):return min(max(a,lo),hi)
@lru_cache(maxsize=8192)
def hexrgb(value):
    s=value.lstrip('#')
    if len(s)==3:s=''.join(v*2 for v in s)
    return tuple(int(s[i:i+2],16) for i in [0,2,4])
def rgb(value):
    if isinstance(value,str):return hexrgb(value)
    if isinstance(value,(float,int)):return (value,value,value)
    return value
def tint(value,fac):
    r,g,b=rgb(value);return (min(255,r*fac),min(255,g*fac),min(255,b*fac))
def blend(a,b,w):
    return tuple(l*(1-w)+r*w for l,r in zip(rgb(a),rgb(b)))
def unit(p):
    m=sqrt(sum(v*v for v in p)) or 1.
    return tuple(v/m for v in p)
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def mul(a,x):return (a[0]*x,a[1]*x,a[2]*x)
def shifted(p,v,d):return (p[0]+v[0]*d,p[1]+v[1]*d,p[2]+v[2]*d)
def sides(g):
    for p in parts(orient_polygons(g)):
        for r in (p.exterior,*p.interiors):
            pts=list(r.coords)
            for a,b in zip(pts,pts[1:]):
                dx,dy=b[0]-a[0],b[1]-a[1]
                l=hypot(dx,dy)
                if l>.001:yield a,b,l,(dx/l,dy/l),(dy/l,-dx/l)

def triangulate(p):
    seq=[np.array(r.coords,dtype=np.float64)[:-1,:2] for r in (p.exterior,*p.interiors)]
    pts=np.ascontiguousarray(np.concatenate(seq))
    ids=earcut.triangulate_float64(pts,np.cumsum([len(a) for a in seq],dtype='uint32'))
    return pts,ids.reshape(-1,3)

class Frame:
    """Local x follows the facade to the right, local +y faces inward."""
    __slots__='x','y','z','a','c','s'
    def __init__(self,x,y,a=0,z=0):
        self.x=x;self.y=y;self.z=z;self.a=a;self.c=cos(a);self.s=sin(a)
    def xy(self,x=0,y=0):return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c)
    def p(self,x=0,y=0,z=0):return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c,self.z+z)
    def vector(self,x=0,y=0,z=0):return (x*self.c-y*self.s,x*self.s+y*self.c,z)
    def inv(self,x,y):return ((x-self.x)*self.c+(y-self.y)*self.s,-(x-self.x)*self.s+(y-self.y)*self.c)
    def to_local(self,g):
        return affine_transform(g,[self.c,self.s,-self.s,self.c,-self.x*self.c-self.y*self.s,self.x*self.s-self.y*self.c])
    def to_world(self,g):return affine_transform(g,[self.c,-self.s,self.s,self.c,self.x,self.y])
    def child(self,x=0,y=0,z=0,a=0):return Frame(*self.xy(x,y),self.a+a,self.z+z)
    def rect(self,cx,cy,w,d):return self.to_world(box(cx-w/2,cy-d/2,cx+w/2,cy+d/2))
    def box(self,m,x,y,z,w,d,h,col,mat=DEF,**kw):m.box(*self.p(x,y,z),w,d,h,col,self.a,mat,**kw)
    def quad(self,m,points,col,mat=DEF,**kw):m.quad(*(self.p(*p) for p in points),col,mat,**kw)
    def rod(self,m,a,b,r,col,mat=STEEL,n=8,**kw):m.rod(self.p(*a),self.p(*b),r,col,mat,n,**kw)
    def beam(self,m,a,b,w,d,col,mat=DEF,**kw):m.beam(self.p(*a),self.p(*b),w,d,col,mat,**kw)
    def plane(self,m,x,y,z,w,h,col,mat=DEF,uv=None):
        self.quad(m,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],col,mat,uv=uv)

class Streams:
    __slots__=('pos','normal','uv','color','tri','chunks')
    def __init__(self):
        self.pos=array('f');self.normal=array('f');self.uv=array('f');self.color=array('B');self.tri=array('I')
        self.chunks=[]
    def count(self):return len(self.tri)//3+sum(i[4].size//3 for i in self.chunks)
    def arrays(self):
        if len(self.pos):
            self.chunks.append((np.frombuffer(self.pos,'f').reshape(-1,3),
                                np.frombuffer(self.normal,'f').reshape(-1,3),
                                np.frombuffer(self.uv,'f').reshape(-1,2),
                                np.frombuffer(self.color,'B').reshape(-1,3),
                                np.frombuffer(self.tri,'I').reshape(-1,3)))
            self.pos=array('f');self.normal=array('f');self.uv=array('f');self.color=array('B');self.tri=array('I')
        return self.chunks
    def raw(self,xyz,norm,uv,c,tri):
        a=np.asarray(xyz,dtype=np.float32).reshape(-1,3)
        length=len(a)
        b=np.broadcast_to(np.asarray(norm,dtype='f'),a.shape)
        d=np.broadcast_to(np.asarray(uv,dtype='f'),(length,2))
        col=np.asarray(rgb(c),dtype='uint8')
        col=np.broadcast_to(col,(length,3))
        t=np.array(tri,dtype=np.uint32).reshape(-1,3)
        self.chunks.append((a,b,d,col,t))
    def assemble(self):
        chunks=self.arrays()
        if len(chunks)==1:return chunks[0]
        sep=np.cumsum([0]+[len(i[0]) for i in chunks],dtype=np.uint32)
        idx=np.concatenate([v[4]+o for v,o in zip(chunks,sep)])
        return (*[np.concatenate([v[j] for v in chunks]) for j in range(4)],idx)

def cliprgb(c):
    if isinstance(c,str):return hexrgb(c)
    if isinstance(c,(float,int)):v=clamp(int(c),0,255);return (v,v,v)
    return (int(c[0]),int(c[1]),int(c[2]))
UV=((0.,1.),(1.,1.),(1.,0.),(0.,0.))
def uvrect(u0,v0,u1,v1):
    return ((u0,v1),(u1,v1),(u1,v0),(u0,v0))

class Mesh:
    def __init__(self,name,**props):
        self.name=name;self.props=props
        self.groups=defaultdict(Streams)
    @property
    def tris(self):return sum(a.count() for a in self.groups.values())
    def merge(self,m):
        for k,stream in m.groups.items():self.groups[k].chunks.extend(stream.arrays())
    def raw(self,xyz,norm,uv,c,tri,mat=DEF):
        self.groups[mat].raw(xyz,norm,uv,c,tri)
    def face(self,pts,col,mat=DEF,uv=None,norm=None,cols=None):
        if len(pts)<3:return
        if norm is None:
            norm=unit(cross(sub(pts[1],pts[0]),sub(pts[-1],pts[0])))
        s=self.groups[mat];k=len(s.pos)//3
        for i,p in enumerate(pts):
            s.pos.extend(p);s.uv.extend(uv[i] if uv is not None else UV[i%4])
        if isinstance(norm[0],(list,tuple,np.ndarray)):
            for n in norm:s.normal.extend(n)
        else:s.normal.extend(tuple(norm)*len(pts))
        if cols is not None:
            for c in cols:s.color.extend(cliprgb(c))
        else:s.color.extend(cliprgb(col)*len(pts))
        for i in range(1,len(pts)-1):s.tri.extend((k,k+i,k+i+1))
    def quad(self,a,b,c,d,col,mat=DEF,uv=None,norm=None,cols=None):
        s=self.groups[mat];i=len(s.pos)//3
        if norm is None:norm=unit(cross(sub(b,a),sub(d,a)))
        s.pos.extend(a);s.pos.extend(b);s.pos.extend(c);s.pos.extend(d)
        if isinstance(norm[0],(list,tuple,np.ndarray)):
            for n in norm:s.normal.extend(n)
        else:s.normal.extend(tuple(norm)*4)
        if uv is None:s.uv.extend((0,1,1,1,1,0,0,0))
        else:
            for u in uv:s.uv.extend(u)
        if cols is None:s.color.extend(cliprgb(col)*4)
        else:
            for cc in cols:s.color.extend(cliprgb(cc))
        s.tri.extend((i,i+1,i+2,i,i+2,i+3))
    def box(self,x,y,z,w,d,h,col,ang=0,mat=DEF,base=True,top=True,faces=None,topcol=None,meters=None):
        if min(w,d,h)<.0001:return
        c=cos(ang);s=sin(ang)
        u,v=c*w*.5,s*w*.5
        a,b=-s*d*.5,c*d*.5
        lo,hi=z-h*.5,z+h*.5
        q=[(x-u-a,y-v-b),(x+u-a,y+v-b),(x+u+a,y+v+b),(x-u+a,y-v+b)]
        btm=[(xx,yy,lo) for xx,yy in q];cap=[(xx,yy,hi) for xx,yy in q]
        norms=((s,-c,0),(c,s,0),(-s,c,0),(-c,-s,0))
        for i in (faces if faces is not None else range(4)):
            j=(i+1)&3
            self.quad(btm[i],btm[j],cap[j],cap[i],col,mat,uv=uvrect(0,-h/meters,(w if i%2==0 else d)/meters,0) if meters else None,norm=norms[i])
        if top:self.quad(*cap,topcol if topcol is not None else col,mat,uv=uvrect(0,0,w/meters,d/meters) if meters else None,norm=UP)
        if base:self.quad(*btm[::-1],col,mat,norm=(0,0,-1))
    def flat(self,g,z,c,mat=DEF,scale=6.,angle=0.,down=False,coords=None):
        for p in parts(g):
            if p.area<.0001:continue
            a,tri=triangulate(p)
            if not tri.size:continue
            xyz=np.empty((len(a),3),'f');xyz[:,:2]=a
            xyz[:,2]=z if not callable(z) else z(a[:,0],a[:,1])
            if coords is not None:uv=coords(a)
            else:
                cs=cos(angle)/scale;sn=sin(angle)/scale
                uv=np.column_stack([a[:,0]*cs+a[:,1]*sn,a[:,0]*sn-a[:,1]*cs])
                uv-=np.floor(uv[0])
            self.raw(xyz,(0,0,-1) if down else UP,uv,c,tri[:,::-1] if down else tri,mat)
    def walls(self,g,z1,z2,c,mat=DEF,scale=5,topcol=None):
        if abs(z2-z1)<.0001:return
        for a,b,l,u,n in sides(g):
            self.quad((*a,z1),(*b,z1),(*b,z2),(*a,z2),c,mat,uvrect(0,-(z2-z1)/scale,l/scale,0),
                      norm=(*n,0),cols=(c,c,topcol,topcol) if topcol is not None else None)
    def extrude(self,g,z1,z2,col,mat=DEF,capcol=None,capmat=None,base=True,top=True,scale=6,ang=0):
        if g.is_empty or z2-z1<.0001:return
        self.walls(g,z1,z2,col,mat,scale)
        if top:self.flat(g,z2,capcol if capcol is not None else col,capmat or mat,scale,ang)
        if base:self.flat(g,z1,col,mat,scale,ang,down=True)
    def rod(self,a,b,r,col,mat=STEEL,n=8,r2=None,cap=True,smooth=True):
        dx,dy,dz=sub(b,a);length=hypot(dx,dy,dz)
        if length<.0001:return
        if r2 is None:r2=r
        w=(dx/length,dy/length,dz/length)
        if abs(w[2])>.9999:ax=(1.,0.,0.)
        else:ax=unit((dy,-dx,0))
        ay=cross(w,ax)
        normals=[];lo=[];hi=[]
        for j in range(n):
            dd=add(mul(ax,cos(TWO_PI*j/n)),mul(ay,sin(TWO_PI*j/n)))
            lo.append(shifted(a,dd,r))
            hi.append(shifted(b,dd,r2))
            normals.append(dd if r==r2 else unit(shifted(dd,w,(r-r2)/length)))
        for j in range(n):
            k=(j+1)%n
            ns=(normals[j],normals[k],normals[k],normals[j]) if smooth else None
            self.quad(lo[j],lo[k],hi[k],hi[j],col,mat,norm=ns)
        if cap:
            self.face(hi,col,mat,norm=w)
            self.face(lo[::-1],col,mat,norm=mul(w,-1))
    def beam(self,a,b,w,d,c,mat=STEEL,ends=True):
        delta=sub(b,a)
        if hypot(*delta)<.001:return
        direction=unit(delta)
        if abs(direction[2])>.9999:ax=(1.,0.,0.)
        else:ax=unit(cross(direction,UP))
        ay=cross(direction,ax)
        offsets=[add(mul(ax,w*u*.5),mul(ay,d*v*.5)) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        x=[add(a,p) for p in offsets];y=[add(b,p) for p in offsets]
        for k in range(4):self.quad(x[k-1],x[k],y[k],y[k-1],c,mat)
        if ends:self.quad(*x[::-1],c,mat);self.quad(*y,c,mat)
    def path(self,points,w,d,c,mat=STEEL):
        for a,b in zip(points,points[1:]):self.beam(a,b,w,d,c,mat,False)
    def pipe(self,points,r,col,mat=STEEL,n=6):
        for a,b in zip(points,points[1:]):self.rod(a,b,r,col,mat,n,cap=False)
    def ellipsoid(self,center,rx,ry,rz,col,mat=DEF,n=12,rows=7,ang=0):
        xyz,norm,rings=oval_surface(n,rows)
        rot=np.array([[cos(ang),sin(ang),0],[-sin(ang),cos(ang),0],[0,0,1]])
        pts=xyz*np.array([rx,ry,rz])@rot+np.array(center)
        ns=norm/np.array([rx,ry,rz])@rot
        ns/=np.linalg.norm(ns,axis=1)[:,None]
        self.raw(pts,ns,(0,0),col,rings,mat)

@lru_cache(None)
def oval_surface(n,rows):
    pts=[(0,0,-1)];ids=[]
    for j in range(1,rows):
        t=-pi/2+pi*j/rows
        for i in range(n):
            a=i*TWO_PI/n
            pts.append((cos(a)*cos(t),sin(a)*cos(t),sin(t)))
            x=1+(j-1)*n+i;y=1+(j-1)*n+(i+1)%n
            if j==1:ids.append((0,y,x))
            else:ids.extend([(x-n,y-n,y),(x-n,y,x)])
            if j==rows-1:ids.append((x,y,1+(rows-1)*n))
    pts.append((0,0,1))
    p=np.asarray(pts,dtype='f')
    return p,p,ids

LINEAR8=np.uint8(np.round(np.where(np.arange(256)/255<=.04045,np.arange(256)/255/12.92,((np.arange(256)/255+.055)/1.055)**2.4)*255))

MATERIALS={
 DEF:(.78,.03),GLASS:(.19,.36),STEEL:(.39,.54),ROOF:(.84,.06),WATER:(.22,.24),
 'WhitePaint':(.66,.01),'Copper':(.46,.56),'Foliage':(.91,0),'Plinth':(.75,.03),
 'Rail':(.46,.3),'NightGlass':(.23,.14),'Solar':(.24,.27),'Tile':(.78,.05),
 'Signs':(.78,.01),'Leaves':(.84,0),'Window':(.31,.2),'Ripples':(.22,.15)
}
def tangents(a,n,uv,idx):
    # Tangent frame accumulated per vertex. A planar backup handles degenerate UVs
    # on tiny edge caps without emitting zero vectors to the glTF consumer.
    v=a[idx[:,1]]-a[idx[:,0]];w=a[idx[:,2]]-a[idx[:,0]]
    s=uv[idx[:,1]]-uv[idx[:,0]];t=uv[idx[:,2]]-uv[idx[:,0]]
    area=s[:,0]*t[:,1]-s[:,1]*t[:,0]
    inv=np.zeros_like(area)
    np.divide(1.,area,out=inv,where=np.abs(area)>1e-9)
    a1=(v*t[:,1,None]-w*s[:,1,None])*inv[:,None]
    a2=(w*s[:,0,None]-v*t[:,0,None])*inv[:,None]
    tan1=np.zeros_like(a);tan2=np.zeros_like(a)
    for k in range(3):
        np.add.at(tan1,idx[:,k],a1);np.add.at(tan2,idx[:,k],a2)
    tangent=tan1-n*(n*tan1).sum(axis=1,keepdims=True)
    zero=np.linalg.norm(tangent,axis=1)<1.e-6
    if zero.any():
        backup=np.zeros((zero.sum(),3),'f')
        backup[np.arange(len(backup)),np.argmin(abs(n[zero]),axis=1)]=1.
        tangent[zero]=np.cross(n[zero],backup)
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    sign=np.where((np.cross(n,tangent)*tan2).sum(axis=1)<0,-1.,1.)
    return np.column_stack([tangent,sign]).astype('f')

class BinaryGLTF:
    def __init__(self,title):
        self.data=bytearray()
        self.js={'asset':{'version':'2.0','generator':'Cupid-华中科技大学三维校园','copyright':'Map data © OpenStreetMap contributors. See project sources and attribution.'},
                 'scene':0,'scenes':[{'name':title,'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'buffers':[{}],'bufferViews':[],'accessors':[]}
        self.mats={};self.tris=0;self.verts=0
    def block(self,blob,target=None):
        while len(self.data)%4:self.data.append(0)
        index=len(self.js['bufferViews'])
        view=dict(buffer=0,byteOffset=len(self.data),byteLength=len(blob))
        if target:view['target']=target
        self.js['bufferViews'].append(view)
        self.data.extend(blob)
        return index
    def attr(self,data,dim,ctype=5126,norm=False,bounds=False):
        a=np.asarray(data)
        key=len(self.js['accessors'])
        ac=dict(bufferView=self.block(a.tobytes(),34963 if dim==1 else 34962),componentType=ctype,count=int(a.size//dim),type='SCALAR' if dim==1 else f'VEC{dim}')
        if norm:ac['normalized']=True
        if bounds:ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        self.js['accessors'].append(ac)
        return key
    def tex(self,path):
        v=self.block(path.read_bytes())
        if not 'textures' in self.js:
            self.js.update(textures=[],images=[],samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}])
        j=len(self.js['images'])
        self.js['images'].append(dict(bufferView=v,mimeType='image/png' if path.suffix=='.png' else 'image/jpeg',name=path.stem))
        self.js['textures'].append(dict(sampler=0,source=j))
        return j
    def material(self,k):
        if k in self.mats:return self.mats[k]
        idx=self.mats[k]=len(self.mats)
        rough,metal=MATERIALS.get(k,(.79,.035))
        if k.startswith('Facade_'):rough,metal=.58,.095
        if k.startswith(('Grass_','Land_')):rough,metal=.93,0.
        pbr=dict(baseColorFactor=[1,1,1,1],metallicFactor=metal,roughnessFactor=rough)
        m=dict(name=k,pbrMetallicRoughness=pbr,doubleSided=True)
        for ext in ('.png','.jpg'):
            p=TEX/(k+ext)
            if p.is_file():
                pbr['baseColorTexture']=dict(index=self.tex(p))
                if ext=='.png' and k.startswith(('Leaf','Tree','Foliage','Sign_','Hedge','Fence','Reed','Bloom','Grille','Ivy')):
                    m.update(alphaMode='MASK',alphaCutoff=.41)
                break
        if (TEX/(k+'_normal.jpg')).is_file():m['normalTexture']={'index':self.tex(TEX/(k+'_normal.jpg')),'scale':.64}
        if (TEX/(k+'_mr.jpg')).is_file():
            pbr['metallicRoughnessTexture']={'index':self.tex(TEX/(k+'_mr.jpg'))}
            pbr.update(metallicFactor=1.,roughnessFactor=1.)
        if k=='Lamp':m['emissiveFactor']=[.68,.47,.25]
        if k=='NightGlass':m['emissiveFactor']=[.28,.21,.14]
        self.js['materials'].append(m)
        return idx
    def mesh(self,m,instances=None):
        ps=[]
        for mat,stream in m.groups.items():
            if stream.count()==0:continue
            a,n,uv,col,idx=stream.assemble()
            if len(a)==0:continue
            if not (np.isfinite(a).all() and np.isfinite(n).all() and np.isfinite(uv).all()):
                raise ValueError(f'non-finite coordinates {m.name} {mat}')
            norms=np.linalg.norm(n,axis=1)
            if np.any(norms<.0001):
                n=np.array(n);n[norms<.0001]=UP
            if np.any(abs(norms-1)>.001):
                n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
            idx=idx.reshape(-1,3)
            if len(idx)<300000:
                clean=np.linalg.norm(np.cross(a[idx[:,1]]-a[idx[:,0]],a[idx[:,2]]-a[idx[:,0]]),axis=1)>1.e-8
                if not clean.all():idx=idx[clean]
            if not idx.size:continue
            if idx.max()>=len(a):raise ValueError(f'index out of range {m.name}')
            a=a[:,[0,2,1]].copy();a[:,2]*=-1
            n=n[:,[0,2,1]].copy();n[:,2]*=-1
            colors=np.empty((len(a),4),'uint8');colors[:,:3]=LINEAR8[col];colors[:,3]=255
            self.tris+=len(idx)
            self.verts+=len(a)
            attrs=dict(POSITION=self.attr(a,3,bounds=True),NORMAL=self.attr(n,3),COLOR_0=self.attr(colors,4,5121,True))
            mi=self.material(mat)
            if self.js['materials'][mi]['pbrMetallicRoughness'].get('baseColorTexture') or 'normalTexture' in self.js['materials'][mi]:attrs['TEXCOORD_0']=self.attr(uv,2)
            if 'normalTexture' in self.js['materials'][mi]:attrs['TANGENT']=self.attr(tangents(a,n,uv,idx),4)
            ind=self.attr(idx.astype('uint16'),1,5123) if len(a)<65535 else self.attr(idx,1,5125)
            ps.append(dict(attributes=attrs,indices=ind,material=mi))
        if not ps:return
        nd=dict(name=m.name,mesh=len(self.js['meshes']),extras=m.props)
        if instances is not None:
            ext='EXT_mesh_gpu_instancing'
            self.js.update(extensionsUsed=[ext],extensionsRequired=[ext])
            nd['extensions']={ext:{'attributes':{k:self.attr(v,v.shape[1],bounds=(k=='TRANSLATION')) for k,v in instances.items()}}}
        self.js['scenes'][0]['nodes'].append(len(self.js['nodes']))
        self.js['meshes'].append(dict(name=m.name,primitives=ps))
        self.js['nodes'].append(nd)
    def write(self,path):
        path=Path(path)
        if not self.js['meshes']:raise ValueError('No geometry for '+str(path))
        while len(self.data)%4:self.data.append(0)
        self.js['buffers'][0]['byteLength']=len(self.data)
        header=json.dumps(self.js,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
        header+=b' '*((-len(header))%4)
        with path.open('wb') as f:
            f.write(struct.pack('<4sII',b'glTF',2,len(header)+len(self.data)+28))
            f.write(struct.pack('<I4s',len(header),b'JSON'));f.write(header)
            f.write(struct.pack('<I4s',len(self.data),b'BIN\x00'));f.write(self.data)
        print(path.name,len(self.js['meshes']),'nodes',f'{self.tris:,}','triangles',round(path.stat().st_size/1e6,2),'MB',flush=True)
