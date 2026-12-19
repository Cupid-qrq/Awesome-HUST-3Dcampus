"""Deterministic quantitative checks on distributed layers, inventory and coordinate frames."""
from pathlib import Path
from collections import defaultdict,Counter
import csv, math, re, json, hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import shapely
from shapely.geometry import shape,Point
from shapely.ops import transform
from exchange import read_glb, fetch, EXT, BASE, ARCH
from site_data import ROOT, MODELS, WORK, OUT, CENTER, proj, geo
from terrain import ground
RESULTS=ROOT/'.work/checks'
RESULTS.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def put(p,data):Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def check_model(file,book,cameras):
    doc,bin=read_glb(file)
    objs=doc['nodes'];a=doc['accessors']
    assert len(doc['buffers'])==1 and 'uri' not in doc['buffers'][0]
    assert all('bufferView' in img and 'uri' not in img for img in doc.get('images',[]))
    architecture=[];drawn=0;triangles=0;transforms=Counter()
    minpos=np.full(3,np.inf);maxpos=np.full(3,-np.inf)
    maxdelta=defaultdict(float);assets={}
    plants=np.fromfile(OUT/'plants.bin','<f4').reshape(-1,8)
    for key in ['objects','life','flowers']:
        assets[key]=np.fromfile(WORK/(key+'_layout.bin'),'<f4').reshape(-1,10)
    reachable=set()
    def visit(j):
        assert j not in reachable,'Cyclic or repeated node'
        reachable.add(j)
        for child in objs[j].get('children',[]):visit(child)
    for root in doc['scenes'][0]['nodes']:visit(root)
    assert len(reachable)==len(objs)
    ranges=[];instances={}
    for j,node in enumerate(objs):
        ext=node.get('extensions',{}).get(EXT)
        data=node.get('extras',{})
        if 'camera' in node:
            key=data['view']
            view=cameras[key]
            x,y,z,az,el,d,fov=view
            pos=np.array(node['translation'])
            target=np.array([x,z,-y])
            ray=Rotation.from_quat(node['rotation']).apply([0,0,-1])
            assert abs(np.linalg.norm(pos-target)-d)<1.e-3
            assert np.linalg.norm(pos+ray*d-target)<.003
            continue
        if 'mesh' not in node:continue
        mesh=doc['meshes'][node['mesh']]
        n=1
        if ext:
            attrs=ext['attributes']
            assert set(attrs)=={'TRANSLATION','ROTATION','SCALE'}
            xyz=fetch(doc,bin,attrs['TRANSLATION']);rot=fetch(doc,bin,attrs['ROTATION']);scale=fetch(doc,bin,attrs['SCALE'])
            n=len(xyz)
            assert n>0 and len(rot)==n and len(scale)==n
            assert all(np.isfinite(v).all() for v in (xyz,rot,scale))
            assert np.max(abs(np.linalg.norm(rot,axis=1)-1))<.00001
            assert scale.min()>0
            code=int(data['form'])
            if data.get('layer')=='vegetation':
                key='vegetation';ps=plants[plants[:,7]==code]
                expected=ps[:,:3]
                h=ps[:,4]/12.
                scaling=np.column_stack([h*ps[:,5],h,h*ps[:,5]])
                turns=np.column_stack([h*0,np.sin(ps[:,3]*.5),h*0,np.cos(ps[:,3]*.5)])
            else:
                key={'students':'life','bloom':'flowers'}.get(data['group'],'objects')
                all0=assets[key]
                sol=all0[all0[:,9]==code]
                expected=sol[:,:3]
                scaling=sol[:,[6,8,7]]
                turns=Rotation.from_euler('xyz',sol[:,3:6]).as_quat()[:,[0,2,1,3]]
                turns[:,2]*=-1
            assert n==len(expected)
            err=np.abs(xyz-expected[:,[0,2,1]]*[1.,1.,-1.]).max()
            maxdelta[key]=max(float(err),maxdelta[key])
            assert err<.002 and np.max(np.abs(scale-scaling))<.00003
            assert np.max(np.abs(rot-turns))<.00003
            transforms[key]+=n
            tag=data.get('asset',str(code))
            instances[key+':'+str(tag)]=n
        if data.get('layer')=='architecture':
            k=data['feature'];architecture.append(k);b=book[k]
            assert int(data['levels'])==int(b['levels'])
            assert abs(float(data['height'])-float(b['height']))<.025
        for p in mesh['primitives']:
            base=a[p['attributes']['POSITION']]
            lo=np.asarray(base['min']);hi=np.asarray(base['max'])
            if not ext:
                minpos=np.minimum(lo,minpos);maxpos=np.maximum(hi,maxpos)
            nv=base['count']
            assert nv>0 and all(a[k]['count']==nv for k in p['attributes'].values())
            idx=fetch(doc,bin,p['indices'])
            assert idx.size%3==0 and idx.max()<nv
            triangles+=idx.size//3
            drawn+=n*idx.size//3
            nrm=fetch(doc,bin,p['attributes']['NORMAL'])
            assert np.max(np.abs(np.linalg.norm(nrm,axis=1)-1))<.00013
            if 'TANGENT'in p['attributes']:
                t=fetch(doc,bin,p['attributes']['TANGENT'])
                assert np.isfinite(t).all() and np.max(np.abs(np.linalg.norm(t[:,:3],axis=1)-1))<.00013
    freq=Counter(architecture)
    assert set(book)==set(freq) and all(t==1 for t in freq.values())
    if file.name=='HUST.glb':
        assert transforms['vegetation']==len(plants)
        for k,v in assets.items():assert transforms[k]==len(v)
    else:assert not transforms and not doc.get('extensionsRequired')
    if file.name=='HUST-Standard.glb':
        assert sum(n.get('extras',{}).get('count',0) for n in objs if n.get('extras',{}).get('level')=='district')==len(plants)
    return {'bytes':file.stat().st_size,'nodes':len(objs),'meshes':len(doc['meshes']),'materials':len(doc['materials']),
            'images':len(doc.get('images',[])),'cameras':len(doc.get('cameras',[])),'campus_features':len(freq),
            'unique_triangles':triangles,'triangles_at_full_visibility':drawn,
            'static_bounds_gltf':np.round([minpos,maxpos],3).tolist(),
            'instances':dict(transforms),'instance_position_max_difference_m':dict(maxdelta),
            'extension_forms':instances,'all_nodes_reachable':True,'passed':True}
