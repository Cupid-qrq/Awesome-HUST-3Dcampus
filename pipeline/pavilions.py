"""Lake and garden pavilions, including their elevated approach walks."""
from west import *
from shapely.affinity import translate,scale

def zigzag(m,ls,z,width,white=True,walk='c3b9a8',step=4.45):
    """Walk and railings, offset in plan so that both rails meet at the turns."""
    outline=ls.buffer(width*.5,cap_style=2,join_style=2,mitre_limit=1.6)
    wallcol='ad9b83' if white else '817968'
    m.extrude(outline,z-.33,z,wallcol,DEF,walk,'Paving',scale=2.87)
    if white:
        m.extrude(ls.buffer(width*.29,cap_style=2,join_style=2),z-.52,z-.295,'877661')
    for side in [-1,1]:
        col='e4e4de' if white else '8e9490'
        rail=ls.offset_curve(side*(width*.5-.134),join_style=2,mitre_limit=1.6)
        for p in lines(rail):
            for a,b in zip(p.coords,p.coords[1:]):
                l=math.dist(a,b)
                if l<.16:continue
                count=max(1,round(l/step));span=l/count
                e=Frame(*a,atan2(b[1]-a[1],b[0]-a[0]),z)
                if white:
                    e.box(m,l/2,0,.507,l+.038,.182,.145,col)
                    e.box(m,l/2,0,.087,l+.034,.205,.154,'d3d1c5')
                    for j in range(count+1):
                        x=j*span
                        e.box(m,x,0,.37,.156,.159,.67,'deddd6')
                        m.ellipsoid(e.p(x,0,.743),.126,.126,.132,col,DEF,8,5)
                        if j==count or span<1.62:continue
                        for k in [-1,1]:
                            xx=x+span*.5+k*.161
                            for k1 in [-1,1]:
                                for k2 in [-1,1]:
                                    e.beam(m,(xx+.36*k1,0,.294),(xx,0,.294+.157*k2),.048,.049,'838884')
                else:
                    e.box(m,l/2,0,.99,l,.116,.103,col,STEEL)
                    e.box(m,l/2,0,.205,l,.092,.081,col,STEEL)
                    for x in np.linspace(0,l,2*count+1):e.box(m,x,0,.51,.126,.12,1.02,'b9b9ad')
                    for x in np.linspace(0,l,round(l/.19)+1):e.box(m,x,0,.58,.024,.031,.81,'646b6b',STEEL,base=False,faces=(0,2))
                for j in range(count):
                    e.box(m,j*span,-side*.31,-1.31,.33,.38,2.49,wallcol)
    return outline

