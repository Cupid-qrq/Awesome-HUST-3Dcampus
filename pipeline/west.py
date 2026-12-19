"""Historic buildings, reading rooms and academic courtyards west of the viaduct."""
from axis import *

def panel_grid(m,f,w,h,nx=6,ny=4,post=.34,band=.86,material='e4dfd3',tintglass='435965',depth=.26,details=False):
    """Stone frame with glazed infill, centered on local x and beginning at z=0."""
    f.plane(m,0,-.016,h/2,w,h,tintglass,GLASS)
    for i in range(nx+1):
        x=(w-post)*(i/nx-.5)
        f.box(m,x,-depth*.5-.022,h/2,post,depth,h,material,DEF,base=False,faces=(0,1,3))
        if i<nx:
            for j in range(1 if not details else 2):
                q=x+(w-post)/nx*(j+1)/(2 if not details else 3)
                f.plane(m,q,-.038,h/2,.066,h,'858e8b',STEEL)
    for j in range(ny+1):
        z=band*.5+(h-band)*j/ny
        f.box(m,0,-depth*.536-.04,z,w+.12,depth+.035,band,material,DEF,faces=(0,1,3))
        if j<ny:
            f.plane(m,0,-.049,z+(h-band)*.72/ny,w,.084,'929791',STEEL)
            if details:
                for k in range(nx):
                    x=(k+.5-nx*.5)*(w-post)/nx
                    if seed((k,j,int(f.x)))%7<2:
                        f.plane(m,x,-.025,z+(h-band)*.5/ny,.92*(w/nx-post),h/ny*.59,
                           ['688083','4b6570','82908a','475f66'][seed((k,j))%4],GLASS)
def deep_portal(m,root,w=12,rise=1.0,top=5.5,depth=4.2,sides=4,clr='c7c4b9',sign=''):
    roof=top+rise
    root.box(m,0,-depth/2,rise*.5-.45,w+1.5,depth+.08,rise+.91,'b6ad9f',DEF,base=False)
    stair(m,root,0,-depth,0,w+1.3,rise,max(3,round(rise/.154)),.365,'bfb4a3',True)
    root.box(m,0,-.17,roof/2,w,.45,roof,'6f7772',GLASS)
    for x in np.linspace(-w*.5+.3,w*.5-.3,sides):
        root.box(m,x,-depth+.51,(roof+rise)/2,.52,.58,roof-rise,clr)
    for i in range(3):
        door(m,root.child(w*.29*(i-1),-.41,rise),w*.277,min(top*.81,3.72),'32444a','727876',4,True)
    root.box(m,0,-depth*.5,roof,w+2.21,depth+1.77,.55,clr,DEF)
    root.box(m,0,-depth*.5,roof+.37,w+2.38,depth+1.87,.21,'686d6b',STEEL,base=False)
    if sign:
        root.box(m,0,-depth-.9,roof+.27,w+.5,.24,1.47,clr)
        lettering(m,root,sign,0,-depth-1.03,roof+.33,min(w*.89,len(sign)*1.64),1.02,'502f24',.045,'kai',.32)

