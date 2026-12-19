"""Individual research buildings. Volumes are specified in the metric site frame.
Horizontal sun-breaks, perforated end screens and roof plant are separate geometry.
"""
from west import *
from shapely.affinity import translate

def offset(p,m):
    return p.buffer(m,join_style=2,mitre_limit=1.58).simplify(.036)

def exterior(p,z=0,minlength=.4):
    for a,b,l,u,n in sides(p):
        if l<minlength:continue
        yield Frame(.5*(a[0]+b[0]),.5*(a[1]+b[1]),atan2(u[1],u[0]),z), l, n

def panes(m,p,z0,z1,band='babfc1',glass='405d67',pitch=1.56,full=True,refl=None):
    for fr,l,n in exterior(p,z0,.04):
        h=z1-z0
        color=glass if refl is None else refl.choice([glass,glass,'5d767c','435960'])
        fr.plane(m,0,0,h*.5,l,h,color,GLASS)
        if l<.81:continue
        nx=max(1,round(l/pitch))
        for j in range(nx):
            dx=l/nx;x=-l*.5+j*dx
            fr.plane(m,x+.015,-.021,h*.5,.066,h,'8c9a98',STEEL)
            if refl and refl.random()<.155:
                fr.plane(m,x+dx*.5,-.025,h*.51,dx-.11,h*.77,refl.choice(['708183','567580','8c9b9c','465457']),GLASS)
        fr.plane(m,0,-.045,h*.756,l,.077,'a1acad',STEEL)
        if full:
            fr.box(m,0,-.135,h*.21,l+.02,.31,.122,band,STEEL,faces=(0,))
            fr.plane(m,0,-.018,h*.108,l,h*.18,'606e70',STEEL)

def layers(m,parts,z,story,white='dddcd4',glass='405861',roof='939892',cant=.42,under=1.2,
           band=.84,seednum=10,detail=2):
    """A list of horizontal sections, from lowest to uppermost storey."""
    R=rng(seednum)
    base=parts[0]
    m.extrude(offset(base,.02),z-under,z+.54,'777774',base=False)
    for i,p in enumerate(parts):
        low=z+i*story;high=low+story
        if p.is_empty:continue
        cornice=offset(p,cant)
        panes(m,p,low+.24 if i==0 else low-.015,high-.39,white,glass,1.62 if detail>1 else 2.1,detail>0,R if detail>1 else None)
        # Soffit, slab and exposed terraces; setbacks follow recorded levels.
        prior=base if i==0 else parts[i-1]
        if i>0:
            overhang=offset(p,.05).difference(prior)
            if not overhang.is_empty:
                m.flat(overhang,low-.044,white,down=True)
                m.walls(overhang,low-.044,low+.28,white)
        m.extrude(cornice,high-band,high,white,DEF,roof,ROOF)
        if detail>1:
            for fr,w,n in exterior(p,high,1.1):
                fr.box(m,0,-.47,-band-.177,w+.04,1.06,.09,'a0a6a6',STEEL,faces=(0,))
        nxt=parts[i+1] if i<len(parts)-1 else Polygon()
        terrace=cornice.difference(offset(nxt,.06))
        if terrace.area<12:continue
        strip=terrace.intersection(cornice.difference(offset(cornice,-.22)))
        m.extrude(strip,high-.012,high+(.99 if i==len(parts)-1 else .62),white,DEF,base=False)
        if i==len(parts)-1:
            plant_roof(m,p,high+.03,'modern',R,1)
        else:
            if terrace.area>300:
                plant_roof(m,terrace,high+.03,'modern',R,0)
            for fr,l,n in exterior(strip,high,4.2):
                fr.box(m,0,0,.99,l,.06,.077,'9aabae',STEEL,faces=(0,2,3),base=False)
                for x in np.linspace(-l/2,l/2,max(2,int(l/3.1))):
                    fr.plane(m,x,-.028,.81,.053,.39,'b4bab6',STEEL)

