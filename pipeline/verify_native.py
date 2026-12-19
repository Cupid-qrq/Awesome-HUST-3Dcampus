"""Reopen the exported .blend and check units, geolocation, references and cameras."""
from pathlib import Path
from collections import Counter
import bpy, json, math, os, csv
from math import radians, sin,cos
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'.work/checks'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
v=json.loads((ROOT/'viewer/data/views.json').read_text('utf-8'))
book=list(csv.DictReader((ROOT/'models/buildings.csv').open(encoding='utf-8-sig')))
images=[i for i in bpy.data.images if i.source=='FILE']
external=[i.name for i in images if not i.packed_file]
features=[o.get('feature') for o in sc.objects if o.get('layer')=='architecture' and o.get('feature')]
allIds={b['id'] for b in book}
unmapped=allIds-set(features)
doubles=[k for k,n in Counter(features).items()if n>1 and k in allIds]
report={
 'version':bpy.app.version_string,'name':sc.name,'file_bytes':Path(bpy.data.filepath).stat().st_size,
 'metric':sc.unit_settings.system,'unit_scale':sc.unit_settings.scale_length,
 'objects':len(sc.objects),'materials':len(bpy.data.materials),'images':len(images),
 'unpacked':external,'external_libraries':len(bpy.data.libraries),'marked_cameras':len(sc.timeline_markers),
 'architecture_records':len(allIds),'unique_matches':len(allIds.intersection(features)),
 'missing':sorted(unmapped),'duplicates':doubles,
 'other_features':sorted(set(features)-allIds),
 'node_instancers':sum(1 for obj in sc.objects for mod in obj.modifiers if mod.type=='NODES'),
 'scatter_count':sum(int(obj.get('count',0)) for obj in sc.objects if obj.type=='MESH'),
 'named_solid_palette':sum('Campus preview' in m.color_attributes for m in bpy.data.meshes),
 'poses':[]}
for i,p in enumerate(v,1):
    sc.frame_set(i)
    x,y,z,az,el,d,fov=p['view']
    target=Vector((x,y,z))
    off=Vector((d*sin(radians(az))*cos(radians(el)),-d*cos(radians(az))*cos(radians(el)),d*sin(radians(el))))
    name=sc.camera.get('view_key','')
    delta=(sc.camera.location-target-off).length
    expected=(target-sc.camera.location).normalized()
    direction=sc.camera.matrix_world.to_quaternion() @ Vector((0,0,-1))
    align=expected.dot(direction)
    ok=name==p['id'] and delta<.005 and align>.99999
    report['poses'].append(dict(index=i,key=p['id'],actual=name,title=p['title'],position_error_m=round(delta,7),aligned=ok))
report['ok']=all([not unmapped,not doubles,len(sc.timeline_markers)==len(v),all(row['aligned'] for row in report['poses']),not external,sc.unit_settings.system=='METRIC',sc.unit_settings.scale_length==1.,len(bpy.data.libraries)==0])
report['panorama_cameras']=sum(bool(o.get('station_key'))and o.type=='CAMERA'and o.data.type=='PANO' for o in sc.objects)
report['path_curves']=sum(bool(o.get('rail_key'))and o.type=='CURVE'and o.hide_render for o in sc.objects)
report['ok']=report['ok']and report['panorama_cameras']==18 and report['path_curves']==8
(out/'blender.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('NATIVE',json.dumps({k:v for k,v in report.items()if k!='poses'},ensure_ascii=False))
print('CAMERAS',[r for r in report['poses'] if not r['aligned']][:3])
if not report['ok']:raise RuntimeError('Native scene checks failed')
