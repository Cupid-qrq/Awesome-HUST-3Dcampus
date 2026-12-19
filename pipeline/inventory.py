"""Reconcile tagged objects, hand-checked landmarks and height estimates.
Integer keys refer to OSM ways, r-prefixed keys to relations. No coordinates in GCJ-02.
"""
from site_data import *
from imagery import geoatlas
from shapely.affinity import rotate,translate
from dataclasses import asdict
from collections import defaultdict
from random import Random
from zlib import crc32

def seed(key):return crc32(str(key).encode())&0xffffffff
def rng(key):return Random(seed(key))
def oriented(x,y,w,h,deg=0):
    return translate(rotate(box(-w/2,-h/2,w/2,h/2),deg,origin=(0,0)),x,y)

def dominant(g):
    rect=g.minimum_rotated_rectangle
    a,b,c,*_=rect.exterior.coords
    if math.dist(a,b)<math.dist(b,c):a,b=b,c
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    return (ang+math.pi*.5)%math.pi-math.pi*.5

def fitrect(g):
    r=g.minimum_rotated_rectangle
    x,y=r.centroid.coords[0];a=dominant(g)
    l=math.dist(*r.exterior.coords[:2]);d=math.dist(*r.exterior.coords[1:3])
    return x,y,max(l,d),min(l,d),a

def keystr(key):
    return ('w'+str(key)) if str(key)[0].isdigit() else str(key)

# Overrides describe the *model*. Eave/roof heights are estimates even when the floor
# count is documented. Landmark meshes can have several elevations.
@dataclass
class Spec:
    id:str
    name:str
    group:str
    style:str
    levels:int
    height:float
    evidence:str
    geometry:str
    custom:str
    x:float
    y:float
    area:float
    ground:float=0.
    zone:str=''
    atlas:float=0.
    overlap:float=0.
    osm_levels:int=0
    addr:str=''
    alias:str=''
    context:bool=False
    def rec(self):return asdict(self)