def cs(m,b,f,g):
    s=g.c.s;z=b.ground;lvl=4.35;w='e8e8e2';slate='485762'
    parts=[s[1484330000+i] for i in range(3088,3113)]
    footprints=[]
    for i in range(8):
        p=unary_union([i0.g for i0 in parts if int(i0.get('building:levels'))>i])
        p=offset(p,0).simplify(.12)
        # A pair of shaded entry courts at the ends of the V.
        if i<2:
            cut=Frame(777.37,-547.91,-.357).rect(23,1,37,12).union(Frame(662.03,-539.30,.369).rect(9,0,26,9))
            p=p.difference(cut)
        footprints.append(p)
    layers(m,footprints,z,lvl,w,'415465','acb0a9',.58,1.8,1.13,1025)
    bridge=s[1484333087].g
    m.extrude(bridge,z+8.34,z+8.88,'c7c9c1')
    panes(m,bridge,z+8.86,z+12.55,'dbdbd4','3f5361',1.46)
    m.extrude(offset(bridge,.19),z+12.42,z+13.1,'d8d8d2',capmat=ROOF,capcol='9ea49f')
    # Exposed columns below the cantilevers and the long bilingual inscription.
    for i,(xx,yy,angle,u,span) in enumerate([(662.03,-539.30,.369,9,26),(777.37,-547.91,-.357,23,37)]):
        fr=Frame(xx,yy,angle,z)
        for x in [u-span/2+2.4,u+span/2-2.4]:
            for dx in [-.68,.68]:
                fr.box(m,x+dx,1.57,4.19,.84,1.68,9.,'d0cabb','StoneGrain',meters=2.8)
        entry=fr.child(u,4.35 if i==0 else 6.92,.05)
        deep_portal(m,entry,15.,.62,5.72,3.54,4,'d2cabb')
        fr.box(m,u,-.65,10.8,span+9.25,.66,3.87,slate,STEEL)
        if i==0:
            lettering(m,fr,'COLLEGE OF COMPUTER SCIENCE',u,-1.03,10.86,span+5.,1.59,'e1e1d8',.054,'sans',.015,solid=False)
        else:
            lettering(m,fr,'计算机与人工智能大楼',u,-1.03,10.85,20.19,1.47,'e1e1d8',.054,'hei',.21,solid=False)
    # Raised mechanical spines. The roof wells and narrow vertical fins make the
    # two wings readable from the central entrance as well as in plan.
    for x,y,a,l in [(657,-533,.371,47.5),(768,-538,-.363,67.),(686,-504,1.594,24.5)]:
        e=Frame(x,y,a,z+34.82)
        for side in [-1,1]:e.box(m,0,side*1.91,1.09,l,.33,2.14,'e1dfd7')
        for j in range(round(l/4.5)):
            xx=(j-(round(l/4.5)-1)*.5)*4.22
            e.box(m,xx,0,.68,3.44,2.13,1.29,'9b9f9a',STEEL,topcol='b6b9b6')
            for t in (-.71,.71):e.rod(m,(xx+t,0,1.32),(xx+t,0,1.49),.62,'414d50',STEEL,9)
    e=Frame(823.3,-549.,1.666,z)
    e.box(m,0,1.19,17.48,5.68,5.8,35.7,'57636b')
    for j in range(7):e.box(m,j*.78-2.38,-1.97,17.43,.165,.83,35.11,'b1b4b2',STEEL)
    # Timber coloured lecture hall in the low courtyard.
    q=Frame(763.4,-478.4,.109,z)
    q.box(m,1,0,5.78,21.,12.64,2.84,'9c533d')
    for j in range(19):
        q.box(m,1+(j-9)*1.11,0,7.23,.27,12.8,.115,'ae6c55')
    # The serpentine flight to the open-air terrace.
    q=Frame(695,-477,pi/2,z)
    for i in range(2):
        lane=q.child(5.51*(-1 if i==0 else 1),-3.15-i*3.1,lvl*i,pi/2 if not i else -pi/2)
        lane.beam(m,(0,0,lvl),(0,-11.,0),2.58,.38,w)
        for edge in (-1,1):
            lane.beam(m,(1.26*edge,0,lvl+.39),(1.26*edge,-11.,.39),.19,1.12,'d2d5cd')
    # Transparent bridge rails at the top of the third floor.
    for q,w,n in exterior(bridge,z+13.18,20):
        q.box(m,0,0,.53,w,.22,1.1,'7d9a9a',GLASS)
        q.box(m,0,0,1.12,w,.29,.08,'b5c0bf',STEEL)

