"""Botanical geometry for the Hongshan campus.
Three spatial resolutions share a stem skeleton, branch tips and species palette.
The full form is for Cycles and the nearest clusters in the WebGL viewer.
"""
from planting import *
from materials import periodic,save
import gc
from scipy.spatial import ConvexHull

H=12.
def alpha_texture(key,n=512):
    """Synthesize an individual twig, a leafy branch or a whole leaf cluster."""
    r=rng(key);rg=np.random.default_rng(seed(key))
    pix=np.zeros((n,n,4),dtype='uint8')
    center=n*.5
    def point(x,y):return round(x*n),round(y*n)
    def ell(x,y,dx,dy,a,color):
        cv2.ellipse(pix,point(x,y),(max(1,round(dx*n)),max(1,round(dy*n))),a,0,360,(*cliprgb(color),255),-1,cv2.LINE_AA)
    def leaf(x,y,ang,rad,t):
        leaf_col=rgb('f1f1cd') if 'Bloom' not in key else rgb('fff1ee')
        col=tint(leaf_col,t)
        dx=cos(ang)*rad;dy=sin(ang)*rad
        w=r.uniform(.22,.6)
        verts=[(x-dx*.16,y-dy*.16),(x+dx*.33-dy*w*.64,y+dy*.33+dx*w*.64),
               (x+dx*.68-dy*w*.47,y+dy*.68+dx*w*.47),(x+dx,y+dy),
               (x+dx*.5+dy*w*.64,y+dy*.5-dx*w*.64),(x+dx*.16+dy*w*.43,y+dy*.16-dx*w*.43)]
        if key=='LeafPlane':
            verts=[(x+dx*p-dy*q,y+dy*p+dx*q) for p,q in [(0,0),(.13,.39),(.33,.32),(.48,.6),(.61,.25),(.77,.22),
                  (1.,0),(.76,-.19),(.62,-.22),(.45,-.54),(.31,-.29),(.105,-.38)]]
            cv2.fillPoly(pix,[np.int32(np.array(verts)*n)],(*cliprgb(col),255),lineType=cv2.LINE_AA)
            cv2.fillPoly(pix,[np.int32(np.array(verts[:7])*n)],(*cliprgb(tint(col,.79)),255),lineType=cv2.LINE_AA)
            cv2.line(pix,point(x,y),point(x+dx*.83,y+dy*.83),(*cliprgb(tint(col,1.03)),255),1,cv2.LINE_AA)
            return
        cv2.fillConvexPoly(pix,np.int32(np.array(verts)*n),(*cliprgb(col),255),lineType=cv2.LINE_AA)
        cv2.fillConvexPoly(pix,np.int32(np.array([verts[0],verts[1],verts[2],verts[3]])*n),
                          (*cliprgb(tint(col,r.uniform(.65,.91))),255),lineType=cv2.LINE_AA)
        if rad>.04:cv2.line(pix,point(x,y),point(x+dx*.72,y+dy*.72),(*cliprgb(tint(col,1.055)),255),1,cv2.LINE_AA)
    def line(x,y,x1,y1,width,col):
        cv2.line(pix,point(x,y),point(x1,y1),(*cliprgb(col),255),max(1,round(n*width)),cv2.LINE_AA)
    if key in ('LeafSpray','LeafPlane','LeafPine','LeafWillow','Bloom'):
        def twig(x,y,angle,length,depth):
            dx=length*cos(angle);dy=length*sin(angle)
            x1=x+dx;y1=y+dy
            if x1<.085 or x1>.915 or y1<.095 or y1>.92:return
            line(x,y,x1,y1,.002+.0014*depth,'84704c')
            if depth==0:
                leaves={'LeafSpray':21,'LeafPlane':14,'LeafPine':29}.get(key,11)
                for i in range(leaves):
                    t=(i+r.random())/leaves
                    a=angle+(-1)**i*r.uniform(.46,1.43)
                    rr=r.uniform(.055,.109)
                    if key=='LeafSpray':rr*=.59
                    if key=='LeafPlane':rr*=.64
                    x2=x+t*dx;y2=y+t*dy
                    if key=='LeafPine':
                        line(x2,y2,x2+rr*cos(a)*.65,y2+rr*sin(a)*.65,.004,tint('dfefdc',r.uniform(.55,1.13)))
                    elif key=='LeafWillow':
                        a=pi*.5+(-1)**i*r.uniform(.1,.64)
                        ell(x2,y2,rr*.73,.009,a*180/pi,tint('efefc2',r.uniform(.5,1.13)))
                    elif key=='Bloom':
                        ell(x2,y2,rr*.36,rr*.3,a*180/pi,tint('ecd9dd',r.uniform(.6,1.08)))
                        if r.random()<.58:leaf(x2,y2,a,rr,r.uniform(.81,1.12))
                    else:leaf(x2,y2,a,rr,r.uniform(.58,1.14))
            else:
                for j in range(4):
                    t=.26+j*.24;da=(1 if j%2 else -1)*r.uniform(.35,.99)
                    twig(x+t*dx,y+t*dy,angle+da,length*r.uniform(.49,.71),depth-1)
                twig(x1,y1,angle+r.uniform(-.22,.22),length*.55,depth-1)
        if key=='LeafWillow':
            for j in range(6):twig(.23+j*.11,.1,pi*.5+r.uniform(-.17,.17),r.uniform(.29,.39),2)
        else:
            for j in range(7):
                theta=-pi*.5+(j-3)*.39
                twig(.50,.79,theta,.245+r.random()*.102,2)
            twig(.5,.88,-pi*.5,.43,2)
    else:
        for nblob in range(87):
            a=nblob*2.399964;r0=.356*(1.-(nblob+.2)/89)**.55*r.uniform(.81,1.15)
            xx=.5+r0*cos(a);yy=.5+r0*sin(a)
            tint0=r.uniform(.76,1.05)*(.82+.21*(1.-yy))
            for j in range(115):
                l=.106*sqrt(r.random());a=r.random()*TWO_PI
                x=xx+l*cos(a);y=yy+l*sin(a)
                if .028<x<.974 and .03<y<.97:
                    leaf(x,y,r.random()*TWO_PI,r.uniform(.011,.041),tint0*r.uniform(.57,1.28))
    alpha=pix[:,:,3].copy()
    # Keep filtered mips from picking up black at foliage edges.
    for _ in range(4):
        c=cv2.dilate(pix[:,:,:3],np.ones((3,3),np.uint8))
        pix[:,:,:3]=np.where((alpha<160)[:,:,None],c,pix[:,:,:3])
    pix[:,:,:3]=np.where((pix[:,:,:3].sum(axis=2)==0)[:,:,None],np.array([140,156,120],np.uint8),pix[:,:,:3])
    pix[:3,:,3]=0;pix[-3:,:,3]=0;pix[:,:3,3]=0;pix[:,-3:,3]=0
    Image.fromarray(pix).save(TEX/(key+'.png'),compress_level=4)
