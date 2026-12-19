"""One gazetteer shared by the offline viewer and the camera/render pipeline."""
from landscape import *
from inventory import zone as district
from inscriptions import identity
from pypinyin import lazy_pinyin
from shapely.geometry import mapping
from shapely.ops import polylabel
from collections import defaultdict
from math import ceil
import re

# Camera poses in local east, north, elevation, azimuth from south, tilt above
# ground, slant range and vertical field in degrees.
PLATES=[
 ('all','全校鸟瞰','洪山主校区','campus',[-327,221,39,-13,52,4200,39.4],
  '校园北靠喻家山，南临珞喻路，东西两区通过喻家湖路下方的通道连接。'),
 ('axis','南一楼','中区','w98869006',[-865,-596,53,-5.65,13.8,231,36],
  '南一楼位于南门中轴线上，主入口朝南，两翼向东西延伸。'),
 ('gate','南大门','珞喻路','gate',[-879.3,-751.4,40.5,-6.,3.05,29.15,39.],
  '校名石北侧是步行广场，东西两侧为进校车道。'),
 ('east9','东九楼','东校区','w1023544717',[410,-142,34,81,21.5,243,40.],
  '东九楼的四座翼楼由弧形连廊连接，东侧广场面向东九湖。'),
 ('pagoda','醉晚亭','镜湖东塘','w103495743',[-485.21,-492.5,35.65,-19.,9.,24.,38.],
  '醉晚亭位于镜湖东塘，六角攒尖顶，曲桥连接东岸。'),
 ('library','图书馆','中区','w1023153414',[-1051,-255,51,21,33,227,38.5],
  '图书馆新、老馆舍由内院和通道连接，新馆入口架空。'),
 ('west12','西十二楼','西区','r13699933',[-1480,-643,47,-11,32,199,38.],
  '两排教学楼围合出长庭院，连桥横跨庭院，屋顶设采光窗。'),
 ('sunflower','毕业花海','西十二楼南','sunflower',[-1470,-745,38,18,4,28,42],
  '西十二楼南侧花田分区种植向日葵、黄秋英和马鞭草。'),
 ('arena','光谷体育馆','中心操场南','w1023153563',[-413,-734,42,-7,35,174,40.],
  '主馆采用弧形屋盖，顶部布置采光窗，南广场设矩形采光井。'),
 ('swim','游泳馆','醉晚路西','w1007360991',[-680,-719,47,56.,25.,128,38.],
  '连续折脊屋顶覆盖上下两层场馆，临水入口设斜柱和铜色格栅。'),
 ('museum','校史陈列馆','中区','w104635265',[-876,-354,44,14.,47.,162.,37.],
  '原有校舍围合庭院，红色钢桁架连接各展区。'),
 ('wutong','梧桐语','中区','wutong',[-627,-32,46,-20,38,239.,37.],
  '梧桐语以红砖楼和玻璃门厅围合庭院，明德报告厅位于广场一侧。'),
 ('track','中心操场','沁苑西侧','r13705724',[-318,-577,31,28.,45.,274.,41.],
  '八道田径场内设足球场，西侧为看台，南临光谷体育馆。'),
 ('ai','计算机与人工智能大楼','东校区','w1228689191',[715.,-486.,40,16.,27.,261.,40.],
  '两组错层楼体分列主入口两侧，空中连桥横跨步道。'),
 ('light','光电信息大楼','东校区','r13705821',[1094,-831,40,-78.,39.,355.,39.],
  '楼体围合三个天井，立面采用竖向遮阳板与水平窗带。'),
 ('yuan','青年园','西区','r14428307',[-1211,-178,35.67,-35,11.5,31.,39.],
  '源湖水榭设圆窗，由曲折的栈桥连接湖岸。'),
 ('gravity','精密重力测量科学中心','喻家山南麓','w1015415257',[-575,380,62,21,27,231.,39.],
  '建筑沿喻家山南麓布置，入口设长坡道和深出檐。'),
 ('river','湖溪河','韵苑北','riverarch',[891,152,21.8,-22,20,44.,38.],
  '拱桥连接湖溪河两岸，骑行道沿河道向南延伸。'),
 ('yunyuan','韵苑','东校区','yunyuan',[1074,3,39,21.,28,433,38.],
  '韵苑宿舍区南侧为篮球场、网球场和韵苑体育馆。'),
 ('zisong','紫菘','西区','zisong',[-1873,-353,38,-19,31,382.,41.],
  '紫菘位于校园西端，学生活动空间与宿舍、步行街相邻。'),
 ('east','东区全景','东校区','east',[809,-284,38,-12,49,1654.,41.],
  '东校区教学楼分布在东九湖和湖溪河两侧，北接喻家湖。'),
 ('west','西区全景','西校区','west',[-1243,-189,45.,11,46.,1805.,42.],
  '西起紫菘，东至图书馆和南一楼，地势向北抬升。'),
 ('hill','喻家山','主峰','hill',[-487,529,99.,154.,23.,583.,39.],
  '喻家山主峰高程 149.5 米，山脊沿东西方向延伸。'),
 ('lake','喻家湖','主校区北侧','r20203998',[922,1012,24,156.,25.,1247,45.],
  '喻家湖南接湖溪河，西侧为喻家山。'),
 ('bridge','东西区通道','喻家路','crossing',[348,7,28.,48.,22.,149.,41.],
  '喻园路与喻家路经下穿通道连接，上方为光谷大道高架。'),
 ('mach','先进制造大楼','中区','r20973246',[-422,-151,53,6,19,157.,39.],
  '东西两栋楼由架空连廊相连，主入口正对庭院。'),
 ('condo','研究生公寓','西区','w1487063536',[-1602,128,57,9,29,322.,41.],
  '两栋公寓位于西操场以北，外墙设浅色框架和竖向构件。'),
 ('eastgate','东校区南门','湖溪路','w104350466',[997.75,-962,29,-3.7,4,23.,41.],
  '东校区南门连接珞喻东路与湖溪路。'),
 ('reading','图书馆入口','中区','r20973247',[-1004,-220,48,84.,11.,74.,35.],
  '图书馆东侧台阶通往架空入口和内院。'),
 ('truss','校史馆庭院','中区','historycourt',[-868,-349,45,174.,6.,48.,37.5],
  '校史陈列馆南侧展厅面向草坪，入口以红色桁架为标志。'),
 ('huxi','湖溪门','吹笛西路','huxi',[971.48,342.65,22.78,172.1,1.65,10.88,36.5],
  '湖溪门位于湖溪河西岸，门廊设玻璃雨篷。'),
 ('qingnian','青年园园门','紫荆路','qingnian',[-1194.4,-357.46,41.05,10.5,3.7,12.94,36.],
  '青年园南侧入口采用拱门和镂空格窗。'),
 ('avenue','喻园大道','西校区','road-w655063741',[-265.06,86.56,41.04,84.09,.4,29.,52.],
  '喻园大道东西向贯穿教学区，向东通往东西区通道。'),
 ('huazhong','华中路','中区','road-w104635069',[-945.75,-118.38,41.2,174.29,.4,29.,52.],
  '华中路沿图书馆东侧向南延伸。'),
 ('hongmian','红棉路','西区','road-w97056368',[-989.87,-154.69,41.32,-95.9,.4,29.,52.],
  '红棉路东西向穿过教学区，西端通往青年园。'),
 ('zuiwan','醉晚路','中区','road-w97079457',[-509.06,-196.78,42.17,174.03,.4,29.,52.],
  '醉晚路向南通往镜湖。'),
]
PLACES=[
 ('historycourt','校史馆庭院',-867.,-337.,41.,'文化场馆','校史陈列馆 桁架'),
 ('huxi','湖溪门',971.48,342.65,22.78,'校门','湖溪河校门 东湖北门'),
 ('qingnian','青年园园门',-1194.4,-357.46,41.05,'景观','青年园大门 拱门'),
 ('gate','南大门',-879.,-747.,40.,'校门','南门 正门 主校门 1037'),
 ('sunflower','毕业花海',-1471.,-745.,38.,'花园','向日葵 马鞭草 黄秋英 西十二楼南 花田'),
 ('campus','洪山主校区',-327.,221.,39.,'全貌','华中科技大学 华科 主校区 HUST 华中大 华中理工大学'),
 ('wutong','梧桐语',-627.,-32.,46.,'文化场馆','问学中心 梧桐语问学中心'),
 ('hill','喻家山',-424.,644.,149.5,'山林','主峰 山顶 瑜伽山'),
 ('riverarch','湖溪河步行拱桥',891.,152.,22.,'桥梁','白桥 湖溪河'),
 ('crossing','东西区通道',348.,7.,25.,'道路','隧道 通道 高架桥 东西校区下穿'),
 ('viaduct','光谷大道高架',345.,3.,40.,'道路','高架'),
 ('east','东校区',809.,-284.,38.,'片区','东区 东边'),
 ('west','西校区',-1243.,-189.,45.,'片区','西区 西边'),
 ('center','中区',-805.,-213.,38.,'片区','中部中心区'),
 ('zisong','紫菘',-1873.,-353.,38.,'片区','紫菘学生公寓 紫松宿舍'),
 ('yunyuan','韵苑',1074.,3.,39.,'片区','韵苑学生公寓 韵苑宿舍'),
 ('qinyuan','沁苑',-120.,-481.,42.,'片区','沁苑宿舍 东舍'),
 ('yuyuan','喻园小区',144.,193.,39.,'片区','喻园 教工宿舍 教师公寓'),
 ('w944515200','湖溪河',813.,-76.,20.4,'水系','湖溪'),
 ('w102161670','醉晚路水塘',-552.,-701.,29.5,'水系','光谷体育馆 游泳馆之间'),
 ('w104635263','图书馆东停车场',-861.,-222.,38.,'场地','中心停车场'),
 ('w1528957969','素质拓展场地',-182.,-509.,31.,'体育场馆','攀岩'),
 ('r13705724','中心操场',-286.,-584.,28.1,'体育场馆','主操场 中操 足球场 中心田径场'),
 ('r13706666','西操场',-1538.,-229.,28,'体育场馆','西操 西区 足球场'),
 ('r13708564','东操场',842.,-197.,21.5,'体育场馆','东操 东区 足球场'),
 ('r13709659','附中操场',724.,266.,21.5,'体育场馆','附中 蓝色跑道'),
 ('r14428307','青年园',-1210.,-178.,34.,'花园','源湖 荷花'),
 ('w98865830','爱因斯坦广场',1253.,-50.,36.,'景观','爱因斯坦像 雕塑'),
 ('w98867870','东区篮球场',1003.,-146.,25.,'体育场馆','篮球 韵苑篮球场'),
 ('w103487620','东区网球场',1056.,-186.,26.,'体育场馆','网球'),
 ('w103488143','韵苑网排球场',1100.,-190.,26.6,'体育场馆','排球 网球'),
 ('w687893818','西区网球场',-1701.,-193.,27.,'体育场馆','网球'),
 ('w1023929898','华科大驾校',685.,49.,22.,'场地','驾校 学车'),
 ('w1023929904','华科大附中',626.,295.,24.,'附属设施','附属中学 华科附中 华科大附属中学'),
 ('w102751878','华科幼儿园',-874.,92.,40.,'附属设施','幼儿园'),
 ('w98867852','集贸市场',-801.,201.,42.,'生活服务','集贸 商业街')
]
ALIAS={'w98869006':'南1楼 南一教学楼 行政楼','w1023153414':'图书馆 新馆 主图书馆 中心图书馆 新图书馆',
       'w1023544717':'东9楼 东九 东九教学楼 逸夫教学楼 东九教学大楼','r13699933':'西12楼 西十二楼 西十二 西十二教学楼',
       'w1228689191':'计算机学院 计院 人工智能与自动化学院 计算机大楼 计科大楼 CS',
       'w104635265':'校史馆 校史博物馆','r13705821':'光电楼 武汉光电国家研究中心 新光电大楼',
       'w104350466':'东区南门 东校区门','w221156586':'启明学院 亮胜楼 启明',
       'w988817194':'东一食堂 东一餐厅','w103814566':'东园餐厅 韵苑食堂',
       'w103495763':'百景园食堂 百景园','w1023153563':'光体 光谷体育馆 奥体 体育馆',
       'w98868568':'大活 大学生活动中心','w1007360991':'游泳馆 泳池 体育馆',
       'w103495743':'醉晚亭 镜湖','w98868572':'逸夫科技楼 逸夫楼',
       'w1023544709':'国家脉冲强磁场科学中心 强磁场',
       'w1023544711':'启明学院 恩明楼','w1023153367':'梧桐语','w1023153577':'沁苑10栋 东十舍'}
