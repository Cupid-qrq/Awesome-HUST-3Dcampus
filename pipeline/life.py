"""Original, anonymous adult scale figures. Articulated static poses in model space.
This display layer is optional. No individual is reconstructed from photographs.
"""
from objects import *
from streets import frame_at,groundpath,fastway,path,street,rdwidth,axis_frame,meadow_frame
from planting import load_plants
from sports import along
from scipy.spatial import cKDTree
from collections import defaultdict

TOP=['e6e5da','dae1de','e2e6eb','364654','796e60','f1e3cd','60798c','ceb6a9','3d6f68','333e57','932f34','d6c6a2','5b637d','ebe9e1','8c9dac','1b4843','b4d1e2','4c6a92','7f5764','e6e8e6']
PANT=['34343a','3b4b59','20252b','4e6576','8c8e80','374554','ab896e','595f58']
HAIR=['25232a','251e1c','392e29','2b2628','3c3027','1d1d1f']
SKIN=['cea081','cb9977','deaf8c','bf8664','d7a582','edc5ac','b3795e','edbea1']
BAG=['27363a','292c2f','705a4a','c3ad80','a55642','304662','545140']

def ring_body(m,sections,col,n=11):
    """Closed garment geometry. Centre y varies with the posture of the model."""
    layers=[]
    for z,rx,ry,dy in sections:layers.append([(rx*sin(i*TWO_PI/n),dy+ry*cos(i*TWO_PI/n),z)for i in range(n)])
    for j,(a,b) in enumerate(zip(layers,layers[1:])):
        for i in range(n):
            pts=(a[(i+1)%n],a[i],b[i],b[(i+1)%n])
            m.quad(*pts,tint(col,1-.043*(i%3)))
    # Use triangles for the caps to preserve valid UVs on the simple material.
    for row in [layers[0],layers[-1][::-1]]:
        for j in range(1,n-1):m.face([row[0],row[j],row[j+1]],col)

