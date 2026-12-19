"""Editable layered DXF in the exact horizontal metric coordinates of HUST.blend.
One block per building. The flat modelspace can be used as a drafting underlay.
Entities carry HUST extended data so selecting a footprint retains its source ID.
"""
from geopackage import *
import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment
from ezdxf.colors import RGB
from shapely.affinity import translate
from collections import defaultdict
FILE=MODELS/'HUST-Plan.dxf'
LAYERS={
 'S-PLINTH':('779887',.30,True),'S-OSM-10717498':('9b5931',.35,False),
 'S-INDEX-25':('8b9870',.18,True),'S-CONTOUR-05':('a9b590',.09,True),
 'W-WATER':('317681',.25,True),'W-AREA':('afd3d4',.09,True),
 'L-FIELDS':('bf714b',.25,True),'L-TREE':('6b8868',.09,False),'L-SHRUB':('8e9863',.09,False),
 'C-ENVELOPE':('98998b',.13,True),'C-ROAD':('8e8974',.18,True),'C-FAST':('a48c65',.25,True),
 'C-FOOT':('b2af96',.09,True),'C-CENTER':('76664b',.13,False),
 'A-BLDG':('284939',.25,True),'A-MAIN':('88452c',.30,True),
 'A-AREA':('ccd5c5',.13,True),'A-KEYAREA':('ddbf9d',.13,True),
 'A-NAME':('193e32',.20,False),'A-SECTION':('c7592a',.30,False),
 'V-PLATES':('913c33',.18,False),'V-PANO':('1d6971',.18,False)
}
def polyline(owner,points,layer,closed=False):
    pts=[(float(p[0]),float(p[1]))for p in points]
    if pts and pts[0]==pts[-1]:pts.pop();closed=True
    if len(pts)<2:return
    return owner.add_lwpolyline(pts,close=closed,dxfattribs={'layer':layer})
def outline(owner,shape,layer,fill=None):
    for poly in polygons(shape):
        if fill:
            hatch=owner.add_hatch(color=256,dxfattribs={'layer':fill,'hatch_style':0})
            hatch.dxf.color=256
            for i,ring in enumerate((poly.exterior,*poly.interiors)):
                hatch.paths.add_polyline_path(list(ring.coords)[:-1],is_closed=True,flags=1 if i==0 else 0)
        for ring in (poly.exterior,*poly.interiors):polyline(owner,ring.coords,layer,True)
def record(entity,key,name='',values=()):
    entity.set_xdata('HUST',[(1000,str(key)),(1000,str(name)[:60])]+[(1040,float(t))for t in values])
def text(owner,label,pos,h,layer):
    owner.add_text(label,height=h,dxfattribs={'style':'HUST-ZH','layer':layer}).set_placement(pos,align=TextEntityAlignment.MIDDLE_CENTER)
