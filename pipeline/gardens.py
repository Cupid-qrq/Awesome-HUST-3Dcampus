"""Public artworks, lakeside gardens and ridge overlooks."""
from pavilions import *
from scipy.spatial import cKDTree

def leaf_film(m,x,y,z,r,a,tilt,col):
    # Individually cupped leaves. One missing wedge and a fold in the opposite
    # rim help break the silhouette from both the water and the footbridge.
    pts=[(x,y,z-.023)]
    for j in range(10):
        t=j*.671+a
        w=r*(1+.08*sin(3.44*j))
        zz=z+.151*r+tilt*r*cos(t-a)+.025*sin(j*1.88)
        pts.append((x+cos(t)*w,y+sin(t)*w,zz))
    m.raw(pts,(0,0,1),(0,0),col,[(0,i+1,i+2) for i in range(9)],'Foliage')

def lotus(m,g,k,ncluster,nleaf,R,clear=None,flowers=True):
    p=g.c.s[k].g.buffer(-1.28)
    if clear is not None:p=p.difference(clear)
    shapely.prepare(p)
    z=g.waters[k]
    colors=['62853b','587b39','93ab52','769441','84a548','4f7d3e','518142','6e8c36','508046','74974e']
    bounds=p.bounds
    for ii in range(ncluster):
        for j in range(80):
            x=R.uniform(bounds[0],bounds[2]);y=R.uniform(bounds[1],bounds[3])
            if shapely.contains_xy(p,x,y):break
        else:continue
        if k=='w103495730' and ii<2:x,y=[(-494.4,-498.6),(-497.,-493.5)][ii]
        rad=R.uniform(1.85,4.21)
        for j in range(nleaf):
            a=R.uniform(-pi,pi);r=R.random()**.56*rad
            xx=x+r*cos(a);yy=y+.77*r*sin(a)
            if not shapely.contains_xy(p,xx,yy):continue
            radius=R.uniform(.2,.478)
            h=R.uniform(.052,.31) if R.random()<.24 else R.uniform(.036,.108)
            leaf_film(m,xx,yy,z+h,radius,2.31*a,R.uniform(.06,.36),R.choice(colors))
            if h>.184:m.beam((xx-.047,yy,z-.04),(xx,yy,z+h),.029,.028,'497047',DEF,False)
            if flowers and R.random()<.044:
                h+=R.uniform(.24,.63)
                m.beam((xx,yy-.06,z),(xx+.115,yy,z+h),.024,.025,'7c863c',DEF,False)
                f=Frame(xx+.115,yy,a,z+h)
                for side in range(8):
                    e=f.child(a=side*pi*.25)
                    s=R.uniform(.85,1.22)
                    rr=.162 if side%2==1 else .107
                    e.quad(m,[(0,0,0),(.078,-.065,.036),(rr,0,.155*s),(.078,.065,.036)],'e18b8a',DEF,cols=['f4cfaf','f0b4b2','cd4677','fad9c9'])
                m.ellipsoid(f.p(0,0,.077),.059,.059,.072,'f8ca62',DEF,6,4)

def pond_gardens(g,gl):
    s=g.c.s;R=rng(2016)
    for k,nc,nl,standoff in [('w103813874',55,128,s[1030022057].g.buffer(1.4).union(s[1030022058].g.buffer(.35))),
                  ('w103495730',13,49,s[103495762].g.buffer(2.).union(s[103495743].g.buffer(.54))),
                  ('w102161269',46,115,None),('w1013088576',19,83,None),('r13709657',9,36,None)]:
        m=Mesh((s[k].name or '荷塘')+' · 水生植物',layer='gardens',feature='garden-'+k)
        lotus(m,g,k,nc,nl,R,standoff,k not in ('w103495730','r13709657'))
        gl.mesh(m)
    for k in ['w103813874','w103495730','r13709657','w102161269','w1013088576','w102161670','r13705236','w944515200']:
        m=Mesh((s[k].name or '湖滨')+' · 岸线',layer='gardens',feature='bank-'+k)
        p=s[k].g
        z=g.waters[k]
        # Irregular clusters of rushes leave the formal planted edges open.
        for zone in polygons(p):
            ls=zone.exterior
            for t in np.arange(0,ls.length,4.12):
                pt=ls.interpolate(t)
                if R.random()<.41 or k=='r13705236' and pt.x<529 and pt.y>-224:continue
                for h in range(3):
                    center=ls.interpolate(t+R.uniform(-1.42,1.42))
                    for j in range(8):
                        a=R.random()*TWO_PI
                        fr=Frame(center.x+.32*R.random()*cos(a),center.y+.32*R.random()*sin(a),a,z-.12)
                        w=R.uniform(.026,.076);height=R.uniform(.48,1.09);dx=R.uniform(.05,.58)
                        m.face([fr.p(0,-w,0),fr.p(0,w,0),fr.p(dx,0,height)],R.choice(['768345','869249','5d7b3d','899c50']),'Foliage')
        if m.tris:gl.mesh(m)

