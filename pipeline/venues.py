"""Sports architecture for Hongshan. Free-spanning shells and public terraces."""
from modern import *

def amph_frame(z):
    return Frame(-413.087,-733.978,-.09773,z)

def vaulted(m,fr,half,deep,peak,sag,skin='cfcecb',steps=36,beads=52):
    """Ribbed sheet-metal vault spanning in local y, with closed side fascias."""
    def ht(y):return peak-sag*(y/deep)**2
    def normal(y):
        a=2*sag*y/(deep*deep)
        return unit(fr.vector(0,a,1.0))
    edges=np.linspace(-deep,deep,steps+1)
    for y,yy in zip(edges,edges[1:]):
        z=ht(y);zz=ht(yy)
        n=normal(y);nn=normal(yy)
        fr.quad(m,[(-half,y,z),(half,y,z),(half,yy,zz),(-half,yy,zz)],
                skin,'Zinc',uv=uvrect(0,-yy/5,2*half/7,-y/5),norm=[n,n,nn,nn])
        for sign in [-1,1]:
            x=sign*half
            points=[(x,y,z-1.26),(x,yy,zz-1.26),(x,yy,zz-.03),(x,y,z-.03)]
            fr.quad(m,points if sign>0 else points[::-1],'94999b',STEEL)
        # Inner surface of the vault around the extremities.
        fr.quad(m,[(-half,y,z-1.24),(-half,yy,zz-1.24),(half,yy,zz-1.24),(half,y,z-1.24)],'888783',DEF)
    for x in np.linspace(-half,half,beads+1):
        # Narrow upstands at each seam; shade darker on their inner face.
        for y,yy in zip(edges,edges[1:]):
            if abs(x)==half:
                fr.beam(m,(x,y,ht(y)+.061),(x,yy,ht(yy)+.061),.48,.27,'d8dbd7',STEEL,ends=False)
            else:
                fr.quad(m,[(x-.034,y,ht(y)-.01),(x+.034,y,ht(y)+.088),
                           (x+.034,yy,ht(yy)+.088),(x-.034,yy,ht(yy)-.01)],'b6b9b8',STEEL)
    for sign in [-1,1]:
        fr.box(m,0,sign*deep,ht(deep)-.56,half*2+.22,.48,1.41,'d8d8d3')
    return ht

