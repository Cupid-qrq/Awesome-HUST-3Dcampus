"""Locally grade DSM data, preserving true proportions of the Yujiashan crest.
A 4 m *working grid* smooths the original one-arc-second elevation samples.
It is not a measurement of terrain at 4 m resolution.
"""
from inventory import *
from imagery import dem, recent_veg, crown
from scipy.ndimage import gaussian_filter,gaussian_filter1d, percentile_filter, map_coordinates
from scipy.spatial import cKDTree
import cv2, gzip, pickle, time

X0=-2208
Y0=-1056
STEP=4
NX=945
NY=705
X1=X0+(NX-1)*STEP
Y1=Y0+(NY-1)*STEP
CACHE=WORK/'graded.pickle'

def smoothstep(a,b,t):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)

def road_width(f):
    k=f.get('highway')
    if f.get('width') and number(f.get('width')):return min(25,max(.7,number(f.get('width'))))
    w={'service':4.5,'footway':2.05,'path':1.7,'steps':2.1,'pedestrian':5.0,'cycleway':2.15,
       'residential':5.7,'unclassified':6.6,'tertiary':8,'secondary':9.6,'secondary_link':5.9,
       'primary':11,'trunk':11.7,'trunk_link':6,'primary_link':5.2,'motorway':12.8,'living_street':4.5}.get(k,4.8)
    if f.get('lanes'):w=max(w,number(f.get('lanes'),1)*3.2+1)
    if f.get('service')=='parking_aisle':w=3.65
    if f.name in ('华中路','大学路','珞喻路','珞喻东路','喻家山南路','喻家湖东路','光谷大道高架','喻家湖路') and k not in ('cycleway','footway','path','steps'):w=max(w,9.6)
    return w

def geometry_mask(g,x0=X0,y0=Y0,step=STEP,w=NX,h=NY,stroke=0):
    a=np.zeros((h,w),np.uint8)
    for p in polygons(g):
        v=[np.round((np.asarray(r.coords)-[x0,y0])/step*8).astype(np.int32) for r in [p.exterior,*p.interiors]]
        cv2.fillPoly(a,v,1,shift=3)
    if stroke:
        for p in lines(g):
            v=np.round((np.array(p.coords)-[x0,y0])/step*8).astype(np.int32)
            cv2.polylines(a,[v],False,1,max(1,round(stroke/step)),shift=3)
    return a

