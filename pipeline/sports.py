"""Outdoor athletics and ball courts. Real survey axes, local nominal linework.
The track layout uses 36.50 m radii, 84.39 m straights and 8 lanes of 1.22 m;
use the mapped soccer and court rectangles for positions and orientations.
"""
from modern import *
from inscriptions import mono,strokes
from shapely.affinity import scale,translate
from PIL import Image
from collections import Counter
from math import ceil

CREAM='f2eedb'
BONE='ece4c9'
GRID='42655a'
NET='c7cac5'
MARK=.059
MAT='WhitePaint'

def generate_materials():
    y,x=np.indices((256,256))
    for name,alpha in [('FenceNet',np.minimum(y%32,x%32)<2.4),('FenceDiagonal',np.minimum((y+x)%42.667,(x-y)%42.667)<3)]:
        pix=np.empty((256,256,4),'uint8')
        pix[:,:,:3]=251;pix[:,:,3]=alpha.astype('uint8')*255
        Image.fromarray(pix).save(TEX/(name+'.png'))
    R=np.random.default_rng(1964)
    for name,std in [('PU',14.),('PitchGrass',21.)]:
        tex=cv2.resize(R.normal(0,std*.25,(128,128)),(512,512),interpolation=cv2.INTER_LINEAR)+R.normal(0,std,(512,512))
        if name=='PitchGrass':
            tex+=cv2.GaussianBlur(R.normal(0,52,(512,512)),(1,7),1)
        tex=np.clip(233.+tex,89,255).astype('uint8')
        Image.fromarray(np.repeat(tex[:,:,None],3,axis=2)).save(TEX/(name+'.jpg'),quality=94)

def along(f,z=0):
    x,y,l,w,a=fitrect(f.g)
    d=a-pi/2
    if d<-pi/2:d+=pi
    return Frame(x,y,d,z),w,l

def stripe2(m,fr,x,y,w,l,z=.022,color=CREAM,material=MAT):
    x0=x-w*.5;x1=x+w*.5;y0=y-l*.5;y1=y+l*.5
    fr.quad(m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],color,material)

def line(m,q,x0,y0,x1,y1,w=.1,h=.022,col=CREAM):
    l=hypot(x1-x0,y1-y0)
    if l<.0001:return
    u=(y1-y0)*w*.5/l;v=(x0-x1)*w*.5/l
    q.quad(m,[(x0+u,y0+v,h),(x1+u,y1+v,h),(x1-u,y1-v,h),(x0-u,y0-v,h)],col,MAT)

def arc(m,q,x,y,r,t1=0,t2=TWO_PI,w=.1,z=.022,col=CREAM,n=32):
    for j in range(n):
        a=t1+(t2-t1)*j/n
        b=t1+(t2-t1)*(j+1)/n
        pts=[(x+cos(t)*rad,y+sin(t)*rad,z) for rad,t in [(r+w*.5,a),(r+w*.5,b),(r-w*.5,b),(r-w*.5,a)]]
        q.quad(m,pts,col,MAT)

def paintbox(m,q,x,y,w,l,stroke=.1,z=.022,col=CREAM):
    for i in (-1,1):
        stripe2(m,q,x+i*w*.5,y,stroke,l+stroke,z,col)
        stripe2(m,q,x,y+i*l*.5,w,stroke,z,col)

