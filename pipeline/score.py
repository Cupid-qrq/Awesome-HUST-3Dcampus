"""Original chamber miniature for the campus film. No samples, plug-ins or external audio.
Output: stereo 48 kHz PCM, aligned with film.REEL, including the final decay.
"""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
from film import REEL, ROOT
from math import pi

FS=48000
DURATION=sum(s[1] for s in REEL)
N=int(FS*DURATION)
R=np.random.default_rng(10371952)
tau=2*pi
beat=.75
def pitch(key):return 440.*2**((key-69)/12.)
def timeline(seconds):return np.arange(round(seconds*FS),dtype='f')/FS
def env(t,attack,decay):
    return (1.-np.exp(-t/max(.0002,attack)))*np.exp(-t/decay)
def filtered(y,lo,hi):
    return sosfilt(butter(2,[lo,hi],fs=FS,output='sos',btype='bandpass'),y).astype('f')
def shape(t0,t1,x):
    s=np.clip((x-t0)/(t1-t0),0.,1.)
    return s*s*(3.-2.*s)
def place(buffer,wave,at,gain,pan):
    i=round(at*FS);j=max(i,0)
    n=min(len(wave)-(j-i),N-j)
    if n<1:return
    l=np.sqrt((1.-pan)*.5)*gain;r=np.sqrt((1.+pan)*.5)*gain
    buffer[j:j+n,0]+=l*wave[j-i:j-i+n]
    buffer[j:j+n,1]+=r*wave[j-i:j-i+n]
def felt(key,vel,hold,lead=False):
    # Coupled, slightly inharmonic strings with a short felt action. The three
    # strings are detuned by different amounts across the keyboard.
    f=pitch(key);t=timeline(min(7.9,hold+3.74))
    v=np.zeros_like(t)
    detune=R.uniform(.00073,.00154)
    for i,amp in enumerate([1.,.405,.222,.113,.045,.052,.025,.017],1):
        if f*i>11000:continue
        s=i*f*np.sqrt(1.+.000095*i*i)
        a=amp*vel**(.49*i)
        bend=R.uniform(.01,.056)*np.exp(-t/.031)
        angle=tau*s*t+bend+R.uniform(-.066,.066)
        y=np.sin(angle)+.48*np.sin(angle*(1.+detune))+.61*np.sin(angle*(1.-detune*.94))
        decay=(2.95 if lead else 2.43)*(231./f)**.28/(i**.53)
        v+=a*y*env(t,.0046,decay)
    v*=1.-.90*shape(hold,hold+.742,t)
    v+=R.normal(0.,1.,len(t)).astype('f')*.031*np.exp(-t/.0075)
    v*=1.-shape(t[-1]-.2,t[-1],t)
    return v
def silk(key,hold):
    f=pitch(key);t=timeline(hold+1.68);v=np.zeros_like(t)
    for voice in range(3):
        d=R.uniform(-.0027,.0027)
        phi=tau*f*((1+d)*t+.000076*np.sin(tau*R.uniform(2.93,4.77)*t)+.00018*np.sin(tau*.336*t+.725*voice))
        phase=R.uniform(-pi,pi)
        v+=np.sin(phi+phase)+.216*np.sin(2.*phi+phase)+.089*np.sin(3.*phi+phase)+.028*np.sin(5.*phi+phase)
    v*=shape(0.,.84,t)*(1.-shape(hold*.71,hold+1.65,t))*(.86+.14*np.cos(tau*.26*t+R.uniform(0.,pi)))
    return v
def pluck(key):
    f=pitch(key);t=timeline(1.91)
    v=.91*np.sin(tau*f*t+.041*np.exp(-t/.02))
    for k,a in [(2,.35),(3,.088),(4,.045),(5,.07)]:
        v+=a*np.sin(tau*f*k*t*(1-.00019*k))*np.exp(-t/(.46/k))
    return v*env(t,.003,.49)
def birds(sec):
    t=timeline(sec)
    f=R.choice([1860.,2020.,2250.,2920.])
    s=f*(1.+.18*np.sin(pi*t/sec)+.1*t/sec+.012*np.sin(tau*19*t))
    p=np.cumsum(s)*tau/FS
    return (np.sin(p)+.153*np.sin(2*p))*np.sin(pi*t/sec)**2
def atmosphere():
    a=np.zeros((N,2),'f')
    t=timeline(DURATION)
    for j in range(2):
        v=R.normal(size=N).astype('f')
        wind=filtered(v,230,1320)
        hiss=filtered(v,2900,9000)
        a[:,j]+=(.029*wind+.0032*hiss)*(.51+.18*np.sin(.583*t+j*.7)+.23*np.cos(.218*t+j*.42))
    for start in [.48,2.83,17.2,20.24,25.22,26.91,36.7,43.52,48.26,74.,80.62,86.1,88.84]:
        pan=R.uniform(-.76,.72)
        for n in range(R.integers(2,5)):
            place(a,birds(R.uniform(.065,.157)),start+n*.204,.012*R.uniform(.54,.93),pan)
    return a
