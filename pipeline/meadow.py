"""Graduation season in front of West Twelve. The planting species and 14,000
square metre order of magnitude are documented. Bed shapes and stems are styled.
"""
from objects import *
from drape import *
from sports import generate_materials
from shapely.affinity import translate,scale
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter

YELLOW=['eca515','ebbe1c','f7ce29','edb128','fdcd35','dd9726']
PURPLE=['a779bf','7652a2','9661bb','b282c7','bf8ac4','945eb3']
ORANGE=['f6ad10','e78319','ec8d15','f3ae21','efb627']

def bloom_disc(m,fr,z,r,theta,tilt,R,gold=True):
    # The outer petals are explicitly folded and curl away from a convex disc.
    n=fr.vector(sin(theta)*cos(tilt),-cos(theta)*cos(tilt),sin(tilt))
    x=fr.vector(cos(theta),sin(theta),0)
    y=cross(n,x)
    c=fr.p(0,0,z)
    def at(a,rr,h):
        return add(c,add(mul(n,h*r),add(mul(x,r*rr*cos(a)),mul(y,r*rr*sin(a)))))
    count=24 if gold else 8
    base='80501d' if gold else 'e5a421'
    inner=.511 if gold else .231
    for i in range(count):
        a=TWO_PI*(i-.5)/count;b=a+pi/count;u=a+TWO_PI/count
        p0,p1=at(a,inner,.017),at(u,inner,.017)
        if gold:
            for rr0,rr1,h0,h1 in [(0,.266,.16,.136),(.266,.511,.136,.05)]:
                pts=[(a,rr0,h0),(a,rr1,h1),(u,rr1,h1),(u,rr0,h0)]
                if rr0==0:pts=pts[:3]
                m.face([at(*p)for p in pts],WHITE,'SunDisc',
                    uv=[(.5+.958*rr*cos(v),.5+.958*rr*sin(v))for v,rr,h in pts])
            # Two uneven rings of spoon-shaped ray florets. Each petal has a
            # raised crease, a cupped tip, and a narrowing point of attachment.
            for layer in range(2):
                t=b+layer*pi/count+R.uniform(-.015,.015)
                w=R.uniform(.108,.163)
                end=R.uniform(.91,1.14)-layer*.097
                curl=R.uniform(-.18,.16)+.21*layer
                hue=R.choice(YELLOW)
                def petal(x,y,h):return at(t+x*w,y,h)
                prev=None
                for s,ww,height in [(0,.78,.021),(.4,1.,.134),(.81,.61,.053+curl*.78),(1.,.099,curl)]:
                    length=.434+(end-.434)*s
                    row=[petal(-ww,length,height+.036*ww),petal(.015,length+.02,height),petal(ww,length,height+.04*ww)]
                    if prev:
                        for j in range(2):
                            c1=tint(hue,.79 if s<.71 else 1.02)
                            c2=tint(hue,1.07 if s>.66 else .98)
                            m.quad(prev[j],row[j],row[j+1],prev[j+1],hue,DEF,cols=[c1,c2,c2,c1])
                    prev=row
            m.face([at(b,0,-.174),at(u,.527,.046),at(b,.671,-.134),at(a,.516,.048)],'576c2b')
            continue
        m.face([at(a,0,.202),p0,p1],base,DEF,cols=['d9a148',base,base])
        spread=pi*1.29/count
        tip=R.uniform(.831,1.11)
        pick=R.choice(YELLOW if gold else ORANGE)
        p2=at(b,tip,R.uniform(-.24,.08));p3=at(b-spread,.731,.121);p4=at(b+spread,.724,.112)
        m.face([p0,p3,p2,p4,p1],pick,DEF,cols=[tint(pick,.86),pick,'fcd73d' if gold else pick,pick,tint(pick,.88)])
    if gold:
        m.rod(add(c,mul(n,-.031)),add(c,mul(n,.006)),.071,'66742d',DEF,10,r2=.095)