def goal(m,fr,width=7.32,height=2.44,d=2.17):
    r=.059 if width>4.0 else .045
    for i in (-1,1):
        u=i*.5*width
        fr.rod(m,(u,0.,0),(u,0,height+.025),r,'f2f3eb',STEEL,9)
        fr.rod(m,(u,0.,0),(u,d*.98,.04),r*.72,'bcc3be',STEEL,6)
        fr.rod(m,(u,d*.98,.04),(u,d*.39,height-.06),r*.57,'a9b4ae',STEEL,6)
        fr.beam(m,(u,0.,height-.031),(u,d*.39,height-.06),.064,.054,'c8ccc5')
        fr.quad(m,[(u,0,0),(u,d*.98,.04),(u,d*.39,height-.06),(u,0,height)],NET,'FenceNet',uv=uvrect(0,0,d*.98,height))
    fr.rod(m,(-width/2,0,height),(width/2,0,height),r,'efeee2',STEEL,10)
    fr.beam(m,(-width/2,d,.05),(width/2,d,.05),.073,.075,'bcc3be',STEEL)
    fr.quad(m,[(-width/2,d,0),(width/2,d,0),(width/2,d*.39,height),(-width/2,d*.39,height)],
        NET,'FenceNet',uv=uvrect(0,0,width,height*1.2))
    fr.quad(m,[(-width/2,d*.39,height),(width/2,d*.39,height),(width/2,0,height),(-width/2,0,height)],
        NET,'FenceNet',uv=uvrect(0,0,width,d*.44))

def football(m,fr,w,l,small=False,colors=('508547','66954e')):
    stripes=18 if not small else 8
    margin=1.12 if not small else .59
    y=-l*.5-margin;step=(l+margin*2)/stripes
    for j in range(stripes):
        p=fr.rect(0,y+step*(j+.5),w+margin*2,step)
        m.flat(p,fr.z,colors[j%2],'PitchGrass',scale=4.4,angle=fr.a)
    lw=.126 if not small else .098
    radius=9.15 if not small else 3.
    paintbox(m,fr,0,0,w,l,lw)
    stripe2(m,fr,0,0,w,lw)
    arc(m,fr,0,0,radius,w=lw,n=72 if not small else 36)
    stripe2(m,fr,0,0,.26,.26)
    for sign in (-1,1):
        q=fr.child(0,sign*l*.5,0,0 if sign>0 else pi)
        goal(m,q,*((3.04,2.0,1.12) if small else (7.32,2.44,2.17)))
        if not small:
            for d,w1 in [(16.50,40.32),(5.5,18.32)]:
                for side in (-1,1):stripe2(m,q,side*w1*.5,-d/2,lw,d+.11)
                stripe2(m,q,0,-d,w1,lw)
            a=math.asin(5.5/9.15)
            arc(m,q,0,-11.,9.15,pi+a,TWO_PI-a,lw,n=30)
            arc(m,q,0,-11.,.101,w=.20,n=12)
            for side in (-1,1):
                x=side*w*.5
                arc(m,q,x,0,1.,pi*(1.25-.25*side),pi*(1.75-.25*side),lw,n=9)
                q.rod(m,(x,0,0),(x,0,1.55),.025,'ece6da',STEEL,6)
                m.face([q.p(x,0,1.54),q.p(x+side*.41,.051,1.38),q.p(x,0,1.19)],'cf3935')
        else:
            for s in (-1,1):arc(m,q,s*1.5,0,5.74,pi*(1.25+.25*s),pi*(1.75+.25*s),lw,n=16)
            stripe2(m,q,0,-5.74,3.04,lw)
            stripe2(m,q,0,-6.05,.22,.22)

def flood(m,e,h=18.4,rows=2,n=4):
    e.box(m,0,0,.23,.92,.93,.74,'a0927d')
    e.rod(m,(0,0,.41),(0,0,h),.202,'879290',STEEL,10,r2=.106)
    for y in range(rows):
        z=h-.65*y
        e.box(m,0,0,z,n*.65,.133,.14,'87908f',STEEL)
        for i in range(n):
            q=e.child((i-n*.5+.5)*.637,0,z)
            q.box(m,0,-.125,0,.53,.31,.48,'4a5253',STEEL,base=False)
            q.quad(m,[(-.247,-.19,-.235),(.247,-.19,-.235),(.247,-.361,.206),(-.247,-.361,.206)],'ecebd8','Lamp')