def build():
    g=ground();c=g.c
    doc=ezdxf.new('R2013',setup=False,units=units.M)
    doc.header['$MEASUREMENT']=1;doc.header['$INSUNITS']=6
    doc.appids.add('HUST')
    doc.styles.add('HUST-ZH',font='simsun.ttc')
    for k,(col,w,on) in LAYERS.items():
        layer=doc.layers.add(k,color=7,lineweight=int(round(100*w)))
        layer.rgb=RGB.from_hex('#'+col)
        if not on:layer.off()
    m=doc.modelspace()
    outline(m,c.land,'S-PLINTH')
    outline(m,c.bound,'S-OSM-10717498')
    for ln,d in contours(g):
        ent=polyline(m,ln.coords,'S-INDEX-25' if d['index_line'] else 'S-CONTOUR-05')
        record(ent,'CONTOUR','metres',(d['level_m'],))
    print('Terrain',flush=True)
    for f in c.water:outline(m,f.g,'W-WATER','W-AREA')
    for poly,attrs in context():outline(m,poly,'C-ENVELOPE')
    for f in [*c.fields,*c.pitches]:outline(m,f.g,'L-FIELDS')
    buffers=defaultdict(list)
    for q in c.roads:
        w=rdwidth(q)
        record(polyline(m,q.g.coords,'C-CENTER'),q.id,q.name,(w,))
        key='C-FOOT' if path(q) else 'C-FAST' if fastway(q) else 'C-ROAD'
        buffers[key].append(q.g.buffer(w/2,quad_segs=4))
    for k,sh in buffers.items():
        geom=shapely.union_all(sh).intersection(c.land).simplify(.22)
        outline(m,geom,k)
    print('Street envelopes',flush=True)
    for k,f in c.bld.items():
        p=f.g
        b=c.specs[k].rec()
        block=doc.blocks.new('HUST_'+k)
        xy=p.centroid
        local=translate(p,-xy.x,-xy.y)
        highlight=bool(b['custom'])
        outline(block,local,'A-MAIN' if highlight else 'A-BLDG','A-KEYAREA' if highlight else 'A-AREA')
        ref=m.add_blockref(block.name,(xy.x,xy.y),dxfattribs={'layer':'0'})
        record(ref,k,b['name'],(b['ground'],b['height'],b['levels'],p.area))
        if b['name']:
            label=b['name'].split('/')[0]
            text(m,label,(xy.x,xy.y),min(3.72,max(1.8,math.sqrt(p.area)*1.22/len(label))),'A-NAME')
    print('Building blocks',len(c.bld),flush=True)
    for ln,prop in sections():
        record(polyline(m,ln.coords,'A-SECTION'),'P'+str(prop['num']),prop['title'],(ln.length,))
        for ch,q in zip('AB',ln.coords):
            m.add_circle(q,5,dxfattribs={'layer':'A-SECTION'})
            text(m,ch+str(prop['num']),(q[0],q[1]+13),6,'A-SECTION')
    for rows,layer in [(cameras(),'V-PLATES'),(stations(),'V-PANO')]:
        for geo0,item in rows:
            p=(item['look_e_m'],item['look_n_m'])if layer=='V-PLATES'else (geo0.x,geo0.y)
            record(m.add_circle(p,6.5,dxfattribs={'layer':layer}),item['key'],item['title'],(item['bearing'],))
            text(m,f"{item['num']:02}",p,4.2,layer)
    for point,props in trees():
        layer='L-SHRUB' if props['form']>=90 else 'L-TREE'
        m.add_circle((point.x,point.y),props['radius_m'],dxfattribs={'layer':layer})
    m.dxf.extmin=(-2208,-1056,0);m.dxf.extmax=(1568,1760,0)
    doc.set_modelspace_vport(height=3010,center=(-320,352))
    doc.header['$LUNITS']=2;doc.header['$LUPREC']=3
    doc.header['$PROJECTNAME']='HUST - Hongshan Campus'
    stage=WORK/'HUST-Plan.dxf'
    doc.saveas(stage)
    print('Saved',stage,stage.stat().st_size,flush=True)
    check=ezdxf.readfile(stage)
    report=check.audit()
    assert not report.errors and not report.fixes,(report.errors[:5],report.fixes[:5])
    inserts=check.modelspace().query('INSERT')
    vals={x.get_xdata('HUST')[0].value:x for x in inserts}
    assert len(inserts)==len(vals)==637 and vals.keys()==c.bld.keys()
    err=0.
    for key,ref in vals.items():
        params=ref.get_xdata('HUST')
        assert abs(params[5].value-c.bld[key].g.area)<.00001
        pos=ref.dxf.insert
        p0=c.bld[key].g.centroid
        err=max(err,math.hypot(pos.x-p0.x,pos.y-p0.y))
    assert err<1e-5
    assert check.units==units.M
    stage.replace(FILE)
    obj=dict(valid=True,format='AutoCAD 2013 ASCII',metres_per_unit=1,blocks=len(inserts),errors=len(report.errors),
             fixes=len(report.fixes),bytes=FILE.stat().st_size,max_insertion_roundtrip_m=err,
             layers={k:dict(rgb=v[0],lineweight_mm=v[1],enabled=v[2])for k,v in LAYERS.items()},
             modelspace_counts=dict(Counter(o.dxf.layer for o in check.modelspace())))
    (CHECKS/'cad.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    print(FILE,FILE.stat().st_size)
if __name__=='__main__':build()
