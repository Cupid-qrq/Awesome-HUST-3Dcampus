"""梧桐语问学中心. A shared local frame for fourteen connected courts and pavilions.
The white one-storey additions are kept distinct from the old red-brick wings.
See HUST's January 2019 account and the plan reproduced there.
"""
from west import *

def layout(h=39.25):return Frame(-621.,-32.,-.1003,h)
CORNICE='dfdccb'
GRAPHITE='272c2d'
SLATE='384042'

def fence(m,r,w,z=0,h=1.05,solid=False):
    if solid:
        r.box(m,0,0,z+h*.32,w,.16,h*.64,'d6d4cb',base=False)
    n=max(2,int(w/1.56))
    for x in np.linspace(-w*.5,w*.5,n+1):
        r.box(m,x,0,z+h*.5,.06,.065,h,GRAPHITE,STEEL,base=False,top=False)
    for dy,h0 in [(.06,.1),(.07,.65),(.105,1.)]:
        r.box(m,0,0,z+h*h0,w+.085,dy,dy*.87,GRAPHITE,STEEL,base=False)

def cube(m,r,w,d,h=3.86,deck=True,entry=False):
    # The glazed entrance vestibule has a walkable terrace on its flat roof.
    r.box(m,0,0,-.19,w+.29,d+.29,1.,'b5afa4','StoneGrain',meters=3.4,base=False)
    r.box(m,0,0,h*.5+.09,w,d,h-.4,'263737',GLASS,base=False,top=False)
    for j,(l,u) in enumerate([(w,d),(d,w),(w,d),(d,w)]):
        e=r.child(a=j*pi*.5).child(0,-u*.5-.025)
        n=max(2,round(l/1.32))
        for x in np.linspace(-l*.5+.02,l*.5-.02,n+1):
            e.box(m,x,-.03,h*.5,.071,.105,h-.07,GRAPHITE,STEEL,base=False,top=False,faces=(0,1,3))
        for zz in [.37,h-.65]:e.box(m,0,-.075,zz,l,.087,.082,GRAPHITE,STEEL,base=False)
        if entry and j==0:
            e.box(m,0,-.29,h-.61,3.68,.76,.12,GRAPHITE,STEEL)
            door(m,e.child(0,-.11,.293),3.15,h-.93,'394441','292926',4)
            stair(m,e,0,-.26,.06,4.42,.24,2,.42,'bdb7ab')
        if deck:fence(m,e.child(y=.137),l-.18,h+.105,1.,solid=j==3)
    r.box(m,0,0,h-.045,w+.25,d+.25,.282,'e2e0d7' if deck else '323737',base=False)
    r.box(m,0,0,h+.107,w-.13,d-.13,.038,'858079','Paving',meters=3.61,base=False)

def sash(m,e,cx,z,w,h,R,split=2):
    # Offset reveals and sill so that even grazing sunlight catches the opening.
    r=e.child(cx,0,z)
    r.box(m,0,-.057,0,w+.19,.159,h+.19,'573932',base=False)
    r.plane(m,0,-.146,0,w,h,R.choice(['273636','435250','3a4947','32403e','344143']),GLASS)
    for xx in np.linspace(-w*.5,w*.5,split+1):
        r.box(m,xx,-.164,0,.066,.057,h+.06,GRAPHITE,STEEL,base=False,top=False,faces=(0,1,3))
    for t in ([-.49,.24,.49] if h>1.36 else [-.49,.49]):
        r.box(m,0,-.169,h*t,w+.08,.044,.059,GRAPHITE,STEEL,base=False)
    r.box(m,0,-.158,-h*.5-.11,w+.4,.324,.168,'c1beb3',DEF)
    r.box(m,0,-.05,h*.5+.14,w+.28,.12,.22,'9d4a36','Brick',base=False,meters=1.81)
