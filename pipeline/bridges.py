"""Separated levels at the east-west throat, Huxi river bridges and viaducts."""
from streets import *
from sports import flood
from architecture import stair
from scipy.interpolate import PchipInterpolator

def onaxis(ls,t,h=0):
    f=frame_at(ls,t,h)
    return f.child(a=-pi/2)

def curve_frames(ls,profile,interval=3.34):
    l=ls.length
    ts=np.linspace(0,l,max(3,math.ceil(l/interval)+1))
    return [(t,onaxis(ls,t,float(profile(t)))) for t in ts]

def deck(m,frames,width,thickness=.77,body='b5b3a8',road='797d7c',tile='Asphalt',ledge=.29,skirt=True):
    left,right=-width*.5,width*.5
    for (d,p),(d1,r) in zip(frames,frames[1:]):
        a=p.p(left,0);b=p.p(right,0);c=r.p(right,0);e=r.p(left,0)
        m.quad(a,b,c,e,road,tile,uv=uvrect(0,-d1/5.45,width/5.45,-d/5.45))
        if skirt:
            lo=p.p(left,0,-thickness);ll=p.p(right,0,-thickness)
            rr=r.p(right,0,-thickness);ro=r.p(left,0,-thickness)
            m.quad(lo,ll,b,a,body) if d==0 else None
            m.quad(ll,rr,c,b,body)
            m.quad(ro,lo,a,e,body)
            m.quad(lo,ro,rr,ll,'746f66')
            if d1==frames[-1][0]:m.quad(rr,ro,e,c,body)
        if ledge:
            for s in (-1,1):
                x=s*(width*.5-.5*ledge+.025)
                m.beam(p.p(x,0,.079),r.p(x,0,.079),ledge,.256,'bfbeb5',DEF,ends=False)

def guide(m,frames,x,w,col,z=.025,skip=0):
    for i,((t,p),(t1,r)) in enumerate(zip(frames,frames[1:])):
        if skip and i%skip>=skip*.41:continue
        m.quad(p.p(x-w*.5,0,z),p.p(x+w*.5,0,z),r.p(x+w*.5,0,z),r.p(x-w*.5,0,z),col,'WhitePaint')

def railing(m,frames,x,style='light',h=1.09,z=.17):
    col={'stone':'e2e1d3','silver':'b7bcba','light':'b7b6a7','rust':'8a5638'}.get(style,'818a88')
    side=1 if x>0 else -1
    for (t,e),(t1,q) in zip(frames,frames[1:]):
        if style=='stone':
            for a,b,d in [(h,.179,.156),(.19,.148,.137)]:
                m.beam(e.p(x,0,z+a),q.p(x,0,z+a),b,d,col,DEF,False)
            e.box(m,x,0,z+h*.5,.219,.232,h+.17,col)
            m.ellipsoid(e.p(x,0,h+z+.19),.132,.132,.156,col,DEF,n=9,rows=6)
            for j in range(1,8):
                u=j/8
                s=add(mul(e.p(x,0,z),1-u),mul(q.p(x,0,z),u))
                m.beam(add(s,(0,0,.14)),add(s,(0,0,h)),.087,.09,'d5d5cb',DEF,False)
        elif style=='concrete':
            m.beam(e.p(x,0,z+h*.37),q.p(x,0,z+h*.37),.363,h*.773,'aaa79b',DEF,False)
            m.beam(e.p(x,0,z+h*.9),q.p(x,0,z+h*.9),.118,.116,'aaaaa2',STEEL,False)
            e.box(m,x,0,z+h*.8,.13,.147,.34,'96968f',STEEL,base=False)
        else:
            for a in [.26,.59,h]:
                m.beam(e.p(x,0,z+a),q.p(x,0,z+a),.062,.069,col,STEEL,False)
            e.box(m,x,0,z+h*.47,.112,.125,h+.13,'737a75',STEEL)
            if style=='silver':
                m.beam(e.p(x,0,z+.28),q.p(x,0,z+.99),.042,.041,'a6a99f',STEEL,False)
                m.beam(e.p(x,0,z+.99),q.p(x,0,z+.28),.042,.041,'a6a99f',STEEL,False)

