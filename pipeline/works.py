"""Small campus sites, edge treatments and site-work evidence.
The locations of the sites are mapped. Temporary structures and equipment
are visual interpretations and are kept in an independent model layer.
"""
from drape import *
from sports import highest,pad,fence,arc,stripe2,paintbox
from modern import exterior,stair,lettering,door
from streets import frame_at
from axis import boxwood,lantern
from shapely.ops import substring
from math import ceil

def runway(m,g):
    site=g.c.s[1023929898].g
    fr=Frame(678.3539,64.895,-.190735)
    p=site.buffer(-1.47)
    service=g.c.s[1528957991].g.buffer(2.46)
    surface(m,g,p.difference(service),.043,'b7ac98','Paving',5.41,fr.a)
    # A single training apron with low contrast reverse-parking boxes, S-curves,
    # and route loops. Indicative striping based on the driver-training land use.
    course=fr.to_world(Polygon([(-98,-77),(95,-77),(91,-44),(68,-35),(57,-9),(22,-8),
        (4,-25),(-34,-26),(-70,-37)]))
    crown=course.buffer(-7).buffer(7)
    surface(m,g,crown,.068,'8f9088','Asphalt',4.65,fr.a)
    for x,y,n in [(-10,-63,10),(-23,-41,10),(60,-68,6)]:
        for i in range(n):
            xx=x+(i-(n-1)/2)*4.36
            pts=LineString([fr.xy(xx-1.59,y+3.5),fr.xy(xx-1.59,y-3.51),fr.xy(xx+1.59,y-3.51),fr.xy(xx+1.59,y+3.5)])
            if not crown.contains(pts):continue
            line_mesh(m,g,pts,.143,.115,'dbbb74',MAT0)
    for offset in [0,12]:
        for side in [-2.,2.]:
            pts=LineString([fr.xy(40+offset+side+3.09*sin(u*.159),u)for u in np.arange(-49,-10,1.71)])
            line_mesh(m,g,pts,.14,.121,'ebe2c5',MAT0)
    for ls in edges(crown.buffer(-2.23)):
        line_mesh(m,g,ls,.125,.121,'ddd0ae')
    # Weathered strips and a returning circuit on the north half.
    for i in range(2):
        q=fr.child(16+i*32,54,0,-.053)
        p=q.rect(0,0,29.3,28.46).intersection(site.buffer(-8))
        if p.is_empty:continue
        surface(m,g,p,.086,'a8a596','Asphalt',4.26,q.a)
        for ls in edges(p.buffer(-3.91,quad_segs=4)):
            line_mesh(m,g,ls,.159,.146,'e5d4a7',MAT0)
    for x in [-53.7,-35.,-16.,3.,22.,41.,60.,79.]:
        for y in (-80.,-32.):
            a,b=fr.xy(x,y)
            if not site.contains(Point(a,b)):continue
            e=Frame(a,b,fr.a,g.z(a,b))
            e.rod(m,(0,0,.093),(0,0,.76),.171,'b14b22',DEF,7,r2=.026)
            e.rod(m,(0,0,.37),(0,0,.45),.119,'ded8b5',DEF,7,r2=.091)
    for x,y in [(-4.,1.),(16.,4.),(41.,3.)]:
        q=fr.child(x,y)
        q.z=g.z(q.x,q.y)+.041
        for xx in [-5.,0.,5.]:q.box(m,xx,0,1.41,.101,.101,3.04,'7d8682',STEEL)
        q.box(m,0,0,2.97,12.95,3.59,.11,'79827c',STEEL)
        q.box(m,0,0,.437,10.32,.515,.22,'a88c6a')
    for ls in [LineString([fr.xy(78,9),fr.xy(84,73),fr.xy(-15,83)])]:
        line_mesh(m,g,ls,.52,.43,'896c50',DEF)
        for pt in np.arange(1.,ls.length,3.15):
            u=ls.interpolate(pt);e=Frame(u.x,u.y,0,g.z(u.x,u.y));e.box(m,0,0,.51,.091,.097,1.12,'777268',STEEL)

