"""Hardscape, pedestrian aprons, sports precincts and planting exclusions."""
from terrain import *
from mesh import *
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

@dataclass
class Surface:
    g:object
    kind:str
    color:tuple
    width:float=0
    def __post_init__(self):
        if isinstance(self.color,str):self.color=rgb(self.color)

def is_bridge(f):
    return f.get('bridge') in ('yes','viaduct') and (f.get('highway') not in ('footway','path','steps') or f.id not in ('w110398905',))

def fastway(f):
    return f.get('highway') in ('trunk','trunk_link','secondary_link','primary','secondary','primary_link','motorway')

def path(f):
    return f.get('highway') in ('footway','cycleway','steps','path','pedestrian')
def street(f):
    return f.get('highway') in ('unclassified','residential','tertiary','secondary','trunk','primary')

def rdwidth(f):
    w=road_width(f)
    if f.name in ('喻园大道','紫荆路','红棉路','喻家路','喻园路','迎宾路','东一路','醉晚路','南一路','北一路','紫菘路') and street(f):
        w=max(w,7.7)
    if f.name=='喻园大道':w=max(w,9.4)
    if f.id=='w98833431':w=7.8
    return w

def roadmargin(f):
    return 2.4 if fastway(f) else (2.15 if street(f) and f.name else (1.0 if not path(f) else .25))

def axis_frame():
    return Frame(-867.09,-625.48,-.09865,38.15)
def meadow_frame():
    return Frame(-1480.26,-643.12,.14314)
def open_lawn():
    return meadow_frame().rect(-.42,-97.7,202.,75.702)
