"""song + sound design -> WORKDIR/mix.wav. Cues follow the edit list in reel43.py"""
import sys,subprocess as sp,numpy as np
WK=sys.argv[1]; sys.path.insert(0,__file__.rsplit('/',1)[0]); import reel43 as E
SR=48000; N=int(E.END*SR)
def load(f): return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
song=load(f'{WK}/ref/song.mp4')[:N]; bus=np.zeros((N,2)); C={}; SL=np.sqrt((song**2).mean())
def fx(i,t,db,dur=None,pk=True,pan=0,start=0,rate=1.):
    """pk: put the loudest moment on t, otherwise the first audible sample. db = peak level"""
    q=song[int(max(0,t-.05)*SR):int((t+.3)*SR)]; db+=float(np.clip(20*np.log10(np.sqrt((q**2).mean())/SL+1e-6),-3,5))  # follow the vocal's level
    if i not in C: x=load(f'{WK}/br/s/{i}.mp3'); C[i]=x/np.abs(x).max()
    x=C[i][int(start*SR):]
    if dur: x=x[:int(dur*SR)]
    if rate!=1: q=np.arange(0,len(x)-1,rate); x=np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
    e=np.abs(x).max(1); x=x/max(e.max(),1e-6); e=e/max(e.max(),1e-6); on=int(np.argmax(e>.08)); x=x[on:]; e=e[on:]
    off=int(np.argmax(np.convolve(e,np.ones(480)/480,'same'))) if pk else 0; f=min(len(x)//4,int(.08*SR)); x=x.copy(); x[-f:]*=np.linspace(1,0,f)[:,None]
    a=int(t*SR)-off
    if a<0: x=x[-a:]; a=0
    n=min(len(x),N-a)
    if n>0: bus[a:a+n]+=x[:n]*10**(db/20)*np.array([1-max(0,pan),1+min(0,pan)])
scr=[702,701,709,704]; wh=[1491,1492]; j=w=0
import os; scr=[i for i in scr if os.path.exists(f'{WK}/br/s/{i}.mp3')]
fx(705,.02,-5,pk=False)                                  # needle drop
for k,s in enumerate(E.SH):
    t,kd=s[0],s[1]
    if k==0: continue
    if kd=='f': fx(wh[w%2],t,-5,1.0,pan=(-.4,.4)[w%2]); fx(1143 if w%3==0 else 2782,t,-8,.9); w+=1
    elif kd=='c': fx(1491,t+.02,-1,1.0); w+=1
    elif kd=='y': fx(2908,t,-5,.6)
    else:
        prev=E.SH[k-1][1]; fx(1492,t+.02,-3,.7,rate=1.15); fx(scr[j%len(scr)],t,-3 if prev=='d' else -6,.45,pk=False,pan=(-.3,.3)[j%2]); j+=1
for a,b,ws in E.r.LY:                                    # letters ticking in, then snapping together
    for (t,word,*_,an) in ws:
        if an=='fly':
            for i in range(0,len(word),2): fx(275,t-.10+i*.20/len(word),-15,pk=False,rate=1+.08*(i%5),pan=.5*(-1)**i)
            fx(2354,t+.16,-10,.3)
        else: fx(2358,t,-9,rate=1.15)
fx(1300,1.95,-2,1.6,pk=False); fx(1279,1.95,-7,2.2)      # lightning
fx(1059,2.54,-5,.95,pk=False)                            # clock
fx(1329,6.25,-4,1.0)                                     # fire
fx(1438,10.68,-2); fx(1432,11.06,-3); fx(1438,11.28,-7)  # shutter
fx(2596,13.14,-7,.8); fx(1329,16.88,-5,.9)
fx(1714,17.66,-3,1.2); fx(1492,18.12,-3)                 # train passes
fx(1059,18.96,-6,.5,pk=False); fx(790,19.36,-8,2.4); fx(2908,19.38,-3,.7); fx(703,19.72,-2,pk=False)
# song slows with the record at the very end
i0=int(19.74*SR); u=np.arange(N-i0)/(N-i0); pos=i0+np.cumsum(np.maximum(0,1-u)**.8); tail=np.stack([np.interp(pos,np.arange(N),song[:,c]) for c in (0,1)],1); song[i0:]=tail*(1-u[:,None]**3)
env=np.abs(bus).max(1); n=int(.02*SR); env=np.convolve(env,np.ones(n)/n,'same'); g=1-.0*np.clip(env/.25,0,1); g=np.convolve(g,np.ones(2*n)/(2*n),'same')
bus*=.28; GAIN=10**(7/20); mix=song*GAIN*g[:,None]+bus; mix[-480:]*=np.linspace(1,0,480)[:,None]
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('song',round(rms(song*GAIN),1),'sfx',round(rms(bus),1),'mix',round(rms(mix),1),'peak',np.abs(mix).max().round(3))
for s in E.SH[1:]:
    q=slice(int((s[0]-.03)*SR),int((s[0]+.2)*SR)); print(f"{s[0]}:{rms(bus[q])-rms(song[q]*GAIN):+.0f}",end=' ')
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=level_in=1:limit=0.87:attack=4:release=60:level=disabled','-ar',str(SR),'-c:a','pcm_s24le',f'{WK}/mix.wav'],input=mix.astype(np.float32).tobytes(),check=True)
