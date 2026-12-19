"""Offline plates, true cubemap projection, and a tiny file://-safe guide index.
Use --proof for the first layout pass. A release refuses partial renders.
"""
from pathlib import Path
from panorama import ROOT,entries
from film import REEL
import cv2,numpy as np, math, json, argparse
from functools import lru_cache
cv2.setNumThreads(3)
SITE=ROOT/'viewer'
O=ROOT/'output'
PLATES=SITE/'plates'
FACES=SITE/'orbits'
DATA=SITE/'data'
VIEWS=json.loads((DATA/'views.json').read_text(encoding='utf-8'))
ENGLISH={
 'all':'CAMPUS OVERVIEW','axis':'SOUTH BUILDING NO. 1','gate':'SOUTH GATE','east9':'EAST BUILDING NO. 9',
 'pagoda':'ZUIWAN PAVILION','library':'UNIVERSITY LIBRARY','west12':'WEST BUILDING NO. 12','sunflower':'THE GRADUATION GARDEN',
 'arena':'OPTICS VALLEY GYMNASIUM','swim':'NATATORIUM','museum':'UNIVERSITY HISTORY MUSEUM','wutong':'WUTONGYU ACADEMIC EXCHANGE CENTRE',
 'track':'CENTRAL ATHLETICS FIELD','ai':'COMPUTER SCIENCE AND ARTIFICIAL INTELLIGENCE','light':'OPTOELECTRONICS BUILDING',
 'yuan':'YOUTH GARDEN','gravity':'PRECISION GRAVITY MEASUREMENT CENTRE','river':'HUXI RIVER','yunyuan':'YUNYUAN RESIDENCES','zisong':'ZISONG RESIDENCES',
 'east':'EAST CAMPUS','west':'WEST CAMPUS','hill':'YUJIA HILL','lake':'YUJIA LAKE','bridge':'EAST–WEST UNDERPASS',
 'mach':'ADVANCED MANUFACTURING BUILDING','condo':'GRADUATE RESIDENCES','eastgate':'EAST CAMPUS SOUTH GATE','reading':'LIBRARY ENTRANCE',
 'truss':'MUSEUM COURTYARD','huxi':'HUXI GATE','qingnian':'YOUTH GARDEN ENTRANCE','avenue':'YUYUAN AVENUE','huazhong':'HUAZHONG ROAD','hongmian':'HONGMIAN ROAD','zuiwan':'ZUIWAN ROAD'
}
def filekey(num,key):return f'{num:02}_{key}'
def source(num,key,proof=False):
    fin=O/'4K'/(filekey(num,key)+'.png')
    if fin.exists() or not proof:return fin
    p=ROOT/'.work/plates'/('review_'+key+'.png')
    if p.exists():return p
    raise FileNotFoundError(key)
def read(p):
    if not p.exists():raise FileNotFoundError(p)
    img=cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
    if img is None:raise RuntimeError(str(p))
    return img
def jpg(pic,dest,q):
    cv2.imencode('.jpg',pic,[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_OPTIMIZE,1])[1].tofile(dest)
def plate(pose,num,proof):
    k=pose['id'];dest=PLATES/(k+'.jpg')
    src=source(num,k,proof)
    im=read(src)
    h,w=im.shape[:2]
    if not proof and (w,h)!=(3840,2160):raise ValueError(str(src)+' '+str(im.shape))
    # Fit the native image. Proof files vary in aspect, production is 16:9.
    nw=min(w,2048)
    out=cv2.resize(im,(nw,round(h*nw/w)),interpolation=cv2.INTER_AREA) if w>nw else im
    jpg(out,dest,93)
@lru_cache(maxsize=1)
def faces(side):
    # Basis +x right, +y down, +z forward. Orientations agree with CSS transforms.
    u=(np.arange(side,dtype=np.float32)+.5)*np.float32(2./side)-1
    x,y=np.meshgrid(u,u)
    o=np.ones_like(x)
    coords={'f':(x,y,o),'r':(o,y,-x),'b':(-x,y,-o),'l':(-o,y,x),'u':(x,-o,y),'d':(x,o,-y)}
    result={}
    for k,(e,d,n) in coords.items():
        s=np.arctan2(e,n)*np.float32(1./(2*math.pi))+.5
        t=np.arctan2(d,np.hypot(e,n))*np.float32(1./math.pi)+.5
        result[k]=s,t
    return result