def arena(m,b,f,g):
    fr=amph_frame(b.ground)
    base=b.ground
    pale='dfd4c8';silver='b6b8b9'
    podium=4.71
    # The side walls are circular arcs clipped by two straight glazed entrance
    # halls. A ring of closely spaced mullions follows the actual chord angles.
    outline=Point(-.3,0).buffer(44.7,quad_segs=36).intersection(box(-49,-35.6,49,35.6))
    shell=fr.to_world(outline)
    m.extrude(shell,base-1.4,base+podium,'af9c8e',capcol='bcb19e',base=False)
    panes(m,shell,base+podium-.2,base+18.3,'a1a9aa','3e5861',1.12,False,rng(2007))
    for e,l,n in exterior(shell,base,.6):
        for h in (8.05,11.2,14.62,16.9):
            e.box(m,0,-.074,h,l+.046,.28,.25,'99a3a1',STEEL,faces=(0,))
        if l<4:
            e.box(m,-l*.449,-.12,11.82,.16,.31,13.69,'9bacab',STEEL,faces=(0,1,3),base=False)
            e.box(m,0,-.16,17.15,l+.11,.88,2.84,'d1d0ca',STEEL,faces=(0,),base=False)
            e.box(m,0,-.29,18.9,l+.06,1.13,.31,'7e8584',STEEL,faces=(0,))
    # Recessed cupola underneath the main raised barrel. Each side is smoothly
    # cambered and carries both transverse and radial seams.
    def wing(x,y):return 24.76-6.04*(x*x+y*y)/2001.
    for sign in (-1,1):
        xx=np.linspace(24.9,44.91,24)
        for x0,x1 in zip(xx,xx[1:]):
            for i in range(28):
                a0,a1=i/14-1,(i+1)/14-1
                xy=[(sign*x0,a0*sqrt(2020-x0*x0)),(sign*x1,a0*sqrt(2020-x1*x1)),
                    (sign*x1,a1*sqrt(2020-x1*x1)),(sign*x0,a1*sqrt(2020-x0*x0))]
                if sign<0:xy.reverse()
                fr.quad(m,[(x,y,wing(x,y)) for x,y in xy],'bebfbe','Zinc',
                    uv=[(x/5,-y/5) for x,y in xy],norm=[unit(fr.vector(x*.006,y*.006,1)) for x,y in xy])
        for y in np.arange(-34,34.1,1.8):
            xmax=sqrt(2005-y*y)
            if xmax<26:continue
            arc=np.linspace(25.7,xmax,6)
            for x0,x1 in zip(arc,arc[1:]):
                fr.beam(m,(sign*x0,y,wing(x0,y)+.054),(sign*x1,y,wing(x1,y)+.054),.061,.075,'aab1b0',STEEL,ends=False)
        # Keystone-shaped glass doors at north and south.
        q=fr.child(-.48,sign*35.81,0,pi if sign>0 else 0)
        panel_grid(m,q.child(0,-.16,podium),51.84,13.34,29,3,.11,.41,'969d9b','324955',.13,True)
        for x in np.linspace(-21.17,21.17,6):
            door(m,q.child(x,-.45,podium+.04),5.5,3.56,'344a52','969e9c',4,True)
        # Seven tapered piers lean beyond the curtain wall.
        for x in np.linspace(-25.32,25.32,7):
            lo=(x,-9.69,podium-.16);hi=(x,-6.72,14.05)
            q.beam(m,lo,hi,1.71,2.25,pale)
            for i in range(1,6):
                y=-10.88+2.97*i/6
                q.box(m,x,y,4.61+9.52*i/6,1.72,.19,.07,'aba196',STEEL)
        q.box(m,0,-6.92,13.51,54.61,3.86,1.82,'d0c3b9')
        q.box(m,0,-7.38,14.19,55.14,3.37,.37,'dfdcd5')
        for u in np.linspace(-25.,25.,18):q.plane(m,u,-8.89,13.58,.059,1.63,'8b8782')
    # Structural steel shell, 30 m nominal ridge.
    crest=vaulted(m,fr,27.06,44.48,29.66,14.83,'c8cbca',46,72)
    for x in (-26.93,26.93):
        for y in np.linspace(-39.,37.,36):
            h=max(0,crest(y+2)-20.2)
            if h<=0:continue
            band=[(x,y,20.+max(.0,2.55-(y/25)**2)),(x,y+2.21,20.+max(.0,2.55-((y+2.21)/25)**2)),(x,y+2.21,crest(y+2.21)-.35),(x,y,crest(y)-.35)]
            fr.quad(m,band if x>0 else band[::-1],'adadab',STEEL)
    for sy in [-1,1]:
        for x in (-12.32,-4.11,4.11,12.32):
            # Clerestory faces overlap the roof slope at the uphill side.
            q=fr.child(x,sy*18.72,0,pi if sy>0 else 0)
            for y,depth,w in [(-.7,10.38,6.42),(-13.92,4.37,6.73)]:
                ceiling=crest(18.72-y-depth/2)+.13
                bottom=crest(18.72-y+depth/2)-.075
                q.box(m,0,y,(ceiling+bottom)*.5,w,depth,ceiling-bottom,'929997',STEEL)
                panel_grid(m,q.child(0,y-depth/2-.026,bottom+.13),w-.02,ceiling-bottom,4,1,.126,.28,'848986','465359',.17)
                q.box(m,0,y,ceiling+.09,w+.57,depth+.66,.29,'a4a7a8',STEEL)
                for xx in np.linspace(-2.77,2.77,7):
                    q.box(m,xx,y,ceiling+.26,.09,depth+.66,.077,'7d8182',STEEL,faces=(1,3),base=False)
    front=fr.child(-.43,-44.67)
    lettering(m,front,'华中科技大学光谷体育馆',0,-.23,16.26,32.58,2.31,'9f201e',.147,'kai',.29)
    for x in np.linspace(-15.86,15.86,10):
        front.beam(m,(x,-.13,14.58),(x,-.13,16.91),.11,.11,'79332f')
        front.beam(m,(x,1.92,15.73),(x,-.13,16.39),.102,.1,'9a9184')

