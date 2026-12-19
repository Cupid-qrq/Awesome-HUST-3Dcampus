"""Secondary exterior details and formal planting, in the same survey frame as the campus.
Reuses the tree system instead of baking individual trees into the courts.
"""
from wutong import *
from drape import surface
from gardens import leaf_film
from planting import VARIANTS

class Landscape:
    def __init__(self,g,meshes=True):
        self.g=g;self.R=rng(386185)
        self.instances=[];self.canopies=[]
        self.gl=BinaryGLTF('Courts, sheltered walks and soft landscape') if meshes else None
        self.buildings=shapely.union_all([f.g for f in g.c.bld.values()])
        self.outside=self.buildings.buffer(.38)
        shapely.prepare(self.outside)
    def mesh(self,id,name):
        return Mesh(name,layer='courts',feature=id,title=name) if self.gl else None
    def finish(self,m):
        if self.gl and m.tris:self.gl.mesh(m)
    def tree(self,x,y,h,t=0,scale=.93,z=None,keep=False):
        if shapely.contains_xy(self.outside,x,y) and not keep:return
        if z is None:z=self.g.z(x,y)-.085
        R=self.R
        if t!=9:
            for X,Y,H in self.canopies:
                if (X-x)**2+(Y-y)**2<min(4.,(H+h)*.246)**2:return
            self.canopies.append((x,y,h))
        self.instances.append((x,y,z,R.uniform(-pi,pi),h,scale*R.uniform(.92,1.08),R.uniform(.835,1.124),t*10+R.randrange(VARIANTS[t])))
    def bed(self,m,r,w,d,size=1.0,ht=.32,edge='958f81',tuft='577338',mode=0):
        # Low stone perimeter, turf, shrubs and an occasional wood-topped seat.
        if m:
            r.box(m,0,0,ht/2-.37,w,d,ht+.74,edge,'StoneGrain',base=False,meters=2.35)
            r.box(m,0,0,ht+.018,w-.29,d-.29,.055,'82965c','Turf',meters=2.8,base=False)
            if mode==2:seat(m,r.child(0,-d/2-.04),min(w*.8,4.55))
        if size<=0:return
        R=self.R
        n=max(2,round((w-.55)/(size*1.096)))
        count=max(1,min(3,round(d/1.53)))
        for j in range(count):
            for i in range(n):
                x=(i+.5-n*.5)*(w-.52)/n+R.uniform(-.15,.15)
                y=(j+.5-count*.5)*(d-.3)/count+R.uniform(-.091,.091)
                self.tree(*r.xy(x,y),R.uniform(.73,1.21)*size,9,1.07,r.z+ht-.016)
        if m and mode==1:
            r.box(m,0,0,ht+size*.39,w-.45,d-.42,size*.69,tuft,'HedgeGrain',meters=1.5,base=False)
    def patterned(self,m,r,w,d,dx,dy):
        r.box(m,0,0,-.086,w,d,.376,'c5bfaf','Paving',meters=3.34,base=False)
        for x in np.arange(-w/2,w/2+.02,dx):
            r.box(m,x,0,.115,.095,d,.032,'817d71',base=False)
        for y in np.arange(-d/2,d/2+.02,dy):
            r.box(m,0,y,.117,w,.146,.029,'999383',base=False)
    def wty(self):
        m=self.mesh('wutong','梧桐语 · 问学庭院')
        f=layout();R=self.R
        # Central court, the timber strips and plane-tree avenue on the north-south axis.
        if m:
            f.box(m,4,-9,-.13,217,83,.368,'b9b5ac','Paving',meters=3.2,base=False)
            f.box(m,-14.5,9.9,-.26,37.3,41.12,.731,'797a71','Paving',meters=2.8,base=False)
            for x,y,w,d in [(1.,-6.,9.1,8.84),(1.,13.68,8.4,33.3),(-26.,-13.27,16.,4.21)]:
                f.box(m,x,y,.112,w,d,.081,'706d60','Paving',meters=3.04,base=False)
            self.patterned(m,f.child(-13.16,-16.22),42,11.92,3.5,2.98)
            self.patterned(m,f.child(38.8,-.27),54.6,7.52,4.2,3.76)
            for x in [-101.7,-66.65,-39.12,11.55,42.81,82.12]:
                f.box(m,x,-9.3,.063,1.29,78.05,.062,'7f796f','Paving',meters=2.63,base=False)
            for yy in [-27.21,6.75]:
                f.box(m,-83.15,yy,.066,37.21,1.12,.053,'8e8878','Paving',meters=3.,base=False)
            # Reflecting pool with a light stone rim and small fountain basin.
            pool=f.child(-21.72,26.35,.121)
            for q,w,d in [(pool,22.9,9.13),(f.child(-20.94,3.06,.151),7.26,6.22)]:
                q.box(m,0,0,.162,w,d,.325,'c3bdb1','StoneGrain',meters=3.)
                q.box(m,0,0,.340,w-.48,d-.48,.028,'445758','Water',meters=3.7,base=False)
                for side in (-1,1):
                    q.box(m,0,side*(d*.5-.123),.395,w,.26,.189,'9e9b8c')
                    q.box(m,side*(w*.5-.121),0,.396,.26,d-.3,.192,'9e9b8c')
            for x in [-6.,0,6.]:
                pool.box(m,x,0,.41,.086,9.11,.102,'646b66',STEEL)
            for u in [-1.47,0,1.47]:
                for v in [-1.27,1.27]:
                    f.rod(m,(-20.94+u,3.06+v,.45),(-20.94+u,3.06+v,.61),.127,'807d70',n=9)
            # Open slatted shade canopy at the north side of the hall.
            for x in [-12.83,-9.97,-7.12]:
                for y in [-23.31,-19.12]:
                    f.box(m,x,y,1.9,.133,.133,3.81,'594c3d',STEEL)
                f.box(m,x,-21.21,3.75,.17,5.1,.285,'604d3a',STEEL)
            for y in np.arange(-23.65,-18.62,.325):
                f.box(m,-9.98,y,3.96,6.93,.128,.146,'91684b')
            for x in [-30.5,-25.4,-19.7,-14.3]:
                seat(m,f.child(x,18.88,.12),3.88)
                seat(m,f.child(x,8.31,.11,pi),3.17)
            # The entry sign faces south, toward South 1st Road.
            sign=f.child(-31.28,-45.67,.1)
            sign.box(m,0,0,.8,8.48,.59,1.87,'7c4027','Copper')
            sign.box(m,0,0,1.757,8.58,.64,.11,'74452b',STEEL)
            lettering(m,sign,'梧桐语问学中心',0,-.336,1.073,6.72,.655,'e6cb96',.041,'kai')
            lettering(m,sign,'WUTONGYU ACADEMIC EXCHANGE CENTRE',0,-.331,.51,6.71,.20,'ebdca6',.022,'sans',solid=False)
        # Slender green ribbons and individual tree grates.
        for sx in [-6.42,1.68]:
            self.bed(m,f.child(sx,10.4,0,pi*.5),39.8,3.76,0,.26)
            for t in np.arange(-7.3,30,7.66):
                self.tree(*f.xy(sx+R.uniform(-.25,.25),t),R.uniform(13.45,18.85),0,R.uniform(.83,1.06))
        for u,v,w,d in [
         (-85,3.7,29.6,5.91),(-79.2,-27.43,30.52,7.42),(-95.32,29.32,17.38,3.94),
         (-53.04,-31.2,16.23,3.41),(64.67,-26.25,20.94,3.04),(94.24,-28.5,26.77,4.0),
         (44.41,-29.04,3.46,37.88),(14.41,10.16,4.21,36.42),(41.,16.28,3.41,27.89),
         (23.,5.83,11.3,4.),(113.43,-1.86,9.63,3.06),(86.76,-9.31,8.74,2.04),
         (-80.,-51.26,35.77,2.5),(-107.2,-8.6,3.1,75.2),(-30.87,-36.22,3.2,13.2),
         (-72.44,30.44,19.22,1.96),(24.24,-51.24,20.86,2.45),(-86.5,8.56,18.,1.75),
         (14.52,-15.14,2.5,9.6),(-10.82,2.56,2.4,19.12)]:
            rot=pi*.5 if d>w else 0.
            self.bed(m,f.child(u,v,0,rot),max(w,d),min(w,d),.87 if min(w,d)<4 else 0,.255,mode=2)
            for t in np.arange(-max(d,w)*.5+2.5,max(d,w)*.5-1.06,6.45):
                a=u+t*cos(rot)+R.uniform(-.6,.6);b=v+t*sin(rot)+R.uniform(-.6,.6)
                self.tree(*f.xy(a,b),R.uniform(8.7,16.67),R.choice((0,1,0,0,1,6)),.913)
        for x,y in [(-29.6,15.61),(-22.55,15.61),(-15.25,15.61),(-29.12,9.77),(-15.41,8.9),
            (-30.21,-5.),(-13.33,-5.77),(22.,1.36),(33.,9.44),(35.,-26.7),(51.,.74),(75.,.45),
            (92.,-.17),(97.,-24.26),(82.,-35.25),(71.,-33.2),(32.,-32.),(-69.,25.7),(-103.,16.14)]:
            if m:f.box(m,x,y,.121,1.51,1.51,.059,'716657',STEEL,base=False)
            self.tree(*f.xy(x,y),R.uniform(9.1,15.15),0,.85)
        if m:
            for x,y in [(-84.,4.),(-84.,-27.38),(-20.25,-8.93),(-9.,-7.),(11.,7.4),(77.,-2.49),(91.,-23.49)]:
                for s in [-1,1]:seat(m,f.child(x+3.46*s,y,.132),3.94)
            for x,y in [(24.,-20.48),(29.,-20.16),(35.17,-29.),(35.6,-35.),(36.,-22.),(79.2,-22.)]:
                cafe_table(m,f.child(x,y,.09),x<36)
            for x in [-104,-66,-31.,7.5,42,83,119]:
                for y in [-45.21,-25.,.5,28.83]:
                    if not shapely.contains_xy(self.outside,*f.xy(x,y)):garden_light(m,f.child(x,y))
        self.finish(m)
    def western(self):
        m=self.mesh('w104635265','红色桁架 · 校史馆庭院')
        q=Frame(-868,-350,-.102,39.90)
        for side in (-1,1):
            for yy in [6.2,20.43]:
                a=q.child(16.17*side,yy)
                self.tree(*a.xy(),13.1 if yy<13 else 12.77,0,.85,z=q.z+.19)
            for xx,yy in [(32.4,29.43),(55.1,24.5),(71.88,5.82),(22.,-29.61),(38.,-28.66),(59.,-27.12)]:
                self.tree(*q.xy(xx*side,yy),self.R.uniform(10.5,16.22),1,.96)
            self.bed(m,q.child(8.56*side,24.1),14.23,1.44,.68,.205)
            self.bed(m,q.child(29.1*side,49.1),31.1,2.62,1.07,.244)
            if m:
                for xx in [8.64,19.64,31.56,42.61]:
                    a=q.child(xx*side,29.43,.21)
                    seat(m,a,2.42)
                for x in [7.1,19.8,36.72]:garden_light(m,q.child(side*x,24.11))
        if m:
            q.box(m,0,26.7,.192,62.5,6.38,.133,'bcae99','Paving',meters=3.21,base=False)
            # Grey joint bands and two paths in front of the long red gallery.
            for sx in [-1,1]:
                q.box(m,sx*20.36,13.19,.11,2.77,22.4,.28,'bdae97','Paving',meters=3.,base=False)
                q.box(m,sx*9.31,34.3,.178,.14,19.11,.17,'726553',base=False)
        self.finish(m)
        m=self.mesh('r20973247','图书馆 · 入口庭园')
        q=Frame(-1044.,-219.,-.096,37.9)
        # Sightline east from the main suspended portico, trees just outside the opening.
        for sign in [-1,1]:
            v=sign*22.32+1.11
            # Carriageway at x=49 is kept clear.
            self.bed(m,q.child(45.9,v,0,pi*.5),15.8,3.16,0,.22)
            for x,y,h in [(45.9,v-5.2,6.35),(45.72,v+4.9,6.17),(55.5,sign*19.,7.82),(54.9,sign*29.35,8.63)]:
                self.tree(*q.xy(x,y),h,1,.81)
            self.bed(m,q.child(55.7,v,0,pi*.5),17.1,3.23,.91,.21,mode=2)
            if m:
                for y in [sign*12.7,sign*27.4,sign*35.5]:
                    garden_light(m,q.child(57.68,y,.131))
                # Bollards in front of the broad steps.
                for i in [4,7.2,10.4]:
                    t=q.child(47.63,1.91+i*sign)
                    t.rod(m,(0,0,.133),(0,0,.77),.098,'8a8a7e',STEEL,10)
                    t.rod(m,(0,0,.56),(0,0,.62),.103,'d7bb83',STEEL,10)
        for x,y in [(-19.,-39.5),(-29.,-40.),(-34.,-43.),(-19.,-44.),(9.4,-39.),(15.,-41.)]:
            self.tree(*q.xy(x,y),7.4,6,.74)
        for x,y,w,d in [(-25.3,-40,19.,12.),(11.4,-39.5,12.,12.),(-24.,-7.8,23.,4.7),(-23.5,7.34,23.,4.42)]:
            self.bed(m,q.child(x,y),w,d,.74 if d<7 else .92,.27)
        for y in [-7.48,7.57]:
            for x in [-34.2,-25.,-15.7]:self.tree(*q.xy(x,y),9.67,6,.74)
        if m:
            for y in [-6.9,7.63]:
                for x in [-29.,-19.7]:seat(m,q.child(x,y,.29),4.13)
        self.finish(m)
    def eastern(self):
        m=self.mesh('w1023544717','东九楼 · 内院与门廊')
        f=Frame(406.,-139.,-.171,24.65)
        for y,x0 in [(47.2,-47.21),(3.22,-33.84),(-41.61,-52.61)]:
            for dy in [-5.92,5.11]:
                for x in [x0+7.3,x0+23.1]:
                    self.bed(m,f.child(x,y+dy),13.66,3.31,.89,.303,mode=2)
                    for a in [-4.0,3.62]:self.tree(*f.xy(x+a,y+dy),self.R.uniform(7.5,10.7),6 if a<0 else 1,.82)
            if m:
                for x in np.arange(x0,-3.,5.16):
                    f.box(m,x,y,.051,5.09,4.62,.135,'bdb3a2','Paving',meters=2.22,base=False)
                for x in [x0+1.45,x0+16.4,x0+30.85]:
                    garden_light(m,f.child(x,y+2.84))
                    garden_light(m,f.child(x,y-3.1))
        # Landscape on the flanks of the lake-facing entrance, not over its lettering.
        for sign in (-1,1):
            for x,y,h in [(59.4,47.,7.18),(52.,48.45,5.8),(41.,49.73,7.33),(67.,52.5,6.66)]:
                t=f.child(x+(2 if sign>0 else -4),y*sign)
                if not self.g.c.allwater.contains(Point(t.x,t.y)):
                    self.tree(t.x,t.y,h,1,.87)
            for y in [46.5,50.41]:
                f1=f.child(40.12,sign*y)
                self.bed(m,f1,11.62,1.91,.88,.31,mode=1)
            if m:
                for y in (26.5,40.5):
                    for j in range(2):
                        seat(m,f.child(39.6+3.8*j,sign*y,.114),3.12)
                for j in range(7):
                    f.box(m,17+2.7*j,sign*22.9,.127,.068,28,.015,'a19480',base=False)
        self.finish(m)
        m=self.mesh('w1228689191','计算机与人工智能大楼 · 连桥庭院')
        g=self.g
        for x,y,w,d,angle in [(689.8,-530.2,19.94,4.22,.366),(727.9,-531.6,19.,4.3,-.343),
              (678.77,-553.4,33.7,4.8,.37),(743.6,-563.4,31.67,4.42,-.367),
              (649.,-465.,32.,5.6,.134),(665.52,-483.46,23.72,5.15,.28),(728.,-462.,19.68,4.03,.35)]:
            t=Frame(x,y,angle,g.z(x,y))
            self.bed(m,t,w,d,1.,.29,mode=2)
            for x1 in np.linspace(-w*.5+1.96,w*.5-1.96,max(2,round(w/7.3))):
                self.tree(*t.xy(x1,0),self.R.uniform(5.69,9.72),self.R.choice([1,6,6]),.82)
        self.finish(m)
        m=self.mesh('r13705821','光电信息大楼 · 内庭')
        p=g.c.bld['r13705821'].g
        for ring in p.interiors:
            plot=Polygon(ring).buffer(-2.67)
            if plot.area<10:continue
            a=plot.representative_point()
            if m:
                m.extrude(plot,22.46,23.36,'9b9888',DEF,'80924f','Turf',base=False,scale=2.1)
                f=Frame(a.x,a.y,.31,23.36)
                slab=plot.intersection(f.rect(0,0,34,2.5).union(f.rect(0,0,2.5,60)))
                m.flat(slab,23.375,'ccbfaa','Paving',3.5)
            for i in range(140):
                x=self.R.uniform(plot.bounds[0],plot.bounds[2]);y=self.R.uniform(plot.bounds[1],plot.bounds[3])
                if plot.contains(Point(x,y)):
                    self.tree(x,y,self.R.uniform(6.1,11.31) if i%4==0 else self.R.uniform(.75,1.55),6 if i%4==0 else 9,.86,z=23.28)
        self.finish(m)
    def design(self):
        self.wty();self.western();self.eastern()
    def apply(self,grove):
        self.design()
        grove.scatter.extend(self.instances)
        grove.counts['courtyard']=len(self.instances)
    def save(self):
        self.design()
        self.gl.write(OUT/'extras.glb')
        print('Courtyard plants',len(self.instances),len(self.canopies))