def optics(m,b,f,g):
    fr=Frame(1092.37,-823.8,.341,b.ground)
    p=fr.to_local(f.g).simplify(.26)
    z=b.ground;lvl=4.425;light='d8dfdf';shadow='8c9da7'
    # Three voids cut through this folded plan. The projecting monitor facing
    # west is also open to the landscape over its bottom three levels.
    broad=Frame(1038.6,-776.0,-1.673).rect(8.2,11,36,36)
    entry=fr.rect(14.31,-27.5,16.8,32.9)
    parts=[]
    for i in range(8):
        shape=p
        if i>=6:shape=shape.intersection(box(-80,-66.1,80,170))
        elif i>=4:shape=shape.difference(box(-65,-96.5,-8.8,-66.1))
        world=fr.to_world(shape)
        if i<3:world=world.difference(broad)
        if i<2:world=world.difference(entry)
        parts.append(world)
    layers(m,parts,z,lvl,'c2c9c9','446274','afb8bc',.36,.94,1.59,2018,1)
    # Secondary horizontal shading rails turn continuously around each corner.
    for i in range(8):
        for face,l,n in exterior(parts[i],z+(i+.15)*lvl,2.6):
            if l>5.8:
                for h in (0.,.48,2.5):face.box(m,0,-.34,h,l+.18,.81,.145,light,STEEL,faces=(0,))
    # Varying-pitch anodised vertical louvers at the short ends, with dark
    # horizontal apertures cut through the brise-soleil at two heights.
    for x,y,a,L,base,top in [(1038.6,-776.,-1.673,89.36,13.15,36.07),(1075.8,-925.5,-1.396,47.8,4.3,26.5),
                         (1121.6,-954.3,-.112,83.5,8.5,26.61),(1110.7,-716.8,1.923,62,8.55,35.7),
                         (1151.,-829.,1.917,82.7,12.94,35.92),(1065.5,-723.6,-2.793,47.4,8.5,35.7)]:
        face=Frame(x,y,a,z)
        face.box(m,0,-.913,(top+base)*.5,L,.49,top-base,shadow,STEEL,base=False)
        face.box(m,0,-.72,top+.12,L,1.85,.42,'b4bfc4',STEEL)
        for i,u in enumerate(np.linspace(-L/2+.17,L/2-.17,round(L/.54))):
            t=u/L
            slot=1 if -.43<t<-.18 else (2 if .17<t<.499 else 0)
            ht=(base+top)*.5+(.48 if slot==1 else 3.52)
            ranges=[(base,top)] if not slot else [(base,ht-1.75),(ht+1.75,top)]
            for lo,hi in ranges:
                if hi<=lo:continue
                louver=face.child(u,-1.43,0,.27*sin(i*.171)+.14*cos(i*.064))
                louver.box(m,0,0,(lo+hi)/2,.281+.07*sin(i*.18),.58,hi-lo,tint(light,.94+.055*cos(i*.25)),STEEL,faces=(0,1,3))
        for t1,t2,off in [(-.43,-.18,.48),(.17,.499,3.52)]:
            ht=(base+top)*.5+off
            e=face.child(L*(t1+t2)*.5,-1.54,ht-1.66)
            panel_grid(m,e,L*(t2-t1),3.32,round(L*(t2-t1)/1.53),1,.082,.37,'4d6265','254755',.24)
    # Deep green portal carrying the blue research centre lettering.
    q=fr.child(14.15,-27.55,0,-pi*.5)
    q.box(m,0,-7.41,10.79,35.0,16.51,.93,'b9c2be',topcol='66868a')
    for sx in [-1,1]:
        q.beam(m,(sx*9.18,-13.18,.25),(sx*13.42,-13.18,10.58),.65,.65,light)
        q.beam(m,(sx*9.18,-13.18,.27),(sx*6.25,-13.18,10.58),.58,.58,light)
        q.box(m,sx*9.18,-13.18,.15,2.4,2.41,.5,'a2a099')
    for j in range(-10,11):q.box(m,j*1.62,-7.07,11.31,.116,15.6,.12,'b7c9c4',STEEL)
    lettering(m,q,'武汉光电国家研究中心',0,-15.762,12.24,26.94,2.18,'244688',.13,'kai',.22)
    deep_portal(m,q.child(y=7.94),23.6,.74,6.42,5.65,4,'c1c1b9')
    # Barrel lights and service runs visible in aerial views.
    for i in range(9):
        q=fr.child(-25.8,-73.5-i*2.69,17.76)
        q.rod(m,(-14,0,0),(13.2,0,0),1.27,'738e9b',GLASS,n=10)
        q.box(m,0,0,1.27,27.45,.245,.25,light,STEEL)
    for x,y,a,length,wide,h in [(1070,-815,-.103,54.6,5.3,35.4),(1096,-880,.343,47,6.4,35.4),
                 (1094,-794,-.102,63,6.5,35.4),(1089,-747,.365,52,6,35.4),(1067,-695,-.105,45,7,35.4),
                 (1124,-944,-.11,60,6,26.55)]:
        f0=Frame(x,y,a,z+h)
        f0.box(m,0,-wide*.33,.59,length,.83,1.13,'c3c9ca',STEEL)
        for i in range(int(length/7.1)):
            xx=-length*.5+4.1+i*7.1
            f0.box(m,xx,1.45,.64,5.28,2.92,1.23,'d7d7cf',STEEL)
            for xx2 in (-1.26,1.26):
                f0.rod(m,(xx+xx2,1.42,1.18),(xx+xx2,1.42,1.42),1.04,'657179',STEEL,10)