def arenabase(m,b,f,g):
    z=b.ground;fr=amph_frame(z);p=fr.to_local(f.g)
    sand='bcad9b';rim='d5cbb8'
    # Broad exterior stairs are cut through the platform instead of being drawn
    # as white bars on top of a solid podium.
    shape=p.difference(box(-24.,-89.,23.,-69.1)).difference(box(-17.,66.,16.5,85.))
    v=fr.to_world(shape)
    m.extrude(v,z-2.29,z+4.5,'b4a393',base=False)
    m.extrude(offset(v,.11),z+4.33,z+4.68,'b0a291',DEF,'c4b7a5','Paving',ang=fr.a,scale=5.1)
    # Square stone tile pattern, with dark contrast inlay at the joints.
    for j in range(-16,16):
        for start,end in [((-92,j*4.65),(86,j*4.65)),((j*4.65,-92),(j*4.65,94))]:
            for part in lines(shape.intersection(LineString([start,end]))):
                a,b1=part.coords[0],part.coords[-1]
                if part.length>.15:fr.beam(m,(*a,4.685),(*b1,4.685),.079,.028,'a59585',ends=False)
        for k in range(-16,16):
            if shape.contains(Point(k*4.65,j*4.65)):fr.box(m,k*4.65,j*4.65,4.706,.69,.69,.036,'8a7464',faces=(),base=False)
    for q,l,n in exterior(v,z,6.55):
        # Leave openings to the approaches clear.
        x0,y0=fr.inv(q.x,q.y)
        if abs(y0)>64.5 and abs(x0)<23 or abs(x0)<46 and abs(y0)<47:continue
        q.box(m,0,-.11,5.07,l,.35,.81,rim)
        q.box(m,0,-.11,5.57,l,.44,.22,'d1c6b2')
        if l>12:
            for x in np.linspace(-l/2+2.72,l/2-2.72,round(l/5)):
                q.box(m,x,-.029,2.73,3.75,.24,1.74,'53585a',GLASS,base=False)
                for dx in (-.61,.61):q.plane(m,x+dx,-.172,2.69,.109,1.91,'a5a39c')
    # Rectangular lightwell, open to the forecourt below.
    for y in [-66.26,-50.4]:fr.box(m,-.92,y,5.19,15.43,.52,1.16,rim)
    for x in [-8.54,6.62]:fr.box(m,x,-58.29,5.19,.57,15.75,1.16,rim)
    stair(m,fr,-.36,-69.04,.36,44.3,4.33,27,.592,sand,True,1.5)
    stair(m,fr.child(a=pi),.14,-65.92,0,31.24,4.68,30,.424,sand,True,1.)
    for sign in [-1,1]:
        fr.beam(m,(22.59*sign,-69.2,5.08),(22.59*sign,-85,.73),.67,.84,rim)
        fr.beam(m,(16.24*sign,65.7,5.07),(16.24*sign,78.9,.32),.65,.83,rim)
    # The east side training volume has a second shallow barrel vault.
    a=fr.child(59.9,24.9,0,pi*.5)
    a.box(m,0,1.19,7.53,44.88,27.77,7.04,'b3afa3')
    h=vaulted(m,a,22.62,14.46,15.,3.39,'c2c2bf',18,48)
    for sign in (-1,1):
        for y in np.arange(-14,14,.75):
            x=sign*22.59
            a.quad(m,[(x,y,10.),(x,y+.78,10.),(x,y+.78,h(y+.78)-.24),(x,y,h(y)-.24)],'acadab',STEEL)
    for x in (-10.81,0,10.81):
        for y in np.arange(-9,9,1.):
            a.quad(m,[(x-.89,y,h(y)+.05),(x+.89,y,h(y)+.05),(x+.89,y+1,h(y+1)+.05),(x-.89,y+1,h(y+1)+.05)],'697a80',GLASS)
    for x,y in [(54,-41),(55,-34),(55,-27),(55,-20),(47,-41),(39,-41),(31,-42),(53,-9),(65,-10)]:
        fr.box(m,x,y,5.13,3.33,3.34,.93,'988573')
        m.ellipsoid(fr.p(x,y,6.12),1.64,1.59,1.34,'53652e','Foliage',12,6)

