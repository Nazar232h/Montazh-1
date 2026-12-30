import os,numpy as np,sys,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
S=os.environ['SC'];SR=48000;T0,T1=.30,41.5;B=lambda k:.147+.58833*k;R=np.random.default_rng(5)
N=int((T1-T0)*SR);bus=np.zeros((N+SR*3,2));t_=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a):return sosfilt(butter(2,a,fs=SR,output='sos'),x)
def hp(x,a):return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
nz=lambda d:R.normal(0,1,int(d*SR));nm=lambda x:x/(np.abs(x).max()+1e-9)
def add(x,at,g,pan=0,pan2=None):
    i=int((at-T0)*SR)
    if i<0:x=x[-i:];i=0
    p=np.linspace(pan,pan if pan2 is None else pan2,len(x));bus[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.414;bus[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.414
def sweep(d,f0,f1,shape):  # noise through moving band, STFT-free: crossfaded bands
    n=nz(d);k=8;fs=np.geomspace(f0,f1,k);x=np.zeros_like(n);u=np.linspace(0,k-1,len(n))
    for i,f in enumerate(fs):x+=bp(n,f*.7,f*1.4)*np.clip(1-abs(u-i),0,1)
    return nm(x*shape)
def whoosh(d=.36,up=True):
    u=np.linspace(0,1,int(d*SR));e=np.sin(np.pi*u**1.4)**2;return sweep(d,500 if up else 5000,5000 if up else 400,e)
def impact(d=.9):
    t=t_(d);f=48+90*np.exp(-t*26);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5)+.5*lp(nz(d),900)*np.exp(-t*24);return nm(np.tanh(x*1.7))
def riser(d):
    t=t_(d);u=t/d;x=sweep(d,300,7000,u**2.2)+.25*np.sin(2*np.pi*np.cumsum(120*2**(u*2.5))/SR)*u**2;return nm(x)
def shutter():
    x=np.zeros(int(.16*SR))
    for at,a,f in((0,1,2600),(.055,.8,3400),(.09,.35,1800)):
        n=int(.022*SR);i=int(at*SR);x[i:i+n]+=a*bp(R.normal(0,1,n),f*.5,f*1.7)*np.exp(-np.arange(n)/SR*230)
    return nm(x)
def pop(f=520):
    t=t_(.09);return nm(np.sin(2*np.pi*np.cumsum(f*(1+1.4*np.exp(-t*70)))/SR)*np.exp(-t*55))
def tick():
    t=t_(.03);return nm(np.sin(2*np.pi*2300*t)*np.exp(-t*190)+.4*hp(nz(.03),4000)*np.exp(-t*300))
def paper():
    d=.3;u=np.linspace(0,1,int(d*SR));g=np.repeat(R.uniform(.2,1,30),int(d*SR)//30+1)[:len(u)];return nm(hp(nz(d),1800)*np.sin(np.pi*u)**1.2*lp(g,60))
def pencil(d):
    u=t_(d);return nm(bp(nz(d),2500,7500)*(.35+.65*np.abs(np.sin(2*np.pi*9*u)))*np.minimum(1,(d-u)*20)*np.minimum(1,u*40))
def glitch(d=.12):
    x=np.zeros(int(d*SR));n=int(.012*SR)
    for i in range(0,len(x)-n,n):x[i:i+n]=np.sign(np.sin(2*np.pi*R.choice([90,180,440,1300,2600])*np.arange(n)/SR))*R.choice([0,.5,1])
    return nm(lp(x,6000))
def step():
    t=t_(.16);return nm(lp(nz(.16),420)*np.exp(-t*38)+.35*bp(nz(.16),1500,4000)*np.exp(-t*60))
def sub(d=1.6):
    t=t_(d);return nm(np.sin(2*np.pi*np.cumsum(70*np.exp(-t*.9)+24)/SR)*np.exp(-t*2.0))
def shimmer(d=1.4):
    t=t_(d);return nm(sum(np.sin(2*np.pi*f*t+R.uniform(0,6))*np.exp(-t*(2.5+i*.6)) for i,f in enumerate((1318,1760,2637,3520,5274))))
def rev(x,d=.9,w=.25):
    t=t_(d);h=nz(d)*np.exp(-t*6);h/=np.sqrt((h**2).sum());return np.pad(x,(0,len(h)-1))+w*fftconvolve(x,h)
# cues ---------------------------------------------------------------
for q,p in((.42,-.5),(.62,.6),(.78,.5),(.98,0)):add(pop(420+300*q),q,.22,p);add(glitch(.07),q,.05,p)
add(glitch(.1),1.13,.10);add(riser(.9),.42,.16);add(rev(impact()),1.32,.42)
W=lambda k,g=.22,p=.7:add(whoosh(),B(k)-.17,g,-p,p)
W(4);W(6,.12,-.7);W(8,.24,-.7);add(glitch(),B(9),.11);add(pop(),5.33,.2,-.6);add(pop(620),5.45,.2,.6);add(glitch(.1),5.62,.11)
add(shimmer(),B(10),.05);W(12,.24,.2)
for k,d in((14,.75),(32,.6)):add(paper(),B(k)-.05,.26,.4,-.3);add(pencil(d),B(k)+.05,.13,-.4,.5)
add(tick(),B(14)+.8,.2,.4);add(rev(impact(.6)),B(15.5),.34);add(whoosh(),B(18)-.2,.18)
for i,k in enumerate((18,18.5,19,19.5)):add(shutter(),B(k),.34,[-.4,.5,0,.5][i]);add(paper(),B(k)+.02,.10,[-.4,.5,0,.5][i])
add(rev(whoosh(.5,False),.6),B(20)-.05,.20);add(sub(.8),B(20),.22);add(pop(300),12.86,.28);add(tick(),13.36-.02,.18)
for k in range(3):add(whoosh(.24),B(22)+k*.09-.06,.17,[-.8,0,.8][k])
add(glitch(),B(24),.10)
for i in range(6):add(pop(380+70*i),B(24.25+.25*i),.17,[-.7,.7,.6,-.7,-.3,.3][i])
add(glitch(.13),B(24.75),.09);add(glitch(.13),B(25.75),.09);add(whoosh(.45),B(26)-.25,.24);add(impact(.5),B(26),.26)
W(28);add(pencil(.3),17.15,.16,-.4);add(tick(),B(28)+.02,.14)
for q in(17.85,18.13):add(step(),q,.38,-.15)
W(31,.2,-.7);add(riser(1.25),B(34)-1.27,.34);add(sweep(.5,6000,300,np.linspace(0,1,24000)**3),B(34)-.5,.15)
# drop
add(rev(impact(1.2),1.2,.3),B(34),.62);add(sub(1.5),B(34),.34);add(rev(shimmer(),1),B(34),.05)
add(impact(.4),B(35),.28);W(35,.14);W(36,.22,-.7);W(37,.2);add(glitch(),B(38),.1)
for i in range(4):add(pop(420+80*i),B(38.5+.25*i),.17,[-.7,.7,-.6,.6][i])
add(glitch(.13),B(39),.1);add(glitch(.13),B(39.75),.1);W(40,.2,.1);add(whoosh(.4),B(42)-.3,.22);add(rev(glitch(.18),.7,.4),B(42),.13);add(impact(.5),B(42),.24)
W(44,.22,-.7);W(45,.2);add(paper(),B(46)-.04,.25);add(pencil(.55),B(46)+.02,.17,-.4,.4)
for q in(27.45,27.65,27.85):add(tick(),q,.24,.4)
add(rev(impact(.6)),B(47.7),.32);add(pencil(.28),B(49),.16,-.6)
for i,k in enumerate((50,50.5,51,51.5)):add(shutter(),B(k),.34,[-.4,.4,-.5,.3][i]);add(paper(),B(k)+.02,.1)
add(sub(.8),B(52),.26);add(rev(whoosh(.45,False),.6),B(52)-.05,.2);W(53,.2)
for k in range(3):add(whoosh(.24),B(54)+k*.09-.06,.17,[-.8,0,.8][k])
add(glitch(),B(56),.1)
for i in range(5):add(pop(380+70*i),B(56.25+.25*i),.17,[-.7,.7,.5,-.6,0][i])
add(glitch(.13),B(56.75),.09);add(glitch(.13),B(57.5),.09);W(58,.24,-.7);W(59,.2);add(impact(.5),B(60),.28);add(pop(260),B(60)+.03,.2);W(61,.08)
# breakdown
add(rev(sub(1.8),1.2,.3),B(62),.34)
for q in(36.72,37.02):add(rev(step(),.8,.35),q,.34)
add(riser(1.15),B(66)-1.17,.30);add(rev(impact(1.2),1.3,.35),B(66),.58);add(sub(1.4),B(66),.28);add(impact(.4),B(66)+.2,.26)
add(rev(impact(.8),1,.3),B(68),.44);add(rev(shimmer(1.6),1.2,.4),B(68),.09);add(whoosh(.35),B(68)-.25,.2)
bus=bus[:N]
raw=subprocess.run(['ffmpeg','-v','error','-i',S+'/ref/beckth.mp4','-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
m=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float);m=m[int(T0*SR):int(T0*SR)+N];m=np.pad(m,((0,N-len(m)),(0,0)))
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print('music rms',rms(m),'peak',np.abs(m).max(),'sfx rms',rms(bus),'peak',np.abs(bus).max())
env=lp(np.abs(bus).max(1),12).clip(0);duck=1-np.clip(env*1.1,0,.28)
SFX=.10  # sfx level: barely audible under the song
mix=m*1.3+bus*SFX;fo=np.ones(N);k=int(.55*SR);fo[-k:]=np.linspace(1,0,k)**1.3;fi=int(.02*SR);fo[:fi]=np.linspace(0,1,fi);mix*=fo[:,None]
wavfile.write(S+'/mix.wav',SR,mix.astype(np.float32));wavfile.write(S+'/sfx.wav',SR,(bus*SFX).astype(np.float32));print('mix peak',np.abs(mix).max())

w=int(.4*SR);q=lambda x,i:20*np.log10(np.sqrt((x[i:i+w]**2).mean())+1e-9)
d=np.array([q(bus*SFX,i)-q(m*1.3,i) for i in range(SR,N-SR,w//2)]);print('sfx vs music dB: median',np.median(d).round(1),'loudest',d.max().round(1),'at',round(1+d.argmax()*.2+T0,1))