def pulsed(m,b,f,g):
    # The two wings frame a concave court. Slit windows on the curved link sit
    # above the lobby and below a covered outdoor gallery on the top floor.
    z=b.ground;pts=list(f.g.exterior.coords)
    north=Polygon(pts[:7]+[pts[28]])
    south=Polygon(pts[14:20])
    arc=Polygon(pts[6:15]+pts[19:29])
    warm='d0c3ae';R=rng(2007)
    for i,p in enumerate([north,south]):
        h=20.26 if not i else 15.57
        facade(m,p,z,z+h,4-i,'ivory',R,2,allow_doors=False)
        flatroof(m,p,z+h,'8e8d85',warm,detail=2,parapet=.93)
        plant_roof(m,p,z+h+.07,'modern',R,1)
    # Large windows to the high hall at the north end.
    fr=Frame(1100.57,-545.2,-2.339,z)
    panel_grid(m,fr.child(1.,-.21,3.2),57.5,15.6,10,3,1.13,.89,'d3c6b1','455c60',.54,True)
    fr.box(m,.75,-.59,19.24,62.15,1.28,2.82,warm)
    m.extrude(arc,z-.78,z+5.91,'4e6063',GLASS,base=False)
    m.extrude(arc,z+5.76,z+13.96,warm)
    m.extrude(offset(arc,.57),z+13.78,z+14.25,'ece9de')
    m.extrude(offset(arc,-1.62),z+14.24,z+17.25,'546466',GLASS)
    m.extrude(offset(arc,.32),z+17.21,z+18.28,'c6b9a3',capcol='96918a',capmat=ROOF)
    q=LineString(pts[19:29])
    for j in range(20):
        d=(j+.5)*q.length/20
        a=q.interpolate(d-.18);b1=q.interpolate(d+.18)
        mid=q.interpolate(d)
        # Reverse the clockwise survey vertices for the outside-facing normal.
        fr=Frame(mid.x,mid.y,atan2(a.y-b1.y,a.x-b1.x),z)
        fr.plane(m,0,-.12,9.86,.63,4.88,'3c4646',GLASS)
        fr.box(m,-.28,-.131,9.65,.09,.15,5.39,'8b7963')
        fr.plane(m,0,-.14,9.89,.67,.104,'a6a597')
        fr.box(m,0,-.08,3.11,.144,.17,5.61,'a8aba0',STEEL)
        if j%3==1:fr.box(m,0,-.05,15.51,.54,.6,3.55,'e7e6d9')
        if j==10:entry=fr
    # Set a raised door between the two flights, on an inclined forecourt.
    entry.box(m,0,-.82,1.22,11.56,2.33,3.68,'c1b39d')
    entry.box(m,0,-.62,4.77,9.32,2.01,1.82,'d6c9b8')
    door(m,entry.child(0,-2.06,1.32),7.56,3.09,'405456','c9c2ae',6)
    entry.box(m,0,-2.98,4.63,9.5,3.86,.52,'b0ac9f')
    entry.box(m,0,-4.81,.31,17.9,6.63,2.04,'b3ab9c')
    stair(m,entry,0,-8.,-.65,15.3,2.03,13,.48,'beb198',False,1.2)
    entry.box(m,0,-15.55,-1.42,16.3,2.97,1.55,'b4a690')
    stair(m,entry,0,-16.91,-2.53,17,1.91,12,.49,'baa98d',False,.9)
    for sign in (-1,1):
        for i in range(6):
            x,y=entry.xy(10.38*sign,-3.55-i*3.42)
            z1=g.z(x,y)
            m.ellipsoid((x,y,z1+.86),1.73,1.82,1.46,R.choice(['6b7935','5c6d37','657039']),'Foliage',12,6)
        for offset1 in [6.97,14.83,22.6]:
            xy=entry.xy(sign*(8.21+.04*offset1),-offset1)
            lantern(m,entry,sign*(8.21+.04*offset1),-offset1,g.z(*xy)-z,4.81,1)
    lettering(m,entry,'国家脉冲强磁场科学中心',0,-2.059,5.3,7.46,.542,'624a32',.035,'hei',.12,solid=False)