def cottage(m,r,w,d,R,ends=True,rows=2,col='ab523c',tile='ac5338',entry=False,wing=False):
    h=7.36 if not wing else 7.395
    rise=max(1.24,min(2.96,.214*d))
    r.box(m,0,0,-.25,w+.18,d+.18,2.25,'b9b8b2','StoneGrain',base=False,meters=3)
    r.box(m,0,0,h*.5+.32,w,d,h-.685,col,'Brick',meters=3.05,base=False,top=False)
    r.box(m,0,0,h-.156,w+.21,d+.21,.27,'934935',base=False)
    hip(m,r,w,d,h,rise,tile,'gable',col,eave=.31)
    for s in [-1,1]:
        for side in (-1,1):
            r.beam(m,(s*(w/2+.323),side*(d/2+.325),h-.055),(s*(w/2+.323),0,h+rise+.04),.222,.236,CORNICE)
            r.rod(m,(s*(w/2-.36),side*(d*.5+.087),.19),(s*(w/2-.36),side*(d*.5+.087),h-.29),.069,SLATE,n=6)
            r.rod(m,(s*(w/2-.36),side*(d*.5+.087),h-.29),(s*(w/2-.36),side*(d*.5+.332),h),.071,SLATE,n=6)
        r.box(m,0,s*(d*.5+.251),h-.171,w+.76,.162,.245,CORNICE)
        r.rod(m,(-w*.5-.27,s*(d*.5+.338),h+.015),(w*.5+.27,s*(d*.5+.338),h+.015),.104,GRAPHITE,n=7)
    for j,(l,u) in enumerate([(w,d),(d,w),(w,d),(d,w)]):
        e=r.child(a=j*pi*.5).child(0,-u*.5)
        n=max(2,round(l/3.18))
        narrow=j%2==1 and ends
        if narrow and l<11.3:n=2
        wi=min(l/n*.47,1.83)
        for k in range(n):
            x=(k+.5-n*.5)*l/n
            for floor in range(rows):
                if j==0 and entry and abs(x)<2.55 and floor==0:continue
                if narrow:
                    sash(m,e,x*.8,2.09+floor*3.55,wi,.91,R,2)
                else:sash(m,e,x,2.24+floor*3.45,wi,1.85,R,2)
        if narrow:e.plane(m,0,-.035,h-.49,.82,.37,'44312b')
        if j==0 and entry:
            door(m,e.child(0,-.1,.44),2.05,2.64,'37291f','413127',2,True)
            stair(m,e,0,-.29,.054,3.2,.39,3,.4,'aca69b')
            hip(m,e.child(0,-.81),2.87,1.48,3.14,.54,tile,'gable',col,eave=.09)
            for x in [-1.18,1.18]:e.box(m,x,-.935,1.79,.13,.13,2.78,'423331',STEEL)
            e.box(m,-1.81,-.127,2.26,.89,.139,.394,'214b6b')
def terrace_stair(m,f,w=1.89,z=3.97):
    stair(m,f,0,0,.08,w,z-.08,23,.255,'696960',rails=True,base=.085)
    f.box(m,0,.51,z-.12,w,1.15,.23,'464948',STEEL)
    for s in [-1,1]:f.beam(m,(s*w*.5,.4,z),(s*w*.5,-5.88,.28),.13,.28,GRAPHITE,STEEL)
def entrance_plate(m,f,name):
    f.box(m,0,0,2.95,2.54,.112,.52,'273d4a',STEEL)
    lettering(m,f,name,0,-.074,2.96,2.19,.31,'e3debe',.022,'hei',solid=False)

