"""Validate physical projection dimensions and every local jump in the A3 building book."""
from elevations import *
import pymupdf as fitz
def check():
    f=fitz.open(OUT)
    assert len(f)==len(f.get_toc())==649,(len(f),len(f.get_toc()))
    expected=[];zones=[];links=0
    for z in ZONES:
        zones.append(len(expected)+1)
        expected.extend([z,*PARTS[z]])
    ids=[];worst=0;scales=Counter()
    for i,page in enumerate(f):
        assert abs(page.rect.width/mm-420)<.01 and abs(page.rect.height/mm-297)<.01
        txt=page.get_text()
        assert '\ufffd'not in txt and '\x00'not in txt,i
        refs=page.get_links()
        assert all(q['kind']==1 and 0<=q['page']<649 for q in refs),i
        targets=[q['page']for q in refs];links+=len(targets)
        if i==0:
            assert Counter(targets)==Counter(zones*2)
            continue
        row=expected[i-1]
        if isinstance(row,str):
            begin=i
            assert targets==list(range(i+1,i+1+len(PARTS[row])))+[0],i
            continue
        assert targets==[begin,0],i
        assert row['id'] in txt and 'A–'+CODES[row['id']]in txt,(i,txt[:90])
        ids.append(row['id'])
        n,r,_,_=scale_for(row)
        assert '1 / '+f'{n:,}'in txt
        scales[n]+=1
        pictures=page.get_image_info()
        assert len(pictures)==6,(i,len(pictures))
        for k,pic in zip(FACES,pictures):
            assert T[k]in txt and pic['width']>=1 and pic['height']>=1
            bounds=fitz.Rect(pic['bbox'])
            error=max(abs(bounds.width/mm-row[k][0]*r),abs(bounds.height/mm-row[k][1]*r))
            assert error<.01,(i,row['id'],k,error)
            worst=max(worst,error)
        if i%100==0:print('Checked page',i,flush=True)
    assert len(ids)==len(set(ids))==638
    record=dict(valid=True,sheets=len(ids),views=len(ids)*6,overall_pages=len(f),total_links=links,
      outline=len(f.get_toc()),max_paper_error_mm=round(worst,7),paper='A3',scale_counts=dict(sorted(scales.items())),bytes=OUT.stat().st_size)
    print(record)
    (ROOT/'.work/checks/elevations.json').write_text(json.dumps(record,indent=2),encoding='utf8')
if __name__=='__main__':check()