def gravity(m,b,f,g):
    z=b.ground;R=rng(38)
    first=f.id=='w1015415257'
    fr=Frame(-572.308,381.026,-.093,z) if first else Frame(-971.235,420.84,-.102,z)
    p=fr.to_local(f.g);top=b.height
    amber='d5a369';pale='d1cfc6';fog='969d9d'
    if first:
        # Long ramp at the west landing. A solid, suspended volume projects over
        # piers and a recessed service base at the south edge of the structure.
        ramp=p.intersection(box(-104,-35,-33,-12))
        p=p.difference(ramp)
        high=p.intersection(box(-34,-34,95,-12))
        p=p.difference(high)
        for a,bb,l,u,n in sides(fr.to_world(ramp)):
            za=z+9.04*(fr.inv(*a)[0]+104)/71
            zb=z+9.04*(fr.inv(*bb)[0]+104)/71
            m.quad((*a,za-.86),(*bb,zb-.86),(*bb,zb+.4),(*a,za+.4),amber)
            if l>20:
                m.beam((*a,za+1.18),(*bb,zb+1.18),.084,.084,fog,STEEL)
                m.beam((*a,za+.71),(*bb,zb+.71),.12,.69,'63818b',GLASS)
        m.flat(fr.to_world(ramp),lambda x,y:z+9.04*(fr.inv(x,y)[0]+104)/71,'bd9877','Paving')
        for x in (-78,-59,-40):
            for y in (-24,-29):
                h=9.04*(x+104)/71
                fr.box(m,x,y,h/2-1,.91,.86,h+1.94,'b5b8b1')
        for x in np.arange(-28,94,11.86):
            for y in (-28.,-16.15):
                fr.box(m,x,y,4.32,1.22,1.23,10.84,'bebfb9')
        core=high.intersection(box(8,-26,94,-6))
        m.extrude(fr.to_world(core),z-1.4,z+9.3,'637778',GLASS,base=False)
        white=fr.to_world(high)
        m.extrude(white,z+9.1,z+22.9,'d3d5d2')
        m.extrude(offset(white,.24),z+8.96,z+9.68,amber)
        flatroof(m,white,z+23.1,'777c71','ddded8',parapet=1.08)
        lawn=offset(white,-2.03)
        m.flat(lawn,z+23.19,'779351','Turf',3.9)
        for q,l,n in exterior(white,z,8):
            for k in range(3):
                h=11.98+3.86*k
                for i in range(max(1,round(l/26))):
                    width=l/max(1,round(l/26))
                    q.plane(m,-.5*l+(i+.5)*width,-.08,h,width-1.36,1.45,'405055',GLASS)
                    q.box(m,-.5*l+(i+.5)*width,-.14,h-.74,width-1.31,.36,.21,'b9bdbd')
            for x in np.arange(-l*.5+2.,l*.5,2.14):q.plane(m,x,-.123,15.88,.076,13.31,'acb4b2',STEEL)
        for x in (-15.,14,46.,78.):plant(m,fr,x,-20.,23.24,8.61,4.7,2.41,'room',True)
        entry=fr.child(-32.99,-19,0,-pi/2)
        lettering(m,entry,'精密重力测量科学中心',0,-.28,20.91,13.45,1.22,'365068',.066,'hei',.21,solid=False)
    # Offset each glazed floor inside the copper-coloured balcony edges.
    for j in range(5):
        level=z+top*j/5;roof=z+top*(j+1)/5
        panel=offset(fr.to_world(p),-(.7+j*.93) if first else -(.31+j*.45))
        if j==0:
            m.extrude(fr.to_world(p),z-2.,z+.41,'a9a895',base=False)
        panes(m,panel,level-.025,roof-.2,'97aaa9','365761',1.88,False,R)
        slab=offset(panel,2.74 if first else 1.34)
        m.extrude(slab,roof-1.03,roof,amber,DEF,'929089',ROOF)
        for q,l,n in exterior(slab,roof,1.86):
            q.box(m,0,.22,.55,l,.088,1.05,'668691',GLASS,faces=(0,2),base=False)
            q.box(m,0,.22,1.1,l,.103,.077,'afbdbe',STEEL,faces=(0,2),base=False)
            for x in np.arange(-l*.5,l*.5,2.09):
                q.plane(m,x,.135,.51,.062,1.08,'b9c2c0',STEEL)
    plant_roof(m,slab,z+top+.03,'glass',R,1)
    if first:
        # Wide white fascia and one blue-glass connector against the hill.
        fr.box(m,11,17.4,17.8,46.9,11.58,13.73,'d5d7d3')
        panel_grid(m,fr.child(11,11.48,11.11),44.7,12.92,11,3,.26,.77,'bac5c3','426576',.29)
    else:
        fr.box(m,50,-.42,12.74,35.92,23.91,24.26,'cfd2cf')
        panel_grid(m,fr.child(68.09,-.81,1.44,pi/2),20.1,21.84,7,5,.23,1.03,'d5dbd8','3c555d',.61)
        deep_portal(m,fr.child(-8.,-31.72),24.,1.56,7.3,8.5,4,'dcd8c9')

def eastcomplex(m,b,f,g):
    p=f.g;z=b.ground
    comps=[g.c.s[k] for k in [1528757572,1528757573,1528757574,1528757575,1528757576,1539686910,'r20970584']]
    R=rng(2003)
    for part in comps:
        n=int(part.get('building:levels'))
        h=n*3.87+.59
        facade(m,part.g,z,z+h,n,'modern' if n>=4 else 'ivory',R,1)
        flatroof(m,part.g,z+h,'8c8e87','d3cec2',parapet=.72)
        if n>=3:plant_roof(m,part.g,z+h+.01,'modern',R,1)
    fr=Frame(1085.44,-304.25,-.101,z)
    panel_grid(m,fr.child(0,-.72,4.02),21.8,23.,6,6,.45,.62,'d6d3cc','4d696e',.38)
    deep_portal(m,fr.child(0,-4.95),17.2,.74,4.81,5.03,3,'bdb2a2')