def track(m,g,f,ball):
    z=float(g.sportheights[f.id])+.154
    q,w,l=along(f,z);blue=f.id=='r13709659'
    # Align the four long axes to source lines (the raw rings are not exactly
    # square at the corners). Preserve the tab extensions of the sprint track.
    trackcol='47799a' if blue else ('bd6353' if f.id=='r13708564' else 'aa513c')
    fieldcol='365a7a' if blue or f.id=='r13705724' else 'af5945'
    p=Polygon(f.g.exterior)
    center=LineString([q.xy(0,-42.195),q.xy(0,42.195)])
    centerarea=center.buffer(36.5,quad_segs=40)
    outside=center.buffer(46.3,quad_segs=40)
    ext=unary_union([outside,p])
    m.extrude(ext.buffer(.55,quad_segs=2),z-1.8,z-.105,'917764',DEF,'966854' if not blue else '486676',base=False)
    m.flat(ext,z-.035,trackcol,'PU',scale=3.67)
    m.flat(centerarea,z-.014,fieldcol,'PU',scale=4.19)
    for a in range(9):
        r=36.50+a*1.22
        for j in (-1,1):
            stripe2(m,q,r*j,0,.108 if a in (0,8) else .071,84.39,.008)
            arc(m,q,0,42.195*j,r,0 if j==1 else pi,pi if j==1 else TWO_PI,
                .108 if a in (0,8) else .071,.008,CREAM,60)
            # Sprint start/finish extensions either side, tapering towards the
            # high-jump apron. No projected line crosses the soccer surface.
            for end in (-1,1):
                stripe2(m,q,r*j,end*56.14,.073,27.88,.006,CREAM)
    for j in (-1,1):
        x=j*(36.5+4.88)
        for y in [-64.15,-60.12,39.88,42.17,45.15]:
            stripe2(m,q,x,j*y,9.8,.115,.013)
        for i in range(8):
            u=36.5+.61+1.22*i
            delta=TWO_PI*1.22*i/u
            if i>0:
                angle=(pi if j<0 else 0)+delta
                xx=cos(angle);yy=sin(angle)
                line(m,q,(u-.607)*xx,j*42.195+(u-.607)*yy,(u+.607)*xx,j*42.195+(u+.607)*yy,.128,.017)
            e=q.child(j*u,j*(-61.9),0,0 if j>0 else pi)
            glyph=e.to_world(scale(strokes(str(i+1),'sans',0,False),.674,1.41,origin=(0,0)))
            m.flat(glyph,z+.022,CREAM,MAT)
            for a in range(6):
                y=j*(a*14.8-39.7)
                stripe2(m,q,u*j,y,.43,.11,.018,'e7c944')
    e,w0,l0=along(ball,z+.036)
    football(m,e,w0,l0,False,('508147','63964c') if f.id!='r13705724' else ('507943','628145'))
    for a in g.c.s.subset(g.c.s.sports,p):
        if a.get('sport')=='athletics' and a.g.area<300:
            m.flat(a.g,z+.015,'c7926a' if not blue else '6990a0','PU',3.7)
            m.flat(a.g.difference(a.g.buffer(-.103)),z+.036,'ddc999')
    # Narrow run-up lane and sand pit outside the track.
    for sid,trackid in [(1023582415,'r13705724'),(1023821173,'r13708564')]:
        if f.id!=trackid:continue
        runway=g.c.s[sid]
        e,ww,ll=along(runway,z+.021)
        m.flat(runway.g,e.z,'a6523c','PU')
        for j in (-1,1):
            stripe2(m,e,0,j*(ll*.5-4.73),ww-.61,8.8,.018,'d5ba89','Earth')
            stripe2(m,e,j*1.22,0,.117,ll-17.4)
            stripe2(m,e,0,j*(ll*.5-11.7),2.47,.193)
        stripe2(m,e,0,0,.091,ll-17.6)
    # Lattice floodlights at the four corners and the two long sides.
    for i in (-1,1):
        for j in (-1,1):
            fr=q.child(i*46.93,j*74.73,0,atan2(-i*47,j*74))
            if g.c.roofs.distance(Point(fr.xy()))>.59:flood(m,fr,19.9,3,6)
    for j in [-1,1]:
        board=q.child(0,j*89.32,0,0 if j>0 else pi)
        if g.c.roofs.distance(Point(board.xy()))<4.4:continue
        if j>0:
            for x in [-4.84,4.84]:board.box(m,x,0,2.52,.37,.36,5.43,'707a74',STEEL)
            board.box(m,0,0,5.51,14.86,.72,4.87,'4a5051')
            board.plane(m,0,-.371,5.52,14.48,4.55,'192323')
            lettering(m,board,'华 中 科 技 大 学',0,-.408,6.39,9.81,1.16,'e1d8b7',.023,'kai',.12,solid=False)
            lettering(m,board,'0       :       0',0,-.408,4.62,5.13,1.35,'e0bf67',.023,'sans',.09,solid=False)
        elif f.id!='r13709659':
            for i in [-1,0,1]:
                post=board.child(5.23*i,0,0)
                h=12.5 if i else 14.1
                post.rod(m,(0,0,0),(0,0,h),.066,'e4e1d6',STEEL,7)
                m.ellipsoid(post.p(0,0,h),.114,.119,.115,'cbbc8a',STEEL,n=6,rows=4)