def points(p):
    return np.round(shapely.get_coordinates(p),2).tolist()
def polydata(p):
    return [[points(r)for r in (a.exterior,*a.interiors)]for a in polygons(p)]
def shorts(name):
    syl=lazy_pinyin(name)
    return ''.join(syl)+' '+''.join(v[:1] for v in syl)
def write(file,js):
    (OUT/file).write_text(json.dumps(js,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def wordmark():
    for style,aspect in [('name',7.95),('seal',1.)]:
        p=identity(style)
        path=[]
        for t in polygons(p):
            for ring in [t.exterior,*t.interiors]:
                xy=' '.join('%.2f,%.2f'%((x+.5)*aspect*100+1,(.5-y)*100+1)for x,y in ring.coords[:-1])
                path.append('M'+xy+'Z')
        markup='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g 102"><path fill="#143e34" fill-rule="evenodd" d="%s"/></svg>'%(aspect*100+2,' '.join(path))
        (ROOT/'viewer'/('hust-'+style+'.svg')).write_text(markup,encoding='utf-8')
def catalog(g):
    c=g.c;s=c.s
    book={}
    poses=[]
    for key,title,zone,feature,camera,note in PLATES:
        poses.append(dict(id=key,title=title,zone=zone,feature=feature,view=camera,note=note))
    for k,b in c.specs.items():
        v=b.rec()
        p=c.bld[k].g.simplify(.109)
        v['foot']=polydata(p)
        v['title']=b.name or (b.addr or b.zone)+' · '+b.group
        v['span']=round(max(fitrect(p)[2:4]),2)
        v['z']=round(b.ground+b.height*.54,2)
        v['alias']=(v.get('alias','')+' '+ALIAS.get(k,'')).strip()
        v['py']=shorts(b.name) if b.name else ''
        book[k]=v
    for k,t,x,y,z,group,alias in PLACES:
        if k in book:continue
        book[k]=dict(id=k,name=t,title=t,x=x,y=y,z=z,group=group,zone=district(x,y),alias=alias,py=shorts(t))
        if k in s.areas:
            p=s[k].g;book[k]['span']=round(min(420,max(fitrect(p)[2:4])))
    for key in ['n1179083162','n1179083164','n1179089188','n1260855436','n4807102395','n6137810091','n9401762974','n9401762975',
                'n9442093418','n9442093419','n9452574184','n9452603087','n13360719876','n11395860769','n9139463530','n13360728739']:
        f=s[key];x,y=f.p
        t=f.name if key!='n1260855436' else '紫菘门'
        cat='校门' if '门' in t else '教学科研' if '学院' in t else '景观'
        book[key]=dict(id=key,name=t,title=t,x=x,y=y,z=round(g.z(x,y)+2.42,2),group=cat,zone=district(x,y),alias=f.name,py=shorts(t))
    waters=[]
    for f in c.water:
        waters.append(dict(id=f.id,level=g.waters[f.id],p=polydata(f.g.simplify(.18))))
        if f.id not in book and f.name:
            t=f.name;x,y=f.p
            book[f.id]=dict(id=f.id,name=t,title=t,x=round(x,2),y=round(y,2),z=g.waters[f.id],group='水系',zone=district(x,y),alias='东九湖 东九水库' if t=='东九湖' else '',py=shorts(t),span=round(min(600,max(fitrect(f.g)[2:4]))))
    road_names=defaultdict(list)
    for f in c.roads:
        if f.name and not fastway(f) and f.g.length>13 and f.g.intersection(c.base).length>6:road_names[f.name].append(f)
    for title,fs in road_names.items():
        key='road-'+fs[0].id
        a=max(fs,key=lambda f:f.g.length)
        p=a.g.interpolate(.5,normalized=True)
        book[key]=dict(id=key,name=title,title=title,x=round(p.x,2),y=round(p.y,2),z=round(g.z(p.x,p.y),2),group='道路',zone=district(p.x,p.y),
            route=[points(f.g.simplify(.48))for f in fs],span=round(min(350.,a.g.length*.41)),py=shorts(title),alias='')
    elements=[]
    for f in c.roads:
        if f.g.length<5:continue
        elements.append({'k':f.id,'n':f.name,'w':round(rdwidth(f),2),'t':0 if path(f) else 2 if fastway(f) else 1,'v':points(f.g.simplify(.55))})
    data=dict(places=list(book.values()),poses=poses,land=points(c.land.exterior),bounds=c.land.bounds,waters=waters,center=CENTER,roads=elements,
        fields=[points(f.g.exterior)for f in c.fields],grounds=[polydata(p.g) for p in c.pitches if p.g.area>2200],boundary=polydata(c.base.simplify(.71)),
        stats={'buildings':len(c.bld),'plots':sum(bool(b.name)for b in c.specs.values()),
               'area':round(c.bound.area),'trees':json.loads((OUT/'plants.json').read_text())['trees']})
    write('catalog.json',data)
    write('views.json',poses)
    print('catalog',len(book),'entries',len(poses),'views',data['stats'])
if __name__=='__main__':
    wordmark()
    catalog(ground())