def east17(m,b,f,g):
    z=b.ground;R=rng(1711)
    # The combs of laboratory wings are divided by a service court. Preserve
    # the exact narrow connector and open its ground level above the lane.
    alley=box(301.92,-380,315.7,-340)
    part=f.g.intersection(alley)
    lanes=unary_union([g.c.s[k].g.buffer(width,join_style=2) for k,width in [(99493175,3.36),(103817520,1.87)]])
    passages=f.g.intersection(lanes)
    shape=f.g.difference(part).difference(passages)
    wall='c7b5a6';red='9b463d'
    for p in polygons(passages):
        m.extrude(p,z+4.38,z+25.68,wall,capmat=ROOF,capcol='85837b')
        for q,l,n in exterior(p,z+4.46,3):
            if l>11:continue
            panel_grid(m,q.child(y=-.11),l-.3,20.74,max(1,round(l/3)),5,.52,1.21,wall,'46565e',.42)
        flatroof(m,p,z+25.67,'85837b',wall,detail=1,parapet=.61)
    for p in polygons(shape):
        if p.area<2:continue
        facade(m,p,z,z+25.71,6,'west12',R,1,allow_doors=False)
        flatroof(m,p,z+25.67,'85837b',wall,detail=2,parapet=.82)
        plant_roof(m,p,z+25.78,'ivory',R,1)
        for q,l,n in exterior(p,z,11):
            for xx in [-l*.5+.56,l*.5-.56]:q.box(m,xx,-.086,13.,1.14,.37,26.1,red,DEF,base=False,faces=(0,1,3))
            if l>27:
                for k in range(1,6):
                    q.box(m,0,-.213,4.21*k,l+.12,.57,.32,'d7d5c9',base=False,faces=(0,1,3))
                if l>80:
                    for xx in np.linspace(-l*.5+6,l*.5-6,5):
                        q.box(m,xx,-.32,13.28,3.74,.73,26.48,'d1c5b5')
                        panel_grid(m,q.child(xx,-.73,.6),3.05,24.51,2,6,.15,.28,'b9afa1','41606a',.13)
                else:
                    for xx in np.linspace(-l*.5,l*.5,max(2,round(l/11)))[1:-1]:
                        q.box(m,xx,-.43,13.02,1.19,.53,26.,red,base=False,faces=(0,1,3))
                        for k in [1,3,5]:
                            external_ac(m,q,xx-.07,-.806,k*4.19+.52,.92)
    if part.area>1:
        m.extrude(part,z+4.57,z+19.84,'b7aea1')
        for q,l,n in exterior(part,z+4.89,10):
            panel_grid(m,q.child(0,-.29,0),l-.5,14.9,max(2,round(l/2.6)),4,.266,.71,'ccbfb1','495d60',.23)
        flatroof(m,part,z+19.85,'919086','c7b7a3')
    for x,y,a,w in [(340.39,-513.55,-.024,15.2),(240.7,-491.25,-.005,12.2),(385.42,-349.78,3.117,13.5)]:
        q=Frame(x,y,a,z)
        deep_portal(m,q.child(y=-.31),w,.87,5.27,4.84,4,'c0ab93')
        q.box(m,0,-.98,16.73,w*.57,1.73,20.27,'c1ae99')
        panel_grid(m,q.child(0,-1.93,6.85),w*.46,18.23,3,5,.23,.64,'e6dcca','46616b',.21)
        lettering(m,q,'东十七楼',0,-2.45,25.9,6.43,1.26,'913829',.07,'kai',.16,solid=False)

