"""A1 plan at 1:5,000, using the same local azimuthal equidistant coordinates.
The field artwork is rasterized only for shaded relief and the tree canopy.
Roads, contours, buildings, line work, lettering and the index remain vector.
"""
from pathlib import Path
import numpy as np,cv2,contourpy,sys,json,math
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from shapely.affinity import translate
from landscape import *
from sports import along
from planting import load_plants,RADIUS
from inscriptions import identity
from PIL import Image
from functools import lru_cache
from scipy.ndimage import gaussian_filter

PAGEW,PAGEH=841,594
OUTPDF=ROOT/'output/pdf';OUTPDF.mkdir(exist_ok=True,parents=True)
TMP=ROOT/'.work/pdfs';TMP.mkdir(exist_ok=True,parents=True)
INK='#133e36';MOSS='#2a6252';MUTED='#4c7469';GOLD='#b9512c'
BLUE='#286a75';PAPER='#f8f6ed'
def init_type():
    fontdir=Path('C:/Windows/Fonts')
    for key,name in [('u','msyh.ttc'),('ub','msyhbd.ttc'),('zh','STZHONGS.TTF'),('kai','simkai.ttf'),
                     ('en','arial.ttf'),('eb','arialbd.ttf'),('rom','georgia.ttf'),('times','times.ttf')]:
        if key not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont(key,str(fontdir/name)))
init_type()
@lru_cache(maxsize=1200)
def color(c):
    return HexColor(c) if isinstance(c,str) else c
def fill(p,c):p.setFillColor(color(c))
def pen(p,c,lw):p.setStrokeColor(color(c));p.setLineWidth(lw)
def line(p,a,b,c,width=.24):
    pen(p,c,width);p.line(*a,*b)
def rect(p,x,y,w,h,c,stroke=None,lw=.22):
    if c:fill(p,c)
    if stroke:pen(p,stroke,lw)
    p.rect(x,y,w,h,fill=bool(c),stroke=bool(stroke))
def text(p,x,y,v,size=4,font='u',c=INK,align=0,halo=None,angle=0,spacing=0):
    if not v:return
    p.saveState();p.translate(x,y);p.rotate(angle)
    width=pdfmetrics.stringWidth(v,font,size)+spacing*(len(v)-1)
    if halo:
        p.saveState()
        pen(p,halo,size*.36);p.setLineJoin(1)
        t=p.beginText(-width*align,0)
        t.setFont(font,size);t.setCharSpace(spacing)
        t.setTextRenderMode(1);t.textOut(v);p.drawText(t)
        p.restoreState()
    t=p.beginText(-width*align,0)
    t.setFont(font,size);t.setCharSpace(spacing);t.setTextRenderMode(0)
    t.setFillColor(color(c));t.textOut(v);p.drawText(t);p.restoreState()
def drawpoly(p,g,fc,sc=None,lw=.2,xf=None):
    if not g or g.is_empty:return
    d=p.beginPath()
    for poly in polygons(g):
        for r in [poly.exterior,*poly.interiors]:
            pts=list(r.coords)
            if xf:pts=[xf(x,y) for x,y in pts]
            d.moveTo(*pts[0])
            for v in pts[1:-1]:d.lineTo(*v)
            d.close()
    if fc:fill(p,fc)
    if sc:pen(p,sc,lw)
    p.drawPath(d,stroke=bool(sc),fill=bool(fc),fillMode=0)
def logo(p,key,x,y,w,h,c=INK):
    drawpoly(p,identity(key),c,xf=lambda a,b:(x+w*(.5+a),y+h*(.5+b)))
def route(p,shape,col,width,xf=None):
    if shape.is_empty:return
    d=p.beginPath();used=False
    for seg in lines(shape):
        pts=list(seg.coords)
        if len(pts)<2:continue
        if xf:pts=[xf(*a) for a in pts]
        d.moveTo(*pts[0])
        for a in pts[1:]:d.lineTo(*a)
        used=True
    if used:pen(p,col,width);p.drawPath(d,stroke=1,fill=0)