def pool(m,b,f,g):
    # University opening report gives a 24 m height. Nine adjacent east-west
    # folds are visible in the end elevation and the overhead photographs.
    z=b.ground;fr=Frame(-678.928,-718.902,-.114,z)
    light='e4e2dc';gray='c2c4c1';black='364750'
    fr.box(m,-.55,0,2.99,57.4,71.81,9.0,'959692',base=False)
    fr.box(m,0,0,11.12,60.5,71.57,12.17,'b7bab5')
    # Smooth folded shells, with lenticular rooflights filling each valley.
    half=32.47
    def cap(x):return 23.61+.34*(1-(x/half)**2)
    def valley(x):return 17.81+.32*(1-(x/half)**2)
    def fold(x,t):
        a=min(1,abs(t))
        return cap(x)-(cap(x)-valley(x))*(.5-.5*cos(pi*a))**.629
    def piece(x,t,y):return x,y+t*4,fold(x,t)
    for j in range(9):
        y=-32+j*8
        xs=np.linspace(-half,half,25)
        for x,u in zip(xs,xs[1:]):
            for t in np.arange(-1.,.999,1/8):
                ns=[unit(fr.vector(.015, -(fold(x,s+.001)-fold(x,s-.001))/.008,1)) for s in [t,t,t+.125,t+.125]]
                fr.quad(m,[piece(x,t,y),piece(u,t,y),piece(u,t+.125,y),piece(x,t+.125,y)],
                    light,'Zinc',uv=uvrect(x/5,-(t+.125)*1.54,u/5,-t*1.54),norm=ns)
        for x in np.linspace(-half,half,18):
            for s in np.arange(-1.,.999,.125):
                fr.beam(m,(x,y+s*4,fold(x,s)+.022),(x,y+(s+.125)*4,fold(x,s+.125)+.022),.048,.054,'c9cdc9',STEEL,ends=False)
        for side in [-1,1]:
            x=side*(half-.52)
            # Upper screen follows each wave; the same members form uprights at
            # the two courts behind the orange-bronze slatted panels.
            for i in range(16):
                t=i/8-1
                u=t+.125
                pts=[(x,y+t*4,16.64),(x,y+u*4,16.64),piece(x,u,y),piece(x,t,y)]
                fr.quad(m,pts if side>0 else pts[::-1],black,GLASS)
                fr.beam(m,piece(side*half,t,y),piece(side*half,u,y),.57,.52,light,ends=False)
            for h in np.arange(17.13,23.21,.39):
                t=np.interp(h,[fold(x,t) for t in np.linspace(1,0,20)],np.linspace(1,0,20))
                fr.box(m,side*(half-.24),y,h,.155,7.45*t,.116,'88918e',STEEL,base=False)
            for sy in [-1,1]:
                fr.beam(m,(side*32.2,y+sy*3.22,-.33),(side*32.2,y+sy*4.,17.76),.53,.63,light)
                fr.beam(m,(side*32.2,y+sy*3.22,-.23),(side*32.2,y-sy*4.,17.74),.62,.48,'d5d6d2')
            fr.box(m,side*30.95,y,13.03,1.78,7.91,7.17,'c69b80')
            for h in np.arange(9.49,16.83,.31):
                fr.box(m,side*31.88,y,h,.149,7.72,.11,'a47b67',STEEL,base=False)
        if j<8:
            # The vault alternates with diamond-shaped skylights. One continuous
            # glazing strip has transverse caps at the roof panel spacing.
            yy=y+4.
            for x,u in zip(xs[2:-3],xs[3:-2]):
                w1=max(.034,1.68*(1-(x/27.28)**2))
                w2=max(.034,1.68*(1-(u/27.28)**2))
                z1=fold(x,1-w1*.25)+.14;z2=fold(u,1-w2*.25)+.14
                for side in [-1,1]:
                    pts=[(x,yy,z1+.45),(u,yy,z2+.45),(u,yy+side*w2,z2),(x,yy+side*w1,z1)]
                    fr.quad(m,pts if side>0 else pts[::-1],'75939c',GLASS)
                    fr.beam(m,pts[0],pts[3],.107,.135,'9da7a8',STEEL,ends=False)
                    fr.beam(m,pts[2],pts[3],.27,.24,'d0d3d0',STEEL,ends=False)
    for side in [-1,1]:
        q=fr.child(side*28.3,0,0,side*pi/2)
        panel_grid(m,q.child(0,-.82,.18),71.72,8.94,39,2,.12,.34,'878f8d','344b55',.29)
        q.box(m,0,-2.65,8.55,71.85,5.01,.86,gray)
        for x in (-20.,-12.,-4.,4.,12.,20.):
            door(m,q.child(x,-1.19,.08),5.7,3.45,'344752','b1b3af',4)
    # The south elevation curls inward below the wave crest; show a field of
    # round apertures, cast tree braces, and a red sign to Luoyu Road.
    for side in (-1,1):
        q=fr.child(0,side*36.15,0,0 if side<0 else pi)
        panel_grid(m,q.child(y=-.18),64.83,9.38,22,2,.42,.52,'c6c5c1','3e5760',.33)
        q.box(m,0,-.15,13.03,65.11,.68,10.05,light)
        for x in np.linspace(-31.,31.,10):
            q.beam(m,(x,-.63,0),(x+2.91,-.89,9.55),.68,.78,gray)
            q.beam(m,(x,-.63,0),(x-2.95,-.89,9.55),.68,.78,gray)
        for y in np.linspace(9.4,16.6,5):q.plane(m,0,-.507,y,64.89,.061,'c5c5bd')
        for x in np.linspace(-31,31,23):q.plane(m,x,-.516,13.58,.055,8.79,'c7c9c6')
        if side<0:
            for j in range(13):
                for k in range(5):
                    h=12.74+1.04*k+.24*sin(j*.7)
                    r=.139+.39*max(0,cos((j-4.2)*.18))*(.81+.19*cos(k))
                    q.rod(m,(-29.8+j*2.23+(k%2)*.94,-.5,h),(-29.8+j*2.23+(k%2)*.94,-.62,h),r,'53656b',GLASS,12)
            lettering(m,q,'游泳馆',20.38,-.631,13.95,9.65,2.27,'982d25',.22,'kai',.59)
    # North service wing and eastern entry plinth. The public stair has two
    # diverging material fields separated by a ribbon of mirror-finish panels.
    service=fr.child(.45,40.47,0)
    service.box(m,0,0,3.17,62.5,9.21,8.48,'b6b1a3',base=False)
    panel_grid(m,service.child(0,4.68,.17,pi),62.41,6.68,19,2,.35,.94,'c0bdb7','3b5053',.29)
    service.box(m,0,0,7.53,62.9,9.59,.31,'aeaba4',ROOF,meters=5.)
    foyer=fr.child(32.7,.57,0,pi/2)
    foyer.box(m,5.,-13.05,-1.89,84.82,32.3,3.83,'bcb7ac',base=False,topcol='b3b4b2')
    m.flat(foyer.rect(5.,-13.,84.75,32.24),z+.064,'c7c6bf','Paving',scale=4.39,angle=fr.a)
    foyer.box(m,29.53,-6.37,3.21,20.6,12.82,6.32,'9e9d94')
    foyer.box(m,29.53,-6.37,6.74,21.78,13.72,.89,'aaa99e')
    panel_grid(m,foyer.child(29.52,-12.96,.17),17.22,4.85,11,1,.11,.51,'b6b5ab','56605f',.22)
    for x in (24.13,29.52,34.91):door(m,foyer.child(x,-13.14,.12),4.97,3.31,'384949','b4b8b7')
    foyer.box(m,0,-.67,4.29,43.,5.73,8.31,'a3a7a5')
    stair(m,foyer,0,-3.26,.075,40.,8.41,50,.337,'b78f74',True,.64)
    for i in range(51):
        y=-3.12-i*.337
        h=8.63-i*.168
        x=-18.67+35.91*(50-i)/50
        foyer.box(m,x,y,h,1.28+3.42*sin(i*pi/50),.36,.35,'a7b3b6',STEEL,base=False)
    for i in range(3):
        # Reflective leaves and drops in front of the stair.
        e=foyer.child(9.1+i*3.16,-22.4+sin(i)*1.51,.22,.85+i*.61)
        for side in [-1,1]:
            for u,v in zip(np.linspace(-1,1,10),np.linspace(-1,1,10)[1:]):
                pts=[(u*2.51,0,.35+u*u*.58),(v*2.51,0,.35+v*v*.58),(v*2.51,side*(1-v*v),.11+v*v*.82),(u*2.51,side*(1-u*u),.11+u*u*.82)]
                e.quad(m,pts if side>0 else pts[::-1],'d7e2e4',STEEL)
        m.ellipsoid(e.p(1.26,-1.46,.08),.31,.34,.23,'c4d4d8',STEEL)

