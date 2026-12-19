"""Equirectangular lenses for the ground tour, using the editable native campus.
Every pixel is sampled by Cycles, including the lower and upper hemisphere.
A station is (key, title, East, North, Z, centre bearing clockwise from +Y,
starting pitch, additive exposure). Coordinates in the same local metric frame.
"""
import os,sys,math,json,argparse,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pipeline'))
STATIONS=[
 ('gate','南大门校名石',-880.43,-765.99,41.17,5.5,1,.15),
 ('axis','南一楼前广场',-873.21,-603.12,40.67,18.7,18,.07),
 ('sunflower','西十二楼花田',-1461.37,-771.56,39.61,-18,1,.06),
 ('qingnian','青年园园门',-1192.05,-370.15,41.95,-10.5,2,1.78),
 ('yuan','源湖水榭',-1225.60,-199.13,35.71,35,1,.14),
 ('reading','图书馆东侧',-965.41,-223.61,41.27,-84,15,.43),
 ('truss','校史陈列馆草坪',-864.73,-318.08,42.54,-174,7,.37),
 ('wutong','梧桐语内院',-648.76,-39.44,41.69,-83,10,.56),
 ('hongmian','红棉路',-1018.72,-151.74,41.5,95.9,0,1.12),
 ('avenue','喻园大道',-236.21,83.57,41.23,-84.09,0,.45),
 ('pagoda','醉晚亭与镜湖',-491.75,-505.85,34.17,19,5,.12),
 ('swim','游泳馆东南角',-622.51,-758.11,38.91,-56,10,.24),
 ('track','中心操场',-318.27,-570.19,30.36,-168,3,.16),
 ('east9','东九楼孔子像前',462.39,-146.18,26.97,-81,7,.23),
 ('ai','计算机大楼南侧',714.56,-556.18,25.28,-4,14,.22),
 ('river','湖溪河拱桥',883.17,126.95,23.03,22,1,.11),
 ('huxi','湖溪门',972.96,353.40,23.09,-172.1,2,.48),
 ('yunyuan','韵苑宿舍区',1043.79,-83.33,27.95,2.5,2,.45),
]
def entries():
    return [dict(id=key,title=name,pos=[x,y,z],bearing=h,pitch=pt) for key,name,x,y,z,h,pt,ev in STATIONS]
def render():
    import bpy
    from blender_scene import compose,device_settings,report,world,bounce_for_still,Vector,Euler
    p=argparse.ArgumentParser()
    p.add_argument('--open',default='models/HUST.blend')
    p.add_argument('--dir',default='output/360')
    p.add_argument('--width',type=int,default=4608)
    p.add_argument('--samples',type=int,default=25)
    p.add_argument('--shots',default='')
    p.add_argument('--light',default='day')
    p.add_argument('--sun',type=float,default=3.7)
    p.add_argument('--world',type=float,default=1.12)
    p.add_argument('--exposure',type=float,default=.13)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--draft',action='store_true')
    p.add_argument('--continue-existing',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.draft and a.dir=='output/360':a.dir='.work/panoproof'
    dst=ROOT/a.dir;dst.mkdir(exist_ok=True,parents=True)
    a.ratio=2
    bpy.context.preferences.filepaths.temporary_directory=str(ROOT/'.work/tmp')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/a.open))
    scene=bpy.context.scene
    scene.timeline_markers.clear()
    world(scene,a);device_settings(scene,a);compose(scene,39)
    if a.draft:
        scene.cycles.max_bounces=2
        scene.cycles.use_denoising=False
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=94 if not a.draft else 88
    if bpy.data.objects.get('沙盘衬底'):bpy.data.objects['沙盘衬底'].hide_render=True
    data=bpy.data.cameras.new('全景镜头')
    ob=bpy.data.objects.new('三维校园全景',data);scene.collection.objects.link(ob)
    data.type='PANO';data.panorama_type='EQUIRECTANGULAR'
    data.clip_start=.075;data.clip_end=15000
    scene.camera=ob
    shots=a.shots.split(',') if a.shots else []
    for k,name,x,y,z,bearing,pt,exp in STATIONS:
        if shots and k not in shots:continue
        path=dst/(k+'.jpg')
        if path.exists() and path.stat().st_size>20000 and a.continue_existing:continue
        ob.location=(x,y,z)
        ob.rotation_euler=Euler((math.pi*.5,0,-math.radians(bearing)),'XYZ')
        bounce_for_still(scene,k,a)
        scene.view_settings.exposure=a.exposure+exp
        scene.render.filepath=str(path)
        report('PANO',k,name,path)
        bpy.ops.render.render(write_still=True)
        report('READY',k,path.stat().st_size)
    report('COMPLETE')
if __name__=='__main__':render()