def library(m,b,f,g):
    z=b.ground
    fr=Frame(-1044.,-219.,-.096,z)
    p=f.g;R=rng(b.id)
    gold='c9ac82';gold2='d3b991';sand='bf9d73'
    if b.custom=='libcore':
        # The west reading hall. The curtain wall is recessed behind vertical
        # book-like fins, a characteristic view of the library from the west.
        facade(m,p,z,z+24.52,6,'limestone',R,1,allow_doors=False,orientation=fr.a)
        flatroof(m,p,z+24.52,'b6a785',gold,ROOF,1,parapet=.69)
        west=fr.child(-66.92,-16.7,0,-pi/2)
        panel_grid(m,west,90.,24.42,32,6,.3,1.04,sand,'3c4641',.49,True)
        for x in np.linspace(-44.92,44.92,47):
            west.box(m,x,-1.06,13.14,.174,2.37,22.58,gold,DEF,faces=(0,1,3))
        for h in [2.05,10.06,18.12,24.38]:
            west.box(m,0,-1.12,h,91.65,2.62,.236,gold)
        west.box(m,0,-1.05,25.05,93.,2.62,.61,'d4ba8f')
        # End stair towers and roof vents.
        for y in [-55,23.9]:
            fr.box(m,-53.23,y,26.55,14.8,10.61,5.22,gold)
            fr.box(m,-53.23,y,29.23,15.3,11.2,.29,'9e8c73')
            staircore=fr.child(-45.75,y,1.9,pi/2)
            panel_grid(m,staircore,7.12,26.18,4,7,.105,.19,'797369','4a5352',.18)
        for y in np.arange(-42,18,6.1):plant(m,fr,-58.05,y,24.5,4.45,3.72,1.52,'mechanical',True)
        for j in range(3):plant(m,fr,-32+j*14,-58,24.5,7.5,4.,2.81,'room')
        # Curved junction between the stacks and the south reading rooms.
        q=fr.child(-21,-65.5)
        arc=[(-10*cos(pi*k/16),-5*sin(pi*k/16)) for k in range(17)]
        curve=q.to_world(Polygon(arc))
        for i in range(5):
            m.extrude(curve,z+4.42*i,z+4.42*i+4.36,sand,DEF,base=False)
            for a,b1 in zip(arc,arc[1:]):
                m.quad(q.p(*a,4.42*i+1.45),q.p(*b1,4.42*i+1.45),q.p(*b1,4.42*i+3.38),q.p(*a,4.42*i+3.38),'435158',GLASS)
        return
    if b.custom=='libold':
        # Fluted columns and double-height vertical fenestration of the old wing.
        facade(m,p,z,z+14.25,3,'stone',R,0,allow_doors=False)
        flatroof(m,p,z+14.25,'95908a','d4c7aa',ROOF,1,parapet=.42)
        side=fr.child(52.37,-80,0,pi/2)
        panel_grid(m,side,11.22,13.95,4,3,.47,.55,'d2c8b7','424c4a',.38)
        for sx in [-5.64,-2.76,0,2.76,5.64]:
            side.box(m,sx,-.6,7.18,.58,1.06,14.44,'daceb5')
        entry=fr.child(-2.8,-91.85)
        panel_grid(m,entry,22.4,14.1,7,3,.6,.61,'d5cab4','3f504f',.47)
        deep_portal(m,entry,11.4,1.04,4.15,3.37,4,'c8bda5')
        for j in range(-1,2):
            plant(m,fr,-31.4+3.8*j,-79.2,14.25,2.62,1.8,1.4,'mechanical',True)
        return
    # Main front faces east. The suspended lintel spans an open entry, so split
    # the ground floor footprint instead of extruding the enclosed map polygon.
    entrance=fr.child(40.38,1.97,0,pi/2)
    local=fr.to_local(p)
    cut=box(26.,-10.88,48.,15.39)
    arms=fr.to_world(local.difference(cut))
    facade(m,arms,z,z+22.15,5,'limestone',R,1,allow_doors=False)
    flatroof(m,arms,z+22.15,'839395',gold2,'Zinc',1,parapet=.27)
    for a,b1,le,u,n in sides(arms):
        if le>44:
            q=Frame((a[0]+b1[0])/2,(a[1]+b1[1])/2,atan2(u[1],u[0]),z)
            for k in range(5):
                q.box(m,0,-.104,1.05+4.32*k,le,.26,1.50,gold)
                q.box(m,0,-.217,3.95+4.32*k,le,.44,.18,'8c7352')
            for dx in np.linspace(-le/2+.54,le/2-.54,round(le/3.15)):
                q.box(m,dx,-.186,10.9,.135,.46,21.82,'bc9c75',faces=(0,1,3),base=False)
    for y,width in [(-21.27,17.2),(22.51,14.12)]:
        e=fr.child(39.67,y,0,pi/2)
        e.box(m,0,-.68,9.55,width+.53,1.62,19.45,'524c46',GLASS)
        e.box(m,0,-1.93,10.89,width-2.18,1.49,21.94,gold2,'StoneGrain',meters=5)
        e.box(m,0,-1.24,19.66,width+.63,3.08,6.12,gold2,'StoneGrain',meters=4)
        for zz in np.arange(.63,21.5,1.09):
            e.plane(m,0,-2.685,zz,width-2.82,.021,'a9906e')
        for dx in np.arange(-width*.5+1.76,width*.5-1.35,2.07):
            e.plane(m,dx,-2.689,10.98,.018,21.47,'ac906e')
        fr.box(m,0,y,22.39,80.05,width-.51,.44,'819394','Zinc',meters=5.64)
        for ys in np.linspace(-.47,.47,9):
            fr.box(m,0,y+ys*width,22.64,80.21,.09,.112,'7b8484',STEEL,base=False)
        for x in [-30,-13,3.4,21,32]:
            fr.box(m,x,y,22.78,.24,width-1.7,.16,'919a98',STEEL)
    # Two great wall piers, light slot, and a real void under the sign fascia.
    e=entrance
    e.box(m,0,6.13,14.84,26.57,12.,8.28,gold2,'StoneGrain',meters=4.2)
    e.box(m,0,6.12,19.09,26.72,12.25,.32,'687c83','Zinc',meters=4.6)
    e.box(m,0,-.106,13.26,25.21,.34,1.16,'b99c77')
    for xx in [-11.06,11.06]:
        e.box(m,xx,5.65,5.29,.96,11.93,11.16,gold)
        e.box(m,xx,5.63,11.41,1.04,12.2,1.06,gold2)
    for yy in [2.36,8.27]:
        e.box(m,0,yy,19.32,23.43,.081,.143,'b7bdbc',STEEL,base=False)
    lettering(m,e,'图 书 馆',0,.06,16.12,11.5,1.74,'423126',.127,'kai',.29)
    lettering(m,e,'华中科技大学',6.44,.069,14.49,4.45,.486,'43332b',.079,'kai',.13,solid=False)
    e.box(m,0,13.15,1.1,24.5,28.3,2.39,'bcb1a1','Paving',meters=5)
    stair(m,e,0,-1.,0,21.1,2.25,14,.39,'bab1a3',False)
    for x in [-11.4,11.4]:e.beam(m,(x,-6.25,.21),(x,-.65,2.4),.44,.48,'c3b498')
    deep_portal(m,fr.child(.37,1.8,2.,pi/2),13.74,.62,4.74,2.83,4,'d3c0a5')
    for v in [(-6.1,2.5,5.,13.),(6.,23.,12.,5.)]:
        plant(m,fr,v[0],v[1],22.21,v[2],v[3],2.46,'room')
    # Warm grid in the entrance plaza.
    for x in np.arange(47.,64,4.62):
        for y in np.arange(-61.,24.,4.62):
            pt=fr.xy(x,y)
            if g.z(*pt)>z+.57:continue
            fr.box(m,x,y,.065,4.56,4.56,.13,'cfc4b2','Paving',meters=3.4,base=False)

