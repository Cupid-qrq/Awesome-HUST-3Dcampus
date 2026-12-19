"""Assemble GLB 2.0 files from the same, unmodified, georeferenced layer geometry.
One full delivery uses EXT_mesh_gpu_instancing on vegetation and furnishings.
A second stays in core glTF 2.0, with an opaque, consolidated tree canopy.
"""
from pathlib import Path
from collections import Counter, defaultdict
from copy import deepcopy
import json, struct, math, hashlib, numpy as np, gc, sys
from math import cos,sin,radians
from mesh import ROOT, OUT, WORK, Mesh, BinaryGLTF, DEF, oval_surface
from planting import SPECIES, COLORS, VARIANTS, RADIUS, all_templates, load_plants
from canopy import Tree, data_transforms
from site_data import CENTER

EXPORT=ROOT/'models'
EXT='EXT_mesh_gpu_instancing'
TITLES={
 'terrain':'01　地形与底座','water':'02　水体与岸线','buildings':'03　校舍','axis':'04　南大门与南一楼',
 'landmarks':'05　重点建筑','sports':'06　场地','roads':'07　道路','bridges':'08　高架与桥梁',
 'gardens':'09　亭台与景观','extras':'10　庭院','meadow':'11　花田','works':'12　辅助场地与校门',
 'context':'13　边界参照','details':'14　路牌和停车场','fullforest':'15　林木与灌木',
 'stdforest':'15　林冠','objects':'16　车辆、机电与街道设施','flowers':'17　近景花卉','life':'18　行人与骑行者'}
ARCH=['buildings','axis','landmarks']
BASE=['terrain','water',*ARCH,'sports','roads','bridges','gardens','extras','meadow','works','details','context']
FULL=[*BASE,'fullforest','objects','flowers','life']
STD=[*BASE,'stdforest']
def read_glb(path):
    with Path(path).open('rb') as f:
        tag,ver,total=struct.unpack('<4sII',f.read(12))
        assert tag==b'glTF' and ver==2 and total==Path(path).stat().st_size
        size,tag=struct.unpack('<I4s',f.read(8));assert tag==b'JSON'
        doc=json.loads(f.read(size))
        size,tag=struct.unpack('<I4s',f.read(8));assert tag==b'BIN\0'
        blob=f.read(size)
        assert len(blob)==size and doc['buffers'][0]['byteLength']<=size
    return doc,blob
