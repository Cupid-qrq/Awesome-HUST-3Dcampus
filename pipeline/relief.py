"""A single watertight study model for physical prototyping. One millimetre here
corresponds to 15 campus metres. Terrain and buildings have identical scale factors.
Keep horizontal projected footprints, remove small overhangs and omit the street props.
"""
from terrain import *
from landscape import rdwidth
from shapely import orient_polygons
from pathlib import Path
import json,gc,zipfile
import manifold3d as mf
import trimesh
from lxml import etree
SCALE=15000
DIV=SCALE/1000
FLOOR=-15.
def profile(g):
    land=orient_polygons(g)
    v=[np.asarray(r.coords,dtype='d')[:-1]for p in polygons(land)for r in(p.exterior,*p.interiors)]
    if not v:return mf.CrossSection()
    return mf.CrossSection(v)
def solid(p,z,lower=0.):
    assert z>lower
    return profile(p).extrude(float(z-lower)).translate((0.,0.,float(lower)))
def surface(g):
    ny,nx=g.h.shape
    top=np.column_stack([g.x.ravel(),g.y.ravel(),g.h.ravel()])
    ids=np.arange(len(top),dtype=np.uint32).reshape(ny,nx)
    tris=ids[:-1,:-1].ravel()
    f1=np.column_stack([tris,tris+1,tris+nx])
    f2=np.column_stack([tris+1,tris+1+nx,tris+nx])
    ring=np.concatenate([ids[0,:-1],ids[:-1,-1],ids[-1,:0:-1],ids[:0:-1,0]])
    under=top[ring].copy();under[:,2]=FLOOR
    a=ring;b=np.roll(a,-1);c=np.arange(len(under),dtype=np.uint32)+len(top);d=np.roll(c,-1)
    wall1=np.column_stack([a,c,d]);wall2=np.column_stack([a,d,b])
    cent=np.array([[0.,0.,FLOOR]])
    cap=np.column_stack([d,c,np.full_like(c,len(top)+len(under))])
    vert=np.vstack([top,under,cent]).astype('f')
    cells=np.vstack([f1,f2,wall1,wall2,cap]).astype(np.uint32)
    sheet=mf.Manifold(mf.Mesh(vert,cells))
    assert sheet.status()==mf.Error.NoError,sheet.status()
    print('Graded surface',sheet.num_tri(),flush=True)
    return sheet.simplify(.156)
def base(g):
    outline=g.c.land.simplify(.28,preserve_topology=True)
    clip=solid(outline,180.,FLOOR-1.45)
    relief=surface(g)
    print('Terrain simplified',relief.num_tri(),flush=True)
    return relief^clip
def validate(mesh):
    t=trimesh.load_mesh(mesh) if isinstance(mesh,Path)else mesh
    if isinstance(t,trimesh.Scene):t=t.to_geometry()
    test=dict(watertight=bool(t.is_watertight),consistent_normals=bool(t.is_winding_consistent),
          volume_positive=bool(t.is_volume),bodies=int(t.body_count),vertices=len(t.vertices),
          triangles=len(t.faces),dimensions_mm=np.round(t.extents,4).tolist(),
          volume_cm3=round(t.volume*.001,2),base_z=float(t.bounds[0,2]),
          min_facet_area_mm2=round(float(np.min(t.area_faces)),12),euler=int(t.euler_number))
    print(test,flush=True)
    assert test['watertight'] and test['consistent_normals']and test['volume_positive']and test['bodies']==1
    assert abs(test['base_z'])<.001 and min(t.extents)>10.
    return test
def build():
    g=ground();c=g.c;zbase=base(g)
    print('Base',zbase.status(),zbase.num_tri(),flush=True)
    mask=c.land.buffer(-.025)
    forms=[]
    for f in c.water:
        p=f.g.intersection(mask).simplify(.23)
        if p.area>0:forms.append(solid(p,g.waters[f.id],6.7))
    for k,f in c.bld.items():
        b=c.specs[k]
        p=f.g.intersection(mask).simplify(.085)
        if p.area<=0:continue
        forms.append(solid(p,b.ground+b.height,5.))
    print('Building and water profiles',len(forms),flush=True)
    merged=mf.Manifold.batch_boolean([zbase,*forms],mf.OpType.Add)
    print('Union',merged.status(),merged.num_tri(),flush=True)
    parts=merged.decompose()
    print('Solids',len(parts),[round(v.volume(),2)for v in parts[:8]],flush=True)
    assert len(parts)==1
    # Remove sub-micron intersection fragments left by the boolean joins.
    simplified=merged.simplify(.029)
    low=simplified.bounding_box()[:3]
    printable=simplified.translate(tuple(-float(v)for v in low)).scale((1/DIV,)*3)
    mesh=printable.to_mesh()
    model=trimesh.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts,process=False)
    model.units='mm'
    check={'nominal_scale':SCALE,'mm_per_metre':1/DIV,'datum_m':FLOOR,'origin_enu':list(low),'design':validate(model)}
    for kind in ['stl','3mf']:
        filename=WORK/('HUST-Relief.'+kind)
        if kind=='3mf':
            data=trimesh.exchange.threemf.export_3MF(model)
            filename.write_bytes(data)
            with zipfile.ZipFile(filename)as z:
                entry=next(n for n in z.namelist()if n.lower().endswith('.model'))
                root=etree.fromstring(z.read(entry))
                unit=root.attrib.get('unit','millimeter')
                assert unit=='millimeter',unit
        else:model.export(str(filename))
        check[kind]=validate(filename)
        assert max(np.abs(np.asarray(check[kind]['dimensions_mm'])-check['design']['dimensions_mm']))<.002
        filename.replace(MODELS/filename.name)
    check['valid']=True
    (ROOT/'.work/checks/relief.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':build()