def hoop(m,q):
    steel='2e6557';paint='e1e0d3'
    q.box(m,0,.69,.191,1.28,.82,.378,steel)
    q.box(m,0,.56,1.74,.248,.32,3.38,steel,STEEL)
    q.beam(m,(0,.61,2.37),(0,-1.08,3.31),.23,.185,steel,STEEL)
    q.box(m,0,-.33,3.43,.219,1.93,.217,steel,STEEL)
    q.box(m,0,-1.16,3.512,1.82,.092,1.06,'b1c3c0',GLASS)
    for i in (-1,1):
        q.box(m,i*.882,-1.24,3.512,.069,.068,1.08,paint,base=False)
        q.box(m,0,-1.24,3.512+i*.51,1.82,.068,.063,paint,base=False)
        q.plane(m,i*.293,-1.251,3.293,.052,.46,paint)
        q.plane(m,0,-1.251,3.293+i*.216,.62,.045,paint)
        q.beam(m,(0,.43,2.81),(.71*i,-1.14,3.65),.073,.073,steel,STEEL)
    q.box(m,0,-1.311,3.047,.11,.22,.051,'bd4222',STEEL)
    ps=[q.p(cos(a)*.231,-1.612+sin(a)*.231,3.05) for a in np.linspace(0,TWO_PI,15)]
    m.path(ps,.036,.035,'df512a',STEEL)
    for i in range(9):
        a=i*TWO_PI/9
        q.beam(m,(.215*cos(a),-1.612+.215*sin(a),3.03),(.128*cos(a+.39),-1.612+.128*sin(a+.39),2.706),.009,.01,'eee6d4',STEEL,ends=False)

def basketball(m,q,w,l,color,ink='f0edd9',key='8e5946'):
    w=min(w,15.24);l=min(l,28.35)
    stripe2(m,q,0,0,w,l,.012,color,'PU')
    paintbox(m,q,0,0,w,l,.081,.037,ink)
    stripe2(m,q,0,0,w,.085,.037,ink)
    arc(m,q,0,0,1.83,w=.085,z=.037,col=ink,n=30)
    for s in [-1,1]:
        e=q.child(0,l*.5*s,0,0 if s>0 else pi)
        stripe2(m,e,0,-2.9,4.9,5.8,.023,key,'PU')
        paintbox(m,e,0,-2.9,4.9,5.8,.081,.044,ink)
        arc(m,e,0,-5.8,1.8,w=.082,z=.038,col=ink,n=30)
        arc(m,e,0,-1.6,1.25,pi,TWO_PI,.081,.044,ink,11)
        a=math.acos(min(1,(w*.5-.91)/6.75))
        arc(m,e,0,-1.6,6.75,pi+a,TWO_PI-a,.093,.041,ink,34)
        for side in [-1,1]:
            add=6.75*sin(a)+1.6
            stripe2(m,e,side*(w/2-.91),-add*.5,.085,add,.047,ink)
            for k in (1.76,2.61,3.48,4.31,5.17):
                stripe2(m,e,side*2.56,-k,.24,.061,.046,ink)
        hoop(m,e)

