"""A3 orthographic register, generated directly from the 638 exported objects.
All six views on one drawing share a true parallel projection scale.
"""
from book import *
import reportlab.rl_config as config
from collections import Counter,defaultdict
import time,sys,json,math
config.useA85=0
HOME=ROOT/'viewer/orthos'
OUT=OUTPDF/'HUST-Buildings.pdf'
DRAFT=TMP/'buildings-proof.pdf'
OUTCACHE=ROOT/'.work/register'
OUTCACHE.mkdir(exist_ok=True)
DATA=json.loads((ROOT/'viewer/ortho-data.js').read_text(encoding='utf8').split('=',1)[1].strip()[:-1])
ZONES=['紫菘','西区','西家属区','中区','喻园与东家属区','喻家山','沁苑与东区','东校区','韵苑','喻家湖']
PARTS={z:[e for e in DATA if e['zone']==z]for z in ZONES}
CODES={z:f'D{i:02}' for i,z in enumerate(ZONES,1)}
CODES.update({v['id']:f'{i:03}' for i,v in enumerate((e for g in PARTS.values()for e in g),1)})
assert sum(map(len,PARTS.values()))==638 and max(map(len,PARTS.values()))<=105
FACES=['a','p','s','e','n','w']
T={'a':'东南轴测','p':'屋顶平面','s':'南立面','e':'东立面','n':'北立面','w':'西立面'}
SRC={'OSM':'开放街图建筑','OSM-area':'开放街图场地','GBA':'GBA 建筑轮廓','interpretation':'场地补绘','':'中轴组合'}
BASIS={'GBA+type':'GBA 与建筑类型','photo/type':'影像与类型','OSM-levels':'地图层数','type':'类型推算','reference':'公开资料校正','interpretation':'场地判读','OSM-height':'地图高度','':'立面与场地判读'}
SKY='#e7eee7';LIGHT='#f3f6ef'
def jump(c,k,x,y,w,h):
    c.linkRect('',k,(x,y,x+w,y+h),relative=1,thickness=0)
def page(c,key,title,level):
    c.bookmarkPage(key,fit='Fit')
    c.addOutlineEntry(title,key,level=level,closed=level==0)
    c.scale(mm,mm);c.setLineJoin(1);c.setLineCap(1)
def finish(c,zone=None):
    line(c,(14,16),(406,16),DARK,.29)
    text(c,14,9.4,'华中科技大学洪山主校区     /     建筑单体图集',2.81,'u',DARK)
    text(c,97,9.4,'© OpenStreetMap contributors    ·    GlobalBuildingAtlas    ·    CC BY-NC 4.0',2.59,'en',MUTED)
    if zone:
        text(c,339,9.4,'分区目录',2.97,'ub',DARK,1)
        jump(c,CODES[zone],308,5,34,10.65)
    if c.getPageNumber()>1:
        text(c,374,9.4,'总索引',2.97,'ub',DARK,1)
        jump(c,'Index',346,5,31,10)
    text(c,406,9.4,f'{c.getPageNumber():03}',3.62,'rom',DARK,1)
    c.showPage()