def auditorium(m,b,f,g):
    q=layout(b.ground).child(-49.88,-11.78,0,pi/2)
    # The map outline includes the covered entrance walk to the north.
    # The enclosed hall sits south of it. Its eastern facade opens on the garden.
    q.box(m,0,0,.26,28.51,19.49,1.82,'beb9aa','StoneGrain',meters=4.3)
    q.box(m,0,.7,5.78,26.93,16.81,9.16,'574e45','StoneGrain',meters=6.4)
    for j,(w,d) in enumerate([(27.32,17.66),(17.66,27.32),(27.32,17.66),(17.66,27.32)]):
        e=q.child(a=j*pi/2).child(0,-d*.5)
        panel_grid(m,e.child(0,-.05,1.12),w,8.91,round(w/2.51),1,.205,.56,'4a4b49','4d5b5b',.32)
        for xx in np.linspace(-w*.5+.31,w*.5-.31,round(w/2.51)+1):
            e.box(m,xx,-.51,5.76,.25,1.,9.15,'635a50',STEEL)
        for xx in np.linspace(-w*.5-.26,w*.5+.26,5):
            e.rod(m,(xx,-2.37,-.29),(xx,-2.37,10.37),.245,'848079',DEF,10)
    q.box(m,0,0,10.42,30.96,23.7,.63,'c2c5bd','StoneGrain',meters=4.1)
    q.box(m,0,0,10.80,31.14,23.86,.29,'deded6')
    q.box(m,0,0,10.98,30.07,22.81,.105,'8d9491',ROOF,meters=5.1)
    q.box(m,0,1.,11.39,24.,12.,.72,'b4b7af',ROOF,meters=4.)
    for a in [-2.,2.]:plant(m,q,a,1.15,11.758,2.38,8.,.52,'sky')
    for x in [-9.2,9.2]:plant(m,q,x,1.22,11.758,2.8,3.66,1.01)
    q.box(m,0,-10.96,.59,28.4,5.6,1.24,'bab7ac','Paving',meters=3.)
    stair(m,q,0,-13.7,.055,10.42,1.166,8,.389,'b6b2a6',True)
    door(m,q.child(0,-9.583,1.23),6.16,3.46,'3f4143','282b2c',5)
    lettering(m,q,'明德报告厅',0,-11.88,10.47,5.14,.724,'4a3a2e',.053,'kai')
    for dx in [-9.42,9.42]:
        q.box(m,dx,-12.67,1.38,7.65,1.11,.45,'7f7665')
        q.box(m,dx,-12.67,1.74,7.08,.94,.62,'667c37','HedgeGrain',meters=2.)
    # Northern public walkway, with an open central slot and planted steps.
    t=layout(b.ground).child(-49.95,11.4)
    for side in [-1,1]:
        t.box(m,side*10.76,0,4.19,3.2,20.13,.285,'c7c8c1')
        for y in [-9.47,-4.73,0.,4.72,9.47]:
            t.box(m,side*10.76,y,2.,.24,.265,4.24,'55564e',STEEL)
        t.box(m,0,side*8.86,4.188,18.47,2.29,.286,'cfcec4')
    t.box(m,0,0,.14,22.77,19.2,.33,'bcbaae','Paving',meters=4.39)
    for x in (-5.9,5.9):
        t.box(m,x,0,.54,2.86,12.2,.48,'94958d')
        t.box(m,x,0,.96,2.49,11.78,.46,'546a3d','HedgeGrain',meters=1.6)
def restaurant(m,b,f,g):
    x,y,w,d,a=fitrect(f.g)
    r=Frame(x,y,a,b.ground)
    R=rng(f.id)
    facade(m,f.g,r.z,r.z+12.23,3,'cream',R,2,allow_doors=False)
    flatroof(m,f.g,r.z+12.23,'a09a8c','d0c6af',ROOF,1,parapet=.61)
    plant_roof(m,f.g,r.z+12.29,'cream',R,2)
    core=r.child(6,-d/2-.32)
    panel_grid(m,core,23.38,12.08,10,3,.281,.51,'cac6b8','3a5658',.293,True)
    deep_portal(m,core.child(0,-.23),11.34,.483,4.27,3.1,3,'dedbca')
    core.box(m,0,-3.4,5.54,13.2,.336,1.71,'504437')
    lettering(m,core,'梧桐语教师餐厅',0,-3.61,5.76,9.3,.9,'dbc687',.069,'kai')
    lettering(m,core,'WUTONGYU TEACHERS RESTAURANT',0,-3.64,4.99,10.02,.25,'ddd4aa',.026,'sans',solid=False)
    for x in (-7.,7.):core.box(m,x,-2.95,6.24,.53,.53,12.48,'873b2b',STEEL)
