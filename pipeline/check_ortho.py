"""Cross-check all individual views against mesh extents and one uniform map scale."""
import json, math, csv
from PIL import Image
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'viewer'
def inspect(p):
    key=p['id']
    w,d,h=p['size'];err=0
    if key!='gate':
        r=survey[key]
        real=[float(r['east_max'])-float(r['east_min']),float(r['north_max'])-float(r['north_min']),float(r['highest_over_pad_m'])]
        err=max(abs(x-y)for x,y in zip(p['size'],real))
        assert err<.004 and int(r['triangles'])==p['tris'],(key,err)
    total=0
    for k in ('a','s','e','n','w','p',''):
        name=key+('-'+k if k else '')+'.jpg'
        path=SITE/'orthos'/name
        with Image.open(path) as img:
            x,y=img.size
            img.draft('RGB',(96,64));img.load()
            val=np.array(img)
            assert val.min()<226 and val.std()>1.5,name
        total+=path.stat().st_size
        if not k:continue
        u,v,b=p[k];ppm=x/u
        assert u>0 and v>0 and abs(ppm*v-y)<.01,(key,k,x,y)
        if k=='a':continue
        assert abs((u-(d if k in 'we'else w))*ppm-8.5)<1.01,(key,k,u,w,d)
        assert abs((v-(d if k=='p'else h))*ppm-8.5)<1.01,(key,k,v,h,d)
        if k!='p':assert abs(b*ppm-4.25)<.6,(key,k,b)
    return err,total
if __name__=='__main__':
    rows=json.loads((SITE/'ortho-data.js').read_text(encoding='utf8').split('=',1)[1].strip()[:-1])
    with (ROOT/'models/survey/mesh-measures.csv').open(encoding='utf-8-sig')as f:
        survey={p['id']:p for p in csv.DictReader(f)}
    assert len(rows)==638 and {p['id']for p in rows}==set(survey)|{'gate'}
    with ThreadPoolExecutor(max_workers=4)as pool:result=list(pool.map(inspect,rows))
    report=dict(valid=True,subjects=len(rows),projections=6*len(rows),thumbnails=len(rows),bytes=sum(p[1]for p in result),
                max_extent_difference_m=round(max(p[0]for p in result),7),extent_reference='mesh-measures.csv',triangles=sum(p['tris']for p in rows))
    (ROOT/'.work/checks/ortho.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)