def cover(c):
    page(c,'Index','建筑单体图集 · 分区索引',0)
    identity_strip(c,14,268,.82)
    text(c,406,275,'Cupid-华中科技大学三维校园',5.0,'ub',DARK,1,spacing=.24)
    line(c,(14,261),(406,261),DARK,.4)
    text(c,14,234,'建筑单体图集',16.2,'zh',DARK,spacing=1.5)
    text(c,15,220,'637 个建筑对象　 /　 1 组南门中轴　 /　 3,828 幅正投影',4.08,'u',MUTED)
    locator(c,17,44,239)
    needle(c,31,171,11)
    for i,z in enumerate(ZONES):
        # Each marker identifies a representative building of its district.
        samples=PARTS[z]
        cx=np.mean([p['x']for p in samples]);cy=np.mean([p['y']for p in samples])
        if z in ('喻家湖','喻家山'):cy=max(p['y']for p in samples)-92
        b=min(samples,key=lambda p:(p['x']-cx)**2+(p['y']-cy)**2)
        x=17+(b['x']+2208)*239/3776;y=44+(b['y']+1056)*239/3776
        fill(c,RUST);pen(c,WHITE,.56);c.circle(x,y,4.1,stroke=1,fill=1)
        text(c,x,y-1.08,f'{i+1:02}',3.1,'eb',WHITE,.5)
        jump(c,CODES[z],x-5.1,y-5.1,10.2,10.2)
    text(c,14,35.2,'阅读方法',4.25,'ub',DARK)
    text(c,14,26.2,'点地图编号或右侧分区进入目录，再点建筑名称打开图纸。每页使用独立比例，按 A3 原尺寸打印并用图示尺复核。',3.66,'u',MUTED)
    text(c,276,242,'分区索引',7.66,'zh',DARK)
    text(c,363,242,'单体数',3.34,'u',MUTED,1)
    text(c,406,242,'图纸编号',3.34,'u',MUTED,1)
    for i,z in enumerate(ZONES):
        yy=224-i*14.4;parts=PARTS[z]
        line(c,(276,yy+9),(406,yy+9),LINE)
        text(c,276,yy,f'{i+1:02}',3.82,'eb',RUST)
        text(c,290,yy,z,4.41,'u',DARK)
        text(c,363,yy,str(len(parts)),4,'en',MUTED,1)
        text(c,406,yy,CODES[parts[0]['id']]+' – '+CODES[parts[-1]['id']],4.21,'en',DARK,1)
        jump(c,CODES[z],275,yy-4.9,131,14.2)
    line(c,(276,88),(406,88),DARK,.26)
    text(c,276,76,'投影与比例',4.5,'ub',DARK)
    para(c,276,66,'图中六视图取自同一导出网格，采用统一比例的平行投影。屋顶图正北朝上，轴测视点在南偏东 29°，俯角 29°。四向立面从该方位看向建筑。',130,3.7,6.4,c=MUTED)
    para(c,276,41,'建筑基面以下的墙裙已裁去。尺寸含女儿墙、檐口和附属构件。',130,3.7,6.4,c=MUTED)
    finish(c)
def directory(c,z):
    rows=PARTS[z];ref=CODES[z]
    page(c,ref,ref+'  '+z+'  /  '+str(len(rows))+' 项',0)
    text(c,14,271,ref,6,'eb',RUST)
    text(c,38,270,z,10,'zh',DARK)
    text(c,406,271,'点选名称进入单体图纸　　/　　'+str(len(rows))+' 项',3.84,'u',MUTED,1)
    line(c,(14,261),(406,261),DARK,.32)
    for i in range(math.ceil(len(rows)/35)):
        x=14+134*i
        for dx,s in [(0,'图号'),(14,'单体名称'),(86,'对象编号')]:text(c,x+dx,252,s,3.05,'ub',DARK)
        text(c,x+124,252,'高 / m',3.05,'ub',DARK,1)
        for j,e in enumerate(rows[i*35:(i+1)*35]):
            y=242.95-j*6.37;k=e['id']
            if j%2==0:rect(c,x-.9,y-1.68,126,6.37,LIGHT)
            text(c,x,y,CODES[k],3.2,'en',RUST)
            fit(c,x+14,y,e['title'],3.29,70.3,'u',DARK)
            text(c,x+86,y,k,2.96,'en',MUTED)
            text(c,x+124,y,f"{e['size'][2]:.1f}",3.16,'en',DARK,1)
            jump(c,k,x-1,y-1.68,126,6.37)
    if len(rows)<=35:
        locator(c,165,54,233)
    elif len(rows)<=70:
        locator(c,286,140,118)
    finish(c)
