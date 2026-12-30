"""Synthesised sound design mixed with the song. usage: sfx.py WORKDIR out.wav   (events come from the render2 timeline)"""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
import render2 as V
W=sys.argv[1]; SR=48000; N=int(14.35*SR); r=np.random.default_rng(7)
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{W}/dl/tt3.mp4','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
song=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float); song=np.vstack([song,np.zeros((max(0,N-len(song)),2))])[:N]
fx=np.zeros((N,2)); duck=np.ones(N)
f=lambda x,a,b=None,o=2:sosfilt(butter(o,[a,b] if a and b else (a or b),'band' if a and b else ('high' if a else 'low'),fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
def put(t,x,g=1.,pan=0.):
    i=int(round(t*SR)); j=max(0,-i); x=x[j:]; i=max(i,0); n=min(len(x),N-i)
    if n>0: fx[i:i+n]+=g*x[:n,None]*np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414
def punch(big=1.):
    t=T(.5); body=np.sin(2*np.pi*np.cumsum(48+170*np.exp(-t*42))/SR)*np.exp(-t*(15-6*big))
    slap=f(r.normal(size=len(t)),900,5200)*np.exp(-t*75)*.9; crack=f(r.normal(size=len(t)),3500)*np.exp(-t*260)*.8; meat=f(r.normal(size=len(t)),None,420,)*np.exp(-t*30)*2.2
    return np.tanh((body*1.1+slap+crack+meat)*1.5)
def sub(d=1.1,a=70,b=32):
    t=T(d); return np.sin(2*np.pi*np.cumsum(b+(a-b)*np.exp(-t*4))/SR)*np.exp(-t*3.2)*(1-np.exp(-t*300))
def whoosh(d=.26,peak=.72,lo=300,hi=5200):
    """noise with a sweeping band, loudest at peak*d"""
    t=T(d); n=r.normal(size=len(t)); u=t/d; env=np.where(u<peak,(u/peak)**2.6,np.exp(-(u-peak)*9)); o=np.zeros(len(t))
    for i,c in enumerate(np.geomspace(lo,hi,7)): o+=f(n,c*.75,c*1.3)*np.exp(-((np.minimum(u/peak,1)*6-i)/1.3)**2)
    return o*env*1.6
def riser(d):
    t=T(d); u=t/d; n=f(r.normal(size=len(t)),1200)*u**2.5*.5; s=np.sin(2*np.pi*np.cumsum(180*2**(2.2*u))/SR)*u**2*.22; return (n+s)*(1+.5*np.sin(2*np.pi*np.cumsum(8+24*u)/SR))*(1-np.clip((t-d+.004)/.004,0,1))
def glitch(d=.07):
    t=T(d); return np.sign(np.sin(2*np.pi*np.repeat(r.choice([220,440,880,1760,3100],12),len(t)//12+1)[:len(t)]*t))*np.repeat(r.random(16)>.4,len(t)//16+1)[:len(t)]*.35*np.exp(-t*12)
def shutter():
    t=T(.09); a=f(r.normal(size=len(t)),2500,9000)*np.exp(-t*220); b=np.roll(a,int(.045*SR))*.7; b[:int(.045*SR)]=0; return (a+b)*1.4
def heart():
    t=T(.45); h=lambda t0,g:g*np.where(t>=t0,np.sin(2*np.pi*(46+30*np.exp(-(t-t0)*30))*(t-t0))*np.exp(-np.clip(t-t0,0,9)*17),0); return h(0,1)+h(.17,.7)
def bell(fr=1700):
    t=T(1.0); return sum(np.sin(2*np.pi*fr*k*t)*np.exp(-t*(5+3*k))/k for k in(1,1.51,2.38,3.2))*.22
K=V.K
for a in(.10,.62): put(a,heart(),.9)
put(.60,bell(1250),.18); put(K['k1']-1.0,riser(1.0),.5)
big={'k1','k3','k5','k7','big','k11','k13'}
for n in('k1','k2','k3','k4','k5','k6','k7','k8','k9','k11','k12'):
    t=K[n]; put(t,punch(1. if n in big else .5),.62 if n in big else .5); put(t-.15,whoosh(.2,.75,500,7000),.34,-.25 if n in('k1','k3','k6') else .25)
    i=int(t*SR); d=T(.22); duck[i:i+len(d)]=np.minimum(duck[i:i+len(d)],1-.30*np.exp(-d*14))
for n,g in(('k1',.5),('k3',.45),('k5',.45),('big',.7),('k13',.65)): put(K[n],sub(),g)
put(9.12,riser(K['big']-9.12),.55); put(K['big'],punch(1),.5); put(K['k13'],punch(1),.45); put(K['big'],bell(900),.3); put(K['k13'],bell(1100),.35)
for n in('r1','r2','r3'): put(K[n],shutter(),.8); put(K[n],punch(.3),.3)
for i,x in enumerate(V.C):          # transitions
    if i and x['a'] not in V.HITS: put(x['a']-.187,whoosh(),.26,.35*(-1)**i)
    if x.get('tout') in('pst','liquid'): put(x['b']-.08,glitch(.09),.35)
    if x.get('fx') in('scrib','scrib2'):
        for q in np.arange(x['a'],x['b'],1/12): put(q,glitch(.045),.3,.4*r.choice([-1,1]))
for j in range(1,4): put(V.g8(-8+j),shutter(),.75)
put(V.q(10.668),shutter(),.8)
for t in(V.g8(4),V.q(6.628),V.g8(5)): put(t,shutter(),.5); put(t-.1,whoosh(.16,.6),.22)
put(V.C[-1]['b'],glitch(.2),.3)
# short room tail
L=int(.7*SR); ir=r.normal(size=(L,2))*np.exp(-np.arange(L)/SR*8)[:,None]; ir=sosfilt(butter(2,[250,6000],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
m=2*N; wet=np.fft.irfft(np.fft.rfft(fx,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)[:N]; fx=fx+.16*wet
song*=10**(-17/20)/np.sqrt((song**2).mean())/.8; fx*=.72
mix=song*.80*duck[:,None]+fx*.62
# look-ahead limiter to -1 dBFS
from scipy.ndimage import maximum_filter1d,uniform_filter1d
C=10**(-1.2/20); pk=np.abs(mix).max(1); g=np.minimum(1,C/np.maximum(maximum_filter1d(pk,481),1e-9)); g=uniform_filter1d(g,241); mix=np.clip(mix*g[:,None],-C,C)
fade=np.clip((N-np.arange(N))/(.06*SR),0,1); mix*=fade[:,None]
wavfile.write(sys.argv[2],SR,(mix*32767).astype(np.int16)); np.save(W+'/fx.npy',fx.astype(np.float32))
db=lambda x:20*np.log10(np.sqrt((x**2).mean())); print('rms song %.1f fx %.1f mix %.1f peak %.2f minlimit %.2f'%(db(song*.8),db(fx*.62),db(mix),np.abs(mix).max(),g.min()))
