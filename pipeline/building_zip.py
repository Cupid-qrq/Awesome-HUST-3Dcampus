"""Organize local-origin GLB files for direct reuse in DCC software."""
import zipfile,sys,csv,struct,json,re,io,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run():
    source=ROOT/'.work/library'
    entries=json.loads((ROOT/'.work/checks/building-library.json').read_text(encoding='utf8'))
    cat=json.loads((ROOT/'viewer/data/catalog.json').read_text(encoding='utf8'))
    dishes={q['id']:q for q in cat['places']}
    dst=ROOT/'models/HUST-Library.zip'
    file=ROOT/'.work/library.stage'
    papers=[];errors=[]
    def clean(value):return re.sub(r'[<>:?"*/\\|\x00-\x1f]','·',value)[:44].strip().rstrip('.')
    with zipfile.ZipFile(file,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
        for item in entries:
            id0=item['id'];q=dishes[id0]
            name='南大门与中轴广场'if id0=='gate'else q['title']
            sub=clean(q['zone'])+'/'+id0+'_'+clean(name)+'.glb'
            p=source/(id0+'.glb');assert p.stat().st_size==item['bytes']
            with p.open('rb')as f:
                assert f.read(4)==b'glTF'
                f.seek(12);size,kind=struct.unpack('<I4s',f.read(8))
                assert kind==b'JSON'
                info=json.loads(f.read(size))
            extras=info['nodes'][0]['extras']
            assert extras['feature']==id0 and extras['translationToCampusGLTF']==item['translation']
            e,n,h=extras['originENU']
            z.write(p,sub)
            papers.append(dict(id=id0,name=name,zone=q['zone'],category=q['group'],file=sub,east_m=e,north_m=n,ground_m=h,
                gltf_x=e,gltf_y=h,gltf_z=-n,triangles=item['triangles'],embedded_images=item['images']))
        table=io.StringIO(newline='');w=csv.DictWriter(table,list(papers[0].keys()))
        w.writeheader();w.writerows(papers)
        z.writestr('placement.csv',table.getvalue().encode('utf-8-sig'))
        (ROOT/'models/survey/placement.csv').write_bytes(table.getvalue().encode('utf-8-sig'))
        notes="""华中科技大学 · 洪山主校区　单体建筑库

637 个校内建筑对象以及单独的南大门中轴组合，共 638 个独立 GLB。
每个文件只保留本对象的三角网、材质与嵌入贴图。邻近道路、园景、人物、成片机位及分散实例不随建筑复制。基础裙墙可能位于局部零标高以下。

在 Blender 中导入后，将对应对象的世界位置设置为 placement.csv 里的 east_m、north_m、ground_m。保持导入器的正常单位和轴变换。
在 Three.js 中，直接将对象位置设为 gltf_x、gltf_y、gltf_z。相同数据也存在节点 extras.originENU 和 extras.translationToCampusGLTF。
若要一次导入全部建筑，请用上级目录的 HUST-Buildings.glb。它保留整体位置，并在对象间复用纹理。

楼高和立面含推算，场景用于非商业外观研究。资料来源和授权范围详见 credits.html。地图数据 © OpenStreetMap contributors，ODbL 1.0。GlobalBuildingAtlas，Zhu 等，含 CC BY-NC 4.0 条款。校名校徽归华中科技大学。
"""
        notes+='\n自动复位方法　将单体导入 Blender 后，选中需要复位的对象，在文本编辑器中打开同包的 place_buildings.py，运行脚本。它只设置携带本库原点字段的已选对象的世界位置。\n'
        z.writestr('使用说明.txt',notes.encode('utf-8-sig'))
        z.write(ROOT/'pipeline/place_buildings.py','place_buildings.py')
        html=(ROOT/'viewer/credits.html').read_text(encoding='utf8')
        html=re.sub(r'<nav>.*?</nav>','',html)
        html=html.replace('href="gallery.html"','href="#"')
        html=re.sub(r'<script[^>]*>.*?</script>','',html,flags=re.S)
        html=html.replace('回到影像馆 ↗','返回页首')
        z.writestr('credits.html',html.encode('utf8'))
        for name in ['hust-seal.svg','hust-name.svg','locator.svg','vendor/THREE-LICENSE.txt']:
            z.write(ROOT/'viewer'/name,name)
    with zipfile.ZipFile(file)as z:
        assert sum(k.endswith('.glb')for k in z.namelist())==638
        assert z.testzip()is None
    file.replace(dst)
    print('Library',len(papers),dst.stat().st_size)
if __name__=='__main__':run()
