"""Architectural plates, view locator and model sections, printed at A3 landscape.
The PDF uses the actual rendered plates. Embedded destinations retain the same
01–36 numbers as the native cameras, the web strip and the A1 index.
"""
from planprint import *
from publication import VIEWS, ENGLISH, filekey, source, read
from pathlib import Path
import argparse,math,csv,sys
from collections import Counter
W,H=420,297
BASE=ROOT/'output'
ARCHIVE=OUTPDF/'HUST-Atlas.pdf'
BOOK=json.loads((ROOT/'viewer/data/catalog.json').read_text(encoding='utf-8'))
BY={p['id']:p for p in BOOK['places']}
V={v['id']:v for v in VIEWS}
NUM={v['id']:i for i,v in enumerate(VIEWS,1)}
FRONT='#fcfbf4';DARK='#123d34';RUST='#ae4e28';LINE='#cad5c9';ASH='#57756c';MINT='#b7d1b9'
BLUEGREY='#d4e3df';TAN='#f4dfae';YELLOW='#f0cc7b';WHITE='#ffffff'
NIGHT='#132637'
def width(label,key,size,spacing=0):return pdfmetrics.stringWidth(label,key,size)+max(0,len(label)-1)*spacing
def fit(p,x,y,label,size,limit,k='u',c=DARK,align=0,spacing=0):
    if not label:return
    r=min(1.,limit/max(.001,width(label,k,size,spacing)))
    text(p,x,y,label,size*r,k,c,align,spacing=spacing*r)
def wrap(s,xmax,font,size):
    final=[];line=''
    for ch in s:
        if ch=='\n':final.append(line);line='';continue
        if line and width(line+ch,font,size)>xmax and ch not in '，。！？）》”〕》、：':
            final.append(line);line=''
        line+=ch
    if line:final.append(line)
    return final
def para(p,x,y,s,w,sz=4.55,step=8.1,font='u',c=DARK,limit=9):
    rows=wrap(s,w,font,sz)
    if len(rows)>limit:raise ValueError((s,rows))
    for row in rows:text(p,x,y,row,sz,font,c);y-=step
    return y
def rectclip(p,x,y,w,h):
    b=p.beginPath();b.rect(x,y,w,h);p.clipPath(b,stroke=0)
def paint(p,filename,x,y,w,h):
    from PIL import Image
    with Image.open(filename)as f:ratio=f.width/f.height
    iw=max(w,h*ratio);ih=iw/ratio
    p.saveState();rectclip(p,x,y,w,h);p.drawImage(str(filename),x+(w-iw)/2,y+(h-ih)/2,iw,ih)
    p.restoreState()
def identity_strip(p,x,y,s=1.,c=DARK):
    p.saveState();p.translate(x,y);p.scale(s,s)
    logo(p,'seal',0,0,18,18,c)
    logo(p,'name',23,5.74,78.4,9.91,c)
    text(p,23.1,.91,'HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY',2.42,'eb',c,spacing=.166)
    p.restoreState()
def draw_locator(p):
    # Draw once in model coordinates. All instances remain vector artwork.
    p.beginForm('map',-2210,-1058,1570,1762);p.setLineJoin(1);p.setLineCap(1)
    def draw(rings,col,stroke=None,lw=3):
        path=p.beginPath()
        for ring in rings:
            path.moveTo(*ring[0])
            for v in ring[1:]:path.lineTo(*v)
            path.close()
        if col:fill(p,col)
        if stroke:pen(p,stroke,lw)
        p.drawPath(path,fill=bool(col),stroke=bool(stroke),fillMode=0)
    draw([BOOK['land']],'#cfdec4','#94ab91',8)
    for lake in BOOK['waters']:
        for poly in lake['p']:draw(poly,'#80b4b3')
    for poly in BOOK['fields']:draw([poly],'#cd946f')
    for line0 in BOOK['roads']:
        if line0['w']<4.5:continue
        path=p.beginPath();path.moveTo(*line0['v'][0])
        for xy in line0['v'][1:]:path.lineTo(*xy)
        pen(p,FRONT,max(7,line0['w']*1.72));p.drawPath(path,stroke=1,fill=0)
    for b in BOOK['places']:
        for poly in b.get('foot',[]):draw(poly,'#688679' if not b.get('custom')else'#4b7163')
    p.endForm()