def lamp(m,q,h=10.72,double=True):
    q.rod(m,(0,0,0),(0,0,h),.128,'aeb6af',STEEL,9,r2=.066)
    q.rod(m,(0,0,-.05),(0,0,.66),.167,'8a938c',STEEL,8)
    for sign in ([-1,1] if double else [1]):
        q.beam(m,(0,0,h-.95),(sign*1.78,0,h+.12),.104,.089,'bac3c2',STEEL)
        q.beam(m,(sign*1.78,0,h+.12),(sign*2.69,0,h+.25),.18,.14,'8f9a9c',STEEL)
        q.box(m,sign*2.43,0,h+.12,.81,.29,.083,'f7f6e9','Lamp')

def viaduct_line(g):
    # The two map lines are carriageway centroids, occasionally drawn too close
    # together for six lanes. Trace their midline; lay out all six lanes once.
    s=g.c.s
    def model(ids):
        pts=np.concatenate([np.array(s[k].g.coords) for k in ids])
        a,ix=np.unique(pts[:,1],return_index=True)
        return PchipInterpolator(a,pts[ix,0])
    north=model([1337362138,456199535,607689467,388433251])
    south=model([456199549,607689466])
    ys=np.arange(-629.,1184.,5.25)
    x=north(ys)
    x[ys<929]=.5*x[ys<929]+.5*south(ys[ys<929])
    x=gaussian_filter1d(x,1.08,mode='nearest')
    return LineString(np.column_stack([x,ys]))

def viaduct_level(y):
    return float(np.interp(y,[-631,-472,-115,6,227,414,655,927,1187],[36.8,37.2,39.9,40.3,40.3,40.8,39.2,34.5,30.6]))

def highroad(m,g):
    ls=viaduct_line(g)
    profile=lambda t:viaduct_level(ls.interpolate(t).y)
    trace=curve_frames(ls,profile,4.11)
    # One shallow continuous concrete box girder, divided by a median.
    deck(m,trace,25.34,.72,'c6c5bb','7d8283',ledge=.55)
    for side in (-1,1):
        x=side*12.37
        railing(m,trace,x,'concrete',1.17,.17)
        for off in [4.26,7.86]:guide(m,trace,side*off,.174,'ece6cf',.024,3)
        guide(m,trace,side*11.84,.18,'e6e3d1')
        guide(m,trace,side*.78,.154,'dbcb83')
        for (t,q),(u,r) in zip(trace,trace[1:]):
            m.beam(q.p(side*6.07,0,-1.135),r.p(side*6.07,0,-1.135),8.73,.94,'aeafa6',DEF,False)
            m.beam(q.p(side*10.6,0,-.641),r.p(side*10.6,0,-.641),1.81,.41,'9c9e96',DEF,False)
    for (t,q),(u,r) in zip(trace,trace[1:]):
        m.beam(q.p(0,0,.35),r.p(0,0,.35),.66,.77,'bdbdb3',DEF,False)
        m.beam(q.p(0,0,.892),r.p(0,0,.892),.368,.371,'727953',DEF,False)
    # Tangential Y piers. Span across the lower road at the campus crossing.
    for t in np.arange(15,ls.length,29.16):
        f=onaxis(ls,t,profile(t))
        if abs(f.y-6.2)<15.9:continue
        ground_z=(28.24 if abs(f.y-6.2)<41 else g.z(f.x,f.y))-.14
        if not g.c.land.buffer(2.6).contains(Point(f.xy())):continue
        h=f.z-ground_z
        if h<4:continue
        f.box(m,0,0,-h-.171,3.42,3.26,.99,'a3a296')
        f.box(m,0,0,-h*.5-1.61,2.61,1.71,h-1.94,'a9a599',DEF)
        for i in (-1,1):
            f.beam(m,(i*.57,0,-6.22),(i*6.14,0,-2.05),1.59,1.66,'a4a296',DEF)
        f.box(m,0,0,-2.164,17.9,2.39,1.08,'b3b2a9')
        f.box(m,0,0,-2.75,12.81,1.82,.46,'92918a')
    for t in np.arange(9,ls.length,34.46):
        lamp(m,onaxis(ls,t,profile(t)),10.97)
    for k in [492711256,492711259]:
        # Ramps into the Yujia Mountain North Road interchange.
        p=g.c.s[k].g
        def ht(t):
            a=p.interpolate(t);h=viaduct_level(a.y)
            if k==492711259:
                ratio=smoothstep(.02,.98,t/p.length)
                h=(1-ratio)*(g.z(*p.coords[0])+.09)+ratio*h
            else:
                ratio=smoothstep(0.,1.,t/p.length)
                h=(1-ratio)*h+ratio*(g.z(*p.coords[-1])+.4)
            return h
        rr=curve_frames(p,ht,3.7)
        deck(m,rr,5.61,.84,'b3b4ae','797f7e',ledge=.34)
        for side in (-1,1):railing(m,rr,2.62*side,'concrete',.91,.12)
        for t in np.arange(20.,p.length,21.5):
            q=onaxis(p,t,ht(t))
            h=q.z-g.z(q.x,q.y)
            if h>2.1 and g.c.land.buffer(.1).contains(Point(q.xy())):
                q.rod(m,(0,0,-h-.26),(0,0,-.92),.71,'aaa89c',DEF,9)
                q.box(m,0,0,-1.11,4.52,1.43,.56,'a7a69b')
    return ls

