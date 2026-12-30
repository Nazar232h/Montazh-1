"""V3 sound: the extended song with a few quiet effects. usage: sfx3.py WORKDIR out.wav"""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.io import wavfile
import render3 as V
W=sys.argv[1]; SR=48000; N=int(V.DUR*SR); r=np.random.default_rng(7)
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{W}/dl/tt3.mp4','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
o=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float); L=round(V.LAG*SR); j=int(10.15*SR); xf=int(.02*SR); w=np.linspace(0,1,xf)[:,None]
song=np.vstack([o[:j],o[j:j+xf]*(1-w)+o[j-L:j-L+xf]*w,o[j-L+xf:]]); song=np.vstack([song,np.zeros((max(0,N-len(song)),2))])[:N]
song*=10**(-16/20)/np.sqrt((song[:int(20*SR)]**2).mean())
fx=np.zeros((N,2)); T=lambda d:np.arange(int(d*SR))/SR
f=lambda x,a,b=None:sosfilt(butter(2,[a,b] if a and b else (a or b),'band' if a and b else ('high' if a else 'low'),fs=SR,output='sos'),x)
def put(t,x,g):
    i=int(round(t*SR)); n=min(len(x),N-i); fx[i:i+n]+=g*x[:n,None]
def punch():
    t=T(.35); return np.tanh(1.3*(np.sin(2*np.pi*np.cumsum(50+150*np.exp(-t*45))/SR)*np.exp(-t*14)+f(r.normal(size=len(t)),800,4500)*np.exp(-t*80)*.7+f(r.normal(size=len(t)),None,400)*np.exp(-t*32)*1.6))
def sub():
    t=T(1.0); return np.sin(2*np.pi*np.cumsum(34+34*np.exp(-t*4))/SR)*np.exp(-t*3.4)*(1-np.exp(-t*300))
def whoosh(d=.34,p=.75):
    t=T(d); u=t/d; n=r.normal(size=len(t)); e=np.where(u<p,(u/p)**2.6,np.exp(-(u-p)*10))
    return 1.4*e*sum(f(n,c*.75,c*1.3)*np.exp(-((np.minimum(u/p,1)*5-i)/1.4)**2) for i,c in enumerate(np.geomspace(300,3800,6)))
def riser(d):
    t=T(d); return f(r.normal(size=len(t)),900,6000)*(t/d)**2.5*np.clip((d-t)/.01,0,1)*.6
K=V.K
PUNCH=[('a1',.50),('a3',.42),('a5',.42),('a7',.36),('b1',.42),('b4',.38),('b11',.42)]   # only the main contacts
for k,g in PUNCH: put(V.KT[k]-.004,punch(),g*.62)
for k in('big',): put(V.KT[k]-.004,sub(),.34)
for c in(V.g8(-8),V.P(-1),V.P(22)): put(c-.255,whoosh(),.13)      # three visible whip transitions
put(V.KT['big']-.78,riser(.78),.16)
mix=song+fx; C=10**(-1.2/20); g=np.minimum(1,C/np.maximum(maximum_filter1d(np.abs(mix).max(1),481),1e-9)); g=uniform_filter1d(g,241); mix=np.clip(mix*g[:,None],-C,C)
mix*=np.clip((N-np.arange(N))/(.25*SR),0,1)[:,None]
wavfile.write(sys.argv[2],SR,(mix*32767).astype(np.int16)); wavfile.write(W+'/song3.wav',SR,(np.clip(song,-1,1)*32767).astype(np.int16))
db=lambda x:20*np.log10(np.sqrt((x**2).mean())); print('song %.1f dB, fx %.1f dB, min limiter gain %.2f, joint step %.4f'%(db(song),db(fx),g.min(),np.abs(np.diff(song[j-50:j+xf+50],axis=0)).max()),'effects:',len(PUNCH)+5)