def eastgym(m,b,f,g):
    z=b.ground
    base=f.g
    p=g.c.s[103488139].g
    fr=Frame(1169.05,-169.28,.664,z)
    # Low narrow access arm along the valley, diamond sports hall above it.
    m.extrude(base,z-2.32,z+.63,'acaa9c',DEF,capmat='Paving',capcol='c6bca9',base=False)
    m.extrude(p,z-.37,z+16.15,'c4baa4','StoneGrain',scale=7.)
    flatroof(m,p,z+16.15,'a8a69c','ccbfa9',detail=1,parapet=.89)
    for q,l,n in exterior(p,z,15.):
        panel_grid(m,q.child(0,-.11,.65),l-.58,8.62,12,2,.34,.75,'cdc8b5','657277',.31,True)
        q.box(m,0,-.95,12.42,l+1.15,2.39,7.89,'d1c8b6','StoneGrain',meters=5.52)
        for side in [-1,1]:
            x=side*l*.29
            q.box(m,x,-1.07,8.59,3.32,3.67,17.33,'c0b399')
            q.beam(m,(side*l*.45,-.73,8.11),(side*l*.45,-2.67,10.72),5.11,.68,'c9c2af')
        for j in range(5):q.plane(m,0,-2.159,9.51+j*1.44,l,.062,'aba591')
        if n[1]<-.49:
            lettering(m,q,'韵苑体育馆',0,-2.288,13.35,14.11,2.46,'735731',.097,'kai',.22)
    for q,l,n in exterior(p,z,18.):
        if n[1]>-.27:continue
        q.box(m,0,-3.67,5.13,l+2.,7.82,.71,'bbaea0')
        for xx in np.linspace(-l/2,l/2,9):q.box(m,xx,-6.65,2.47,.46,.46,5.08,'c2b596')
        stair(m,q,-7.,-7.24,.34,6.81,5.21,32,.33,'b1a791',True,1.36)
        door(m,q.child(0,-.47,5.49),7.4,3.17)
    for i in (-1,0,1):fr.box(m,i*10.31,0,16.39,4.58,35.89,.41,'919b9c',STEEL)