def engineering(m,b,f,g):
    R=rng(seed(f.id))
    p=f.g
    z=b.ground;h=b.height
    if f.id=='w110400797':
        # Square research tower, recessed central glazed slots. Parapet screens
        # surround the lift core rather than adding a spurious thirteenth storey.
        e=Frame(-1646.86,-479.2,.171,z)
        m.extrude(p,z-2.15,z+h,'c0b8aa',base=False)
        for q,l,n in exterior(p,z,9.):
            panel_grid(m,q.child(0,-.18,.52),l-.91,h-.93,10,12,.77,1.31,'d6c8b5','445761',.69,True)
            for side in [-1,1]:
                q.box(m,side*(l/2-1.81),-.62,h*.5,3.92,1.16,h+1.62,'c1b5a0','StoneGrain',meters=4.)
            if abs(n[1])>.8:
                panel_grid(m,q.child(0,-.901,.36),11.7,h-.02,5,12,.19,.57,'747d7a','3f565f',.43)
                for x in (-6.13,6.13):q.box(m,x,-1.1,h*.5,.81,1.48,h+1.33,'d7c8ad')
            for k in range(3):
                q.box(m,0,.21,h+1.17+k*.44,l-1.73,.42,.21,'b4b1a6',STEEL,faces=(0,2))
            for x in np.linspace(-l*.5+1.94,l*.5-1.94,8):
                q.box(m,x,.21,h+.96,.31,.31,2.65,'bfbeb4',STEEL,base=False)
        flatroof(m,p,z+h,'8d8c84','c9bea3',detail=2,parapet=.91)
        e.box(m,1.63,3.86,h+1.94,15.46,12.8,3.87,'bbb7a8')
        for y in (-7.,10.):
            for x in (-12.,0.,12.):plant(m,e,x,y,h+.02,6.11,3.17,1.45,'mechanical',True)
        q=e.child(0,-20.32)
        deep_portal(m,q,18.62,.86,6.07,6.61,4,'cbbd9d',b.name)
        return
    if f.id=='w1300552202':
        facade(m,p,z,z+h,b.levels,'limestone',R,2,allow_doors=False)
        flatroof(m,p,z+h,'898681','c9b291',detail=2,parapet=.81)
        plant_roof(m,p,z+h,'limestone',R,1)
        q=Frame(-1574.8,-550.4,.142,z)
        panel_grid(m,q.child(0,-.25,.85),17.5,h-.57,8,6,.184,.65,'beab8d','44626e',.51,True)
        for i in [-1,1]:
            q.box(m,9.05*i,-.81,13.,1.07,2.36,26.86,'cfb491')
            q.box(m,11.19*i,-.39,12.34,2.86,1.38,25.92,'bf9c71')
        deep_portal(m,q.child(y=-1.42),15.2,.91,5.92,5.32,4,'c6af92',b.name)
        return
    # Manufacturing buildings. Pink-grey stone panels, broad teaching windows,
    # utility crown, and a generous stair rising from the old outdoor cinema.
    wall='c6b4a9';light='dacac1'
    east=f.id=='r20973246'
    shape=p
    if east:
        fr=Frame(-423.90,-147.44,-.0904,z)
        bridge=p.intersection(fr.rect(0,5,57.7,11.36))
        shape=p.difference(bridge)
        m.extrude(bridge,z+10.45,z+24.91,wall,capmat=ROOF,capcol='8c8980')
        for face,l,n in exterior(bridge,z,15):
            panel_grid(m,face.child(0,-.14,10.79),l-.88,9.26,5,2,1.11,1.59,light,'485a62',.57,True)
            face.box(m,0,-.36,22.7,l+.78,.78,5.53,wall,'StoneGrain',meters=4)
            if n[1]<0:
                lettering(m,face,'机械科学与工程学院',0,-.8,23.43,24.2,2.01,'394049',.085,'hei',.18,solid=False)
                lettering(m,face,'School of Mechanical Science and Engineering',0,-.8,21.63,26.15,.85,'394049',.04,'sans',.02,solid=False)
        platform=fr.rect(0,-14.86,56.,49.44)
        m.extrude(platform,z-1.35,z+4.26,'94877c',DEF,'c1af9e','Paving',base=False)
        for x in np.linspace(-25.61,25.61,6):
            for y in (.3,8.27):
                fr.box(m,x,y,7.48,1.05,1.33,6.73,'d9c8b9')
                fr.box(m,x,y-.68,7.24,.43,.14,5.13,'8c746a')
        stair(m,fr,0,-39.52,-.92,48.9,5.18,31,.392,'b9a597',False,1.16)
        for xx in np.linspace(-24.5,24.5,8):
            fr.beam(m,(xx,-39.49,4.21),(xx,-51.67,-.91),.48,.39,'857365')
        for xx in (-20.17,18.19):
            fr.box(m,xx,-19.,4.62,8.83,24.61,.94,'ac998a')
            fr.box(m,xx,-19.,5.11,7.91,23.95,.72,'576c35','HedgeGrain',meters=2.6)
            for y in [-28.,-22.,-16.,-10.]:m.ellipsoid(fr.p(xx,y,5.65),3.3,3.1,1.15,R.choice(['79432c','596e31']),'Foliage')
        fr.box(m,30.61,2.12,17.54,5.83,9.82,35.88,'c8b9af')
        panel_grid(m,fr.child(30.61,-2.91,6.13),4.61,29.57,3,7,.33,.55,'929a92','566b6d',.46)
    for piece in polygons(shape):
        if piece.area<1:continue
        facade(m,piece,z,z+h,7,'west12',R,1,allow_doors=False,tone=1.)
        flatroof(m,piece,z+h,'8e8984',light,detail=2,parapet=.74)
        plant_roof(m,piece,z+h+.03,'west12',R,1)
        for face,l,n in exterior(piece,z,11.):
            if l<17:
                face.box(m,0,-.17,h*.5,l,.68,h+.77,wall,'StoneGrain',meters=6.)
                continue
            panel_grid(m,face.child(0,-.29,1.),l-.83,h-1.71,max(2,round(l/5.46)),7,.81,1.67,wall,'465960',.56,True)
            for xx in np.linspace(-l/2+.2,l/2-.2,max(3,round(l/11))):
                face.box(m,xx,-.76,h*.5,.53,.91,h+.1,light,faces=(0,1,3),base=False)
            face.box(m,0,-.52,h-.5,l+.12,1.12,1.35,wall,base=False)
    if not east:
        q=Frame(-545.1,-149.7,1.469,z)
        deep_portal(m,q.child(y=-.97),18.9,2.17,7.51,7.36,4,'d5c4b8','先进制造大楼')
        stair(m,q,0,-12.72,-1.18,25.2,1.18,7,.46,'c2aa9b',False,1.51)
    else:
        q=Frame(-384.3,-203.97,-.09,z)
        q.box(m,1.77,-.76,14.46,16.68,1.67,32.92,wall,'StoneGrain',meters=6)
        lettering(m,q,'先进制造大楼',1.71,-1.639,27.86,13.28,1.71,'444241',.067,'hei',.25,solid=False)