# rows: name override, functional class, facade, storeys, height to main roof, specialised builder, search aliases
def add_catalog():
    cat={}
    def put(i,name,group,style,n,h=0,builder='',alias=''):
        cat[keystr(i)]=(name,group,style,n,h,builder,alias)
    put(98869006,'南一楼','教学科研','stone',9,34.77,'south1','主楼 行政楼 南1楼 大白楼')
    put(103806199,'南六楼','教学科研','ivory',5,19.7,'','计算中心')
    put(103806950,'南二楼','教学科研','stone',4,16.2)
    put(103806948,'南三楼','教学科研','stone',4,16.2)
    put(98869012,'南四楼','教学科研','stone',6,24.1,'south4','南4楼')
    put(1023153587,'南五楼','教学科研','ivory',6,23.4)
    put(104635265,'校史陈列馆','文化场馆','heritage',2,8.6,'history','校史馆 老机械厂')
    put(104635261,'师生服务中心','行政服务','heritage',2,8.6,'historyAnnex')
    put(104635266,'','文化场馆','heritage',2,8.6,'historyAnnex')
    put(104635273,'','文化场馆','heritage',2,7.6,'historyAnnex')
    put('r13709660','紫菘学生活动空间','文化场馆','ivory',3,13.6,'zigong','紫菘学生活动中心')
    put(1023153414,'主校区图书馆','文化场馆','limestone',6,24.5,'libcore','图书馆 中心馆 主馆')
    put(104635023,'图书馆老馆','文化场馆','stone',3,14.4,'libold','老图书馆')
    put('r20973247','逸夫图书馆','文化场馆','limestone',5,22.2,'libnew','图书馆 新馆')
    put(98868572,'逸夫科技楼','教学科研','modern',12,49.4,'yifu','逸夫楼')
    put(98868568,'大学生活动中心','文化场馆','modern',5,22.8,'activity','大活')
    put(98868030,'管理学院','教学科研','brick',5,20.5,'management','管院')
    put(390176356,'经济学院','教学科研','brick',5,20.3,'management','经院')
    put(200387857,'公共管理学院','教学科研','brick',5,20.3,'management','公管')
    put(103495743,'醉晚亭','景观','heritage',1,8.2,'pagoda','镜湖')
    put(103495749,'镜湖西塘水榭','景观','stone',1,4.4,'waterside','镜湖')
    put(1030022058,'源湖水榭','景观','stone',1,4.6,'waterside','荷花 源湖')
    put(1007360991,'游泳馆','体育场馆','arena',3,24.,'pool','游泳中心')
    put(1023153563,'光谷体育馆','体育场馆','arena',3,30.,'arena','主体育馆 光体')
    put('r14697753','光谷体育馆平台','体育场馆','arena',1,4.7,'arenabase','体育馆裙楼')
    put('r13699933','西十二楼','教学科研','west12',5,21.9,'west12','西十二教学楼 西12 西十二')
    put(1023544717,'东九楼','教学科研','east9',5,22.1,'east9','东九教学楼 东九 东9 D9')
    put(98867867,'东十七楼','教学科研','graphite',6,26.3,'east17','东17')
    put('r13705821','光电信息大楼','教学科研','glass',8,35.4,'optics','新光电信息大楼 武汉光电国家研究中心 光电楼')
    put(1228689191,'计算机与人工智能大楼','教学科研','modern',8,34.8,'cs','计算机大楼 蝴蝶楼 计院 人工智能学院')
    put(103801507,'先进制造大楼西楼','教学科研','modern',7,30.3,'engineering','机械学院')
    put('r20973246','先进制造大楼东楼','教学科研','modern',7,30.3,'engineering','机械学院')
    put(1015415257,'精密重力测量科学中心','教学科研','modern',5,23.5,'gravity','引力中心')
    put(1023153335,'精密重力测量科学中心 B 栋','教学科研','modern',5,23.3,'gravity')
    put(1023153334,'精密重力测量二期','教学科研','modern',5,22.3)
    put(103495763,'百景园餐厅','生活服务','cream',3,15.1,'canteen','百景园食堂')
    put(103814566,'韵苑学生食堂','生活服务','cream',2,11.5,'canteen','韵苑食堂')
    put(988817194,'东一食堂','生活服务','cream',3,14.5,'canteen','东一')
    put(103798076,'东三食堂','生活服务','cream',3,13.6)
    put(103813873,'西三食堂','生活服务','cream',3,14.1)
    put(103495738,'西二食堂','生活服务','cream',2,10.2)
    put(103495755,'','生活服务','cream',3,14.1)
    put(1487063536,'主校区研究生公寓 · 西楼','学生宿舍','highrise',14,46.7,'towers','西三区')
    put(1487063537,'主校区研究生公寓 · 东楼','学生宿舍','highrise',14,46.7,'towers','西三区')
    for k,num in [(1009117948,1),(1009117947,2),(103797833,3),(1009117949,4)]:
        put(k,'博士生公寓 '+str(num)+' 栋','学生宿舍','highrise',11,36.5,'towers','博士生公寓')
    # Low bars, medium and tall towers in the same estate. The 2014 planning
    # description gives the range; assignments to individual outlines are estimates.
    for i,n in enumerate([4,3,21,19,12,5,16],1231916735):
        put(i,'联投喻园','居住','highrise' if n>7 else 'warmdorm',n,n*3.11+.81,'towers' if n>7 else '','联投喻园')
    put(1023153567,'喻园餐厅','生活服务','cream',3,12.69,'canteen','喻园食堂')
    put(1012485923,'电信系用房','教学科研','ivory',6,24.22)
    put(104127393,'博士后公寓会议中心','生活服务','cream',2,8.59)
    for i in [104126944,104126947,104126955]:
        put(i,'','居住','dorm',3,10.37)
    put(110400797,'清洁能源学科大楼','教学科研','glass',12,48.1,'engineering')
    put(1300552202,'大禹科技楼','教学科研','modern',6,24.8,'engineering')
    put(1023153421,'电气楼','教学科研','ivory',6,24.2)
    put(110400461,'电气楼','教学科研','stone',4,16.4)
    put(98869014,'西五楼','教学科研','stone',4,16.6)
    put(103802938,'东一楼','教学科研','heritage',4,17.7)
    put(103802937,'东八楼','教学科研','workshop',2,11.0)
    put(103803531,'东二楼','教学科研','ivory',5,20.9)
    put(103495732,'东三楼','教学科研','ivory',4,16.9)
    put(103793033,'东四楼','教学科研','stone',4,16.8)
    put(103793034,'东五楼','教学科研','ivory',6,23.5)
    put(98867881,'东十一教学楼','教学科研','ivory',10,38.4)
    put(1023544711,'恩明楼','教学科研','modern',12,46.3)
    put(221156586,'亮胜楼','教学科研','modern',12,46.3)
    put(1528757551,'','教学科研','modern',2,9.6)
    put(1484333085,'韵苑体育馆','体育场馆','arena',3,16.6,'eastgym')
    put(103488176,'东操场看台','体育场馆','arena',2,8.6,'bleachers')
    put(103757021,'','生活服务','workshop',2,9.8,'deck')
    put(104350466,'东校区南门','配套设施','stone',1,6.45,'eastgate','东区南门 湖溪路')
    put('r20970638','','教学科研','modern',7,27.7,'eastComplex')
    put(1023544709,'脉冲强磁场实验室','教学科研','modern',4,20.5,'pulsed','黄金台')
    put(98865822,'脉冲强磁场实验室','教学科研','workshop',2,12.7)
    put(1528957988,'船模操纵实验室','教学科研','workshop',1,8.2)
    put(283765167,'附属中学教学楼','附属设施','ivory',5,21.1)
    put(1429728932,'','附属设施','ivory',4,17.1)
    put(1040244817,'','体育场馆','arena',1,10.2)
    put(105248532,'健身馆','体育场馆','workshop',2,9.4)
    put(103495766,'球类馆','体育场馆','arena',2,12.7)
    put(103495761,'东区学生服务中心','生活服务','cream',2,8.3)
    put(104350958,'东区附小','附属设施','ivory',4,16.6)
    put(103802597,'明德报告厅','文化场馆','brick',2,11.7,'wutong','梧桐语问学中心')
    for i in (1023153367,1023153368,1023153369,1023153370,1023153371,1023153372,1023153373,1023153374,1023153375,1023153376,1023153377,'r13699932',103801721):
        put(i,'','文化场馆','brick',2 if i!=103801721 else 3,9.3 if i!=103801721 else 13.0,'wutong','梧桐语问学中心')
    return cat