def scale_for(p):
    # Largest shared standard scale satisfying both column widths and the three rows.
    upper=max(p[k][1]for k in 'ap');lower=max(p[k][1]for k in 'senw')
    required=max(max(p[k][0]for k in FACES)*1000/130,(upper+2*lower)*1000/184)
    n=next(s for s in [50,75,100,125,150,200,250,300,400,500,600,750,800,1000,1250,1500,1750,2000,2500]if s>=required)
    r=1000/n
    a=(upper*r+22)+.54*(184-(upper+lower*2)*r)
    b=(238-a)/2
    assert a>upper*r+21 and b>lower*r+14
    return n,r,a,b
def dim(c,x,y,l,val,angle=0):
    c.saveState();c.translate(x,y);c.rotate(angle)
    for x1 in [0,l]:
        line(c,(x1,-1.75),(x1,1.75),MUTED,.18)
        line(c,(x1-.84,-.84),(x1+.84,.84),DARK,.23)
    line(c,(0,0),(l,0),MUTED,.18)
    text(c,l/2,1.45,f'{val:.2f}',2.86,'en',DARK,.5)
    c.restoreState()
def insert(c,key,path,x,y,w,h,proof):
    # Cap page raster data at 195 dpi. Full-resolution projections are retained in viewer.
    if proof:
        c.drawImage(str(path),x,y,w,h);return
    out=OUTCACHE/path.name
    if not out.is_file()or out.stat().st_mtime<max(path.stat().st_mtime,Path(__file__).stat().st_mtime):
        image=cv2.imdecode(np.fromfile(path,dtype=np.uint8),cv2.IMREAD_COLOR)
        size=tuple(max(1,round(v*195/25.4))for v in (w,h))
        if size[0]<image.shape[1]:image=cv2.resize(image,size,interpolation=cv2.INTER_AREA)
        cv2.imencode('.jpg',image,[cv2.IMWRITE_JPEG_QUALITY,91])[1].tofile(out)
    c.drawImage(str(out),x,y,w,h)