def museum(m,b,f,g):
    z=b.ground
    fr=Frame(-868,-350,-.102,z)
    R=rng(b.id)
    if b.custom=='historyAnnex':
        x,y,w,d,a=fitrect(f.g)
        body=Frame(x,y,a,z)
        facade(m,f.g,z,z+6.51,2,'heritage',R,1,allow_doors=False)
        hip(m,body,w,d,6.5,2.55,'68635d','gable','96513a')
        if w>38:
            body.box(m,0,0,8.96,w-3.25,3.9,1.06,'3f4848',GLASS)
            body.box(m,0,0,9.62,w-2.6,4.54,.3,'756e62','Tile',meters=5)
            for i in range(-11,12):
                for j in (-1,1):body.box(m,i*1.85,j*1.96,9.12,.074,.05,.74,'968d80')
        return
    p=fr.to_world(box(-62.7,-21.8,63.0,-4.86))
    q=fr.to_world(box(-62.7,-4.86,-22.95,22.45))
    facade(m,p,z,z+7.1,2,'heritage',R,2,allow_doors=False)
    facade(m,q,z,z+6.61,2,'heritage',R,1,allow_doors=False)
    hip(m,fr.child(.15,-13.33),125.7,16.95,7.09,3.25,'66635e','gable','94432c')
    for n in range(2):
        hx=-52.77+19.8*n
        hip(m,fr.child(hx,8.75,0,pi/2),27.3,19.75,6.51,2.81,'685e54','gable','a75d44')
    # Exposed weathering-steel portal trusses lead from the grass quad
    # through a new glass incision in the former mechanical workshop.
    gate=fr.child(.12,-4.86,0,pi)
    gate.box(m,0,-.28,4.28,8.27,1.,8.57,'313a39',GLASS)
    panel_grid(m,gate.child(0,-.81),7.52,8.75,4,4,.093,.16,'69483c','364a47',.102)
    door(m,gate.child(0,-1.14,.09),5.3,3.36,'354242','50372e',4,True)
    red='9e281d';red2='751f18'
    for yy in [-1.13,-3.06,-5.1,-7.13]:
        for side in (-1,1):
            for x in [3.29,3.83]:
                gate.box(m,side*x,yy,5.32,.22,.24,10.63,red,STEEL)
                gate.beam(m,(side*x,yy,10.38),(0,yy,14.0 if x>3.5 else 13.3),.24,.24,red,STEEL)
            for j in range(10):gate.beam(m,(side*3.3,yy,j+.33),(side*3.82,yy,j+1.2),.084,.12,red2)
        if yy==-7.13:
            gate.rod(m,(0,yy+.15,10.23),(0,yy-.13,10.23),1.7,'edeadd',DEF,34)
            gate.rod(m,(0,yy-.13,10.23),(0,yy-.153,10.23),1.49,'183f6c',DEF,34)
            gate.rod(m,(0,yy-.153,10.23),(0,yy-.173,10.23),1.36,'e5e2d8',DEF,34)
            lettering(m,gate,'@seal',0,yy-.18,10.23,2.65,2.65,'22436a',.044,'kai')
            for side,text in [(-1,'校史陈列馆'),(1,'华中科技大学')]:
                cell=6.49/len(text)
                for j,char in enumerate(text):
                    zz=8.36-(j+.5)*cell
                    gate.box(m,side*.932,yy+.04,zz,cell*.993,.173,cell-.02,'8d958c',STEEL)
                    gate.box(m,side*.932,yy-.059,zz,cell*.901,.066,cell-.142,'203746',GLASS)
                    lettering(m,gate,char,side*.932,yy-.117,zz,cell*.75,cell*.769,'ebcd89',.069,'hei')
    for sign in [-1,1]:
        for dx in [6.165,11.923,17.55]:
            boxwood(m,gate,dx*sign,-6.66,4.46,1.94,2.33,.157,sign+4)
        for xx in [3.57,9.22,14.93]:
            for y in [-.31,-5.73]:
                for i in range(11):
                    a=sign*(xx+i*.515)
                    gate.beam(m,(a,y,10.86-abs(a)*.102),(a+sign*.515,y,10.30-abs(a)*.102),.1,.103,red,STEEL)
            for delta in [-.17,.17]:
                gate.box(m,sign*(xx+2.805),-3.03,10.36-xx*.104+delta,5.875,.14,.135,red2,STEEL)
    for side in (-1,1):
        for x in [3.57,9.22,14.93,20.53]:
            height=10.85-x*.103
            for y in [-.31,-5.73]:
                gate.box(m,side*x,y,height*.5,.31,.265,height,red,STEEL)
                gate.box(m,side*(x+.49),y,height*.5,.15,.265,height-.13,red,STEEL)
                for j in range(8):
                    gate.beam(m,(side*x,y,j*1.08),(side*(x+.49),y,j*1.08+.87),.08,.077,red)
            gate.box(m,side*x,-3.,height,.35,5.88,.25,red,STEEL)
        for j in range(3):
            gate.beam(m,(side*(3.57+j*5.66),-5.73,10.45-j*.57),(side*(9.23+j*5.66),-5.73,9.88-j*.57),.2,.28,red,STEEL)
    # Courtyard lawn; paths connect the two entrance trusses.
    fr.box(m,0,13.2,.119,36.8,17.96,.25,'958e80')
    fr.box(m,0,13.2,.287,35.9,17.15,.17,'8b9e5c','Turf',meters=4.)
    fr.box(m,0,14.1,.376,24.8,14.64,.06,'80a247','Turf',meters=4.1)
    for xx in [-13.6,13.6]:fr.box(m,xx,13.2,.378,2.28,17.19,.072,'c4bcac','Paving',meters=3)
    for yy in [5.62,21.68]:fr.box(m,0,yy,.378,29.46,2.08,.073,'c4bcac','Paving',meters=3)
    for x in [-18.15,18.15]:fr.box(m,x,13.3,.298,.68,17.5,.31,'897659')
    fr.box(m,0,27.82,.109,124,6.6,.24,'b7a384','Paving',meters=5)
    fr.box(m,0,40.31,.11,18.97,12.8,.26,'ae9b83','Paving',meters=4)
    # Narrow pitched southern flank behind the courtyard.
    for x in np.linspace(-60.4,60.4,32):
        fr.box(m,x,-21.91,3.48,.46,.39,6.96,'974329','Brick',meters=4)

