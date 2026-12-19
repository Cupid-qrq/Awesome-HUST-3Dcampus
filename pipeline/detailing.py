"""Instanced secondary architecture and riparian plant forms."""
from objects import *
from landscape import *
from planting import load_plants

def compressor(m,k):
    paint=['c1c3b9','d1cfc1','babbb4'][k]
    f=ROOTF
    f.box(m,0,-.247,.322,.812,.357,.558,paint,STEEL)
    f.box(m,0,-.251,.616,.848,.38,.036,tint(paint,1.11),STEEL)
    for side in [-1,1]:
        u=side*.285
        f.box(m,u,-.225,.038,.064,.46,.055,'717775',STEEL,base=False)
        f.box(m,u,-.037,.231,.073,.055,.904,'888882',STEEL)
        f.beam(m,(u,-.363,.018),(u,-.034,-.197),.041,.037,'797871',STEEL)
    f.rod(m,(-.102,-.417,.335),(-.102,-.438,.335),.238,'575e5d',STEEL,14)
    f.rod(m,(-.102,-.44,.335),(-.102,-.462,.335),.062,'a5a69d',STEEL,9)
    # Louvered air outlet on the fan face, a painted brand mark and drain line.
    for j in range(-6,7):
        y=.035*j
        f.plane(m,-.102,-.466,.336+y,2*sqrt(.241**2-y*y),.014,'b5bbae',STEEL)
    f.plane(m,.261,-.431,.477,.159,.063,['425c70','966156','4e737c'][k])
    f.plane(m,.259,-.435,.422,.118,.021,'88867b',STEEL)
    f.rod(m,(.385,-.214,.136),(.519,-.214,.13),.018,'dbd9cc',DEF,5)
    f.rod(m,(.519,-.214,.131),(.532,-.018,.57),.023,'b9b8a7',DEF,5)

def sprig(m,k):
    # Reeds have a bowed blade with a very light midrib, not an upright plane.
    r=rng('shore-'+str(k));typ=k//3
    count=[28,37,55,25][typ]
    colors=[['789044','859449','86a553','668c3a'],['788141','a1af62','5f893b','b3ae5e'],['818f46','73833e','85a34e','9aaa54'],['715f3c','a38a4a','757e3c']]
    for j in range(count):
        a=r.uniform(0,pi*2);b=r.random()**.77
        s=sin(a);c=cos(a)
        t=b*(.35 if typ!=2 else .5)
        x=c*t;y=s*t
        h=r.uniform(.52,1.18)*[.52,1.12,.189,1.53][typ]*(1.14-.45*b)
        width=r.uniform(.017,.045)*[1.1,.93,.47,.82][typ]
        l=h*(r.uniform(.25,.96) if typ!=3 else r.uniform(.08,.45))
        col=r.choice(colors[typ])
        u=(x-s*width*.24,y+c*width*.24,-.071);v=(x+s*width*.24,y-c*width*.24,-.071)
        s1=(x+.29*l*c-s*width,y+.29*l*s+c*width,h*.67);s2=(x+.29*l*c+s*width,y+.29*l*s-c*width,h*.67)
        tip=(x+c*l,y+s*l,h)
        m.quad(u,v,s2,s1,col,'Foliage',cols=[tint(col,.49),tint(col,.57),col,tint(col,.93)])
        m.face([s1,s2,tip],col,'Foliage',cols=[tint(col,.941),col,tint(col,1.24)])
    if typ in [1,3]:
        for j in range(4 if typ==1 else 8):
            x=r.uniform(-.31,.31);y=r.uniform(-.21,.21);h=r.uniform(.74,1.27)*(1.48 if typ==3 else 1.)
            m.rod((x,y,-.16),(x+.17,y,h),.011,'959151',DEF,4,cap=False)
            m.rod((x+.158,y,h-.22),(x+.17,y,h),.033,'946e3b' if typ==1 else 'c5b882',DEF,5,r2=.012)
