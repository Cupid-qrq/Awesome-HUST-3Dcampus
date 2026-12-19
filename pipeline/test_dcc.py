"""Import the vanilla GLB files in a fresh Blender process, without rendering or saving."""
from pathlib import Path
import bpy, json, csv, sys, gc, time
ROOT=Path(__file__).resolve().parents[1]
report={}
expected=set(row['id'] for row in csv.DictReader((ROOT/'models/buildings.csv').open(encoding='utf-8-sig')))
for name in ['HUST-Buildings','HUST-Standard']:
    t=time.monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    res=bpy.ops.import_scene.gltf(filepath=str(ROOT/'models'/(name+'.glb')),import_pack_images=True,
        import_shading='NORMALS',merge_vertices=False,import_select_created_objects=False,loglevel=40)
    assert res=={'FINISHED'}
    scene=bpy.context.scene
    objs=[o for o in scene.objects if o.type=='MESH']
    ids=[o.get('feature') for o in objs if o.get('layer')=='architecture']
    entries={'objects':len(objs),'distinct_architecture_keys':len(set(ids)),'mesh_triangles':sum(len(o.data.loop_triangles) for o in objs),
             'cameras':len([o for o in scene.objects if o.type=='CAMERA']),'images':len([i for i in bpy.data.images if i.packed_file]),
             'load_seconds':round(time.monotonic()-t,3)}
    assert len(ids)==len(expected) and set(ids)==expected
    assert entries['mesh_triangles']>1000000
    entries['passed']=True
    report[name]=entries
    print('IMPORTED',name,entries,flush=True)
    del scene,objs
    gc.collect()
(ROOT/'.work/checks/import-blender.json').write_text(json.dumps(report,indent=2),encoding='utf8')
