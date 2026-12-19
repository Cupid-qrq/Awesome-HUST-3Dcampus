"""Camera rails following model streets. These are visual studies, not directions.
Coordinates are east, north, road level. Only the plaza rail is art-directed.
"""
from landscape import *
from streets import groundpath,overpass
from shapely.ops import substring
from scipy.ndimage import gaussian_filter1d
import csv
from math import ceil
def roads(g):
    def line(name):
        return max(lines(shapely.line_merge(unary_union([r.g for r in g.c.roads if r.name==name]))),key=lambda q:q.length)
    def via(name,a,b):
        q=line(name)
        def select(v):
            if isinstance(v,str):return q.project(q.intersection(line(v)))
            return q.project(Point(*v))
        return name,list(substring(q,select(a),select(b)).coords)
    f=axis_frame()
    yield 'axis','南门广场与南一楼','沿中轴向北，绕过纪念碑，望向主楼门廊。',[
      ('南门广场',[f.xy(x,y)for x,y in [(-4.,-115),(-4.,-90),(-4.7,-44),(-7.8,-22),(-12.5,-11),(-13.5,1),(-12.13,12),(-8,21.7),(-3,29.7),(0,41.)]])]
    yield 'avenue','紫菘至韵苑','沿喻园大道向东，从喻家湖路下方穿过，跨湖溪河进入韵苑。',[
      via('喻园大道',(-1398,205),'喻园路'),via('喻园路','喻园大道','喻家路'),via('喻家路','喻园路',(1294,-112))]
    yield 'reading','华中路与青年园','经过图书馆，在红棉路转向西，沿迎宾路经过青年园附近。',[
      via('华中路',(-922,127),'红棉路'),via('红棉路','华中路','迎宾路'),via('迎宾路','红棉路',(-1158,-401))]
    yield 'sunflower','西十二楼与紫菘路','从花田东侧向北，经过学生宿舍区，再沿北一路向东。',[
      via('紫菘路',(-1338,-750),'北一路'),via('北一路','紫菘路','华中路')]
    yield 'wutong','梧桐语与镜湖','经过梧桐语院落北侧，沿醉晚路一直向南走到镜湖。',[
      via('北一路','华中路','醉晚路'),via('醉晚路','北一路',(-546,-565))]
    yield 'hongmian','横穿红棉路','从西三路附近向东，经过图书馆北侧和教学区。',[
      via('红棉路',(-1296,-120),(-64,-251))]
    yield 'eastgate','东区南门至东九湖','从东校区南门往北，循湖溪路和韵苑路转向启明路，最后从桥上跨过湖溪河。',[
      via('湖溪路',(1002,-941),'韵苑路'),via('韵苑路','湖溪路','启明路'),
      via('启明路','韵苑路','喻家路'),via('喻家路','启明路',(542,-24))]
    yield 'huxi','喻家湖南岸','从喻家山方向沿吹笛西路向东，到达湖溪门附近。',[
      via('吹笛西路',(482,421),(978,351))]
def smooth(q,sigma):
    # Linear extrapolation prevents endpoint drift at the two ends of each rail.
    n=ceil(4*sigma)+1
    padded=np.concatenate([q[0]+np.arange(-n,0)[:,None]*(q[1]-q[0]),q,
         q[-1]+np.arange(1,n+1)[:,None]*(q[-1]-q[-2])])
    return gaussian_filter1d(padded,sigma,axis=0)[n:-n]
def build():
    g=ground();c=g.c
    bridges=[r for r in c.roads if not groundpath(r)and not overpass(r)and is_bridge(r)]
    out=[];features=[];report=[]
    all_buildings=unary_union([v.g for v in c.bld.values()])
    for key,title,desc,parts in roads(g):
        xy=[];changes=[];length=0
        for name,segment in parts:
            if xy:assert math.dist(segment[0],xy[-1])<.14,(title,name,xy[-1],segment[0])
            changes.append([round(length,2),name]);length+=LineString(segment).length
            xy.extend(segment[1:]if xy else segment)
        src=LineString(xy)
        t=np.linspace(0,src.length,ceil(src.length/.64)+1)
        samples=shapely.get_coordinates(shapely.line_interpolate_point(src,t))
        pts=smooth(samples,4.25)
        q=LineString(pts)
        n=ceil(q.length/1.4)+1
        samples=shapely.get_coordinates(shapely.line_interpolate_point(q,np.linspace(0,q.length,n)))
        corridor=LineString(samples)
        z=np.array([g.z(x,y) for x,y in samples])+.088
        paths=[name for name,x in parts]
        spans=[]
        for r in bridges:
            if r.name not in paths or r.g.distance(q)>1:continue
            seg=r.g;l=seg.length
            begin=g.z(*seg.coords[0])+.105;end=g.z(*seg.coords[-1])+.105
            lift=1.14 if c.allwater.intersects(seg)and l>=27 else .54 if c.allwater.intersects(seg)else .6
            on=shapely.distance(shapely.points(samples),seg)<1.36
            t=shapely.line_locate_point(seg,shapely.points(samples[on]))/l
            z[on]=begin*(1.-t)+end*t+lift*np.sin(pi*t)
            spans.append(r.id)
        if key=='axis':
            for j,(x,y) in enumerate(samples):
                z[j]=max(z[j],38.694 if y>-602 else 38.331)
        z=np.maximum(gaussian_filter1d(z,1.52),z-.17)
        base=np.column_stack([samples,z])
        point_list=np.round(base,3).tolist()
        crossed=corridor.intersection(all_buildings).length
        outside=corridor.difference(c.land).length
        delta=shapely.hausdorff_distance(src,corridor)
        stations=[[round(a*q.length/length,2),name]for a,name in changes]
        print(key,round(q.length,2),round(delta,2),round(crossed,2),round(outside,2),spans)
        report.append(dict(key=key,samples=n,length_m=round(q.length,2),max_smoothing_shift_m=round(delta,3),
                           crossing_footprints_m=round(crossed,3),outside_base_m=round(outside,3),modeled_bridges=spans))
        out.append(dict(key=key,title=title,note=desc,length=round(q.length,3),sections=stations,pts=point_list))
        lon,lat=geo(samples[:,0],samples[:,1])
        features.append(dict(type='Feature',id=key,properties={'title':title,'length_m':round(q.length,2),'role':'camera rail'},
            geometry={'type':'LineString','coordinates':np.column_stack([lon,lat]).round(8).tolist()}))
    (OUT/'walks.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    (MODELS/'survey/walks.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),ensure_ascii=False,separators=(',',':')),encoding='utf8')
    (ROOT/'.work/checks/paths.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    with (MODELS/'survey/mesh-measures.csv').open('r',encoding='utf-8-sig')as file:
        meta={r['id']:[int(r['triangles']),round(float(r['highest_over_pad_m']),2),round(float(r['z_max']),2)]for r in csv.DictReader(file)}
    (OUT/'meshmetrics.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf8')
if __name__=='__main__':build()