def sunflower(m,k):
    R=rng(700+k)
    q=Frame(0,0)
    h=R.uniform(1.14,1.68)
    q.rod(m,(0,0,-.19),(.021,.031,h*.88),.021,'628437',DEF,5,r2=.015,cap=False)
    q.beam(m,(.021,.031,h*.87),(0,0,h),.025,.027,'6d8839',DEF,ends=False)
    for j in range(12):
        e=Frame(.012,.019,j*2.4+R.random()*.33,.14+h*.063*j)
        w=.196*(1.-j*.041)*R.uniform(.79,1.11)
        e.beam(m,(0,0,0),(0,w*.543,w*.71),.015,.015,'668b33',DEF,ends=False)
        col=R.choice(['779f4f','75944f','97ab52','8da353','77a25b','6c9551'])
        drop=R.uniform(.64,1.31)
        prev=None
        for t,breadth in [(0,.079),(.112,.718),(.32,.91),(.495,.801),(.77,.461),(.951,.123),(1.,.01)]:
            mid=w*(.714+.52*sin(t*3.7)-drop*t*t)
            row=[e.p(i*w*breadth,w*(.525+2.12*t),mid-abs(i)*w*breadth*(.33+.167*sin(t*13+j)))for i in [-1,0,1]]
            if prev:
                for i in [0,1]:
                    e0=(0 if not i else .5)
                    m.quad(prev[i],prev[i+1],row[i+1],row[i],col,'SunLeaf',uv=uvrect(e0,1-t,e0+.5,1-prevt))
            prev=row;prevt=t
    bloom_disc(m,q,h,.166+R.random()*.048,R.uniform(-.53,.49),R.uniform(.24,.96),R,True)
    return m

def wildflower(m,k):
    R=rng(811+k)
    for i in range(6):
        theta=i*2.4+k
        u=R.uniform(.14,.46)
        e=Frame(u*cos(theta),u*sin(theta),theta)
        h=R.uniform(.5,1.12)
        e.beam(m,(0,-.114,-.16),(0,0,h),.012,.013,'728642',DEF,ends=False)
        for j in range(4):
            x=.23*(-1)**j
            t=.115+j*.14
            e.quad(m,[(0,-.10+j*.02,t),(x*.55,.041,t+.12),(x,.09,t+.19),(x*.57,-.1,t+.124)],R.choice(['65853d','648344','7c9a45']),'Foliage')
        if k>=2:bloom_disc(m,e,h,R.uniform(.058,.096),R.uniform(-.91,.83),R.uniform(.54,1.27),R,False)
        else:
            for j in range(3):
                a=j*2.14
                m.ellipsoid(e.p(.046*cos(a),.046*sin(a),h+.031*sin(a)),.065,.066,.051,R.choice(PURPLE),'Foliage',6,3)

def field_boundaries():
    fr=meadow_frame()
    x=np.linspace(-102.,101.,87)
    primary=LineString([fr.xy(u,-99+9*sin(u*.053+.094)+3.1*sin(u*.014)) for u in x])
    cross=[]
    for xx in [-65.,-.6,62.]:
        ys=np.linspace(-138,-51,44)
        cross.append(LineString([fr.xy(xx+5.71*sin(y*.083+xx*.24),y) for y in ys]))
    p=open_lawn()
    paths=unary_union([ls.buffer(1.46,quad_segs=4) for ls in [primary,*cross]])
    beds=p.difference(paths)
    return fr,p,paths,beds