def adventure(m,g):
    p=g.c.s[1528957969].g
    surface(m,g,p,.056,'8c9a69','Turf',4.45)
    fr=Frame(-181.64,-508.36,-.114)
    R=rng('ropes')
    # Low ropes course and climbing surfaces, scaled using the site extents.
    for i,shade in enumerate(['647873','9c613e','477277']):
        q=fr.child(-14.+i*10.13,22.54)
        q.z=g.z(*q.xy())
        for side in (-1,1):
            q.box(m,side*4.41,0,5.51,.32,.42,12.04,'495453',STEEL)
            q.beam(m,(side*4.41,4.57,-.41),(side*4.41,0,11.4),.22,.21,'5c6a68',STEEL)
        ys=[0,.39,-.68,-.31,-1.31]
        for j in range(4):
            q.quad(m,[(-4.41,ys[j],j*2.84),(4.41,ys[j],j*2.84),(4.41,ys[j+1],(j+1)*2.84),(-4.41,ys[j+1],(j+1)*2.84)],tint(shade,R.uniform(.91,1.1)))
            for _ in range(17):
                v=R.random()
                m.ellipsoid(q.p(R.uniform(-4.,4.),(1-v)*ys[j]+v*ys[j+1]-.087,(j+v)*2.84),.139,.124,.116,
                    R.choice(['e2b757','883924','8bb29e','305d8a','cc6225']),DEF,6,4)
        q.box(m,0,0,11.65,9.38,4.62,.31,'a9aba4',STEEL)
    for row in range(3):
        nodes=[]
        for i in range(5):
            q=fr.child(-16+i*8.0,-24.31+row*14.46)
            q.z=g.z(q.x,q.y)
            q.rod(m,(0,0,-.32),(0,0,6.64),.153,'95693a',DEF,8)
            q.box(m,0,0,3.+row*.651,2.1,2.07,.224,'9e7947')
            nodes.append(q)
        for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
            h=3.+row*.651
            for side in (-1,1):
                for hh in [h,6.24]:
                    m.beam(a.p(0,side*.43,hh),b.p(0,side*.43,hh),.053,.052,'575958',STEEL)
                for j in range(9):
                    base=add(mul(a.p(0,side*.43,h),1-(j+.5)/9),mul(b.p(0,side*.43,h),(j+.5)/9))
                    m.beam(base,add(base,(0,0,6.24-h)),.019,.024,'a58a5a',DEF,False)
                    if side==1 and i%2==0:
                        m.beam(base,add(base,a.vector(0,-.91,0)),.52,.09,'a78659',DEF)
    for j in (-1,1):
        x,y=fr.xy(19.94*j,5.1)
        flood0=Frame(x,y,0,g.z(x,y));lantern(m,flood0,0,0,0,6.11,2)

MAT0='WhitePaint'
def peripheral_gates(g,gl):
    for k,a,w in [('n1179083162',.087,8.8),('n1179083164',-.083,9.65),('n1179089188',-.103,9.44),
                      ('n1260855436',-1.493,5.66),('n4807102395',-2.17,6.26)]:
        s=g.c.s[k]
        text='紫菘门' if k=='n1260855436' else s.name
        x,y=s.p
        z=g.z(x,y)
        q=Frame(x,y,a,z)
        m=Mesh(text,layer='gates',feature=k,title=text,interpretation=True)
        for side in (-1,1):
            g1=q.child(side*(w*.5+.84),0)
            g1.z=g.z(g1.x,g1.y)
            g1.box(m,0,0,.087,1.31,2.63,.43,'b3a58e')
            g1.box(m,0,0,1.03,1.1,1.93,1.57,'978b7b','StoneGrain',meters=2.4)
            g1.box(m,0,0,2.15,1.03,1.9,1.16,'4e6464',GLASS)
            for xx in (-.53,.53):
                for y1 in (-.911,.911):g1.box(m,xx,y1,2.18,.104,.087,1.47,'c7beb1')
            g1.box(m,0,-.018,2.899,1.94,3.02,.24,'b8ae96')
            g1.box(m,0,-.824,2.868,1.83,1.84,.132,'aa997e',STEEL)
            g1.box(m,0,-.982,1.073,.95,.092,.66,'6f4335')
            lettering(m,g1,text,0,-1.041,1.081,.78,.25,'eddbb5',.015,'kai',.137,solid=False)
            g1.rod(m,(0,.75,3.01),(0,.75,3.91),.044,'b9b6ab',STEEL,n=7)
            m.ellipsoid(g1.p(0,.75,4.06),.218,.218,.218,'ebe2c9','Lamp')
            for i in range(3):
                u=.76*i+1.29
                g1.box(m,side*u,.05,.554,.163,1.41,1.111,'909a96',STEEL,topcol='3a4f4f')
            for xx in [1.32,2.83]:
                g1.box(m,side*xx,.33,1.51,.105,.089,3.02,'c1c6bf',STEEL)
            g1.box(m,side*2.,0,3.04,2.81,3.42,.146,'8b9491',STEEL)
            g1.box(m,-side*.995,0,.54,.316,.32,1.103,'daaa54')
        for i in range(-4,5):
            q.rod(m,(0,.715*i,-.037),(0,.715*i,.86),.076,'b7ae96',STEEL,8)
        gl.mesh(m)