def seat(m,f,w):
    f.box(m,0,0,.231,w-.19,.513,.38,'5f6154',STEEL,base=False)
    for j in range(6):
        f.box(m,0,(j-2.5)*.109,.502,w,.096,.14,'995d3d' if j%3 else 'a36d47')
    for i in [-.38,.38]:f.box(m,w*i,0,.187,.133,.547,.412,'383c37',STEEL)
def garden_light(m,f):
    f.box(m,0,0,.327,.32,.32,.767,'724434',STEEL)
    f.box(m,0,0,.82,.288,.288,.303,'ded7c3','Lamp')
    f.box(m,0,0,1.,.36,.36,.074,'524635',STEEL)
    for j in [-1,1]:
        for k in [-1,1]:f.box(m,.134*j,.134*k,.82,.029,.029,.31,SLATE,STEEL)
def cafe_table(m,f,umbrella=False):
    f.rod(m,(0,0,.07),(0,0,.75),.056,'574f41',STEEL,8)
    f.rod(m,(0,0,.72),(0,0,.80),.591,'795239',DEF,16)
    for j in range(4):
        r=f.child(a=j*pi*.5)
        r.box(m,0,-.927,.448,.46,.462,.078,'925f43')
        for side in [-1,1]:
            for s in [-1,1]:
                r.box(m,.195*side,-.927+s*.185,.225,.056,.047,.441,'333b39',STEEL)
        r.box(m,0,-1.16,.691,.482,.063,.42,'7d5133')
    if not umbrella:return
    f.rod(m,(0,0,.76),(0,0,2.97),.031,'9a9689',STEEL,6)
    for i in range(8):
        a=i*pi/4.0;b=(i+1)*pi/4.
        u=f.p(1.394*cos(a),1.394*sin(a),2.28);v=f.p(1.394*cos(b),1.394*sin(b),2.28)
        m.face([u,v,f.p(0,0,2.93)],'226357' if i%2 else '386b51')
        m.face([v,u,f.p(0,0,2.915)],'41684c')
        m.beam(u,f.p(0,0,2.94),.024,.024,'e2ded1',STEEL,False)
        m.quad((*u[:2],2.11),(*v[:2],2.11),v,u,'285847',DEF)
if __name__=='__main__':Landscape(ground()).save()