def figure(m,i):
    R=rng(2098+i)
    ride=12<=i<=15;run=i>=16
    femme=i in (1,2,5,7,9,11,14,16,18)
    bag=not run and (i%4!=2 or i==2)
    hat=i in (3,7,14,17,19)
    skirt=i in (2,7,11)
    skin=R.choice(SKIN);hair=R.choice(HAIR);shirt=TOP[i];trousers=PANT[(i*5)%len(PANT)]
    kicks=R.choice(['f3eee3','f1f2ed','313946','34332e','d7d6d3'])
    short=run or i in (4,8);warm=i%5 in [0,1,3] and not run
    size=.88 if femme else 1.
    def ball(c,x,y,z,col,n=8,k=5):
        m.ellipsoid(c,x,y,z,col,DEF,n,k)
    def limb(a,b,r0,r1,col):
        m.rod(a,b,r0,col,DEF,8,r2=r1)
    # Hip to ear proportions at a reference height of 1.735 m.
    shift=.164 if ride else .073 if run else 0.
    hip=.955 if ride else .906 if run else .942
    y0=-.197 if ride else 0.
    if ride:bike(m,(i+2)%5)
    torso=[(hip-.061,.187*size,.13,y0),(hip+.04,.177*size,.119,y0+shift*.19),(hip+.157,.148*size,.112,y0+shift*.36),
       (hip+.331,.184*size,.136,y0+shift*.65),(hip+.432,.198*size,.114,y0+shift*.84),
       (hip+.473,.161*size,.094,y0+shift*.96),(hip+.49,.071,.078,y0+shift)]
    ring_body(m,torso,shirt)
    neck=(0,y0+shift,hip+.441);head=(0,y0+shift+.013,hip+.643)
    limb(neck,(0,head[1],hip+.594),.061,.055,skin)
    ball(head,.097,.107,.129,skin,11,8)
    # Moulded jaw, nose and ears, with hair silhouettes rather than facial textures.
    ball(add(head,(0,.016,-.043)),.086,.094,.086,skin)
    ball(add(head,(0,.113,-.024)),.014,.019,.021,skin,6,4)
    for s in [-1,1]:
        ball(add(head,(.093*s,0.,-.019)),.012,.021,.03,skin,6,4)
        ball(add(head,(.037*s,.101,.0002)),.009,.004,.004,'4d3932',6,3)
        ball(add(head,(.037*s,.101,.014)),.017,.004,.003,hair,6,3)
    ball(add(head,(0,-.036,.022)),.109,.101,.125,hair,10,6)
    ball(add(head,(0,-.003,.078)),.109,.122,.075,hair,11,6)
    if femme and not hat:
        if i%3:
            ball(add(head,(0,-.132,-.012)),.053,.071,.076,hair)
            limb(add(head,(0,-.137,-.026)),add(head,(.042,-.217,-.257)),.057,.024,hair)
        else:ball(add(head,(0,-.061,-.072)),.119,.099,.141,hair)
    if hat:
        shade='e6e4df' if i%2 else '415666'
        ball(add(head,(0,.006,.088)),.123,.132,.077,shade)
        ball(add(head,(0,.107,.066)),.119,.103,.013,shade)
    # Backpacks sit just above the belt, with both straps carried over the shoulders.
    if bag:
        cloth=R.choice(BAG)
        ball((0,y0+shift*.4-.171,hip+.22),.149,.099,.219,cloth,10,6)
        ball((0,y0+shift*.4-.226,hip+.144),.121,.061,.108,tint(cloth,.78))
        m.box(0,y0+shift*.4-.287,hip+.162,.078,.013,.029,'c5ad82')
        for s in [-1,1]:
            pts=[(.109*s,y0+shift*.3-.16,hip+.19),(.134*s,y0+shift-.08,hip+.462),
                 (.123*s,y0+shift+.026,hip+.482),(.127*s,y0+shift*.74+.105,hip+.357),
                 (.146*s,y0+shift*.43+.089,hip+.132),(.132*s,y0-.137,hip+.074)]
            for a,b in zip(pts,pts[1:]):m.beam(a,b,.037,.022,cloth,DEF)
    if skirt:ring_body(m,[(.475,.275,.206,0),(.533,.266,.189,0),(.839,.184,.147,0),(.953,.167,.129,0)],trousers)
    for s in [-1,1]:
        step=s*(1 if i%3 else -1)
        gain=R.uniform(.16,.246) if i not in (5,7,8,10) else .037
        sh=(.181*size*s,y0+shift*.89,hip+.41)
        elbow=(s*(.23*size),-.086-step*gain*.56,hip+.122)
        wrist=(s*(.235*size),.067-step*gain,hip-.116)
        if ride:
            elbow=(.227*s,.076,1.218);wrist=(.227*s,.267,1.049)
        if run:
            elbow=(s*.223,.021-.183*step,hip+.232)
            wrist=(s*.162,.24-.182*step,hip+.249-step*.139)
        if i==5 and s==1:
            elbow=(.216,.039,hip+.099);wrist=(.086,.237,hip+.296)
            m.box(.086,.235,wrist[2]+.05,.073,.014,.144,'283336')
        edge=add(sh,mul(sub(elbow,sh),.65 if not warm else 1.))
        ball(sh,.072,.082,.083,shirt)
        limb(sh,edge,.083*size,.066*size,shirt)
        limb(edge,elbow if not warm else wrist,.06*size,.043*size,shirt if warm else skin)
        ball(elbow,.053*size,.057*size,.057*size,shirt if warm else skin)
        if not warm:limb(elbow,wrist,.052*size,.032,skin)
        ball(wrist,.038,.047,.062,skin)
        # Hips, flexed knees, ankles and soles all follow the same leading foot.
        start=(.086*s,y0,hip-.029)
        knee=(.084*s,.055+gain*.56*step,.508)
        ankle=(.111*s,gain*step,.097+.008*(1-step))
        if ride:
            knee=(.135*s,.165,.692+s*.078)
            ankle=(.131*s,-.071,.377+.089*s)
        if run:
            knee=(.097*s,.116+.204*step,.528 if step>0 else .482)
            ankle=(.097*s,.191 if step>0 else -.452,.091 if step>0 else .288)
        if not skirt:
            ball(start,.096,.116,.107,trousers)
            limb(start,knee,.103*size,.078*size,trousers)
        col=skin if short or skirt else trousers
        ball(knee,.068*size,.071*size,.073*size,col)
        limb(knee,ankle,.074*size,.048*size,col)
        if not short and not skirt:
            limb(add(ankle,(0,0,-.008)),add(ankle,(0,0,.064)),.061,.061,tint(trousers,1.104))
        shoe=add(ankle,(0,.055,-.024))
        ball(shoe,.061,.137,.057,kicks,9,5)
        ball(add(shoe,(0,.009,-.041)),.064,.131,.021,'d8d4c9',9,4)