def locator(p,x,y,w,pt=None,segment=None,ids=False):
    ratio=w/3776
    p.saveState();p.translate(x+2208*ratio,y+1056*ratio);p.scale(ratio,ratio);p.doForm('map');p.restoreState()
    def to(u,v):return x+(u+2208)*ratio,y+(v+1056)*ratio
    if pt:
        at=to(*pt)
        pen(p,WHITE,.59);fill(p,RUST);p.circle(*at,1.71,stroke=1,fill=1)
    if segment:
        a,b=(to(*p)for p in segment)
        for col,wid in [(FRONT,1.9),(RUST,.95)]:line(p,a,b,col,wid)
        for q,key in zip((a,b),'AB'):
            fill(p,RUST);pen(p,FRONT,.52);p.circle(*q,3.21,stroke=1,fill=1)
            text(p,q[0],q[1]-1.12,key,3.18,'eb',WHITE,.5)
    if ids:
        at=[]
        for i,v in enumerate(VIEWS,1):
            sq=to(*v['view'][:2])
            if i==1:continue
            rr=3.34
            cand=[]
            for r in [0,7.8,11,15,19]:
                for a in np.linspace(0,2*pi,13):
                    xx=sq[0]+r*math.cos(a);yy=sq[1]+r*math.sin(a)
                    if any(math.hypot(dx-xx,dy-yy)<7.56 for dx,dy in at):continue
                    if x+2<xx<x+w-2 and y<yy<y+w*.751:cand.append((xx,yy))
                if cand:break
            if not cand:continue
            X,Y=cand[0];at.append((X,Y))
            if math.dist(sq,(X,Y))>4.:
                line(p,sq,(X,Y),DARK,.37)
                fill(p,DARK);p.circle(*sq,.87,fill=1,stroke=0)
            pen(p,FRONT,.35);fill(p,RUST);p.circle(X,Y,rr,stroke=1,fill=1)
            text(p,X,Y-1.1,str(i).zfill(2),3.03,'eb',FRONT,.5)
            p.linkRect('',v['id'],(X-rr,Y-rr,X+rr,Y+rr),relative=1,thickness=0)
def type_hint(v):
    b=BY[v['feature']]
    if v['id']=='axis':return '房产资料 9 层　 /　主立面 8 层窗带　 /　模型估高 34.8 m'
    if b.get('height'):
        data='模型 '+str(b['levels'])+' 层　 /　估高 '+str(round(b['height'],1))+' m　 /　轮廓 '+format(round(b['area']),',')+' m²'
        return data
    if b.get('route'):
        length=sum(sum(math.dist(a,b) for a,b in zip(r,r[1:])) for r in b['route'])
        return '同名线段合计约 '+format(round(length),',')+' m　 /　含分隔路段'
    return {'all':'637 个校内建筑对象　 /　14 处水体　 /　29,372 株乔木',
           'west':'西十二楼　 /　青年园　 /　图书馆　 /　紫菘',
           'east':'东九楼　 /　湖溪河　 /　韵苑　 /　东操场',
           'hill':'主峰模型高程 149.5 m　 /　地形网格间距 4 m',
           'sunflower':'西十二楼南侧　 /　夏季场景　 /　24,979 组花簇',
           'track':'跑道　 /　足球场　 /　看台',
           'gate':'校名石　 /　门房　 /　中轴广场',
           'river':'河湾　 /　拱桥　 /　水岸绿带',
           'wutong':'十四处建筑对象　 /　庭院与步行连廊',
           'bridge':'校园东西向通道　 /　喻家湖路　 /　光谷大道高架',
           'truss':'纪念草坪　 /　校史馆北立面',
           'huxi':'位置推定　 /　玻璃雨篷与门廊',
           'qingnian':'位置推定　 /　园路南端',
           'lake':'模型水面高程约 20.4 m　 /　校园北侧',
           'zisong':'宿舍组团　 /　林荫步道',
           'yunyuan':'宿舍组团　 /　食堂与体育场地'}.get(v['id'],'洪山主校区　 /　三维模型')
