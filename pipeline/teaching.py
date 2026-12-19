"""East Nine and West Twelve. Reconstruct voids and circulation spines as geometry."""
from west import *
from inscriptions import strokes
from scipy.interpolate import PchipInterpolator

def stone_sage(m,fr,metal='796246',scale=1.):
    # Static cast sculpture in robes with folded hands.
    f=fr
    f.box(m,0,0,.26,3.65,3.31,.49,'8e8174')
    f.box(m,0,0,.59,2.97,2.66,.24,'766656')
    f.box(m,0,0,1.54,2.27,1.99,1.88,'736453','StoneGrain',meters=2)
    f.box(m,0,0,2.54,2.63,2.25,.24,'897b68')
    lettering(m,f,'孔 子',0,-1.02,1.53,1.04,.51,'ceb97b',.024,'kai',.22)
    f=f.child(0,0,2.66)
    for side in (-1,1):m.ellipsoid(f.p(side*.36,-.22,.09),.24,.54,.19,metal,STEEL)
    ruled_body(m,f,[(0,0,.09,.88,.64),(0,0,.35,.86,.62),(0,0,1.12,.75,.592),
                     (0,0,2.03,.51,.42),(0,0,2.3,.49,.39),(0,0,2.74,.61,.43),
                     (0,0,3.22,.63,.4),(0,0,3.37,.34,.29)],metal,STEEL,28,.042)
    for side in (-1,1):
        p1=(side*.53,0,3.12);p2=(side*.74,-.45,2.21);p3=(side*.144,-.685,2.638)
        f.rod(m,p1,p2,.33,metal,STEEL,12,r2=.411)
        f.rod(m,p2,p3,.38,metal,STEEL,14,r2=.24)
        m.ellipsoid(f.p(*p2),.41,.412,.396,metal,STEEL)
        m.ellipsoid(f.p(*p3),.237,.221,.15,metal,STEEL)
        f.rod(m,(side*.29,-.186,3.39),(-side*.27,-.401,2.51),.061,tint(metal,1.19),STEEL,8)
    f.rod(m,(0,0,3.12),(0,0,3.62),.218,metal,STEEL)
    m.ellipsoid(f.p(0,-.051,3.697),.332,.385,.43,metal,STEEL,n=20,rows=11)
    m.ellipsoid(f.p(0,.14,3.96),.34,.4,.25,tint(metal,.83),STEEL,n=15,rows=9)
    m.ellipsoid(f.p(0,.064,4.21),.172,.22,.173,tint(metal,.67),STEEL)
    f.rod(m,(0,-.412,3.67),(0,-.46,2.92),.195,metal,STEEL,11,r2=.044)
    for side in (-1,1):
        f.rod(m,(0,-.441,3.59),(side*.255,-.317,3.52),.049,tint(metal,.81),STEEL)
        m.ellipsoid(f.p(side*.14,-.384,3.805),.11,.053,.038,metal,STEEL,n=8,rows=4)
    f.rod(m,(0,-.421,3.83),(0,-.488,3.67),.047,metal,STEEL,7,r2=.069)