def cube(key,proof):
    source=O/'360'/(key+'.jpg')
    if proof and not source.exists():source=ROOT/'.work/panoproof'/(key+'.jpg')
    im=read(source)
    h,w=im.shape[:2]
    if h*2!=w or (not proof and w<4096):raise RuntimeError(str(source)+' '+str(im.shape))
    side=round(w/math.pi/16)*16
    for k,(s,t) in faces(side).items():
        tile=cv2.remap(im,s*w-.5,np.clip(t*h-.5,0,h-1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
        jpg(tile,FACES/(key+'-'+k+'.jpg'),94)
        if k=='f':
            s0=side//6
            thumb=cv2.resize(tile[s0:side-s0],(360,240),interpolation=cv2.INTER_AREA)
            jpg(thumb,FACES/(key+'.jpg'),91)
def locator():
    d=json.loads((DATA/'catalog.json').read_text(encoding='utf8'))
    def shape(points):
        return 'M'+' '.join(f'{round(x)+2208},{1760-round(y)}' for x,y in points)
    land=shape(d['land'])+'Z'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3776 2816">',
         '<path fill="#c9d8bc" stroke="#7d9887" stroke-width="11" d="'+land+'"/>',
         '<clipPath id="coast"><path d="'+land+'"/></clipPath><g clip-path="url(#coast)">']
    for w in d['waters']:
        svg.append('<path fill-rule="evenodd" fill="#79b0b1" d="'+''.join(shape(r)+'Z' for p in w['p'] for r in p)+'"/>')
    for r in d['roads']:
        if r['w']>=4.5:svg.append(f'<path stroke="#fcfaf3" fill="none" stroke-width="{r["w"]*2.2:.1f}" d="'+shape(r['v'])+'"/>')
    for f in d['fields']:svg.append('<path fill="#c58a67" d="'+shape(f)+'Z"/>')
    for b in d['places']:
        if b.get('foot'):
            svg.append('<path fill="#819585" fill-rule="evenodd" d="'+''.join(shape(r)+'Z' for p in b['foot'] for r in p)+'"/>')
    svg.append('</g></svg>')
    (SITE/'locator.svg').write_text(''.join(svg),encoding='utf8')
def listing(proof):
    locator()
    out=[];chapters=[];sec=0
    for k,t,label,*_ in REEL:
        chapters.append(dict(id=k,at=sec,title=label))
        sec+=t
    for i,v in enumerate(VIEWS,1):
        key=v['id']
        out.append(dict(id=key,num=i,en=ENGLISH[key],title=v['title'],zone=v['zone'],note=v['note'],file=filekey(i,key),pos=v['view'][:2]))
    guide=dict(plates=out,stations=entries(),chapters=chapters,proof=proof)
    (SITE/'publication.js').write_text('window.CAMPUS_GUIDE='+json.dumps(guide,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
def evening():
    folder=SITE/'evening';folder.mkdir(exist_ok=True)
    for i,v in enumerate(VIEWS,1):
        key=v['id']
        p=O/'Dusk'/(filekey(i,key)+'.png')
        pic=read(p)
        if pic.shape[:2]!=(2160,3840):raise RuntimeError('Evening resolution '+str(p))
        dst=cv2.resize(pic,(2048,1152),interpolation=cv2.INTER_AREA)
        jpg(dst,folder/(key+'.jpg'),93)
        jpg(cv2.resize(pic,(352,198),interpolation=cv2.INTER_AREA),folder/(key+'-thumb.jpg'),90)
    print('Dusk',len(VIEWS),flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--proof',action='store_true')
    p.add_argument('--only',choices=['plates','panos','evening','index'])
    opt=p.parse_args()
    PLATES.mkdir(exist_ok=True)
    FACES.mkdir(exist_ok=True)
    if opt.only in (None,'plates'):
        for i,v in enumerate(VIEWS,1):plate(v,i,opt.proof)
        print('Plates',len(VIEWS),flush=True)
    if opt.only in (None,'panos'):
        for station in entries():cube(station['id'],opt.proof)
        print('Stations',len(entries()),flush=True)
    if opt.only=='evening' or opt.only is None and not opt.proof:evening()
    listing(opt.proof)
if __name__=='__main__':main()