def net(m,q,w,h=1.07,kind='tennis'):
    ymin=h-.968 if kind!='badminton' else h-.72
    drop=.14 if kind=='tennis' else .05
    for j in (-1,1):
        x=j*w*.5
        q.rod(m,(x,0,0),(x,0,h+.093),.049,'2c5548',STEEL,7)
        q.beam(m,(x,0,h),(0,0,h-drop),.066,.073,'e9e5d2')
        q.quad(m,[(0,0,ymin-.041),(x,0,ymin),(x,0,h),(0,0,h-drop)],'364a43','FenceNet',
               uv=uvrect(0,0,w,h-ymin+.3))
    if kind=='tennis':q.box(m,0,0,.495,.064,.046,.971,'e8e2cd')

def tennis(m,q,w,l,color='44698a'):
    w=min(11.,w);l=min(23.85,l)
    stripe2(m,q,0,0,w,l,.016,color,'PU')
    paintbox(m,q,0,0,w,l,.079,.045,CREAM)
    for i in (-1,1):
        stripe2(m,q,i*.376*w,0,.092,l,.05)
        stripe2(m,q,0,i*6.39,.752*w,.088,.049)
        stripe2(m,q,0,i*(l*.5-.11),.068,.27,.046)
    stripe2(m,q,0,0,.071,12.86,.05)
    net(m,q,w+1.61)

def volley(m,q,w,l,badminton=False,color='c28368'):
    w=min(6.1 if badminton else 9.06,w);l=min(13.39 if badminton else 18.22,l)
    stripe2(m,q,0,0,w,l,.02,color,'PU')
    paintbox(m,q,0,0,w,l,.083,.045)
    stripe2(m,q,0,0,w,.068,.043)
    for side in (-1,1):
        stripe2(m,q,0,(1.98 if badminton else 3.)*side,w,.083,.042)
        if badminton:
            stripe2(m,q,0,(l*.5-.76)*side,w,.078,.04)
            stripe2(m,q,(w*.5-.46)*side,0,.07,l,.041)
            stripe2(m,q,0,(l*.25+.98)*side,.068,l*.5-1.97,.041)
    net(m,q,w+1.3,1.56 if badminton else 2.39,'badminton' if badminton else 'volleyball')

def fence(m,p,z,h=3.3,color=GRID,lights=False):
    for e,l,n in exterior(p,z,.21):
        nx=max(1,round(l/3.45))
        e.plane(m,0,0,h*.5,l,h-.16,color,'FenceDiagonal',uvrect(0,0,l*1.02,h*1.02))
        e.box(m,0,0,h,l,.078,.073,color,STEEL,faces=(0,2))
        e.box(m,0,0,.11,l,.086,.078,color,STEEL,faces=(0,2))
        for i in range(nx):
            x=-l*.5+i*l/nx
            if i%8==2 and lights:
                flood(m,e.child(x,0,0,pi),8.73,1,2)
            else:e.box(m,x,0,h*.5,.08,.08,h+.21,color,STEEL,base=False)

def highest(g,p,delta=.133):
    # Sample both surface and edges; foundation curb thickness compensates local
    # variation without tilting a nominally level regulation court.
    q=shapely.segmentize(p,3)
    v=shapely.get_coordinates(q)
    if len(v)==0:return 0
    x,y=region_grid(*[q.bounds[i] for i in (0,2,1,3)],2.)
    a=g.sample(x,y)[shapely.contains_xy(p,x,y)]
    mx=float(np.max(g.sample(v[:,0],v[:,1])))
    if len(a):mx=max(mx,float(np.max(a)))
    return max(mx,g.z(*p.centroid.coords[0]))+delta

