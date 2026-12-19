"""Granite plaza, axis planting, gate sign and paired pavilions."""
from south import *

def boxwood(m,f,x,y,w,d,h,z=.2,salt=1):
    rr=rng(str((x,y,h,salt)))
    fr=f.child(x,y,z)
    fr.box(m,0,0,h*.5,w,d,h,'566833','HedgeGrain',base=False,topcol='6d8038',meters=2.3)
    if w>d:nx=max(2,round(w/.65));ny=max(1,round(d/.76))
    else:nx=max(1,round(w/.76));ny=max(2,round(d/.65))
    for j in range(ny):
        for i in range(nx):
            xx=w*((i+.52)/nx-.5);yy=d*((j+.52)/ny-.5)
            r=rr.uniform(.32,.49)
            m.ellipsoid(fr.p(xx,yy,h-.08+rr.uniform(-.05,.06)),r,r*.94,r*.31,rr.choice(('657737','5d722d','6c803c','748747','526726')),'HedgeGrain',6,3)
    from canopy import leafplane
    for side in (-1,1):
        for _ in range(round(w*h*10)):
            a=rr.uniform(-w*.5,w*.5);v=rr.uniform(.05,h+.01)
            p=fr.p(a,side*(d*.5+.03),v)
            normal=fr.vector(0,side,.33)
            leafplane(m,p,.56,.38,(.19,0.,.89),normal,rr.choice(['536732','597238','506327','607732']),'LeafSpray',rr,rr.uniform(-.8,.8),.12)
    for _ in range(round(w*d*14)):
        p=fr.p(rr.uniform(-w*.5,w*.5),rr.uniform(-d*.5,d*.5),h+rr.uniform(.037,.112))
        a=rr.random()*TWO_PI
        leafplane(m,p,.56,.48,(cos(a),sin(a),.4),UP,rr.choice(['597238','57682b','607732','738343']),'LeafSpray',rr,rr.uniform(-.74,.74),.16)
    # A low timber/concrete edging is visible where the soil is cut back.
    fr.box(m,0,0,-.082,w+.11,d+.12,.272,'887361',base=False,topcol='9d8869')

def lantern(m,f,x,y,z=0,h=7,arms=4):
    fr=f.child(x,y,z)
    fr.rod(m,(0,0,-.22),(0,0,.44),.237,'87877a',STEEL,10,r2=.172)
    fr.rod(m,(0,0,.4),(0,0,h),.109,'e3ddcd',STEEL,10,r2=.066)
    for zz in [.4,.56,h-.66,h]:
        fr.rod(m,(0,0,zz-.069),(0,0,zz+.069),.129,'b9a176',STEEL,10)
    for j in range(arms):
        a=j*2*pi/arms;q=fr.child(a=a)
        q.rod(m,(0,0,h-.93),(.56,0,h-.52),.047,'c6b99d')
        q.rod(m,(.56,0,h-.52),(.56,0,h-.23),.06,'e4dfcd')
        q.rod(m,(.56,0,h-.29),(.56,0,h-.07),.076,'ab9271',STEEL,9,r2=.14)
        m.ellipsoid(q.p(.56,0,h+.073),.19,.19,.24,'fff6d9','Lamp',10,5)
    fr.rod(m,(0,0,h),(0,0,h+.32),.112,'c2b398')
    m.ellipsoid(fr.p(0,0,h+.52),.238,.238,.293,'fffaee','Lamp',10,6)

def granite_lane(m,fr,x,y,w,d,z=.14):
    fr.box(m,x,y,z-.157,w,d,.314,'c9c2b6','Paving',meters=6,base=False)
def inlay(m,f,x,y,w,d,z=.153,c='a57365'):
    f.quad(m,[(x-w*.5,y-d*.5,z),(x+w*.5,y-d*.5,z),(x+w*.5,y+d*.5,z),(x-w*.5,y+d*.5,z)],c,DEF)
