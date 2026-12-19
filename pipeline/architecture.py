"""Reusable elevations and roof carpentry. Unit is a metre.
Textured glazing is combined with actual pilasters, canopies, fins and parapets.
"""
from landscape import *
from materials import STYLES
from inscriptions import lettering

WARM='d8cdbb'
DARK='4b5458'
WINDOWS=('34444b','465b62','516869','303e43','698084','67777a','60777b','354951','495c66')
def glazed(m,f,x,y,z,w,h,panes=3,rows=2,fc='eae7dc',gc=None,frame=.075,lip=.065,detail=True):
    """Inset glass plane and projected metal frames; face is toward local -y."""
    gc=gc or WINDOWS[seed((round(x*371.5),round(y),round(z)))%len(WINDOWS)]
    f.plane(m,x,y,z,w,h,'242c2e')
    f.plane(m,x,y-.022,z,w-frame*1.1,h-frame*1.1,gc,GLASS)
    if not detail:
        for i in range(1,panes):
            f.plane(m,x-w/2+i*w/panes,y-.038,z,frame,h,fc,STEEL)
        return
    for j in range(panes+1):
        xx=x-w/2+frame*.5+(w-frame)*j/panes
        f.box(m,xx,y-lip*.55-.027,z,frame,lip,h,fc,STEEL,faces=(0,1,3),base=False,top=False)
    for i in range(rows+1):
        k=(.71 if rows==2 and i==1 else i/rows)
        zz=z-h/2+frame*.5+(h-frame)*k
        f.box(m,x,y-lip*.62-.032,zz,w,lip,frame,fc,STEEL,faces=(0,))
    if h>1.6 and w>1.0:
        f.box(m,x,y-.11,z-h*.5-.038,w+.17,.24,.085,tint(fc,1.04),DEF,base=False)
def external_ac(m,f,x,y,z,w=.8):
    q=f.child(x,y,z)
    q.box(m,0,0,0,w,.32,.54,'b5b7ad',STEEL,faces=(0,1,3),topcol='d6d8cd')
    q.plane(m,-.10,-.168,0,.45,.43,'7a8382')
    for j in range(5):q.plane(m,-.10,-.175,-.16+.08*j,.45,.027,'c9cbc3')
    q.plane(m,.26,-.17,.11,.14,.065,'647c8d')
def fluted(m,f,x,y,z,w,d,h,c='dad0bd',pilaster=True):
    f.box(m,x,y,z+h*.5,w,d,h,c)
    if pilaster:
        for zz,k,hh in [(z+.11,1.19,.22),(z+h-.16,1.18,.32),(z+h-.37,1.073,.135)]:
            f.box(m,x,y,zz,w*k,d*k,hh,tint(c,.95))
