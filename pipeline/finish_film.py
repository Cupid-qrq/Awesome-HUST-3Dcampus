"""Render original geographic captions and mux H.264/AAC with chapter marks.
No still-frame substitutions. The production path requires a complete Cycles sequence.
"""
from film import REEL,ROOT
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
import os,sys,time,math,json,subprocess,argparse
import cv2,numpy as np
import imageio_ffmpeg
cv2.setNumThreads(3)
WORK=ROOT/'.work'
W,H,FPS=1920,1080,24
DURATION=sum(row[1]for row in REEL)
FONT_DIR=Path('C:/Windows/Fonts')
WARM=(238,211,162,255);BONE=(250,249,242,255);DARK=(21,62,53,255)
LOCATIONS={'gate':'武汉 · 珞喻路 1037 号','axis':'主校区中轴','west':'西区鸟瞰','west12':'西区教学楼','sunflower':'西十二楼南侧',
 'yuan':'源湖水榭','reading':'逸夫图书馆东入口','truss':'老机械厂旧址','wutong':'南一路与北一路之间','pagoda':'镜湖东塘',
 'swim':'醉晚路西侧','arena':'中心操场南侧','track':'沁苑西侧','east':'东区鸟瞰','east9':'东九湖西岸',
 'ai':'东校区','yunyuan':'东校区生活区','river':'韵苑北侧','hill':'南麓与校园','all':'华中科技大学 · 洪山主校区'}
EN={'gate':'HONGSHAN CAMPUS','axis':'SOUTH BUILDING NO. 1','west':'WEST CAMPUS','west12':'WEST BUILDING NO. 12',
 'sunflower':'THE GRADUATION GARDEN','yuan':'YOUTH GARDEN','reading':'CAMPUS LIBRARY','truss':'UNIVERSITY HISTORY MUSEUM',
 'wutong':'WUTONGYU ACADEMIC EXCHANGE CENTRE','pagoda':'ZUIWAN PAVILION','swim':'NATATORIUM',
 'arena':'OPTICS VALLEY GYMNASIUM','track':'CENTRAL ATHLETICS FIELD','east':'EAST CAMPUS',
 'east9':'EAST BUILDING NO. 9','ai':'COMPUTER SCIENCE & ARTIFICIAL INTELLIGENCE','yunyuan':'YUNYUAN RESIDENCES',
 'river':'HUXI RIVER','hill':'YUJIA HILL','all':'HUAZHONG UNIVERSITY OF SCIENCE AND TECHNOLOGY'}
FONT={'main':'STZHONGS.TTF','kai':'simkai.ttf','cn':'msyh.ttc','en':'arial.ttf','med':'arialbd.ttf','rom':'georgia.ttf'}
@lru_cache(maxsize=28)
def ft(name,size):return ImageFont.truetype(str(FONT_DIR/FONT[name]),int(round(size*2)))
def print_line(d,x,y,val,sz,f='cn',col=BONE,spacing=0):
    font=ft(f,sz)
    for ch in val:
        d.text((round(x*2),round(y*2)),ch,font=font,fill=col,anchor='ls')
        x+=font.getlength(ch)*.5+spacing
    return x
def fade(u):
    u=max(0.,min(1.,u))
    return u*u*(3.-2*u)
def title_card(k,label):
    w,h=(1920,290) if k=='all' else (1240,373 if k=='gate' else 277)
    im=Image.new('RGBA',(2*w,2*h));d=ImageDraw.Draw(im)
    if k=='gate':
        print_line(d,94,191,'Cupid-华中科技大学三维校园',56,'main',BONE,1.5)
        print_line(d,97,249,'洪山主校区',30,'cn',WARM,2.5)
    elif k=='all':
        print_line(d,91,183,'华中科技大学',53,'main',BONE,3)
        print_line(d,95,223,'洪山主校区     /     三维校园模型',24,'cn',BONE,1.1)
        # Two-line attribution is intentionally present inside the exported film.
        print_line(d,1054,201,'Map data © OpenStreetMap contributors   ·   GBA, Zhu et al. (CC BY-NC 4.0)',18,'en',BONE,.25)
        print_line(d,1054,231,'Copernicus DEM   /   Sentinel-2   /   SRTM   /   Meta & WRI   /   Poly Haven',18,'en',BONE,.22)
    else:
        d.line((191,201,281,201),fill=WARM,width=5)
        print_line(d,155,107,LOCATIONS[k],20,'cn',WARM,1.47)
        print_line(d,92,176,label,50 if len(label)<8 else 45,'main',BONE,2.2)
        print_line(d,96,213,EN[k],16,'med',BONE,1.87)
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    rgba=np.asarray(im,dtype=np.float32)
    gy,gx=np.ogrid[0:h,0:w]
    if k=='all':gradient=np.broadcast_to(np.minimum(1.,(gy/h)**1.63)*.748,(h,w))
    elif k=='gate':
        fy=np.clip(gy/211.,0.,1.)
        fx=np.clip((w-gx)/480.,0.,1.)
        gradient=.67*fy**2*(3.-2.*fy)*fx**2*(3.-2.*fx)
    else:
        gradient=np.minimum(1.,(gy/h)**1.15)*.78*np.clip(1.-(gx/w)**1.7,0,1)**1.97
    alp=rgba[:,:,3:4]/255.
    mask=gradient[:,:,None].astype('f')*(1.-alp)
    premul=rgba[:,:,2::-1]*alp+mask*np.array([20.,25.,11.],dtype='f')
    alpha=alp+mask
    # Premultiplied overlay in a bounded box, not a global frame operation.
    return w,h,premul,alpha