def market_deck(m,b,f,g):
    """A public upper deck indicated by three flights of steps and a bridge path."""
    z=b.ground
    fr=Frame(884.067,-340.595,-.09648,z)
    p=f.g
    m.extrude(p,z-1.27,z+4.53,'908e7e',DEF,'b7ae9e','Paving',base=False)
    for e,l,n in exterior(p,z,20):
        panel_grid(m,e.child(0,-.047,.24),l-.4,4.,round(l/4.2),1,.33,.49,'bbb8a8','465962',.19,True)
        e.box(m,0,-.27,3.48,l+.8,1.44,.31,'b9b8ab')
    western=fr.rect(-7.73,0,24.3,88.4)
    facade(m,western,z+4.54,z+9.28,1,'workshop',rng(103757021),1,base=False,allow_doors=False)
    hip(m,fr.child(-7.73,0,0,pi*.5),88.25,24.27,9.25,.84,'737b79',material='Zinc',details=False)
    for y in [-29.6,-16.,-2.6,11.8,25.3]:
        q=fr.child(4.46,y,4.54,pi/2)
        q.box(m,0,-1.43,3.22,12.65,3.55,.22,'758685',STEEL)
        for side in (-1,1):q.box(m,side*5.3,-2.71,1.63,.18,.18,3.3,'c4c6bc',STEEL)
        door(m,q,4.74,2.97)
    for y in np.arange(-42.,42.,2.8):
        if min(abs(y-35.),abs(y+31.))<3.2:continue
        fr.box(m,20.31,y,5.02,.083,.094,1.,'6f776f',STEEL)
        fr.box(m,20.31,y,5.51,.114,2.84,.102,'858a83',STEEL)
    for k in [110398904,110398906,110398907]:
        line=g.c.s[k].g
        a,b1=line.coords[0],line.coords[-1]
        if Point(a).distance(p)<Point(b1).distance(p):a,b1=b1,a
        alpha=atan2(b1[1]-a[1],b1[0]-a[0])-pi/2
        t=Frame(*b1,alpha,z)
        height=z+4.54-g.z(*a)
        n=max(8,round(height/.16))
        stair(m,t,0,0,4.54-height,2.41,height,n,line.length/n,'c9bba6',True,.4)

def eastgate(m,b,f,g):
    fr=Frame(997.73,-961.94,-.01682,b.ground)
    for sign in (-1,1):
        for x in (4.07,6.98):
            fr.box(m,x*sign,-.31,2.43,.846,1.77,5.47,'777a74','StoneGrain',meters=2.)
            for i in range(1,7):fr.plane(m,x*sign,-1.202,.75*i,.83,.014,'a29d93')
        fr.box(m,5.526*sign,-.23,2.44,2.19,.077,.065,'878e89',STEEL)
        fr.box(m,5.51*sign,-.23,2.87,2.21,.068,.06,'8a9189',STEEL)
        for j in np.linspace(4.44,6.61,17):
            fr.box(m,sign*j,-.238,2.644,.021,.062,.424,'7c837d',STEEL)
        fr.box(m,5.51*sign,-.274,2.66,.85,.033,.36,'bebcb4')
        lettering(m,fr,'入口' if sign>0 else '出口',sign*5.51,-.311,2.659,.54,.201,'a43d2b',.015,'hei',.21,solid=False)
        for x in (7.7,8.54):
            fr.box(m,sign*x,.4,.57,.22,1.14,1.2,'949b95',STEEL)
        fr.box(m,3.13*sign,-4.4,.45,.444,.46,.84,'ddb04d')
        for j in [0,1]:
            for i in range(3):fr.plane(m,sign*3.13+(i-1)*.146,-4.637,.324+.21*j,.145,.218,'e1dcca' if (i+j)%2 else 'ac3327')
        for yy in [-1.41,1.86]:
            for xx in np.arange(.84,3.71,.43):
                fr.box(m,sign*xx,yy,.152,.422,.255,.061,'deb435' if int(xx*2.34)%2 else '444843')
        for yy in np.arange(-3.74,5.61,.347):
            fr.box(m,sign*.585,yy,.53,.041,.037,.912,'d1d3cb',STEEL)
        for hz in (.22,.977):fr.box(m,sign*.585,.92,hz,.062,9.71,.048,'d0d3cb',STEEL)
    fr.box(m,0,0,5.791,18.16,5.8,1.41,'88423d',STEEL)
    for y in (-2.91,2.91):
        fr.box(m,0,y,5.78,18.19,.083,1.284,'943f39',STEEL)
        for z in (5.139,6.443):fr.box(m,0,y,z,18.24,.14,.101,'cecfbe',STEEL)
        for x in np.linspace(-8.69,8.69,28):fr.box(m,x,y,5.79,.012,.102,1.22,'733935',STEEL)
    for xx in np.linspace(-7.34,7.34,8):fr.box(m,xx,0,5.076,.514,.451,.104,'fbf0d7','Lamp')
    fr.box(m,4.07,-1.226,2.673,.73,.046,3.54,'924f37')
    lettering(m,fr,'华中科技大学',4.07,-1.268,2.68,.586,3.32,'e4b768',.047,'kai',.102,True,mat='Copper')
    q=fr.child(0,6.7)
    q.box(m,0,0,1.3,1.39,2.26,2.58,'b6b8ad')
    q.box(m,0,0,1.906,1.446,2.286,1.04,'37535d',GLASS)
    q.box(m,0,0,2.67,1.69,2.52,.19,'e0d8c6')