def scene(c,p,proof):
    k=p['id'];z=p['zone'];num=CODES[k]
    page(c,k,num+'   '+p['title']+'   '+k,1)
    text(c,14,271.5,'A–'+num,5.74,'eb',RUST)
    fit(c,41,270.2,p['title'],9.52,200,'zh',DARK)
    text(c,309,271.7,z+'　 /　 '+p['group'],3.86,'u',DARK,1)
    text(c,323,277,'HUST    /    ARCHITECTURE',2.57,'eb',MUTED,spacing=.17)
    text(c,323,270,k,4.27,'en',DARK)
    text(c,406,271,'洪山主校区',4.32,'zh',DARK,1)
    line(c,(14,261),(406,261),DARK,.37)
    n,r,top,bottom=scale_for(p)
    xspan,yspan,high=p['size']
    for x in (163.5,316):
        line(c,(x,23),(x,261),LINE,.23)
    for y in (23+bottom,23+2*bottom):
        line(c,(14,y),(309,y),LINE,.23)
    for i,side in enumerate(FACES):
        X=14+(i%2)*153
        Y=261-(top if i>=2 else 0)-(bottom if i>=4 else 0)
        hh=top if i<=1 else bottom
        text(c,X+1.2,Y-7.4,'0'+str(i+1),2.84,'eb',RUST)
        text(c,X+9.3,Y-7.4,T[side],3.29,'ub',DARK)
        u,v,base=p[side]
        iw,ih=u*r,v*r
        cx=X+70.5
        y=Y-hh/2-3.6-ih/2
        if side=='p':y+=4
        if side in 'senw':
            # All four elevation drawings use exactly the same baseline offset.
            y=Y-hh/2-3.27-high*r/2-base*r
        assert y>=Y-hh-.02 and y+ih<=Y-4,(k,side)
        insert(c,k,HOME/(k+'-'+side+'.jpg'),cx-iw/2,y,iw,ih,proof)
        if side=='p':
            dim(c,cx-xspan*r/2,y+ih/2-yspan*r/2-6.33,xspan*r,xspan)
            dim(c,cx-xspan*r/2-2.8,y+ih/2-yspan*r/2,yspan*r,yspan,90)
            text(c,X+140,Y-7.4,'N',3,'eb',DARK,1)
            line(c,(X+134,Y-7.5),(X+134,Y-4.5),DARK,.26)
            for d in [-1,1]:line(c,(X+134,Y-4.5),(X+134+d*.78,Y-5.68),DARK,.3)
        elif side in 'senw':
            level=y+base*r
            line(c,(cx-iw/2-1.6,level),(cx+iw/2+1.6,level),MUTED,.16)
            if side=='s':dim(c,cx-iw/2-2.45,level,high*r,high,90)
    text(c,323,252,'校内位置',3.67,'ub',DARK)
    text(c,406,252,'N ↑',3.3,'u',MUTED,1)
    locator(c,322,185,85,(p['x'],p['y']))
    line(c,(323,182),(406,182),LINE)
    text(c,323,173,'模型量测',3.74,'ub',DARK)
    text(c,406,173,'m',3.52,'en',MUTED,1)
    origin=BY[k].get('ground',38.15)
    fields=[('东西跨度',f'{xspan:.2f}'),('南北跨度',f'{yspan:.2f}'),('最高点距基面',f'{high:.2f}'),
            ('基面高程',f'{origin:.2f}'),('屋顶最高高程',f'{origin+high:.2f}'),
            ('索引点东坐标',f"{p['x']:.2f}"),('索引点北坐标',f"{p['y']:.2f}")]
    for i,(label,val)in enumerate(fields):
        yy=163-i*7.15
        text(c,323,yy,label,3.32,'u',MUTED)
        text(c,406,yy,val,3.73,'en',DARK,1)
    line(c,(323,114),(406,114),LINE)
    opt=[('轮廓来源',SRC[p['geometry']]),('高度依据',BASIS[p['evidence']]),
         ('索引轮廓面积',f"{p['area']:,.1f} ㎡"if p['area']else'组合对象'),('网格三角面',f"{p['tris']:,}")]
    for i,(label,val)in enumerate(opt):
        yy=104.2-i*7.8
        text(c,323,yy,label,3.32,'u',MUTED);text(c,406,yy,val,3.37,'u',DARK,1)
    line(c,(323,74),(406,74),LINE)
    text(c,323,64,'A3　比例',3.62,'ub',DARK)
    text(c,406,64,'1 / '+f'{n:,}',4.66,'eb',DARK,1)
    length=max(t for t in [.5,1,2,5,10,15,20,25,30,40,50,60,75,100,120,150]if r*t<73)
    for i in range(4):
        rect(c,324+r*length*i/4,51,length*r/4,1.44,DARK if not i%2 else WHITE,DARK,.14)
    text(c,324,54.3,'0',2.65,'en',DARK)
    text(c,324+length*r,54.3,str(length)+' m',2.73,'en',DARK,.5)
    finish(c,z)
def generate(proof):
    out=DRAFT if proof else OUT
    start=time.monotonic()
    c=canvas.Canvas(str(out),pagesize=(420*mm,297*mm),pageCompression=1)
    c.setTitle('Cupid-华中科技大学三维校园 · 建筑单体图集')
    c.setAuthor('Cupid-qrq')
    c.setSubject('Projected elevations, roof plans and axonometric views of the campus model')
    draw_locator(c)
    if proof:
        for zone,rows in PARTS.items():
            PARTS[zone]=[p for i,p in enumerate(rows)if i<2 or p['id']in ['w98869006','w1023544717','gate','w103495743','r13699933']or p['size'][2]>68 or len(p['title'])>=20]
    cover(c)
    for z in ZONES:
        directory(c,z)
        for p in PARTS[z]:scene(c,p,proof)
        print('Pages',c.getPageNumber()-1,z,round(time.monotonic()-start,1),flush=True)
    c.save()
    print(out,out.stat().st_size,round(time.monotonic()-start,2))
if __name__=='__main__':generate('--proof'in sys.argv)
