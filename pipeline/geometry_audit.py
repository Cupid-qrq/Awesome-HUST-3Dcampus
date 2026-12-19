"""Measure written triangle coordinates independently of the building catalogue."""
from exchange import read_glb,fetch
from site_data import ROOT, MODELS, OUT, proj,geo
from pathlib import Path
import json,csv,math,sys
import numpy as np
from shapely.geometry import shape,MultiPoint
import shapely
from collections import Counter
def run():
    doc,data=read_glb(MODELS/'HUST-Buildings.glb')
    geoms=json.loads((MODELS/'buildings.geojson').read_text(encoding='utf8'))
    info={ft['id']:ft['properties'] for ft in geoms['features']}
    plans={ft['id']:shapely.transform(shape(ft['geometry']),proj,interleaved=False)for ft in geoms['features']}
    grid=json.loads((OUT/'elev.json').read_text(encoding='utf8'))
    h=np.fromfile(OUT/'elev.bin','<i2').reshape(grid['ny'],grid['nx'])*.01
    def terrain(x,y):
        E=(x-grid['x0'])/grid['step'];N=(y-grid['y0'])/grid['step']
        ix=np.floor(E).astype('i');iy=np.floor(N).astype('i')
        u=E-ix;v=N-iy
        return np.where(u+v<1,h[iy,ix]*(1-u-v)+h[iy,ix+1]*u+h[iy+1,ix]*v,
                    h[iy+1,ix+1]*(u+v-1)+h[iy+1,ix]*(1-u)+h[iy,ix+1]*(1-v))
    records=[]
    for n in doc['nodes']:
        if 'mesh'not in n:continue
        ex=n.get('extras',{});key=ex.get('feature','')
        if key not in plans:continue
        assert not any(k in n for k in ['scale','translation','matrix','rotation'])
        pts=[];nc=0;zero=0;ar=0;wall=0;over=0;flat=0
        for pr in doc['meshes'][n['mesh']]['primitives']:
            pos=fetch(doc,data,pr['attributes']['POSITION']).astype('f8')
            assert np.isfinite(pos).all() and len(pos)>2
            idx=fetch(doc,data,pr['indices']).reshape(-1,3)
            assert np.max(idx)<len(pos)
            q=pos[idx];nc+=len(q)
            vec=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
            area=np.linalg.norm(vec,axis=1)*.5
            zero+=int(np.sum(area<1e-10));ar+=float(np.sum(area))
            wall+=float(np.sum(area[np.abs(vec[:,1])<area*.4]))
            flat+=float(np.sum(area[vec[:,1]>area*1.4]))
            pts.append(pos)
        xyz=np.vstack(pts)
        x,y,z=xyz[:,0],-xyz[:,2],xyz[:,1]
        t=terrain(x,y);hull=MultiPoint(np.column_stack([x,y])).convex_hull
        outline=plans[key];overlap=hull.intersection(outline).area/outline.area
        row=info[key];top=z.max()-row['ground']
        records.append(dict(id=key,name=row['name'],builder=row['custom'],triangles=nc,vertices=len(x),
            zero_area_faces=zero,plan_in_mesh_hull=round(overlap,5),east_min=round(min(x),3),north_min=round(min(y),3),
            east_max=round(max(x),3),north_max=round(max(y),3),ground_m=row['ground'],model_h_m=row['height'],
            z_min=round(min(z),3),z_max=round(max(z),3),highest_over_pad_m=round(top,3),
            lowest_vertex_over_terrain_m=round(float(min(z-t)),3),highest_vertex_over_terrain_m=round(float(max(z-t)),3),
            wall_triangle_area=round(wall,3),up_triangle_area=round(flat,3)))
    dst=MODELS/'survey/mesh-measures.csv'
    assert set(info)=={r['id']for r in records} and len(info)==len(records)
    with dst.open('w',encoding='utf-8-sig',newline='')as f:
        c=csv.DictWriter(f,list(records[0]));c.writeheader();c.writerows(records)
    high=[r for r in records if r['lowest_vertex_over_terrain_m']>.17]
    low=[r for r in records if r['highest_vertex_over_terrain_m']<1.]
    footprints=[r for r in records if r['plan_in_mesh_hull']<.85]
    def compact(items):return [{k:r[k] for k in ['id','name','plan_in_mesh_hull','lowest_vertex_over_terrain_m','highest_vertex_over_terrain_m']} for r in items]
    report=dict(buildings=len(records),triangles=sum(r['triangles']for r in records),
                zero_area_triangles=sum(r['zero_area_faces']for r in records),
                lowest_above_threshold=compact(high),highest_below_threshold=compact(low),
                partial_plan_in_convex_hull=compact(footprints),finite_coordinates=True,
                note='只检查导出三角网、工作网格与平面索引的对应关系。柱底、地下裙墙、架空、施工和水面构件可能改变极值。')
    (ROOT/'.work/checks/geometry.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(report['buildings'],report['triangles'],report['zero_area_triangles'])
    for key,l in [('high',high),('low',low),('limited',footprints)]:print(key,len(l),[(a['id'],a['name'],a['plan_in_mesh_hull'],a['lowest_vertex_over_terrain_m'])for a in l][:19])
if __name__=='__main__':run()