def yifu(m,b,f,g):
    R=rng(b.id);z=b.ground;frame=Frame(-998,-102,-.1,z)
    p=f.g
    high=frame.rect(0,25.73,70.14,18.61).intersection(p.buffer(.24))
    podium=p.difference(high.buffer(-.02))
    facade(m,podium,z,z+19.25,5,'modern',R,2,allow_doors=False)
    flatroof(m,podium,z+19.25,'8c9590','c0c4bd',ROOF,1,parapet=.52)
    plant_roof(m,podium,z+19.25,'modern',R,1)
    facade(m,high,z,z+49.3,12,'modern',R,1,allow_doors=False)
    flatroof(m,high,z+49.31,'a5a59c','dddace',ROOF,2,.39,.72,.4)
    e=frame.child(-.09,16.24)
    for i in (-1,1):
        panel_grid(m,e.child(i*16.,-.44,19.2),18.85,29.7,8,7,.17,.64,'d0d1cb','375664',.15)
        e.box(m,i*28.6,-.23,30.5,5.97,.72,38.4,'d9dbd7','StoneGrain',meters=6)
    panel_grid(m,e.child(0,-.35,.13),11.78,48.87,4,12,.18,.26,'b9c5c4','426775',.26)
    frame.box(m,0,26,51.1,19,12.4,3.71,'c9c9be',topcol='96958d')
    for i in (-1,1):
        frame.rod(m,(i*25,22,49.),(i*25,22,58.),.093,'979991')
        for j in range(3):plant(m,frame,i*(13.7+j*6.),28,49.32,4.6,2.8,1.46)
    deep_portal(m,frame.child(0,-34.2),14,1.21,4.61,4.51,4,'b2bab6','逸夫科技楼')
    lettering(m,e,'逸夫科技楼',28.58,-.62,36.7,2.06,13.2,'5d4b35',.129,'kai',.25,True)
