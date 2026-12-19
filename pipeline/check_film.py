"""Independent video decode and timing check. FFmpeg decodes both tracks.
OpenCV decodes every frame again to inspect brightness, cuts and frozen frames.
"""
from pathlib import Path
from film import ROOT,REEL
import cv2,subprocess,numpy as np,sys,json,math,re,os,argparse,struct,time
import imageio_ffmpeg
def main():
    p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true')
    a=p.parse_args();preview=a.preview
    src=ROOT/('.work/preview.mp4' if preview else 'output/HUST.mp4')
    out=ROOT/('.work'if preview else '.work/checks')
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    fps=24
    expected=12 if preview else sum(r[1]for r in REEL)
    def ff(*args):
        run=subprocess.run([ffmpeg,'-hide_banner','-nostats','-xerror','-i',str(src),*args],capture_output=True)
        if run.returncode:raise RuntimeError(run.stderr.decode('utf8','replace')[-600:])
        return run.stdout.decode('utf8','replace'),run.stderr.decode('utf8','replace')
    cap=cv2.VideoCapture(str(src));assert cap.isOpened()
    assert cap.get(cv2.CAP_PROP_FPS)==fps
    assert cap.get(cv2.CAP_PROP_FRAME_WIDTH)==1920 and cap.get(cv2.CAP_PROP_FRAME_HEIGHT)==1080
    count=0;frames=[];luma=[];last=None;delta=[];chapters=[];boundaries=[0]
    for name,duration,label,*_ in REEL:
        if boundaries[-1]>=expected*fps:break
        chapters.append(dict(id=name,name=label,at=boundaries[-1]//fps))
        boundaries.append(min(expected*fps,boundaries[-1]+duration*fps))
    all_mid={int((a+b)/2):i for i,(a,b)in enumerate(zip(boundaries,boundaries[1:]))}
    folder=ROOT/'.work/film-qc';folder.mkdir(exist_ok=True)
    print('Decoding',src,flush=True)
    while True:
        ok,frame=cap.read()
        if not ok:break
        v=cv2.resize(frame,(192,108),interpolation=cv2.INTER_AREA)
        luma.append(float(cv2.cvtColor(v,cv2.COLOR_BGR2GRAY).mean()))
        delta.append(float(cv2.absdiff(v,last).mean()) if last is not None else 0.)
        last=v
        if count in all_mid:
            i=all_mid[count]
            cv2.imwrite(str(folder/(chapters[i]['id']+'.jpg')),cv2.resize(frame,(800,450),interpolation=cv2.INTER_AREA),[1,96])
        count+=1
    cap.release()
    assert count==expected*fps,(count,expected)
    assert all(6.<x<252. for x in luma[23:-25])
    for row,start,end in zip(chapters,boundaries,boundaries[1:]):
        row['mean_luma']=round(float(np.mean(luma[start:end])),2)
        row['interframe_delta']=round(float(np.mean(delta[start+1:end])),4)
        row['frames']=end-start
        assert row['interframe_delta']>.08
    assert luma[0]<3
    if not preview:assert luma[-1]<3
    metadata,desc=ff('-loglevel','error','-f','ffmetadata','-')
    assert metadata.count('[CHAPTER]')==(0 if preview else len(REEL))
    if not preview:
        pieces=metadata.split('[CHAPTER]')[1:]
        for row,raw in zip(chapters,pieces):
            assert 'title='+row['name']in raw
            start=int(re.search(r'START=(\d+)',raw)[1])
            end=int(re.search(r'END=(\d+)',raw)[1])
            u,d=map(int,re.search(r'TIMEBASE=(\d+)/(\d+)',raw).groups())
            assert abs(start*u/d-row['at'])<.002
            assert abs((end-start)*u/d-row['frames']/fps)<.002
    audio,desc=ff('-map','0:v:0','-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-')
    (ROOT/'.work/audio-inspection.txt').write_text(desc,encoding='utf8')
    assert 'Video: h264'in desc and 'Audio: aac'in desc and '48000 Hz, stereo'in desc
    summary=desc.split('Summary:')[-1]
    lu=float(re.search(r'I:\s+(-?\d+\.?\d*)\s+LUFS',summary)[1])
    peak=float(re.search(r'Peak:\s+(-?\d+\.?\d*)\s+dBFS',summary)[1])
    assert -38<lu<-8 and peak<0.
    repeat=[i for i,x in enumerate(delta) if 16<i<count-24 and x<.001]
    result=dict(valid=True,file=src.name,bytes=src.stat().st_size,frame_count=count,
                size=[1920,1080],fps=fps,duration_s=count/fps,video='H.264',audio='AAC 48kHz stereo',
                chapter_count=metadata.count('[CHAPTER]'),shots=chapters,integrated_lufs=lu,true_peak_dbfs=peak,
                inner_min_luma=round(min(luma[24:-24]),2),inner_max_luma=round(max(luma),2),
                near_identical_downsampled_frames=repeat,all_frames_decoded=True)
    (out/'film.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('OK',count,'frames',len(chapters),'shots',lu,'LUFS',peak,'dBFS','near identical frames',repeat[:5])
if __name__=='__main__':main()