def pad(m,p,z,color,mat='PU',h=1.73):
    m.extrude(p,z-h,z-.01,'877e6d',DEF,color,mat,base=False,scale=4.51)

def stadium_stand(m,f,z):
    # 119 m long stepped seating, white membrane canopy with needle supports.
    q=Frame(-350.9875,-578.418,1.472788,z)
    q.box(m,0,1.59,1.31,119.04,7.87,3.54,'b7aca2')
    for j in range(14):
        h=.97+j*.356;y=-5.40+j*.805
        q.box(m,0,y,h*.5,118.96,.807,h,'bfad9f',base=False,faces=(0,1,3))
        for i in range(12):
            cyan='468795' if i%3 else '387082'
            if j%5==0:cyan='8eb4b6'
            q.box(m,(i-5.5)*9.88,y-.13,h+.174,8.85,.49,.375,cyan,base=False)
            q.box(m,(i-5.5)*9.88,y+.131,h+.41,8.85,.074,.4,cyan,base=False)
    for i in range(17):
        x=(i-8)*7.45
        e=q.child(x,5.33)
        e.rod(m,(0,0,1.1),(0,0,12.54),.187,'d7d2c2',STEEL,8,r2=.105)
        e.beam(m,(0,.16,7.32),(0,-8.54,10.96),.29,.34,'acb6b6',STEEL)
        e.beam(m,(0,1.91,9.4),(0,-12.1,11.36),.34,.32,'e3ded1',STEEL)
        e.rod(m,(0,0,12.39),(0,-11.9,11.43),.044,'848d88',STEEL,5)
        if i==16:continue
        for j in range(5):
            u=7.45*j/5;v=7.45*(j+1)/5
            def crest(x,y):return 10.28-.13*y-.58*sin(pi*x/7.45)+.22*cos(y*.34)
            for a,b in zip([-12.25,-9.07,-3.,-.1],[-9.07,-3.,-.1,1.96]):
                e.quad(m,[(u,a,crest(u,a)),(v,a,crest(v,a)),(v,b,crest(v,b)),(u,b,crest(u,b))],'e5e5da',DEF)
    q.box(m,0,-6.99,11.44,119.84,.37,.47,'ecebdc')
    q.box(m,0,-5.86,1.08,119.24,.14,.181,'d4d1c6')
    for i in np.linspace(-59,59,46):q.box(m,i,-5.86,.502,.081,.08,1.04,'c7c5b6')