def guard(m,f,sign):
    fr=f.child(22.25*sign,-120.1)
    fr.box(m,0,0,.03,4.3,5.8,.47,'bbb1a4')
    fr.box(m,0,0,1.07,3.88,5.16,1.84,'d6d8cc')
    fr.box(m,0,0,2.34,3.58,5.03,2.18,'476066',GLASS)
    for j in [-1,1]:
        for y in [-2.53,0,2.53]:
            fr.box(m,1.85*j,y,1.86,.219,.235,3.55,'dce1de',STEEL)
        for x in [-1.83,-.64,.64,1.83]:
            fr.box(m,x,2.58*j,2.27,.093,.11,2.14,'d9ddde',STEEL)
    fr.box(m,0,0,3.54,5.67,6.85,.43,'c3c2b3',topcol='809064')
    fr.box(m,0,0,3.32,5.27,6.45,.15,'7a8a8a',STEEL)
    fr.box(m,0,-2.75,3.58,5.76,1.71,.325,'e6e5dc')
    fr.box(m,0,0,3.84,3.75,5.31,.26,'6b7653','Foliage')
    for dx in [-2.16,2.16]:
        fr.box(m,dx,-3.22,1.8,.22,.22,3.5,'f0f0e7')
    # Outboard glass shelter and pedestrian lanes, fixed sculpted geometry.
    q=f.child(29.12*sign,-120.25)
    q.box(m,0,0,3.21,8.3,4.75,.15,'a3b4ad',GLASS)
    for a in [-1,1]:
        for j in range(4):q.box(m,(j-1.5)*2.49,a*2.1,1.66,.155,.16,3.24,'dddcd1',STEEL)
        q.box(m,0,2.27*a,3.1,8.38,.19,.21,'c3c5bc',STEEL)
    for i in range(7):
        q.box(m,(i-3)*1.17,-.43,.54,.24,1.58,.98,'999e99',STEEL,topcol='36414b')
        q.box(m,(i-3)*1.17,-1.02,1.15,.21,.21,.25,'354143')
    for a in range(4):
        fr.box(m,-sign*(3.56+a*2.69),-.65,.58,.2,.24,1.01,'a09c93',STEEL)
    for a in range(19):
        fr.box(m,-sign*(2.65+a*.49),-.65,.52,.055,.055,.9,'b5b4a7',STEEL)
    for ht in [.23,.94]:
        fr.box(m,-sign*7.38,-.65,ht,9.68,.082,.082,'b6beb3',STEEL)
    for x in [sign*4.1,sign*7.4]:
        fr.rod(m,(x,-5.4,-.3),(x,-5.4,.77),.091,'817e75',STEEL,8)
        fr.rod(m,(x,-5.4,.57),(x,-5.4,.66),.095,'e7d293',STEEL,8)