def hills(g,gl):
    s=g.c.s
    for k,text,n in [('n9401762974','不鸣不飞亭',6),('n9401762975','薰风亭',4),('n9452603087','思源亭',4)]:
        f=s[k]
        x,y=f.p
        q=Frame(x,y,.02,g.z(x,y))
        radius=3.36 if n==6 else 3.59
        m=Mesh(text,layer='gardens',feature=k,title=text)
        q.rod(m,(0,0,-2.11),(0,0,.29),radius,'928470',DEF,n=12)
        q.rod(m,(0,0,.28),(0,0,.55),radius-.39,'b1a08a',DEF,n=12)
        for j in range(n):
            e=q.child(a=TWO_PI*j/n)
            u=2.28*sin(pi/n);v=2.28*cos(pi/n)
            e.rod(m,(u,-v,.55),(u,-v,3.5),.147,'853527',DEF,n=10)
            e.box(m,0,-v,3.076,2*u+.26,.24,.414,'832f20')
            if j not in (0,n//2):e.box(m,0,-v,.96,2*u,.35,.14,'96532d')
        courtyard_roof(m,q,radius+.3,'slate' if n==4 else 'glaze',3.57,n,False)
        q.box(m,0,-2.28*cos(pi/n)-.15,3.01,1.81,.095,.55,'272620')
        lettering(m,q,text,0,-2.28*cos(pi/n)-.207,3.01,1.48,.363,'dcb665',.023,'kai',.138,solid=False)
        gl.mesh(m)
    # Feng Fei Tai: rough masonry base, round reinforced-concrete lookout, ring
    # of radial outriggers and an open perimeter railing.
    f=s['n6137810091'];x,y=f.p
    m=Mesh('凤飞台',layer='gardens',feature=f.id,title=f.name)
    q=Frame(x,y,.14,g.z(x,y))
    q.rod(m,(0,0,-2.77),(0,0,1.46),5.2,'8a7564',DEF,12,r2=4.55,smooth=False)
    q.box(m,0,-3.93,.81,5.42,3.48,3.41,'827466','StoneGrain',meters=3)
    q.box(m,0,-5.729,1.51,2.41,.18,1.16,'272829')
    lettering(m,q,'鳳飛臺',0,-5.843,1.54,2.09,.63,'c3a66a',.035,'kai',.24,solid=False)
    q.rod(m,(0,0,5.27),(0,0,5.74),5.74,'c8c4b8',DEF,44)
    for j in range(12):
        e=q.child(a=j*pi/6)
        e.box(m,0,-3.33,3.53,.44,.44,3.94,'979686')
        e.beam(m,(0,-3.32,2.21),(0,-5.47,5.33),.33,.39,'9d9c8d')
        e.box(m,0,-3.19,5.117,1.86,.43,.54,'aca99a')
        for u in np.linspace(-1.38,1.38,6):
            e.box(m,u,-5.43,6.28,.079,.078,1.21,'c8c7bb')
        for h in (5.86,6.76):e.box(m,0,-5.43,h,3.02,.11,.12,'c5c5bb')
    for i in range(25):
        e=q.child(a=i*.235)
        e.box(m,0,-2.22,1.44+.168*i,1.1,1.3,.235,'afa99b')
    gl.mesh(m)

def memorials(g,gl):
    s=g.c.s
    # Founding monument at the lotus pond. Four splayed stone legs carry a
    # suspended inscribed panel and a polished sphere.
    f=s['n9442093418'];x,y=f.p
    q=Frame(x,y,.15,g.z(x,y))
    m=Mesh(f.name,layer='gardens',feature=f.id,title=f.name)
    for h,r in [(-.37,6.21),(.035,5.11),(.27,3.84)]:
        q.rod(m,(0,0,h-.41),(0,0,h+.33),r,'b6a18f',DEF,32,r2=r-.13)
    for i in range(4):
        e=q.child(a=i*pi*.5+.7854)
        pts=[]
        for h,u,w,t in [(.61,-2.16,1.32,2.),(7.44,-.37,.57,.52)]:
            pts.append([e.p(-w*.5,u-t*.5,h),e.p(w*.5,u-t*.5,h),e.p(w*.5,u+t*.5,h),e.p(-w*.5,u+t*.5,h)])
        for j in range(4):
            m.quad(pts[0][j-1],pts[0][j],pts[1][j],pts[1][j-1],'a58478','StoneGrain',uvrect(0,0,1,3))
    q.box(m,0,0,5.1,1.35,2.23,2.81,'9d7a71','StoneGrain')
    lettering(m,q,'华中科技大学建校纪念碑',0,-1.15,5.12,.217,2.61,'c78f75',.017,'kai',.08,True,solid=False)
    m.ellipsoid(q.p(0,0,7.92),.85,.85,.85,'b4b4a6',STEEL,24,14)
    gl.mesh(m)
    f=s['n9442093419'];x,y=f.p;q=Frame(x,y,0,g.z(x,y))
    m=Mesh('商鼎',layer='gardens',feature=f.id,title=f.name)
    q.box(m,0,0,.19,3.3,3.16,.76,'807062')
    col='5e6957'
    for x in [-.71,.71]:
        for y in [-.53,.53]:
            q.rod(m,(x,y,.47),(x*.86,y*.86,1.37),.139,col,'Copper',12,r2=.186)
        q.box(m,x,0,2.81,.168,1.11,.19,col,'Copper')
        for y in [-.46,.46]:q.box(m,x,y,2.54,.16,.18,.61,col,'Copper')
    body=q.rect(0,0,1.92,1.51)
    m.extrude(body.difference(q.rect(0,0,1.57,1.22)),q.z+1.15,q.z+2.31,col,'Copper')
    m.flat(body,q.z+1.24,'404438')
    for i in range(4):
        q0=q.child(a=i*pi/2)
        w,d=(1.87,.76) if i%2==0 else (1.5,.97)
        for z0 in [1.27,1.99,2.14,2.28]:q0.box(m,0,-d,z0,w,.061,.078,'78806a','Copper')
        for x0 in np.linspace(-w*.43,w*.43,9):
            for side in [-1,1]:q0.beam(m,(x0-.071,-d-.025,1.69+.18*side),(x0+.071,-d-.025,1.69),.04,.05,'808569','Copper')
    gl.mesh(m)
    f=s['n9452574184'];x,y=f.p;q=Frame(x,y,0,g.z(x,y))
    m=Mesh(f.name,layer='gardens',feature=f.id,title=f.name)
    q.box(m,0,0,.14,2.64,1.83,.67,'998774')
    q.box(m,0,0,1.84,1.19,.49,2.96,'585048','StoneGrain')
    lettering(m,q,f.name,0,-.26,1.88,.36,2.31,'d0ae68',.033,'kai',.15,True,solid=False)
    gl.mesh(m)
    # An aged bronze scholar in a long robe in front of West Twelve.
    f=s['n13360719876'];x,y=f.p;q=Frame(x,y,.146+pi/2,g.z(x,y))
    m=Mesh(f.name,layer='gardens',feature=f.id,title=f.name)
    e=q
    e.box(m,0,0,-.029,13.85,13.45,.36,'c4ad94','Paving',meters=4)
    for i in (-1,1):
        e.box(m,0,i*5.38,.16,13.16,.45,.05,'886e53')
        e.box(m,i*5.69,0,.16,.43,10.74,.05,'886e53')
    e.box(m,0,0,1.12,2.4,2.32,2.17,'adaca3','StoneGrain')
    e.box(m,0,0,2.28,2.51,2.45,.242,'554b42')
    lettering(m,e,'老子',0,-1.21,1.26,.52,1.16,'d1ae69',.031,'kai',.26,True)
    e=e.child(0,0,2.37)
    c='4c5a53'
    ruled_body(m,e,[(0,0,.03,.69,.51),(0,0,.17,.74,.49),(.08,0,1.24,.65,.45),(.01,0,2.12,.52,.38),
                     (-.07,0,2.67,.56,.41),(-.08,0,2.89,.42,.383),(-.08,0,3.05,.23,.24)],c,'Copper',30,.052)
    m.ellipsoid(e.p(-.08,-.084,3.19),.288,.317,.381,c,'Copper',18,12)
    m.ellipsoid(e.p(-.06,.059,3.59),.145,.181,.16,c,'Copper',14,8)
    for i in (-1,1):
        e.rod(m,(i*.41,0,2.77),(i*.65,-.28,2.05),.292,c,'Copper',13,r2=.335)
        e.rod(m,(i*.65,-.28,2.05),(i*.103,-.548,2.32),.311,c,'Copper',13,r2=.18)
        m.ellipsoid(e.p(i*.126,-.66,2.329),.165,.164,.118,c,'Copper')
        m.ellipsoid(e.p(-.077+i*.115,-.376,3.281),.094,.034,.043,c,'Copper',10,5)
    e.rod(m,(-.08,-.336,3.14),(-.13,-.485,2.42),.18,c,'Copper',13,r2=.041)
    e.rod(m,(-.081,-.37,3.25),(-.081,-.429,3.17),.051,c,'Copper',9,r2=.069)
    gl.mesh(m)

def science_park(g,gl):
    p=g.c.s[98865830]
    m=Mesh(p.name,layer='gardens',feature=p.id,title=p.name)
    e=Frame(1252.54,-53.91,-.102,33.71)
    e.box(m,0,0,-.137,26.,45.6,.525,'c2ac9c','Paving',meters=3.58)
    for i in (-1,1):
        boxwood(m,e,i*10.74,-5.5,2.24,20.63,.75,.31)
        lantern(m,e,i*8.31,-15.65,.18,5.12,3)
    # Curved white arcade, five risers, clipped beds and the commemorative bust.
    for i in range(5):
        e.box(m,0,14.32+i*.27,.195+i*.084,23.9,11.82-i*.54,.19+i*.17,'b8997f')
    poly=[]
    for j in range(15):
        a=-1.12+j*2.24/14
        q=e.child(11.93*sin(a),6.28+11.93*cos(a),1.,-a)
        if j%2==0:q.box(m,0,0,1.79,.441,.46,3.57,'e0dace')
        q.box(m,0,0,3.51,1.99,.44,.4,'e1d9ca')
        for i in range(3):
            q.box(m,-.611+i*.61,0,3.81,.194,2.53,.17,'e4e0d4')
    e=e.child(0,3.9,.133)
    e.box(m,0,0,.17,3.21,2.64,.33,'67584c')
    e.box(m,0,0,1.24,2.416,1.88,1.84,'403734','StoneGrain')
    lettering(m,e,'爱因斯坦',0,-.982,1.59,1.62,.33,'c3b293',.021,'kai',.21,solid=False)
    lettering(m,e,'ALBERT EINSTEIN',0,-.988,1.16,1.79,.143,'cfbea7',.02,'sans',.1,solid=False)
    bronze='675f53';c='706754'
    m.ellipsoid(e.p(0,0,3.85),1.07,.99,1.349,bronze,'Copper',28,18)
    m.ellipsoid(e.p(0,-.55,3.42),.91,.60,.86,c,'Copper',19,11)
    for i in (-1,1):
        m.ellipsoid(e.p(i*.442,-.957,4.08),.365,.103,.123,bronze,'Copper')
        m.ellipsoid(e.p(i*.412,-.932,3.92),.194,.115,.094,'554539','Copper')
        m.ellipsoid(e.p(i*.218,-1.082,3.414),.314,.114,.183,'756959','Copper')
        for j in range(11):
            a=j*.231-.69
            m.ellipsoid(e.p(i*.982*cos(a),.127+.14*cos(9*j),4.09+sin(a)*1.077),
                        .364+.093*sin(8*j),.67,.274,tint(c,.95+.11*cos(4*j)),'Copper',12,6)
    e.rod(m,(0,-.893,4.19),(0,-1.27,3.61),.097,c,'Copper',12,r2=.198)
    m.ellipsoid(e.p(-.27,-.9,2.65),.674,.552,.579,bronze,'Copper')
    for i in range(4):m.ellipsoid(e.p(-.025,-1.36,3.112-i*.176),.664,.155,.151,c,'Copper')
    gl.mesh(m)
def build(g):
    gl=BinaryGLTF('Gardens and public art')
    hills(g,gl);memorials(g,gl);science_park(g,gl);pond_gardens(g,gl)
    gl.write(OUT/'gardens.glb')
if __name__=='__main__':build(ground())
