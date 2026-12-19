"""Regenerate the local survey exchange layers from the assembled campus.
The raster shares vertices with the mesh. It is model terrain, not a new survey.
GeoPackage geometries use unrounded campus metres, separate from the WGS 84 JSON.
"""
from pathlib import Path
import math,sys,json,sqlite3,csv,os
from collections import Counter
import contourpy, numpy as np, pyproj, shapely
from shapely import Point,LineString,MultiPolygon
from scipy.ndimage import gaussian_filter
from terrain import ground, STEP, X0,Y0,X1,Y1,NX,NY
from site_data import ROOT,OUT,WORK,MODELS,CENTER,CRS,geo,proj,lines,polygons
from landscape import rdwidth,path,fastway
from planting import load_plants,RADIUS,SPECIES
from panorama import entries
import rasterio
from rasterio.transform import from_origin
import pyogrio.raw
DEST=MODELS/'survey';DEST.mkdir(exist_ok=True,parents=True)
CHECKS=ROOT/'.work/checks'
LOCAL=pyproj.CRS.from_user_input(CRS)
WKT=LOCAL.to_wkt('WKT1_GDAL')
GPKG=DEST/'HUST.gpkg'
DEM=DEST/'HUST-Terrain.tif'
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save_table(name,rows):
    with (DEST/name).open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,list(rows[0]));out.writeheader();out.writerows(rows)
def multip(geo):return MultiPolygon(polygons(geo))
def contours(g):
    # 5 m contours, slightly filtered to suppress abrupt grading around pads.
    cont=contourpy.contour_generator(x=np.arange(X0,X1+1,STEP),y=np.arange(Y0,Y1+1,STEP),z=gaussian_filter(g.h,2.7))
    for h in range(10,150,5):
        for pts in cont.lines(h):
            if len(pts)<4:continue
            geom=LineString(pts).simplify(.44).intersection(g.c.land)
            for ln in lines(geom):
                if ln.length>=18:yield ln,dict(level_m=h,index_line=int(h%25==0))
def cameras():
    for i,p in enumerate(load(OUT/'views.json'),1):
        x,y,z,az,el,d,fovy=p['view']
        lon,lat=geo(x,y);a=math.radians(az);e=math.radians(el)
        cx=x+d*math.sin(a)*math.cos(e);cy=y-d*math.cos(a)*math.cos(e);cz=z+math.sin(e)*d
        yield Point(cx,cy),dict(num=i,key=p['id'],title=p['title'],feature=p['feature'],east_m=cx,north_m=cy,up_m=cz,
                               look_e_m=x,look_n_m=y,look_z_m=z,target_lon=lon,target_lat=lat,bearing=(-az)%360,pitch=-el,vfov=fovy)
def stations():
    for i,item in enumerate(entries(),1):
        x,y,z=item['pos'];lon,lat=geo(x,y)
        yield Point(x,y),dict(num=i,key=item['id'],title=item['title'],east_m=x,north_m=y,up_m=z,
                              longitude=lon,latitude=lat,bearing=item['bearing']%360,pitch=item['pitch'])
def sections():
    for i,title in enumerate(['南门广场至喻家山','东九楼至韵苑','西十二楼至南一楼'],1):
        f=DEST/f'profile-{i}.csv'
        with f.open('r',encoding='utf-8-sig',newline='') as stream:
            data=list(csv.DictReader(stream))
        assert len(data)==1537
        start,end=data[0],data[-1]
        line=LineString([(float(a['东_m']),float(a['北_m']))for a in (start,end)])
        assert abs(line.length-float(end['水平桩距_m']))<.002
        yield line,dict(num=i,title=title,dist_m=line.length,profile=f.name,points=len(data))
def trees():
    info=load_plants()
    for i,(x,y,z,a,h,scale,shade,k) in enumerate(info):
        n=int(k)//10
        yield Point(float(x),float(y)),dict(num=i+1,group_name='乔木' if n<9 else '灌丛',form=int(k),template=SPECIES[n],
                    ground_m=float(z)+.04,model_h_m=float(h),radius_m=float(RADIUS[n]*h*scale),yaw_rad=float(a))
def linework(c):
    for i,r in enumerate(c.roads):
        yield r.g,dict(num=i+1,source_id=r.id,name=r.name,road_type=r.get('highway'),
                       class_id=0 if path(r) else 2 if fastway(r) else 1,width_m=rdwidth(r),
                       length_m=r.g.length,bridge=r.get('bridge'),tunnel=r.get('tunnel'),raw_level=r.get('layer'))
def architecture(c):
    for key,f in c.bld.items():
        b=c.specs[key].rec()
        yield multip(f.g),dict(id=key,name=b['name'],zone=b['zone'],category=b['group'],model_flrs=b['levels'],
        model_h_m=float(b['height']),ground_m=float(b['ground']),area_m2=f.g.area,
        plan_src=b['geometry'],height_src=b['evidence'],design=b['custom'],style=b['style'],osm_levels=b['osm_levels'])
def context():
    for ft in load(MODELS/'context.geojson')['features']:
        b=ft['properties']
        shape=shapely.transform(shapely.geometry.shape(ft['geometry']),proj,interleaved=False)
        yield multip(shape),dict(id=b['id'],source=b['source'],model_h_m=b['approxHeight'])
