"""Reusable street furniture. All templates face local +Y and stand at z=0.
Blender and the browser consume the same prototype/transform inventory.
"""
from architecture import *
from scipy.spatial.transform import Rotation
from collections import defaultdict
from PIL import Image,ImageDraw
from inscriptions import identity
from math import atan
from shapely.affinity import scale
from scipy.ndimage import gaussian_filter
from shapely.geometry import Polygon

PAPER='e6e4d7'
TYRE='27272a'
RIM='a9adae'
LENS='243a44'
POST='5c6a68'
VERDE='34614e'
BIKES=[('f0c041','f5aa17'),('669caa','3c869d'),('4c5253','303339'),('b75343','602f28'),('e2dfc6','80928b')]
PAINT=['dfddd1','f3f2ec','b4bfbe','313c45','64717a','a3aaac','384555','8d3934','c4b6a2','e8eae8']
ROOTF=Frame(0,0)

def wheel(m,f,r,tire=.05,disc=False,spokes=7):
    hub='8c979b'
    if disc:
        f.rod(m,(-tire,0,0),(tire,0,0),r,TYRE,DEF,14)
        for side in [-1,1]:
            f.rod(m,(tire*side,0,0),((tire+.012)*side,0,0),r*.61,hub,STEEL,12)
            f.rod(m,((tire+.014)*side,0,0),((tire+.023)*side,0,0),r*.22,'586469',STEEL,9)
            for j in range(spokes):
                a=j*TWO_PI/spokes
                f.beam(m,((tire+.013)*side,.052*cos(a),.052*sin(a)),
                         ((tire+.014)*side,r*.51*cos(a),r*.51*sin(a)),.033,.026,'424d55',STEEL,ends=False)
    else:
        points=[f.p(0.,cos(a)*r,sin(a)*r)for a in np.linspace(0,TWO_PI,19)]
        m.path(points,tire,tire,TYRE,DEF)
        for j in range(spokes):
            a=j*pi/spokes
            f.beam(m,(0,-r*cos(a),-r*sin(a)),(0,r*cos(a),r*sin(a)),.008,.008,hub,STEEL,ends=False)
        f.rod(m,(-.065,0,0),(.065,0,0),.032,hub,STEEL,6)

def chassis(m,w,l,lo,hi,col):
    f=ROOTF
    # A sequence of superellipses in section rounds the bumper corners.
    ends=[]
    for z,x,y in [(lo,w*.87,l*.94),(lo+.1,w*.99,l*.99),(hi-.16,w,l),(hi,w*.96,l*.94)]:
        row=[]
        for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            u=(sx*.5*x,sy*.401*y,z);v=(sx*.398*x,sy*.5*y,z)
            if sx*sy>0:row.extend([u,v])
            else:row.extend([v,u])
        ends.append(row)
    for k,(aa,bb) in enumerate(zip(ends,ends[1:])):
        color='505558' if k==0 else col
        for j in range(8):m.quad(aa[j-1],aa[j],bb[j],bb[j-1],color,STEEL)
    m.face(ends[-1],col,STEEL);m.face(ends[0][::-1],TYRE,DEF)

def car(m,number=0,suv=False):
    # Four wheels with separate hubs, paint, dark glazing, interior pillars, roof,
    # grille, lamps and blank plates. No registration imagery or people.
    col=PAINT[number%len(PAINT)]
    f=ROOTF;w=1.89 if suv else 1.803;l=4.65 if suv else 4.56;belt=.972 if suv else .887
    chassis(m,w,l,.19,belt,col)
    bottom=[(-w*.469,-l*.384,belt-.022),(w*.469,-l*.384,belt-.022),(w*.469,l*.267,belt-.022),(-w*.469,l*.267,belt-.022)]
    front=.618;back=-1.44 if suv else -.89
    roof=1.672 if suv else 1.48
    upper=[(-w*.398,back,roof),(w*.398,back,roof),(w*.398,front,roof),(-w*.398,front,roof)]
    for j in range(4):
        m.quad(bottom[j-1],bottom[j],upper[j],upper[j-1],LENS,GLASS)
        m.beam(bottom[j],upper[j],.123,.109,col,STEEL)
    m.face(upper,col,STEEL)
    f.box(m,0.,(front+back)*.5,roof+.018,w*.79,front-back,.066,col,STEEL,base=False)
    if number in (1,2,6,8):f.box(m,0,-.16,roof+.053,1.25,.754,.015,'36434a',GLASS,base=False)
    for side in (-1,1):
        x=side*w*.48
        for y in [-1.417,1.438]:
            wheel(m,f.child(x*.961,y,.348),.353,.119,True)
            # Top half of the wheel arch is picked out with body trim.
            aa=[f.p(x*1.042,y+.391*cos(a),.342+.391*sin(a)) for a in np.linspace(0,pi,9)]
            m.path(aa,.039,.036,col,STEEL)
        for y in [-.211,-.99 if suv else -.81]:
            f.beam(m,(x,y,belt-.031),(x*.84,y+.031,roof),.082,.082,'4b5554',STEEL)
            f.box(m,x*1.052,y,belt-.181,.043,.189,.042,RIM,STEEL)
        for y in (-1.03,.117,.918):
            f.box(m,side*(w*.5+.004),y,.559,.017,.015,.51,tint(col,.71),STEEL)
        f.box(m,side*.982,.877,belt+.046,.248,.158,.132,col,STEEL)
        f.box(m,0,side*l*.51,belt-.36,.43,.039,.151,'56798e' if number%3 else '5a987e')
        for j in [-1,1]:
            f.box(m,j*.531,side*l*.49,belt-.178,.449,.09,.145,'e6e8dc' if side>0 else 'ae3026',STEEL)
        if suv:
            f.box(m,side*.628,-.56,roof+.099,.047,1.78,.071,'717879',STEEL)
    f.box(m,0,l*.495,.464,1.01,.074,.23,'334044',STEEL)
    f.box(m,0,l*.48,belt-.12,.61,.069,.164,'414444',STEEL)