def stair(m,f,x,y,z,width,rise,treads=5,run=.36,col='c3bdac',rails=False,base=.32):
    """Top step touches local y. Run is along -y."""
    if rise<.01:return
    step=rise/treads
    for j in range(treads):
        ht=rise-step*j
        f.box(m,x,y-(j+.5)*run,z+ht/2-base/2,width,run+.012,ht+base,col,DEF,base=False,faces=(0,1,3),topcol=tint(col,1.04))
    if rails:
        for side in [-1,1]:
            xx=x+side*(width/2-.21)
            for t in np.linspace(0,1,max(2,treads//4)):
                f.rod(m,(xx,y-run*treads*t,z+rise*(1-t)-.15),(xx,y-run*treads*t,z+rise*(1-t)+.94),.037,'999c96',n=6)
            for ht in (.42,.95):
                f.rod(m,(xx,y,z+rise+ht),(xx,y-run*treads,z+ht),.04,'a2a09a',n=6)
def door(m,f,w,h,c='273c40',fc='b4b8ac',n=4,details=True):
    glazed(m,f,0,-.046,h*.5,w,h,n,2,fc,c,.085,.10,details)
    if details:
        for i in range(1,n,2):
            for q in (-.11,.11):
                f.box(m,-w*.5+w*i/n+q,-.207,h*.36,.038,.045,.53,'ddd4be',STEEL)
        f.plane(m,0,-.192,h*.444,w,.065,'af763e')
def portal(m,f,w,height,style,rich=True,step=.46):
    a=STYLES[style]
    factor=.65 if style in ('house','dorm','warmdorm') else .92
    w=min(w,7.9)*factor
    h=min(height,5.75)
    c=tint(a[0],.94);t=tint(a[0],1.045)
    f.box(m,0,-.29,step*.5-.2,w+.48,1.,step+.4,c,DEF,base=False)
    if rich:stair(m,f,0,-.785,0,w+.47,step,max(2,round(step/.15)),.38)
    else:f.box(m,0,-1.06,step*.28-.17,w+.54,.65,step*.59+.34,c,base=False)
    f.box(m,0,-.068,h*.46+step,w*.96,.19,h*.915,c,base=False,faces=(0,1,3))
    door(m,f.child(0,-.136,step),w*.82,h*.82,'304143','b9bbb2',4 if w>4 else 2,rich)
    f.box(m,0,-1.12,h*.87+step,w+.59,2.35,.25,t,DEF)
    f.box(m,0,-1.12,h*.87+step+.16,w+.73,2.46,.105,'646a68',STEEL,base=False)
    if rich:
        for sx in (-1,1):
            f.box(m,sx*(w*.5-.1),-1.7,(h*.87+step)*.5,.26,.31,h*.87+step,c,DEF,base=False)
def stripe(m,a,b,z,thick,depth,col,mat=DEF,endcaps=False):
    dx,dy=b[0]-a[0],b[1]-a[1]
    l=hypot(dx,dy)
    if l<.002:return
    angle=atan2(dy,dx);n=dy/l,-dx/l
    mid=((a[0]+b[0])*.5+n[0]*depth*.45,(a[1]+b[1])*.5+n[1]*depth*.45)
    m.box(*mid,z,l+.035,depth,thick,col,angle,mat,faces=(0,1,3) if endcaps else (0,))
def hip(m,frm,w,d,z,rise,color='71645e',pitched='hip',wall='c4b9a1',material='Tile',eave=.45,details=True):
    """Full volumetric pitched roof. Ridge parallel to frame x."""
    dx=w/2+eave;dy=d/2+eave
    h=z+rise
    r=max(.3,dx-(dy*.96 if pitched=='hip' else .02))
    sl=sqrt(dy*dy+rise*rise)
    q=[frm.p(-dx,-dy,z),frm.p(dx,-dy,z),frm.p(dx,dy,z),frm.p(-dx,dy,z)]
    ridge=[frm.p(-r,0,h),frm.p(r,0,h)]
    for j in (0,2):
        a,b=(0,1) if not j else (1,0)
        m.quad(q[j],q[j+1],ridge[b],ridge[a],color,material,uv=((0,sl/4),(2*dx/4,sl/4),((dx+r)/4,0),((dx-r)/4,0)))
        m.beam(q[j],q[j+1],.22,.22,tint(color,.81),STEEL,False)
    for j in (1,3):
        ri=ridge[1 if j==1 else 0]
        qp=q[(j+1)%4]
        if pitched=='hip':
            m.face([q[j],qp,ri],color,material,[(0,sl/4),(dy*.5,sl/4),(dy*.25,0)])
            if details:
                m.beam(q[j],ri,.186,.17,tint(color,.89),DEF,False)
                m.beam(qp,ri,.186,.17,tint(color,.89),DEF,False)
        else:
            m.face([q[j],qp,ri],wall,DEF)
            m.beam(q[j],ri,.17,.18,tint(wall,1.05))
            m.beam(qp,ri,.17,.18,tint(wall,1.05))
    m.beam(*ridge,.28,.27,tint(color,1.13),DEF)
    frm.box(m,0,0,z-.092,dx*2,dy*2,.185,tint(wall,.88),DEF,top=False)
def plant(m,f,x,y,z,w,d,h,kind='mechanical',rich=True):
    """Local roof equipment: screened stair enclosures, condensers and skylights."""
    if kind=='room':
        f.box(m,x,y,z+h*.5,w,d,h,'bebcb0',DEF,base=False)
        f.box(m,x,y,z+h+.08,w+.32,d+.32,.16,'8d908d',ROOF,base=False,meters=5)
        f.plane(m,x,y-d/2-.015,z+.47*h,w*.61,h*.49,'464f50')
        if rich:
            for j in range(5):f.plane(m,x,y-d/2-.035,z+.28*h+j*h*.094,w*.61,h*.033,'a5a79d')
        return
    if kind=='sky':
        f.box(m,x,y,z+h*.4,w,d,h*.8,'696e6c',DEF,base=False)
        f.box(m,x,y,z+h*.86,w+.04,d+.04,h*.29,'7f999b',GLASS,base=False)
        if rich:
            for t in np.linspace(-.5,.5,max(3,round(w/1.35))):
                f.box(m,x+t*w,y,z+h+.025,.093,d,.075,'d1d0c2',STEEL,base=False)
        return
    f.box(m,x,y,z+h*.5,w,d,h,'989d96',STEEL,base=False,topcol='c2c4b8')
    f.plane(m,x,y-d*.5-.013,z+h*.5,w*.86,h*.66,'6b7573')
    if not rich:return
    r=min(d,w)*.34
    count=max(1,min(4,int(w/(r*2+.1))))
    for j in range(count):
        xx=x+w*((j+.5)/count-.5)
        f.rod(m,(xx,y,z+h-.011),(xx,y,z+h+.08),r,'4d5758',STEEL,8)
        f.rod(m,(xx,y,z+h+.062),(xx,y,z+h+.092),r*.32,'9ea49f',STEEL,6)
def plant_roof(m,p,z,style,R,detailed=0):
    if p.area<125:return
    x,y,w,d,angle=fitrect(p)
    fr=Frame(x,y,angle,z)
    # Sample natural strips, placing ventilation groups only where the footprint fits.
    inner=p.buffer(-1.18,join_style=2)
    if inner.is_empty:return
    shapely.prepare(inner)
    count=min(13,max(1,round(p.area/540))) if detailed else min(5,max(1,round(p.area/900)))
    accepted=[]
    for i in range(count*16):
        if len(accepted)>=count:break
        x=R.uniform(-w*.43,w*.43);y=R.uniform(-d*.41,d*.41)
        sel=len(accepted)
        kind='room' if sel==0 and p.area>280 or sel%5==4 else ('sky' if (sel%3==0 and style!='house') else 'mechanical')
        rw,rh,ht=(R.uniform(4.1,7.9),R.uniform(3.3,5),R.uniform(2.45,3.22)) if kind=='room' else (R.uniform(2,4.9),R.uniform(1.35,2.6),R.uniform(.62,1.31))
        if any(abs(x-x0)<rw/2+r/2+1.6 and abs(y-y0)<rh/2+dd/2+1.4 for x0,y0,r,dd in accepted):continue
        if not shapely.contains_xy(inner,*fr.xy(x,y)):continue
        if not inner.contains(fr.rect(x,y,rw,rh)):continue
        accepted.append((x,y,rw,rh))
        plant(m,fr,x,y,0,rw,rh,ht,kind,rich=detailed>=1)
        if detailed and kind=='mechanical' and inner.contains(fr.rect(x,y+rh+.78,rw,rh)):
            plant(m,fr,x,y+rh+.78,0,rw,rh,ht,'mechanical',True)
            fr.box(m,x+rw*.25,y+rh*.5,.35,.17,1.35,.17,'aeb4b0',STEEL)
    if detailed and len(accepted)>2 and p.area>1300:
        for i,(x,y,w,d) in enumerate(accepted[:5]):
            if i==0:continue
            xx=accepted[i-1][0]
            if abs(x-xx)>3 and inner.contains(fr.rect((x+xx)/2,y,abs(x-xx),.35)):
                fr.box(m,(x+xx)/2,y,.27,abs(x-xx),.32,.30,'989c9d',STEEL)

def flatroof(m,g,z,c,trim='cbc3b0',mat=ROOF,detail=1,cap=.36,parapet=.51,over=.19,style='ivory'):
    """Walkable roof with an inner upstand. Solid cornice below parapet."""
    if g.is_empty:return
    p=g.buffer(over,join_style=2,mitre_limit=1.75).simplify(.045)
    if p.is_empty:return
    a=dominant(g)
    m.flat(p,z,c,mat,scale=6.,angle=a)
    m.walls(p,z-cap,z,tint(trim,.87))
    m.flat(p,z-cap,tint(trim,.76),DEF,down=True)
    if parapet>.01:
        inside=p.buffer(-(.26 if detail else .32),join_style=2,mitre_limit=1.8)
        ring=p.difference(inside)
        m.extrude(ring,z-.008,z+parapet,tint(trim,.83),DEF,capcol=trim,base=False)
    if detail>=2:
        for a,b,l,u,n in sides(g):
            if l>8:stripe(m,a,b,z-.59,.12,.27,tint(trim,.73),STEEL)

def facade(m,p,z0,z1,n,style,R,detail=1,base=True,orientation=None,allow_doors=True,blocked=None,no_frames=False,foot=.35,tone=None):
    """Draw continuous facades following every exterior edge and internal courtyard."""
    h=z1-z0
    if h<1.1:return
    wall,roof,frame,bay,ww,wh,nwin=STYLES[style]
    residential=style in ('warmdorm','dorm','house','highrise')
    glazedstyle=style in ('glass','modern','graphite','arena')
    industrial=style in ('workshop','market','shed')
    lvl=(h-foot)/n
    wallcol=rgb(wall)
    if tone is None:tone=R.uniform(.94,1.)
    selected=cliprgb(tint(WHITE,tone))
    bottom=cliprgb(tint(selected,.83 if detail else .76))
    direction=dominant(p) if orientation is None else orientation
    edges=list(sides(p))
    doors=[]
    if base:
        # A deep skirt is intentional, e.g. on the steep grades of the north side.
        m.walls(p,z0-4.1,z0+foot,tint(wallcol,.53),DEF,topcol=tint(wallcol,.66))
        m.flat(p,z0-4.1,tint(wallcol,.36),DEF,down=True)
    else:m.flat(p,z0,tint(wallcol,.57),DEF,down=True)
    if not base and foot>0:m.walls(p,z0,z0+foot,wallcol)
    for a,b,l,u,nm in edges:
        angle=atan2(u[1],u[0])
        num=max(1,round(l/bay))
        if detail>=2 and style in ('east9','west12'):num=max(1,round(l/4.4))
        width=l/num
        xx,yy=(a[0]+b[0])/2,(a[1]+b[1])/2
        if blocked is not None and shapely.contains_xy(blocked,xx+.15*nm[0],yy+.15*nm[1]):continue
        shortside=abs(u[0]*cos(direction)+u[1]*sin(direction))<.46 and l<20.5
        no_glass=(l<2.26 or shortside and residential and l<18.5 and not style=='highrise' or style=='shed' and l<8.5)
        if no_glass:
            co=tint(wallcol,tone*.963)
            m.quad((*a,z0+foot),(*b,z0+foot),(*b,z1),(*a,z1),co,'Brick' if style in ('heritage','brick') else DEF,
                   uvrect(0,-h/5,l/5,0),cols=(tint(co,.75),tint(co,.75),co,co))
        else:
            st=R.randrange(4)*.25;row=R.randrange(4)*.25
            m.quad((*a,z0+foot),(*b,z0+foot),(*b,z1),(*a,z1),selected,'Facade_'+style,
                   uvrect(st,row-n*.25,st+num*.25,row),cols=(bottom,bottom,selected,selected))
        if l<4 or no_frames:continue
        f=Frame(xx,yy,angle,z0)
        if l>8. and (detail>=1 or not shortside):
            stripe(m,a,b,z0+foot,.14,.14,tint(wallcol,.84))
        if l>7.25 and not no_glass and detail>=1:
            # Real vertical ribs, balcony belts and deep shadow ledges.
            if glazedstyle or style in ('east9','west12','highrise','cream'):
                gap=2 if n>10 and detail<2 else 1
                for k in range(1,n,gap):
                    col=tint(wallcol,.94) if style!='glass' else 'bdc5c2'
                    stripe(m,a,b,z0+foot+k*lvl-.14,.27,.38 if detail>1 else .25,col,DEF)
            if style in ('modern','highrise','stone','east9','west12','limestone','cream','warmdorm','glass') and l>12:
                spacing=1 if (detail>1 and style!='warmdorm') else (2 if style not in ('warmdorm','cream') else 4)
                for i in range(spacing,num,spacing):
                    d=.25 if not glazedstyle else .31
                    f.box(m,i*width-l/2,-d*.45,(foot+h)/2,.29 if style!='glass' else .16,d,h-foot,
                          tint(wallcol,1.045) if style!='glass' else 'b2b9b5',DEF,base=False,top=False,faces=(0,1,3))
            if l>14 and detail>=2 and n<10 and style in ('ivory','stone','heritage','dorm','house'):
                for k in range(n):
                    stripe(m,a,b,z0+foot+(k+.19)*lvl,.095,.21,tint(wallcol,1.045))
            if l>11 and not glazedstyle and style!='brick':
                for i in range(1 if l<40 else 2):
                    xx=(-l/2+.24) if not i else (l/2-.24)
                    f.box(m,xx,-.088,h/2,.105,.195,h-.18,'979991',STEEL,base=False,top=False,faces=(0,1,3))
        if base and allow_doors and l>=7.1:
            score=l*(.81-.31*nm[1])
            doors.append((score,f,l))
    if doors:
        for i,(_,f,l) in enumerate(sorted(doors,reverse=True,key=lambda v:v[0])[:2 if p.area>2900 and detail>0 else 1]):
            w=min(l*.45,(4.3 if residential else 6.5),3.0 if p.area<300 else 8.)
            if w>=2.2:portal(m,f,w,min(5.3,lvl*.94),style,detail>0)
    return wallcol

def slopes(b,p,R):
    x,y,w,d,a=fitrect(p)
    fullness=p.area/max(1,w*d)
    if fullness<.80 or d<4.5 or d>24 or w<d*1.26:return None
    if b.style=='house':
        if -538<b.x<-125 and b.y>157 or -1075<b.x<-880 and b.y>204:return 'hip',R.choice(('b26747','ae5940','a75439','aa503a'))
        return 'hip',R.choice(('575650','565550','5e5d5a','6b6458','745f4c'))
    if b.style in ('brick','heritage'):return 'gable',('af5e47' if b.style=='brick' else '5f615f')
    if b.style=='dorm' and b.zone=='沁苑与东区' and b.y<-320:return 'hip','ae624b'
    if b.style in ('dorm','warmdorm') and b.zone not in ('紫菘','韵苑') and R.random()>.46:return 'hip','62635e'
    if b.style=='workshop' and b.levels<=2:return 'gable',R.choice(['597781','8b918e','6c7a7c'])
    return None

def dorm_features(m,b,p,z,h,R):
    # The major classroom/dormitory blocks preserve their original footprints.
    # Service balconies, drying rails and stair landings stand proud of the wall.
    x,y,w,d,a=fitrect(p)
    body=STYLES[b.style][0]
    if b.style=='warmdorm':body=R.choice(['d3b59e','c7ab93','c9ae9a','d1b4a1'])
    elif b.style=='dorm':body='c9c4b1'
    regular_dorm=b.style in ('warmdorm','dorm')
    rail=R.choice(['c5ccc7','b7bcb5','9ba39c'])
    span=(h-.35)/b.levels
    south=False
    for aa,bb,l,u,nm in sides(p):
        fr=Frame((aa[0]+bb[0])/2,(aa[1]+bb[1])/2,atan2(u[1],u[0]),z)
        if abs(nm[0])>.86 and l>8.5 and l<19:
            # Service reveals and stairwell glazing on the short faces.
            if regular_dorm and l>10.2:
                fr.box(m,-l*.18,-.10,h/2,2.49,.25,h-.1,tint(body,.94),faces=(0,1,3),base=False)
                for i in range(b.levels):
                    fr.plane(m,-l*.18,-.24,span*(i+.51),1.36,1.51,'4b5d60',GLASS)
                    fr.plane(m,-l*.18,-.25,span*(i+.52),.05,1.54,'bec2bb')
            if regular_dorm and b.name and l>9.5:
                fr.box(m,l*.21,-.088,h-2.56,2.1,.18,1.13,'734434',base=False)
                lettering(m,fr,b.name[-4:],l*.21,-.193,h-2.56,1.89,.44,'fff4ce',.017,'hei',.06,solid=False)
            continue
        if l<23 or not regular_dorm or nm[1]>-.50:continue
        south=True
        count=max(4,round(l/STYLES[b.style][3]))
        delta=l/count
        for j in range(1,b.levels):
            hh=.35+j*span
            fr.box(m,0,-.42,hh+.02,l-.13,.86,.15,tint(body,.91),faces=(0,1,3))
            fr.box(m,0,-.81,hh+.49,l-.16,.14,.82,body,faces=(0,1,3),base=False)
            fr.box(m,0,-.842,hh+1.06,l-.15,.055,.06,rail,STEEL,faces=(0,1,3),base=False)
            if j%2 or b.zone=='韵苑':
                fr.box(m,0,-.86,hh+2.44,l-.27,.054,.048,rail,STEEL,faces=(0,1,3),base=False)
            # Scattered linen, only in residential areas.
            for _ in range(R.randrange(1,max(2,round(count*.33)))):
                xx=(R.randrange(count)+.44)*delta-l/2
                for jj in range(R.randrange(1,4)):
                    ww=R.uniform(.32,.63);ll=R.uniform(.49,1.03)
                    fr.plane(m,xx+jj*.53-.42,-.89-jj*.017,hh+2.44-ll/2,ww,ll,R.choice(['d5d7d3','a2aab5','9f625c','978267','465767','e6d7be','817767']))
        for i in range(count+1):
            xx=-l*.5+.095+i*(l-.19)/count
            fr.box(m,xx,-.42,h/2+.13,.13,.88,h-.26,tint(body,1.02),faces=(0,1,3),base=False)
    if regular_dorm and b.zone in ('韵苑','紫菘') and d<24 and w>28 and p.area>w*d*.82:
        frm=Frame(x,y,a,z+h)
        for xx in (-w*.315,w*.315):
            if not p.contains(frm.rect(xx,0,4.5,5)):continue
            plant(m,frm,xx,0,0,4.5,5.,2.2,'room',False)
        # Parapet over the southern line of balconies.
        if south:frm.box(m,0,-d*.5-.39,.005,w,.94,.25,tint(body,1.06),faces=(0,1,3))

def regular(m,b,f,detail=1):
    p=f.g.simplify(.095);R=rng(b.id)
    z=b.ground;h=b.height
    sty=b.style
    wall,roof=STYLES[sty][:2]
    if b.group=='配套设施' and b.area<320:detail=0
    if b.group=='居住' and b.style=='house':detail=0 if b.area<510 else 1
    if b.custom=='towers':detail=1
    gable=slopes(b,p,R)
    if sty in ('dorm','warmdorm','house') and b.area>220:
        dorm_features(m,b,p,z,h-.32 if gable else h,R)
    if gable:
        cx,cy,w,d,a=fitrect(p)
        mat='Zinc' if sty in ('workshop','shed') else 'Tile'
        rise=clamp(d*(.20 if sty=='brick' else .144),1.25,3.6)
        eave=z+h-.32
        facade(m,p,z,eave,b.levels,sty,R,detail)
        hip(m,Frame(cx,cy,a),w,d,eave,rise,gable[1],gable[0],wall,mat,details=detail>0)
        if w>28 and sty not in ('brick','heritage','workshop'):
            fr=Frame(cx,cy,a,eave)
            turns=max(1,min(5,round(w/17)))
            for j in range(turns):
                x=(j+.5-turns/2)*w/turns
                fr.box(m,x,.12*d,rise*.59,.78,.68,rise*1.12,'9e998a',DEF,base=False)
                fr.box(m,x,.12*d,rise*1.15,.94,.79,.14,'b6b3a9',DEF,base=False)
        return
    facade(m,p,z,z+h,b.levels,sty,R,detail)
    col=roof
    if b.style=='warmdorm':col=R.choice(('898783','a09b90','767e80','8c8c85','616568'))
    elif b.style=='house':col=R.choice(('6a675f','5e605d','716e62'))
    elif b.style=='workshop':col=R.choice(('6d8189','667980','939697'))
    flatroof(m,p,z+h,tint(col,R.uniform(.9,1.10)),wall,ROOF,detail,parapet=.49 if b.area>550 else .28)
    plant_roof(m,p,z+h-.008,sty,R,detailed=detail)
    if b.style=='highrise' and b.area>570:
        # Recessed stair cores repeat through the full height.
        for a,b1,l,u,nm in sides(p):
            if l<29:continue
            f1=Frame((a[0]+b1[0])/2,(a[1]+b1[1])/2,atan2(u[1],u[0]),z)
            f1.box(m,0,-.18,h/2,3.2,.56,h+.19,'ab8564' if b.id.startswith('w148706') else 'b9ad9d',base=False,faces=(0,1,3))
            f1.plane(m,0,-.472,h/2,1.5,h-.85,'476169',GLASS)
            for j in range(1,b.levels):f1.plane(m,0,-.492,j*(h-.3)/b.levels,1.66,.26,'cabba3')
            f1.box(m,0,.61,h+1.,3.5,2.2,2.0,'d3c8b2',base=False,topcol='999790')
    if b.custom=='towers' and b.id in ('w1487063536','w1487063537'):
        # Warm ceramic vertical strips and a pale external frame on the new residences.
        for a,b1,l,u,nm in sides(p):
            if l<8:continue
            fr=Frame((a[0]+b1[0])/2,(a[1]+b1[1])/2,atan2(u[1],u[0]),z)
            count=round(l/3.20)
            for j in range(count):
                xx=-l/2+j*l/count
                fr.box(m,xx,-.37,h/2,.52,.8,h,'eee7d5',DEF,faces=(0,1,3),base=False)
                for k in range(1,b.levels,2):
                    if R.random()<.6:
                        fr.box(m,xx+.73,-.28,(k+.95)*h/b.levels,.65,.55,5.85,R.choice(['aa794d','a07351','a3856f','d4d2c8']),DEF,faces=(0,1,3),base=False)
            for j in range(2,b.levels,2):
                stripe(m,a,b1,z+h*j/b.levels,.26,.92,'f0e6d8')
    if b.name and detail and b.area>1100 and b.group in ('教学科研','行政服务','文化场馆','生活服务'):
        # One individually addressable name board on the main entrance.
        selected=max(sides(p),key=lambda v:v[2]*(.81-.31*v[4][1]))
        a,bb,l,u,nm=selected
        if l>10:
            ff=Frame((a[0]+bb[0])/2,(a[1]+bb[1])/2,atan2(u[1],u[0]),z)
            text=b.name.split('/')[0].split(' ')[0][:14]
            wd=min(6.8,len(text)*.56)
            ff.box(m,0,-2.315,min(5.3,(h-.35)/b.levels*.94)*.87+.52,wd+.3,.17,.65,'a7987e',DEF)
            lettering(m,ff,text,0,-2.41,min(5.3,(h-.35)/b.levels*.94)*.87+.52,wd,.44,'302f2a',.02,'hei',.24,solid=False)

def make_name(b):
    return (b.name or b.addr or b.zone+' · '+b.group)+'  '+b.id
def building_mesh(g,key):
    c=g.c;f=c.bld[key];b=c.specs[key]
    m=Mesh(make_name(b),layer='architecture',feature=key,category=b.group,zone=b.zone,title=b.name,
           levels=b.levels,height=b.height,heightBasis=b.evidence,footprint=b.geometry,base=b.ground,style=b.style)
    return f,b,m

if __name__=='__main__':
    g=ground()
    custom={'south1','libcore','libold','libnew','history','historyAnnex','pagoda','arena','arenabase','pool',
       'west12','east9','east17','optics','cs','engineering','gravity','wutong','management','activity','yifu',
       'eastgym','bleachers','eastComplex','south4','canteen','pulsed','zigong','waterside','deck','eastgate'}
    js=BinaryGLTF('Hongshan · residences and academic buildings')
    for k,b in g.c.specs.items():
        if b.custom in custom:continue
        f,b,m=building_mesh(g,k)
        regular(m,b,f)
        js.mesh(m)
    js.write(OUT/'buildings.glb')