def bleachers(m,b,f,g):
    q=Frame(784.91,-191.91,-.0954+pi/2,b.ground)
    q.box(m,0,.47,.51,91.56,4.46,1.44,'b8ad98')
    for j in range(7):
        h=1.31+j*.434
        q.box(m,0,-2.43+j*.76,.5*h,91.62,.78,h,'c1b3a1',base=False,faces=(0,1,3))
        for i in range(8):
            q.box(m,(i-3.5)*11.43,-2.57+j*.76,h+.16,10.43,.55,.34,'547581' if j%3 else '91a6ac',base=False)
    for x in np.linspace(-44.21,44.21,10):
        q.box(m,x,2.29,4.19,.34,.46,8.27,'a9a399')
        q.beam(m,(x,2.39,5.94),(x,-1.55,8.39),.26,.36,'acadb0',STEEL)
        q.beam(m,(x,2.8,8.17),(x,-4.26,8.84),.28,.39,'b1b0ac',STEEL)
    q.quad(m,[(-46.8,-4.5,9.18),(46.8,-4.5,9.18),(46.8,3.21,8.38),(-46.8,3.21,8.38)],'d4d4c7','Zinc',uv=uvrect(0,0,19,1.62))
    q.box(m,0,-4.47,9.,93.61,.25,.47,'ded9c5')
    q.box(m,0,2.92,4.25,91.6,.19,.84,'acb6b1')
