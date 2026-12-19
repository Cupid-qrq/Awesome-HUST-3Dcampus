"""Original procedural architectural materials. No photos are UV-mapped.
The four by four seamless elevation tiles carry a separate roughness/metal map.
"""
from mesh import *
from inventory import seed, rng
from PIL import Image,ImageDraw,ImageFont
import cv2

# facade, roof, frame, width of a typical structural bay, width / height ratios, subdivisions
STYLES={
 'stone': ('d9d1bd','66696b','e0e1d9',3.62,.57,.57,3),
 'ivory': ('cdc4ae','767674','dedbd0',3.58,.64,.62,3),
 'east9': ('e0dbcc','c5ae91','8d9893',4.1,.72,.61,4),
 'west12': ('d8c8b6','696c6d','7e8e90',4.25,.73,.67,4),
 'cream': ('dfc8a7','8a8882','d5dcde',4.16,.74,.61,4),
 'brick': ('9f4931','95513c','322d29',3.98,.54,.44,3),
 'heritage': ('a35a41','54504b','55443a',3.35,.67,.70,4),
 'modern': ('d2d3ce','a29d93','414f52',3.75,.86,.64,4),
 'limestone': ('c1a078','9d9079','453c35',3.92,.72,.69,4),
 'glass': ('969c9e','b1b3af','273e49',4.75,.99,.84,4),
 'warmdorm': ('d0ac97','777671','e8e6de',3.68,.78,.59,4),
 'dorm': ('d5cbbb','65605c','e1dedd',3.65,.74,.57,3),
 'highrise': ('d6cbb7','8e8a7f','6e7779',3.20,.68,.7,3),
 'house': ('b7a085','794b3a','d9d9cb',3.28,.69,.54,3),
 'workshop': ('b9b7a7','73777a','78909a',4.11,.72,.61,5),
 'market': ('bdaf99','586f7b','b3b5ae',4.33,.82,.64,4),
 'shed': ('b8b09e','6d7b87','9d9c93',4.15,.48,.38,3),
 'arena': ('c0c4bf','aaaea9','8b9592',4.22,.86,.63,4),
 'graphite': ('a6a6a2','5b6465','8d9694',4.24,.72,.55,4),
}
def save(name,a,quality=94):
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(TEX/(name+'.jpg'),quality=quality,subsampling=0)
def periodic(shape,sy,sx,rng):
    a=rng.normal(0,1,(sy,sx)).astype('f')
    h,w=shape
    return cv2.remap(a,np.broadcast_to(np.arange(w,dtype='f')/w*sx,shape),np.broadcast_to(np.arange(h,dtype='f')[:,None]/h*sy,shape),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

def normal(name,h,k=1.):
    dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*-k
    dy=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*k
    normals=np.dstack([dx,dy,np.ones_like(dx)])
    normals/=np.linalg.norm(normals,axis=2,keepdims=True)
    save(name+'_normal',127.5+normals*127.5,93)

def wall_tile(name,size=1024):
    # generate four variations horizontally and vertically for every type
    v=STYLES[name]
    wall,roof,frame,bay,ww,hh,subd=v
    rr=rng(name);r=np.random.default_rng(seed(name))
    N=size;cell=N//4
    facade=np.empty((N,N,3),'float32')
    facade[:]=rgb(wall)
    rough=np.zeros_like(facade);rough[:]=[255,218,6]
    fine=periodic((N,N),290,380,r)*2.4+periodic((N,N),21,24,r)*4.3+periodic((N,N),6,81,r)*2.6+periodic((N,N),6,7,r)*2.3
    facade+=fine[:,:,None]
    if name in ('stone','modern','east9','limestone','ivory','graphite'):
        for x in range(0,N,N//16):
            facade[:,x]*=.83
            facade[x,:]*=.88
    if name in ('brick','heritage','house'):
        for y in range(0,N,8):
            for x in range(-8 if y%16 else 0,N,16):
                xx=max(0,x)
                facade[y:y+8,xx:x+16]*=rr.uniform(.89,1.07)
                facade[y:y+1,xx:x+16]*=1.27
                facade[y:y+8,xx:xx+1]*=1.19
    domestic=name in ('dorm','warmdorm','house','highrise')
    for j in range(4):
        for i in range(4):
            x0,y0=i*cell,j*cell
            def rect(a,b,c,d,color,mat=None):
                a,b,c,d=int(max(0,a)),int(max(0,b)),int(min(cell,c)),int(min(cell,d))
                if c<=a or d<=b:return
                facade[y0+b:y0+d,x0+a:x0+c]=rgb(color)
                if mat is not None:rough[y0+b:y0+d,x0+a:x0+c]=mat
            def shadow(a,b,c,d,k):
                a,b,c,d=int(max(0,a)),int(max(0,b)),int(min(cell,c)),int(min(cell,d))
                if c>a and d>b:facade[y0+b:y0+d,x0+a:x0+c]*=k
            if name in ('glass','modern','east9','graphite','arena'):
                rect(0,1,cell,10,'bcbeb7' if name!='glass' else '9babad')
                rect(0,10,cell,14,'566166')
                shadow(0,14,cell,32,.81)
            if name in ('highrise','house','warmdorm'):
                for dx in [0,cell-5]:rect(dx,0,dx+5,cell,tint(wall,1.06))
                if name=='highrise':
                    rect(7,0,17,cell,rr.choice(['ac7d50','856a50','c6b69b','796c61']))
            x=(1-ww)*cell/2
            y=max(9,(1-hh)*cell*.45);X=cell-x;Y=y+cell*hh
            # Reveals and sill ledges, with cast shadows baked only in the cavity.
            shadow(x-3,y-3,X+5,Y+10,.8)
            shadow(x+2,Y+5,X+5,Y+9,.8)
            rect(x-1,y-1,X+1,Y+1,'363b39')
            rect(x+3,y+3,X-3,Y-2,tint(frame,.87),[255,115,93])
            rect(x+5,y+4,X-5,Y-4,'222f33',[255,60,83])
            fc=rr.choice(['344347','324042','354e55','3d545c','283638','384f58','526263']) if name!='glass' else rr.choice(['30535c','365364','344c55','4f727b'])
            if name in ('brick','heritage'):fc=rr.choice(['2e3537','37413f','394141','3d3c33'])
            for k in range(subd):
                xx=int(x+5+(X-x-10)*k/subd)
                xx1=int(x+5+(X-x-10)*(k+1)/subd)-2
                yy=int(y+6);yy1=int(Y-5)
                curtain=rr.random()
                shade=rr.uniform(.71,1.18)
                col=np.array(rgb(fc))*shade
                blinds=domestic and curtain>.5 or curtain>.83
                if blinds:col=rr.choice([(159,163,149),(146,156,153),(123,142,143),(157,154,140),(100,116,116)])
                win=facade[y0+yy:y0+yy1,x0+xx:x0+xx1]
                gradient=np.linspace(1.19,.72,win.shape[0],dtype='f')[:,None]
                if blinds:
                    gradient=gradient*(.88+np.cos(np.arange(win.shape[1])*.52)[None,:]*.12)
                win[:]=gradient[:,:,None]*col
                if name=='glass':
                    win*=1+np.cos(np.linspace(0,4,win.shape[0]))[:,None,None]*.1
                if curtain<.18 and name not in ('glass','modern','arena'):
                    rect(xx,yy+30,xx1,yy1,'263333')
                    rect(xx,yy+28,xx1,yy+31,frame)
                rect(xx1,y+5,xx1+2,Y-3,frame,[255,151,61])
            shadow(x+4,y+3,X-2,y+12,.68)
            rect(x+2,y+hh*cell*.27,X-2,y+hh*cell*.27+3,tint(frame,.94),[255,155,50])
            rect(x-3,Y,X+3,Y+4,tint(wall,1.13),[255,222,9])
            if name in ('stone','ivory','east9'):
                rect(x-4,Y+4,X+4,Y+6,tint(wall,.69))
            # Individual machines and rub rails break the repetition at residential blocks.
            if domestic or name in ('stone','ivory','cream') and rr.random()<.51:
                xac=rr.choice([8,cell-67])
                yac=min(cell-38,int(Y+5))
                shadow(xac-1,yac+4,xac+61,yac+39,.67)
                rect(xac,yac,xac+54,yac+30,'bdbcb1',[255,168,45])
                rect(xac+1,yac+1,xac+53,yac+6,'deded2')
                cv2.circle(facade,(x0+xac+19,y0+yac+15),11,(81.,87.,83.),-1)
                for yy in range(yac+8,yac+27,3):rect(xac+5,yy,xac+33,yy+1,'b5b5ad')
                rect(xac+44,yac+6,xac+52,yac+10,'6a858e')
            if domestic:
                rect(0,cell-12,cell,cell-7,tint(wall,.8))
                rect(0,cell-7,cell,cell-3,tint(wall,1.08))
            if name=='workshop':
                rect(x,y+hh*cell*.6,X,y+hh*cell*.6+3,frame)
    facade+=r.standard_normal((N,N,1),dtype='f')*2.3
    save('Facade_'+name,facade,93)
    save('Facade_'+name+'_mr',rough,88)

def roof_tiles(N=512):
    rr=np.random.default_rng(431)
    def noise(y,x):return periodic((N,N),y,x,rr)
    y,x=np.mgrid[0:N,0:N].astype('f')
    fine=rr.standard_normal(x.shape,dtype='f')
    cloud=noise(4,4)*7.+noise(12,13)*5.+noise(31,32)*3.
    panel=212+fine*6+cloud-noise(8,1)*2.8
    panel[(x%128<=1)|(y%64<=1)]-=17.
    panel[(x%128==2)|(y%64==2)]+=9.
    save('Membrane',np.dstack([panel*.995,panel,panel*1.006]),92)
    strata=200+noise(55,4)*11+noise(13,2)*14+fine*11
    save('Earth',np.repeat(strata[:,:,None],3,axis=2))
    slab=228+cloud*.42+fine*6
    slab[(x%64<1.)|(y%48<1.)]-=39.
    slab[(x%64==2)|(y%48==2)]+=18.
    save('Paving',np.dstack([slab,slab*.992,slab*.975]))
    tar=212+cloud*.65+fine*15.+noise(64,64)*5.
    save('Asphalt',np.dstack([tar*.98,tar*.994,tar]))
    save('StoneGrain',np.repeat((230+fine*6.+cloud*.52)[:,:,None],3,axis=2))
    # Ceramic pan tile section, sinusoidal pans and horizontal overlaps.
    pan=np.cos(x/16*TWO_PI)*.5+.5
    tile=205+pan*35-fine*4.+noise(16,32)*5.
    tile-=np.where(y%32<3,54,0)
    tile+=np.where((y%32>28),18,0)
    save('Tile',np.dstack([tile,tile*.987,tile*.985]))
    normal('Tile',(pan*1.2+(y%32)*.024).astype('f'),.62)
    standing=220+fine*3.3+cloud*.36
    standing[x%32<3]-=48.
    standing[x%32==3]+=24.
    save('Zinc',np.repeat(standing[:,:,None],3,axis=2))
    solar=157+np.sin(x/16*TWO_PI)*5.+fine*2
    solar[(x%64<2)|(y%64<2)]=205
    solar[(x%128<4)|(y%256<4)]=242
    save('Solar',np.dstack([solar*.88,solar*.95,solar]))
    # Shallow water normal from independent periodic capillary waves.
    waves=(noise(53,26)*.11+noise(101,67)*.054+noise(186,92)*.024+noise(16,14)*.15)
    normal(WATER,waves.astype('f'),1.8)
    ripples=218+waves*13+noise(3,3)*5
    save(WATER,np.dstack([ripples*.91,ripples*.98,ripples]))
    # Flat grounds use the same reference dimensions across all courts.
    ground=213+fine*12+noise(20,23)*3.7
    save('Turf',np.dstack([ground,ground,ground*.98]))
    brick=214+noise(24,46)*8+fine*4
    brick[(y%8==0)|((x+np.floor(y/8)*8)%16==0)]-=42.
    save('Brick',np.dstack([brick,brick*.988,brick*.982]))
    # Alpha cutout for a true see-through fine mesh instead of a solid wall.
    fence=np.zeros((N,N,4),'uint8')
    fence[:,:,:3]=235
    net=((x+2*y)%32<=2)|((x-2*y)%32<=2)
    fence[:,:,3]=np.where(net,250,0)
    Image.fromarray(fence).save(TEX/'Fence.png')

def prepare():
    for name in STYLES:
        wall_tile(name)
    roof_tiles()
if __name__=='__main__':prepare()