class Volume:
    def __init__(self,proof):
        self.proof=proof
        self.path=TMP/'book-proof.pdf'if proof else ARCHIVE
        self.p=p=canvas.Canvas(str(self.path),pagesize=(W*mm,H*mm),pageCompression=1)
        p.setTitle('Cupid-华中科技大学三维校园 · 建筑与环境图录')
        p.setAuthor('Cupid-qrq')
        p.setSubject('洪山主校区 · 36 个机位 · 3 条地形剖面')
        p.setCreator('Cupid-qrq')
        draw_locator(p)
    def page(self,key,title,tone=FRONT,level=0,outline=True):
        p=self.p
        p.bookmarkPage(key,fit='Fit')
        if outline:p.addOutlineEntry(title,key,level,closed=level==0)
        p.scale(mm,mm);p.setLineWidth(.2);p.setLineJoin(1);p.setLineCap(1)
        rect(p,0,0,W,H,tone);return p
    def end(self):
        self.p.showPage()
    def footer(self,c=ASH,rule=LINE,title='HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY'):
        p=self.p
        line(p,(17,17),(403,17),rule)
        text(p,17,8,title,3.05,'eb',c,spacing=.38)
        text(p,352.5,8,'取景索引',3.55,'u',c)
        self.jump('index',348,3,27,12)
        text(p,403,7.65,str(p.getPageNumber()).zfill(2),4.57,'rom',c,1)
    def jump(self,key,x,y,w,h):
        self.p.linkRect('',key,(x,y,x+w,y+h),relative=1,thickness=0)
    def picture(self,key,x,y,w,h,dusk=False,thumb=False):
        if thumb:path=ROOT/'viewer/assets'/(key+'.webp')
        elif dusk:path=ROOT/'viewer/evening'/(key+'.jpg')
        else:path=ROOT/'viewer/plates'/(key+'.jpg')
        if thumb:
            jpg=TMP/('card_'+key+'.jpg')
            if not jpg.exists() or jpg.stat().st_mtime<path.stat().st_mtime:
                im=Image.open(path);im.convert('RGB').save(jpg,quality=91)
            path=jpg
        paint(self.p,path,x,y,w,h)
    def top(self,p,label,title,s='',color=DARK):
        text(p,17,277,label,3.7,'eb',RUST if color==DARK else TAN,spacing=.54)
        text(p,17,254,title,14.5,'zh',color,spacing=.58)
        if s:text(p,403,257,s,4.07,'u',color,1,spacing=.36)
    def cover(self):
        p=self.page('cover','Cupid-华中科技大学三维校园',DARK)
        self.picture('axis',0,74,W,223)
        text(p,17,36,'Cupid-华中科技大学三维校园',17.8,'zh',FRONT,spacing=.48)
        text(p,17,16,'洪山主校区 · 建筑与环境图录',7,'u',TAN,spacing=.55)
        text(p,403,19,'2026',9,'rom',FRONT,1)
        self.end()
    def overview(self):
        p=self.page('overview','读图与范围')
        self.top(p,'01    /    THE CAMPUS','洪山主校区','东西两区机位分布')
        locator(p,12,33,269,ids=True)
        needle(p,29,196,12)
        scale_bar(p,28,174,269/3776*500,500,2.7)
        text(p,17,28,'点击机位编号跳转至对应图版。',3.83,'u',ASH)
        x=299
        text(p,x,226,'校园格局',7.42,'zh',DARK,spacing=.27)
        y=para(p,x,213,'校园依山展开。沿南门广场向北，主楼之后的街坊逐步靠近山脚。向东穿过喻家湖路，地势转低，水面把教学区与生活区分开。',102,4.35,8.1)
        text(p,x,158,'模型中的距离',7.42,'zh',DARK,spacing=.27)
        y=para(p,x,145,'模型采用米制局部坐标，水平和竖向比例一致。图版标注建筑模型高度，三条剖面分别标出水平、竖向比例。',102,4.35,8.1)
        for i,(v,k) in enumerate([('637','校内建筑对象'),('91','专门造型对象'),('36','固定机位')]):
            yy=83-22*i;line(p,(x,yy+10.7),(402,yy+10.7),LINE,.29)
            text(p,x,yy-3,v,9.93,'rom',DARK);text(p,402,yy-1.4,k,4.22,'u',ASH,1)
        self.footer();self.end()
    def index(self):
        p=self.page('index','取景索引')
        self.top(p,'02    /    PLATE INDEX','三十六个取景点','选择图片进入图版　　·　　点击图版编号返回此页')
        for j,v in enumerate(VIEWS):
            col,row=divmod(j,9)
            x=17+col*97.6;y=222.1-row*24.52
            k=v['id'];num=NUM[k]
            line(p,(x,y+20.12),(x+92.1,y+20.12),LINE,.22)
            self.picture(k,x,y-.3,27,16.88,thumb=True)
            text(p,x+32.6,y+11.22,f'{num:02}',3.3,'eb',RUST)
            text(p,x+42.7,y+11.19,v['zone'],3.27,'u',ASH)
            fit(p,x+32.5,y+2.2,v['title'],5.05,59,'ub',DARK)
            self.jump(k,x,y-2,93.,21.8)
        self.footer();self.end()
    def scene(self,v):
        k=v['id'];i=NUM[k];name=v['title'];inverted=k in ('gate','pagoda','truss','swim','yuan','zuiwan')
        bg=DARK if inverted else FRONT
        fg=FRONT if inverted else DARK; ink=MINT if inverted else ASH
        high=TAN if inverted else RUST
        p=self.page(k,f'{i:02}　{name}',bg,1)
        self.picture(k,0,60.75,W,236.25)
        text(p,16.3,35.5,f'{i:02}',16.62,'rom',high)
        self.jump('index',7,8,38,48)
        line(p,(43.6,12.3),(43.6,47.95),'#65947e' if inverted else LINE,.31)
        text(p,51.3,45,v['zone'],3.84,'u',ink,spacing=.52)
        fit(p,50.78,25,name,11.85,119,'zh',fg,spacing=.51)
        fit(p,51.27,12.05,ENGLISH[k],3.12,120,'eb',ink,spacing=.52)
        para(p,184.,41.5,v['note'],144.5,4.99,8.43,'u',fg,limit=3)
        fit(p,184.,11.82,type_hint(v),3.79,146,'u',ink)
        locator(p,341.,8.9,60.,None if k=='all' else tuple(v['view'][:2]))
        text(p,404,6.,f'{p.getPageNumber():02}',3.53,'rom',ink,1)
        self.end()
    def profile(self,num):
        spec=[
         ('南门广场','喻家山','由中轴到山脊','axis','先穿过南一楼西段和东二楼，再从教学区进入山麓。精密重力测量科学中心之后，坡面明显抬升。末端为主峰校准点，路面构件略高于地表。',0,160,20,[(160,'南一楼'),(392,'东二楼'),(522,'东一楼'),(607,'教一舍'),(837,'管理学院'),(1144,'精密重力测量科学中心'),(1416,'喻家山')]),
         ('东九楼','韵苑','两道水岸之间','east9','向东越过东九湖和湖溪河，宿舍组团随地面逐步升高。水面在剖线中形成两段近似水平的蓝带。剖面按直线切过湖面，实际步行需要绕行。',15,55,5,[(57,'东九楼'),(365,'东九湖'),(450,'湖溪河'),(650,'韵苑五栋')]),
         ('西十二楼','南一楼','庭院与楼翼','west12','剖线斜切西十二楼的教室与内院，经过南四楼后抵达南一楼。连廊和退台形成的高低变化，来自截线上实际穿过的模型表面。',25,80,5,[(122,'西十二楼'),(461,'南四楼'),(738,'南一楼')])
        ][num-1]
        a,b,title,k,story,z0,z1,grid,labels=spec
        p=self.page('cut'+str(num),f'剖面 {num}　'+a+'至'+b)
        self.top(p,f'03    /    CAMPUS SECTIONS      ·      {num:02}',title,'A　'+a+'　　　B　'+b)
        with (ROOT/'models/survey'/f'profile-{num}.csv').open(encoding='utf-8-sig',newline='')as file:rows=list(csv.DictReader(file))
        geo=lambda d:(float(d['东_m']),float(d['北_m']))
        d=np.array([float(r['水平桩距_m'])for r in rows])
        groundZ=np.array([float(r['地面模型高程_m'])for r in rows]);roof=np.array([float(r['可见表面高程_m'])for r in rows])
        total=float(d[-1])
        locator(p,14.5,144,123,segment=(geo(rows[0]),geo(rows[-1])))
        self.picture(k,242.8,149.1,160.2,90.11)
        self.jump(k,242.8,149.1,160.2,90.11)
        text(p,144,223,'水平距离',3.8,'u',ASH,spacing=.34)
        text(p,143.4,205,f'{total:,.1f}',13.98,'rom',DARK)
        text(p,143.4+width(f'{total:,.1f}','rom',13.98)+3.2,205,'m',6.5,'rom',ASH)
        para(p,144,190,story,88,4.24,7.2,'u',DARK,limit=7)
        line(p,(17,137),(403,137),LINE,.24)
        x=32;y=39;w=366.2;h=76.
        dx=lambda s:x+s/total*w
        dy=lambda z:y+(z-z0)/(z1-z0)*h
        factor=h/(z1-z0)/(w/total)
        text(p,17,126,'模型高程  /  m',3.78,'u',ASH)
        text(p,403,126,f'纵向比例 ×{factor:.2f}　　/　　1,537 个等距样点',3.74,'u',ASH,1)
        for j,(n,col) in enumerate([('地形','#a1bb95'),('水面','#4f97a9'),('沿线可见表面',DARK)]):
            xx=141+j*34.
            rect(p,xx,126.4,6.5,1.9,col);text(p,xx+9,125.6,n,3.48,'u',ASH)
        for level in range(z0,z1+1,grid):
            z=dy(level);line(p,(x,z),(x+w,z),LINE,.205)
            text(p,x-3.5,z-1.12,str(level),3.23,'en',ASH,1)
        def under(heights,col):
            pt=p.beginPath()
            pt.moveTo(x,y)
            for i,s in enumerate(d):pt.lineTo(dx(s),dy(heights[i]))
            pt.lineTo(x+w,y);pt.close();fill(p,col);p.drawPath(pt,stroke=0,fill=1)
        under(roof,'#376657')
        under(groundZ,'#b6caac')
        for i,row in enumerate(rows):
            if row['类型']!='水面':continue
            top=dy(roof[i])
            rect(p,dx(d[i]),dy(groundZ[i])-.04,w/1536+.038,max(.4,top-dy(groundZ[i])+.12),'#5b9eaf')
        path0=p.beginPath();path0.moveTo(x,dy(roof[0]))
        for i,s in enumerate(d[1:],1):path0.lineTo(dx(s),dy(roof[i]))
        pen(p,DARK,.41);p.drawPath(path0,stroke=1,fill=0)
        line(p,(x,y),(x+w,y),DARK,.24)
        for j,t in enumerate(np.linspace(0,total,6)):
            xx=dx(t);line(p,(xx,y),(xx,y-2),DARK,.28)
            text(p,xx,y-7.46,(('A   ' if j==0 else 'B   'if j==5 else '')+f'{t:,.0f} m'),3.51,'eb'if j in(0,5)else'en',DARK,.5 if j not in(0,5)else j/5)
        for t,n in labels:
            hit=np.flatnonzero(np.abs(d-t)<8)
            i=hit[np.argmax(roof[hit])]
            xx=dx(d[i]);top=dy(roof[i])
            ty=min(118.3,max(top+10.,73 if num!=1 else 86))
            if n=='喻家山':ty=117.9
            line(p,(xx,top),(xx,ty-2.2),RUST,.26)
            fill(p,RUST);pen(p,WHITE,.3);p.circle(xx,top,.82,stroke=1,fill=1)
            text(p,xx,ty,n,3.46,'ub',DARK,1 if n=='喻家山' else .5,halo=FRONT)
        self.footer(title='SECTION     /     MODEL SPACE     ·     HORIZONTAL CHAINAGE IN METRES')
        self.end()
    def night(self,j):
        theme=[
         ('中轴夜景','南门、南一楼、逸夫图书馆、校史馆',['gate','axis','reading','truss']),
         ('滨水空间','镜湖、源湖、东九湖、湖溪河',['pagoda','yuan','east9','river']),
         ('校园道路','喻园大道、华中路、红棉路、醉晚路',['avenue','huazhong','hongmian','zuiwan'])
        ][j]
        p=self.page('night'+str(j+1),'暮色　'+theme[0],NIGHT)
        self.top(p,f'04    /    AT DUSK      ·      {j+1:02}',theme[0],theme[1],FRONT)
        for i,k in enumerate(theme[2]):
            u=i%2;v=i//2
            x=17+u*195.5;y=142.8-v*114.6
            self.picture(k,x,y,190.5,102.3,dusk=True)
            text(p,x,y-6.42,f'{NUM[k]:02}',3.96,'rom',YELLOW)
            text(p,x+10,y-6.42,V[k]['title'],3.85,'u',FRONT)
            self.jump(k,x,y-8,190.5,111.)
        self.footer('#bdcecf','#45595e','THREE.JS     /     SIMULATED ARCHITECTURAL LIGHTING')
        self.end()
    def notes(self):
        p=self.page('evidence','模型范围与依据')
        self.top(p,'05    /    METHOD','建模方法','建筑分类与高度来源')
        a,b=17,224
        for x,name,rows in [
         (a,'校内建筑平面索引',[('580','开放街图建筑轮廓'),('38','GlobalBuildingAtlas 轮廓'),('15','场地与公开资料补绘'),('4','开放街图场地边界')]),
         (b,'高度判断依据',[('460','全球建筑图集高度与类型'),('85','影像与建筑类型'),('45','开放街图层数'),('19','同类建筑估计'),('18','公开资料综合'),('9','场地推定'),('1','开放街图高度')])]:
            text(p,x,225,name,8.5,'zh',DARK,spacing=.56)
            y=209
            for i,(n,label) in enumerate(rows):
                line(p,(x,y+7),(x+177,y+7),LINE)
                text(p,x,y-1,label,4.34,'u',DARK)
                rect(p,x+87,y-.62,65.,3.06,'#e5ebdf')
                rect(p,x+87,y-.62,max(.35,int(n)/637*65.),3.06,'#387160' if i==0 else RUST)
                text(p,x+176.5,y-1,n,5.33,'rom',DARK,1)
                y-=14.75
        para(p,a,144,'校内建筑按独立模型对象统计，共 637 个，包含附中、附小和学术交流中心。周边 172 个建筑体块单独分层。',177,4.58,8.45)
        line(p,(17,98),(403,98),LINE,.27)
        for x,title,body in [(a,'平面与高程','局部方位等距投影的原点为 114.417° E、30.517° N。地貌综合约 30 米分辨率的高程资料，在 4 米间距网格上整坡和插值。模型单位对应一米，地形未竖向夸张。'),
                              (b,'建筑与植被','91 个对象采用独立造型，其余建筑按用途生成立面与屋顶。乔木分布结合树冠高度、植被指数和场地边界生成。')]:
            text(p,x,80,title,7.25,'zh',DARK)
            para(p,x,65,body,175.5,4.54,8.18)
        self.footer();self.end()
    def sources(self):
        p=self.page('sources','资料索引')
        self.top(p,'06    /    SOURCES','资料索引','空间数据、材料与建筑参考')
        groups=[
         ('空间与材质数据',[
          ('地图、建筑轮廓和路网','© OpenStreetMap contributors  ·  ODbL 1.0','https://www.openstreetmap.org/copyright'),
          ('建筑轮廓与 LoD1 高度','GlobalBuildingAtlas  ·  Zhu et al.  ·  CC BY-NC 4.0','https://doi.org/10.14459/2025mp1782307'),
          ('地表模型','Copernicus DEM GLO-30  ·  N30 E114','https://registry.opendata.aws/copernicus-dem/'),
          ('地形参照','SRTM  ·  NASA / USGS  ·  Terrain Tiles','https://registry.opendata.aws/terrain-tiles/'),
          ('多时相植被指数','Contains modified Copernicus Sentinel data (2026).','https://registry.opendata.aws/sentinel-2-l2a-cogs/'),
          ('树冠高度','Meta & WRI (2024)  ·  CHM  ·  CC BY 4.0  ·  Imagery © 2016 Maxar','https://registry.opendata.aws/dataforgood-fb-forests/'),
          ('材质与天空环境','Poly Haven  ·  CC0','https://polyhaven.com/license'),
          ('校徽及校名标识','华中科技大学　 /　黄宇希　hustvisual　LPPL 1.3c','https://ctan.org/pkg/hustvisual')]),
         ('建筑与景观参考',[
          ('喻家山主峰高程','华中科技大学新闻网','https://news.hust.edu.cn/info/1002/59193.htm'),
          ('梧桐语院落及平面','校园图文与平面参考','https://m.thepaper.cn/newsDetail_forward_2862503'),
          ('校史陈列馆改造','李保峰建筑工作室','https://www.libaofengstudio.com/?page_id=25745&post_type=products'),
          ('游泳馆空间与折板屋顶','有方建筑','https://www.archiposition.com/items/ba36e3b570'),
          ('西十二楼南侧毕业花海','华中科技大学总务后勤处','https://hq.hust.edu.cn/info/1015/5344.htm'),
          ('计算机与人工智能大楼','华中科技大学房产资料','https://fdc.hust.edu.cn/info/1178/1751.htm'),
          ('研究生公寓与住宿组团','华中科技大学基建处','https://jjc.hust.edu.cn/info/1091/1692.htm'),
          ('博士生公寓二期工程进度','华中科技大学新闻网','https://news.hust.edu.cn/info/1003/57834.htm')])]
        for i,(name,values)in enumerate(groups):
            x=[17,223][i]
            text(p,x,228,name,7.6,'zh',DARK)
            for j,(k,who,url)in enumerate(values):
                y=209-20.22*j
                line(p,(x,y+7.55),(x+180,y+7.55),LINE)
                text(p,x,y,f'{i*8+j+1:02}',4.32,'rom',RUST)
                text(p,x+14,y,k,4.53,'ub',DARK)
                fit(p,x+14,y-7.67,who,3.82,164,'u',ASH)
                p.linkURL(url,(x,y-9.3,x+180,y+7.55),relative=1,thickness=0)
        text(p,17,39.2,'日景、全景与影片由 Blender Cycles 渲染，夜景由 Three.js 渲染。',3.7,'u',ASH)
        text(p,17,29.5,'Produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA. All rights reserved.',3.48,'en',ASH)
        self.footer();self.end()
    def back(self):
        p=self.page('end','校园夜景',NIGHT)
        self.picture('all',0,24,W,236.25,dusk=True)
        identity_strip(p,16.8,266.9,1.06,FRONT)
        text(p,402.7,272.5,'洪山主校区',5.08,'u',FRONT,1,spacing=.51)
        text(p,17,11.8,'武汉　·　珞喻路 1037 号',4.19,'u',MINT)
        text(p,403,12.1,'WUHAN    /    CHINA       ·       2026',3.68,'eb',MINT,1,spacing=.46)
        self.jump('cover',0,0,W,H)
        self.end()
    def run(self):
        self.cover();self.overview();self.index()
        for v in VIEWS:self.scene(v)
        for i in range(1,4):self.profile(i)
        for j in range(3):self.night(j)
        self.notes();self.sources();self.back()
        assert self.p.getPageNumber()-1==48
        self.p.save()
        print(self.path,self.path.stat().st_size)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--proof',action='store_true')
    Volume(parser.parse_args().proof).run()