def axis_scene(g):
    f=axis_frame()
    m=Mesh('南大门 · 华中科技大学',layer='landmark',feature='gate',title='南大门')
    granite_lane(m,f,0,-53.72,39.8,137.25,.149)
    granite_lane(m,f,0,-120.28,73.5,10.45,.134)
    granite_lane(m,f,0,40.18,21.1,34.92,.527)
    # Pale paving in front of the deep portico is divided by four thin channels.
    for x in [-7.1,-3.59,0,3.59,7.1]:inlay(m,f,x,39.92,.095,34.21,.543,'e9e5da')
    for y in [23.7,32.7,46.,54.7]:inlay(m,f,0,y,20.2,.109,.552,'e0ddcf')
    # Dark granite joints, orthogonal in the central square and radiating at the gate.
    for y in np.arange(12.4,-91.5,-8.4):
        inlay(m,f,0,y,39.6,.37,.168)
        inlay(m,f,0,y-.33,39.6,.064,.171,'885e52')
    for x in [-19.42,-12.2,-3.7,3.7,12.2,19.42]:
        inlay(m,f,x,-38.7,.33 if abs(x)>5 else .44,102.5,.174)
    for j in range(9):
        y=-16.-j*8.4
        inlay(m,f,0,y,4.54,2.46,.181,'b37d6a')
        inlay(m,f,0,y,3.95,1.94,.184,'ad7565')
    for r in [6.6,12.7,19.76,29.37]:
        # Circle centre 2 m ahead of the trimmed hedge.
        for j in range(92):
            a=pi*j/92;b=pi*(j+1)/92
            xy=[(cos(t)*q,(sin(t)*q)-118.1,.162) for t,q in [(a,r-.24),(a,r+.24),(b,r+.24),(b,r-.24)]]
            if all(abs(x)<19.87 or yy<-115.4 and abs(x)<35 for x,yy,z in xy):f.quad(m,xy,'a57562')
    for az in np.arange(0.0,181.,22.5):
        a=radians(az)
        r=min(29.32,19.82/(abs(cos(a))+.01))
        m.beam(f.p(6.6*cos(a),6.6*sin(a)-118.1,.163),f.p(r*cos(a),r*sin(a)-118.1,.163),.29,.019,'a57260',DEF)
    # Two stepped rectangles and symmetrical right-angle clipped box hedges.
    f.box(m,0,0,.24,18.2,16.4,.19,'9f655a','Paving',meters=5)
    f.box(m,0,0,.326,15.39,13.67,.082,'b0836d')
    for s in (-1,1):
        for t in (-1,1):
            boxwood(m,f,7.85*s,5.72*t,2.62,6.2,1.48,.435)
            boxwood(m,f,4.74*s,7.51*t,4.1,2.62,1.48,.435)
        for j in range(3):
            f.box(m,0,s*(8.32+j*.375),.274-.048*j,4.6,.41,.171,'b79380')
    monument(m,f.child(0,0,.36))
    flag(m,f,0,-87.76,.166,21.4)
    for x in (-1,1):
        for y in (6.2,-14.5,-37.7,-60.4,-84.7,-109.5):
            lantern(m,f,x*19.08,y,.16,7.15)
        guard(m,f,x)
        for j in range(10):
            fr=f.child(x*(10.7+.087*j),-124.7-1.53*j)
            fr.rod(m,(0,0,-.8),(0,0,.36),.137,'999580',STEEL,10,r2=.126)
            m.ellipsoid(fr.p(0,0,.413),.146,.146,.14,'a6a69c',STEEL,n=9,rows=4)
    # Formal south lawn, sloped red granite identification plaque and bronze letters.
    lawn=[(-10.3,-120.7),(10.3,-120.7),(13.2,-136.1),(12.3,-140.4),(10.6,-141.4),
          (-10.6,-141.4),(-12.3,-140.4),(-13.2,-136.1)]
    glawn=f.to_world(Polygon(lawn));z=f.z
    m.extrude(glawn,z-1.06,z+.115,'ad9f83',DEF,capcol='e0ffb1',capmat='GrassLeaf',base=False,scale=4.)
    edge=glawn.buffer(.19,quad_segs=3).difference(glawn)
    m.extrude(edge,z-.99,z+.156,'b6ae93',DEF,capcol='cfc7a9',base=False)
    boxwood(m,f,0,-122.51,19.57,2.4,2.82,.149)
    plaque=f.child(0,-125.65,.14)
    plaque.box(m,0,0,.086,13.96,1.42,.24,'53453e')
    plaque.box(m,0,-.1,.229,13.50,1.19,.22,'896559')
    c1='85443a'
    lo=[plaque.p(-6.62,-.59,.29),plaque.p(6.62,-.59,.29),plaque.p(6.62,.65,.29),plaque.p(-6.62,.65,.29)]
    hi=[plaque.p(-6.5,-.245,1.967),plaque.p(6.5,-.245,1.967),plaque.p(6.5,.56,1.967),plaque.p(-6.5,.56,1.967)]
    for i in range(4):m.quad(lo[i-1],lo[i],hi[i],hi[i-1],c1,'StoneGrain',uv=uvrect(0,0,3,.5))
    m.quad(*hi,'af7b6a')
    # Apply a small backward lean to the raised glyphs, matching the polished face.
    text=Mesh('Bronze lettering')
    lettering(text,plaque,'@mark',-4.91,-.589,1.195,2.36,1.15,'f1c676',.032,'kai',mat='Copper')
    lettering(text,plaque,'@name',1.268,-.59,1.355,8.776,.975,'f3d08b',.036,'kai',mat='Copper')
    lettering(text,plaque,'HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY',1.24,-.594,.618,8.86,.198,'f5d395',.016,'sans',.062,mat='Copper',solid=False)
    for mat,channel in text.groups.items():
        for pt,nor,uv,cl,ids in channel.arrays():
            p=pt.copy()
            p[:,:2]+=(p[:,2,None]-plaque.z-.29)*np.array([[-.2057*f.s,.2057*f.c]])
            m.raw(p,nor,uv,cl,ids,mat)
    for i in range(-3,4):
        plaque.box(m,i*1.7,-1.05,.18,.36,.31,.24,'4b5049',STEEL)
        plaque.box(m,i*1.7,-1.05,.31,.29,.22,.07,'f1dcad','Lamp')
    # A row of granite bollards, leaving the central pedestrian space.
    for i in range(-9,10):
        x=i*2.36;yy=-143.26
        bottom=g.z(*f.xy(x,yy))-f.z
        f.rod(m,(x,yy,bottom-.06),(x,yy,bottom+.37),.224,'a7a192',DEF,10)
        m.ellipsoid(f.p(x,yy,bottom+.438),.291,.291,.28,'aea99c',DEF,12,6)
    return m

def build(g):
    gl=BinaryGLTF('HUST · the main axis')
    f,b,m=building_mesh(g,'w98869006')
    south_one(m,b,f,g)
    gl.mesh(m)
    gl.mesh(axis_scene(g))
    gl.write(OUT/'axis.glb')
if __name__=='__main__':build(ground())