def scale_bar(p,x,y,length=100,full=500,s=3.1):
    for j in range(5):
        rect(p,x+j*length/5,y,length/5,1.53,INK if j%2==0 else PAPER,INK,.185)
    for i in range(6):
        text(p,x+length*i/5,y+3.37,str(int(i*full/5))+(' m' if i==5 else ''),s,'en',INK,.5)
def needle(p,x,y,h=14):
    text(p,x,y+h+2.58,'N',4.14,'eb',INK,.5)
    for side,fc in [(-1,INK),(1,PAPER)]:
        d=p.beginPath();d.moveTo(x,y+h);d.lineTo(x+h*.26*side,y);d.lineTo(x,y+2.03);d.close()
        fill(p,fc);pen(p,INK,.3);p.drawPath(d,fill=1,stroke=1)
def arial_hillshade(g,density=2):
    fn=TMP/'vegetation.png'
    if fn.exists() and '--refresh' not in sys.argv:return fn
    X0,Y0,X1,Y1=-2208,-1056,1568,1760
    h=g.h[::-1].copy()
    dn,de=np.gradient(gaussian_filter(h,1.7),4)
    shade=np.clip((dn+de)*-42.,-24.,24.)
    rng=np.random.default_rng(577)
    a=np.clip((h-42)/100,0,1)[:,:,None]
    terrain=np.array([222,231,211])+(np.array([108,159,128])-np.array([222,231,211]))*a
    terrain=terrain+shade[:,:,None]+gaussian_filter(rng.normal(0,2.7,h.shape),.86)[:,:,None]
    land=cv2.resize(np.clip(terrain,0,255).astype('uint8'),((X1-X0)*density,(Y1-Y0)*density),interpolation=cv2.INTER_CUBIC)
    # Shaded circles follow the same sequentially stored species and the real
    # crown radius formula, painted from lower to higher vegetation.
    trees=load_plants()
    for x,y,z,yaw,h,rf,value,code in trees[np.argsort(trees[:,4])]:
        spec=int(code//10)
        if spec==9 and h<1.25:continue
        radius=round(RADIUS[spec]*h*rf*density)
        v=round((Y1-y)*density);u=round((x-X0)*density)
        h0=np.clip((z-48)/95,0,1)
        base=np.array([[168,199,150],[141,180,139],[143,181,146],[196,202,126],[120,162,131],
             [169,189,126],[179,201,157],[119,164,127],[189,173,125],[179,198,157]])[spec]
        c=np.clip(base*(1.-h0*.142)*(.71+.29*value),0,255)
        cv2.circle(land,(u+1,v+1),max(1,radius),tuple(map(int,c*.84)),-1)
        cv2.circle(land,(u,v),max(1,radius),tuple(map(int,c)),-1)
        if radius>3:cv2.circle(land,(u-radius//5,v-radius//5),max(1,int(radius*.63)),tuple(map(int,c*1.058)),-1)
    Image.fromarray(land).save(fn,compress_level=3)
    return fn
COLORS={
 '教学科研':'#687e78','文化场馆':'#aa603f','配套设施':'#a9ad9c','行政服务':'#819088','学生宿舍':'#b99b70',
 '体育场馆':'#a95a45','生活服务':'#ba8559','景观':'#986547','居住':'#adb2a4','附属设施':'#909f95'}
class Plate:
    def __init__(self,g):
        self.g=g;self.c=g.c
        self.book=json.loads((OUT/'catalog.json').read_text('utf-8'))
        self.places={p['id']:p for p in self.book['places']}
        self.views=self.book['poses']
        self.p=canvas.Canvas(str(OUTPDF/'HUST-Plan.pdf'),pagesize=(PAGEW*mm,PAGEH*mm),pageCompression=1)
        self.p.setTitle('Cupid-华中科技大学三维校园 · 洪山主校区总平面图')
        self.p.setAuthor('Cupid-qrq')
        self.p.setSubject('洪山主校区 · 1:5000 · A1')
        p=self.p;p.scale(mm,mm);p.setLineJoin(1);p.setLineCap(1)
        self.s=.2;self.x=482.5;self.y=226.
        self.boxes=[]
    def xy(self,x,y):return self.x+self.s*x,self.y+self.s*y
    def rectilinear(self,f):
        return [(self.x+self.s*x,self.y+self.s*y) for x,y in f.g.coords]
    def frame(self):
        p=self.p
        rect(p,0,0,PAGEW,PAGEH,PAPER)
        for j in range(-2300,1700,100):
            x,_=self.xy(j,0)
            line(p,(x,17),(x,577),'#e0e4d9' if j%500==0 else '#efeee4',.177 if j%500==0 else .1)
        for j in range(-1000,1800,100):
            _,y=self.xy(0,j)
            line(p,(17,y),(824,y),'#e2e5da' if j%500==0 else '#efeee4',.177 if j%500==0 else .1)
        rect(p,16.5,16.5,808,561,None,'#9fae9e',.224)
        for j in range(-2200,1700,100):
            x,_=self.xy(j,0)
            for y,sgn in [(16.5,1),(577.5,-1)]:
                line(p,(x,y),(x,y+sgn*(2.54 if j%500==0 else 1.24)),MUTED,.193)
                if j%500==0:text(p,x,y+(-4.5 if sgn>0 else 1.88),('+' if j>0 else '')+str(j),2.33,'en',MUTED,.5)
        for j in range(-1000,1800,100):
            _,y=self.xy(0,j)
            for x,sgn in [(16.5,1),(824.5,-1)]:
                line(p,(x,y),(x+sgn*(2.54 if j%500==0 else 1.24),y),MUTED,.193)
                if j%500==0:text(p,x+(-2 if sgn>0 else 4.6),y,('+' if j>0 else '')+str(j),2.33,'en',MUTED,.5,angle=90)
    def relief(self):
        p=self.p;g=self.g
        land=self.c.land
        drawpoly(p,translate(land,5,-6),'#cdd4c6',xf=self.xy)
        p.saveState()
        ring=p.beginPath()
        for i,(x,y) in enumerate(land.exterior.coords):
            if i==0:ring.moveTo(*self.xy(x,y))
            else:ring.lineTo(*self.xy(x,y))
        ring.close();p.clipPath(ring,stroke=0)
        fn=arial_hillshade(g)
        p.drawImage(str(fn),*self.xy(-2208,-1056),3776*self.s,2816*self.s)
        # Smooth 10 metre terrain lines, with a heavier index every 50 metres.
        contour=contourpy.contour_generator(x=np.arange(-2208.,1569.,4.),y=np.arange(-1056.,1761.,4.),z=gaussian_filter(g.h,2.7))
        p.saveState();p.setStrokeAlpha(.38)
        for level in range(20,150,5):
            for arr in contour.lines(level):
                if len(arr)<16:continue
                q=LineString(arr).simplify(.96)
                if q.length>=35:route(p,q,'#658a71' if level%25==0 else '#799881',.22 if level%25==0 else .109,self.xy)
        p.restoreState()
        for f in self.c.water:
            drawpoly(p,f.g,'#7db9be','#5d9c9d',.22,self.xy)
            for d,k in [(4.2,'#73b3bc'),(10.6,'#6eaeb8'),(20.8,'#68a7b3')]:
                inner=f.g.buffer(-d,quad_segs=2)
                if not inner.is_empty:drawpoly(p,inner,k,xf=self.xy)
        rail=sorted(self.c.roads,key=lambda f:0 if path(f) else 2 if fastway(f) else 1)
        for drawedge in [True,False]:
            for f in rail:
                w=rdwidth(f)*self.s
                if path(f):w=max(.35,w)
                cls='foot' if path(f)else 'main' if fastway(f) else 'road'
                if drawedge:route(p,f.g,'#c4ccba' if cls=='foot' else '#a6aa94',w+.24,self.xy)
                else:route(p,f.g,{'foot':'#faf9e9','main':'#dacfad','road':'#fffdf2'}[cls],w,self.xy)
        for f in rail:
            if fastway(f):
                p.setDash(1.16,.86);route(p,f.g,PAPER,.156,self.xy);p.setDash()
        for sport in self.c.pitches:
            col={'tennis':'#7ca18b','basketball':'#8ba7a3','volleyball':'#9eb6a3','badminton':'#84a7a2','soccer':'#8cae7d'}.get(sport.get('sport'),'#9ab689')
            drawpoly(p,sport.g,col,PAPER,.19,self.xy)
            if sport.g.area>110 and sport.g.area<1000:
                q,w,l=along(sport)
                route(p,LineString([q.xy(-w/2,0),q.xy(w/2,0)]),PAPER,.136,self.xy)
        for f in self.c.fields:
            q,w,l=along(f)
            spine=LineString([q.xy(0,-42.195),q.xy(0,42.195)])
            drawpoly(p,spine.buffer(46.3),'#af6853'if f.id!='r13709659'else'#5d8ba9',PAPER,.224,self.xy)
            for i in [2,4,6]:drawpoly(p,spine.buffer(36.5+i*1.22),None,'#f9e5d3',.084,self.xy)
            drawpoly(p,spine.buffer(36.5),'#8fb183',PAPER,.185,self.xy)
            drawpoly(p,q.rect(0,0,63.6,99.),None,'#f1f2df',.161,self.xy)
            route(p,LineString([q.xy(-31.8,0),q.xy(31.8,0)]),PAPER,.121,self.xy)
            drawpoly(p,Point(q.x,q.y).buffer(8.1),None,PAPER,.135,self.xy)
            for s in (-1,1):drawpoly(p,q.rect(0,s*41.4,39.9,16.2),None,PAPER,.138,self.xy)
        # Restrained shadows give otherwise small buildings some visible relief.
        for k,b in self.c.specs.items():
            offset=min(b.height*.146,7.8)
            drawpoly(p,translate(self.c.bld[k].g,offset,-offset),'#a1b19a',xf=self.xy)
        for k,b in self.c.specs.items():
            g0=self.c.bld[k].g
            drawpoly(p,g0,COLORS.get(b.group,'#959c88'),'#fcf9ef',.167,self.xy)
        p.restoreState()
        drawpoly(p,land,None,'#6e8976',.233,self.xy)

    def head(self):
        p=self.p
        x=33;yt=561
        logo(p,'seal',x,yt-20.,20.,20.)
        logo(p,'name',x+25.4,yt-13.9,91.,11.5)
        text(p,x+26.,yt-19.5,'HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY',2.67,'en',INK,spacing=.311)
        text(p,x,yt-50.3,'洪山主校区模型总平面图',15.7,'zh',INK,spacing=.72)
        text(p,x,yt-63.3,'Cupid-华中科技大学三维校园',4.51,'u',MUTED,spacing=.23)
        line(p,(x,yt-71.1),(x+179.9,yt-71.1),INK,.42)
        text(p,x,yt-80.3,'1 : 5 000',6.91,'rom',INK)
        text(p,x+33.8,yt-79.67,'A1 横版原尺寸',3.6,'u',MUTED)
        scale_bar(p,x+78.8,yt-81.4,100,500,2.92)
        text(p,x,yt-95.64,'等高距 5 米    /    大地基准 WGS 84    /    局部东、北坐标（米）',3.45,'u',MUTED)
        text(p,x,yt-102.53,'模型原点    114.417° E   ·   30.517° N',3.45,'u',MUTED)
        # Informal geographic grouping is shared with the browser filmstrip.
        text(p,235,555,'取景索引',7.69,'zh',INK,spacing=.39)
        text(p,278.5,555.53,'36 个编号与三维漫游、Blender 时间线对应',3.53,'u',MUTED)
        line(p,(235,548.85),(578,548.85),MUTED,.226)
        for i,v in enumerate(self.views):
            col,row=divmod(i,9)
            x0=235+col*85.9;y0=539.47-row*9.21
            text(p,x0,y0,'%02d'%(i+1),4.41,'eb',GOLD)
            text(p,x0+9.61,y0,v['title'],4.186,'u',INK)
        needle(p,799.,538.,17.21)
        # Legend sits in the space to the west of the ridge.
        text(p,34,413.84,'图例',6.58,'zh',INK)
        line(p,(34,407.77),(143,407.77),MUTED,.231)
        for j,(label,c) in enumerate([('教学科研','#687e78'),('文化与体育','#aa603f'),
                ('学生宿舍','#b99b70'),('生活服务','#ba8559'),('行政与附属','#819088'),
                ('住宅与配套','#adb2a4'),('绿地与树冠','#9dc28d'),('水系','#6daebb')]):
            x0=34+(j%2)*57;y0=396.15-10.43*(j//2)
            rect(p,x0,y0,8.,4.27,c)
            text(p,x0+11.71,y0+.48,label,3.94,'u',INK)
        # Self-contained attribution, outside the shaded area.
        text(p,29,37.36,'Cupid',4.71,'zh',INK)
        text(p,420.5,5.8,'Map data © OpenStreetMap contributors     /     GlobalBuildingAtlas · Zhu et al.  CC BY-NC 4.0     /     Copernicus DEM · Sentinel-2     /     Meta & WRI     /     SRTM',2.68,'en',MUTED,.5,spacing=.21)
    def occupied(self,r):
        x,y,w,h=r
        return any(x<q[0]+q[2] and x+w>q[0] and y<q[1]+q[3] and y+h>q[1] for q in self.boxes)
    def spots(self):
        p=self.p
        # Points on top of the podium are paired with short leaders.
        custom={'all':(-218,447),'west':(-1778,-95),'east':(1266,-264),
                'hill':(-439,718),'lake':(816,1314),'avenue':(-426.,103.1),
                'hongmian':(-900.,-164.),'huazhong':(-944.,-99.),'zuiwan':(-503.,-137.),
                'library':(-1098.,-268.),'reading':(-1003.,-221.),'museum':(-911.,-358.5),
                'truss':(-856.,-336.3),'river':(891,152)}
        # Offsets measured in print millimetres. All other places use the footprint centroid.
        offsets={'gate':(0,-4),'all':(0.,0),'eastgate':(-4.,-4.),'reading':(2.,1.),'museum':(-2.,-2.3),'truss':(2.,3.4)}
        small={'ai':'计算机与人工智能大楼','gravity':'精密重力中心','hill':'喻家山　149.5 m','avenue':'喻园大道','truss':'校史馆庭院','eastgate':'东校区南门'}
        sides0={'library':-1,'reading':1,'truss':1,'west12':-1,'gate':-1,'pagoda':-1,'river':-1,'mach':1,'museum':-1,'swim':1,'sunflower':1,'wutong':1,'arena':1,'zisong':-1,'light':-1,'eastgate':1}
        spots=[]
        for i,v in enumerate(self.views):
            po=self.places[v['feature']]
            key=v['id'];cx,cy=self.xy(*custom.get(key,(po['x'],po['y'])))
            dx,dy=offsets.get(key,(0.,0.))
            x,y=cx+dx,cy+dy
            spots.append((i,v,key,x,y))
            self.boxes.append((x-4.7,y-4.7,9.4,9.4))
            if abs(dx)+abs(dy)>3.9:line(p,(x,y),(cx,cy),INK,.397)
        for i,v,key,x,y in spots:
            size=4.9 if key in ('hill','lake','west','east','all')else 4.04
            base=small.get(key,v['title']);num='%02d'%(i+1)
            w=pdfmetrics.stringWidth(base,'ub',size)+2.23;h=size+2.32
            side=sides0.get(key,1)
            seq=[(sign,x+sign*dd,y+dy)for dd,dy in [(4.87,0),(5.,6.9),(5.,-6.9),(9.1,9.1),(9.1,-9.1),(8.4,13.),(8.4,-13.)] for sign in [side,-side]]
            for sign,x0,y0 in seq:
                l=x0-(w if sign==-1 else 0)
                rect0=(l,y0-h*.5,w,h)
                if self.occupied(rect0):continue
                break
            else:
                sign=side;x0=x+side*7.26;y0=y+18.49;l=x0-(w if sign==-1 else 0);rect0=(l,y0-h*.5,w,h)
            self.boxes.append(rect0)
            if abs(y-y0)>2:
                line(p,(x,y),(x0+sign*1.42,y0),PAPER,1.32)
                line(p,(x,y),(x0+sign*1.42,y0),MOSS,.367)
            text(p,l+1.13,y0-size*.36,base,size,'ub',INK,halo=PAPER)
            pen(p,PAPER,.59);fill(p,MOSS if key in ('all','west','east') else GOLD)
            p.circle(x,y,3.56,fill=1,stroke=1)
            text(p,x,y-1.121,num,3.27,'eb','#fffdf3',.5)
    def detail_labels(self):
        p=self.p
        # Key geographic names. The index never subdivides a single building.
        preferred=['东操场','西操场','喻园小区','沁苑','东九湖','东十七楼','韵苑体育馆','经济学院','管理学院',
                   '百景园餐厅','逸夫科技楼','公共管理学院','建校纪念碑','启明学院','大学生活动中心','紫菘学生活动空间',
                   '博士生公寓 1栋','主校区研究生公寓 · 东楼','华科大附中','华中科技大学学术交流中心','西北门','紫菘门','南三门','南四门','南二门',
                   '图书馆老馆','东区篮球场','附中操场','武术馆','博物馆','东教工食堂','西区综合体','东山','爱因斯坦广场','韵苑学生食堂','西二食堂']
        rows=sorted([v for v in self.places.values() if v['name'] and v['id']not in {t['feature']for t in self.views}
            and (v['name']in preferred or v.get('area',0)>920 and v['group']not in ('居住','附属设施','配套设施'))],
            key=lambda v:preferred.index(v['name']) if v['name']in preferred else 45-v['area']/5000)
        for v in rows:
            name=v['name'];fav=name in preferred
            if len(name)>10 and not fav or name.startswith(('主校区研究生公寓','喻园','高层小区')):continue
            x,y=self.xy(v['x'],v['y'])
            s=3.51 if fav else 2.84
            if name in ('东九湖','东操场','西操场','沁苑'):s=4.21
            w=pdfmetrics.stringWidth(name,'u',s)+2.4;h=s+2.03
            if x<31 or x>807 or y<28:continue
            if self.occupied((x-w*.5,y-h*.5,w,h)):continue
            self.boxes.append((x-w*.5,y-h*.5,w,h))
            text(p,x,y-s*.351,name,s,'u',BLUE if v['group']=='水系'else INK,.5,halo='#f7f7e9')
        self.roads()
    def roads(self):
        p=self.p
        skip={'红棉路','醉晚路','喻园大道','华中路'}
        for r in self.book['places']:
            if 'route'not in r or r['name']in skip:continue
            a=max([LineString(pts) for pts in r['route']],key=lambda ln:ln.length)
            if a.length<87:continue
            for f in [.53,.38,.72,.26,.84,.646]:
                x0,y0=a.interpolate(f,normalized=True).coords[0]
                x1,y1=a.interpolate(f+.04,normalized=True).coords[0]
                x,y=self.xy(x0,y0);ang=math.atan2(y1-y0,x1-x0)
                w=len(r['name'])*3.24+3.17
                rw,rh=w*abs(cos(ang))+4.5,w*abs(sin(ang))+4.5
                rect0=(x-rw*.5,y-rh*.5,rw,rh)
                if self.occupied(rect0):continue
                self.boxes.append(rect0)
                rot=math.degrees(ang)
                if rot>92:rot-=180
                if rot< -92:rot+=180
                text(p,x+sin(ang),y-cos(ang),r['name'],2.96,'u','#69563f',.5,PAPER,angle=rot,spacing=.44)
                break
    def make(self):
        self.frame();self.relief();self.head();self.spots();self.detail_labels()
        self.p.showPage();self.p.save()
        print('A1',len(self.views),'viewpoints',len(self.boxes)-len(self.views),'labels')
if __name__=='__main__':Plate(ground()).make()
