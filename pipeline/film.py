"""Offline Cycles cinematography for the main campus. All cameras use actual model space."""
from pathlib import Path
import sys, argparse, time, json, math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pipeline'))
CAMERAS={v['id']:v['view'] for v in json.loads((ROOT/'viewer/data/views.json').read_text(encoding='utf8'))}
# identifier, duration, caption, start, end. Positions are east, north, height
# in metres. Last four fields are orbit angle, elevation, distance and vertical FoV.
REEL=[
 ('gate',5,'南大门', [-879.3,-751.4,40.72,-10,3.4,33.7,39],[-879.3,-750.8,40.82,-5.6,3.15,28.4,39]),
 ('axis',6,'南一楼',[-868,-600,52.5,-5.7,12.9,256,36],[-865,-592,54,-5.7,17.,178,36]),
 ('west',4,'西校区',[-1198,-236,41,4,49,1740,42],[-1306,-253,43,17,41,1480,42]),
 ('west12',5,'西十二楼',[-1480,-641,47,-18,34,218,38],[-1480,-646,47,5,28,181,38]),
 ('sunflower',5,'毕业花海',[-1470,-745,38,9,4,31,42],[-1470,-745,38.2,18.,5.2,26,42]),
 ('yuan',5,'青年园',[-1211,-178,35.67,-42,12,34,39],[-1211,-178,35.5,-23,10,27,39]),
 ('reading',5,'图书馆',[-1014,-219,50,74,22,102,36],[-1004,-220,48,84,11,73,36]),
 ('truss',4,'校史陈列馆',[-868,-349,45,177,7,49,37.5],[-868,-349,45.4,174,5,40,37.5]),
 ('wutong',4,'梧桐语问学中心',[-628,-32,46,-31,42,242,37],[-628,-32,46,-16,35,212,37]),
 ('pagoda',6,'镜湖 · 醉晚亭',[-485.21,-492.5,35.65,-28,11,27,38],[-485.21,-492.5,35.65,-9,8.5,22,38]),
 ('swim',5,'游泳馆',[-680,-719,46,66,29,146,38],[-680,-719,46,43,22,129,38]),
 ('arena',4,'光谷体育馆',[-413,-734,43,-20,32,194,39],[-413,-734,43,-1,37,164,39]),
 ('track',4,'中心操场',[-318,-577,31,34,43,289,41],[-318,-577,31,10,53,270,41]),
 ('east',4,'东校区', [724,-277,38,-21,51,1440,41],[760,-244,36,-7,43,1346,41]),
 ('east9',6,'东九楼', [410,-142,34,98,25,276,40],[410,-142,34,76,19,226,40]),
 ('ai',5,'计算机与人工智能大楼',[715,-486,40,24,31,286,40],[715,-486,40,5,22,262,40]),
 ('yunyuan',4,'韵苑',[1052,26,36,17,31,404,38],[1064,3,38,3,28,364,38]),
 ('river',5,'湖溪河',[891,152,22.3,-25,22,44,38],[891,152,22.4,-8,17,39,38]),
 ('hill',4,'喻家山',[-489,531,101,146,24,602,39],[-477,519,98,161,22,529,39]),
 ('all',7,'华中科技大学',[-325,72,39,-20,43,3410,39.4],[-327,218,39,-12,52,4230,39.4]),
]
def path(fps=24,shots=None,preview=0):
    for name,dur,label,start,finish in REEL:
        if shots and name not in shots:continue
        length=preview or int(round(dur*fps))
        for k in range(length):
            t=k/max(length-1,1)
            # Non-zero entrance and exit velocity for cuts.
            t=.73*t+.27*t*t*(3-2*t)
            yield name,k,[a+t*(b-a) for a,b in zip(start,finish)]
