"""Estimate tree stands from Meta/WRI height peaks and 2026 Sentinel-2 green
cover. Curated alignments replace random planting along the principal streets.
Positions and species are ecological estimates, not an individual tree survey.
"""
from landscape import *
from scipy.ndimage import maximum_filter, gaussian_filter
from math import floor
from collections import Counter, defaultdict

TREEFILE=OUT/'plants.bin'
SPECIES=('plane','camphor','forest','gold','cedar','willow','magnolia','redwood','maple','shrub')
# Coefficients are median radius divided by height, girth and form vary with age.
RADIUS=[.415,.46,.388,.34,.27,.395,.50,.225,.435,.64]
COLORS=['7d9c41','47723a','51773a','a19e3a','3d6746','789740','918954','527844','8b7138','5a7f3f']
VARIANTS=(3,3,4,2,2,2,2,2,2,3)
# Each row of the portable float table is east,north,elevation,rotation,height,width factor,
# palette multiplier, species*10 + form. Reproducible metadata in plants.json.
def spec_of(code):return int(code)//10
def all_templates():
    for s,count in enumerate(VARIANTS):
        for i in range(count):yield 10*s+i

class Grove:
    def __init__(self,g):
        self.g=g;self.c=g.c;self.hard=Hardscape(g)
        self.d=self.hard.fieldmask()
        self.scatter=[];self.cells=defaultdict(list)
        self.interior=self.c.land.buffer(-2.1)
        shapely.prepare(self.interior)
        self.R=Random(1037)
        self.counts={}
        self.build_masks()
    def build_masks(self):
        from fringe import context_features
        h,w=self.d.shape
        x,y=region_grid(X0,X1,Y0,Y1,1.)
        self.v=self.g.field(self.g.ndvi,x,y)
        self.can=np.zeros((h,w),'f')
        for r in range(0,h,250):self.can[r:r+250]=crown(x[r:r+250],y[r:r+250],(-2,-4))
        mask=np.ones((h,w),'uint8')
        for p in self.c.bld.values():stamp(mask,p.g,(X0,Y1),(1,-1),0)
        for k,p,ht,src in context_features(self.g):
            stamp(mask,p,(X0,Y1),(1,-1),0)
            stamp(self.d,p.buffer(1.8),(X0,Y1),(1,-1),0.)
        self.bdist=cv2.distanceTransform(mask,cv2.DIST_L2,5)
        mask[:]=1
        stamp(mask,self.c.allwater,(X0,Y1),(1,-1),0)
        self.wdist=cv2.distanceTransform(mask,cv2.DIST_L2,5)
        mask[:]=0
        stamp(mask,self.c.base,(X0,Y1),(1,-1),1)
        self.oncampus=mask.astype(bool)
        self.mountain=((y>473)&(x<500))|((y>350)&(x<-945)&(x>-1355)&(self.can>11))
        # Keep the few main walkways through the central lawn passable.
        for f in self.c.roads:
            if f.get('bridge')=='viaduct' or fastway(f):
                stamp(self.d,f.g,(X0,Y1),(1,-1),0,rdwidth(f)+3)
        fr=axis_frame()
        for outline in [fr.rect(0,-24,44.5,196),fr.rect(0,-126,87,45),
                        fr.rect(0,39,26,46),fr.rect(-19.3,51.5,8,8),fr.rect(0,19,261,10),
                        oriented(-683,-721,134,92,-6),Frame(406,-139,-.171).rect(74,-4,38,99),
                        oriented(1252,-54,29,48,-5.8),oriented(-437,-195,48,56,-5.32),
                        oriented(1075,-596,36,18,67),
                        Frame(-1044.,-219.,-.096).rect(68.,1.87,69.,20.6),
                        Frame(-1194.4,-357.46,.1838).rect(0.,0.,12.,4.5)]:
            stamp(self.d,outline,(X0,Y1),(1,-1),0.)
        for k in ['n9401762974','n9401762975','n6137810091','n9452603087','n9442093418','n13360719876']:
            stamp(self.d,self.c.s[k].g.buffer(6.),(X0,Y1),(1,-1),0.)
        self.contextmask=(~self.oncampus)&(~self.mountain)&(y<400)
        self.d[self.contextmask & (self.v<.5)]=0
    def cell(self,x,y):return (floor(x/10.),floor(y/10.))
    def near(self,x,y):
        i,j=self.cell(x,y)
        for u in (-1,0,1):
            for v in (-1,0,1):
                yield from self.cells.get((i+u,j+v),())
    def plant(self,x,y,h,typ,priority=0,rw=1.,minspace=.65,shade=1.,shrubs=False):
        j=round(x-X0);i=round(Y1-y)
        if not (1<=j<X1-X0-1 and 1<=i<Y1-Y0-1) or self.d[i,j]<.48:return False
        if not shapely.contains_xy(self.interior,x,y):return False
        R=self.R
        height=min(27.5,max(3.6,h)) if not shrubs else h
        # Restrict branches near roofs, but allow them to overhang walks naturally.
        if priority<2 and not shrubs:
            if not self.mountain[i,j] and self.v[i,j]>.52:
                height*=min(1.39,1.06+float(self.v[i,j]-.52)*1.09)
            height=min(height,max(5.25,(self.bdist[i,j]+.77)/RADIUS[typ]*1.2))
        rf=rw*R.uniform(.865,1.135)
        radius=RADIUS[typ]*height*rf
        if self.bdist[i,j]<radius*.66+1.1 and not shrubs:return False
        for j0 in self.near(x,y):
            x0,y0,r0,l=j0
            sep=(radius+r0)*minspace
            if shrubs and l>2:sep=max(1.5,radius*.97)
            if (x-x0)**2+(y-y0)**2<sep**2:return False
        self.cells[self.cell(x,y)].append((x,y,radius,height))
        z=self.g.z(x,y)
        code=typ*10+R.randrange(VARIANTS[typ])
        self.scatter.append((x,y,z-.04,R.random()*TWO_PI,height,rf,shade*R.uniform(.86,1.12),code))
        return True
    def row(self,pts,h,typ,spacing,variance=.15,offset=.66,rw=1.,phase=0,side=0):
        g=LineString(pts)
        if side:
            q=g.offset_curve(side,quad_segs=3)
            if q.is_empty:return
            g=max(lines(q),key=lambda l:l.length)
        for d in np.arange(1.+phase,g.length,spacing):
            R=self.R
            p=g.interpolate(float(d))
            x=p.x+R.uniform(-offset,offset);y=p.y+R.uniform(-offset,offset)
            self.plant(x,y,h*R.uniform(1-variance,1+variance),typ if type(typ)==int else R.choice(typ),2,rw,.54)
    def design(self):
        R=self.R;ax=axis_frame()
        # Camphor lawns, symmetrically clipped foreground. Frame the portico, don't
        # close the axial view. The north-side plane tree canopies are larger.
        for sign in [-1,1]:
            self.row([ax.xy(sign*25,-114),ax.xy(sign*25,11)],15.6,1,8.95,.088,.39,1.07)
            self.row([ax.xy(sign*35,-113),ax.xy(sign*33,6)],18.0,1,10.81,.12,.84,1.06)
            self.row([ax.xy(sign*47,-115),ax.xy(sign*52,6)],17.35,(0,1,1),9.61,.15,1.25,1.03)
            self.row([ax.xy(sign*67,-108),ax.xy(sign*72,5)],16.0,(1,2,1),10.41,.17,1.52,1.04)
            for xx,yy,h,t in [(14,35,9,4),(20,26,11,4),(24,45,8,1),(34,28,13,0),(45,42,13,1),
                               (55,33,13,1),(67,29,11,4),(19,52,8,4),(32,53,7,1),(51,53,12,1)]:
                self.plant(*ax.xy(sign*xx,yy),h*R.uniform(.9,1.11),t,2,minspace=.49)
        # Magnolia trees in front of West 12, dawn redwoods and willow at water's edge.
        school=Frame(-1480.26,-643.12,.14314)
        for i in (-1,1):
            self.row([school.xy(-90,i*51),school.xy(93,i*51)],8.7,(6,6,0),7.9,.17)
        # The plane trees framing the flower field, and the avenue leading to the
        # upper playing fields. The central flower field stays open to the sun.
        for y0 in [-54.,-140.7]:
            self.row([school.xy(-135,y0),school.xy(108,y0)],14.4,(0,0,1),9.12,.119,.55,1.04)
        for x in [-121.,107.]:
            self.row([school.xy(x,-138.),school.xy(x,-63.)],13.8,(0,1,1),10.,.18,.96,.96)
        for i in (-1,1):
            self.row([(-862+71*i,-259),(-854+71*i,-187)],10.1,1,10.,.14,.86)
        for k in ['r13705236','w103495730','r13709657','w103813874','w1013088576','w102161269','w102161670']:
            g=self.c.s[k].g.buffer(3.1).exterior
            for t in np.arange(4.,g.length,16.75):
                p=g.interpolate(t)
                if R.random()<.38:continue
                if k=='r13705236' and (p.y<-350 or p.x<528 and p.y>-211):continue
                if k=='w103495730' and p.x>-477:continue
                self.plant(p.x,p.y,R.uniform(6.6,13.1),R.choice([5,5,1,0]),1,minspace=.54)
        for side in [-3.2,3.2]:
            pts=list(self.c.s[944515200].g.buffer(3).exterior.coords)
            self.row(pts,11,(7,7,7,5),11.9,.26,1.3,.89,phase=3 if side>0 else 8)
            break
        self.counts['garden']=len(self.scatter)
    def avenues(self):
        c=self.c;R=self.R;n=len(self.scatter)
        for f in sorted(self.hard.mainroads,key=lambda a:not bool(a.name)):
            if is_bridge(f) or f.g.length<25 or f.get('tunnel'):continue
            major=f.name in ('华中路','喻园大道','迎宾路','南一路','北一路','东一路','紫荆路','醉晚路','红棉路','紫菘路','喻家路')
            h=21.2 if major and f.p[0]<0 else (15.2 if major else 12.7)
            if fastway(f):h=10.4
            if f.p[1]>470:h=12.3
            for sign in [-1,1]:
                typ=(0,0,0,0,1,0) if major else R.choice([(1,1,1,2),(3,0,3,3),(0,0,1,0),(7,7,1,0)])
                offset=sign*(rdwidth(f)*.5+roadmargin(f)+.98)
                self.row(f.g.coords,h,typ,9.6 if major else 10.35,.12 if major else .18,.4,.92,phase=3.3,side=offset)
        self.counts['road']=len(self.scatter)-n
    def sampled(self):
        n=len(self.scatter)
        # Local maxima preserve irregular stands, including paired crests on the hill.
        hm=gaussian_filter(self.can,1.26)
        peak=(maximum_filter(hm,size=7)==hm)&(hm>4.45)&(self.d>1.15)
        ii,jj=np.where(peak);order=np.argsort(-hm[ii,jj])
        R=self.R
        for no in order:
            i=ii[no];j=jj[no];x=float(X0+j);y=float(Y1-i)
            h=float(hm[i,j]);veg=self.v[i,j]
            if veg<.28:continue
            if self.mountain[i,j]:
                typ=R.choice([1,2,2,2,2,4,2,2,2,1,0,8])
                h=h*R.uniform(.91,1.16)+1.4
            else:
                h=h*1.17+2.1
                typ=R.choice([1,1,1,2,0,0,2,1,4,8,0,3]) if self.wdist[i,j]>8 else R.choice([5,1,1,7])
            self.plant(x,y,h,typ,minspace=.58 if self.mountain[i,j] else .61)
        self.counts['canopy_peak']=len(self.scatter)-n
    def fill(self):
        R=self.R;n=len(self.scatter)
        rg=np.random.default_rng(1024)
        # Stratified proposals. Canopy height is sparse in built-up areas of Wuhan.
        # Green indices admit additional planting but not into roofs/roads/fields.
        for spacing in (6,5):
            ii,jj=np.where((self.d[::spacing,::spacing]>1.54)&(self.v[::spacing,::spacing]>.29))
            x=jj*spacing+rg.integers(-2,3,size=len(jj));y=ii*spacing+rg.integers(-2,3,size=len(ii))
            for ix in rg.permutation(len(ii)):
                i=y[ix];j=x[ix]
                if not (0<i<NY*4-5 and 0<j<NX*4-5) or self.d[i,j]<1.18:continue
                vi=float(self.v[i,j]);ch=float(self.can[i,j])
                hill=self.mountain[i,j]
                if not hill:
                    odds=clamp((vi-.298)*3.03,.026,.946)
                    if self.contextmask[i,j]:odds*=.58
                    if ch>5:odds=max(odds,.76)
                    if R.random()>odds:continue
                xx=X0+j+R.random();yy=Y1-i-R.random()
                if hill:
                    h=clamp((ch if ch>6 else vi*13.)*R.uniform(.75,1.08)+1.25,5.4,22)
                    typ=R.choice([2,2,2,2,1,1,4,2,2,8,2,1])
                else:
                    h=clamp((ch+2.36 if ch>5 else vi*16.2)*R.uniform(.79,1.19)+2.08,4.,20.5)
                    if self.wdist[i,j]<7:typ=R.choice([1,5,5,7])
                    elif vi<.5:typ=R.choice([0,1,1,2,6,8,3])
                    else:typ=R.choice([0,0,0,1,1,1,1,2,2,3,4,7,8])
                self.plant(xx,yy,h,typ,minspace=(.59 if spacing==6 else .66))
        self.counts['infill']=len(self.scatter)-n
    def bushes(self):
        n=len(self.scatter)
        R=self.R
        # Low foundation planting under street trees.
        for f in self.hard.mainroads:
            if fastway(f) or f.p[1]>410 or not f.name or f.g.length<40:continue
            for side in (-1,1):
                pieces=lines(f.g.offset_curve(side*(rdwidth(f)/2+roadmargin(f)+1.06)))
                for p in pieces:
                    for dist in np.arange(1.,p.length,2.36):
                        if R.random()>.58:continue
                        xy=p.interpolate(dist)
                        self.plant(xy.x,xy.y,R.uniform(.96,1.86),9,minspace=.63,shrubs=True)
        # Camellias, azalea and hedges in parks and courtyards.
        rg=np.random.default_rng(1952)
        ii,jj=np.where((self.d[::5,::5]>=.88)&(self.d[::5,::5]<=4)&(self.v[::5,::5]>.466)&(~self.mountain[::5,::5]))
        for i,j in zip(ii,jj):
            if R.random()>.22:continue
            xx=X0+j*5.;yy=Y1-i*5.
            h=R.uniform(1.05,2.37)
            for k in range(R.randrange(1,4)):
                self.plant(xx+R.uniform(-1.75,1.75),yy+R.uniform(-1.5,1.5),h*R.uniform(.65,1.17),9,minspace=.58,shrubs=True)
        self.counts['shrub']=len(self.scatter)-n
    def save(self):
        data=np.asarray(self.scatter,dtype='<f4')
        data.tofile(TREEFILE)
        info={'columns':['East','North','Z','yawRadians','height','widthRatio','value','typeCode'],'species':SPECIES,
              'variants':VARIANTS,'counts':self.counts,'num':len(data),'trees':int((data[:,7]<90).sum())}
        (OUT/'plants.json').write_text(json.dumps(info),encoding='utf-8')
        print(info,flush=True)
        print(Counter([SPECIES[spec_of(q[-1])] for q in self.scatter]),flush=True)
        a=np.zeros_like(self.d,dtype='uint8')
        for x,y,z,ang,h,r,t,code in self.scatter:
            if code>=90:continue
            cv2.circle(a,(round(x-X0),round(Y1-y)),round(h*r*RADIUS[spec_of(code)]),1,-1)
        print('Canopy coverage over land excl water',round((a[self.wdist>0].sum())/(self.c.land.area-self.c.allwater.area),3))
        print('On-campus projected tree crowns',round((a*self.oncampus).sum()/self.c.base.area,3))
        view=np.empty((*a.shape,3),np.uint8)
        view[:]=[241,237,217]
        for m in self.hard.stack:stamp(view,m.g,(X0,Y1),(1,-1),m.color,m.width)
        for x,y,z,ang,h,r,t,code in sorted(self.scatter,key=lambda q:q[4]):
            col=cliprgb(tint(COLORS[spec_of(code)],t))
            cx,cy=round(x-X0),round(Y1-y);rad=max(1,round(h*r*RADIUS[spec_of(code)]))
            cv2.circle(view,(cx,cy),rad,cliprgb(tint(col,.73)),-1)
            cv2.circle(view,(cx-1,cy-1),max(1,rad-1),col,-1)
        Image.fromarray(cv2.resize(view,(1888,1408),interpolation=cv2.INTER_AREA)).save(WORK/'planting.jpg',quality=92)
def load_plants():return np.fromfile(TREEFILE,'<f4').reshape(-1,8)
def generate(g):
    gr=Grove(g)
    gr.design();gr.avenues();gr.sampled();gr.fill();gr.bushes()
    from extras import Landscape
    Landscape(g,meshes=False).apply(gr)
    gr.save()
if __name__=='__main__':generate(ground())
