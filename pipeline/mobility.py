"""Street furniture layout. Vehicle, cycle and equipment positions are set
dressing, deterministically sampled with clearances; not an inventory of people."""
from objects import *
from bridges import *
from planting import load_plants
from fringe import context_features
from scipy.spatial import cKDTree
from shapely.strtree import STRtree

class StreetSet:
    def __init__(self,g):
        self.g=g;self.c=c=g.c;self.h=Hardscape(g)
        self.lib=setup()
        self.R=rng('cycle-1037')
        self.collision=defaultdict(list)
        self.static=Mesh('停车场与自行车位',layer='details',feature='parking')
        self.labels=Mesh('校内路牌与公共交通',layer='details',feature='street-letters')
        trees=load_plants()
        self.trunks=cKDTree(trees[trees[:,4]>2.47,:2])
        self.woods=cKDTree(trees[:,:2])
        self.roadways=unary_union([roadarea(f,f.g) for f in c.roads if not path(f) and groundpath(f)])
        self.exclusion=unary_union([c.roofs.buffer(.36),c.allwater.buffer(.53),omit_sport(g),FRONT,
            open_lawn(),CROSS.rect(0,0,42.3,58),Frame(-868,-350,-.102).rect(0,11,41,26),
            Frame(-621,-32,-.1003).rect(-8,-7,209,72),Frame(971.48,342.65,3.005).rect(0.,0.,10.2,18.62),
            Frame(-1194.4,-357.46,.1838).rect(0.,-3.2,10.06,12.3),*[p.buffer(.53) for k,p,y,e in context_features(g)]])
        self.bound=c.land.buffer(-1.2)
        for p in (self.bound,self.exclusion,self.roadways):shapely.prepare(p)
        self.columns=Counter()
    def free(self,x,y,clear=.6,trees=.7,require_floor=True,avoid_road=False):
        if require_floor:
            if not shapely.contains_xy(self.bound,x,y) or shapely.contains_xy(self.exclusion,x,y):return False
            if avoid_road and shapely.contains_xy(self.roadways,x,y):return False
            if trees and self.trunks.query((x,y))[0]<trees:return False
        i,j=math.floor(x/7),math.floor(y/7)
        for u in range(i-1,i+2):
            for v in range(j-1,j+2):
                for a,b,r,z in self.collision[u,v]:
                    if not require_floor and z!=require_floor:continue
                    if require_floor and z!=require_floor:continue
                    if (x-a)**2+(y-b)**2<(r+clear)**2:return False
        self.collision[i,j].append((x,y,clear,require_floor))
        return True
    def place(self,key,x,y,a,offset=0,tilt=False,scale=1.,z=None):
        g=self.g
        if z is None:z=g.z(x,y)
        if tilt:
            q=Frame(x,y,a)
            rx=atan(.5*(g.z(*q.xy(0,1))-g.z(*q.xy(0,-1))))
            ry=atan(.5*(g.z(*q.xy(-1,0))-g.z(*q.xy(1,0))))
        else:rx=ry=0
        self.lib.place(key,x,y,z+offset,a,sc=scale,rx=rx,ry=ry)
    def vehicle(self,x,y,a,bus=False,z=None,pad=.096):
        n=self.R.choices(range(10),[20,16,8,17,8,8,6,5,4,8])[0]
        self.place('bus' if bus else 'car'+str(n),x,y,a,pad,z==None,self.R.uniform(.968,1.035),z)
    def bays(self,e,n,interval=2.58,depth=5.14,rate=.61,in_area=None):
        m=self.static;g=self.g
        for i in range(n):
            x=(i-.5*(n-1))*interval
            fr=e.child(x,0)
            p=fr.rect(0,0,2.17,4.81)
            if in_area is not None and not in_area.contains(p):continue
            if self.exclusion.intersects(p) or self.trunks.query((fr.x,fr.y))[0]<1.57:continue
            ps=[fr.xy(-interval/2,depth/2),fr.xy(-interval/2,-depth/2),fr.xy(interval/2,-depth/2)]
            if i==n-1:ps.append(fr.xy(interval/2,depth/2))
            line_mesh(m,g,LineString(ps),.096,.143,'e6dfc9','WhitePaint')
            self.columns['parking-bays']+=1
            if self.R.random()<rate and self.free(fr.x,fr.y,1.12,1.56):
                a=fr.a+self.R.uniform(-.039,.039)+(pi if self.R.random()<.34 else 0.)
                self.vehicle(*fr.xy(self.R.uniform(-.062,.062),self.R.uniform(-.079,.16)),a,False,pad=.083)
                self.columns['parked']+=1
    def parking(self):
        R=self.R;m=self.static
        for f in self.h.parking:
            p=f.g
            x,y,w,d,a=fitrect(p);q=Frame(x,y,a)
            if f.id in ['w1456812735','w1012125574']:
                p=p.difference(self.exclusion).difference(self.roadways)
            surface(m,self.g,p,.063,'aaa99f','Asphalt',4.45,a)
            if f.id=='w104635263':
                for u in [-68.9,-48.2,-26.9,-5.51,17.7,38.31,58.3]:
                    for side in (-1,1):
                        self.bays(q.child(u+side*5.56,-11.46,0,side*pi*.5),13,rate=.68,in_area=p)
                for v in [-37.7,14.38,26.27,37.27]:
                    for x0,n in [(-32.36,26),(42.88,21)]:
                        self.bays(q.child(x0,v,0,0 if v in (-37.7,26.27) else pi),n,rate=.65,in_area=p)
                for u in [-58.45,-37.52,-16.21,6.01,27.96,48.45,68.15]:
                    for j in np.arange(-25,6,9.18):
                        fr=q.child(u,j)
                        if self.free(*fr.xy(),1.13,1.9):
                            zz=self.g.z(*fr.xy())
                            fr.z=zz
                            fr.box(m,0,0,.12,2.12,5.68,.348,'998b78',topcol='72854b')
                            self.lib.place('lamp2',fr.x,fr.y,zz+.18,0)
                            m.ellipsoid(fr.p(0,1.1,1.18),1.01,1.5,.91,'668047','Foliage',9,4)
            else:
                count=max(1,int((w-.41)/2.68))
                if d<11.5:offsets=[0.]
                elif d<24.:offsets=[-d*.5+3.11,d*.5-3.11]
                else:
                    n=math.floor(d/15.6)
                    offsets=[(j-(n-1)*.5)*15.6+i*5.21 for j in range(n) for i in [-1,1]]
                for j,v in enumerate(offsets):
                    self.bays(q.child(0,v,0,(j%2)*pi),count,2.64,rate=.67,in_area=p)
    def bike_line(self,q,length,density=.78,keep_ends=True):
        R=self.R
        n=math.floor(length/.777)
        for i in range(n):
            if R.random()>density:continue
            e=q.child((i-.5*(n-1))*.78+R.uniform(-.046,.046),R.uniform(-.22,.22),0,R.uniform(-.137,.137))
            if not self.free(e.x,e.y,.291,.72,True,True):continue
            if self.exclusion.intersects(e.rect(0,0,.572,1.62)):continue
            r=R.random()
            if r<.3:key='moped'+str(R.randrange(3))
            else:key='bike'+str(R.choices(range(5),[32,24,24,9,11])[0])
            self.place(key,e.x,e.y,e.a+(pi if R.random()>.85 else 0),.042,True,scale=R.uniform(.915,1.041))
            self.columns[key.strip('01234')]+=1
        if keep_ends:
            for s in (-1,1):
                x,y=q.xy(.5*length*s,0)
                if self.free(x,y,.132,.5,True,True):
                    self.place('lamp4',x,y,q.a,.112)
    def cycles(self):
        g=self.g
        for f in self.h.bikeparks:
            x,y,w,d,a=fitrect(f.g)
            q=Frame(x,y,a)
            if f.id=='w1456812734':continue
            surface(self.static,g,f.g,.031,'b9af98','Paving',3.22,a)
            rows=max(1,min(5,math.floor(d/4.05)))
            for j in range(rows):
                v=(j-(rows-1)*.5)*3.91
                self.bike_line(q.child(0,v,0,pi*(j%2)),w-1.14,.69)
        # Dedicated ranks in the large teaching forecourts. Keep the paths to
        # the steps, columns, gardens and tower entrances open.
        q=Frame(406,-139,-.171)
        for side in (-1,1):
            self.bike_line(q.child(-29.,side*85.,0,pi if side<0 else 0),44.6,.788)
            self.bike_line(q.child(36.,side*85.,0,pi if side<0 else 0),20.3,.81)
            for x in (17.7,21.03,24.25):
                self.bike_line(q.child(x,side*32.6,0,side*pi/2),27.67,.77)
            self.bike_line(q.child(40.,side*45.1),24.72,.88)
            self.bike_line(q.child(44.,side*16.,0,pi/2),13.22,.76)
        q=meadow_frame()
        for i in (-1,1):
            for j in (-1,1):
                for yy in (37.,40.):
                    self.bike_line(q.child(i*51.,j*yy,0,0 if j>0 else pi),68.,.681)
        # Smaller ranks at the dormitory doors. These are an interpretation of
        # campus use; the recorded cycle parking polygons above are independent.
        for k,b in self.c.specs.items():
            if b.group!='学生宿舍' or b.area<550 or self.R.random()>.41:continue
            x,y,w,d,a=fitrect(self.c.bld[k].g)
            if w<32. or d>28 or abs(a)>.51:continue
            fr=Frame(x,y,a)
            self.bike_line(fr.child(w*.228,-d*.5-2.32),min(w*.357,16.86),.69,False)
    def traffic(self):
        g=self.g;R=self.R
        target=['喻园大道','喻家路','东一路','南一路','红棉路','喻园路','北一路','华中路','紫荆路','醉晚路']
        done=set()
        for f in sorted(self.c.roads,key=lambda p:-p.g.length):
            if not groundpath(f) or path(f) or f.get('tunnel') or not street(f) or f.g.length<65:continue
            fast=fastway(f)
            if not fast and not f.name:continue
            sendbus=not fast and f.name in target and not f.name in done and f.g.length>205.
            if sendbus:done.add(f.name)
            prob=(f.g.length/131. if fast else f.g.length/316.)
            n=int(math.floor(prob+R.random()))+int(sendbus)
            for j in range(n):
                t=(.54 if sendbus and j==0 else R.uniform(.05,.94))*f.g.length
                q=frame_at(f.g,t)
                direction=1 if f.get('oneway')=='yes' or R.random()<.5 else -1
                off=(-direction*rdwidth(f)*.238 if not f.get('oneway') else R.choice([-.95,1.18]))
                e=q.child(0,off,0,-direction*pi/2)
                vehicle=sendbus and not j
                if abs(e.x-348)<45 and abs(e.y-6)<63:continue
                if self.exclusion.intersects(e.rect(0,0,2.25,5.47)):continue
                if self.free(e.x,e.y,3.66,1.33):
                    self.vehicle(e.x,e.y,e.a,vehicle)
                    self.columns['shuttle' if vehicle else 'street-cars']+=1
        viaduct=viaduct_line(g)
        for sign in (-1,1):
            for lane in [2.57,6.16,9.79]:
                t=R.uniform(11,57)
                while t<viaduct.length-2.54:
                    q=onaxis(viaduct,t).child(sign*lane,0,0,pi if sign<0 else 0)
                    if self.free(q.x,q.y,3.01,0,False):
                        self.vehicle(q.x,q.y,q.a,z=viaduct_level(q.y),pad=.02)
                        self.columns['viaduct-cars']+=1
                    t+=R.uniform(84,224.)
    def lights(self):
        R=self.R
        for f in self.c.roads:
            if not groundpath(f) or f.get('tunnel') or f.g.length<18:continue
            road=street(f)
            if path(f):
                if f.p[1]>390 or f.get('highway')=='steps':continue
                sides=[1];kind=2;step=24.3
                if f.get('highway')!='cycleway' and f.g.length<82:continue
            elif not road and f.g.length>71 and not f.get('service'):
                sides=[1];kind=1;step=39.4
            elif road:
                sides=[-1,1] if f.name and not fastway(f) else [-1]
                kind=0 if f.name else 1
                step=31.2 if kind==0 else 39.8
            else:continue
            for side in sides:
                for j,t in enumerate(np.arange(8.+(side>0)*4.53,f.g.length-5.,step)):
                    q=frame_at(f.g,t)
                    off=rdwidth(f)*.5+(.52 if road else .83)
                    e=q.child(0,side*off,0,pi if side>0 else 0)
                    if self.free(e.x,e.y,.482,.934,True,True):
                        self.place('lamp'+str(kind),e.x,e.y,e.a,.075,False,scale=R.uniform(.971,1.02))
                        self.columns['poles']+=1
                    if not road or not f.name or fastway(f) or j%3!=1:continue
                    u=q.child(0,side*(off+1.12),0,pi if side>0 else 0)
                    if self.free(u.x,u.y,.898,1.34,True,True):
                        self.place('bins',u.x,u.y,u.a,.145)
        for ls in self.h.paths:
            if ls.length<66:continue
            for j,t in enumerate(np.arange(5.,ls.length-1.,21.3)):
                q=frame_at(ls,t)
                side=-1 if j%3 else 1
                e=q.child(0,side*1.98,0,pi if side>0 else 0)
                if self.free(e.x,e.y,.91,1.13,True,True):
                    select=['bench','lamp2','lamp3','bench','lamp3','bins'][j%6]
                    self.place(select,e.x,e.y,e.a,.041,select=='bench')
    def signposts(self):
        R=self.R
        m=self.labels;done=[]
        for f in self.c.roads:
            if not street(f) or not f.name or fastway(f) or f.g.length<77. or f.p[1]>444:continue
            for t,side in [(9.19,-1),(f.g.length-9.19,1)]:
                q=frame_at(f.g,t)
                e=q.child(0,side*(rdwidth(f)*.5+1.23),0,0 if side>0 else pi)
                if not self.free(e.x,e.y,.7,1.03,True,True):continue
                if any(hypot(e.x-x,e.y-y)<29. for x,y in done):continue
                done.append(e.xy())
                e.z=self.g.z(e.x,e.y)+.14
                e.rod(m,(0,0,-.18),(0,0,3.25),.054,'697374',STEEL,n=8)
                e.box(m,0,0,2.78,2.28,.101,.64,'eee9d9')
                for j in [-1,1]:
                    u=e.child(a=0 if j<0 else pi)
                    u.plane(m,0,-.063,2.78,2.19,.568,'33695d')
                    lettering(m,u,f.name,0,-.087,2.801,1.43,.351,'f4f2db',.009,'hei',.25,solid=False)
                if R.random()<.57:
                    u=q.child(4.23,side*(rdwidth(f)*.5+1.77))
                    if self.free(u.x,u.y,.98,1.32,True,True):
                        self.place('board'+str(R.randrange(3)),u.x,u.y,e.a,.135)
        self.columns['signposts']=len(done)
    def save(self):
        self.parking();self.cycles();self.traffic();self.lights();self.signposts()
        print(dict(self.columns),flush=True)
        from detailing import extend
        extend(self.lib,self.g)
        from avenue import add_to
        add_to(self)
        self.lib.save('objects')
        gl=BinaryGLTF('Campus facilities')
        gl.mesh(self.static);gl.mesh(self.labels)
        gl.write(OUT/'details.glb')
        (OUT/'equipment.json').write_text(json.dumps(self.columns,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':StreetSet(ground()).save()
