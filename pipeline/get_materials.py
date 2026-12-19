"""Selective CC0 surface and lighting assets, non-commercial study.
See https://polyhaven.com/our-api . Original rights and credits are kept locally."""
from pathlib import Path
import requests, hashlib, json, time, shutil, concurrent.futures
dst=Path('sources/cc0')
dst.mkdir(exist_ok=True)
h={'User-Agent':'HUST-Architectural-Study/1.0 (noncommercial campus modeling)'}
todo={'bark_platanus':'Bark_Plane','japanese_camphor_bark':'Bark_Camphor','pine_bark':'Bark_Pine',
      'bark_willow':'Bark_Willow','granite_tile_02':'Granite','granite_tile_04':'Granite4',
      'grass_ground':'GrassFine','leafy_grass':'GrassLeaf','clean_asphalt':'Street',
      'concrete_pavement_03':'StoneWalk','kloofendal_48d_partly_cloudy_puresky':'day',
      'qwantani_late_afternoon_puresky':'afternoon','qwantani_dusk_2_puresky':'dusk'}
def get(item):
    name,alias=item
    sky='sky' in name
    metadata=dst/(name+'.json')
    try:
        if not metadata.exists():
            r=requests.get('https://api.polyhaven.com/files/'+name,headers=h,timeout=35);r.raise_for_status()
            metadata.write_bytes(r.content)
        d=json.loads(metadata.read_text('utf-8'))
        todo1=([('hdri','4k','hdr',alias+'.hdr'),('hdri','1k','hdr',alias+'_1k.hdr')] if sky else
              [('Diffuse','1k','jpg',alias+'.jpg'),('nor_gl','1k','jpg',alias+'_normal.jpg')])
        for k,res,ext,filename in todo1:
            if alias=='dusk' and res=='4k':continue
            table=d[k][res][ext]
            p=dst/filename
            if p.exists() and hashlib.md5(p.read_bytes()).hexdigest()==table['md5']:continue
            r=requests.get(table['url'],headers=h,timeout=85)
            r.raise_for_status()
            data=r.content
            assert hashlib.md5(data).hexdigest()==table['md5']
            p.write_bytes(data)
            print(filename,len(data),flush=True)
    except Exception as e: print(name,repr(e),flush=True)
def link():
    tex=Path('.work/materials')
    tex.mkdir(exist_ok=True)
    for p in dst.glob('*.jpg'):shutil.copyfile(p,tex/p.name)
    for p in dst.glob('*_1k.hdr'):shutil.copyfile(p,Path('viewer/data')/p.name)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(3) as e:list(e.map(get,todo.items()))
    link()
    (dst/'INDEX.json').write_text(json.dumps({a:{'page':'https://polyhaven.com/a/'+n,'id':n} for n,a in todo.items()},indent=1))