def grader(m,g,p,seed0,style='site'):
    R=rng(seed0)
    surface(m,g,p,.048,'a98e6f' if style=='site' else 'a3986d','Earth',4.9,.073)
    # Traces of tyre tracks and two rough strips on currently unbuilt plots.
    x,y,w,d,a=fitrect(p)
    q=Frame(x,y,a)
    for j in range(5):
        length=R.uniform(w*.26,w*.94);u=R.uniform(-.36,.36)*d
        strip=LineString([q.xy(-length*.5,u),q.xy(-length*.29,u+2.81),q.xy(length*.24,u-1.21),q.xy(length*.5,u-.76)])
        for part in lines(strip.intersection(p.buffer(-1.2))):
            for side in [-1,1]:
                for line in lines(part.offset_curve(side*.72)):
                    line_mesh(m,g,line,.42,.083,'968365','Earth')
    for _ in range(int(p.area/326.)):
        xx,yy=q.xy(R.uniform(-w*.5,w*.5),R.uniform(-d*.5,d*.5))
        if not p.contains(Point(xx,yy)):continue
        h=g.z(xx,yy)
        r=R.uniform(1.8,4.92)
        if p.boundary.distance(Point(xx,yy))<r:continue
        m.ellipsoid((xx,yy,h-.24),r,r*R.uniform(.58,1.24),R.uniform(.34,.97),R.choice(['99805e','a58164','cab085','927b53','8e8b55']),DEF,8,4,R.random())
    # Discontinuous site panels at the perimeter; leave the mapped access open.
    for ls in edges(p.buffer(-.54).simplify(.56)):
        coords=list(ls.coords)
        for a1,b1 in zip(coords,coords[1:]):
            l=math.dist(a1,b1)
            if l<12.:continue
            d=LineString([a1,b1])
            for i in range(ceil(l/3.)):
                if i==1 and l>34.:continue
                t=i*3.
                p1=d.interpolate(t);p2=d.interpolate(t+3.)
                aa=p1.coords[0];bb=p2.coords[0]
                za=g.z(*aa);zb=g.z(*bb)
                h=1.89 if style=='site' else 1.11
                m.quad((*aa,za-.28),(*bb,zb-.28),(*bb,zb+h),(*aa,za+h),R.choice(['788e85','859c91','7b968b']) if style=='site' else '80834a')
                m.beam((*aa,za+h),(*bb,zb+h),.068,.086,'c6cbbe',STEEL,ends=False)
                m.beam((*aa,za-.06),(*aa,za+h+.09),.079,.086,'768079',STEEL,ends=False)

def crane(m,e,h=42.,out=53.):
    # Tower crane, a visual indication of the state of construction only.
    ochre='c87524';gold='d6933c'
    e.box(m,0,0,.43,5.,4.83,1.52,'a69582')
    for i in [-1,1]:
        for j in [-1,1]:e.box(m,i*.92,j*.92,h*.5,.17,.17,h,ochre,STEEL)
    for k in range(round(h/2.42)):
        for j in range(4):
            f=e.child(0,0,k*h/round(h/2.42),j*pi*.5)
            f.box(m,0,-.92,0,2.,.127,.132,gold,STEEL,base=False)
            f.beam(m,(-.92*(-1)**k,-.92,0),(.92*(-1)**k,-.92,h/round(h/2.42)),.091,.092,ochre,STEEL,ends=False)
    a=e.child(z=h)
    a.box(m,0,0,.56,3.13,2.74,1.33,ochre,STEEL)
    a.box(m,2.72,.38,-.07,2.22,1.82,2.37,'d8a768')
    a.box(m,2.83,.38,.23,2.26,1.94,1.18,'4c5f62',GLASS)
    a.box(m,-12.45,0,.14,3.7,2.37,3.82,'978c80')
    for j in range(5):a.box(m,-13.97+.73*j,0,.2,.068,2.4,3.82,'675f56')
    for y in [-.906,.906]:
        a.beam(m,(-14.7,y,1.34),(out,y,1.34),.155,.13,ochre,STEEL)
        a.beam(m,(-1.27,y,1.26),(0,0,8.46),.14,.14,gold,STEEL)
        a.beam(m,(1.27,y,1.26),(0,0,8.46),.14,.14,gold,STEEL)
        for i in range(29):
            x0=-14.64+(out+14.64)*i/29;x1=-14.64+(out+14.64)*(i+1)/29
            a.beam(m,(x0,y,1.34),((x0+x1)*.5,0,2.75),.081,.076,gold,STEEL,ends=False)
            a.beam(m,((x0+x1)*.5,0,2.75),(x1,y,1.34),.081,.076,gold,STEEL,ends=False)
            if y<0:a.beam(m,(x0,-.91,1.35),(x0,.91,1.35),.074,.078,ochre,STEEL,ends=False)
    a.beam(m,(-14.61,0,2.76),(out,0,2.76),.13,.14,ochre,STEEL)
    for x in (-12.6,17.75,out-7.52):a.beam(m,(0,0,8.39),(x,0,2.71),.056,.051,'555953',STEEL)
    a.box(m,out*.84,0,1.25,1.16,2.11,.38,'835e3b',STEEL)
    for y in (-.2,.2):a.rod(m,(out*.84,y,-4.81),(out*.84,y,1.12),.025,'434644',STEEL,5)
    a.box(m,out*.84,0,-4.93,.526,.427,.48,'be932e',STEEL)

