"""Blender 4.5 LTS native scene assembly and still renderer.
Run with blender -b --factory-startup -t 10 --python pipeline/blender_scene.py -- ...
All intermediate files are under the project; one linked prototype per tree form.
"""
from pathlib import Path
import sys, os, math, json, time, argparse, re
from math import sin,cos,radians,pi
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'viewer/data'
WORK=ROOT/'.work'
DELIVER=ROOT/'models'
CAMERAS={
 'axis':(-868,-613,55,-5.65,16,266,38),
 'gate':(-879.2,-750.8,40.75,-6.35,2.1,27.4,42),
 'main':(-854,-555,54,18.,21.,215,38),
 'all':(-322,244,42,-16.,49.,4420,39.5),
 'dorm':(1040,18,33,27,31,258,38),
 'south':(-840,-421,53,-25,36,830,39),
 'east':(770,-243,46,-29,41,1320,40),
 'west':(-1316,-233,42,32,43,1260,41)
}
VIEWS=[]
if (DATA/'views.json').exists():
    VIEWS=json.loads((DATA/'views.json').read_text(encoding='utf-8'))
    CAMERAS.update({p['id']:tuple(p['view']) for p in VIEWS})
def arguments():
    parser=argparse.ArgumentParser()
    parser.add_argument('--files',default='terrain,water,buildings,axis,landmarks,gardens,meadow,sports,roads,bridges,context,details,works,extras,objects,life,flowers')
    parser.add_argument('--trees',default='full',choices=['off','draft','medium','full'])
    parser.add_argument('--output',default='')
    parser.add_argument('--render',default='')
    parser.add_argument('--open',default='')
    parser.add_argument('--prefix',default='test')
    parser.add_argument('--width',type=int,default=1450)
    parser.add_argument('--ratio',type=float,default=1.67)
    parser.add_argument('--samples',type=int,default=10)
    parser.add_argument('--light',default='day')
    parser.add_argument('--exposure',type=float,default=0.)
    parser.add_argument('--camera',default='')
    parser.add_argument('--poses',default='',help='An additional JSON object mapping camera keys to metric poses')
    parser.add_argument('--cpu',action='store_true')
    parser.add_argument('--no-composite',action='store_true')
    parser.add_argument('--world',type=float,default=1.)
    parser.add_argument('--sun',type=float,default=3.7)
    return parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