def key(doc):return json.dumps(doc,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def fetch(doc,blob,a):
    item=doc['accessors'][a];b=doc['bufferViews'][item['bufferView']]
    typ={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[item['componentType']]
    channels={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[item['type']]
    assert not b.get('byteStride')
    return np.frombuffer(blob,typ,item['count']*channels,b.get('byteOffset',0)+item.get('byteOffset',0)).reshape(-1,channels)
def create_forest():
    # Use intermediate, multi-part tree forms in the exchange model. The native
    # file and WebGL closeups keep the high-resolution branch-and-leaf versions.
    plants=load_plants()
    gl=BinaryGLTF('Campus forest')
    for code in all_templates():
        data=plants[plants[:,7]==code]
        if not len(data):continue
        gl.mesh(Tree(code).make(1),data_transforms(data))
    gl.write(WORK/'fullforest.glb')
    del gl;gc.collect()
    # Core-only alternative for DCCs with no instancing extension. Every tree
    # and shrub is still present at its original XY position, angle and scale.
    gl=BinaryGLTF('Solid canopy')
    district=defaultdict(list)
    for r in plants:
        district[(int(r[0]//435),int(r[1]//435))].append(r)
    from mesh import hexrgb
    for tile,rows in sorted(district.items()):
        m=Mesh('植被区 %s.%s'%tile,layer='vegetation',count=len(rows),level='district')
        arr=np.array(rows)
        for typ in range(10):
            part=arr[(arr[:,7]//10)==typ]
            if len(part)==0:continue
            x,y,z,angle,h,rf,shade,code=part.T
            parts=[(False,7,4)] if typ!=9 else [(False,6,3)]
            if typ!=9:parts.append((True,4,2))
            for stem,n,levels in parts:
                pos,nor,indices=oval_surface(n,levels)
                off=np.array(pos,dtype='f')
                if stem:
                    off[0,2]=-.34;off[-1,2]=.71
                    off[1:-1,2]=-.07
                    scale=np.column_stack([h*.021,h*.021,h])
                    pigment=np.array([102.,88.,66.])
                else:
                    center=.46 if typ==9 else .578 if typ==4 or typ==7 else .67
                    off[:,2]=center+off[:,2]*(1.-center)
                    if typ in (4,7):off[:,:2]*=(1.61-1.27*off[:,2,None])
                    scale=np.column_stack([h*rf*RADIUS[typ],h*rf*RADIUS[typ],h])
                    pigment=np.array(hexrgb(COLORS[typ]))
                u=np.cos(angle)[:,None];v=np.sin(angle)[:,None]
                xyz=off[None,:,:]*scale[:,None,:]
                a,b=xyz[:,:,0].copy(),xyz[:,:,1].copy()
                xyz[:,:,0]=x[:,None]+u*a-v*b;xyz[:,:,1]=y[:,None]+v*a+u*b;xyz[:,:,2]+=z[:,None]
                normals=np.asarray(nor,dtype='f')[None,:,:]/scale[:,None,:]
                a,b=normals[:,:,0].copy(),normals[:,:,1].copy()
                normals[:,:,0]=u*a-v*b;normals[:,:,1]=v*a+u*b
                normals/=np.maximum(.0000001,np.linalg.norm(normals,axis=2,keepdims=True))
                colors=pigment[None,None,:]*shade[:,None,None]*(.62+off[None,:,2:3]*.59)
                ids=np.asarray(indices)[None,:,:]+np.arange(len(part))[:,None,None]*len(off)
                m.raw(xyz.reshape(-1,3),normals.reshape(-1,3),(0,0),np.clip(colors.reshape(-1,3),0,255).astype('uint8'),
                      ids.reshape(-1,3).astype('uint32'),DEF)
        gl.mesh(m)
    gl.write(WORK/'stdforest.glb')
class Package(BinaryGLTF):
    def __init__(self,title):
        super().__init__(title)
        self.blobs={};self.reuse=defaultdict(dict)
        self.js['asset']['copyright']='© OpenStreetMap contributors (ODbL) | GBA · Zhu et al. (CC BY-NC 4.0) | modified Copernicus and Sentinel data | Meta/WRI | Poly Haven. See credits.'
        self.js['asset']['extras']={'units':'m','coordinates':'WGS 84 local azimuthal equidistant','origin':list(CENTER),'axes':'+X east, +Y up, -Z north','project':'华中科技大学洪山主校区'}
    def put(self,section,desc):
        a=self.js.setdefault(section,[])
        i=len(a);a.append(desc);return i
    def unique(self,section,desc):
        k=key(desc);cache=self.reuse[section]
        if k not in cache:cache[k]=self.put(section,desc)
        return cache[k]
    def append(self,source):
        path=(WORK if source in ('stdforest','fullforest') else OUT)/(source+'.glb')
        doc,blob=read_glb(path)
        views=[];access=[];samplers=[];images=[];textures=[];materials=[];meshes=[];nodes=[]
        for v in doc['bufferViews']:
            start=v.get('byteOffset',0);piece=memoryview(blob)[start:start+v['byteLength']]
            token=(hashlib.sha256(piece).digest(),v['byteLength'],v.get('target'))
            if token not in self.blobs:self.blobs[token]=self.block(piece,v.get('target'))
            views.append(self.blobs[token])
        for a in doc['accessors']:
            a['bufferView']=views[a['bufferView']]
            access.append(self.unique('accessors',a))
        for s in doc.get('samplers',[]):samplers.append(self.unique('samplers',s))
        for im in doc.get('images',[]):
            im['bufferView']=views[im['bufferView']]
            images.append(self.unique('images',im))
        for t in doc.get('textures',[]):
            if 'source'in t:t['source']=images[t['source']]
            if 'sampler'in t:t['sampler']=samplers[t['sampler']]
            textures.append(self.unique('textures',t))
        for m in doc['materials']:
            for desc in [m,m['pbrMetallicRoughness']]:
                for k,node in desc.items():
                    if k.endswith('Texture') and isinstance(node,dict):
                        node['index']=textures[node['index']]
            materials.append(self.unique('materials',m))
        for me in doc['meshes']:
            for p in me['primitives']:
                self.tris+=doc['accessors'][p['indices']]['count']//3
                self.verts+=doc['accessors'][p['attributes']['POSITION']]['count']
                p['indices']=access[p['indices']];p['material']=materials[p['material']]
                p['attributes']={k:access[i]for k,i in p['attributes'].items()}
            meshes.append(self.put('meshes',me))
        for node in doc['nodes']:
            assert not node.get('children')
            if 'mesh'in node:node['mesh']=meshes[node['mesh']]
            if EXT in node.get('extensions',{}):
                ext=node['extensions'][EXT]
                ext['attributes']={k:access[v]for k,v in ext['attributes'].items()}
                self.js.update(extensionsUsed=[EXT],extensionsRequired=[EXT])
            nodes.append(self.put('nodes',node))
        # Regions below each layer make the hierarchy legible in DCC editors.
        roots=[];zones=defaultdict(list)
        for k in doc['scenes'][doc['scene']]['nodes']:
            zone=doc['nodes'][k].get('extras',{}).get('zone')
            if zone:zones[zone].append(nodes[k])
            else:roots.append(nodes[k])
        for z,items in sorted(zones.items()):
            roots.append(self.put('nodes',dict(name=TITLES[source]+' · '+z,children=items)))
        parent=self.put('nodes',dict(name=TITLES[source],children=roots,extras={'sourceLayer':source}))
        self.js['scenes'][0]['nodes'].append(parent)
    def cameras(self,only=None):
        cam_nodes=[]
        for p in json.loads((OUT/'views.json').read_text('utf8')):
            if only and p['id'] not in only:continue
            x,y,z,a,e,d,fov=p['view'];a=radians(a);e=radians(e)
            pos=[x+d*sin(a)*cos(e),z+d*sin(e),-y+d*cos(a)*cos(e)]
            quat=[-cos(a/2)*sin(e/2),sin(a/2)*cos(e/2),sin(a/2)*sin(e/2),cos(a/2)*cos(e/2)]
            name='机位 '+p['title']
            ix=self.put('cameras',dict(name=name,type='perspective',perspective={'yfov':radians(fov),'znear':max(.12,d*.003),'zfar':16000.}))
            cam_nodes.append(self.put('nodes',dict(name=name,translation=pos,rotation=quat,camera=ix,extras={'view':p['id']})))
        self.js['scenes'][0]['nodes'].append(self.put('nodes',dict(name='00　相机',children=cam_nodes)))
def main():
    create_forest()
    for name,layers in [('HUST-Buildings',ARCH),('HUST',FULL),('HUST-Standard',STD)]:
        pkg=Package('Cupid-华中科技大学三维校园 · '+name)
        for k in layers:pkg.append(k)
        pkg.cameras(['all','east','west','axis','east9','arena','reading','west12','ai'] if layers==ARCH else None)
        pkg.write(EXPORT/(name+'.glb'));del pkg;gc.collect()
if __name__=='__main__':main()
