"""Ground transport network, path surfaces and road markings."""
from drape import *
from shapely.ops import substring
from collections import defaultdict
from scipy.spatial import cKDTree
import time
TERRACE={'w110398904','w110398905','w110398906','w110398907','w103495762','w1030022057','w838111741','w1500333579','w1593939054','w1593939055'}
CROSS_IDS={'w98831426','w456191661','w1593939047','w1593939050'}
CROSS=Frame(348.45,6.2,-.3385,28.72)
BRIDGE_RESERVE=CROSS.rect(0,0,50,65)
BRIDGE_WATER={'w1228689183','w1228689184','w1228689185'}
WALKOVER={'w1069008991','w1069008992','w1069008993'}
HIGH={'w492711256','w492711257','w492711259','w607689467'}
LOWER={'w102160875','w1012527766','w478977155'}
AX=axis_frame()
FRONT=AX.rect(0,-120.5,73,11.95).union(AX.rect(0,-52,41.51,142.3))
AXIS_LAWN=AX.rect(0,-52,45,145)
SKIP_ID=TERRACE|HIGH|BRIDGE_WATER|CROSS_IDS|WALKOVER
ASPHALT=.085
FOOT=.119
TARMAC='888b89'
ROAD_WHITE='e1ded1'
WARM='cdac58'

def overpass(f):
    return f.id in SKIP_ID or f.get('bridge')=='viaduct'

def groundpath(f):
    if f.id in LOWER:return True
    return not(overpass(f) or is_bridge(f) or f.get('highway')=='platform')

def trimgrade(f,ls):
    if fastway(f) and ls.intersects(BRIDGE_RESERVE):return ls.difference(BRIDGE_RESERVE)
    return ls

def roadarea(f,g,extra=0,end=1):
    return g.buffer(rdwidth(f)*.5+extra,quad_segs=3,join_style=1,cap_style=end,mitre_limit=1.7)

def combine(a):
    return shapely.union_all(a,grid_size=.004).simplify(.084).buffer(0)

def omit_sport(g):
    # Active surfaces are kept bare where a campus service road abuts a field.
    p=unary_union([Polygon(f.g.exterior) for f in g.c.fields]+[v.g for v in [*g.c.pitches,*g.c.minifoot]])
    return p

def buffers(g,hard):
    groups=defaultdict(list);start=time.monotonic()
    c=g.c;s=c.s
    for f in c.roads:
        if not groundpath(f):continue
        ls=trimgrade(f,f.g)
        if ls.is_empty:continue
        if f.get('highway')=='steps':
            groups['steps'].append(roadarea(f,ls,.046))
            continue
        if path(f):
            kind='path' if f.get('highway')=='path' and (f.p[1]>400 or f.get('surface') in ('dirt','unpaved')) else 'foot'
            if f.get('highway')=='cycleway':kind='cycle'
            groups[kind].append(roadarea(f,ls))
        else:
            groups['drive' if fastway(f) else 'road' if street(f) or rdwidth(f)>6.49 else 'service'].append(roadarea(f,ls))
            if fastway(f) or street(f):
                groups['margin'].append(roadarea(f,ls,roadmargin(f)))
    for item in hard.stack:
        if item.kind=='plaza' and item.width>0:groups['foot'].append(item.g.buffer(item.width*.5,quad_segs=3))
    for k in groups:groups[k]=combine(groups[k])
    # A single non-overlapping partition prevents flickering at intersections.
    avail=c.land.buffer(-.32).difference(c.allwater.buffer(.38)).difference(omit_sport(g)).difference(FRONT)
    deck=CROSS.rect(0,0,45.6,57.5)
    allcars=unary_union([groups[k] for k in ['drive','road','service']])
    for k in ['drive','road','service','margin','cycle','foot','path','steps']:
        p=groups[k]
        if k in ('drive','margin'):
            if k=='drive':p=p.difference(deck)
        if k=='margin':p=p.difference(BRIDGE_RESERVE)
        p=shapely.intersection(p,avail,grid_size=.004)
        p=shapely.remove_repeated_points(p,.003).buffer(0)
        groups[k]=p
        avail=avail.difference(p)
    print('network',round(time.monotonic()-start,2),{k:round(v.area) for k,v in groups.items()},flush=True)
    return groups,allcars

