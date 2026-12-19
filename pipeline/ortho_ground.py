"""North-up true parallel campus image. Run inside Blender with the packed scene.
Each of the 4 x 4 frames covers 944 x 704 m, plus a 32 px guard band.
"""
from pathlib import Path
import bpy,sys,time,math,argparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pipeline'))
from blender_scene import device_settings,world,report
parser=argparse.ArgumentParser()
parser.add_argument('--samples',type=int,default=18)
parser.add_argument('--cpu',action='store_true')
parser.add_argument('--resume',action='store_true')
parser.add_argument('--open',default='models/HUST.blend')
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
a.width=3840;a.ratio=4/3;a.light='day';a.exposure=.17;a.sun=3.7;a.world=1.12
folder=ROOT/'.work/tiles'
folder.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.temporary_directory=str(ROOT/'.work/tmp')
bpy.ops.wm.open_mainfile(filepath=str(ROOT/a.open))
sc=bpy.context.scene
sc.timeline_markers.clear()
world(sc,a);device_settings(sc,a)
sc.use_nodes=False;sc.render.use_compositing=False
sc.cycles.max_bounces=4;sc.cycles.adaptive_threshold=.032
sc.render.image_settings.compression=8
sc.render.resolution_x=3840;sc.render.resolution_y=2880
sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1
sc.render.use_border=False
sc.render.use_stamp=False
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
data=bpy.data.cameras.new('正射 0.25 米')
ob=bpy.data.objects.new('校园正射分幅',data);sc.collection.objects.link(ob)
ob.rotation_euler=(0,0,0);data.type='ORTHO';data.ortho_scale=960.
data.clip_start=1;data.clip_end=7500;data.sensor_fit='HORIZONTAL'
sc.camera=ob
start=time.monotonic()
for j in (2,1,3,0):
    for i in (1,2,0,3):
        name=f'r{j}c{i}'
        destination=folder/(name+'.png')
        if a.resume and destination.exists()and destination.stat().st_size>30000:continue
        ob.location=(-2208+(i+.5)*944,1760-(j+.5)*704,830.)
        sc.render.filepath=str(destination)
        report('TILE',name,*ob.location)
        bpy.ops.render.render(write_still=True)
        report('READY',name,destination.stat().st_size,round(time.monotonic()-start,2))
report('COMPLETE')
