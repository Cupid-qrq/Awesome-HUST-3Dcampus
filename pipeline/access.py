"""Two small pedestrian portals. Placement follows mapped paths, with interpretive offsets."""
from west import *
from drape import surface

def entry_path(m,g,p,col,material,scale,angle):
    surface(m,g,p,.134,col,material,scale,angle,size=4)
    for a,b,l,u,n in sides(shapely.segmentize(p,.84)):
        za=g.z(*a);zb=g.z(*b)
        m.quad((*a,za-.19),(*b,zb-.19),(*b,zb+.136),(*a,za+.136),tint(col,.77))

def huxi(m,g):
    f=Frame(971.48,342.65,3.005,21.034)
    cream='d6d7d2';slate='353d49';metal='b3b9be'
    entry_path(m,g,f.rect(0,0,4.4,9.),'af6661','PU',4.2,f.a)
    q=f.child(-3.13,0)
    q.box(m,0,0,1.55,2.55,2.02,3.18,'c9cbce','StoneGrain',meters=3.2)
    for j in range(4):
        w,d=(2.55,2.02) if not j%2 else (2.02,2.55)
        e=q.child(a=j*pi*.5).child(0,-d*.5)
        e.box(m,0,-.025,1.875,w+.07,.121,1.829,slate,STEEL)
        for side in (-1,1):
            e.plane(m,side*w*.229,-.095,1.82,w*.431,1.39,'3b4851',GLASS)
            e.plane(m,side*w*.229,-.095,2.615,w*.43,.146,'4d545c',GLASS)
            e.plane(m,side*w*.239,-.065,.568,.012,.859,'6a6764')
            e.plane(m,side*w*.246,-.073,3.014,.015,.46,'686863')
        if j==0:e.box(m,-.884,-.15,1.75,.38,.345,3.14,cream,'StoneGrain',meters=2.9)
    q.box(m,0,0,3.048,2.78,2.26,.51,cream,'StoneGrain',meters=3.4)
    q.box(m,0,0,3.32,2.56,2.18,.083,'969e96',STEEL)
    for i in [-.83,0,.83]:q.box(m,i,-1.141,3.04,.009,.017,.52,'697777',STEEL,base=False)
    # Glazed canopy with three thin steel blades and the vertical gold name.
    f.box(m,2.743,.02,1.58,.774,2.11,3.52,cream,'StoneGrain',meters=3.5)
    lettering(m,f,'华中科技大学',2.742,-1.073,2.133,.312,1.889,'dec584',.058,'kai',.211,True,mat='Copper')
    f.box(m,.30,0,3.029,4.221,2.06,.044,'95a7a7',GLASS)
    for y in [-.98,-.33,.33,.98]:f.box(m,.29,y,3.06,4.342,.079,.131,'a6afa8',STEEL)
    for x in [-1.76,-.44,1.,2.299]:
        f.box(m,x,0,3.039,.077,2.08,.146,metal,STEEL)
    # Fixed turnstiles and folded silver gate, represented as one static exhibit.
    for x in [-1.6,-.632,.55]:
        r=f.child(x,-.15,.132)
        r.box(m,0,0,.464,.197,1.21,.941,'aeb4b5',STEEL)
        r.box(m,0,0,.962,.229,1.209,.094,slate,STEEL)
        r.box(m,0,0,.08,.206,1.217,.042,'353f43')
        r.rod(m,(0,-.274,.98),(0,-.274,1.47),.03,'9cabae',STEEL)
        r.box(m,0,-.274,1.46,.203,.086,.347,'394148',STEEL)
        r.plane(m,0,-.321,1.47,.146,.224,'577286',GLASS)
        r.plane(m,0,-.61,.87,.108,.096,'54ae83')
        if x<.52:
            length=.95 if x< -1 else 1.16
            for z in [.47,.86]:r.rod(m,(.072,0,z),(length-.09,0,z),.021,'9cabae',STEEL,7)
            for u in np.arange(.19,length-.112,.157):
                r.rod(m,(u,0,.48),(u,0,.87),.014,'899595',STEEL,6)
    f.box(m,1.18,-.18,1.03,.303,1.02,1.78,'889498',STEEL)
    f.plane(m,1.18,-.699,1.517,.272,.418,'353b46')
    for j in range(7):
        x=1.414+j*.148
        for s in [-1,1]:
            f.rod(m,(x,s*.44-.17,.198),(x,s*.44-.17,1.923),.037,'bac0c2',STEEL,7)
            f.rod(m,(x,s*.44-.17,.174),(x,s*.44-.17,.257),.06,'614949',STEEL,7)
            if j:
                for dz in [0.,.72]:
                    f.beam(m,(x-.157,s*.42-.17,.35+dz),(x,s*.42-.17,1.24+dz),.033,.032,'959b9b',STEEL)
                    f.beam(m,(x-.157,s*.42-.17,1.24+dz),(x,s*.42-.17,.35+dz),.033,.032,'959b9b',STEEL)
        f.rod(m,(x,-.62,1.92),(x,.28,1.92),.041,metal,STEEL,7)
    for j in (-1,1):
        q=f.child(j*4.53,0)
        for z in [.37,1.66]:q.box(m,0,0,z,2.82,.075,.059,'985436',STEEL)
        for x in np.arange(-1.39,1.42,.221):q.rod(m,(x,0,-.33),(x,0,1.86),.029,'864128',STEEL,6)
    r=f.child(-3.74,-1.83,0,.156)
    r.rod(m,(0,0,-.42),(0,0,2.46),.046,metal,STEEL,7)
    r.box(m,0,0,2.26,.766,.067,.999,'365b84',STEEL)
    r.rod(m,(0,-.032,2.402),(0,-.051,2.402),.302,'e6e3d8',DEF,24)
    r.rod(m,(0,-.051,2.402),(0,-.065,2.402),.286,'b32a14',DEF,24)
    r.rod(m,(0,-.065,2.402),(0,-.078,2.402),.223,'f5f5f1',DEF,24)
    for x in [-.115,.115]:
        r.rod(m,(x,-.078,2.34),(x,-.081,2.34),.079,'383d3e',DEF,12)
        r.rod(m,(x,-.081,2.34),(x,-.084,2.34),.057,'eeeede',DEF,12)
    r.beam(m,(-.18,-.09,2.572),(.17,-.09,2.228),.045,.043,'b32a14')
    lettering(m,r,'人行绿道',0,-.048,1.992,.576,.12,'e7e8df',.011,'hei',solid=False)
    lettering(m,r,'禁止电动车通行',0,-.048,1.843,.69,.091,'e7e8df',.009,'hei',solid=False)
    # Goose-neck park lights along the waterside path.
    for x,y in [(1.97,1.33),(1.94,13.13),(1.97,27.64)]:
        xx,yy=f.xy(x,y);r=Frame(xx,yy,f.a,g.z(xx,yy))
        r.rod(m,(0,0,0),(0,0,4.42),.044,'3f4442',STEEL,7)
        r.rod(m,(0,0,.0),(0,0,.79),.095,slate,STEEL,8,r2=.061)
        arc=[(-.358+.358*cos(t),0,4.42+.358*sin(t))for t in np.linspace(0,pi,12)]
        for a,b in zip(arc,arc[1:]):r.rod(m,a,b,.024,slate,STEEL,6)
        m.ellipsoid(r.p(-.71,0,4.25),.165,.165,.181,'f0ead4','Lamp',9,5)
        r.rod(m,(-.71,0,4.325),(-.71,0,4.44),.215,slate,STEEL,12,r2=.084)