def courtyard_roof(m,fr,radius=6.18,style='glaze',height=4.43,count=6,rich=True):
    """Swept eaves with independent barrel tiles and a raised ridge over each hip."""
    red='ab3020' if style=='glaze' else '5f4338'
    cap='ce652c' if style=='glaze' else '566568'
    under='ce8b34' if style=='glaze' else '826342'
    accent='e08c36' if style=='glaze' else '859190'
    S=radius/6.18
    n=21 if rich else 11
    rsteps=10 if rich else 6
    V=np.linspace(-1,1,n+1)
    U=np.linspace(.032,1,rsteps+1)
    def p(t,u,dz=0):
        # The upper slope is steeper, with a point of inflection at each hip.
        x=t*u*radius*sin(pi/count)*(1+.057*u**8*abs(t)**2)
        y=-u*radius*cos(pi/count)*(1+.057*u**8*abs(t)**2)
        z=height+S*(2.31*max(0,1-u)**1.61+.108*(1-u)+.91*(abs(t)**3.5)*(u**5)+.068*cos(5.8*u)*(1-u))
        return (x,y,z+dz*S)
    R=rng(1956)
    for k in range(count):
        e=fr.child(a=TWO_PI*k/count)
        for i in range(n):
            t0=V[i];t1=V[i+1]
            for u,v in zip(U,U[1:]):
                tile=[p(t0,v),p(t1,v),p(t1,u),p(t0,u)]
                e.quad(m,tile,tint(cap,R.uniform(.934,1.102)),DEF)
                e.quad(m,[p(t0,u,-.164),p(t1,u,-.164),p(t1,v,-.164),p(t0,v,-.164)],under)
                if rich:
                    e.beam(m,p(t0,v,.041),p(t0,u,.041),.119*S*(v**.47),.092*S,accent,ends=False)
                    e.beam(m,p(t0,v,-.191),p(t0,u,-.191),.126*S*(v**.51),.12*S,under,ends=False)
                    if v>.25:e.beam(m,p(t0,v,.011),p(t1,v,.011),.037,.034,tint(cap,.80),ends=False)
            e.quad(m,[p(t0,1,-.232),p(t1,1,-.232),p(t1,1,.027),p(t0,1,.027)],red)
            if rich:
                e.rod(m,p(t0,.97,.008),p(t0,1.015,.025),.08*S,accent,DEF,n=7)
                m.ellipsoid(e.p(*p(.5*(t0+t1),.99,-.184)),.078*S,.093*S,.074*S,under,DEF,6,4)
        hip=[e.p(*p(-1,u,.095)) for u in U]
        tip=hip[-1]
        d=e.vector(-sin(pi/count),-cos(pi/count),0)
        hip.extend([add(shifted(tip,d,.13*S),(0,0,.28*S)),add(shifted(tip,d,.188*S),(0,0,.54*S))])
        m.pipe(hip,.105*S,tint(cap,1.02),DEF,8)
        m.path([(x,y,z-.13*S) for x,y,z in hip],.19*S,.162*S,red,DEF)
        m.ellipsoid(hip[-1],.065*S,.078*S,.093*S,accent,DEF,n=8,rows=4)
    h=height+2.33*S
    fr.rod(m,(0,0,h-.26*S),(0,0,h+.11*S),.38*S,cap,DEF,24,r2=.22*S)
    for i,(offseth,r,v) in enumerate([(.19,.247,.17),(.49,.204,.172),(.775,.153,.173)]):
        m.ellipsoid(fr.p(0,0,h+offseth*S),r*S,r*S,v*S,tint(accent,.935),STEEL,n=16,rows=8)
    fr.rod(m,(0,0,h+.71*S),(0,0,h+1.049*S),.143*S,accent,STEEL,16,r2=.063*S)
    fr.rod(m,(0,0,h+1.04*S),(0,0,h+1.224*S),.071*S,accent,STEEL,16,r2=.131*S)

def pagoda(m,b,f,g):
    fr=Frame(-486.661,-491.767,.042,b.ground+.31)
    z=fr.z
    R=5.98
    polygon=fr.to_world(Polygon([(R*sin((k+.5)*pi/3),-R*cos((k+.5)*pi/3)) for k in range(6)]))
    m.extrude(polygon,z-.34,z,'aa9f8a',DEF,'d6cdbc','Paving',scale=3.7)
    m.extrude(polygon.buffer(-1.12),z-.54,z-.32,'938369')
    m.extrude(polygon.difference(polygon.buffer(-.23,join_style=2)),z-.36,z+.046,'d2cebc',DEF,base=False)
    vermilion='ae2b22'
    for i in range(6):
        e=fr.child(a=i*pi/3)
        xx=1.829;yy=-3.17
        for x in [xx]:
            e.box(m,x*1.244,yy*1.244,-1.49,.468,.437,2.56,'938876')
            e.rod(m,(x,yy,0),(x,yy,4.57),.208,vermilion,DEF,n=16)
            e.rod(m,(x,yy,.01),(x,yy,.31),.25,'ad3225',DEF,n=16,r2=.225)
            e.rod(m,(x,yy,4.24),(x,yy,4.53),.294,vermilion,DEF,n=16,r2=.38)
            e.beam(m,(x,yy,4.39),(2.73,-4.81,4.51),.24,.23,'b54d23')
        for h in [3.36,4.14]:
            e.box(m,0,yy,h,3.65,.247,.292,'98291f')
        e.box(m,0,yy,3.78,3.62,.091,.55,'1f6d37')
        if i in (0,3):
            e.box(m,0,yy-.168,3.703,2.63,.135,.787,'241f1a')
            for h in (3.311,4.095):e.box(m,0,yy-.247,h,2.609,.064,.036,'856034',STEEL)
            lettering(m,e,'亭晚醉',0,yy-.253,3.701,1.89,.552,'d3b663',.029,'kai',.227)
            for x in [-1.098,1.115]:lettering(m,e,'喻园',x,yy-.253,3.70,.101,.333,'cbb26c',.025,'kai',.1,True,solid=False)
        if i not in (0,3):
            # Slender slatted red benches lean outwards over the edge.
            for k in range(5):e.box(m,0,yy-.176+.089*k,.431,3.39,.079,.092,'a0392e')
            for x in np.linspace(-1.45,1.45,5):
                e.box(m,x,yy,.208,.093,.235,.417,'922b1e')
            for x in np.linspace(-1.57,1.57,23):
                e.rod(m,(x,yy-.173,.432),(x*1.079,yy-.471,1.033),.023,'92251f',STEEL,6)
            e.rod(m,(-1.85,yy-.47,1.036),(1.85,yy-.47,1.036),.058,'9a3020',STEEL,8)
    courtyard_roof(m,fr)
    path=g.c.s[103495762].g
    pts=[fr.xy(0,-4.94),*path.coords]
    a=zigzag(m,LineString(pts).simplify(.57),z,2.5)
    q=Frame(*pts[-1],.037+pi,z)
    stair(m,q,0,0,-.51,2.54,.51,4,.37,'bbaa94',False,.35)