def bus(m):
    f=ROOTF
    # A small white campus electric shuttle with a blue-green lower stripe.
    chassis(m,2.1,5.81,.138,1.01,'efede5')
    f.box(m,0,-.18,1.575,2.031,5.19,1.416,'33484e',GLASS)
    f.box(m,0,-.208,2.322,2.12,5.32,.183,'eeede4')
    f.box(m,0,-.913,2.506,1.46,1.87,.241,'dfdcd4')
    for k in range(5):
        f.box(m,0,-.913+(k-2)*.271,2.636,1.07,.089,.039,'a1a7a5',STEEL,base=False)
    for side in [-1,1]:
        for y in [-1.95,1.78]:wheel(m,f.child(1.01*side,y,.357),.354,.134,True)
        for y in np.linspace(-2.7,2.34,8):
            f.box(m,side*1.024,y,1.61,.094,.068,1.49,'c4c7be',STEEL)
        f.box(m,side*1.013,-.184,1.1,.061,5.11,.063,'616c6a')
        f.box(m,side*1.061,-.06,.59,.082,4.59,.165,'397681')
        q=f.child(side*1.081,-.08,0,pi*.5*side)
        q.box(m,0,-.011,.86,3.25,.055,.336,'e9e9e2')
        lettering(m,q,'华中科技大学',0,-.059,.861,2.17,.27,'254e59',.017,'kai',.127,solid=False)
        for y in [1.275,-1.1]:
            f.box(m,1.04*side,y,1.97,.024,.558,.142,'678087',GLASS)
        f.box(m,side*.679,2.782,.69,.474,.163,.214,'dcdab9',STEEL)
        f.box(m,side*.719,-2.89,.76,.407,.109,.148,'aa362c',STEEL)
        f.beam(m,(side*.97,2.29,1.95),(side*1.33,2.39,1.91),.075,.075,'717d7b')
        f.box(m,side*1.29,2.37,1.74,.137,.172,.307,'626965')
    q=f.child(a=pi)
    f.quad(m,[(-1.02,2.49,1.),(-1.02,2.4,2.31),(1.02,2.4,2.31),(1.02,2.49,1.)],'436471',GLASS)
    f.box(m,0,2.445,2.13,1.78,.134,.284,'1f2f34')
    lettering(m,q,'校园循环车',0,-2.531,2.132,1.29,.206,'edc871',.009,'hei',.09,solid=False)
    for side in [-1,1]:
        f.beam(m,(side*.593,2.516,1.1),(side*.523-.319,2.53,1.58),.033,.037,'242e33')
    f.box(m,0,2.94,.38,.41,.04,.147,'5e8c64')

