"""Street furniture at pedestrian scale, on named campus avenues."""
from streets import *
from objects import *
from inscriptions import strokes
from shapely.affinity import translate

def cover(m):
    for r,z,col in [(.348,.018,'574f45'),(.32,.022,'706960'),(.29,.025,'655f55')]:
        m.rod((0,0,-.03),(0,0,z),r,col,STEEL,18)
    for j in range(9):
        x=(j-4)*.059
        l=sqrt(.279**2-x*x)
        m.box(x,0,.026,.016,2*l,.009,'77736a',mat=STEEL,base=False)
        m.box(0,x,.027,2*l,.016,.01,'797366',mat=STEEL,base=False)
    for j in (-1,1):m.box(0,j*.212,.034,.066,.04,.008,'443e35',mat=STEEL,base=False)
def grate(m):
    m.box(0,0,0,.677,.297,.055,'4e4c46',mat=STEEL)
    for side in [-1,1]:m.box(0,side*.127,.028,.666,.034,.027,'898373',mat=STEEL,base=False)
    for i in np.arange(-.3,.32,.053):m.box(i,0,.029,.027,.263,.03,'7b7669',mat=STEEL,base=False)
def arrow(m):
    p=Polygon([(-.084,-2.01),(.084,-2.01),(.084,.821),(.429,.459),(0,2.19),(-.429,.459),(-.084,.821)])
    m.flat(p,.017,'e6e4d7','WhitePaint')
def marking(m):
    from shapely.affinity import scale,translate
    p=Point(0,0).buffer(1,quad_segs=11)
    m.flat(scale(p,1.07,1.81),.015,'b93e2e','WhitePaint')
    m.flat(scale(p,.902,1.55),.023,'eee6d3','WhitePaint')
    num=strokes('30','sans',.037,False)
    m.flat(scale(num,1.34,1.749,origin=(0,0)),.034,'363432','WhitePaint')
def cycle_symbol(m):
    tyre=Point(0,0).buffer(.28,quad_segs=9).difference(Point(0,0).buffer(.216,quad_segs=9))
    for x in [-.494,.447]:m.flat(translate(tyre,xoff=x),.021,'eee5d8','WhitePaint')
    for pts in [[(-.494,0),(-.215,.442),(.314,.41),(-.063,0),(-.494,0)],[(-.063,0),(-.249,.591),(-.391,.589),(-.132,.589)],[(.447,0),(.262,.58),(.431,.62)]]:
        m.flat(LineString(pts).buffer(.033),.026,'eee5d8','WhitePaint')
def add_to(model):
    lib=model.lib
    for k,title,fun,dist in [('grate','路侧雨水篦',grate,89),('manhole','检查井盖',cover,81),('arrow','直行标线',arrow,275),('speed','限速标记',marking,271),('cyclemark','骑行标记',cycle_symbol,186)]:
        lib.register(k,title,fun,maxdist=dist)
    g=model.g
    R=rng('709')
    main=['喻园大道','喻园路','喻家路','华中路','东一路','北一路','南一路','红棉路','紫菘路','紫荆路','醉晚路','迎宾路','韵苑路','湖溪路','启明路']
    ls=[f for f in g.c.roads if (street(f) or f.get('highway')=='cycleway') and groundpath(f) and not fastway(f)]
    index=shapely.STRtree([f.g for f in ls])
    def busy(f,x,y):
        pt=Point(x,y)
        return any(ls[i].id!=f.id for i in index.query(pt.buffer(6.8),predicate='intersects'))
    for r in ls:
        if r.g.length<53.4:continue
        rule=r.name in main
        bike=r.get('highway')=='cycleway'
        if not rule and not bike:continue
        for k,t in enumerate(np.arange(23.4,r.g.length-19.,47.7 if not bike else 83.1)):
            f=frame_at(r.g,t)
            if busy(r,f.x,f.y):continue
            if not shapely.contains_xy(g.c.base,f.x,f.y):continue
            if bike:
                model.place('cyclemark',f.x,f.y,f.a-pi/2,.113,True,scale=.82);continue
            d=rdwidth(r)
            for side in [-1,1]:
                u=f.child(0,side*(d*.5-.193))
                model.place('grate',u.x,u.y,u.a,.088,True)
                if k%3==1 or t<26:
                    q=f.child(0,side*d*.255)
                    mark='speed' if (k%6==4 or t<26 and R.random()<.31) else 'arrow'
                    model.place(mark,q.x,q.y,q.a+pi*side/2,.114,True,scale=.9 if d<8 else 1.)
            u=f.child(4.11,R.choice([1,-1])*d*.338)
            model.place('manhole',u.x,u.y,u.a,.089,True)