def east9(m,b,f,g):
    z=b.ground;fr=Frame(406.,-139.,-.171,z)
    p=fr.to_local(f.g)
    # The canopy spans between A/D at levels 3-5. Ground level and level 2
    # remain open on columns; B and C plug into the straight west edge.
    backbone=g.c.s[1528957937].g
    wings=f.g.difference(backbone)
    stone='e0e1de';chalk='eceae4';gray='98a7a8'
    glass='3d6069';R=rng(2004)
    ordered=sorted(polygons(wings),key=lambda p:-fr.to_local(p).centroid.y)
    for block,part in zip('ABCD',ordered):
        facade(m,part,z,z+21.9,5,'east9',R,2,allow_doors=False,orientation=fr.a)
        flatroof(m,part,z+21.91,'b8a481',stone,ROOF,2,parapet=.86)
        local=fr.to_local(part)
        for a,bb,l,u,n in sides(part):
            if l<16:continue
            face=Frame((a[0]+bb[0])/2,(a[1]+bb[1])/2,atan2(u[1],u[0]),z)
            if l>42:
                panel_grid(m,face.child(0,-.36,.63),l-.04,20.99,max(6,round(l/4.25)),5,.53,1.03,stone,glass,.44,True)
                for xx in np.linspace(-l*.5+.24,l*.5-.24,max(3,round(l/8.45))):
                    face.box(m,xx,-.793,11.04,.51,.65,21.25,chalk,faces=(0,1,3),base=False)
                face.box(m,0,-.63,8.95,l,1.3,.44,'c4c8c8',base=False)
                face.box(m,0,-.26,21.76,l,.98,.91,'e6e6df',base=False)
            if abs(n[0])>.82 and l>=17 and block in 'BC':
                face.box(m,0,-.23,11.36,l-.14,.77,22.67,'e1e0d6','StoneGrain',meters=6.)
                panel_grid(m,face.child(0,-.69,1.),6.9,20.,3,5,.3,.8,gray,glass,.26)
                lettering(m,face,block,l*.33,-.75,18.1,1.44,1.68,'503420',.11,'sans')
        # Roof clerestories set perpendicular to the long axis.
        frame=Frame(*part.centroid.coords[0],fr.a,z+21.91)
        for xx in np.arange(-76,76,7.1):
            if not part.contains(frame.rect(xx,0,3.01,12)):continue
            frame.box(m,xx,0,.43,2.4,11.7,.83,'cfb690')
            frame.quad(m,[(xx-1.31,-5.96,.82),(xx+1.31,-5.96,1.79),(xx+1.31,5.96,1.79),(xx-1.31,5.96,.82)],'899c9e',GLASS)
            frame.box(m,xx+1.22,0,1.27,.17,12,1.1,'d1ccc1')
            for yy in np.linspace(-5.94,5.94,8):
                frame.beam(m,(xx-1.328,yy,.851),(xx+1.361,yy,1.841),.094,.094,'d3d4ca',STEEL,ends=False)
            for yy in (-5.91,5.91):
                m.face([frame.p(xx-1.31,yy,.808),frame.p(xx+1.28,yy,.808),frame.p(xx+1.28,yy,1.79)],'dbd8c7')
            frame.box(m,xx+.027,0,1.351,.088,11.94,.095,'b1b9b4',STEEL)
        if block in 'BC':plant_roof(m,part,z+21.98,'east9',R,1)
    # Eastern stair towers, with open balcony reveals and lettering on A and D.
    for name,x,y,wid in [('A',75.63,70.23,20.7),('D',53.44,-66.3,21.82)]:
        e=fr.child(x,y,0,pi/2)
        e.box(m,0,6.,11.85,wid,12.7,24.9,stone)
        e.box(m,0,5.61,24.32,wid+.42,13.41,.56,'babbb6')
        e.box(m,0,-.44,11.83,5.92,.56,23.83,'3e5154',GLASS)
        for j in range(6):
            e.box(m,0,-1.32,1.+3.91*j,6.13,1.65,1.13,stone)
            for xx in np.linspace(-2.75,2.75,6):
                e.box(m,xx,-.78,2.65+3.91*j,.111,.15,3.11,'727f7d',STEEL)
                e.box(m,xx,-2.08,1.78+3.91*j,.047,.1,.84,'888b87',STEEL)
            e.box(m,0,-2.08,2.07+3.91*j,5.88,.077,.075,'838a85',STEEL)
            if j<5:
                external_ac(m,e,-1.96,-1.17,1.78+3.91*j,.87)
                external_ac(m,e,1.79,-1.16,1.78+3.91*j,.87)
            for t in np.linspace(-2.87,2.87,25):
                e.box(m,t,-2.056,1.83+3.91*j,.023,.048,.59,'788689',STEEL,base=False,top=False)
        for xside in [-6.55,6.55]:
            e.box(m,xside,-.59,11.97,7.1,.62,24.51,'e6e6e1','StoneGrain',meters=5)
            for j in range(1,6):e.plane(m,xside,-.912,j*4.12,6.92,.03,'b9b8af')
        i=1 if name=='A' else -1
        lettering(m,e,name,6.58*i,-.923,18.96,1.68,1.9,'553a27',.115,'sans')
        if name=='A':lettering(m,e,'逸夫教学楼',-6.37,-.927,14.9,1.62,10.8,'63421b',.124,'kai',.29,True)
        entry=fr.child(8.5 if name=='A' else -11.,80.7 if name=='A' else -78.63,0,pi if name=='A' else 0)
        entry.box(m,0,-1.03,7.38,29.,2.53,14.81,'3f5860',GLASS)
        panel_grid(m,entry.child(y=-2.35),28.6,14.24,12,3,.17,.32,'b4c1c2','334d53',.36)
        deep_portal(m,entry.child(y=-2.61),19.8,1.22,6.01,8.5,4,'c8cecc')
    # Fit a shape-preserving cubic through the east-side map vertices.
    south,north=-55.0,60.02
    curve=PchipInterpolator([-55.,-41.9,-27.8,-11.7,4.8,21.2,36.2,51.3,60.02],[26.4,19.5,15.3,12.3,11.,12.4,15.1,20.5,25.7])
    ys=np.linspace(south,north,79);xx=curve(ys)
    p=fr.to_world(Polygon([(1.,south),*(zip(xx,ys)),(1.,north)]))
    m.extrude(p,z+8.75,z+9.38,'c6c9c5',DEF)
    m.extrude(p,z+21.17,z+21.96,'e3e3dd',DEF,capcol='bda984',capmat=ROOF)
    m.extrude(p.buffer(.19).difference(p.buffer(-.13)),z+21.93,z+22.71,stone,base=False)
    for j in range(len(ys)-1):
        x0,x1,y0,y1=xx[j],xx[j+1],ys[j],ys[j+1]
        a=fr.xy(x0,y0);bb=fr.xy(x1,y1)
        col=R.choice(['476572','516d73','536d73','3e5e69','465b60','527078'])
        for k in range(3):
            lo=z+9.31+4.04*k;hi=lo+4.04
            m.quad((*a,lo),(*bb,lo),(*bb,hi),(*a,hi),col,GLASS)
            stripe(m,a,bb,lo+.34,1.08,.31,'e8e8e1')
            stripe(m,a,bb,lo+3.01,.085,.11,'97a6a3',STEEL)
        fr.box(m,x0+.05,y0,15.36,.178,.078,12.5,'bac1bd',STEEL,faces=(0,1,2,3))
    # Western corridor and escape stairs visible between the four teaching bars.
    west=fr.child(.92,2.4,8.86,-pi/2)
    panel_grid(m,west,115.14,13.03,46,3,.22,.67,stone,'42565e',.27)
    for j,y in enumerate(np.linspace(-52.1,57.8,18)):
        x=curve(y)
        for x0 in [2.35,x-2.09]:
            fr.rod(m,(x0,y,-.38),(x0,y,9.14),.527,'dbded8',DEF,12)
            fr.rod(m,(x0,y,8.05),(x0,y,8.98),.60,'d2d0ca',DEF,12,r2=.86)
        if j%3==1:fr.box(m,(x+1)*.5,y,8.51,x-1,.48,.58,'d0cdc5')
    for y,lab in [(-24.,'C'),(25.,'B')]:
        # Through access under the upper ring, a pair of diagonal concrete flights.
        fr.beam(m,(6,y-4,0),(6,y+5.7,4.35),2.7,.47,'c9c7bb')
        fr.beam(m,(9.01,y+5.7,4.35),(9.01,y-4.,8.8),2.7,.47,'c9c7bb')
        fr.box(m,7.5,y+5.9,4.36,6.46,2.32,.39,'c1bcac')
        for j in range(24):
            for dx,sgn in [(6.,1.),(9.01,-1.)]:
                yy=y+5.7-9.7*(j+.5)/24 if sgn<0 else y-4+9.7*(j+.5)/24
                h=(0 if sgn>0 else 4.35)+(j+.5)/24*4.37
                fr.box(m,dx,yy,h+.145,2.72,.412,.277,'c4c4b9')
                for xx in [dx-1.3,dx+1.3]:
                    if not j%3:fr.rod(m,(xx,yy,h+.16),(xx,yy,h+1.322),.032,'a8b3b3',STEEL,6)
                    if j:
                        fr.rod(m,(xx,yy-sgn*9.7/24,h+1.14),(xx,yy,h+1.322),.041,'939e9e',STEEL,6)
        q=fr.child(float(curve(y))+.44,y,0,pi/2-.0074*(y-3))
        lettering(m,q,lab,0,-.04,9.38,.91,1.14,'6f4727',.082,'sans')
    # East plaza and fan of six trimmed characters along the bank.
    court=fr.to_world(Polygon([(1,-52),(48,-51),(60,-30),(56,-8),(60,19),(68,50),(20,57),(1,55)]))
    m.extrude(court,z-.91,z+.112,'b0a88f',DEF,capcol='cec5b4',capmat='Paving',base=False,scale=4.8)
    for y in np.arange(-48,50,8.):
        fr.box(m,29.2,y,.123,52.62,.09,.021,'ac9985',base=False)
    stone_sage(m,fr.child(37.51,2.08,.12,pi/2))
    for sign in (-1,1):
        for j in range(4):
            q=fr.child(35.+j*5.8,sign*(35-j*1.74),.118)
            q.rod(m,(0,0,0),(0,0,.42),2.15,'9b9083',DEF,18)
            m.ellipsoid(q.p(0,0,1.07),2.09,1.85,.98,'52652e','HedgeGrain',n=13,rows=6)
    # Raised hedging reads from the east side of the lake.
    road=fr.to_local(g.c.s[97080595].g)
    for ly,text in zip([-42,-29,-16,1,14,27],'华中科技大学'):
        lx=road.intersection(LineString([(38,ly),(104,ly)])).x+10.5
        e=fr.child(lx,ly,0,pi/2-.0089*(ly+15))
        bed=e.rect(0,0,11.79,10.13)
        grass=strokes(text,'hei',0,False)
        from shapely.affinity import scale
        glyph=e.to_world(scale(grass,9.16,8.72,origin=(0,0)))
        # Follow the graded slope of the ground rather than projecting a flat
        # platform over the retaining wall. Use the exact mesh triangle height.
        for shape,low,high,wall,surface,material in [(bed,-.51,.18,'746843','87a94c','Turf'),
                    (glyph,.163,1.08,'4b292d','804046','HedgeGrain')]:
            def ht(a):return g.z(*a)
            shape=shapely.segmentize(shape,1.45)
            for a,bb,l,u,nn in sides(shape):
                za=ht(a);zb=ht(bb)
                m.quad((*a,za+low),(*bb,zb+low),(*bb,zb+high),(*a,za+high),wall,material)
            from drape import surface as hillside
            hillside(m,g,shape,high,surface,material,2.53,size=4)
    for j in [-1,1]:
        for y in [-43,-20,19,42]:
            lantern(m,fr,51 if j==1 else 27,y,.05,5.68,2)

