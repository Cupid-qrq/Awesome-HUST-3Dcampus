"""Photograph the exported binary STL in a virtual studio at its physical scale.
This render is deliberately independent of the textured campus scene.
"""
from pathlib import Path
import sys,math,argparse
import bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--width',type=int,default=2100)
p.add_argument('--samples',type=int,default=22)
p.add_argument('--draft',action='store_true')
p.add_argument('--detail',action='store_true')
p.add_argument('--key',type=float,default=.37)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.temporary_directory=str(root/'.work/tmp')
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='MILLIMETERS'
s.render.engine='CYCLES'
s.cycles.samples=a.samples
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=3;s.cycles.use_denoising=True
s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*.625)
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=0.
s.world=bpy.data.worlds.new('Studio')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.545,.644,.834,1);bg.inputs[1].default_value=.25
def finish(name,rgb,rough=.86,noise=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    tree=m.node_tree;b=tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rough
    if noise:
        n=tree.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=1.65
        co=tree.nodes.new('ShaderNodeTexCoord')
        tree.links.new(co.outputs['Object'],n.inputs['Vector'])
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.000048
        tree.links.new(n.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],b.inputs['Normal'])
    return m
raw=np.fromfile(root/'models/HUST-Relief.stl',dtype=np.dtype([('norm','<f4',(3,)),('tri','<f4',(3,3)),('attr','<u2')]),offset=84)
v=raw['tri'].reshape(-1,3).astype('f')
v[:,:2]-=(v[:,:2].max(0)+v[:,:2].min(0))*.5;v*=.001
mesh=bpy.data.meshes.new('Printable envelope')
mesh.from_pydata(v.tolist(),[],np.arange(len(v)).reshape(-1,3).tolist());mesh.update()
ob=bpy.data.objects.new('Campus 1 to 15000',mesh)
s.collection.objects.link(ob)
ob.data.materials.append(finish('Chalk',(.82,.775,.662),.76,5580))
bpy.ops.mesh.primitive_plane_add(size=10.,location=(0,0,-.000038))
bpy.context.object.data.materials.append(finish('Slate',(.038,.076,.069),.87,6410))
def light(name,pt,pow,size,colour):
    d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d)
    s.collection.objects.link(o);o.location=pt
    d.energy=pow*a.key;d.color=colour;d.shape='DISK';d.size=size
    o.rotation_euler=(-Vector(pt)).to_track_quat('-Z','Y').to_euler()
light('Glancing light',(-.445,.136,.143),10.4,.069,(1.,.892,.728))
light('Bounce',(.23,-.18,.28),1.07,.34,(.738,.843,1.))
light('Rim',(.19,.28,.157),.826,.12,(.898,.96,1.))
cam=bpy.data.objects.new('Studio lens',bpy.data.cameras.new('Studio lens'));s.collection.objects.link(cam)
s.camera=cam
cam.data.clip_start=.001;cam.data.clip_end=10
az,el=(-14.,51.)if not a.detail else(22.,27.)
u=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))))
q=(-u).to_track_quat('-Z','Y')
cam.rotation_euler=q.to_euler();cam.data.type='ORTHO'
def place():
    if a.detail:
        focus=Vector((-.032,-.049,.004));cam.data.ortho_scale=.078
        cam.location=focus+u*.41
        return
    local=v@np.asarray(q.to_matrix())
    span=local.max(0)-local.min(0)
    mid=(local.max(0)+local.min(0))*.5
    cam.data.ortho_scale=max(span[0],span[1]*1.6)*1.14
    cam.location=(q@Vector(mid))+u*.52
place()
output=root/('.work' if a.draft else 'output')
s.render.filepath=str(output/('HUST-Relief'+('-Detail'if a.detail else'')+'.png'))
bpy.ops.render.render(write_still=True)