def paving(g,gl,groups,cars):
    timer=time.monotonic()
    # High-frequency mineral grains at walking distance. Keep the larger tonal
    # variation and grade in the survey basemap, not in an image of a road.
    from PIL import Image
    from shutil import copyfile
    for source,key,level,amplitude in [('Granite4','StreetTile',224,1.021),('Street','CampusAsphalt',213,1.74)]:
        a=np.asarray(Image.open(TEX/(source+'.jpg')).convert('RGB'),dtype='f')
        mono=a.mean(axis=2)
        b=level+(mono-mono.mean())*amplitude
        grain=np.random.default_rng(2793).normal(0.,6.,b.shape)
        out=np.clip((b+grain)[:,:,None]+(a-mono[:,:,None])*.143,32,255)
        Image.fromarray(out.astype('uint8')).save(TEX/(key+'.jpg'),quality=94,subsampling=0)
        copyfile(TEX/(source+'_normal.jpg'),TEX/(key+'_normal.jpg'))
    spec=[
        ('drive','城市干道',ASPHALT,'777e81','CampusAsphalt',5.4),
        ('road','校园干道',ASPHALT,TARMAC,'CampusAsphalt',4.75),
        ('service','支路与车行道',ASPHALT,'a19f92','CampusAsphalt',4.62),
        ('cycle','自行车道',.108,'b55644','PU',4.16),
        ('margin','人行道',.171,'c9c4b3','StreetTile',3.12),
        ('foot','步行网络',FOOT,'c9bda6','StreetTile',2.88),
        ('path','喻家山游径',.078,'9e8a71','Earth',3.75),
        ('steps','登山步道基底',.107,'b1a797','Paving',2.71)]
    for k,name,z,col,mat,scale0 in spec:
        m=Mesh(name,layer='roads',feature='roads-'+k)
        p=groups[k]
        surface(m,g,p,z,col,mat,scale0,-.098)
        for boundary in edges(p):
            if boundary.length>1.:wall(m,g,boundary,-.06,z,tint(col,.83))
        gl.mesh(m)
        print(name,m.tris,round(time.monotonic()-timer,1),flush=True)
    # Kerbs stop at junctions; only the union boundary is used.
    corridors=unary_union([groups['road'],groups['drive']]).buffer(.07,quad_segs=2)
    curb=corridors.difference(groups['service'].buffer(.49,quad_segs=2))
    margin=groups['margin'].buffer(.148,quad_segs=2)
    kerb=Mesh('缘石 · 车行道',layer='roads',feature='curb')
    for segment in lines(curb.boundary.intersection(margin)):
        if segment.length<3.1:continue
        ls=segment.simplify(.105)
        line_mesh(kerb,g,ls,.163,.187,'c5c0ac')
        wall(kerb,g,ls,.062,.185,'929082')
    gl.mesh(kerb)
    print('kerb',kerb.tris,round(time.monotonic()-timer,1),flush=True)

def frame_at(ls,t,z=0):
    a=ls.interpolate(max(0,t-.52));b=ls.interpolate(min(ls.length,t+.52));p=ls.interpolate(t)
    return Frame(p.x,p.y,atan2(b.y-a.y,b.x-a.x),z)