def courtyards(gl,g):
    s=g.c.s;R=rng(92)
    counts=Counter()
    # Mapped site polygons with separately mapped constituent courts.
    containers={98867870:('东区篮球场','395b84'),103487620:('东区网球场','60856c'),103487624:('韵苑足球场','618152'),
                103488143:('韵苑网排球场','627f6f'),687893818:('西区网球场','47765d')}
    deck={}
    for k,(title,c) in containers.items():
        m=Mesh(title,layer='sports',feature='w'+str(k),title=title)
        p=s[k].g
        h=highest(g,p)
        pad(m,p,h,c)
        fence(m,p,h,3.7,lights=True)
        deck[s[k].id]=h+.025
        if k==687893818:
            e=Frame(-1702.51,-190.63,.136,h+.024)
            for x in (-17.,0.,17.):
                for y in (-38.,0.,38.):
                    t=e.child(x+1.,y)
                    if p.intersection(t.rect(0,0,11,24)).area<240:continue
                    tennis(m,t,11,23.8,'4d8a7b' if y<=0 else '42758b');counts['tennis']+=1
        gl.mesh(m)
    trackbase={'w98868575':(27.9126,'b16957'),'w98865266':(28.07248,'68847f')}
    for k,(z,c) in trackbase.items():
        p=s[k].g
        t='中心操场' if k=='w98865266' else '西操场'
        m=Mesh(t+' · 场边',layer='sports',feature=k,title=t)
        deck[k]=z+.161
        # Keep the outer surface of the facilities lifted off the terrain, but
        # below the running track and individual court lines.
        m.flat(p,z+.053,c,'PU',6)
        if k=='w98865266':
            stadium_stand(m,s[104366204],z+.155)
        for q,l,n in exterior(p,z+.063,55):
            for j in range(round(l/29)):
                e=q.child(-l*.5+14+j*29,.23,0,pi)
                flood(m,e,10.18,1,3)
        gl.mesh(m)
    tennisstrip=unary_union([s[i].g for i in range(1023153578,1023153583)]).convex_hull
    m=Mesh('沁苑网球场',layer='sports',feature='qin-tennis',title='沁苑网球场')
    h=highest(g,tennisstrip)
    pad(m,tennisstrip,h,'466e62');fence(m,tennisstrip,h,3.6,lights=True)
    gl.mesh(m)
    for f in [*g.c.pitches,*g.c.minifoot]:
        if f.id in deck or f.get('sport')=='longjump':continue
        typ=f.get('sport')
        q,w,l=along(f)
        if '排球' in f.name:typ='volleyball'
        if not typ:typ='basketball' if l>=27 else 'volleyball'
        zone='east' if q.x>850 else ('west' if q.x<-1150 else 'center')
        title={'tennis':'网球场','basketball':'篮球场','volleyball':'排球场','badminton':'羽毛球场','soccer':'小足球场'}[typ]
        m=Mesh(title+' '+f.id,layer='sports',feature=f.id,title=title,sport=typ)
        p=f.g
        if f.id=='w110404429':p=p.difference(g.c.roofs.buffer(.25))
        parent=next((k for k in deck if s[k].g.contains(f.g.centroid)),None)
        contained=False
        if tennisstrip.contains(f.g.centroid):z=h+.024;contained=True
        elif parent:z=deck[parent];contained=parent not in trackbase
        else:z=highest(g,p)
        if f.id=='w110404429':
            q=q.child(0,-1.01)
            w,l=15,28
        q.z=z
        if typ=='basketball':
            if zone=='west':paint='4d8468';key='ac624d';base='b46d5b'
            elif zone=='east':paint='365f93';key='6b905f';base='396286'
            else:paint='416e90';key='6b9580';base='557971'
            if not contained:
                ground=offset(p,.41 if w<17 else 0)
                pad(m,ground,z,base)
            basketball(m,q,w,l,tint(paint,R.uniform(.947,1.061)),key=key)
            counts['basketball']+=1
        elif typ=='tennis':
            if not contained:
                pad(m,p,z,'57866d')
                fence(m,p,z,3.45,lights=True)
            tennis(m,q,w,l,'567591' if zone=='east' else '3875a4')
            counts['tennis']+=1
        elif typ in ('badminton','volleyball'):
            if not contained:pad(m,p,z,'487661' if zone=='west' else '536c8b')
            volley(m,q,w,l,typ=='badminton','b8725c' if zone!='west' else '518465')
            counts[typ]+=1
        elif typ=='soccer':
            if not contained:pad(m,p,z,'518447');fence(m,p,z,4.43)
            q.z+=.033
            football(m,q,w-1.61,l-3.26,True,('558a4e','619660'));counts['futsal']+=1
        gl.mesh(m)
    print(dict(counts))
    return dict(counts)

def build(g):
    gl=BinaryGLTF('Athletic fields and courts')
    generate_materials()
    for f,k,t in zip(g.c.fields,[1023639994,1023544701,1023821174,1023929903],['西操场','中心操场','东操场','附中操场']):
        m=Mesh(t,layer='sports',feature=f.id,title=t,trackLanes=8,football=g.c.s[k].id)
        track(m,g,f,g.c.s[k]);gl.mesh(m)
    stats=courtyards(gl,g)
    stats['tracks']=len(g.c.fields);stats['soccer']=len(g.c.fields)
    (OUT/'sports.json').write_text(json.dumps(stats,ensure_ascii=False),encoding='utf-8')
    gl.write(OUT/'sports.glb')
if __name__=='__main__':build(ground())
