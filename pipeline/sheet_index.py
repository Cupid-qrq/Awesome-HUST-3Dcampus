"""Join each drawing page, mesh origin and footprint to its shared model ID."""
from elevations import PARTS,ZONES,BY,ROOT,CODES
import json,csv
src={};rec=[];n=1
for z in ZONES:
    n+=1
    for p in PARTS[z]:
        n+=1;k=p['id']
        b=BY[k]
        src[k]=[n,b.get('foot',[])]
        rec.append(dict(id=k,name=p['title'],zone=z,category=p['group'],page=n,sheet='A-'+CODES[k],
             x=p['x'],y=p['y'],extent_east_m=p['size'][0],extent_north_m=p['size'][1],highest_over_pad_m=p['size'][2]))
assert len(src)==638 and n==649
(ROOT/'viewer/sheet-index.js').write_text('window.SHEETS='+json.dumps(src,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
with (ROOT/'models/survey/drawings.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.DictWriter(f,fieldnames=list(rec[0]));w.writeheader();w.writerows(rec)
print('Index complete',len(src),'subjects')