def render():
    import bpy
    from blender_scene import camera,compose,device_settings,report,world,bounce_for_still
    p=argparse.ArgumentParser()
    p.add_argument('--open',default='models/HUST.blend')
    p.add_argument('--dir',default='.work/film')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--ratio',type=float,default=16/9)
    p.add_argument('--samples',type=int,default=8)
    p.add_argument('--fps',type=int,default=24)
    p.add_argument('--bounces',type=int,default=4)
    p.add_argument('--denoise',default='OPENIMAGEDENOISE')
    p.add_argument('--preview',type=int,default=0)
    p.add_argument('--shots',default='')
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--end',type=int,default=0)
    p.add_argument('--light',default='day')
    p.add_argument('--sun',type=float,default=3.7)
    p.add_argument('--world',type=float,default=1.14)
    p.add_argument('--exposure',type=float,default=.17)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--overwrite',action='store_true')
    p.add_argument('--timeline',default='',help='Save the editable animation without rendering frames')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.context.preferences.filepaths.temporary_directory=str(ROOT/'.work/tmp')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/a.open))
    scene=bpy.context.scene
    scene.timeline_markers.clear()
    device_settings(scene,a);world(scene,a)
    scene.cycles.denoiser=a.denoise
    scene.cycles.max_bounces=a.bounces
    scene.cycles.transparent_max_bounces=8
    scene.cycles.use_animated_seed=False
    scene.render.fps=a.fps
    scene.render.use_overwrite=a.overwrite
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=97
    scene.render.use_persistent_data=True
    dst=ROOT/a.dir
    dst.mkdir(exist_ok=True,parents=True)
    scene.render.filepath=str(dst/'cam_')
    compose(scene,200.)
    fog=next(n for n in scene.node_tree.nodes if n.type=='MAP_RANGE')
    board=bpy.data.objects.get('沙盘衬底')
    shots=a.shots.split(',') if a.shots else None
    clock=list(path(a.fps,shots,a.preview))
    boundaries=[]
    cards={}
    for name in ('truss','reading'):
        bounce_for_still(scene,name,a)
        card=bpy.data.objects.get('近景柔光板')
        card.name='光线 · '+name
        cards[name]=card
    scene.view_settings.exposure=a.exposure
    for i,(name,k,view) in enumerate(clock,1):
        ob=camera(scene,'film',view)
        ob.keyframe_insert('location',frame=i)
        ob.keyframe_insert('rotation_euler',frame=i)
        if k==0:
            boundaries.append((name,i))
            dist=view[5]
            for index,value in [(1,max(8,dist*.32)),(2,max(2150,dist*1.68)),(4,.089 if dist>1120 else .197)]:
                fog.inputs[index].default_value=value
                fog.inputs[index].keyframe_insert('default_value',frame=i)
            ob.data.keyframe_insert('lens',frame=i)
            board.keyframe_insert('hide_render',frame=i)
            for key,rig in cards.items():
                rig.hide_render=key!=name
                rig.keyframe_insert('hide_render',frame=i)
    # Blender 4.5 keeps the camera object and its lens in separate slots of
    # one Action. Preserve the optical easing of the rendered master explicitly.
    def owned_curves(owner):
        ad=owner.animation_data
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    if bag.slot_handle==ad.action_slot_handle:yield from bag.fcurves
    for owner in [scene.node_tree,board,*cards.values()]:
        for curve in owned_curves(owner):
            for k in curve.keyframe_points:k.interpolation='CONSTANT'
    for curve in owned_curves(ob.data):
        for k in curve.keyframe_points:k.interpolation='BEZIER'
    for curve in owned_curves(ob):
        for k in curve.keyframe_points:k.interpolation='LINEAR'
    scene.frame_start=a.start;scene.frame_end=a.end or len(clock)
    report('REEL',a, len(clock),'frames',boundaries)
    if a.timeline:
        scene.frame_set(scene.frame_start);scene.camera=ob;scene.render.fps=a.fps
        scene.name='Cupid-华中科技大学三维校园 · 漫游'
        ob.name='影片主机位 · Film'
        for i,(key,num) in enumerate(boundaries,1):
            label=next(r[2] for r in REEL if r[0]==key)
            scene.timeline_markers.new(f'{i:02} · {label}',frame=num)
        scene['机位切换']='小键盘 0 查看影片相机。共 20 段，时间标记代表切镜。'
        scene.render.filepath='//../output/frames/cam_'
        scene.render.use_overwrite=False
        intro=bpy.data.texts.new('影片工程 · 使用说明')
        intro.write('Cupid-华中科技大学三维校园　洪山主校区\n\n按小键盘 0 进入相机视角。\n时间线为 24 fps，1 至 2328 帧。按时间标记跳转镜头。\n原始场景和建筑相机见 HUST.blend，成片的地名字幕与音乐在后期脚本中合成。\n')
        for owner in bpy.data.screens:
            for area in owner.areas:
                if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/a.timeline),compress=True)
        report('Timeline saved',a.timeline)
        return
    began=time.monotonic()
    def done(sc):
        report('Frame complete',sc.frame_current,'time %.2f'%(time.monotonic()-began))
    bpy.app.handlers.render_write.append(done)
    bpy.ops.render.render(animation=True)
    report('Run complete %.2f'%(time.monotonic()-began))
if __name__=='__main__':render()