def build(g):
    lib=InstanceBook();R=rng('class-change')
    for i in range(20):
        title='骑行者' if 12<=i<=15 else '跑步者' if i>=16 else '行人'
        lib.register('figure'+str(i),title+' · '+str(i+1),figure,i,group='students',maxdist=319.)
    allprops=np.fromfile(WORK/'objects_layout.bin','<f4').reshape(-1,10)
    moving=allprops[allprops[:,9]<29,:2]
    props=cKDTree(moving);trees=cKDTree(load_plants()[:,:2])
    no=g.c.roofs.buffer(.49).union(g.c.allwater.buffer(.215))
    area=g.c.base.buffer(-1.5)
    shapely.prepare(no);shapely.prepare(area)
    occupied=defaultdict(list)
    def put(x,y,yaw,typ='walk',z=None,clear=True):
        if not shapely.contains_xy(area,x,y):return
        if clear and shapely.contains_xy(no,x,y):return
        bike0=typ=='ride';dist=.981 if bike0 else .394
        if props.query((x,y))[0]<dist+.566 or trees.query((x,y))[0]<dist+.22:return
        ii,jj=math.floor(x/4),math.floor(y/4)
        for a in range(ii-1,ii+2):
            for b in range(jj-1,jj+2):
                if any(hypot(x-u,y-v)<dist+r for u,v,r in occupied[a,b]):return
        occupied[ii,jj].append((x,y,dist))
        i=R.randint(12,15) if bike0 else R.randint(16,19) if typ=='run' else R.randrange(12)
        h=R.uniform(.918,1.004) if i in (1,2,5,7,9,11,14,16,18) else R.uniform(.966,1.085)
        if z is None:z=g.z(x,y)+.121
        lib.place('figure'+str(i),x,y,z,yaw,h)
    def friends(f,n,spread=.978,typ='walk',level=None):
        for j in range(n):
            t=f.child((j-(n-1)*.5)*spread,R.uniform(-.32,.32))
            put(t.x,t.y,t.a+R.uniform(-.139,.139),typ,None if level is None else level)
    for r in g.c.roads:
        if r.get('tunnel') or not groundpath(r) or r.g.length<19 or fastway(r) or r.get('highway')=='steps':continue
        if not (path(r) or r.name or r.get('highway')=='residential'):continue
        if r.p[1]>413:continue
        count=round(r.g.length/(77. if r.name else 98.)+R.uniform(-.42,.42))
        for _ in range(max(0,count)):
            p=frame_at(r.g,R.uniform(4.,r.g.length-4.));side=R.choice([-1,1])
            biking=(r.get('highway')=='cycleway' and R.random()<.73) or (street(r) and R.random()<.55)
            offset=R.uniform(-.5,.5) if path(r) else side*(rdwidth(r)*.5+(-.62 if biking else .912))
            u=p.child(0,offset,0,-side*pi*.5)
            height=g.z(u.x,u.y)
            if biking:put(u.x,u.y,u.a+pi,'ride',height+.113)
            else:friends(u,1 if R.random()<.62 else 2,.907)
    a=axis_frame()
    for x,y,n in [(-13.,-34.,2),(16,-73.,1),(-12,-89.,1),(10.2,-19.,2),(-6.,-62.,1),(14.,-54.,3),(-16.,4.,2)]:
        friends(a.child(x,y,0,pi*R.choice([0,1])),n,level=a.z+.158)
    for x,y in [(-16.3,-129.),(15.5,-124.),(-14.3,-106.),(16.78,-114.)]:
        friends(a.child(x,y,0,pi*R.choice([0,1])),2,level=a.z+.158)
    # Small clusters in front of entrances, separated from architectural signage.
    for f,pts,z in [
     (Frame(406,-139,-.171),[(32.,8.),(24.,-12.),(38.,-24.),(45.,21.),(27.,33.),(18.,8.),(18.,-7.)],24.775),
     (Frame(-1044.,-219.,-.096),[(53.,3.),(57.,-8.),(49.,-13.),(60.,9.),(47.,15.)],38.04),
     (Frame(-621.,-32.,-.1003),[(-16.,-12.),(10.,-9.),(30.,-.51),(-66.61,7.43),(45.,-16.)],39.388),
     (meadow_frame(),[(18.,-42.),(-5.,-38.),(-34.,-42.),(1.51,-46.),(61.,-43.)],None)]:
        for x,y in pts:friends(f.child(x,y,0,R.choice([0,pi*.5,pi,-pi*.5])),R.choice([1,2,2,3]),level=z)
    for k in ['r13705724','r13706666','r13708564']:
        f=g.c.s[k];z=float(g.sportheights[k])+.128
        q,w,l=along(f,z)
        for _ in range(25 if k=='r13705724' else 16):
            r=36.5+(R.randrange(6)+.5)*1.22
            line=LineString([q.xy(0,-42.195),q.xy(0,42.195)]).buffer(r,quad_segs=41).exterior
            u=frame_at(line,R.uniform(0.,line.length))
            put(u.x,u.y,u.a+pi*.5,'run',z)
    lib.save('life')
if __name__=='__main__':build(ground())