def foliage_textures():
    for name in ['LeafSpray','LeafPine','LeafWillow','LeafMass','Bloom']:alpha_texture(name)
    alpha_texture('LeafPlane',768)
    rg=np.random.default_rng(357)
    N=512
    for name in ('Crown','HedgeGrain'):
        f=periodic((N,N),18,22,rg)*17+periodic((N,N),5,7,rg)*13+periodic((N,N),36,45,rg)*16
        a=179+f+rg.standard_normal((N,N),dtype='f')*14
        array=np.dstack([a*.99,a,a*.934])
        for _ in range(17000):
            x,y=rg.integers(0,N,2)
            col=clamp(a[y,x]*rg.uniform(.62,1.37),48,254)
            cv2.ellipse(array,(int(x),int(y)),(int(rg.integers(2,7)),int(rg.integers(1,4))),
                        float(rg.random()*360),0,360,(float(col),float(col),float(col*.92)),-1)
        save(name,array)
def circle(dir):
    axis=unit(cross(dir,UP)) if abs(dir[2])<.99 else (1,0,0)
    return axis,unit(cross(dir,axis))
def stem(m,pts,radii,R,n,mat,bark,lime=False):
    last=None;l=0;us=R.random()
    prev=None
    du=clamp(TWO_PI*radii[0]/1.7,.17,1.55)
    twist=R.random()*TWO_PI
    for k,p in enumerate(pts):
        direction=unit(sub(pts[min(k+1,len(pts)-1)],pts[max(k-1,0)]))
        if prev is None:ax,ay=circle(direction)
        else:
            ay=unit(cross(direction,prev))
            ax=unit(cross(ay,direction))
        prev=ax
        r=radii[k]
        ring=[]
        for j in range(n):
            a=twist+TWO_PI*j/n
            dd=add(mul(ax,cos(a)),mul(ay,sin(a)))
            ring.append((add(p,mul(dd,r*(1+sin(5*a)*.05))),dd))
        if last is not None:
            ln=l+math.dist(pts[k-1],p)/2.1
            for j in range(n):
                h=(j+1)%n
                corners=(last[j][0],last[h][0],ring[h][0],ring[j][0])
                uv=uvrect(us+du*j/n,-ln,us+du*(j+1)/n,-l)
                ns=(last[j][1],last[h][1],ring[h][1],ring[j][1])
                if lime and pts[k-1][2]<.91 and p[2]>.91:
                    t=(.91-pts[k-1][2])/(p[2]-pts[k-1][2])
                    pt1=add(mul(corners[0],1-t),mul(corners[3],t));pt2=add(mul(corners[1],1-t),mul(corners[2],t))
                    m.quad(*corners[:2],pt2,pt1,'dedccf','StoneGrain',uv,norm=ns)
                    m.quad(pt1,pt2,*corners[2:],bark,mat,uv,norm=ns)
                else:
                    white=lime and p[2]<.91
                    m.quad(*corners,'d2cfc1' if white else bark,'StoneGrain' if white else mat,uv,norm=ns)
            l=ln
        last=ring