def dashed(m,g,ls,w,z,col,dash=3.1,space=4.35):
    # Batch lane segments. Split at corners and evaluate at 1 m resolution
    # to follow the grade, even on curved or banked campus roads.
    if ls.length<1.1:return
    pts=np.arange(.31,ls.length-.61,dash+space)
    if not len(pts):return
    count=math.ceil(dash/1.12)+1
    samples=np.minimum(pts[:,None]+np.linspace(0,dash,count)[None,:],ls.length)
    lines=shapely.line_interpolate_point(ls,samples.ravel())
    coords=shapely.get_coordinates(lines)
    E=np.gradient(coords.reshape(-1,count,2),axis=1).reshape(-1,2)
    norm=np.linalg.norm(E,axis=1)
    E/=np.maximum(1e-7,norm)[:,None]
    S=np.column_stack([E[:,1],-E[:,0]])*w*.5
    n=len(coords)
    ix=np.arange(n)
    ix=ix[ix%count!=count-1]
    tri=np.vstack([np.column_stack([ix,ix+1,ix+n]),np.column_stack([ix+1,ix+n+1,ix+n])])
    write(m,g,np.concatenate([coords+S,coords-S]),tri,z,col,'WhitePaint',5,merge=False)

def crossing(m,g,f,t,width=3.35):
    q=frame_at(f.g,t)
    w=rdwidth(f)
    count=max(4,round((w-1.05)/.75))
    for j in range(count):
        y=(j-(count-1)*.5)*(w-1.11)/count
        ls=LineString([q.xy(-width*.5,y),q.xy(width*.5,y)])
        line_mesh(m,g,ls,.401,ASPHALT+.064,ROAD_WHITE,'WhitePaint')
    if not f.get('oneway'):
        for side in (-1,1):
            line_mesh(m,g,LineString([q.xy(side*(width*.5+.94),side*.115),q.xy(side*(width*.5+.94),side*(w*.5-.27))]),
                      .32,ASPHALT+.063,'e4e0cf','WhitePaint')

def waymarks(g,gl):
    m=Mesh('车道分界与斑马线',layer='roads',feature='marking')
    candidates=[];R=rng(1037)
    fast=[];ordinary=[]
    for f in g.c.roads:
        if path(f) or not groundpath(f) or f.g.length<16 or f.get('tunnel'):continue
        if fastway(f):fast.append(f)
        elif street(f) or rdwidth(f)>6.49:ordinary.append(f)
    fs=ordinary+fast
    tree=shapely.STRtree([f.g for f in fs])
    skips=defaultdict(list)
    for f in fs:
        if f.g.length<31:continue
        for d in (0,f.g.length):
            pt=f.g.interpolate(d)
            for j in tree.query(pt.buffer(2)):
                other=fs[j]
                if other.id==f.id or pt.distance(other.g)>.27:continue
                if fastway(f)!=fastway(other):continue
                pos=other.g.project(pt)
                a=frame_at(other.g,pos).a-frame_at(f.g,d).a
                if abs(sin(a))<.51:continue
                skips[other.id].append((pt,rdwidth(f)*.5+.94))
                if fastway(f) or not f.name or not other.name or min(abs(pos),abs(pos-other.g.length))<14:continue
                candidates.append((other,pos+6.21))
    # Observed crossing nodes first; add a restrained set of interior crossings
    # at junctions of named streets where the data have no explicit markings.
    spots=[];markers=[]
    for point in g.c.s.subset(g.c.s.nodes.values(),g.c.land.buffer(-6)):
        if point.get('highway')!='crossing':continue
        i=tree.nearest(point.g);road=fs[i]
        if road.g.distance(point.g)>4.1:continue
        t=road.g.project(point.g)
        spots.append(road.g.interpolate(t))
        markers.append((road,t))
    measured=len(spots)
    for f,t in candidates:
        if t>f.g.length-11 or t<10:continue
        pt=f.g.interpolate(t)
        if any(a.distance(pt)<64. for a in spots):continue
        if pt.y>395 or pt.distance(AXIS_LAWN)<5.1 or not g.c.base.contains(pt):continue
        spots.append(pt);markers.append((f,t))
    for road,t in markers:
        crossing(m,g,road,t,4.13 if fastway(road) else 3.29)
        skips[road.id].append((road.g.interpolate(t),2.91))
    for f in fs:
        width=rdwidth(f)
        p=trimgrade(f,f.g)
        if p.intersects(FRONT):p=p.difference(FRONT.buffer(1.6))
        if not fastway(f) and (not f.name or f.get('highway')=='residential' and width<7 and f.name!='迎宾路' or f.g.length<27):continue
        if skips[f.id]:p=p.difference(unary_union([x.buffer(w)for x,w in skips[f.id]]))
        for ls in lines(p):
            if ls.length<9:continue
            ls=substring(ls,1.3,ls.length-1.3)
            if fastway(f) and f.get('oneway')=='yes':
                lanes=int(number(f.get('lanes'),round(width/3.68)))
                if f.get('highway') in ('trunk_link','secondary_link'):lanes=1
                if lanes>=2:
                    for i in range(1,lanes):
                        y=width*(i/lanes-.5)
                        for a in lines(ls.offset_curve(y) if abs(y)>.2 else ls):
                            dashed(m,g,a,.159,ASPHALT+.049,ROAD_WHITE,4.75,5.11)
                if f.get('highway') in ('secondary','trunk'):
                    for a in lines(ls.offset_curve(width*.5-.49)):
                        line_mesh(m,g,a,.168,ASPHALT+.047,'d1be78','WhitePaint')
            elif f.name:
                dashed(m,g,ls,.148,ASPHALT+.054,'d4b363',3.42,3.98)
                if width>=7.19:
                    for side in (-1,1):
                        for a in lines(ls.offset_curve(side*(width/2-.39))):
                            line_mesh(m,g,a,.127,ASPHALT+.048,ROAD_WHITE,'WhitePaint')
    gl.mesh(m)
    print('crossings',len(spots),'with map node',measured,m.tris,flush=True)

