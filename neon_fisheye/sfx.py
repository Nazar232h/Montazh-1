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
# sparse on purpose: one soft whoosh per phrase, a low thump on every other one, a shutter on the few negative flashes
D=E.dyn
for k,c in enumerate(E.CUTS):
    fx((1491,1492)[k%2],c/30-.01,-3,.7,pan=(-.3,.3)[k%2])
    if k%2==0: fx(2782,c/30,-7,.5)
prev=None
for f in range(int(E.END*30)):
    look,_,q,j,a=D.plan(f)
    if look is not prev and look in (D.neg,D.negr): fx(1438,f/30,-10,.2)
    prev=look
fx(2908,19.38,-6,.7)                                     # final hit
n=int(.25*SR); song[-n:]*=np.linspace(1,0,n)[:,None]**1.5
env=np.abs(bus).max(1); n=int(.02*SR); env=np.convolve(env,np.ones(n)/n,'same'); g=1-.0*np.clip(env/.25,0,1); g=np.convolve(g,np.ones(2*n)/(2*n),'same')
bus*=.224
# even the effects out: lift quiet ones, hold loud ones, always under the song
def env_(x,ms): k=int(ms*SR/1000); return np.sqrt(np.convolve((x**2).mean(1),np.ones(k)/k,'same')+1e-12)
be=env_(bus,60); se=env_(song*10**(7/20),400); bus*=np.minimum(1.3,se*10**(-19/20)/be)[:,None]
GAIN=10**(7/20); mix=song*GAIN*g[:,None]+bus; mix[-480:]*=np.linspace(1,0,480)[:,None]
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('song',round(rms(song*GAIN),1),'sfx',round(rms(bus),1),'mix',round(rms(mix),1),'peak',np.abs(mix).max().round(3))
v=[rms(bus[int(t*SR):int((t+.25)*SR)])-rms(song[int(t*SR):int((t+.25)*SR)]*GAIN) for t in D.WORDS]; print('sfx vs song on the words, dB: median %.1f, loudest %.1f'%(np.median(v),max(v)))
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=level_in=1:limit=0.80:attack=4:release=60:level=disabled','-ar',str(SR),'-c:a','pcm_s24le',f'{WK}/mix.wav'],input=mix.astype(np.float32).tobytes(),check=True)