def soft_noise(shape,scale,r):
    sh=tuple(max(2,int(v/scale)+2) for v in shape)
    v=r.standard_normal(sh,dtype='float32')
    return cv2.resize(v,(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC)

def region_grid(xmin,xmax,ymin,ymax,step):
    return np.meshgrid(np.arange(xmin,xmax,step,dtype='f'),np.arange(ymax,ymin,-step,dtype='f'))

def stamp(canvas,obs,world0,unit,color,stroke=0):
    """Rasterize polygons with inner rings or a centreline in a local metric frame."""
    def pts(a):
        return np.int32(np.rint((np.asarray(a)-world0)/unit*8))
    if stroke>0:
        seq=obs if 'Line' in obs.geom_type else obs.boundary
        for piece in parts(seq,'LineString'):
            cv2.polylines(canvas,[pts(piece.coords)],False,color,max(1,round(stroke/abs(unit[0]))),lineType=cv2.LINE_AA if abs(unit[0])<1 else cv2.LINE_8,shift=3)
    else:
        for p in parts(obs):
            ps=[pts(a.coords) for a in [p.exterior,*p.interiors]]
            cv2.fillPoly(canvas,ps,color,lineType=cv2.LINE_AA if abs(unit[0])<1 else cv2.LINE_8,shift=3)

class Hardscape:
    def __init__(self,g):
        c=g.c
        self.g=g;self.c=c
        self.stack=[]
        self.marking=[]
        self.parking=[];self.bikeparks=[]
        self.noforest=[]
        self.paths=[]
        self.sports=[]
        self.greenbeds=[]
        self.mainroads=[]
        self.trees=[]
        self.site()
        self.tree=shapely.STRtree([p.g for p in self.stack])
    def add(self,g,kind,c,w=0):
        if g.is_empty:return
        self.stack.append(Surface(g,kind,c,w))
    def lawn(self,g,color='91a467'):
        self.greenbeds.append(g)
        self.add(g,'lawn',color)
    def trail(self,points,width=2.2,col='c5b69f',kind='plaza'):
        line=LineString(points)
        self.add(line,kind,col,width)
        self.paths.append(line)
    def site(self):
        c=self.c;s=c.s
        # Low-chroma landscape beyond the university boundary and under the flyover.
        self.add(c.land.difference(c.base.buffer(5)).intersection(box(-2800,-1200,1600,380)),'context','97a180')
        for f in s.subset(s.areas.values(),c.base.buffer(3)):
            if f.get('building') or f.g.area>1e6 or f.get('building:part'):continue
            if f.get('natural') in ('grassland','greenfield') or f.get('landuse') in ('grass','meadow'):
                self.add(f.g,'grass','93aa63')
            if f.get('natural')=='wood' or f.get('landuse')=='forest':
                self.add(f.g,'wood','687e46')
            if f.get('landuse')=='construction' and f.id not in ('w103793976','w103488146'):
                self.add(f.g,'construction','b39a7b')
            if f.get('landuse')=='residential' and f.g.area<220000:
                self.add(f.g,'residential','9d9b78')
        # Building walks are separate from roof footprints. Slabs extend naturally
        # beyond the facade, giving dormitories a continuous paved edge.
        for k,f in c.bld.items():
            b=c.specs[k]
            if b.custom in ('pagoda','waterside'):continue
            width=2.8 if b.area<950 else 4.8
            if b.group=='居住':width=2.25
            if b.group=='教学科研' and b.area>2300:width=6.
            if b.custom in ('optics','cs','east9','pool','east17','west12','arena'):width=8.1
            p=f.g.buffer(width,quad_segs=2,join_style=2,mitre_limit=1.55)
            shade=rng(k).uniform(.94,1.035)
            self.add(p,'apron',cliprgb(tint('b7b3a4' if b.group!='居住' else 'aea898',shade)))
        for f in s.subset(s.areas.values(),c.base):
            use=f.get('amenity')
            if use in ('parking','bicycle_parking') and f.g.area>20:
                self.add(f.g,'parking','98958a' if use=='parking' else 'b6ac99')
                if use=='parking':self.parking.append(f)
                else:self.bikeparks.append(f)
            elif f.get('highway')=='pedestrian' and f.get('area')=='yes':
                self.add(f.g,'plaza','c9bda9')
        # Paved axis in front of the 1950s complex.
        ax=axis_frame()
        self.add(ax.rect(0,29,39.3,100),'plaza','cec6b6')
        self.add(ax.rect(0,-48,39.4,143),'plaza','d7ccbf')
        self.add(ax.rect(0,-125,81,13.8),'plaza','cbc1ac')
        self.add(ax.rect(0,-105,22,57),'plaza','dacfc1')
        self.lawn(ax.rect(0,-131.5,25.5,18.5),'8fa355')
        for sx in (-1,1):
            self.lawn(ax.rect(sx*35,34,23,29),'839958')
            self.trail([ax.xy(14*sx,-80),ax.xy(74*sx,-24),ax.xy(94*sx,-2)],2.9)
        # Library entrance court, stone and ochre bands.
        lib=Frame(-1005,-221,-.095)
        self.add(lib.rect(10,0,28,82),'plaza','c5bcaa')
        self.add(lib.rect(-52,-105,55,31),'plaza','c9c0ae')
        self.add(oriented(-875,-340,172,92,-5.65),'plaza','c8b6a2')
        self.lawn(oriented(-856,-344,52,17,-5.65))
        self.add(oriented(-627,-30,237,93,-5.65),'plaza','b69d84')
        self.add(oriented(-663.3,-720.42,94,88,-6.53),'plaza','bcbdb3')
        self.add(oriented(1252.6,-54.5,26.8,47,-5.8),'plaza','c9b4a1')
        # West 12: ring walks and forecourt. Keep its sunken grass court.
        school=Frame(-1480.26,-643.12,.14314)
        self.add(school.rect(0,0,204,91),'plaza','c3b7a4')
        self.lawn(school.rect(0,0,70,14))
        for i in (-1,1):
            self.trail([school.xy(-96,i*34),school.xy(98,i*34)],3.8)
        self.lawn(oriented(-1500,-740,235,89,8.1),'99ab65')
        # East 9: the lake-facing side of the comb plan is a public terrace.
        self.add(s[1023544717].g.convex_hull.buffer(8),'plaza','c7baa5')
        self.add(oriented(443,-143,52,41,-11.1),'plaza','d0c6b6')
        self.lawn(Polygon([(499,-96),(466,-93),(445,-110),(438,-120),(463,-123),(478,-117)]))
        self.lawn(Polygon([(435,-165),(461,-166),(473,-185),(459,-198),(431,-190)]))
        self.add(oriented(663,-107,135,8,31),'plaza','c9b698')
        self.add(s[1228689191].g.convex_hull.buffer(8),'plaza','cbc3b5')
        self.add(s['r13705821'].g.convex_hull.buffer(5),'plaza','c0bcab')
        self.lawn(Polygon([(1043,-863),(1109,-852),(1103,-832),(1036,-826)]))
        self.add(s[1023929898].g,'plaza','a79d8e')
        self.add(s[1528957969].g,'grass','8b9963')
        self.lawn(s[1035574506].g,'8d9e5f')
        self.add(oriented(578,-19,297,24,-6),'plaza','c1b6a0')
        # Promenades and lake walks. Paths are inferred where footpaths have gaps.
        for i in ('r13705236','w103813874','w103495730','r13709657','w102161269','w1013088576','w102161670'):
            pond=s[i].g
            self.trail(list(pond.buffer(5.2,quad_segs=3).simplify(1.1).exterior.coords),2.55 if i=='r13705236' else 1.85)
        for pts in [
            [(606,-412),(660,-348),(710,-308),(717,-258),(700,-227),(745,-177)],
            [(733,-388),(766,-334),(748,-281),(702,-226),(654,-283),(618,-312)],
            [(455,-252),(466,-202),(486,-157),(487,-114),(546,-90),(622,-103),(664,-81)],
            [(622,-104),(633,-122),(566,-152),(539,-126),(546,-90)],
            [(-1151,-325),(-1242,-298),(-1274,-245),(-1221,-224),(-1165,-223),(-1132,-186)],
            [(-1221,-224),(-1306,-270),(-1284,-180),(-1301,-134),(-1212,-111)],
            [(-1041,-588),(-1114,-562),(-1070,-455),(-1008,-426),(-1009,-371)],
            [(-993,-415),(-1030,-441),(-1060,-429),(-1075,-453),(-1117,-448)],
            [(-917,-595),(-968,-639),(-976,-603),(-929,-621),(-897,-663)],
            [(-655,-482),(-596,-498),(-533,-493),(-512,-533),(-458,-552),(-432,-546)],
            [(-582,-658),(-546,-622),(-565,-599),(-522,-600),(-513,-639)],
            [(-802,-331),(-837,-341),(-856,-343),(-872,-307),(-899,-301)],
            [(-768,-26),(-719,-39),(-658,-41),(-562,-38),(-488,-45)],
            [(-687,-92),(-670,-61),(-606,-37),(-559,5)],
            [(583,383),(667,405),(748,408),(853,380),(922,362)],
            [(1083,-845),(1023,-839),(1031,-751),(1005,-710),(1019,-665)]]:
            self.trail(pts)
        # The road reserve includes raised kerbs and different surfaces for paths.
        for f in c.roads:
            if f.get('tunnel') in ('yes','building_passage') or f.get('bridge')=='viaduct':continue
            w=rdwidth(f)
            if street(f) and f.g.length>28:self.mainroads.append(f)
            if fastway(f) or not path(f):
                self.add(f.g,'sidewalk','b7b1a1',w+2*roadmargin(f))
            else:self.add(f.g,'trail','887b62' if f.get('highway') in ('steps','path') and f.p[1]>410 else 'bfb19a',w+.42)
        for f in sorted(c.roads,key=rdwidth):
            if f.get('bridge')=='viaduct' or path(f) or f.get('tunnel') in ('yes','building_passage'):continue
            w=rdwidth(f)
            self.add(f.g,'road','606467' if fastway(f) else ('737576' if street(f) else '858478'),w)
        # Stadium reserve. Actual lane marking and pitch equipment are geometry.
        for k in [98865266,98868575,1023821172]:
            self.add(s[k].g,'sports','ad8f76');self.sports.append(s[k].g)
        for f in [*c.pitches,*c.minifoot]:
            self.add(f.g,'sports','9c7566' if f.get('sport')!='tennis' else '668981')
            self.sports.append(f.g)
        for f in c.fields:
            p=Polygon(f.g.exterior)
            self.add(p,'sports','a85943')
            self.sports.append(p)
        # On image texture and on ground exclusions, shorelines have priority.
        for f in c.water:
            self.add(f.g,'bank','887b56',3.2)
            self.add(f.g,'water','465e56')
        for k,b in c.bld.items():
            if k=='w103495743':continue
            self.add(b.g,'footing','625e54')
        # Keep these sight lines and construction sites open.
        self.noforest.extend([ax.rect(0,-28,45,184),ax.rect(0,-118,87,34),
                 school.rect(0,0,204,94),oriented(-1066,-320,45,32,-6),
                 Polygon([(454,-117),(582,-86),(613,-149),(522,-190),(455,-183)]),
                 s[1023929898].g,s[1528957969].g,open_lawn().buffer(1.4),
                 oriented(687,-304,94,144,-14),
                 oriented(964,-150,18,151,-6),
                 oriented(-616,-758,78,36,-6),
                 s[1228689191].g.convex_hull.buffer(5),s[1023544717].g.convex_hull.buffer(10),
                 s['r13705821'].g.convex_hull.buffer(3)])
    def nearby(self,region):
        for j in sorted(self.tree.query(region.buffer(25))):yield self.stack[j]

    def fieldmask(self):
        shape=(Y1-Y0,X1-X0)
        values=np.zeros(shape,'uint8')
        loc=(X0,Y1);unit=(1,-1)
        stamp(values,self.c.land,loc,unit,1)
        def poly(g,val=0,w=0):stamp(values,g,loc,unit,val,w)
        for m in self.stack:
            if m.kind not in ('grass','wood','residential','lawn','context'):poly(m.g,0,m.width)
        for f in self.c.water:
            poly(f.g.buffer(1.3))
        for f in self.c.bld.values():poly(f.g.buffer(2.75,quad_segs=2))
        for f in self.c.roads:
            if f.get('bridge')=='viaduct':poly(f.g,0,rdwidth(f)+4)
        for g in self.noforest:poly(g)
        # distances required by different crown sizes
        d=cv2.distanceTransform(values,cv2.DIST_L2,5)
        return d

    def maps(self):
        blocked=np.zeros((Y1-Y0,X1-X0),np.uint8)
        loc=(X0,Y1);unit=(1,-1)
        for f in self.c.bld.values():
            if f.id=='w103495743':continue
            stamp(blocked,f.g,loc,unit,255)
        wide=cv2.GaussianBlur(blocked,(0,0),6.5)
        narrow=cv2.GaussianBlur(blocked,(0,0),1.7)
        return 1-(wide.astype('f')*.38+narrow.astype('f')*.34)/255
