"""Central axis. Calibrate the split facade of South One and its formal approach
in the same rotated frame as the two mapped gates and the monument centre."""
from architecture import *

def south_one(m,b,f,g):
    axis=axis_frame();root=axis.child(0,0,b.ground-axis.z)
    p=axis.to_local(f.g)
    R=rng(1956);stone='ded7c6';sc='b9ae9d';dr='636665'
    center=root.child(.70,63.61)
    # Main block. The entrance bays are pairs of sash windows separated by thin piers.
    width=58.8;depth=15.48;h=31.55
    center.box(m,0,depth/2,(h-2)/2,width,depth,h+2,'d9cfbb','StoneGrain',meters=5)
    for side in (-1,1):
        fr=center if side==1 else center.child(0,depth,0,pi)
        fr.box(m,0,-.108,.63,width+.38,.36,1.5,'978b7e',DEF)
        for k in range(9):
            x=(k-4)*5.08
            # Narrow recessed panels behind the twin lights.
            fr.box(m,x,-.077,15.84,4.52,.178,29.67,'c3baa8','StoneGrain',meters=4)
            for j in range(8):
                zz=2.16+j*3.814
                if j==0 and side==1 and abs(k-4)<=1:continue
                fr.box(m,x,-.194,zz-1.21,4.21,.23,.19,'cdc6b5',DEF,base=False)
                for dx in (-.995,.995):
                    gc=R.choice(('425761','364a52','587279','435d64','728984','4e646b','455862','7d8986','647b80'))
                    glazed(m,fr,x+dx,-.203,zz,1.76,2.18,3,2,'d9d8cf',gc,.056,.075)
                    if R.random()<.36 and 1<=j<7:
                        external_ac(m,fr,x+dx+.35,-.53,zz-1.49,.8)
                    if R.random()<.42:
                        fr.plane(m,x+dx,-.229,zz+.011,.05,1.98,'a5aaa2')
                if j in (0,6):
                    fr.box(m,x,-.285,zz+1.49,4.71,.25,.24,'e7decc',base=False)
        for k in range(10):
            x=(k-4.5)*5.08
            fr.box(m,x,-.29,16.59,.67,.67,28.91,'e6decd',faces=(0,1,3))
            fr.box(m,x,-.32,30.74,.95,.82,.48,'d4c8b7')
            fr.box(m,x,-.38,2.61,.81,.82,4.25,'e0d6c2')
        for sign in (-1,1):
            xx=26.39*sign
            fr.box(m,xx,-.181,15.94,5.76,.42,31.,'dfd7c5','StoneGrain',meters=3)
            for j in range(8):
                zz=2.16+j*3.814
                glazed(m,fr,xx,-.406,zz,1.55,2.07,2,2,'bbb8ab','435157',.056,.072)
            for z in [1,4.34,27.04,30.69]:
                fr.box(m,xx,-.485,z,5.95,.29,.18,'e3d9c6',base=False)
        # Dressed stone frieze and stepped eaves.
        for z,w,d,thk,cl in [(30.46,width+.48,.78,.23,sc),(30.83,width+.75,1.05,.4,stone),
                              (31.14,width+1.3,1.27,.19,'b5ae9e'),(31.49,width+1.63,1.4,.38,'ebe3d4')]:
            fr.box(m,0,-.34,z,w,d,thk,cl)
        for xx in np.linspace(-28.6,28.6,39):
            fr.box(m,xx,-.58,30.5,.31,.53,.57,'cfc4ae')
    for i in (-1,1):
        side=center.child(i*width/2,depth/2,0,pi/2*i)
        for k in range(-2,3):
            for j in [6,7]:glazed(m,side,k*2.67,-.048,2.2+j*3.814,1.64,2.17,3,2,'dadaca')
    # Central portico, including the stone parapet and cantilevered entrance slab.
    port=center.child(0,-.48)
    port.box(m,0,-2.87,.24,21.2,5.85,1.11,'b4aea4')
    stair(m,port,0,-5.76,-.34,16.9,1.15,7,.38,'b6ac98',True,1.1)
    for i in range(-1,2):door(m,port.child(i*4.46,.027,.79),4.28,4.31,'493d37','856958',4,True)
    for x in (-9.06,-7.82,-2.71,2.71,7.82,9.06):
        fluted(m,port,x,-4.74,.76,.77,.95,6.56,'cabea8')
    for x in (-9.5,9.5):
        port.box(m,x,-2.52,3.94,.91,4.7,6.37,'c4b8a2')
        for j in range(4):port.box(m,x,-4.92,1.3+j*1.31,.97,.18,.29,'a49983')
    port.box(m,0,-2.88,7.39,21.53,6.45,.68,'b7aa96')
    port.box(m,0,-2.9,7.82,22.2,6.77,.29,'e2dac7')
    port.box(m,0,-2.89,8.01,21.73,6.48,.18,dr)
    for x in np.linspace(-10.58,10.58,39):
        port.box(m,x,-5.92,8.46,.13,.18,.81,'aa9c84',base=False)
    for x in [-10.58,-7.11,-3.51,0,3.51,7.11,10.58]:
        port.box(m,x,-5.92,8.47,.42,.44,.95,'d1c2a7')
    port.box(m,0,-5.92,8.91,21.66,.48,.19,'c4b99e')
    for j in (-1,1):port.box(m,j*10.5,-3.,8.47,.34,5.9,.84,'c7bdad')
    # Stepped wings follow the original mapped alignment, including the slight
    # asymmetry of the four projecting end pavilions.
    for sign in [-1,1]:
        for a,b1,levels,ht in [(29.4,47.3,6,23.76),(47.3,96.8,4,16.22),(96.8,122,5,20.14)]:
            lo,hi=sorted([.7+sign*a,.7+sign*b1])
            piece=p.intersection(box(lo,28,hi,118))
            for part in parts(piece):
                if part.area<6:continue
                gp=root.to_world(part)
                facade(m,gp,root.z,root.z+ht,levels,'stone',R,2,allow_doors=False,orientation=root.a,tone=1.)
                flatroof(m,gp,root.z+ht,'777979','e1d7c4',ROOF,2,.39,.38,.46)
                for v1,v2,l,u,n in sides(gp):
                    if l<11 or abs(n[1])<.18:continue
                    facing=Frame((v1[0]+v2[0])/2,(v1[1]+v2[1])/2,atan2(u[1],u[0]),root.z)
                    nn=round(l/3.62)
                    for k in range(nn+1):
                        x=-l/2+l*k/nn
                        if k<nn:
                            for j in range(levels):
                                if R.random()<.31 and j>0:
                                    external_ac(m,facing,x+l*.41/nn,-.246,.54+j*(ht-.35)/levels,.79)
                        facing.box(m,x,-.18,ht/2,.36,.43,ht-.14,'e5dbca',faces=(0,1,3),base=False)
                    for zz in [ht-.58,.62]:facing.box(m,0,-.19,zz,l+.3,.52,.23,'d7ceba')
                if part.area>240:
                    plant_roof(m,gp,root.z+ht,'stone',R,0)
    # Stair rooms carry the ninth roof level. Keep both recessed and add the
    # rooftop service rail, antennae and visible ventilators.
    flatroof(m,center.rect(0,depth*.5,width+1.,depth+1.1),root.z+h+.1,'697072','c1b9aa',ROOF,1,.31,.45,.15)
    for i in (-1,1):
        x=i*22.42
        center.box(m,x,11.53,h+1.48,11.82,6.39,2.95,'d9ceba')
        for k in (-1,0,1):
            glazed(m,center,x+k*2.8,8.28,h+1.54,1.69,1.74,2,1,'e1dfd5')
        center.box(m,x,11.52,h+3.04,12.5,6.95,.36,'796e61',topcol='646867')
        for j in range(2):center.box(m,x-3+j*4.45,12.84,h+4.2,.77,.62,2.56,'e4dece')
        for j in range(3):plant(m,center,x*.44+3*j,11.6,h+.12,1.85,1.74,.95,'mechanical',True)
        center.rod(m,(i*28,5.5,h),(i*28,5.5,h+4.2),.046,'8e918e')
        center.box(m,i*20.,4.,h+.39,.49,8.6,.48,'c4c3ba',STEEL)
    for j in range(11):
        y=2.0+j*1.13
        center.box(m,0,y,h+.132,35,.045,.056,'868b89',STEEL,base=False)
    for x in (-12.8,12.8):center.rod(m,(x,4,h),(x,4,h+4.33),.2,'ede6d6')
    # Parabolic dish to the west of the entrance.
    q=root.child(-19.3,51.5,0)
    q.rod(m,(0,0,-.45),(0,0,3.66),.21,'a49e96')
    axisdir=unit((.33,-.66,.73));ax=unit(cross(axisdir,UP));ay=cross(axisdir,ax)
    def shell(i,j):
        radius=2.64*i/7;theta=j*TWO_PI/36
        return add(q.p(0,0,3.43),add(mul(axisdir,.104*radius**2),add(mul(ax,cos(theta)*radius),mul(ay,sin(theta)*radius))))
    for i in range(7):
        for j in range(36):m.quad(shell(i,j),shell(i+1,j),shell(i+1,j+1),shell(i,j+1),'ddddd3',STEEL)
    for j in [2,14,26]:m.rod(shell(7,j),add(q.p(0,0,3.43),mul(axisdir,1.9)),.041,'767972',n=5)