def waterside(m,b,f,g):
    yuan=f.id=='w1030022058'
    z=b.ground
    path=g.c.s[1030022057 if yuan else 838111741].g
    a=.578 if yuan else -.016
    fr=Frame(*f.p,a,z)
    p=f.g.buffer(.214,join_style=2)
    m.extrude(p,z-.39,z,'958d7a',DEF,'ccc4ad','Paving',scale=2.17)
    if yuan:
        # The shelter at Yuan Lake has a flat pale umbrella, thin columns, and a
        # free-standing pierced screen. A winding walk leads back to the bank.
        e=fr.child(.22,1.08)
        e.box(m,0,0,3.877,7.88,6.69,.341,'dbdcd3',topcol='a2a092')
        for x in (-3.08,0,3.08):
            for y in (-2.66,2.66):
                if x==0 and y<0:continue
                e.box(m,x,y,1.88,.298,.32,3.78,'d3d1c5')
                e.box(m,x,y,3.563,.67,.71,.31,'b6b5ac')
        for x in [-2.69,2.69]:
            e.box(m,x,0,.51,.68,4.7,.147,'aa9882')
            for y in [-1.78,1.78]:e.box(m,x,y,.24,.34,.27,.49,'b0a591')
        opening=Point(0,2.19).buffer(.771,quad_segs=12)
        wall=box(-1.5,.07,1.5,3.751).difference(opening)
        for shift in [-.096,.096]:
            for poly in polygons(wall):
                arr,tri=triangulate(poly)
                m.raw([e.p(.096+shift,x,y) for x,y in arr],e.vector(1 if shift>0 else -1,0,0),(0,0),'d2d0c7',tri if shift>0 else tri[:,::-1])
        for qa,qb in zip(opening.exterior.coords, list(opening.exterior.coords)[1:]):
            e.quad(m,[(0,*qa),(.192,*qa),(.192,*qb),(0,*qb)],'b1ac9c')
        for x in np.linspace(-4.4,3.3,5):e.box(m,x,-3,-1.07,.35,.38,1.97,'7c796d')
    else:
        e=fr
        for i in range(4):
            q=e.child(a=i*pi/2)
            q.rod(m,(2.25,-2.25,0),(2.25,-2.25,3.53),.183,'ae4334',DEF,n=10)
            q.box(m,0,-2.25,3.21,4.58,.32,.32,'9b3922')
            q.box(m,2.25,-2.25,-1.27,.392,.393,2.09,'8f8879')
        courtyard_roof(m,e,4.28,'slate',3.57,4,False)
    for a0,b0,l,u,n in sides(p):
        if l<1.5 or LineString([a0,b0]).distance(path)<1.3:continue
        q=Frame(*a0,atan2(u[1],u[0]),z)
        q.box(m,l/2,.14,.94,l,.12,.136,'a9aa9f',STEEL)
        q.box(m,l/2,.14,.23,l,.08,.09,'8d948c',STEEL)
        for x in np.linspace(0,l,round(l/.197)):
            q.box(m,x,.14,.481,.049,.049,.89,'606b68',STEEL,faces=(0,2),base=False)
        q.box(m,0,.14,.51,.184,.184,1.023,'a8aca3')
        q.box(m,0,.14,-1.14,.38,.38,2.28,'8f8c7f')
    zigzag(m,path,z,2.14,False)
    a0,b0=path.coords[-2:]
    q=Frame(*b0,atan2(b0[1]-a0[1],b0[0]-a0[0])+pi/2,z)
    dz=max(.11,z-g.z(*b0))
    stair(m,q,0,.12,-dz,2.21,dz,max(2,round(dz/.15)),.31,'bab5a6',False,.35)