CAT=add_catalog()

def infer(f,h):
    t=f.t;kind=f.get('building')
    levels=int(number(f.get('building:levels'),0));a=f.g.area;name=f.name
    x,y=f.p
    if f.id in CAT:return CAT[f.id]
    if '高层小区' in name:return ('','居住','highrise',14,44.5,'towers','')
    if '喻园' in name:
        n=levels or (9 if '#' in name else 7)
        if h>42:n=19 if '7单元' in name else max(15,min(18,round(h/3.03)))
        elif h>24.:n=round(h/3.05)+1
        elif h and h<16.:n=5
        return ('','居住','highrise' if n>7 else 'house',n,n*3.11+.9,'towers' if n>9 else '','喻园小区')
    if '紫菘' in name or '韵苑' in name and '活动' not in name or '舍' in name or ('公寓' in name and '附' not in name) or kind in ('dormitory','residential'):
        n=levels or (6 if x<-1700 or y<-300 or x>750 else 5)
        if name.startswith('教') and name.endswith('舍'):n=5
        return ('','学生宿舍','warmdorm' if x>700 or x<-1700 else 'dorm',n,n*3.13+.65,'','')
    if kind=='apartments' or f.get('addr:place'):
        n=levels or (min(8,max(4,round(h/3.06))) if h else 5)
        if n<5 and y<250:n=5
        return ('','居住','house',n,n*3.05+.8,'',f.get('addr:place'))
    if any(k in name for k in ('食堂','餐厅','餐饮','超市','澡堂','服务中心','交流','邮政','培训','食府','学生','酒店','公寓','市场')):
        n=levels or max(1,min(5,round(h/4.5))) if h else 2
        return ('','生活服务','cream',n,n*4.1+1,'','')
    if any(k in name for k in ('房','库','车棚','泵','水池','电站','厂','配电','仓','变压','车间','库房','能源实验室')) or a<140:
        return ('','配套设施','shed',levels or 1,(levels or 1)*4.1+1.1,'','')
    if '实验室' in name or '实验中心' in name or '机械' in name or '加工' in name:
        n=levels or (min(5,max(1,round(h/4.8))) if h else 3)
        return ('','教学科研','workshop' if n<3 else 'ivory',n,n*4.2+1.3,'','')
    if '学院' in name or '楼' in name or '教学' in name or kind in ('school','university') or a>1200:
        n=levels or (max(3,min(9,round(h/3.9))) if h else (5 if a>1500 else 4))
        style='stone' if x<-360 and y<-160 else ('modern' if n>6 or a>2600 else 'ivory')
        return ('','教学科研',style,n,n*3.9+.8,'','')
    n=levels or (min(8,max(1,round(h/3.7))) if h else (2 if a<450 else 4))
    return ('','行政服务' if name else '配套设施','ivory' if n>2 else 'workshop',n,n*3.64+.9,'','')