def throat(m,g):
    fr=CROSS
    # Four south/north surface carriageways span the university avenue beneath.
    # A skew in plan aligns the portal with the two connected campus ways.
    # The edges settle onto the approach grades at both ends.
    def point(x,y,h=0):
        xx,yy=fr.xy(x-.76,y)
        ramp=smoothstep(16.,33.91,abs(y))
        crown=28.72-.13*abs(x)/14.5
        return (xx,yy,crown*(1.-ramp)+ramp*(g.z(xx,yy)+.097)+h)
    lanes=[-15.58,-11.51,-7.88,-4.21,-.16,3.98,7.77,11.56,15.51]
    distances=np.linspace(-34,34,35)
    for y,v in zip(distances,distances[1:]):
        for i,(x,u) in enumerate(zip(lanes,lanes[1:])):
            m.quad(point(x,y),point(u,y),point(u,v),point(x,v),'7c8082','Asphalt',uvrect(x/6,-v/6,u/6,-y/6))
            m.quad(point(x,y,-.81),point(x,v,-.81),point(u,v,-.81),point(u,y,-.81),'77766d')
        for i,x in enumerate(lanes):
            if i in (0,4,8):
                m.beam(point(x,y,.37),point(x,v,.37),.41,.91,'b5b4ab',DEF,False)
                m.beam(point(x,y,.97),point(x,v,.97),.103,.104,'b0ad9f',STEEL,False)
                m.beam(point(x,y,.73),point(x,y,.99),.113,.119,'8d958f',STEEL,False)
                if i!=4:m.beam(point(x,y,-.37),point(x,v,-.37),.31,.79,'aaa99f',DEF,False)
            elif i in (1,7) or (y+34)%8<4:
                m.beam(point(x,y,.024),point(x,v,.024),.17,.034,'e3dfce','WhitePaint',False)
        for i in (-1,1):
            x=.52*i
            m.beam(point(x,y,.032),point(x,v,.032),.13,.032,'d2be6d','WhitePaint',False)
    # Side abutments, horizontal reveal, and white lighting strips run the
    # length of the underpass. No piers through the traversable centreline.
    for j in [-1,1]:
        for x in np.arange(-16.,15.8,2.):
            y=j*13.12+x*.183;y2=y+.366
            m.beam(point(x,y,-3.74),point(x+2,y2,-3.74),1.08,6.02,'998f80',DEF,False)
            m.beam(point(x,y,-1.21),point(x+2,y2,-1.21),1.46,.73,'bbb5a7',DEF,False)
            m.beam(point(x,y-j*1.05,-.894),point(x+2,y2-j*1.05,-.894),.279,.135,'fcf6e4','Lamp',False)
            m.beam(point(x,y-j*.58,-3.46),point(x+2,y2-j*.58,-3.46),.124,.271,'888070',DEF,False)
        for i in [-1,1]:
            m.beam(point(i*15.75,j*13.12+i*2.81,-3.7),point(i*15.75,j*13.12+i*2.81,-.27),.64,.98,'b8afa2',DEF)
    return fr