def ruled_body(m,fr,sections,c,mat=DEF,n=20,wrinkle=0):
    """Loft horizontal ellipses to form the major volumes of a cast monument."""
    rows=[]
    for j,(x,y,z,rx,ry) in enumerate(sections):
        vv=[]
        for i in range(n):
            a=TWO_PI*i/n
            q=1.+wrinkle*(sin(a*7+j*.22)+.35*cos(13*a))
            vv.append(fr.p(x+rx*cos(a)*q,y+ry*sin(a)*q,z))
        rows.append(vv)
    for a,b in zip(rows,rows[1:]):
        for j in range(n):m.quad(a[j-1],a[j],b[j],b[j-1],c,mat)
    m.face(rows[-1],c,mat);m.face(rows[0][::-1],c,mat)

def monument(m,f):
    """Fixed concrete monument. Total 16 m: 8 m plinth + 8 m figure."""
    base='98665c';c='e9e7df'
    f.box(m,0,0,.125,8.2,7.2,.47,'8b655a')
    for j in range(3):f.box(m,0,0,.36+j*.18,7.68-.53*j,6.9-.53*j,.21,tint(base,1.12-.05*j))
    for j in range(8):
        za=.8+j*.853;zb=za+.843
        wa=3.03-.117*j;wb=wa-.116
        da=wa*.84;db=wb*.84
        bottom=[f.p(wa*a,da*b,za) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        top=[f.p(wb*a,db*b,zb) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for k in range(4):
            m.quad(bottom[k-1],bottom[k],top[k],top[k-1],tint(base,1+.03*(j%3)),'StoneGrain')
            for r in [.33,.67]:
                m.beam(add(mul(bottom[k-1],1-r),mul(bottom[k],r)),add(mul(top[k-1],1-r),mul(top[k],r)),.009,.009,'795148',DEF,False)
        f.box(m,0,0,zb,2*wb,2*db,.04,'674844')
    f.box(m,0,0,7.78,4.62,3.96,.35,'ae8270')
    f.box(m,0,0,7.96,3.42,2.6,.08,c)
    q=f.child(0,0,8)
    for side in (-1,1):
        xx=side*.455
        off=-.18 if side==1 else .08
        m.ellipsoid(q.p(xx,off-.17,.18),.375,.65,.22,c,DEF,16,8)
        ruled_body(m,q,[(xx,off,.25,.39,.43),(xx,off,.48,.36,.39),(side*.432,off,.76,.347,.361),
                        (side*.406,off-.046,1.54,.391,.437),(side*.385,off-.08,1.95,.422,.425),
                        (side*.359,off-.023,2.27,.388,.482),(side*.347,0,3.35,.496,.557)],c,DEF,22,.045)
    ruled_body(m,q,[(0,0,2.95,1.02,.627),(0,0,3.12,1.025,.624),(0,0,3.74,.888,.59),
                    (0,0,4.1,.886,.607),(0,0,4.5,.98,.613),(0,0,5.11,1.012,.627),
                    (0,0,5.37,.975,.58),(0,0,5.51,.82,.49),(0,0,5.63,.44,.411)],c,DEF,32,.018)
    # Tunic, welt pockets, standing collar, seam, cast buttons.
    for x in (-.46,.46):
        for z,dy in [(3.52,-.533),(4.81,-.577)]:
            q.box(m,x,dy,z,.48,.1,.42,'deded7')
            q.box(m,x,dy-.066,z+.22,.48,.11,.095,'efeee6')
            m.ellipsoid(q.p(x,dy-.115,z+.21),.033,.027,.033,c,n=7,rows=4)
    q.beam(m,(0,-.612,3.1),(0,-.605,5.469),.055,.041,'deded8')
    for j in range(5):m.ellipsoid(q.p(0,-.635,3.41+j*.45),.049,.036,.049,c,n=8,rows=4)
    q.rod(m,(0,0,5.45),(0,0,5.91),.368,c,DEF,18,r2=.29)
    q.rod(m,(0,0,5.48),(0,0,5.75),.466,c,DEF,22,r2=.4)
    for side in (-1,1):
        q.quad(m,[(.01*side,-.6,5.41),(.27*side,-.589,5.19),(.49*side,-.388,5.55),(.26*side,-.405,5.74)],'f0efe8')
    # Right hand of the cast figure is raised. Other hand rests along the seam.
    for a,b,r0,r1 in [((-.8,0,5.14),(-1.56,-.154,6.22),.43,.31),
                       ((-1.56,-.154,6.22),(-1.53,-.542,7.21),.34,.25),
                       ((.872,.01,5.16),(1.143,-.005,4.11),.392,.312),
                       ((1.143,-.005,4.11),(1.18,-.131,3.27),.33,.238)]:
        q.rod(m,a,b,r0,c,DEF,17,r2=r1)
        m.ellipsoid(q.p(*a),r0,r0,r0,c,n=16,rows=7)
    m.ellipsoid(q.p(1.18,-.114,3.09),.213,.258,.36,c,n=14,rows=7)
    m.ellipsoid(q.p(-1.514,-.548,7.34),.215,.121,.29,c,n=14,rows=7)
    for i in range(4):
        xx=-1.665+i*.099
        q.rod(m,(xx,-.575,7.46),(xx+(i-1.5)*.017,-.62,7.966-.047*abs(i-1)),.061,c,DEF,8,r2=.047)
    q.rod(m,(-1.364,-.55,7.32),(-1.224,-.6,7.55),.073,c,DEF,9,r2=.059)
    head=q.child(0,-.061,5.73,-.078)
    ruled_body(m,head,[(0,-.099,.068,.21,.242),(0,-.064,.143,.313,.348),(0,0,.31,.398,.437),
                        (0,0,.59,.417,.476),(0,.013,.86,.387,.425),(0,.017,1.005,.286,.352),
                        (0,.014,1.08,.097,.163)],c,DEF,28)
    for sx in (-1,1):
        m.ellipsoid(head.p(.401*sx,0,.494),.083,.094,.146,'e4e2da',n=12,rows=7)
        m.ellipsoid(head.p(.175*sx,-.418,.632),.142,.05,.043,c,n=11,rows=6)
        m.ellipsoid(head.p(.174*sx,-.43,.571),.091,.015,.019,'c4c4bd',n=11,rows=6)
        m.ellipsoid(head.p(.351*sx,.099,.75),.104,.358,.237,'ddddd6',n=11,rows=6)
    m.ellipsoid(head.p(0,.045,.933),.375,.417,.201,'e2e1da',n=21,rows=8)
    head.rod(m,(0,-.464,.596),(0,-.519,.395),.05,c,DEF,8,r2=.085)
    m.ellipsoid(head.p(0,-.426,.28),.137,.047,.043,'deddd5',n=13,rows=6)

def flag(m,fr,x,y,level,height=20.6):
    fr=fr.child(x,y,level)
    for j in range(3):fr.box(m,0,0,j*.18+.088,2.4-.48*j,2.4-.48*j,.184,'a39b8a')
    fr.rod(m,(0,0,.41),(0,0,height),.115,'b8bab9',STEEL,16,r2=.065)
    m.ellipsoid(fr.p(0,0,height+.052),.125,.125,.138,'d4b076',STEEL,n=11,rows=6)
    def pt(a,b,off=0):
        return fr.p(-a*.964,-.025+sin(a*3.8-b*.55)*(.048+a*.043)+a*.042+off,height-.19-b-.2*a+.095*sin(a*1.78))
    for j in range(12):
        for i in range(24):
            x0=i*3.6/24;y0=j*2.4/12
            m.quad(pt(x0,y0),pt(x0+.15,y0),pt(x0+.15,y0+.2),pt(x0,y0+.2),'ba1719')
    for x,y,r in [(.6,.60,.36),(1.20,.24,.12),(1.44,.48,.12),(1.44,.84,.12),(1.2,1.08,.12)]:
        ang=-pi/2 if r>.2 else atan2(.60-y,.60-x)
        v=[pt(x+cos(ang+i*pi/5)*r*(1 if i%2==0 else .382),y+sin(ang+i*pi/5)*r*(1 if i%2==0 else .382),-.014) for i in range(10)]
        for i in range(10):m.face([pt(x,y,-.015),v[i-1],v[i]],'f5c839')