def export_dem(g):
    transform=from_origin(X0-STEP/2,Y1+STEP/2,STEP,STEP)
    # Work in the original AEQD metres and mask the space beyond the physical plinth.
    mark=shapely.intersects_xy(g.c.land,g.x,g.y)
    pix=np.where(mark,g.h,-9999.).astype('<f4')[::-1]
    (DEST/'HUST-Local.prj').write_text(WKT,encoding='utf8')
    with rasterio.open(DEM,'w',driver='GTiff',width=NX,height=NY,count=1,dtype='float32',
        transform=transform,crs=WKT,nodata=-9999.,compress='deflate',predictor=3,tiled=True)as d:
        d.write(pix,1)
        d.set_band_description(1,'Campus model surface, m (terrain only)')
        d.update_tags(AREA_OR_POINT='Point',SOURCE='Modified Copernicus DEM + SRTM, local grading, model heights',
                      GRID='Vertices at 4 m spacing. Nominal source resolution approximately 30 m.')
    with rasterio.open(DEM)as d:
        x,y=d.xy(0,0)
        assert abs(x-X0)<.001 and abs(y-Y1)<.001 and d.xy(NY-1,NX-1)==(X1,Y0)
        sample=d.read(1);assert np.array_equal(pix,sample)
        assert abs(float(sample.max())-149.5)<.001
        return dict(rows=NY,cols=NX,pixel_size_m=STEP,valid_cells=int(mark.sum()),min_m=float(pix[pix>-9999].min()),max_m=float(pix.max()),
                  upper_left_center=[x,y],checked_values=True)
def run():
    g=ground();c=g.c
    expected={};checks={'raster':export_dem(g)}
    src=WORK/'campus-staging.gpkg'
    if src.exists():src.unlink()
    def add(name,kind,records,desc):
        rows=list(records)
        shapes=[v[0]for v in rows];props=[v[1]for v in rows]
        if not all(q.is_valid and not q.is_empty for q in shapes):
            bad=[i for i,q in enumerate(shapes) if not q.is_valid or q.is_empty]
            raise ValueError(f'{name} invalid {bad[:8]}')
        fields=list(props[0])
        cols=[]
        for field in fields:
            vals=[row[field]for row in props]
            if any(isinstance(x,str)or x is None for x in vals):
                attr=np.array(['' if x is None else str(x) for x in vals],dtype=object)
            else:attr=np.asarray(vals)
            cols.append(attr)
        pyogrio.raw.write(str(src),shapely.to_wkb(shapes),cols,fields,layer=name,
          driver='GPKG',crs=WKT,geometry_type=kind,encoding='UTF-8',
          layer_options={'SPATIAL_INDEX':'YES','DESCRIPTION':desc})
        print(name,len(rows),flush=True)
        expected[name]=dict(count=len(rows),geom=kind)
    add('buildings','MultiPolygon',architecture(c),'校内建筑平面索引、模型高度与依据')
    add('context','MultiPolygon',context(),'周边参照体块，独立于校内建筑统计')
    add('extent','MultiPolygon',[(multip(c.bound),dict(name='OSM · 10717498',area_m2=c.bound.area)),
        (multip(c.land),dict(name='模型底座',area_m2=c.land.area))],'OSM 学校关系与模型底座。非测绘权属界线')
    add('water','MultiPolygon',[(multip(v.g),dict(id=v.id,name=v.name,water_m=g.waters[v.id],area_m2=v.g.area))for v in c.water],'模型水体、岸线与水面高程')
    add('roads','LineString',linework(c),'模型范围内的道路与路径中心线。宽度含推定，可能存在分离路段')
    add('contours_5m','LineString',contours(g),'五米等高线，经过平滑处理的建模地表')
    add('sport_areas','MultiPolygon',[(multip(f.g),dict(id=f.id,name=f.name,sport=f.get('sport'),area_m2=f.g.area))
        for f in [*c.fields,*c.pitches] if f.g.area>0],'运动场地参考轮廓，可存在相互嵌套')
    photo=list(cameras());panos=list(stations())
    add('cameras','Point',photo,'三维相机位置，部分机位在底座之外，观察目标另见 look 字段')
    add('panoramas','Point',panos,'全景相机位置，方位自模型北顺时针')
    save_table('cameras.csv',[v[1] for v in photo]);save_table('panoramas.csv',[v[1]for v in panos])
    add('sections','LineString',sections(),'示例剖面切线，表面高程另见 profile 系列文件')
    add('vegetation','Point',trees(),'树木及灌丛实例。冠半径与树种均为模型参数')
    # Reopen the resulting GeoPackage through GDAL and also check its spatial indices in SQLite.
    layers=pyogrio.list_layers(str(src))
    assert set(expected)==set(layers[:,0])
    with sqlite3.connect(src) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
        for name,kind in layers:
            obj=expected[name]
            assert obj['geom']==kind,(name,kind)
            idx=db.execute('select count(*) from rtree_'+name+'_geom').fetchone()[0]
            assert idx==obj['count']
            meta,fids,wkb,props=pyogrio.raw.read(src,layer=name)
            geom=shapely.from_wkb(wkb)
            assert shapely.is_valid(geom).all() and len(geom)==idx
            obj['rtree_count']=idx
            if name=='buildings':
                ids=props[list(meta['fields']).index('id')]
                assert set(ids)==set(c.bld)
                err=max(shapely.hausdorff_distance(g0,c.bld[key].g) for key,g0 in zip(ids,geom))
                assert err<.00001
                obj['max_roundtrip_m']=float(err)
    db.close()
    src.replace(GPKG);checks['layers']=expected;checks['valid']=True
    (CHECKS/'gis.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf8')
    print(GPKG,GPKG.stat().st_size,flush=True)
if __name__=='__main__':run()
