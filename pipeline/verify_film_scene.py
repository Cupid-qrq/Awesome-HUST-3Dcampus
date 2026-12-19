"""Load HUST-Film.blend and check camera keys and all shot edge transforms."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pipeline'))
from film import REEL,path
s=bpy.context.scene
count=s.frame_end-s.frame_start+1
cam=s.camera;markers=sorted(a.frame for a in s.timeline_markers)
frames=list(path());assert count==2328 and len(frames)==count
assert [i for i,(_,k,v) in enumerate(frames,1) if k==0]==markers
assert s.render.fps==24 and s.render.resolution_x==1920 and s.render.resolution_y==1080
assert not any(i.source=='FILE'and not i.packed_file for i in bpy.data.images)
keys={f.data_path+' '+str(f.array_index):len(f.keyframe_points)for f in cam.animation_data.action.fcurves}
assert len(keys)==6 and all(c==count for c in keys.values())
ad=cam.data.animation_data
lens=next(f for layer in ad.action.layers for st in layer.strips for bag in st.channelbags
          if bag.slot_handle==ad.action_slot_handle for f in bag.fcurves if f.data_path=='lens')
assert len(lens.keyframe_points)==len(REEL)
assert all(q.interpolation=='BEZIER' for q in lens.keyframe_points)
test=[]
for st,end in zip(markers,markers[1:]+[count+1]):
    for i in (st,(st+end)//2,end-1):
        s.frame_set(i);key,k,(x,y,z,az,el,d,fovy)=frames[i-1]
        p=math.radians(az);e=math.radians(el);look=Vector((x,y,z))
        offset=Vector((d*math.sin(p)*math.cos(e),-d*math.cos(p)*math.cos(e),d*math.sin(e)))
        distance=(cam.location-look-offset).length
        align=cam.rotation_euler.to_matrix()@Vector((0,0,-1))
        actual=math.degrees(2*math.atan(12./cam.data.lens))
        opening=i==st
        expected=fovy if opening else math.degrees(2*math.atan(12./lens.evaluate(i)))
        error=actual-expected
        assert distance<.003 and align.dot((-offset).normalized())>.99999 and abs(error)<.001
        assert 30.<actual<47.
        test.append(dict(shot=key,frame=i,position_error_m=round(distance,7),vertical_fov_deg=round(actual,6),
                         opening_cue=opening,angle_error_deg=round(error,7)))
assert max(x['position_error_m'] for x in test)<.003 and max(abs(x['angle_error_deg']) for x in test)<.001
report=dict(valid=True,version=bpy.app.version_string,frames=count,fps=s.render.fps,marked_shots=len(markers),all_packed=True,camera_keys=keys,
            lens_interpolation='BEZIER',lens_cues=len(lens.keyframe_points),samples=test)
(ROOT/'.work/checks/timeline.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('Checked shots',len(markers),'camera poses',len(test),flush=True)