def extend(lib,g):
    for k in range(3):lib.register('unit'+str(k),'外机与托架 '+str(k+1),compressor,k,group='hvac',maxdist=236)
    for k in range(12):
        lib.register('grass'+str(k),['林下地被','香蒲','草坪','芦苇'][k//3]+' '+str(k%3+1),sprig,k,group='grasses',maxdist=68. if k//3==2 else 131.)
    R=rng('campus-conditioners')
    count=0
    for key,b in g.c.specs.items():
        if b.custom and b.custom!='towers' or b.levels<2 or b.area<225 or b.group in ('配套设施','体育场馆') or b.style in ('graphite','glass','highrise','arena','market','workshop','shed'):continue
        dorm=b.style in ('dorm','warmdorm')
        home=b.style=='house'
        for a,bb,L,u,n in sides(g.c.bld[key].g.simplify(.095)):
            if L<17.7 or abs(n[0])>.84 and L<31.:continue
            if dorm and n[1]<-.5:continue
            bays=round(L/STYLES[b.style][3]);dx=L/bays
            frame=Frame((a[0]+bb[0])/2,(a[1]+bb[1])/2,atan2(u[1],u[0]),b.ground)
            offset=R.randint(0,1)
            for j in range(offset,bays,1 if dorm or home else 2):
                x=-L/2+(j+.751)*dx
                rate=R.uniform(.65,.99) if dorm else R.uniform(.26,.71) if home else R.uniform(.16,.57)
                for k in range(1,b.levels):
                    if R.random()>rate:continue
                    h=.35+k*(b.height-.35)/b.levels+.173
                    t=frame.child(x,-.053,h)
                    lib.place('unit'+str(R.randrange(3)),t.x,t.y,t.z,t.a,R.uniform(.863,1.085))
                    count+=1
    print('Outdoor units',count,flush=True)
    # Tussocks along wet margins. Avoid the centre of the streams and keep the
    # paths to the pavilions and boat landing unblocked.
    R=rng('waters-edge')
    for k,period in [('w103495730',19.7),('r13709657',16.2),('w103813874',11.6),('r13705236',28.7),('w944515200',34.),('r20203998',77.),('w102161269',12.7),('w102161670',17.92)]:
        poly=g.c.s[k].g
        if poly.geom_type!='Polygon':continue
        line=poly.exterior
        z=g.waters[k]
        for t in np.arange(1,line.length,period):
            if R.random()>.73:continue
            p=line.interpolate(t)
            if k=='w103495730' and p.x>-494 and p.y< -482:continue
            for j in range(R.randint(8,23)):
                xx=p.x+R.uniform(-3.9,3.9);yy=p.y+R.uniform(-3.2,3.2)
                q=Point(xx,yy)
                if not poly.contains(q) or line.distance(q)>2.1 or g.c.roofs.distance(q)<.98:continue
                typ=1 if R.random()<.6 else 3
                lib.place('grass'+str(typ*3+R.randrange(3)),xx,yy,z-.049,R.uniform(-pi,pi),R.uniform(.49,.995))
    # Low cover grouped under actual canopy locations in the main teaching area.
    plants=load_plants()
    hard=Hardscape(g)
    mask=hard.fieldmask()
    for x,y,z,rot,h,width,light,code in plants:
        if code>=90 or y>409. or h<6.34 or R.random()<.623:continue
        for j in range(R.randrange(1,5)):
            a=R.random()*TWO_PI;r=R.uniform(1.04,3.17)
            xx=x+cos(a)*r;yy=y+sin(a)*r
            ii=int(Y1-yy);jj=int(xx-X0)
            if 0<=ii<mask.shape[0] and 0<=jj<mask.shape[1] and mask[ii,jj]>.9:
                lib.place('grass'+str(R.randrange(3)),xx,yy,g.z(xx,yy)-.036,a,R.uniform(.78,1.62))
    # Short fine blades around the main gate. A narrow strip lets the ground
    # finish take over at mid distance and keeps full-campus rendering cheap.
    f=axis_frame()
    for j in range(5052):
        x=R.uniform(-12,12);y=R.uniform(-141.,-126.48)
        if y< -139.5 and abs(x)>11 or y> -133. and abs(x)>11:continue
        lib.place('grass'+str(R.randrange(6,9)),*f.p(x,y,.109),R.uniform(-pi,pi),sc=(R.uniform(.76,1.16),R.uniform(.77,1.26),R.uniform(.227,.508)))
    for center,minx,maxx,dim in [(Frame(-1194.4,-357.46,.1838),1.91,10.35,3.12),(Frame(971.48,342.65,3.005),2.36,6.38,3.97)]:
        for sign in [-1,1]:
            for j in range(417):
                x=sign*R.uniform(minx,maxx);y=R.uniform(-dim,-.34)
                u,v=center.xy(x,y)
                lib.place('grass'+str(R.randrange(6,9)),u,v,g.z(u,v)-.01,R.uniform(0,TWO_PI),sc=R.uniform(.48,.91))
            for j in range(38):
                u,v=center.xy(sign*R.uniform(minx+.29,maxx),R.uniform(-1.44,-.7))
                lib.place('grass'+str(R.randrange(0,3)),u,v,g.z(u,v)-.017,R.uniform(0,TWO_PI),sc=R.uniform(.55,1.1))