def west12(m,b,f,g):
    fr=Frame(-1480.26,-643.116,.1431399,b.ground)
    p=fr.to_local(f.g);z=b.ground
    R=rng(2002);tan='d8c6ac'
    # Two half-level decks around the open court. A connecting volume at each
    # end takes up the stagger and carries the stair glazing above the roof line.
    for sign in (-1,1):
        q=p.intersection(box(-100,0,100,36) if sign>0 else box(-100,-36,100,0))
        pg=fr.to_world(q);delta=2.05 if sign==1 else 0.
        h=20.92+delta
        facade(m,pg,z+delta,z+h,5,'west12',R,2,orientation=fr.a,allow_doors=False,foot=.39)
        flatroof(m,pg,z+h,'878783',tan,ROOF,2,.42,.68,.3)
        for a,b1,l,u,n in sides(pg):
            if l<16:continue
            ff=Frame((a[0]+b1[0])/2,(a[1]+b1[1])/2,atan2(u[1],u[0]),z)
            if l>39:
                ff.box(m,0,-.52,h*.483,l,1.28,h*.966,'d8c6af','StoneGrain',meters=5.,faces=(0,1,3))
                panel_grid(m,ff.child(0,-1.18,delta+.18),l-.57,h-delta-.61,round(l/4.15),5,.51,1.19,tan,'4e6063',.32,True)
                for shade in range(5):
                    ff.box(m,0,-1.17,delta+shade*4.15+.68,l,.94,.15,'dfd4c1',DEF,faces=(0,1,3))
            if abs(n[1])<.22 and l>17:
                panel_grid(m,ff.child(0,-.4,delta+.17),l*.72,19.9,6,5,.19,.68,'cbbaa4','435358',.49)
        end=fr.child(-.54,sign*32.35,.0,pi if sign>0 else 0)
        deep_portal(m,end.child(y=-1.46),17.75,1.4 if sign>0 else .84,5.1,5.7,4,'cab69a','西十二楼')
        for i in (-1,1):
            end.box(m,13.34*i,-1.84,11.4,5.13,2.13,22.95,'c2ab8d','StoneGrain',meters=4.)
            panel_grid(m,end.child(13.34*i,-2.94,1.4),3.1,19.62,2,5,.12,.47,'998a77','485961',.144)
        for j in range(3):
            end.box(m,0,7.92+j*2.24,h+.196,38.22,.085,.299,'9c9e97',STEEL)
        for x in [-72.,-56.,-13.,13.,56.,72.]:
            e=fr.child(x,19.77*sign,h)
            plant(m,e,0,0,0,6.2,3.17,2.28 if abs(x)>60 else 1.05,'room' if abs(x)>60 else 'mechanical',True)
    for side in (-1,1):
        e=fr.child(51.2*side,0,0,-pi*.5*side)
        e.box(m,0,0,11.72,24.17,19.46,23.73,'c6b6a4','StoneGrain',meters=5)
        panel_grid(m,e.child(0,-9.93,.31),20.11,22.7,9,10,.16,.31,'b6b7b3','465e63',.35)
        for i in range(10):
            yy=6.8 if i%2 else -6.8
            e.beam(m,(-yy,-10.18,.88+i*2.116),(yy,-10.18,2.99+i*2.116),.27,.19,'b4a58f',STEEL)
        # Half-level landings with horizontal railings facing the courtyard.
        for i in range(5):
            e.box(m,0,-10.2,2.27+i*4.23,21.,1.42,.26,'cbbba2')
        e.box(m,0,0,23.67,24.72,20.57,.44,'8d8477',ROOF,meters=5)
        e.box(m,0,-.87,24.04,19.7,6.12,.62,'92a8a8',GLASS)
        for j in np.linspace(-9.8,9.8,14):e.box(m,j,-.87,24.43,.097,6.26,.16,'b4b7b3',STEEL)
    # Court with water-permeable strips, bridges and roof access.
    fr.box(m,-.43,0,.093,79.4,19.8,.22,'b2aa93','Paving',meters=4)
    for x in [-25,25]:
        fr.box(m,x,0,.26,20,10,.38,'819047','Turf',meters=3.)
        for y in [-4.8,4.8]:fr.box(m,x,y,.46,20.4,.38,.65,'977853')
    for x in (-16.8,15.9):
        q=fr.child(x,0,0,pi*.5)
        for j in range(1,5):
            z0=4.15*j+.25
            q.beam(m,(-15.45,0,z0),(16.03,0,z0+2.03),3.16,.54,'bdad97')
            for side in (-1,1):
                q.beam(m,(-15.45,side*1.45,z0+1.44),(16.03,side*1.45,z0+3.47),.09,.088,'8b8e86')
                for t in np.linspace(-15.,15.,12):
                    ht=z0+(t+15.4)*.0645
                    q.rod(m,(t,side*1.45,ht),(t,side*1.45,ht+1.4),.05,'97978b',STEEL,5)