def construction(g,gl):
    s=g.c.s
    roads=unary_union([f.g.buffer(rdwidth(f)/2+.81) for f in g.c.roads])
    mask=unary_union([roads,g.c.roofs.buffer(3.25),g.c.allwater.buffer(2.41)])
    for key in [1528174854,1528174853,1456811267,1484333083]:
        p=s[key].g.difference(mask)
        m=Mesh('整理中的地块 · '+str(key),layer='works',feature=s[key].id)
        grader(m,g,p,key,'grass' if key==1528174854 else 'site')
        gl.mesh(m)
    p=unary_union([v.g for k,v in g.c.bld.items() if k.startswith('m4')])
    p=p.buffer(.64,join_style=2).buffer(-.64,join_style=2)
    z=g.c.specs['m4a'].ground
    q=Frame(-243.,-284.,-.096,z)
    m=Mesh('博士生公寓二期 · 施工示意',layer='works',feature='phase2')
    # The documented topping-out state is conveyed by interrupted red guard
    # rails and graded safety mesh. The building itself remains separately editable.
    for e,l,n in exterior(p.buffer(.49,join_style=2),z,7.):
        for k in [2,5,8,9]:
            h=3.36*k
            e.box(m,0,0,h+.53,l,.168,1.086,'b54e2e',STEEL,faces=(0,2),base=False)
        for x in np.linspace(-l*.5,l*.5,ceil(l/5)):
            e.box(m,x,-.163,15.5,.141,.152,31.43,'998771',STEEL,base=False)
        e.plane(m,0,-.059,15.71,l,28.14,'c89063','FenceDiagonal',uv=uvrect(0,0,l*.61,16.52))
    crane(m,q.child(39.,-8.,0,.16),43.91,53.)
    crane(m,q.child(-51.,7.,0,pi-.46),39.64,42.16)
    gl.mesh(m)

def primary(m,g):
    # Compact track surrounding the mapped primary school pitch.
    q=Frame(-760.73,69.77,-.11,41.21)
    outline=LineString([q.xy(0,-10.76),q.xy(0,10.76)])
    outer=outline.buffer(20.45)
    inner=outline.buffer(14.97)
    p=outer.difference(inner).difference(g.c.roofs.buffer(.64)).difference(g.c.s[1049245518].g.buffer(.31))
    surface(m,g,p,.115,'ae587a','PU',4.,q.a)
    for r in np.linspace(15.1,20.3,5):
        line=outline.buffer(r,quad_segs=24).boundary
        for ls in lines(line.intersection(p)):line_mesh(m,g,ls,.072,.142,'ecd5b3',MAT0)
    # Two toned soft play pads in the kindergarten grounds.
    q=Frame(-880.,81.4,-.10)
    for j in [-1,1]:
        e=q.child(0,j*13.)
        surface(m,g,e.rect(0,0,23.,21.),.08,'6394a0' if j<0 else 'ba886c','PU',5.,q.a)
        for k in range(3):
            u=e.child((k-1)*5.6,.0);u.z=g.z(*u.xy())
            u.box(m,0,0,1.64,2.42,2.37,.216,'e99030')
            for xx in [-1.,1.]:
                for yy in [-1.,1.]:u.box(m,xx,yy,2.,.14,.15,3.78,'466e65')
            u.rod(m,(0,0,3.71),(0,0,4.85),1.98,'cc684f' if k%2 else 'e4a630',DEF,4,r2=.048,smooth=False)
            u.beam(m,(0,-1.,1.66),(0,-4.2,.3),.87,.17,'edbe33')
            if k<2:u.box(m,2.79,0,1.62,3.52,.94,.185,'609088')

def build(g):
    gl=BinaryGLTF('Public amenities and works in progress')
    from access import append as pedestrian_gates
    pedestrian_gates(gl,g)
    peripheral_gates(g,gl);construction(g,gl)
    for name,fn,feature in [('华科大驾校',runway,'w1023929898'),('素质拓展场地',adventure,'w1528957969'),('附属场地',primary,'playground')]:
        m=Mesh(name,layer='amenities',feature=feature,title=name)
        fn(m,g);gl.mesh(m)
    gl.write(OUT/'works.glb')
if __name__=='__main__':build(ground())