def run():
    data=load(OUT/'catalog.json')
    inventory=list(csv.DictReader((MODELS/'buildings.csv').open(encoding='utf-8-sig')))
    ids={v['id']:v for v in inventory}
    shape_db=load(MODELS/'buildings.geojson')['features']
    raw={f['id']:shapely.transform(shape(f['geometry']),proj,interleaved=False)for f in shape_db}
    assert len(inventory)==len(ids)==data['stats']['buildings']==len(shape_db)
    assert set(raw)==set(ids)=={p['id']for p in data['places'] if 'foot' in p}
    views={p['id']:p['view'] for p in data['poses']}
    assert len(views)==len(data['poses']) and all(s['feature'] in {p['id']for p in data['places']}for s in data['poses'])
    basechecks={}
    for file in sorted(MODELS.glob('HUST*.glb')):
        result=basechecks[file.name]=check_model(file,ids,views)
        print(file.name,result['campus_features'],result['triangles_at_full_visibility'],result['instances'],flush=True)
    assert len(basechecks)==3
    put(RESULTS/'exchange.json',basechecks)
    g=ground();c=g.c
    areaDifferences=[];positionDifferences=[];errors=[]
    for k,p in raw.items():
        b=ids[k]
        areaDifferences.append(abs(p.area-float(b['area'])))
        positionDifferences.append(math.dist(p.centroid.coords[0],(float(b['x']),float(b['y']))))
        errors.append(shapely.hausdorff_distance(p,c.bld[k].g))
    assert max(errors)<.01
    assert all(p.is_valid and not p.is_empty for p in raw.values())
    info=load(OUT/'elev.json')
    elevation=np.fromfile(OUT/'elev.bin','<i2').reshape(info['ny'],info['nx'])*.01
    assert np.max(abs(elevation-g.h))<.0051
    context=load(MODELS/'context.geojson')
    classes=Counter(v['group'] for v in inventory)
    sources=Counter(v['geometry'] for v in inventory)
    heights=Counter(v['evidence'] for v in inventory)
    zone=Counter(v['zone'] for v in inventory)
    normal=load(OUT/'plants.json')
    plants=np.fromfile(OUT/'plants.bin','<f4').reshape(-1,8)
    assert len(plants)==normal['num']
    assert np.isfinite(plants).all() and np.min(plants[:,4:7])>0
    shrub=int((plants[:,7]>=90).sum())
    prop=load(OUT/'objects.json')
    props=Counter()
    for k,v in prop.items():props[v['group']]+=v['count']
    life=load(OUT/'life.json');flowers=load(OUT/'flowers.json')
    roadCoverage=0;walking=0
    from landscape import path
    for r in c.roads:
        roadCoverage+=r.g.intersection(c.base).length
        if path(r):walking+=r.g.intersection(c.base).length
    out={
      'scope':'洪山主校区东西两部分','projection':'AEQD WGS 84','origin_lon_lat':list(CENTER),'model_unit_m':1.,
      'building_objects':len(ids),'by_program':dict(classes),'drawn_landmark_builders':len([v for v in inventory if v['custom']]),
      'by_region':dict(zone),'by_geometry_origin':dict(sources),'by_height_basis':dict(heights),
      'named_buildings':sum(bool(b['name'])for b in inventory),'context_objects':len(context['features']),
      'university_relation_area_m2':round(c.bound.area,2),'base_area_m2':round(c.land.area,2),
      'base_bounds_EN':list(c.land.bounds),'campus_objects_in_relation':sum(c.bound.covers(p.centroid) for p in raw.values()),
      'elevation_grid':list(elevation.shape),'elevation_grid_step_m':info['step'],'model_peak_m':float(elevation.max()),
      'water_surfaces':len(data['waters']),'road_line_parts':len(c.roads),'within_envelope_road_centerlines_m':round(roadCoverage,2),
      'within_envelope_path_centerlines_m':round(walking,2),'sports':load(OUT/'sports.json'),'equipment':load(OUT/'equipment.json'),
      'trees':len(plants)-shrub,'shrubs':shrub,'tree_forms':sum(normal['variants']),'flower_clusters':sum(v['count']for v in flowers.values()),
      'people':sum(v['count']for v in life.values()),'prop_groups':dict(props),'viewpoints':len(views),'place_entries':len(data['places']),
      'valid_geometry_count':sum(p.is_valid for p in raw.values()),'max_internal_shape_roundtrip_m':float(max(errors)),
      'max_center_vs_index_m':float(max(positionDifferences)),'max_area_vs_index_m2':float(max(areaDifferences)),
      'max_height_grid_encode_m':float(np.max(abs(elevation-g.h))),
      'note':'误差字段仅衡量文件格式之间的往返一致性，未对照现场测量控制点。'}
    put(RESULTS/'inventory.json',out)
    print(out['by_geometry_origin'],out['by_height_basis'],out['max_internal_shape_roundtrip_m'],out['max_center_vs_index_m'])
    checks={}
    for folder in [OUT,MODELS]:
        for f in sorted(folder.glob('*.glb')):
            q=load(WORK/('check-'+f.name+'.json'))
            i=q['issues'];errors=i['numErrors'];warnings=i['numWarnings']
            checks[f.name]={'errors':errors,'warnings':warnings,'info':i['numInfos'],'notices':dict(Counter(v['code']for v in i['messages']))}
            assert errors==warnings==0,f.name
    put(RESULTS/'gltf.json',{'validator':q['validatorVersion'],'files':checks})
if __name__=='__main__':run()