def arch(m,g):
    s=g.c.s
    ls=linemerge([s[1228689183].g,s[1228689184].g,s[1228689185].g])
    z0=g.z(*ls.coords[0])+.14;z1=g.z(*ls.coords[-1])+.14
    def h(t):
        u=t/ls.length
        return z1*u+z0*(1-u)+3.39*sin(pi*u)**1.42
    frames=curve_frames(ls,h,1.57)
    deck(m,frames,4.26,.449,'e8e4d8','d7d3c7','Paving',.371)
    for i in (-1,1):
        railing(m,frames,1.973*i,'stone',.95,.06)
        def bottom(t):return 19.5+4.01*sin(pi*t/ls.length)**.89
        for (t,e),(u,q) in zip(frames,frames[1:]):
            x=1.88*i
            a=e.xy(x,0);b=q.xy(x,0)
            y0=bottom(t);y1=bottom(u)
            m.quad((*a,y0),(*b,y1),(*b,q.z-.19),(*a,e.z-.19),'d0cebf')
            m.beam((*a,y0),(*b,y1),.6,.35,'e6e0d7',DEF,False)
            m.beam((*a,y0+.39),(*b,y1+.39),.56,.079,'b7b8ae',DEF,False)
            if t<4.3 or u>ls.length-4.3:
                e.box(m,x,0,-1.36,.58,1.71,2.26,'c9c9c1','StoneGrain',meters=2.2,base=False)
        e=frames[-1][1]
        e.box(m,1.973*i,0,.53,.24,.24,1.14,'e2e1d3')
        m.ellipsoid(e.p(1.973*i,0,1.19),.136,.136,.155,'e2e1d3',DEF,n=9,rows=6)

def footbridge(m,g):
    # Pedestrian overpass over Luoyu East Road, including a pair of flights.
    s=g.c.s
    lane=s[1069008991].g
    z0=32.81
    for k in (1069008991,1069008992,1069008993):
        path0=s[k].g
        if k==1069008991:
            path0=path0.intersection(g.c.land)
            if path0.is_empty:continue
            if path0.geom_type!='LineString':path0=max(lines(path0),key=lambda p:p.length)
            fr=curve_frames(path0,lambda t:z0+.27*sin(pi*t/path0.length),2.71)
            deck(m,fr,4.2,.74,'a09b89','bebdb0','Paving',.21)
            for i in (-1,1):railing(m,fr,1.97*i,'silver',1.25,.06)
            for d in [1.86,path0.length-1.46]:
                e=onaxis(path0,d,z0)
                e.rod(m,(0,0,-7.82),(0,0,-.61),.49,'a3a095',DEF,10)
                e.box(m,0,0,-.96,3.6,1.14,.78,'999380')
        else:
            a,b=path0.coords[0],path0.coords[-1]
            if Point(a).distance(lane)<Point(b).distance(lane):a,b=b,a
            e=Frame(*b,atan2(b[1]-a[1],b[0]-a[0])-pi/2,z0)
            h=z0-g.z(*a);n=round(h/.163)
            stair(m,e,0,0,-h,2.61,h,n,path0.length/n,'b7b5aa',True,.41)