def wutong(m,b,f,g):
    q=layout(b.ground)
    if f.id=='w103802597':return auditorium(m,b,f,g)
    if f.id=='w103801721':return restaurant(m,b,f,g)
    R=rng(f.id)
    n=int(f.id[1:])-1023153300
    if n in (67,68):
        x,y=(-84.75,14.72) if n==67 else (-84.94,-15.93)
        r=q.child(x,y)
        cottage(m,r,32.11,5.89,R,entry=True)
        for side in [-1,1]:
            cottage(m,r.child(side*6.995,6.796,0,pi/2),8.93,7.42,R,wing=True)
            cube(m,r.child(side*13.25,5.97),5.13,6.05,entry=False)
        cube(m,r.child(0,6.03,0,pi),6.51,6.43,entry=True)
        terrace_stair(m,r.child(-15.1,4.2,0,pi))
        entrance_plate(m,r.child(2.98,-3.054),b.name)
    if n in (70,71,76,77):
        x,y={70:(-92.35,-43.4),71:(-52.33,-43.7),76:(28.55,-14.62),77:(29.06,19.29)}[n]
        r=q.child(x,y)
        cottage(m,r,19.11,9.31,R,entry=True)
        cottage(m,r.child(0,6.51,0,pi*.5),6.13,6.31,R,wing=True)
        cube(m,r.child(6.28,7.15),6.15,4.85,entry=False)
        entrance_plate(m,r.child(2.92,-4.85),b.name)
    if n in (69,72,73,74,75) or f.id=='r13699932':
        # All dimensions below are fitted to the orthogonal bays of each
        # footprint, including the cafe and the two facing reading rooms.
        parts={
         69:[(-9.06,-40.11,35.65,17.32,0),(2.35,-26.1,10.92,12.78,1)],
         72:[(53.33,-39.64,19.81,10.65,1),(63.8,-43.55,10.6,11.94,0),(73.97,-46.56,10.,5.98,0)],
         73:[(113.08,-39.89,19.31,9.59,1),(103.18,-43.42,10.51,12.,0),(92.12,-46.56,12.2,5.73,0)],
         74:[(104.84,-14.37,18.97,9.35,0),(105.11,-7.,5.56,6.39,1)],
         75:[(62.22,-15.4,19.19,9.35,0),(62.41,-8.,5.78,6.21,1)],
         99:[(22.5,-36.72,25.1,16.18,1)]}
        num=99 if f.id.startswith('r') else n
        for j,(x,y,w,d,a) in enumerate(parts[num]):
            cottage(m,q.child(x,y,0,a*pi*.5),w,d,R,entry=j==0 and not a,wing=j>0)
        more={
         69:(-15.44,-26.41,21.93,9.92,pi),
         72:(59.37,-34.78,5.04,7.51,pi),
         73:(105.37,-34.07,5.42,7,pi),
         74:(113.22,-21.67,10.82,5.27,0),
         75:(52.96,-20.39,9.48,5.82,0),
         99:(34.34,-46.26,7.72,6.24,0)}
        x,y,w,d,a=more[num]
        cube(m,q.child(x,y,0,a),w,d,entry=True)
        entrance_plate(m,q.child(x,y,0,a).child(0,-d*.5-.183),b.name)
        if num==99:
            panel_grid(m,q.child(22.45,-23.89,.39,pi),15.83,6.92,6,2,.125,.24,GRAPHITE,'4f5b50',.21,True)
            lettering(m,q.child(22.45,-23.71,0,pi),'会饮咖啡厅',0,-.12,4.88,5.37,.68,'efe4c7',.062,'kai')