def youth(m,g):
    # Interpretive placement on the mapped southern entrance path.
    q=Frame(-1194.4,-357.46,.1838,39.078)
    stucco='d7c9ad';trim='b3a88f'
    for sign in (-1,1):
        side=q.child(a=0 if sign>0 else pi)
        side.box(m,2.095,0,1.71,.64,.72,4.38,stucco,'StoneGrain',meters=2.6)
        side.box(m,1.818,0,1.68,.169,.706,3.67,'e2d7c3','StoneGrain',meters=2.71)
        for j in range(4):
            side.box(m,1.776,0,.079+.076*j,.74-.13*j,.838,.087,stucco)
        side.box(m,3.35,0,.145,2.38,.464,1.546,stucco,'StoneGrain',meters=3.2)
        side.box(m,3.35,0,2.962,2.46,.543,.499,stucco,'StoneGrain',meters=3.4)
        side.box(m,3.35,0,3.257,2.56,.621,.144,trim,'StoneGrain',meters=3.)
        side.box(m,4.20,0,1.733,.64,.471,2.42,stucco,'StoneGrain',meters=3)
        side.box(m,2.486,0,1.733,.26,.458,2.06,stucco)
        for xx in [2.93,3.14,3.33,3.56]:
            side.box(m,xx,0,1.337,.047,.121,.961,'dfdacf')
            side.box(m,xx,0,2.557,.047,.121,.367,'dfdacf')
        for j in [-1,1]:
            side.box(m,3.26+.476*j,0,1.79,.052,.14,1.88,'dedacf')
            side.beam(m,(3.26+.289*j,0,1.82),(3.26+.446*j,0,2.43),.069,.134,'dedacf')
        for height,w in [(1.79,.603),(2.42,.93)]:side.box(m,3.26,0,height,w,.153,.072,'ddd9cd')
        side.box(m,7.49,0,.484,6.08,.414,1.28,stucco,'StoneGrain',meters=3.12)
        side.box(m,7.49,0,2.17,6.15,.427,.145,trim)
        for dx in np.arange(4.66,10.52,.286):
            side.box(m,dx,0,1.614,.083,.17,1.04,'dcd2bc')
        for dx in [6.56,9.42,10.51]:
            side.box(m,dx,0,1.11,.21,.39,2.4,stucco)
    # Arch face including the reveal, a fine border and a weathering cap.
    for x0,x1 in zip(np.linspace(-2.42,2.42,29)[:-1],np.linspace(-2.42,2.42,29)[1:]):
        def h(x):return 3.36-.061*x*x
        for s in [-1,1]:
            q.quad(m,[(x0,s*.37,h(x0)),(x1,s*.37,h(x1)),(x1,s*.37,h(x1)+.69),(x0,s*.37,h(x0)+.69)],stucco,'StoneGrain',uv=uvrect(x0*.43,0,x1*.43,.36))
            q.beam(m,(x0,s*.372,h(x0)),(x1,s*.372,h(x1)),.092,.089,'e4d8c3',ends=False)
        q.quad(m,[(x0,-.37,h(x0)),(x0,.37,h(x0)),(x1,.37,h(x1)),(x1,-.37,h(x1))],'c7b99f')
        q.beam(m,(x0,0,h(x0)+.692),(x1,0,h(x1)+.692),.908,.133,trim,ends=False)
    q.box(m,2.093,-.376,2.03,.49,.066,1.95,'cda690','StoneGrain',meters=2.64)
    lettering(m,q,'青年园',2.093,-.431,2.03,.373,1.663,'5b624f',.029,'kai',.37,True)
    entry_path(m,g,q.rect(0,.45,3.57,8.8),'888982','Paving',2.33,q.a)
def append(gl,g):
    for key,title,fn in [('huxi','湖溪门',huxi),('qingnian','青年园 · 园门',youth)]:
        m=Mesh(title,layer='gates',feature=key,title=title,interpretation=True);fn(m,g);gl.mesh(m)