def bike(m,i):
    fr=ROOTF
    col,paint=BIKES[i%len(BIKES)]
    for d in (-.527,.527):
        wheel(m,fr.child(0,d,.331),.316,.047,False,5)
    # Broad downtube and step-through frame with saddle, brakes and basket.
    for a,b,r,c in [((0,-.527,.334),(0,-.046,.302),.039,paint),((0,-.527,.334),(0,-.157,.713),.036,paint),
        ((0,-.09,.289),(0,-.185,.881),.052,col),((0,-.104,.416),(0,.412,.658),.082,paint),
        ((0,.519,.335),(0,.325,1.065),.047,col),((-.241,.332,1.05),(.241,.332,1.05),.037,POST)]:
        fr.beam(m,a,b,r,r,c,STEEL,ends=False)
    for side in (-1,1):
        fr.beam(m,(side*.21,.35,1.05),(side*.243,.235,1.03),.041,.046,'464b47',ends=False)
        fr.box(m,side*.116,-.032,.318+.089*side,.129,.079,.034,'62645c',STEEL)
        fr.beam(m,(side*.05,-.04,.314),(side*.11,-.05,.323+.089*side),.027,.027,'878783',ends=False)
    fr.box(m,0,-.214,.878,.216,.268,.079,'393d37')
    fr.box(m,0,.538,.812,.383,.274,.048,'70776b',STEEL)
    fr.box(m,0,.537,.935,.382,.279,.204,'626456','FenceNet',base=False,top=False)
    fr.box(m,0,-.483,.738,.228,.422,.074,col,STEEL)
    fr.rod(m,(-.043,-.04,.311),(.043,-.04,.311),.106,'5a605c',STEEL,8)
    fr.beam(m,(0,-.375,.38),(.136,-.387,.018),.028,.028,'5e645e',STEEL,ends=False)

def moped(m,i):
    e=ROOTF;col=PAINT[i%len(PAINT)]
    for y in [-.57,.593]:wheel(m,e.child(0,y,.252),.247,.072,True,4)
    e.box(m,0,-.012,.269,.534,1.07,.166,'454944')
    e.box(m,0,-.366,.491,.462,.596,.412,col,STEEL)
    e.beam(m,(0,.281,.26),(0,.554,.923),.374,.214,col,STEEL)
    e.box(m,0,-.354,.757,.49,.702,.133,'343a3a')
    e.box(m,0,.471,1.043,.722,.137,.133,'4e5455',STEEL)
    e.box(m,0,.586,1.06,.258,.127,.145,'e6e1cd',STEEL)
    e.box(m,0,-.654,.592,.367,.095,.123,'be4337',STEEL)
    e.box(m,0,-.692,.863,.416,.28,.213,col,STEEL)
    for j in [-1,1]:
        e.beam(m,(.282*j,.492,1.05),(.342*j,.464,1.217),.03,.03,RIM,STEEL)
        e.box(m,.342*j,.462,1.27,.121,.067,.103,RIM,STEEL)

def bench(m):
    e=ROOTF
    for i in range(6):
        e.box(m,0,(i-2.51)*.093,.462,1.91,.081,.063,'926343')
    for i in range(4):e.box(m,0,-.223-.021*i,.57+i*.108,1.91,.053,.087,'94674c')
    for sign in [-1,1]:
        for y in [-.182,.188]:e.box(m,sign*.763,y,.22,.085,.105,.424,POST,STEEL)
        e.box(m,.763*sign,0,.408,.114,.561,.081,POST,STEEL)
        e.beam(m,(.763*sign,-.188,.318),(.763*sign,-.307,.958),.068,.071,POST,STEEL)

def bin_pair(m):
    e=ROOTF
    for i in [-1,1]:
        x=i*.289
        e.box(m,x,0,.47,.53,.439,.86,'5f7873' if i<0 else '777c7e',STEEL)
        e.box(m,x,0,.94,.54,.454,.135,'396e78' if i<0 else '525e63',STEEL)
        e.box(m,x,0,1.01,.388,.24,.026,'2a3536',DEF)
        for side in (-1,1):e.box(m,x,side*.242,.724,.292,.011,.153,'d4e1d6')
    for i in [-1,1]:e.box(m,.563*i,0,.629,.051,.236,1.19,'717c79',STEEL)
    e.box(m,0,0,1.212,1.224,.567,.092,'858d80',STEEL)

def lamp(m,n):
    f=ROOTF
    if n<2:
        h=8.51 if n==0 else 6.52
        c='b5b8b2' if not n else '536361'
        f.rod(m,(0,0,-.121),(0,0,.538),.153,'677775',STEEL,7,r2=.118)
        f.rod(m,(0,0,.38),(0,0,h-.21),.092,c,STEEL,8,r2=.047)
        f.beam(m,(0,0,h-.296),(0,.62,h+.117),.117,.093,c,STEEL)
        f.beam(m,(0,.62,h+.117),(0,1.87,h+.296),.088,.089,c,STEEL)
        f.box(m,0,1.88,h+.233,.326,.968,.124,c,STEEL)
        f.box(m,0,1.931,h+.156,.253,.756,.067,'f8efd4','Lamp')
        f.box(m,0,0,.19,.282,.282,.288,'aba690')
    elif n==2:
        f.rod(m,(0,0,-.11),(0,0,3.79),.082,POST,STEEL,7,r2=.051)
        f.rod(m,(0,0,3.59),(0,0,3.82),.143,POST,STEEL,8,r2=.242)
        f.rod(m,(0,0,3.81),(0,0,4.06),.201,'f7ecd5','Lamp',10,r2=.266)
        f.rod(m,(0,0,4.01),(0,0,4.18),.394,'3e5251',STEEL,9,r2=.067)
    elif n==3:
        f.rod(m,(0,0,-.05),(0,0,.71),.081,'515854',STEEL,8)
        f.rod(m,(0,0,.64),(0,0,.704),.084,'ebd3a3','Lamp',8)
    else:
        f.rod(m,(0,0,-.17),(0,0,.757),.108,'939b98',STEEL,8)
        f.rod(m,(0,0,.54),(0,0,.624),.116,'d5b354',STEEL,8)