class Ground:
    def __init__(self,c):
        self.c=c
        self.x,self.y=np.meshgrid(X0+STEP*np.arange(NX),Y0+STEP*np.arange(NY))
        self.waters={}
        self.pads=[]
        self.init_elevation()
        self.grade()
        self.h=self.h.astype('f')
    def init_elevation(self):
        x,y=self.x,self.y
        raw=dem(x,y).astype('f')
        self.dsm=raw
        low=percentile_filter(cv2.resize(raw,(237,177),interpolation=cv2.INTER_AREA),23,size=7)
        low=cv2.resize(low,(NX,NY),interpolation=cv2.INTER_CUBIC)
        srtm=np.frombuffer(gzip.open(SRC/'dem/N30E114.hgt.gz','rb').read(),'>i2').reshape(3601,3601)
        lon,lat=geo(x,y)
        old=map_coordinates(srtm,[(31-lat)*3600,(lon-114)*3600],order=1,output=np.float32)
        veg=recent_veg(x,y).clip(0,.92)
        self.ndvi=veg
        chm=crown(x,y,off=(-2,-4)).astype('f')
        self.chm=chm
        # Low-percentile local surface + cross-check against SRTM, with stronger
        # filtering below the ridge where roofs / tree cover dominate the DSM.
        built=gaussian_filter(np.minimum(raw,low+4.8)*.44+low*.42+np.minimum(old,low+5.5)*.14,11.5)
        built=built-2.1-gaussian_filter((veg-.24).clip(0,.5),19)*5.4
        built=np.maximum(built,21.5)
        ridge=gaussian_filter(raw,2.1)
        ramp=smoothstep(365,575,y)*smoothstep(26,67,raw)
        ramp=np.maximum(ramp,smoothstep(23,47,raw)*smoothstep(1200,1390,x)*smoothstep(-100,145,y))
        self.h=built*(1-ramp)+ridge*ramp
        # Preserve relative relief but tie the highest ground point to the published
        # summit, keeping the rounded terrain between the two peaks.
        d2=(x+424)**2+(y-644)**2
        self.h+=np.exp(-d2/(2*49**2))*(149.5-self.sample(-424,644))
        self.h=np.minimum(149.5-d2.clip(0,150**2)*.000045,self.h)
        self.h[(644-Y0)//STEP,(-424-X0)//STEP]=149.5
    def window(self,shape,radius=0):
        a,b,c,d=shape.bounds
        j0=max(0,math.floor((a-radius-X0)/STEP));j1=min(NX,math.ceil((c+radius-X0)/STEP)+1)
        i0=max(0,math.floor((b-radius-Y0)/STEP));i1=min(NY,math.ceil((d+radius-Y0)/STEP)+1)
        return (slice(i0,i1),slice(j0,j1))
    def submask(self,g,sl):
        i,j=sl
        return geometry_mask(g,X0+j.start*STEP,Y0+i.start*STEP,STEP,j.stop-j.start,i.stop-i.start)
    def sample(self,x,y):
        u=np.clip((np.asarray(x)-X0)/STEP,.0001,NX-1.0001)
        v=np.clip((np.asarray(y)-Y0)/STEP,.0001,NY-1.0001)
        j=np.int32(u);i=np.int32(v)
        u=u-j;v=v-i
        return (self.h[i,j]*(1-u)*(1-v)+self.h[i,j+1]*u*(1-v)+self.h[i+1,j]*v*(1-u)+self.h[i+1,j+1]*u*v)
    def z(self,x,y):
        u=(x-X0)/STEP;v=(y-Y0)/STEP
        j=max(0,min(NX-2,int(u)));i=max(0,min(NY-2,int(v)))
        u-=j;v-=i
        h=self.h
        if u+v<1:
            return float(h[i,j])*(1-u-v)+float(h[i,j+1])*u+float(h[i+1,j])*v
        return float(h[i+1,j+1])*(u+v-1)+float(h[i,j+1])*(1-v)+float(h[i+1,j])*(1-u)
    def plane(self,g,ht=None,radius=14,pad=1.5,power=1.):
        sl=self.window(g,radius+8)
        m=self.submask(g,sl)
        if not m.any():return
        arr=self.h[sl]
        if ht is None:ht=np.median(arr[m>0])
        dist=cv2.distanceTransform(1-m,cv2.DIST_L2,5)*STEP
        w=(1-smoothstep(pad,radius,dist))*power
        arr[:]=arr*(1-w)+ht*w
        return float(ht)
    def streets(self):
        # Smooth the driveable centreline profiles and gently flatten the crossfall.
        # Do not regrade the hill trails, the water or the building footprints.
        pts=[];zs=[];radii=[]
        for f in self.c.roads:
            if f.get('highway') not in ('service','unclassified','residential','tertiary','secondary','secondary_link','primary','trunk'):continue
            if f.get('bridge') or f.get('tunnel') or f.g.length<22 or f.get('layer')=='2':continue
            dist=np.linspace(0,f.g.length,max(3,math.ceil(f.g.length/2.3)))
            v=shapely.get_coordinates(shapely.line_interpolate_point(f.g,dist))
            h=self.sample(*v.T)
            influence=8.1 if f.get('highway')=='service' else 17.
            sm=gaussian_filter1d(h,influence/(dist[1]-dist[0]),mode='nearest')
            pts.extend(v);zs.extend(sm);radii.extend([road_width(f)*.54+1.68]*len(v))
        blocked=np.maximum.reduce([geometry_mask(self.c.roofs.buffer(1.3)),geometry_mask(self.c.allwater.buffer(2)),
                    geometry_mask(unary_union([p for p,z in self.pads]+[p.g for p in self.c.pitches]).buffer(.46))])
        clear=cv2.distanceTransform(1-blocked,cv2.DIST_L2,5)*STEP
        dist,j=cKDTree(pts).query(np.column_stack([self.x.ravel(),self.y.ravel()]),distance_upper_bound=22.)
        dist=dist.reshape(self.x.shape);j=j.reshape(self.x.shape)
        radius=np.asarray([*radii,0])[j]
        weight=(1-smoothstep(radius*.68,radius+8.8,dist))*smoothstep(.5,5.9,clear)
        delta=np.clip(np.asarray([*zs,0])[j]-self.h,-2.41,2.41)
        self.h+=weight*delta*.87
        # Underpass of the east-west pedestrian and campus roads at Yujiahu
        # Road. Reference values are transport design estimates, not survey marks.
        x=self.x-348.45;y=self.y-6.2
        u=.949*x-.315*y
        road=y+.146*x-9.24*smoothstep(-17,-54,x)
        corridor=(1-smoothstep(29,115,np.abs(u)))*(1-smoothstep(12.85,21.41,np.abs(road)))
        corridor*=smoothstep(0,5.61,clear)
        self.h+=corridor*(23.08-self.h)
    def grade(self):
        c=self.c
        # Corresponding ponds at the same water level. Registered heights are
        # local terrain estimates, not gauges.
        wl={'w944515200':20.4,'r20203998':20.4,'r13705236':21.05,'w103495019':21.2,
            'w103495730':31.3,'r13709657':31.3,'w102161269':37.2,'w1013088576':37.2,
            'w102161670':29.5,'w103813874':32.8,'w105249138':28.65,'w1023153482':34.3,
            'w1083963335':29.5,'w1023153428':32.3,'w1023153429':32.3}
        for f in c.water:
            z=wl.get(f.id,float(self.sample(*f.p))-.8)
            self.waters[f.id]=z
            self.plane(f.g.buffer(4),z+.55,32,2)
        # Broad level apron around ponds/sport tracks, then smaller court pads.
        self.sportheights={}
        for f in c.fields:
            p=Polygon(f.g.exterior).convex_hull
            if f.id=='r13706666':p=c.s[98868575].g
            elif f.id=='r13705724':p=c.s[98865266].g
            h=self.plane(p.buffer(3),radius=25,pad=3.6)
            self.pads.append((p,h));self.sportheights[f.id]=h
        for f in c.pitches:
            if any(p.intersects(f.g.representative_point()) for p,h in self.pads):continue
            self.plane(f.g,radius=12,pad=3.5)
        self.plane(c.s[1049245518].g,41.1,radius=11,pad=3)
        # Grade the eastern sports terraces along shared retaining walls instead
        # of letting each small rectangular pitch bias its neighbour.
        for k,h in [(98867870,24.66),(103487620,25.46),(103487624,25.46),
                    (103488143,26.24),(103488147,27.63),(103488151,27.63)]:
            self.plane(c.s[k].g,ht=h,radius=8,pad=1.1)
        self.plane(c.s[687893818].g,26.55,11,2.7)
        self.plane(oriented(-121.,-685.,85.6,38.11,-5.66),28.79,10,2.55)
        # The principal axis and new library plaza are terraced; keep steps modest.
        self.plane(c.s[988817196].g.buffer(8),38.15,32,3)
        self.plane(c.s[1046868613].g.buffer(5),38.10,13,2)
        self.plane(c.s[98869006].g.convex_hull.buffer(4),38.60,19,3)
        self.plane(oriented(-1045,-252,135,138,-5.74),37.9,25)
        self.plane(oriented(-1462,-650,228,110,7.82),35.45,28)
        self.plane(oriented(-412,-734,151,155,-5.66),29.9,20)
        self.plane(oriented(-663.3,-720.42,103,92,-6.53),36.49,28,2.8)
        self.plane(oriented(1252.6,-54.5,27.7,47,-5.8),33.71,18,2.6)
        self.plane(oriented(412,-141,159,165,-10),24.65,27)
        self.plane(oriented(-629,-32,237,93,-5.58),39.25,21)
        self.plane(oriented(-890,-347,183,92,-5.6),39.9,23)
        self.plane(oriented(-863,-333,147,96,-5.65),39.9,19)
        # Buildings are flattened simultaneously; adjacent slabs average rather than
        # displace their neighbours. Foundation walls continue below grade.
        weight=np.zeros_like(self.h);levelmap=weight.copy()
        for k,f in c.bld.items():
            if k in ('w103495743','w103495749','w1030022058'):continue
            p=f.g.buffer(2.2,join_style=2)
            sl=self.window(p,22);m=self.submask(p,sl)
            if not m.any():continue
            z=float(np.median(self.h[sl][m>0]))
            if k=='w98869006':z=38.6
            if k in ['w1023153563','r14697753']:z=29.9
            if k in ['w104635023','w1023153414','r20973247']:z=37.9
            if k=='w1023544717':z=24.65
            if k.startswith('m4'):z=36.22
            dist=cv2.distanceTransform(1-m,cv2.DIST_L2,5)*STEP
            influence=1-smoothstep(1,17.5,dist)
            weight[sl]+=influence**3
            levelmap[sl]+=influence**3*z
        wt=weight.clip(0,1)
        self.h=self.h*(1-wt)+wt*levelmap/np.maximum(1e-10,weight)
        self.h=gaussian_filter(self.h,.58)
        self.streets()
        for f in c.water:
            sl=self.window(f.g,23 if f.id=='r13705236' else 11);p=f.g
            # Smooth banks with a small fall towards the water. This also keeps the
            # river and lake from cutting through the undercroft of buildings.
            x=self.x[sl];y=self.y[sl]
            z=self.waters[f.id]
            # Signed metric distance keeps banks from looking like raised trays
            # when the edge falls between grid points.
            mask=shapely.contains_xy(p,x,y)
            delta=shapely.distance(shapely.points(x,y),p.boundary)*np.where(mask,-1,1)
            anchor=z+np.clip(delta*.117,-1.4,.72)-.044
            w=1-smoothstep(3.0,10,delta)
            if f.id=='r13705236':
                # The calligraphic planting on the East Nine bank slopes down
                # continuously from the carriageway to the lakeside walk.
                sel=smoothstep(-215,-193,y)*smoothstep(-80,-106,y)*smoothstep(523,500,x)
                sel*=smoothstep(450,466,x)
                grade=21.12+np.clip((delta-1.2)/17.,0,1)*3.53
                w=np.maximum(w,sel*(1-smoothstep(16,20,delta)))
                anchor=anchor*(1-sel*smoothstep(0,2,delta))+grade*sel*smoothstep(0,2,delta)
            self.h[sl]=self.h[sl]*(1-w)+anchor*w
        self.h[(644-Y0)//STEP,(-424-X0)//STEP]=149.5
        self.h=self.h.astype(np.float32)
        for k,f in c.bld.items():
            sl=self.window(f.g,2)
            m=self.submask(f.g,sl)
            e=self.h[sl][m>0]
            ht=float(np.percentile(e,80)) if len(e) else self.z(*f.p)
            if k=='w103495743':ht=self.waters['w103495730']+.72
            if k=='w103495749':ht=self.waters['r13709657']+.98
            if k=='w1030022058':ht=self.waters['w103813874']+.92
            c.specs[k].ground=round(ht,2)
    def field(self,field,x,y):
        return map_coordinates(field,[(y-Y0)/STEP,(x-X0)/STEP],order=1,mode='nearest')
    def diagnostics(self):
        c=self.c;h=self.h
        print('z limits',h.min(),h.max(),'summit',self.z(-424,644),flush=True)
        issues=[]
        for k,f in c.bld.items():
            if k=='w103495743':continue
            coords=shapely.get_coordinates(f.g)
            z=self.sample(coords[:,0],coords[:,1])
            issues.append((round(float(z.ptp() if hasattr(z,'ptp') else np.ptp(z)),2),k,c.specs[k].name,round(float(z.min()),1),round(float(z.max()),1)))
        print('Base delta',np.percentile([i[0] for i in issues],[0,50,90,99,100]),sorted(issues,reverse=True)[:10])
        for k in ['w98869006','w1023544717','r13699933','w1023153563','w103495743','r13705821','w1228689191']:
            x=c.specs[k];print(k,x.name,x.ground)
        print('Water levels',self.waters)
        print('Sports fields',self.sportheights)
    def save(self):
        self.c.write()
        # Store the browser height grid at centimetre quantization, row 0 is south.
        self.h.clip(-20,320).__mul__(100).round().astype('<i2').tofile(OUT/'elev.bin')
        (OUT/'elev.json').write_text(json.dumps(dict(x0=X0,y0=Y0,x1=X1,y1=Y1,nx=NX,ny=NY,step=STEP,
           origin=CENTER,unit='meter',north='+Y',max=149.5,water=self.waters)),encoding='utf-8')
        with CACHE.open('wb') as fp:pickle.dump(self,fp,protocol=5)

def ground(rebuild=False):
    if not rebuild and CACHE.exists():
        with CACHE.open('rb') as fh:return pickle.load(fh)
    g=Ground(Campus())
    g.save()
    return g

if __name__=='__main__':
    # Build from importable names so the optional cache is portable across modules.
    import terrain
    g=terrain.ground(True)
    g.diagnostics()
