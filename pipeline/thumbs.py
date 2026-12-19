"""Produce the viewer's film strip directly from the native camera renders."""
from PIL import Image, ImageOps
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
destination=ROOT/'viewer/assets'
destination.mkdir(exist_ok=True)
source=ROOT/'.work/plates'
prefix=sys.argv[1] if len(sys.argv)>1 else 'print'
for idx,v in enumerate(json.loads((ROOT/'viewer/data/views.json').read_text(encoding='utf8')),1):
    file=source/(prefix+'_'+v['id']+'.png')
    if prefix=='print':file=ROOT/'output/4K'/(str(idx).zfill(2)+'_'+v['id']+'.png')
    if not file.exists():continue
    with Image.open(file) as p:
        art=p.convert('RGB')
        ImageOps.fit(art,(360,225),method=Image.Resampling.LANCZOS).save(destination/(v['id']+'.webp'),quality=90,method=5)
        if v['id']=='axis':
            art.thumbnail((2048,1365),resample=Image.Resampling.LANCZOS)
            art.save(destination/'cover.webp',quality=88,method=6)
print('Viewer images',len(list(destination.glob('*.webp'))))