def zone(x,y):
    if x>370 or x>204+(y+550)*.32 and y<0:
        if y>210:return '喻家湖'
        if x>850 and y>-395:return '韵苑'
        return '东校区'
    if x<-1720:return '紫菘'
    if y>455:return '喻家山'
    if y>150 and x<-800:return '西家属区'
    if y>100 and x>=-800:return '喻园与东家属区'
    if x<-1140:return '西区'
    if x>-380:return '沁苑与东区'
    return '中区'

class Campus:
    def __init__(self):
        self.s=s=Survey()
        self.bound=s.bound
        self.base=s.envelope
        # Keep the crest, the two approaches to the underpass, the strip of Luoyu
        # Road at the gates, and school courtyards intact on a continuous plinth.
        ridge=Polygon([(-1348,871),(-1298,1025),(-1160,1070),(-902,962),(-445,965),(-90,980),(50,935),(207,836),(402,721),(477,535),(402,384),(-1021,400)])
        throat=Polygon([(-145,110),(365,121),(549,424),(471,-501),(164,-595),(-151,-725)])
        mid=Polygon([(-460,-568),(-63,-584),(85,-835),(-350,-850)])
        self.land=unary_union([s.envelope,ridge,throat,mid]).buffer(52,quad_segs=5,join_style=1).buffer(-16,quad_segs=4).simplify(1.5)
        self.land=max(polygons(self.land),key=lambda p:p.area)
        self.land=Polygon(self.land.exterior)
        self.land=shapely.orient_polygons(self.land)
        self.water=[]
        for f in s.subset(s.water,s.envelope):
            if f.id in ('w103495757','w103495019') or f.g.area<=35:continue
            if 1000<f.g.area<50000 and f.id not in ('w944515200',):
                # Smooth abrupt transitions between the surveyed vertices,
                # preserving long quay walls and the island in East Nine Lake.
                p=f.g.buffer(-2.7,quad_segs=5).buffer(2.7,quad_segs=5)
                if p.area>f.g.area*.98:f=Feature(f.id,f.t,p)
            self.water.append(f)
        self.allwater=unary_union([f.g for f in self.water])
        self.fields=[s['r13706666'],s['r13705724'],s['r13708564'],s['r13709659']]
        self.pitches=[f for f in s.subset(s.sports,s.envelope) if f.get('leisure')=='pitch' and f.get('sport') not in ('athletics','running','soccer','basketball;volleyball') and not f.get('building')]
        self.minifoot=[f for f in s.subset(s.sports,s.envelope) if f.get('sport')=='soccer' and 100<f.g.area<2000]
        self.bld={};self.specs={};self.footprint_source={}
        raw=s.subset(s.buildings,s.envelope,True)
        for f in raw:
            self.bld[f.id]=f
            self.footprint_source[f.id]='OSM'
        self.gba=geoatlas()
        self.gtree=shapely.STRtree([f.g for f in self.gba])
        self.plus()
        for f in self.bld.values():self.specs[f.id]=self.spec(f)
        self.roofs=unary_union([f.g for f in self.bld.values()])
        self.roads=[]
        for f in s.subset(s.roads,self.land):
            if f.get('tunnel') in ('yes','building_passage') and f.get('highway')=='trunk':continue
            if f.get('highway') in ('construction','proposed','elevator'):continue
            if f.get('building'):continue
            g=f.g if 'Line' in f.g.geom_type else f.g.boundary
            for l in lines(g.intersection(self.land.buffer(-.65))):
                if l.length>1:self.roads.append(Feature(f.id,f.t,l))
    def plus(self):
        # Some tagged sports halls and campus amenities lack building=* even
        # though their mapped polygons correspond to actual halls.
        s=self.s
        def insert(f,source):
            if f.g.area<25:return
            self.bld[f.id]=f
            self.footprint_source[f.id]=source
        for k in (105248532,103495766,103495761,104350958):
            f=s[k];insert(Feature(f.id,dict(f.t,building='yes'),f.g),'OSM-area')
        def extra(id,name,g,style,n,h,cat='生活服务',source='interpretation',builder='',alias=''):
            fid='m'+str(id)
            insert(Feature(fid,{'name':name,'building':'yes'},g),source)
            CAT[fid]=('',cat,style,n,h,builder,alias)
        # Low-volume missing blocks verified with the function of the parcel.
        # Retain only selected Atlas polygons, never fill empty courts en masse.
        ids={1829,1843,1842,2058,2062,2353,2369,2376,2380,2382,4233,4244,4245,
             4790,4807,4830,4869,4872,4887,4914,4917,4934,5217,5251,5252,5258,
             5301,5351,5365,5366,5367,5368,5373,5655,5876,5930,5934,5940,5941,5945,5954,5958,5966,
             4871,5961}
        obstruct=unary_union([f.g for f in self.bld.values()]+[self.allwater]+[f.g for f in self.pitches]).buffer(.8)
        for f in self.gba:
            if int(f.id[1:]) not in ids:continue
            p=f.g
            if not self.base.contains(p.centroid) or p.intersection(obstruct).area>.28*p.area:continue
            q=p.simplify(.9).difference(obstruct)
            if f.id in ('g5954','g5966'):
                q=q.difference(unary_union([a.g.buffer(4.,quad_segs=3) for a in s.subset(s.roads,q.buffer(6))]))
            if not polygons(q):continue
            q=max(polygons(q),key=lambda p:p.area)
            if q.area<90:continue
            name={'g1843':'东校区图书馆','g2062':'','g5934':'校医院','g5966':'','g5368':'校医院门诊楼'}.get(f.id,'')
            insert(Feature(f.id,{'name':name,'building':'yes','height_atlas':f.get('height')},q),'GBA')
        extra(1,'集贸市场',oriented(-813,199,95,34,-5.7),'market',1,7.3)
        extra(2,'',oriented(-823,224,59,12,-5.7),'shed',1,5.8,'配套设施')
        extra(3,'华中科技大学学术交流中心',oriented(317,62,25,43,-5.4),'modern',7,28,'行政服务',alias='宏嘉酒店')
        # New courtyard at the doctoral dorms, visible in the 2026 Sentinel-2 composite.
        outer=oriented(-243,-284,159,82,-5.5)
        hole=oriented(-243,-284,124,46,-5.5)
        compound=outer.difference(hole)
        # Six separate components, sharing a court. The published programme
        # supplies count and overall height; division lines are inferred.
        for j in range(2):
            for i in range(3):
                u=(-53.01,0,53.01)[i]
                a=math.radians(-5.5);v=(1-2*j)*20.62
                p=compound.intersection(oriented(-243+u*math.cos(a)-v*math.sin(a),-284+u*math.sin(a)+v*math.cos(a),52.44,40.46,-5.5))
                extra('4'+chr(97+i+j*3),'博士生公寓二期 · '+chr(65+i+j*3),p,'highrise',9,30.90,'学生宿舍',builder='towers',alias='博士生公寓二期')
        # Courtyard school buildings inside the holes of relation 10717498.
        extra(5,'附属小学',oriented(-810,78,66,13,-5.6),'cream',4,16.6,'附属设施')
        extra(6,'',oriented(-795,129,85,11,-5.6),'cream',4,16.6,'附属设施')
        extra(7,'',oriented(-849,95,13,42,-5.6),'cream',3,12.7,'附属设施')
        extra(9,'',oriented(-741,405,36,45,-5.8).difference(s[1456812736].g.buffer(3.1)),'ivory',4,16.6,'配套设施')
        extra(10,'',oriented(-793,384,23,48,-5.8),'ivory',4,16.6,'配套设施')
        # The north end of the school field contains open courts. A narrow
        # covered hall runs along its south edge, parallel to the goal line.
        extra(11,'',oriented(701,169,84,11,-13.),'shed',1,6.4,'附属设施')
        occupied=unary_union([g.g for g in self.bld.values() if not g.id.startswith('m')]+[self.allwater]).buffer(.45)
        for k in list(self.bld):
            if not k.startswith('m'):continue
            f=self.bld[k];p=f.g.difference(occupied)
            if not polygons(p) or p.area<f.g.area*.43:
                del self.bld[k];continue
            f.g=max(polygons(p),key=lambda g:g.area)
            occupied=unary_union([occupied,f.g.buffer(.25)])
    def spec(self,f):
        score=0;ht=0
        for j in self.gtree.query(f.g):
            ff=self.gba[j];p=ff.g
            ov=p.intersection(f.g).area
            pscore=ov/(p.area+f.g.area-ov)
            if pscore>score:score=pscore;ht=ff.get('height') or 0
        val=ht if score>.56 else 0
        if f.get('height_atlas'):val=f.get('height_atlas')
        name,group,style,n,h,builder,alias=infer(f,val)
        name=name or f.name
        x,y=f.p
        if f.id in CAT:
            evidence='photo/type'
        else:
            evidence='GBA+type' if val else 'type'
        documented={'w98869006','w1228689191','w1023544717','r13699933','r13705821','w1487063536','w1487063537','m4','w1007360991'}
        ln=int(number(f.get('building:levels'),0))
        if ln and n==ln:evidence='OSM-levels'
        if f.id in documented or f.id.startswith('m4') or f.id in ('w1009117947','w1009117948','w1009117949','w103797833'):evidence='reference'
        if f.id=='w1023153563':evidence='OSM-height'
        if f.id.startswith('m') and evidence!='reference':evidence='interpretation'
        if group=='配套设施' and not name and f.get('brand'):name=f.get('brand')
        if name.startswith('联投喻园 ·'):name='联投喻园'
        if name.startswith('博士生公寓 '):name='博士生公寓 '+(f.get('addr:housenumber') or f.name or name[6:]).replace(' ','')
        if f.get('name:zh') and f.get('name:zh')!=name:alias=(alias+' '+f.get('name:zh')).strip()
        spec=Spec(f.id,name,group,style,int(n),round(h,2),evidence,self.footprint_source[f.id],builder,round(x,2),round(y,2),round(f.g.area,2),
              zone=zone(x,y),atlas=round(ht,2) if score>.3 else 0.,overlap=round(score,2),osm_levels=ln,addr=f.get('addr:place'),alias=alias,context=not self.bound.contains(f.g.representative_point()))
        return spec
    def write(self):
        features=[]
        for f in self.bld.values():
            geom=shapely.transform(f.g,geo,interleaved=False)
            features.append(dict(type='Feature',id=f.id,geometry=mapping(geom),properties=self.specs[f.id].rec()))
        (MODELS/'buildings.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        with (MODELS/'buildings.csv').open('w',encoding='utf-8-sig',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=list(features[0]['properties'].keys()))
            writer.writeheader()
            for f in features:writer.writerow(f['properties'])
