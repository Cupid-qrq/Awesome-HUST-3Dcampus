"""Optional context inside the relief cut line only. Muted urban forms in the
gap, along Luoyu Road, and immediately beside the campus gates. Never included
in the university building count or the campus search directory.
"""
from architecture import *
from shapely.strtree import STRtree
from collections import Counter

def context_features(g):
    if hasattr(g,'fringe'):return g.fringe
    c=g.c;s=c.s
    boundary=c.land.buffer(-.59)
    hard=unary_union([c.roofs.buffer(.36),c.allwater.buffer(1.6),c.base.buffer(.15)])
    roads=unary_union([f.g.buffer((rdwidth(f)/2)+.51,quad_segs=2,join_style=2)
        for f in c.roads if not path(f) and f.get('bridge')!='viaduct'])
    mask=boundary.difference(unary_union([hard,roads])).buffer(0)
    shapely.prepare(mask)
    ff=[]
    for f in s.subset(s.buildings,boundary,True):
        if f.id in c.bld or f.g.area<44 or f.p[1]>700:continue
        if not mask.intersects(f.g):continue
        p=f.g.intersection(mask)
        if p.area<.61*f.g.area or not polygons(p):continue
        p=max(polygons(p),key=lambda a:a.area).simplify(.19)
        if p.area<42:continue
        score=0;height=None
        for j in c.gtree.query(p):
            ref=c.gba[j]
            q=p.intersection(ref.g).area
            if q/(ref.g.area+p.area-q)>score:
                score=q/(ref.g.area+p.area-q)
                height=ref.get('height')
        floors=number(f.get('building:levels'))
        if floors:height=3.21*floors+.83
        elif score<.29 or not height:height=7.15 if p.area<230 else 17.33
        ht=clamp(float(height),5.16,104.)
        if p.area>700 and ht>45:ht=min(ht,82.)
        ff.append((f.id,p,ht,'OSM'))
    remain=mask.difference(unary_union([f[1].buffer(1.2) for f in ff]))
    # Secondary atlas fills are heavily filtered; leave open ground, road medians
    # and unregistered parts of the hillside untouched.
    added=[]
    for f in s.subset(c.gba,remain,True):
        if f.g.area<158 or f.p[1]>490 or float(f.get('height'))<4.9:continue
        if f.g.intersection(remain).area<.859*f.g.area:continue
        if f.p[0]>535 and f.p[1]<-360:continue
        if f.p[1]>100 and f.p[0]<0:continue
        p=max(polygons(f.g.intersection(remain)),key=lambda a:a.area).simplify(.79)
        if p.area<152:continue
        if any(p.distance(q)<.97 for q in added):continue
        ff.append((f.id,p,clamp(float(f.get('height')),5.2,51.),'GBA'));added.append(p)
    g.fringe=ff
    return ff

def build(g):
    gl=BinaryGLTF('Adjoining city blocks within the section line · context only')
    items=context_features(g)
    print(Counter(t[3]for t in items))
    names={}
    for k,p,h,source in items:
        x,y,w,d,a=fitrect(p)
        R=rng(k)
        v=shapely.get_coordinates(shapely.segmentize(p,4.01))
        zz=g.sample(*v.T)
        z=float(np.median(zz))-.11
        n=max(1,round((h-.94)/3.23))
        group=(int(x//220),int(y//215))
        if group not in names:
            label='边界参照 '+str(group[0])+'·'+str(group[1])
            names[group]=Mesh(label,layer='context',feature='surrounds-'+str(group),outside=True)
        m=names[group]
        m.walls(p,float(zz.min())-.67,z+1.1,'9d998f')
        if h>7.65:
            sty=R.choice(['ivory','stone','highrise','modern']) if h<24 else R.choice(['highrise','highrise','stone'])
            facade(m,p,z,z+h,n,sty,R,0,False,allow_doors=False,no_frames=True,foot=.2,tone=.908)
            flatroof(m,p,z+h,R.choice(['7d817f','7a7772','908e86','958f82']),'b3aea0',detail=0,parapet=.39,over=.138)
            if p.area>=690:
                plant_roof(m,p,z+h+.01,sty,R,0)
        else:
            m.extrude(p,z-.16,z+h,R.choice(['b9b5a6','9d978b','bab4a2']),capcol=R.choice(['8c8c83','a4a59a','6f797b']),capmat=ROOF,base=False)
            if p.area>=265:
                for a,b,l,u,n in sides(p):
                    if l<5:continue
                    stripe(m,a,b,z+h-.31,.29,.36,'7a7974')
                    frame=Frame((a[0]+b[0])/2,(a[1]+b[1])/2,atan2(u[1],u[0]),z)
                    frame.plane(m,0,-.032,h*.45,l*.87,h*.31,'676c67',GLASS)
    for m in names.values():gl.mesh(m)
    gl.write(OUT/'context.glb')
    (MODELS/'context.geojson').write_text(json.dumps({'type':'FeatureCollection',
        'features':[{'type':'Feature','properties':{'id':k,'source':s,'approxHeight':round(h,2),'campus':False},
      'geometry':mapping(shapely.transform(p,geo,interleaved=False))}for k,p,h,s in items]},ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':build(ground())