def leafplane(m,c,w,h,direction,outward,col,mat,T,angle=0,twist=0):
    """A bent spray whose longitudinal axis follows the last twig."""
    up=unit(direction)
    right=unit(cross(up,outward))
    if hypot(*right)<.7:right=circle(up)[0]
    norm=unit(cross(right,up))
    right=add(mul(right,cos(angle)),mul(norm,sin(angle)))
    normal=unit(cross(right,up))
    a=shifted(c,up,-h*.5);b=shifted(c,up,h*.5)
    dl=shifted(a,right,-w*.5);dr=shifted(a,right,w*.5)
    ul=shifted(b,right,-w*.5);ur=shifted(b,right,w*.5)
    dr=shifted(dr,normal,twist*h)
    # Vary the lighting normal over a crown to retain the softness of real foliage.
    normal=unit(add(outward,mul(normal,.18)))
    os=unit(add(normal,mul(up,-.38)))
    ot=unit(add(normal,mul(up,.48)))
    m.quad(dl,dr,ur,ul,col,mat,norm=(os,os,ot,ot),cols=(tint(col,.75),tint(col,.84),tint(col,1.09),tint(col,1.03)))
def puff(m,p,radii,col,R,n=5,rows=4):
    # Low-poly asymmetric support volume for the small and medium crowns.
    xyz,nrm,tri=oval_surface(n,rows)
    a=R.random()*pi
    rot=np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1]])
    k=np.array([R.uniform(.81,1.18) for _ in xyz])[:,None]
    q=xyz*radii*k@rot+np.array(p)
    nr=nrm@rot
    colors=np.clip((.81+.22*xyz[:,2:3])*np.array(rgb(col))[None,:]*(k*.52+.48),0,255).astype('uint8')
    uv=np.column_stack([xyz[:,0]+xyz[:,1]*.52,-xyz[:,2]-.13*xyz[:,1]])*1.43
    m.raw(q,nr,uv,colors,tri,'Crown')