def stairs(g,gl):
    m=Mesh('山径与台阶',layer='roads',feature='steps')
    for f in g.c.roads:
        if f.get('highway')!='steps' or not groundpath(f):continue
        w=rdwidth(f)
        ls=f.g
        # Individual steps follow the change of elevation in each short run.
        for dist in np.arange(0,ls.length,6.2):
            length=min(ls.length-dist,6.2)
            if length<.34:continue
            p=ls.interpolate(dist);p1=ls.interpolate(dist+length)
            z0=g.z(p.x,p.y);z1=g.z(p1.x,p1.y)
            count=max(1,min(round(length/.27),round(abs(z1-z0)/.154)))
            if abs(z1-z0)<.23:continue
            for t in np.arange(count):
                step=length/count
                e=frame_at(ls,dist+(t+.5)*step)
                z=max(g.z(*e.xy(-step*.5,0)),g.z(*e.xy(step*.5,0)))+.166
                e.box(m,0,0,z-.179,step+.018,w,.358,'baae96',DEF,base=False,topcol='cabfa8')
            if f.get('handrail')=='yes' or abs(z1-z0)>1:
                for side in (-1,1):
                    xy=frame_at(ls,dist).xy(0,side*(w*.5-.1))
                    uv=frame_at(ls,dist+length).xy(0,side*(w*.5-.1))
                    m.beam((*xy,z0+.98),(*uv,z1+.98),.064,.061,'847768',STEEL)
                    m.beam((*xy,z0+.07),(*xy,z0+.99),.061,.06,'81776a',STEEL)
    gl.mesh(m)

def build(g):
    hard=Hardscape(g)
    parts0,cars=buffers(g,hard)
    gl=BinaryGLTF('HUST · ground transport')
    paving(g,gl,parts0,cars)
    waymarks(g,gl)
    stairs(g,gl)
    gl.write(OUT/'roads.glb')
if __name__=='__main__':build(ground())