def management(m,b,f,g):
    R=rng(b.id);p=f.g;z=b.ground
    fr=Frame(b.x,b.y,-.1,z)
    if b.id=='w98868030':
        # The mapped outer eaves on the northern frontage would extend into
        # the nominal avenue. Retain the survey polygon in the index and
        # recess the two street fronts by the necessary amount.
        p=p.difference(g.c.s[655063741].g.buffer(7.01,join_style=2)).simplify(.034)
    facade(m,p,z,z+b.height,b.levels,'cream',R,1,allow_doors=False,tone=.93)
    flatroof(m,p,z+b.height,'9b897d','c9a78d',ROOF,2,parapet=.64)
    for a,bb,l,u,n in sides(p):
        if l<17:continue
        e=Frame((a[0]+bb[0])*.5,(a[1]+bb[1])*.5,atan2(u[1],u[0]),z)
        e.box(m,0,-.09,b.height+.8,l,.44,1.72,'c99c81',faces=(0,1,3))
        e.box(m,0,-.12,b.height+1.71,l+.35,.71,.31,'d9b99c')
        e.box(m,0,-.08,2.12,l,.26,4.22,'9a7961')
        for j in range(max(2,int(l//8))):
            xx=(j+.5)/max(2,int(l//8))*l-l/2
            e.plane(m,xx,-.23,2.13,4.85,3.04,'4d4842',GLASS)
        if l>38:
            e.box(m,0,-.055,b.height+4.17,l,.53,.82,'c59d80')
            for xx in np.linspace(-l*.5+.24,l*.5-.24,max(3,round(l/8))):
                e.box(m,xx,-.055,b.height+2.65,.54,.57,3.26,'c59d80')
    entrance=max(sides(p),key=lambda a:a[2]*(.74-.47*a[4][1]))
    va,vb,l,u,n=entrance
    e=Frame((va[0]+vb[0])*.5,(va[1]+vb[1])*.5,atan2(u[1],u[0]),z)
    e.box(m,0,-1.04,12.,25.,2.6,22.61,'c29c80','StoneGrain',meters=4)
    panel_grid(m,e.child(0,-2.39,13.85),20.72,7.44,6,2,.65,1.5,'cda68b','505750',.21)
    deep_portal(m,e.child(0,-2.42),14.6,2.2,5.14,3.92,4,'a9917b')
    lettering(m,e,b.name,0,-2.46,11.6,len(b.name)*2.37,1.62,'372e26',.13,'hei',.26)
    plant_roof(m,p,z+b.height,'cream',R,1)

def activity(m,b,f,g):
    R=rng(b.id);p=f.g;z=b.ground;h=b.height
    facade(m,p,z,z+h,b.levels,'modern',R,2,allow_doors=False)
    flatroof(m,p,z+h,'837d74','dbcfb8',ROOF,2)
    for a,bb,l,u,n in sides(p):
        if l>4 and n[0]>.04 and n[1]<-.04:
            e=Frame((a[0]+bb[0])*.5,(a[1]+bb[1])*.5,atan2(u[1],u[0]),z)
            panel_grid(m,e.child(y=-.22),l+.12,h-.11,max(3,round(l/1.46)),5,.13,.6,'beb298','34515d',.19)
            for j in range(1,6):
                e.box(m,0,-.75,j*h/5-.69,l+.45,1.5,.267,'c79b70',faces=(0,1,3))
    plant_roof(m,p,z+h,b.style,R,1)
    deep_portal(m,Frame(-835,-54,-.10,z),10.,.9,4.25,4.11,4,'b8aa90','大学生活动中心')
def canteen(m,b,f,g):
    R=rng(b.id);p=f.g;z=b.ground;h=b.height
    facade(m,p,z,z+h,b.levels,'cream',R,2,allow_doors=False)
    flatroof(m,p,z+h,'82796e','cfc7b5',ROOF,1,parapet=.68)
    plant_roof(m,p,z+h,'cream',R,1)
    for a,bb,l,u,n in sides(p):
        if l<19:continue
        for ht in np.linspace(4.6,h-.46,b.levels):stripe(m,a,bb,z+ht,.44,1.28,'bbb6a8',DEF,True)
        ff=Frame((a[0]+bb[0])/2,(a[1]+bb[1])/2,atan2(u[1],u[0]),z)
        for x in np.linspace(-l*.5+.61,l*.5-.61,max(3,round(l/6.25))):
            ff.box(m,x,-.62,2.1,.49,.82,5.11,'b2a28c')
    for rank,(a,bb,l,u,n) in enumerate(sorted(sides(p),key=lambda a:a[2]*(1-a[4][1]*.39),reverse=True)[:2]):
        frame=Frame((a[0]+bb[0])/2,(a[1]+bb[1])/2,atan2(u[1],u[0]),z)
        deep_portal(m,frame.child(y=-.58),min(l*.67,13.4),.83,4.2,3.61,4,'cec0a8',b.name if rank==0 else '')
    x,y,w,d,a=fitrect(p)
    r=Frame(x,y,a,z+h)
    if p.contains(r.rect(0,0,19,11)):
        plant(m,r,0,0,0,19,11,1.05,'sky')
        for j in range(2):
            r.box(m,0,-3+j*5.5,1.24,19.3,.19,.16,'d5d2bd',STEEL)
def zi_space(m,b,f,g):
    # Open gallery around two raised courtyards.
    R=rng(b.id);p=f.g;z=b.ground
    facade(m,p,z,z+12.68,3,'ivory',R,1,allow_doors=False)
    flatroof(m,p,z+12.68,'7d8a8e','d1d0c3',ROOF,1)
    for a,b1,l,u,n in sides(p):
        if l<6:continue
        e=Frame((a[0]+b1[0])/2,(a[1]+b1[1])/2,atan2(u[1],u[0]),z)
        panel_grid(m,e.child(y=-.14),l,12.43,max(3,round(l/3.52)),3,.32,.67,'d6d4c3','344d55',.155)
        for j in [1,2,3]:
            stripe(m,a,b1,z+j*4.2,.35,1.33,'bdc5c5',STEEL,True)
            if j<3:stripe(m,a,b1,z+j*4.2+.64,1.03,1.14,'64777a',GLASS)
        for x in np.linspace(-l*.47,l*.47,max(2,round(l/3.1))):
            e.box(m,x,-1.16,6.76,.14,.21,13.76,'888e8f',STEEL)
        e.box(m,0,-.74,13.61,l,1.31,.13,'838889',STEEL)
    plant_roof(m,p,z+12.7,'ivory',R,1)
def south_four(m,b,f,g):
    regular(m,b,f,2)
    z=b.ground
    fr=Frame(-1120,-637,-.096,z)
    main=fr.child(-11.74,-38.93)
    for i in range(-4,5):
        main.box(m,i*5.74,-.17,11.86,.57,1.03,24.15,'d5cec0',base=False)
    deep_portal(m,main.child(y=-.54),14.4,1.29,4.64,3.88,4,'cec8b7','南四楼')
    fr.box(m,2,29.3,26.32,18,10.1,4.53,'cbbda5',topcol='6c726e')
    for x in [-4.,4.]:fr.rod(m,(x,29,28.5),(x,29,31.8),.09,'837f74')