def field_texture():
    # Sparse, irregularly clustered petals remain visible from far away even
    # when the high-detail instanced model group is out of range.
    R=np.random.default_rng(1037)
    yy,xx=np.mgrid[-1.:1.:512j,-1.:1.:512j]
    rr=np.hypot(xx,yy)
    d=np.clip(rr**1.8,0.,1.)
    rgb0=np.array([73,47,29])[None,None,:]+d[:,:,None]*np.array([73,43,3])
    img=np.uint8(rgb0)
    for i in range(1571):
        a=2.399963*i
        r=(i/1570.)**.5
        x,y=round(256+254*r*cos(a)),round(256+254*r*sin(a))
        tint0=np.array([115.,77.,42.])*(.59+r*.46)*R.uniform(.76,1.25)
        if r>.895:tint0+=np.array([64,48,11])*R.uniform(.44,1.21)
        cv2.circle(img,(x,y),5,(78,48,27),-1,cv2.LINE_AA)
        cv2.circle(img,(x,y-1),4,tuple(tint0),-1,cv2.LINE_AA)
        cv2.circle(img,(x-1,y-3),1,tuple(tint0+54),-1,cv2.LINE_AA)
    Image.fromarray(img).save(TEX/'SunDisc.jpg',quality=94)
    noise=R.normal(0,9,xx.shape)+gaussian_filter(R.normal(0,161,xx.shape),4.)
    veins=(1.-np.minimum(1,np.abs(xx)/.021))*53
    veins+=np.maximum(0,1.-np.abs(np.sin((yy+.245*abs(xx)+.09*xx**2)*13))/.167)*48
    veins+=np.maximum(0,1.-np.abs(np.sin((yy-.25*abs(xx))*34))/.2)*16
    leaf=np.clip(181+veins+noise,96,255).astype('uint8')
    Image.fromarray(np.repeat(leaf[:,:,None],3,axis=2)).save(TEX/'SunLeaf.jpg',quality=91)
    for name,palette,n,base in [('SunField',YELLOW,148,[83,123,51]),('Verbena',PURPLE,470,[88,111,56]),('Cosmos',ORANGE,396,[103,133,58])]:
        R=np.random.default_rng(seed(name))
        y,x=np.indices((512,512))
        tex=(R.normal(0,12,(512,512))+gaussian_filter(R.normal(0,196,(512,512)),4.35,mode='wrap'))
        arr=np.clip(np.array(base)[None,None,:]+tex[:,:,None],0,255).astype('uint8')
        for i in range(n):
            x,y=R.integers(0,512,size=2)
            r=R.uniform(.5,1.25)
            a=int((8 if name=='SunField' else 6)*r)
            cv2.circle(arr,(int(x),int(y)),a,tuple(int(v)for v in hexrgb(R.choice(palette))),-1,cv2.LINE_AA)
            if name=='SunField':cv2.circle(arr,(int(x),int(y)),a//2,(101,69,36),-1,cv2.LINE_AA)
        Image.fromarray(arr).save(TEX/(name+'.jpg'),quality=92,subsampling=0)

def garden(m,g,lib):
    fr,p,paths,beds=field_boundaries()
    field_texture()
    surface(m,g,paths,.079,'dcc5a1','Earth',3.2,fr.a)
    kinds=['SunField','Verbena','Cosmos','SunField','SunField','SunField','Verbena','SunField']
    for k in range(4):
        lib.register('sun'+str(k),'向日葵 · '+str(k+1),sunflower,k,group='bloom',maxdist=148.)
        lib.register('wild'+str(k),('马鞭草' if k<2 else '黄秋英')+' · '+str(k+1),wildflower,k,group='bloom',maxdist=108.)
    R=rng(1606)
    print('meadow area',p.area,'positive',beds.area)
    for i,bed in enumerate(sorted(polygons(beds),key=lambda a:a.centroid.x)):
        kind=kinds[i%len(kinds)]
        surface(m,g,bed,.067,'fffeee',kind,9.53,fr.a+.6)
        poly=fr.to_local(bed).buffer(-.23)
        sun=kind=='SunField'
        spacing=.644 if sun else .833
        a,b,c,d=poly.bounds
        shapely.prepare(poly)
        for y in np.arange(b,d,spacing):
            for x in np.arange(a,c,spacing):
                xx=x+R.uniform(-.201,.201);yy=y+R.uniform(-.195,.195)
                if not shapely.contains_xy(poly,xx,yy) or R.random()<.105:continue
                u,v=fr.xy(xx,yy)
                z=g.z(u,v)
                h=(.983+.11*sin(x*.093+y*.13))*R.uniform(.81,1.23)
                if sun:
                    key='sun'+str(R.randint(0,3))
                    angle=.829+R.uniform(-1.14,1.14)
                else:
                    key='wild'+str(R.randint(0,1)+(0 if kind=='Verbena' else 2))
                    angle=R.uniform(-pi,pi)
                lib.place(key,u,v,z,angle,h,R.uniform(-.073,.073),R.uniform(-.071,.071))
    # Open commemorative picture frame at a path junction.
    jn=fr.child(-5.31,-102.8,.0,-.061)
    jn.z=g.z(jn.x,jn.y)+.126
    jn.box(m,0,0,.115,7.85,1.35,.229,'2461ae')
    for sign in [-1,1]:jn.box(m,3.55*sign,0,1.83,.55,1.01,3.46,'2e62ad')
    jn.box(m,0,0,3.626,7.67,1.05,.58,'2b5caa')
    for sign in [-1,1]:
        o=jn.child(a=0 if sign==-1 else pi)
        lettering(m,o,'华中科技大学　毕业季',0,-.549,3.62,5.52,.397,'eeeede',.028,'kai',.21,solid=False)
    for x,y,word in [(6.4,-94.7,'向日葵'),(68.,-102.6,'马鞭草'),(-5.,-69.,'黄秋英')]:
        e=fr.child(x,y);e.z=g.z(*e.xy())
        e.box(m,0,0,.61,.063,.083,1.33,'7c644b',STEEL)
        e.box(m,0,0,1.31,1.17,.141,.65,'487450')
        lettering(m,e,word,0,-.078,1.32,.898,.273,'ede3c4',.024,'hei',.24,solid=False)

def build(g):
    lib=InstanceBook()
    m=Mesh('西十二楼南 · 毕业花海',layer='gardens',feature='sunflower',title='毕业花海')
    garden(m,g,lib);lib.save('flowers')
    gl=BinaryGLTF('West Twelve summer meadow')
    gl.mesh(m);gl.write(OUT/'meadow.glb')
if __name__=='__main__':build(ground())