def smaller(m,g,f):
    path0=f.g
    length=path0.length
    z0=g.z(*path0.coords[0])+.105;z1=g.z(*path0.coords[-1])+.105
    water=g.c.allwater.intersects(path0)
    if f.id=='w103488148':z0+=.65
    def profile(d):
        t=d/length
        lift=1.14 if water and length>=27 else .54 if water else .6
        if f.id=='w103488148':lift=.46
        return z0*(1-t)+z1*t+lift*sin(pi*t)
    pedestrian=path(f)
    w=(3.03 if pedestrian else rdwidth(f)+2.01)
    frames=curve_frames(path0,profile,2.15 if pedestrian else 3.21)
    deck(m,frames,w,.63,'b5b19c','c7bbaa' if pedestrian else '898983','Paving' if pedestrian else 'Asphalt',.242 if pedestrian else .51)
    if not pedestrian and w>=8:guide(m,frames,0,.133,'ccba6e',.036,3)
    for side in [-1,1]:
        x=side*(w*.5-.159)
        railing(m,frames,x,'stone' if f.id=='w102161673' else ('silver' if pedestrian else 'light'))
        if not pedestrian:guide(m,frames,x-side*.62,.145,'dcd9c6')
        for (d,e),(dd,q) in zip(frames,frames[1:]):
            m.beam(e.p(x*.71,0,-.72),q.p(x*.71,0,-.72),.43,.42,'a9a79b',DEF,False)
    if length>29 and water:
        for d in np.linspace(0,length,math.ceil(length/16)+1)[1:-1]:
            e=onaxis(path0,d,profile(d))
            for i in [-1,1]:
                x=i*w*.306
                e.rod(m,(x,0,-4.28),(x,0,-.71),.278 if pedestrian else .402,'978e82',DEF,8)
            e.box(m,0,0,-.97,w*.81,.87,.491,'acab9e')

def river_edge(m,g):
    p=g.c.s[944515200].g
    # A timber coping follows the bends of Huxi along the two red running paths.
    for poly in polygons(p):
        ring=poly.exterior.simplify(.28)
        coords=np.array(shapely.segmentize(ring,2.8).coords)
        h=20.45
        for k,(a,b) in enumerate(zip(coords,coords[1:])):
            if a[1]>364 or a[1]<-913:continue
            m.beam((*a,h+.085),(*b,h+.085),.295,.27,'8c6544',DEF,False)
            if k%2==0:
                m.rod((*a,h-.19),(*a,h+.36),.138,'67472e',DEF,n=6)

def build(g):
    gl=BinaryGLTF('Hongshan crossings · separate structural levels')
    m=Mesh('光谷大道高架与匝道',layer='bridges',feature='viaduct',title='光谷大道高架')
    highroad(m,g);gl.mesh(m)
    m=Mesh('喻家湖路 · 东西校区下穿通道',layer='bridges',feature='crossing',title='东西校区通道')
    throat(m,g);gl.mesh(m)
    m=Mesh('湖溪河步行拱桥',layer='bridges',feature='riverarch',title='湖溪河步行拱桥')
    arch(m,g);gl.mesh(m)
    m=Mesh('珞喻东路步行天桥',layer='bridges',feature='luoyubridge')
    footbridge(m,g);gl.mesh(m)
    m=Mesh('湖溪河 · 护岸',layer='bridges',feature='revetment')
    river_edge(m,g);gl.mesh(m)
    for f in g.c.roads:
        if groundpath(f) or overpass(f) or not is_bridge(f) or f.id in LOWER:continue
        m=Mesh((f.name or ('步行桥' if path(f) else '桥梁'))+' '+f.id,layer='bridges',feature=f.id,title=f.name)
        smaller(m,g,f);gl.mesh(m)
    gl.write(OUT/'bridges.glb')
if __name__=='__main__':build(ground())