def report(*a):print('HUST |',*a,flush=True)
def new_collection(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c
def relink(o,dst):
    for old in list(o.users_collection):old.objects.unlink(o)
    dst.objects.link(o)
def import_asset(file,root=DATA):
    before=set(bpy.data.objects)
    t=time.time()
    result=bpy.ops.import_scene.gltf(filepath=str(root/(file+'.glb')),import_pack_images=True,
        merge_vertices=False,import_shading='NORMALS',import_select_created_objects=False,loglevel=40)
    assert 'FINISHED' in result
    objects=[o for o in bpy.data.objects if o not in before]
    report('import',file,len(objects),'objects',round(time.time()-t,2),'seconds')
    return objects

def build_instances(scene,level):
    if level=='off':return
    forms={}
    parent=new_collection('08 · 林木与花园　Planting')
    sources=new_collection('09 · 树种母本　Prototypes')
    sources.hide_render=True;sources.hide_viewport=True
    types=['梧桐','香樟','山林乔木','银杏','雪松','垂柳','玉兰','水杉','枫香','灌木']
    for lod,key in enumerate(['grove','botany'] if level=='full' else ['grove']):
        for obj in import_asset(key):
            if obj.type!='MESH':continue
            code=int(obj.get('form',-1))
            if code<0:continue
            obj.name=types[code//10]+f' · 0{code%10+1} / '+('近景' if lod else '预览')
            forms[(code,lod)]=obj
            relink(obj,sources)
    arr=np.fromfile(DATA/'plants.bin','<f4').reshape(-1,8)
    for code in sorted(set(int(v) for v in arr[:,7])):
        group=arr[arr[:,7]==code]
        if level=='draft':group=group[::3]
        count=len(group);name=types[code//10]+f' · {code%10+1:02d} / {count:,}'
        me=bpy.data.meshes.new(name)
        me.vertices.add(count);me.vertices.foreach_set('co',np.ascontiguousarray(group[:,:3]).ravel())
        s=group[:,4]/12;d=s*group[:,5]
        attrs=[('Tree scale',np.column_stack([d,d,s])),('Tree angle',np.column_stack([s*0,s*0,group[:,3]]))]
        for title,values in attrs:
            att=me.attributes.new(title,'FLOAT_VECTOR','POINT')
            att.data.foreach_set('vector',np.ascontiguousarray(values,dtype='f').ravel())
        me.update();points=bpy.data.objects.new(name,me)
        points['count']=count;points['species_code']=code
        parent.objects.link(points)
        mod=points.modifiers.new(name='树木实例 / Tree instances',type='NODES')
        graph=bpy.data.node_groups.new('种植 · '+name,'GeometryNodeTree')
        mod.node_group=graph
        graph.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        graph.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        def node(typ,x,y):
            n=graph.nodes.new(typ);n.location=x,y;return n
        def link(a,b):graph.links.new(a,b)
        N=node('NodeGroupInput',-750,540);out=node('NodeGroupOutput',360,450)
        inst=node('GeometryNodeInstanceOnPoints',60,470)
        link(N.outputs[0],inst.inputs['Points']);link(inst.outputs['Instances'],out.inputs[0])
        for i,(field,key) in enumerate([('Tree angle','Rotation'),('Tree scale','Scale')]):
            u=node('GeometryNodeInputNamedAttribute',-205,-50-190*i);u.data_type='FLOAT_VECTOR'
            u.inputs['Name'].default_value=field
            link(u.outputs['Attribute'],inst.inputs[key])
        def target(lod):
            o=node('GeometryNodeObjectInfo',-760,310-250*lod)
            o.inputs['Object'].default_value=forms[(code,lod)]
            o.inputs['As Instance'].default_value=False
            return o.outputs['Geometry']
        if level=='full':
            switch=node('GeometryNodeSwitch',-218,318);switch.input_type='GEOMETRY'
            isvp=node('GeometryNodeIsViewport',-470,471)
            link(isvp.outputs[0],switch.inputs['Switch'])
            link(target(0),switch.inputs['True']);link(target(1),switch.inputs['False'])
            link(switch.outputs[0],inst.inputs['Instance'])
        else:link(target(0),inst.inputs['Instance'])
    report('Vegetation',level,len(forms),'linked forms',len(arr),'points')
def build_layout(key,parent):
    # One instance-on-points modifier per prototype. Named attributes store the
    # individual Euler rotations and scales, and the points remain editable.
    sources=new_collection({'objects':'街道设施','life':'尺度人物','flowers':'花海'}[key]+' · 隐藏原型',parent)
    sources.hide_viewport=True;sources.hide_render=True
    arr=np.fromfile(WORK/(key+'_layout.bin'),'<f4').reshape(-1,10)
    groups={}
    labels={'cycle':'自行车与电动车','vehicle':'汽车与循环车','street':'路灯与街道家具','bloom':'花床 · 六月'}
    labels.update({'hvac':'空调外机与安装托架','grasses':'林下与水岸地被','students':'行人与骑行者'})
    for ob in import_asset(key+'_library',WORK):
        if ob.type!='MESH' or ob.get('form') is None:continue
        code=int(ob['form']);group=ob.get('group','street')
        if group not in groups:groups[group]=new_collection(labels[group],parent)
        subset=arr[arr[:,9]==code]
        n=len(subset)
        relink(ob,sources)
        name=ob.name+f' / {n:,}'
        data=bpy.data.meshes.new(name)
        data.vertices.add(n)
        data.vertices.foreach_set('co',np.ascontiguousarray(subset[:,:3]).ravel())
        for att,vals in [('Rotate',subset[:,3:6]),('Size',subset[:,6:9])]:
            attr=data.attributes.new(att,'FLOAT_VECTOR','POINT')
            attr.data.foreach_set('vector',np.ascontiguousarray(vals).ravel())
        data.update()
        pts=bpy.data.objects.new(name,data)
        groups[group].objects.link(pts)
        pts['count']=n;pts['prototype']=ob.name
        mod=pts.modifiers.new(name='按点布置',type='NODES')
        graph=bpy.data.node_groups.new('布置 · '+name,'GeometryNodeTree');mod.node_group=graph
        graph.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        graph.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        def node(t,x,y):
            a=graph.nodes.new(t);a.location=x,y;return a
        link=graph.links.new
        N=node('NodeGroupInput',-445,440);out=node('NodeGroupOutput',332,394)
        inst=node('GeometryNodeInstanceOnPoints',53,390)
        link(N.outputs[0],inst.inputs['Points']);link(inst.outputs['Instances'],out.inputs[0])
        obj=node('GeometryNodeObjectInfo',-498,221)
        obj.inputs['Object'].default_value=ob;obj.inputs['As Instance'].default_value=False
        link(obj.outputs['Geometry'],inst.inputs['Instance'])
        for i,(attr,target) in enumerate([('Rotate','Rotation'),('Size','Scale')]):
            a=node('GeometryNodeInputNamedAttribute',-236,66-i*161);a.data_type='FLOAT_VECTOR'
            a.inputs['Name'].default_value=attr;link(a.outputs['Attribute'],inst.inputs[target])
    report('Scatter',key,len(arr),'instances')

def group_materials():
    mats={};images={}
    for mat in list(bpy.data.materials):
        key=re.sub(r'\.\d{3}$','',mat.name)
        if key in mats:
            mat.user_remap(mats[key])
            bpy.data.materials.remove(mat)
            continue
        mats[key]=mat
        if not mat.use_nodes:continue
        graph=mat.node_tree
        principled=next((n for n in graph.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not principled:continue
        if key.startswith(('Leaf','Bloom','Fence','Sign_')):
            # Use an explicit alpha threshold, avoiding a long chain of translucent
            # bounces in the thousands of overlapping leaf clusters on the hill.
            alpha=principled.inputs['Alpha']
            if alpha.is_linked:
                first=alpha.links[0].from_socket
                cut=graph.nodes.new('ShaderNodeMath');cut.operation='GREATER_THAN'
                cut.inputs[1].default_value=.39;cut.location=principled.location+Vector((-235,-340))
                graph.links.new(first,cut.inputs[0]);graph.links.new(cut.outputs[0],alpha)
            if key.startswith(('Leaf','Bloom')):
                principled.inputs['Roughness'].default_value=.72
                principled.inputs['Specular IOR Level'].default_value=.21
                col=principled.inputs['Base Color']
                if col.is_linked:
                    graph.links.new(col.links[0].from_socket,principled.inputs['Emission Color'])
                    principled.inputs['Emission Strength'].default_value=.077
        if key=='Water':
            principled.inputs['Roughness'].default_value=.185
            principled.inputs['Metallic'].default_value=.22
            principled.inputs['Coat Weight'].default_value=.38
            principled.inputs['Coat Roughness'].default_value=.115
            # Wind ripple wavelengths in scene metres. Two separate noise
            # bands break up the repeated UV tile across the larger lakes.
            n=graph.nodes;l=graph.links
            for node in n:
                if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.165
            coord=n.new('ShaderNodeNewGeometry');coord.location=(-1310,-670)
            rate=n.new('ShaderNodeVectorMath');rate.operation='MULTIPLY'
            rate.inputs[1].default_value=(.64,1.59,.8);rate.location=(-1075,-733)
            l.new(coord.outputs['Position'],rate.inputs[0])
            surf=principled.inputs['Normal']
            for k,(freq,height,weight)in enumerate([(.081,.157,.39),(1.83,.018,.355)]):
                ripple=n.new('ShaderNodeTexNoise');ripple.location=(-836,-591-k*370)
                ripple.inputs['Scale'].default_value=freq;ripple.inputs['Detail'].default_value=3.2
                ripple.inputs['Roughness'].default_value=.64
                l.new(rate.outputs[0],ripple.inputs['Vector'])
                bump=n.new('ShaderNodeBump');bump.location=(-579+k*242,-650)
                bump.inputs['Distance'].default_value=height;bump.inputs['Strength'].default_value=weight
                l.new(ripple.outputs['Fac'],bump.inputs['Height'])
                if surf.is_linked:l.new(surf.links[0].from_socket,bump.inputs['Normal'])
                l.new(bump.outputs[0],surf)
            for node in n:
                if node.type=='TEX_IMAGE' and node.image and node.image.colorspace_settings.name=='sRGB':
                    # Dampen periodic dark corners visible from a high camera.
                    outgoing=[q.to_socket for q in node.outputs['Color'].links]
                    avg=n.new('ShaderNodeMixRGB');avg.location=(node.location.x+255,node.location.y)
                    avg.inputs[0].default_value=.825;avg.inputs[2].default_value=(.561,.676,.695,1.)
                    l.new(node.outputs['Color'],avg.inputs[1])
                    for link in outgoing:l.new(avg.outputs[0],link)
        if key=='Glazing':
            principled.inputs['Roughness'].default_value=.18
            principled.inputs['Metallic'].default_value=.29
            principled.inputs['Coat Weight'].default_value=.36
            principled.inputs['Coat Roughness'].default_value=.12
    # Only collapse images when names, lengths and packed contents are identical.
    for image in list(bpy.data.images):
        if not image.packed_file:continue
        k=(re.sub(r'\.\d{3}$','',image.name),image.packed_file.size,image.colorspace_settings.name)
        if k in images and images[k].packed_file.data==image.packed_file.data:
            image.user_remap(images[k]);bpy.data.images.remove(image);continue
        images[k]=image
    report('Materials',len(mats),'images',len(images))

def world(scene,a):
    w=scene.world or bpy.data.worlds.new('East Lake · daylight');scene.world=w
    w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;n.clear()
    def node(typ,x,y):
        v=n.new(typ);v.location=x,y;return v
    out=node('ShaderNodeOutputWorld',560,20)
    bg=node('ShaderNodeBackground',265,0)
    tex=node('ShaderNodeTexEnvironment',-290,110)
    key='day' if a.light=='day' else 'afternoon'
    image=next((i for i in bpy.data.images if i.name==key+'.hdr'),None)
    if image is None:
        image=bpy.data.images.load(str(ROOT/'sources/cc0'/(key+'.hdr')),check_existing=True)
        if not image.packed_file:image.pack()
        image.filepath_raw='//../sources/cc0/'+key+'.hdr'
    tex.image=image
    mp=node('ShaderNodeMapping',-600,140)
    inp=node('ShaderNodeTexCoord',-890,113)
    mp.inputs['Rotation'].default_value[2]=-.77 if a.light=='day' else -1.5
    l.new(inp.outputs['Generated'],mp.inputs['Vector']);l.new(mp.outputs[0],tex.inputs['Vector'])
    soft=node('ShaderNodeVectorMath',14,75);soft.operation='MINIMUM';soft.inputs[1].default_value=(6.8,6.8,6.8)
    l.new(tex.outputs[0],soft.inputs[0]);l.new(soft.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=a.world
    l.new(bg.outputs[0],out.inputs[0])
    sun=next((o for o in bpy.data.objects if o.name=='武汉 · 阳光'),None)
    if sun is None:
        sd=bpy.data.lights.new('Campus Sun','SUN')
        sun=bpy.data.objects.new('武汉 · 阳光',sd);scene.collection.objects.link(sun)
    sun.data.energy=a.sun
    alt,az=(47, -38) if key=='day' else (24,-59)
    sun.data.angle=radians(1.67 if key=='day' else 1.95)
    sun.data.color=(1.,.902,.767) if key=='day' else (1.,.695,.44)
    u=Vector((sin(radians(az))*cos(radians(alt)),-cos(radians(az))*cos(radians(alt)),sin(radians(alt))))
    sun.location=u*2200
    sun.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler()
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=a.exposure
    scene.render.film_transparent=False
def studio(scene):
    # Neutral surface below the plinth gives a contact shadow in aerial views.
    # Kept separate from all georeferenced site geometry.
    board=new_collection('14 · 沙盘衬底')
    me=bpy.data.meshes.new('Exhibition board')
    me.from_pydata([(-13000,-13000,-.27),(13000,-13000,-.27),(13000,13000,-.27),(-13000,13000,-.27)],[],[(0,1,2,3)])
    o=bpy.data.objects.new('沙盘衬底',me);board.objects.link(o)
    mat=bpy.data.materials.new('月白 · 展台');mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.58,.615,.546,1)
    p.inputs['Roughness'].default_value=.88
    # A faint 100 m / 500 m metric grid on the studio table only. It is
    # outside the site mesh and can be turned off with the board collection.
    n=mat.node_tree.nodes;l=mat.node_tree.links
    point=n.new('ShaderNodeNewGeometry');point.location=(-1390,70)
    split=n.new('ShaderNodeSeparateXYZ');split.location=(-1170,80)
    l.new(point.outputs['Position'],split.inputs[0])
    mix=None
    for j,(spacing,width,strength) in enumerate([(100.,1.29,.039),(500.,2.44,.051)]):
        mask=n.new('ShaderNodeMath');mask.operation='MAXIMUM';mask.location=(-518,410-610*j)
        for i in range(2):
            y=523-610*j-i*250
            frac=n.new('ShaderNodeMath');frac.operation='FLOORED_MODULO';frac.location=(-962,y)
            l.new(split.outputs[i],frac.inputs[0]);frac.inputs[1].default_value=spacing
            edge=n.new('ShaderNodeMath');edge.operation='LESS_THAN';edge.location=(-746,y)
            l.new(frac.outputs[0],edge.inputs[0]);edge.inputs[1].default_value=width
            l.new(edge.outputs[0],mask.inputs[i])
        m=n.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.location=(-306+j*225,285-377*j)
        l.new(mask.outputs[0],m.inputs[0])
        if mix:l.new(mix.outputs[0],m.inputs[1])
        else:m.inputs[1].default_value=(.577,.607,.564,1)
        m.inputs[2].default_value=(1-strength,1-strength,1-strength,1)
        mix=m
    l.new(mix.outputs[0],p.inputs['Base Color'])
    o['参照格']='细线 100 米，粗线 500 米，显示板不计入地形'
    mat.diffuse_color=(.511,.526,.496,1)
    o.data.materials.append(mat);o.hide_select=True
    o.hide_viewport=True

def bounce_for_still(scene,key,a):
    # The shaded portals have a much lower incident light level than the open
    # plaza. A large photographic fill and a per-shot exposure preserve detail
    # without altering the sun in the metric model or the other views.
    scene.view_settings.exposure=a.exposure
    name='近景柔光板'
    ob=bpy.data.objects.get(name)
    if ob:ob.hide_render=True
    setup={
      'qingnian':((-1193.35,-363.33,43.4),(-1194.4,-357.46,40.78),157.,6.9,2.14),
      'huxi':((970.22,348.05,25.41),(971.48,342.65,22.62),182.,6.8,.55),
      'truss':((-864.6,-322.7,52.92),(-868.,-349.,45.),1280.,16.57,.31),
      'reading':((-970.68,-223.8,56.31),(-1004.,-220.,47.8),1430.,20.,.28)
    }
    if key in ('avenue','huazhong','hongmian','zuiwan'):
        cam=scene.camera
        p=cam.location.copy()
        tgt=p+cam.rotation_euler.to_matrix()@Vector((0,0,-13.))
        setup[key]=(p+Vector((-.66,.17,4.01)),tgt,389.,11.26,
                    {'avenue':.51,'huazhong':.61,'hongmian':1.18,'zuiwan':1.38}[key])
    if key not in setup:return
    loc,tgt,power,size,exp=setup[key]
    if not ob:
        ob=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));scene.collection.objects.link(ob)
    ob.hide_render=False;ob.location=loc
    ob.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    ob.data.shape='DISK';ob.data.size=size;ob.data.energy=power;ob.data.color=(1.,.976,.918)
    scene.view_settings.exposure=a.exposure+exp

def camera(scene,key,view,parent=None):
    x,y,z,az,el,dist,fovy=view
    name='镜头 · '+key
    ob=bpy.data.objects.get(name)
    if not ob:ob=next((v for v in scene.objects if v.type=='CAMERA' and v.get('view_key')==key),None)
    if not ob:
        data=bpy.data.cameras.new(name)
        ob=bpy.data.objects.new(name,data);(parent or scene.collection).objects.link(ob)
    eye=Vector((dist*sin(radians(az))*cos(radians(el)),-dist*cos(radians(az))*cos(radians(el)),dist*sin(radians(el))))
    ob.location=Vector((x,y,z))+eye;ob.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
    ob.data.clip_start=.12;ob.data.clip_end=15000.
    ob.data.sensor_fit='VERTICAL';ob.data.sensor_height=24.
    ob.data.lens=12/math.tan(radians(fovy)/2)
    ob.data.dof.focus_distance=dist;ob.data.dof.use_dof=False
    if bpy.data.objects.get('沙盘衬底'):bpy.data.objects['沙盘衬底'].hide_render=(dist<310 or el<15)
    ref=next((p for p in VIEWS if p['id']==key),None)
    if ref:
        ob['标题']=ref['title']
        ob['画面说明']=ref['note']
    scene.camera=ob
    return ob
def compose(scene,dist):
    scene.use_nodes=True
    tree=scene.node_tree;tree.nodes.clear();n=tree.nodes;l=tree.links
    layers=n.new('CompositorNodeRLayers');layers.location=(-640,170)
    bpy.context.view_layer.use_pass_z=True
    # Atmospheric perspective uses camera distance, leaving the near buildings clean.
    fog=n.new('CompositorNodeMapRange');fog.location=(-390,-60)
    fog.inputs[1].default_value=max(8,dist*.32);fog.inputs[2].default_value=max(2150,dist*1.68)
    fog.inputs[3].default_value=0.;fog.inputs[4].default_value=.089 if dist>1120 else .197
    fog.use_clamp=True;l.new(layers.outputs['Depth'],fog.inputs[0])
    mix=n.new('CompositorNodeMixRGB');mix.location=(-70,185);mix.inputs[2].default_value=(.46,.60,.74,1)
    l.new(fog.outputs[0],mix.inputs[0]);l.new(layers.outputs['Image'],mix.inputs[1])
    out=n.new('CompositorNodeComposite');out.location=(220,180);l.new(mix.outputs[0],out.inputs[0])
def device_settings(scene,a):
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    if not a.cpu:
        pref=bpy.context.preferences.addons['cycles'].preferences
        for typ in ('OPTIX','CUDA'):
            try:
                pref.compute_device_type=typ
                devices=pref.get_devices_for_type(typ)
                if not any(v.type==typ for v in devices):continue
                for v in devices:v.use=v.type==typ
                scene.cycles.device='GPU'
                report('Cycles',typ,','.join(v.name for v in devices if v.use));break
            except Exception as ex:report(typ,ex)
    scene.cycles.samples=a.samples
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.023
    scene.cycles.max_bounces=5;scene.cycles.transparent_max_bounces=10
    scene.cycles.transmission_bounces=3;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.cycles.sample_clamp_indirect=6
    scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu=not a.cpu
    scene.render.resolution_x=a.width;scene.render.resolution_y=int(a.width/a.ratio)
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.compression=36
    scene.render.use_persistent_data=True
    scene.render.filepath='//renders/hust_'
    scene.render.use_file_extension=True
    scene.render.use_overwrite=True
def save_view(scene):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.overlay.show_overlays=False;v.clip_start=.15;v.clip_end=24000
            v.shading.type='SOLID';v.shading.color_type='VERTEX'
            v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
            v.shading.show_shadows=True
            r3=v.region_3d
            r3.view_location=(-325.,158.,36.)
            r3.view_distance=3590
            r3.view_rotation=Euler((radians(44.),0.,radians(-14.)),'XYZ').to_quaternion()
    bpy.ops.object.select_all(action='DESELECT')

def viewport_palette():
    """Separate, lightweight workbench colours. Leave the PBR graph and the
    original linear glTF colours untouched for material preview and renders."""
    texture={}
    for mat in bpy.data.materials:
        if not mat.use_nodes:continue
        for n in mat.node_tree.nodes:
            if n.type=='VERTEX_COLOR' and not n.layer_name:
                n.layer_name='Color'
            if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB':
                texture[mat.name]=n.image
    count=0
    for m in bpy.data.meshes:
        n=len(m.loops);uv=m.uv_layers.active
        if not n or not uv or 'Color' not in m.color_attributes:continue
        names=[mat.name if mat else '' for mat in m.materials]
        active=any(s.startswith(('Facade_','Land_')) or s in ('SunField','GrassLeaf','Turf','StoneWalk','Asphalt','CampusAsphalt','StreetTile') for s in names)
        if not active:continue
        base=m.color_attributes['Color']
        if base.domain!='CORNER':continue
        a=np.empty((n,4),'f');base.data.foreach_get('color',a.ravel())
        mats=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',mats)
        lengths=np.empty(len(m.polygons),'i');m.polygons.foreach_get('loop_total',lengths)
        ids=np.repeat(mats,lengths)
        vec=np.empty((n,2),'f');uv.data.foreach_get('uv',vec.ravel())
        for j,name in enumerate(names):
            mask=ids==j
            if name.startswith('Facade_'):
                # Mean colour by facade family is preferable to sampling the
                # same texel at the corners of the large, repeated window bays.
                palette={'dorm':(.63,.57,.48),'warmdorm':(.61,.421,.331),'stone':(.642,.595,.48),
                    'brick':(.39,.083,.052),'modern':(.54,.55,.514),'cream':(.64,.51,.38),
                    'highrise':(.63,.57,.49),'house':(.45,.33,.226),'east9':(.77,.772,.699),
                    'glass':(.21,.29,.31),'limestone':(.57,.41,.27),'graphite':(.35,.39,.40),
                    'heritage':(.43,.207,.168)}
                a[mask,:3]*=palette.get(name[7:],(.563,.531,.456))
            elif name.startswith('Land_') or name in ('SunField','GrassLeaf'):
                img=texture.get(name)
                if not img:continue
                w,h=img.size
                data=np.empty(w*h*4,'f');img.pixels.foreach_get(data);data=data.reshape((h,w,4))
                st=vec[mask]
                ix=np.clip((st[:,0]*w).astype('i'),0,w-1) if name.startswith('Land_') else ((st[:,0]%1)*w).astype('i')%w
                iy=np.clip((st[:,1]*h).astype('i'),0,h-1) if name.startswith('Land_') else ((st[:,1]%1)*h).astype('i')%h
                a[mask,:3]*=data[iy,ix,:3]
                del data
            elif name=='CampusAsphalt':a[mask,:3]*=.688
            elif name=='StreetTile':a[mask,:3]*=.743
        preview=m.color_attributes.new(name='Campus preview',type='BYTE_COLOR',domain='CORNER')
        preview.data.foreach_set('color',a.ravel())
        attrs=list(m.color_attributes.keys())
        m.color_attributes.active_color_index=attrs.index('Campus preview')
        m.color_attributes.render_color_index=attrs.index('Color')
        count+=1
    report('Saved a solid-preview palette for',count,'meshes')

def bookmarks(scene):
    scene.frame_start=1;scene.frame_end=len(VIEWS)
    for i,view in enumerate(VIEWS,1):
        c=bpy.data.objects.get('镜头 · '+view['id'])
        if c is None:continue
        name='%02d  %s'%(i,view['title'])
        marker=scene.timeline_markers.new(name,frame=i);marker.camera=c
        c.name='镜头 · '+name
        c['view_key']=view['id']
        c.data.name=name
    scene.frame_set(1)
    scene['机位切换']='时间线每帧对应一处取景。数字小键盘 0 进入相机视角，用左右键切换。'
    notes=bpy.data.texts.new('Cupid · 场景说明')
    notes.write('Cupid-华中科技大学三维校园　洪山主校区\n\n米制场景。局部坐标原点 114.417°E, 30.517°N，X 向东，Y 向北，Z 向上。\n建筑物按区分组。植被、花田与设施由实例构成。\n初始为简化实体色彩，材质和光照可由 Cycles 渲染查看。\n按小键盘 0 进入相机，左右键切换机位。\n如需自由编辑摄像机，请先解绑或删除相应时间标记。\n\n')
    notes.write('\n'.join('%02d　%s　%s'%(i,p['title'],p['note']) for i,p in enumerate(VIEWS,1)))
    notes.write('\n\n© OpenStreetMap contributors · ODbL. GBA · Zhu et al., CC BY-NC 4.0.\n数据来源与许可见 sources/README.md。\n')
def travel_guides(scene):
    # Expose the same metre-space paths and equirectangular cameras used by
    # the browser. The paths have zero bevel and never enter still renders.
    sys.path.insert(0,str(ROOT/'pipeline'))
    from panorama import STATIONS
    globes=new_collection('00b · 全景机位　Panoramas')
    paths=new_collection('00c · 漫游曲线　Camera rails')
    info=bpy.data.texts.get('Cupid · 场景说明')
    info.write('\n全景机位\n在独立帧中使用全景相机时，请解绑时间线机位，并使用 2∶1 渲染尺寸。\n')
    for i,(key,title,x,y,z,heading,pitch,exp) in enumerate(STATIONS,1):
        label=f'全景 · {i:02}　{title}'
        data=bpy.data.cameras.new(label)
        data.type='PANO';data.panorama_type='EQUIRECTANGULAR'
        data.clip_start=.075;data.clip_end=15000.
        cam=bpy.data.objects.new(label,data);globes.objects.link(cam)
        cam.location=(x,y,z)
        cam.rotation_euler=Euler((math.pi/2,0,-math.radians(heading)),'XYZ')
        cam['station_key']=key;cam['方位角']=float(heading);cam['浏览初始仰角']=float(pitch)
        cam['相对曝光修正']=float(exp)
        info.write(f'{i:02}　{title}\n')
    routes=json.loads((DATA/'walks.json').read_text(encoding='utf8'))
    info.write('\n漫游导轨\n曲线采用沿路地面上方 3.33 米的低空视高。可对相机添加跟随路径约束，或编辑曲线控制点。\n')
    for i,r in enumerate(routes,1):
        label=f'路径 · {i:02}　'+r['title']
        curve=bpy.data.curves.new(label,'CURVE');curve.dimensions='3D';curve.use_path=True
        curve.path_duration=round(r['length']/11*24);curve.twist_mode='Z_UP'
        rail=curve.splines.new('POLY')
        rail.points.add(len(r['pts'])-1)
        coords=np.array([[x,y,z+3.33,1.]for x,y,z in r['pts']],dtype='f')
        rail.points.foreach_set('co',coords.ravel())
        ob=bpy.data.objects.new(label,curve);paths.objects.link(ob)
        ob['rail_key']=r['key'];ob['长度_米']=r['length'];ob['说明']=r['note']
        ob.hide_render=True;ob.color=(.76,.32,.07,1.)
        info.write(f"{i:02}　{r['title']}　{r['length']:.1f} m\n")
    bpy.context.view_layer.update()
    for ob in paths.objects:ob.hide_set(True)
    scene['全景机位数']=len(STATIONS);scene['漫游导轨数']=len(routes)
def recenter(obj):
    # Per-building pivots make moving a single wing in the editor predictable.
    if obj.type!='MESH' or obj.parent or obj.get('layer') not in ('architecture','landmark'):return
    bb=np.asarray(list(obj.bound_box))
    origin=Vector(((bb[:,0].min()+bb[:,0].max())*.5,(bb[:,1].min()+bb[:,1].max())*.5,float(obj.get('base',bb[:,2].min()))))
    obj.data.transform(Matrix.Translation(-origin));obj.location+=origin

def assemble(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='Cupid-华中科技大学三维校园'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene['coordinates']='WGS84 local azimuthal equidistant · 114.417° E / 30.517° N · X east Y north Z up · metres'
    scene['credit']='© OpenStreetMap contributors | GBA · Zhu et al. | Copernicus DEM | Sentinel-2 | Meta/WRI | Poly Haven | see project credits'
    title={'terrain':'01 · 喻家山与基底','water':'02 · 湖塘与河道','buildings':'03 · 建筑群','axis':'04 · 南大门中轴','landmarks':'05 · 重点建筑','sports':'06 · 体育场地','roads':'07 · 道路与桥梁','details':'10 · 街道设施','context':'11 · 周边参照'}
    title.update({'bridges':'07b · 桥梁与高架','gardens':'08b · 园林与雕塑','meadow':'08c · 西十二楼花田','flowers':'08d · 毕业花海','objects':'10b · 校园设施与车辆','works':'12 · 其他场地','extras':'13 · 局部细节'})
    title.update({'life':'10c · 人物与骑行者'})
    for name in a.files.split(','):
        parent=new_collection(title.get(name,name))
        if name in ('objects','flowers','life'):
            build_layout(name,parent)
            continue
        areas={}
        for o in import_asset(name):
            key=o.get('zone','')
            if key:
                if key not in areas:areas[key]=new_collection(key+' · '+name,parent)
                relink(o,areas[key])
            else:relink(o,parent)
    bpy.context.view_layer.update()
    for obj in list(bpy.data.objects):recenter(obj)
    build_instances(scene,a.trees)
    group_materials()
    viewport_palette()
    studio(scene)
    parent=new_collection('00 · 机位　Cameras')
    for k,v in CAMERAS.items():camera(scene,k,v,parent)
    camera(scene,'all',CAMERAS['all'])
    bookmarks(scene)
    travel_guides(scene)
    world(scene,a);device_settings(scene,a)
    if not a.no_composite:compose(scene,4340)
    save_view(scene)
    return scene
def main():
    a=arguments()
    if a.poses:
        CAMERAS.update(json.loads((ROOT/a.poses).read_text(encoding='utf-8')))
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.temporary_directory=str(WORK/'tmp')
    if a.open:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/a.open))
        scene=bpy.context.scene
        device_settings(scene,a);world(scene,a)
    else:scene=assemble(a)
    if a.output:
        dst=ROOT/a.output
        report('Writing scene',dst)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
        report('Saved native file',dst.stat().st_size)
    if a.camera:
        CAMERAS['custom']=tuple(float(k) for k in a.camera.split(','))
        a.render='custom'
    if a.render=='views':a.render=','.join(p['id'] for p in VIEWS)
    if a.render:scene.timeline_markers.clear()
    for key in filter(bool,a.render.split(',')):
        spec=CAMERAS[key];camera(scene,key,spec)
        bounce_for_still(scene,key,a)
        if a.no_composite:scene.use_nodes=False
        else:compose(scene,spec[5])
        output=ROOT/'.work/plates'/f'{a.prefix}_{key}.png'
        if a.prefix in ('print','ultra') and key in [v['id'] for v in VIEWS]:
            idx=next(i for i,v in enumerate(VIEWS,1) if v['id']==key)
            output=ROOT/'output'/('8K' if a.prefix=='ultra' else '4K')/f'{idx:02}_{key}.png'
        output.parent.mkdir(exist_ok=True,parents=True)
        scene.render.filepath=str(output.resolve())
        report('Rendering',key,scene.render.filepath)
        bpy.ops.render.render(write_still=True)
        report('Finished',key)
if __name__=='__main__':main()