# Eight-bar motifs, 4/4 at 80 bpm. The second half returns to the first phrase
# over a different bass. Keys are MIDI numbers; events are in quarter notes.
PROGRESS=[
 (38,[57,62,66,69]),(37,[57,61,64,69]),(35,[54,59,62,66]),(33,[52,57,61,64]),
 (31,[50,55,59,62]),(30,[50,54,57,62]),(40,[52,55,59,62]),(33,[52,57,59,64]),
 (38,[54,57,62,69]),(42,[54,61,64,69]),(43,[55,59,62,66]),(45,[57,61,64,69]),
 (35,[54,59,62,66]),(31,[50,55,59,64]),(40,[52,57,59,64]),(38,[54,57,62,69]),
 (31,[55,59,62,69]),(33,[52,57,61,64]),(35,[54,59,62,66]),(42,[57,61,64,69]),
 (43,[55,59,62,66]),(38,[54,57,62,69]),(40,[52,55,59,62]),(33,[52,57,61,64]),
 (38,[54,57,62,69]),(37,[52,57,61,64]),(35,[54,59,62,66]),(31,[55,59,62,69]),
 (40,[52,55,59,62]),(33,[52,57,61,64]),(38,[54,57,62,69]),(38,[50,57,62,66])]
MELODY=[
 [(1.5,69),(2.5,74),(3.5,76)],[(0,76),(2,73),(3.,69)],[(.5,71),(2.5,66)],[(1.,64),(2.,66),(3.,69)],
 [(0,71),(1.,74),(2.,78),(3.5,76)],[(0,74),(2.,69)],[(0,67),(1.5,69),(2.,71)],[(0.,69),(3.,64)],
 [(.25,66),(1.5,69),(2.,74),(3.,76)],[(0.,78),(1.,76),(2.5,73)],[(0,71),(1.5,74),(3.,78)],[(0.,76),(2.,73),(3.5,69)],
 [(0,71),(1.5,74),(2.5,76),(3.,78)],[(0,79),(1.5,78),(2.,74),(3.,71)],[(.25,69),(1.,71),(2.,64)],[(0,66),(2.,62)],
 [(0.,67),(1.5,69),(2.,71),(3.,74)],[(0.,76),(1.,73),(2.5,69)],[(0,71),(1.,74),(2.5,78),(3.5,81)],[(0,81),(2.,78),(3.,76)],
 [(0,79),(1.,78),(2.,74),(3.5,71)],[(.5,69),(1.5,74),(2.5,78)],[(0,76),(1.,74),(2.,71),(3.,67)],[(0.,69),(2.,73),(3.,76)],
 [(0.,78),(1.5,76),(2.,74),(3.,69)],[(0.,73),(1.5,69),(2.,64)],[(.5,66),(1.,69),(2.,71),(3.5,74)],[(0,74),(1.,71),(2.5,67)],
 [(0,64),(1.,67),(1.5,69),(2.,71)],[(0.,69),(1.5,73),(2.,76),(3.,69)],[(0.,74),(2.,69)],[(0.,62),(1.,66),(1.5,69),(2.,74)]
]
def make():
    dry=np.zeros((N,2),'f')
    pads=np.zeros_like(dry)
    for bar,((bass,chord),melody) in enumerate(zip(PROGRESS,MELODY)):
        start=bar*beat*4
        level=np.interp(bar,[0,4,9,15,18,22,27,31],[.68,.90,.95,.68,1.02,1.,.83,.56])
        place(dry,felt(bass,.694,2.39),start,.148*level,-.13)
        if bar not in (0,3,7,11,15,30,31):
            place(dry,felt(bass+12,.55,.92),start+beat*2.47,.062*level,.097)
        for i,k in enumerate(chord):
            if bar>0 or i%2==0:
                place(pads,silk(k,3.1),start-.17,.021*level,(i-1.5)*.312)
            if i<=2 or bar%4==1:
                place(dry,felt(k,.549,1.787),start+.042*i,.073*level,-.32+.12*i)
        if bar>=3 and bar not in [6,7,11,15,23,29,30,31]:
            for j,i in enumerate([0,1,2,3,2,1]):
                if j==4 and bar%2==0:continue
                k=chord[i]+12
                place(dry,pluck(k),start+beat*(.5+j*.5)+R.uniform(-.012,.012),.049*level*(1.13-.065*j),.32)
        for j,(at,key) in enumerate(melody):
            duration=(melody[j+1][0]-at)*beat if j<len(melody)-1 else (4.3-at)*beat
            position=start+at*beat+R.uniform(-.019,.017)
            place(dry,felt(key,R.uniform(.71,.84),max(.43,duration+.26),True),position,.185*level,R.uniform(-.07,.22))
            if bar in (4,8,10,13,18,19,22,24,26,30) and j==0:
                place(dry,pluck(key+12),position+.016,.059*level,.36)
    dry+=pads
    # Stereo early reflections, then a band-limited, decorrelated room response.
    wet=np.zeros_like(dry)
    for i in range(2):
        for delay,weight in [(.045,.125),(.071,.081),(.103,.073),(.169,.064),(.236,.034)]:
            n=int(FS*(delay+i*.0024))
            wet[n:,i]+=dry[:-n,1-i]*weight
        t=timeline(2.9)
        ir=filtered(R.normal(size=len(t)),135,4850)*np.exp(-t/.53)*shape(.019,.12,t)
        ir=ir/np.linalg.norm(ir)
        wet[:,i]+=.178*fftconvolve(dry[:,i],ir,mode='full')[:N]
    t=timeline(DURATION)
    master=np.tanh((dry+wet+atmosphere())*1.01)
    master*=shape(0.,.68,t)[:,None]*(1.-shape(DURATION-2.85,DURATION,t))[:,None]
    master*=.83/np.max(abs(master))
    dest=ROOT/'.work/campus.wav'
    write(dest,FS,np.int16(np.clip(master,-1.,1.)*32767))
    print(dest,len(master)/FS,'seconds; peak',float(abs(master).max()),'rms_dB',round(float(20*np.log10(np.sqrt((master**2).mean()))),2))
if __name__=='__main__':make()