class Tree:
    def __init__(self,code):
        self.code=code;self.spec=spec=spec_of(code);self.R=R=rng(('canopy',int(code)))
        self.name=SPECIES[spec];self.color=rgb(COLORS[spec])
        self.r=H*RADIUS[spec]
        self.small=spec==9
        self.cone=spec in (4,7)
        self.willow=spec==5
        self.blossom=spec==6
        self.bark=('Bark_Plane' if spec==0 else 'Bark_Pine' if self.cone else 'Bark_Willow' if self.willow else 'Bark_Camphor')
        self.hmin=H*(.05 if self.small else .18 if self.cone else R.uniform(.29,.405))
        if spec==1:self.hmin*=.84
        self.stem_radius=H*(.021 if spec==0 else (.0195 if self.cone else .0205))*R.uniform(.82,1.15)
        self.groups=[];self.limbs=[]
        self.palette()
        self.crown()
    def palette(self):
        # Pale new growth, mature summer foliage, and warm accents.
        opts=[
            ['779447','88a44e','6d883e'],['52733a','426735','5b7c39'],
            ['517438','3e6433','637e38','47713b'],['9da441','98a34d'],
            ['385f46','406444'],['709141','809d51'],
            ['929348','af8b65'],['477448','697f36'],['938038','7e873e'],
            ['69863b','517537','61782f']]
        self.color=rgb(opts[self.spec][self.code%10])
    def crown(self):
        R=self.R;r=self.r
        if self.cone:
            self.stem=[(0,0,-.58),(.02,.05,H*.25),(.12,.03,H*.64),(0,0,H*.985)]
            self.thickness=[self.stem_radius*1.43,self.stem_radius*.95,self.stem_radius*.58,.022]
            for j in range(10):
                t=j/10;z=self.hmin+(H-self.hmin)*t
                width=r*(1.-t*.88)
                count=max(3,round(6.-2*t))
                for k in range(count):
                    a=TWO_PI*(k/count+j*.383)+R.uniform(-.2,.2)
                    dx=width*cos(a);dy=width*sin(a)
                    start=(0,0,z)
                    end=(dx*.84,dy*.84,z+R.uniform(-.43,.36)+.4*t)
                    self.limbs.append(([start,(dx*.46,dy*.46,z-.15),end],[.092*(1.-t*.72),.06*(1.-t*.77),.012]))
                    self.groups.append(((dx*.59,dy*.59,end[2]+.31),width*.47+.145,width*.376+.13,.72+.33*(1-t),a))
            self.groups.append(((0,0,11.22),.5,.48,.86,0.))
            return
        trunk_top=self.hmin+R.uniform(1.,1.88)
        ox=R.uniform(-.44,.44);oy=R.uniform(-.44,.44)
        self.stem=[(0,0,-.52),(.04,0,.16),(ox*.23,oy*.22,trunk_top*.41),(ox,oy,trunk_top*.78),(ox*.95,oy*1.1,trunk_top)]
        self.thickness=[self.stem_radius*1.64,self.stem_radius*1.23,self.stem_radius,self.stem_radius*.8,self.stem_radius*.57]
        main_count=8 if not self.small else 7
        for k in range(main_count):
            a=k*2.39996+R.uniform(-.25,.25)
            frac=k/(main_count-1)
            level=self.hmin+(H-self.hmin)*(.21+.62*frac)
            reach=(.64+.2*sin(frac*pi)-.39*frac)*r
            variation=R.uniform(.84,1.11)
            reach*=variation
            if self.willow:reach*=1.05
            root=self.stem[3] if k<4 else self.stem[4]
            along=(cos(a),sin(a),0)
            side=(-sin(a),cos(a),0)
            center=(cos(a)*reach+ox*.39,sin(a)*reach+oy*.38,level)
            mid=add(add(mul(root,.56),mul(center,.44)),mul(side,R.uniform(-.5,.57)))
            mid=add(mid,(0,0,R.uniform(-.25,.4)))
            elbow=add(add(mul(center,.73),mul(mid,.27)),mul(side,R.uniform(-.4,.4)))
            self.limbs.append(([root,mid,elbow,center],[self.stem_radius*.61,self.stem_radius*.44,.069,.032]))
            for j in range(4 if not self.small else 3):
                aa=(j-1.5)*.48+R.uniform(-.18,.18)
                foot=elbow if j<2 else mid
                p=add(center,add(mul(along,R.uniform(-.09,.11)*r),mul(side,r*aa*.45)))
                p=add(p,(0,0,R.uniform(-.62,.86)))
                rt=r*R.uniform(.235,.378)
                rz=R.uniform(1.25,1.97) if not self.small else R.uniform(1.8,2.61)
                p=(*p[:2],min(H-rz*.92,p[2]))
                self.groups.append((p,rt,rt*R.uniform(.8,1.1),rz,a+aa))
                edge=add(mul(p,.64),mul(foot,.36))
                branch=add(edge,mul(side,R.uniform(-.3,.3)))
                self.limbs.append(([foot,branch,p],[.072,.041,.013]))
        self.groups.append(((ox*.4,oy*.4,H-1.87),r*.435,r*.46,1.96,0))
        self.groups.append(((ox*.65,oy*.65,H-3.84),r*.58,r*.57,2.18,0))
    def make(self,lod=2):
        # lod 0 distant, lod 1 garden, lod 2 botanical detail
        code=self.code;name=self.name
        R=rng(f'{code}-{lod}-plant')
        m=Mesh(name+'_'+str(code%10)+'_L'+str(lod),layer='vegetation',species=name,form=code,lod=lod)
        r=self.r;cl=self.color
        if lod==0:return self.distant(m,R)
        if not self.small:
            if lod==2:
                lime=code in (0,2,11)
                stem(m,self.stem,self.thickness,R,11,self.bark,'efeee5',lime=lime)
                # Flaring roots make the tree sit on slopes, with some asymmetry.
                for k in range(6):
                    th=(R.random()*.5+k)*TWO_PI/6;dx=cos(th);dy=sin(th)
                    stem(m,[(dx*.05,dy*.05,.62),(dx*.33,dy*.33,.07),(dx*.81,dy*.82,-.14)],
                         [.188,.151,.04],R,6,self.bark,'cbc3ad',lime=lime)
            else:stem(m,self.stem,self.thickness,R,5,DEF,'695d49',lime=code in (0,2,11))
        for pts,rads in self.limbs:
            if lod==1:
                if rads[0]<.09 or self.cone:continue
                m.rod(pts[0],pts[-1],rads[0]*.98,'655a46',DEF,4,r2=.041,cap=False)
            else:
                stem(m,pts,rads,R,6 if rads[0]>.095 else 4,self.bark,'c5bba6')
        for k,(p,rx,ry,rz,ang) in enumerate(self.groups):
            light=R.uniform(.925,1.17)*(.827+.34*((p[2]-self.hmin)/(H-self.hmin)))
            col=tint(cl,light)
            if lod==1:
                if k%3==1 and not self.cone:continue
                if self.cone:
                    for j in range(2):
                        a=ang+(j-.5)*.68
                        offset=(cos(a)*.82,sin(a)*.82,.26)
                        leafplane(m,p,ry*2.94,rx*3.37,offset,unit((cos(a),sin(a),.91)),tint(col,1.23),'LeafMass',R,angle=.17,twist=.12)
                else:
                    for j in range(3):
                        a=j*2.094+ang
                        outward=unit((cos(a),sin(a),-.13 if j==0 else .73))
                        dx=(cos(a-.44)*.32,sin(a-.44)*.32,.92) if j!=1 else (cos(a),sin(a),.28)
                        leafplane(m,p,rx*2.72,rz*2.91,dx,outward,tint(col,1.19),'LeafMass',R,twist=.25)
                continue
            # Ellipsoidal flowerheads on magnolia, vertical drooping sprays on willow.
            nc=8 if self.cone else (12 if self.small else 17)
            for j in range(nc):
                az=ang+TWO_PI*R.random()
                da=R.uniform(-.7,.82) if not self.cone else R.uniform(-.48,.45)
                v=unit((cos(az),sin(az),da))
                if self.cone:v=unit((cos(ang+R.uniform(-1,1)),sin(ang),da))
                direction=unit((v[0]*.65,v[1]*.65,v[2]+.47))
                dr=R.uniform(.29,.78)
                tip=add(p,(v[0]*rx*dr,v[1]*ry*dr,v[2]*rz*dr))
                if not self.small and j%3==0:
                    m.rod(p,tip,.023,'6d6247',DEF,3,r2=.008,cap=False)
                normal=unit((v[0]+p[0]/r,v[1]+p[1]/r,.31+v[2]+(p[2]-8.)/6))
                fac=.96+.20*v[2]+R.uniform(-.13,.15)
                tintcol=tint(col,fac*1.23)
                if self.blossom and self.code%10==1 and j%3==0:
                    material='Bloom';tintcol=R.choice(('ddaaa2','e8cbc1','f2b8bd','ddd4c1'))
                else:material='LeafPine' if self.cone else ('LeafPlane' if self.spec in (0,8) else 'LeafSpray')
                for q in range(2 if not self.cone else 3):
                    theta=q*1.95+R.uniform(-.71,.71)
                    size=R.uniform(1.23,1.74)
                    leafplane(m,tip,rx*size,rz*size,direction,normal,tintcol,material,R,theta,R.uniform(-.24,.24))
                if self.willow and j%2==0 and p[2]<9.8:
                    drop=R.uniform(2.1,4.6)
                    leafplane(m,shifted(tip,UP,-.32*drop),.97,drop,UP,normal,tint(col,1.43),'LeafWillow',R,R.random(),.09)
        # Sparse inner masses leave shafts of light between the leaders.
        for j in range(3 if not self.cone else 5):
            z=H*(.47+.15*j) if not self.cone else H*(.30+.135*j)
            rw=r*(.48 if not self.cone else .69-.12*j)
            puff(m,(0.,0.,z),[rw,rw,1.41],tint(cl,.95),R,7,4)
        return m
    def distant(self,m,R):
        r=self.r;cl=self.color
        if not self.small:m.rod((0,0,-.64),self.stem[-1],self.stem_radius*1.08,'605240',DEF,4,r2=.098,cap=False)
        if self.cone:
            q=4 if self.spec==4 else 3
            for j in range(q):
                z=self.hmin+(H-self.hmin)*(j/q+.14)
                rr=r*(1-j/q*.8)
                puff(m,(0,0,z),[rr,rr,1.69],tint(cl,1.10+.06*j),R,5,2)
            for j in range(7):
                a=j*2.3999
                leafplane(m,(cos(a)*r*.32,sin(a)*r*.32,6.64),r*1.44,10.54,UP,(cos(a),sin(a),.15),tint(cl,1.18),'LeafMass',R,TWO_PI*j/7,.16)
        else:
            center=(self.hmin+H)/2
            puff(m,(0,0,center),[r*.85,r*.85,(H-self.hmin)*.58],tint(cl,1.17),R,7,4)
            groups=[self.groups[k] for k in range(0,len(self.groups)-2,4)]
            for k,(p,rx,ry,rz,a) in enumerate(groups):
                col=tint(cl,R.uniform(1.02,1.46)*(.91+.25*k/len(groups)))
                outward=unit((cos(a),sin(a),.52))
                if k%2==0:puff(m,p,[rx*1.27,ry*1.36,rz*1.24],col,R,4,2)
                leafplane(m,p,max(2.2,rx*2.92),rz*3.13,(cos(a)*.36,sin(a)*.36,1.),outward,col,'LeafMass',R,.1,.24)
                leafplane(m,shifted(p,UP,rz*.37),rx*2.97,ry*3.21,(cos(a),sin(a),.4),UP,col,'LeafMass',R,.18,.19)
        return m

def data_transforms(data):
    px,py,pz,yaw,h,mult,shade,t=data.T
    sc=h/H
    positions=np.column_stack([px,pz,-py]).astype('f')
    turns=np.column_stack([np.zeros_like(h),np.sin(yaw*.5),np.zeros_like(h),np.cos(yaw*.5)]).astype('f')
    scale=np.column_stack([mult*sc,sc,mult*sc]).astype('f')
    return dict(TRANSLATION=positions,ROTATION=turns,SCALE=scale)

def make_all():
    if not (TEX/'LeafPlane.png').exists() or '--textures' in sys.argv:foliage_textures()
    data=load_plants()
    for lod,name in [(0,'forest'),(1,'grove'),(2,'botany')]:
        if any(s.startswith('--lod') for s in sys.argv) and '--lod'+str(lod) not in sys.argv:continue
        gl=BinaryGLTF('Trees · '+name)
        for code in all_templates():
            m=Tree(code).make(lod)
            part=data[data[:,7]==code]
            if not len(part):continue
            gl.mesh(m,data_transforms(part) if lod==0 else None)
        gl.write(OUT/(name+'.glb'))
        del gl;gc.collect()
if __name__=='__main__':make_all()