def flag_board(m,shade=0):
    q=ROOTF
    q.box(m,0,0,1.32,1.524,.121,2.29,'514a3e')
    for v in [-1,1]:
        q.box(m,.815*v,0,1.321,.108,.168,2.724,'766955',STEEL)
    q.box(m,0,0,2.61,1.91,.404,.129,'716e61')
    q.plane(m,0,-.082,1.38,1.39,1.932,'ede6d8')
    q.plane(m,0,-.088,2.161,1.39,.38,['586f58','953f2c','7d745f'][shade%3])
    q.plane(m,0,-.091,1.61,1.13,.477,'83a689')
    for j in range(9):q.plane(m,0,-.093,.57+j*.083,1.12,.032,'918c72')
    lettering(m,q,['校园导览','喻园资讯','森林大学'][shade%3],0,-.092,2.168,1.023,.202,'f7f5e7',.014,'hei',.16,solid=False)

class InstanceBook:
    """A single source of local transforms for Blender and glTF."""
    def __init__(self):
        self.kit={};self.points=defaultdict(list);self.code={}
    def register(self,key,title,fun,*args,group='street',maxdist=320.):
        if key in self.kit:return
        self.code[key]=i=len(self.code)
        mesh=Mesh(title,layer='objects',group=group,form=i,asset=key,title=title,range=maxdist)
        fun(mesh,*args)
        self.kit[key]=mesh
    def place(self,key,x,y,z,yaw=0,sc=1.,rx=0.,ry=0.):
        if isinstance(sc,(int,float,np.number)):sc=(sc,)*3
        self.points[key].append((x,y,z,rx,ry,yaw,*sc,self.code[key]))
    def save(self,name):
        gl=BinaryGLTF(name+' · gpu instances')
        src=BinaryGLTF(name+' · source forms')
        matrix=[];info={};total=0
        for key,arr in self.points.items():
            if not arr:continue
            data=np.asarray(arr,dtype='<f4').reshape(-1,10)
            m=self.kit[key]
            matrix.append(data)
            rot=Rotation.from_euler('xyz',data[:,3:6]).as_quat()
            rot=rot[:,[0,2,1,3]];rot[:,2]*=-1
            xyz=data[:,[0,2,1]];xyz[:,2]*=-1
            gl.mesh(m,dict(TRANSLATION=xyz.astype('f'),ROTATION=rot.astype('f'),SCALE=data[:,[6,8,7]].astype('f')))
            src.mesh(m)
            info[key]=dict(count=len(data),form=self.code[key],triangles=m.tris,title=m.name,group=m.props['group'])
            total+=m.tris*len(data)
        gl.write(OUT/(name+'.glb'))
        src.write(WORK/(name+'_library.glb'))
        np.concatenate(matrix).astype('<f4').tofile(WORK/(name+'_layout.bin'))
        (OUT/(name+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf-8')
        print(name,'instances',sum(len(v) for v in matrix),'equivalent triangles',total,flush=True)
def setup():
    lib=InstanceBook()
    for i in range(len(PAINT)):
        lib.register('car'+str(i),'汽车 · '+str(i+1),car,i,i in (2,4,8),group='vehicle',maxdist=670.)
    for i in range(5):
        lib.register('bike'+str(i),'自行车 · '+str(i+1),bike,i,group='cycle',maxdist=235.)
        lib.register('lamp'+str(i),['干道路灯','支路路灯','庭院灯','草坪灯','车止柱'][i],lamp,i,maxdist=460 if i<2 else 229)
    for i in range(3):
        lib.register('moped'+str(i),'电动车 · '+str(i+1),moped,i,group='cycle',maxdist=238.)
        lib.register('board'+str(i),'公告栏 · '+str(i+1),flag_board,i,maxdist=240)
    lib.register('bus','校园循环车',bus,group='vehicle',maxdist=860.)
    lib.register('bench','休憩座椅',bench,maxdist=221.)
    lib.register('bins','分类垃圾箱',bin_pair,maxdist=193.)
    return lib
