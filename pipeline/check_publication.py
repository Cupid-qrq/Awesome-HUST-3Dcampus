"""Check publication links, embedded type, PDF pages, all still image sets and cube faces."""
from pathlib import Path
from PIL import Image
import sys,os,json,math,hashlib,collections,re
import numpy as np
import pymupdf as fitz
from publication import ROOT,SITE,O,VIEWS,FACES,entries,filekey
def raster(path,shape=None,minimum=20):
    with Image.open(path)as im:
        wh=im.size
        if shape:assert wh==shape,(path,wh,shape)
        im.draft('RGB',(160,100));im.thumbnail((160,100))
        sample=np.array(im.convert('RGB'))
    mean=float(sample.mean());deviation=float(sample.std())
    if mean<minimum or deviation<3:raise ValueError((path,mean,deviation))
    return {'file':path.relative_to(ROOT).as_posix(),'size':wh,'bytes':path.stat().st_size,'mean_rgb':round(mean,2)}
def pdfcheck(path,count,shape):
    doc=fitz.open(path)
    assert len(doc)==count,(path,len(doc))
    links=[];summary=[];bad=0;rects=[]
    for i,p in enumerate(doc,1):
        w,h=p.rect.width*25.4/72,p.rect.height*25.4/72
        assert abs(w-shape[0])<.1 and abs(h-shape[1])<.1,(i,w,h)
        label=p.get_text()
        assert '\ufffd'not in label and '\x00'not in label
        if count==48 and 4<=i<=39:
            title=VIEWS[i-4]['title']
            assert title in re.sub(r'\s+','',label),(i,title)
        pageLinks=p.get_links()
        for link in pageLinks:
            if link.get('kind')==1:
                assert 0<=link['page']<count
                links.append([i,link['page']+1])
            elif link.get('kind')==2:
                assert link.get('uri','').startswith('https://')
        if count==48:
            if i==3:assert [v[1]for v in links if v[0]==3 and v[1]>3]==list(range(4,40))
            if 4<=i<=39:assert [i,3]in links
            if i==47:assert len([l for l in pageLinks if l.get('kind')==2])==16
        bad+=label.count('\ufffd')
        summary.append(dict(page=i,characters=len(label),links=len(pageLinks)))
    if count==48:assert len(doc.get_toc())==48
    return dict(bytes=path.stat().st_size,pages=len(doc),page_size_mm=shape,internal_links=len(links),
                outline_items=len(doc.get_toc()),replacement_characters=bad,details=summary)
def run(proof):
    check=ROOT/'.work/checks'
    guide=(SITE/'publication.js').read_text(encoding='utf8')
    data=json.loads(guide.split('=',1)[1].strip()[:-1])
    book=ROOT/'.work/pdfs/book-proof.pdf'if proof else O/'pdf/HUST-Atlas.pdf'
    info={'book':pdfcheck(book,48,(420,297)),'plan':pdfcheck(O/'pdf/HUST-Plan.pdf',1,(841,594))}
    print('PDF',info['book']['pages'],'pages',info['book']['internal_links'],'internal links',flush=True)
    if proof:return
    assert not data['proof']
    assert len(data['plates'])==36 and len(data['stations'])==18 and len(data['chapters'])==20
    assert len(set(a['id']for a in data['stations']))==18
    print('Checking plates',flush=True)
    for k in ['day','dusk','preview','panorama','faces','thumbnails']:info[k]=[]
    for num,v in enumerate(VIEWS,1):
        key=v['id']
        assert data['plates'][num-1]['id']==key and data['plates'][num-1]['title']==v['title']
        for group,sub in [('day','4K'),('dusk','Dusk')]:
            info[group].append(raster(O/sub/(filekey(num,key)+'.png'),(3840,2160),9.))
        for sub in ('plates','evening'):
            info['preview'].append(raster(SITE/sub/(key+'.jpg'),(2048,1152),10.))
        info['thumbnails'].append(raster(SITE/'assets'/(key+'.webp'),(360,225)))
        info['thumbnails'].append(raster(SITE/'evening'/(key+'-thumb.jpg'),(352,198),8.))
    for v in entries():
        key=v['id']
        pano=raster(O/'360'/(key+'.jpg'),None,8)
        w,h=pano['size'];assert w>=4096 and w==h*2
        info['panorama'].append(pano)
        side=round(w/math.pi/16)*16
        for k in 'frblud':info['faces'].append(raster(FACES/(key+'-'+k+'.jpg'),(side,side),3.))
        info['thumbnails'].append(raster(FACES/(key+'.jpg'),(360,240),4.))
    assert all(len(set(a['file']for a in info[k]))==count for k,count in [('panorama',18),('faces',108),('day',36),('dusk',36)])
    info['valid']=True
    (check/'publication.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    print('Checked',len(info['day'])+len(info['dusk']),'4K images and',len(info['faces']),'cube faces',flush=True)
if __name__=='__main__':run('--proof'in sys.argv)