def put_title(img,card,factor):
    if factor<=0:return
    w,h,premul,alpha=card
    region=img[-h:,:w,:]
    region[:]=np.clip(region*(1.-alpha*factor)+premul*factor+.5,0,255).astype('uint8')
def graded(path):
    img=cv2.imdecode(np.fromfile(path,np.uint8),cv2.IMREAD_COLOR)
    if img is None or img.shape!=(H,W,3):raise RuntimeError('Incorrect frame '+str(path))
    return img
def chapters(path):
    lines=[';FFMETADATA1','title=Cupid-华中科技大学三维校园','artist=Cupid-qrq',
        'comment=Map data © OpenStreetMap contributors | GBA, Zhu et al., CC BY-NC 4.0 | Copernicus DEM | Sentinel-2 | SRTM | Meta and WRI | Poly Haven']
    t=0
    for name,duration,label,*_ in REEL:
        lines+=['[CHAPTER]','TIMEBASE=1/1000',f'START={t*1000}',f'END={(t+duration)*1000}','title='+label]
        t+=duration
    path.write_text('\n'.join(lines)+'\n',encoding='utf8')
def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',default='.work/film')
    ap.add_argument('--out',default='output/HUST.mp4')
    ap.add_argument('--limit',type=int,default=0,help='Seconds, for tests only')
    ap.add_argument('--crf',type=float,default=16.0)
    args=ap.parse_args()
    limit=min(args.limit or DURATION,DURATION)
    frames=ROOT/args.frames
    dst=ROOT/args.out
    count=limit*FPS
    if args.limit and dst.parent.name!='.work':raise RuntimeError('Keep partial videos in .work')
    paths=[frames/('cam_%04d.jpg'%i)for i in range(1,count+1)]
    missing=[path.name for path in paths if not path.exists() or path.stat().st_size<24000]
    if missing:raise FileNotFoundError('Missing '+str(len(missing))+' frames: '+str(missing[:3]))
    if not (WORK/'campus.wav').exists():raise RuntimeError('Run score.py first')
    metadata=WORK/'film.ffmetadata'
    chapters(metadata)
    enc=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[enc,'-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(FPS),'-i','pipe:0',
        '-i',str(WORK/'campus.wav'),'-f','ffmetadata','-i',str(metadata),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2' if not args.limit else '-1',
        '-filter_threads','3','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,hqdn3d=0.45:0.65:2.4:2.4',
        '-c:v','libx264','-preset','medium','-threads','9','-crf',str(args.crf),'-g','48','-keyint_min','12',
        '-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-af','volume=-3.1dB','-ar','48000','-t',str(limit),'-movflags','+faststart',str(dst)]
    t=time.monotonic()
    pos=0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE)as proc:
        try:
            for k,dur,label,*_ in REEL:
                if pos>=count:break
                card=title_card(k,label)
                print('ENCODE',k,pos,'elapsed',round(time.monotonic()-t,2),flush=True)
                for j in range(min(dur*FPS,count-pos)):
                    img=graded(paths[pos])
                    enter=(j-.24*FPS)/(.46*FPS)
                    leave=(dur*FPS-j-1-.18*FPS)/(.38*FPS)
                    if k=='all':enter=(j-1.19*FPS)/(.76*FPS);leave=1.
                    if k=='gate':enter=(j-.68*FPS)/(.81*FPS)
                    put_title(img,card,fade(min(enter,leave)))
                    gain=min(1.,(pos+.9)/18.,(DURATION*FPS-pos)/25.)
                    if gain<1.:img=cv2.convertScaleAbs(img,alpha=fade(gain))
                    proc.stdin.write(memoryview(img))
                    pos+=1
        finally:proc.stdin.close()
        code=proc.wait()
        if code:raise RuntimeError('Video encoder exit '+str(code))
    print('COMPLETE',pos,dst,dst.stat().st_size,round(time.monotonic()-t,2))
if __name__=='__main__':run()
