import librosa,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
SR=44100;T=21.0;L=int(T*SR);song,_=librosa.load('song.wav',sr=SR,mono=False,duration=T);song=song[:,:L]
song=song*(.80/np.abs(song).max());bus=np.zeros((2,L));C={}
def load(f):
    if f not in C:C[f]=librosa.load(f'sfx/{f}.mp3',sr=SR)[0]
    return C[f]
def clip(f,a,b):
    y=load(f)[int(a*SR):int(b*SR)].copy();n=int(.006*SR);y[:n]*=np.linspace(0,1,n);m=min(int(.05*SR),len(y)//3);y[-m:]*=np.linspace(1,0,m);return y/np.abs(y).max()
def pop(f0=420,d=.03): # dry tick instead of cartoon pop
    n=int(d*SR);x=np.random.default_rng(int(f0)).normal(size=n);return sosfilt(butter(2,[1800,6500],'band',fs=SR,output='sos'),x)*np.exp(-np.arange(n)/SR*160)*.5
def whoosh(d=.45,lo=300,hi=4500,pk=.6):
    n=int(d*SR);x=np.random.default_rng(int(d*1e3+lo)).normal(size=n);o=np.zeros(n);B=24;e=np.linspace(0,1,n)
    for q in range(B):
        fc=lo*(hi/lo)**(q/B);s=sosfilt(butter(2,[fc*.8,min(fc*1.25,20000)],'band',fs=SR,output='sos'),x);o+=s*np.exp(-((e*B/pk*.8-q)/3.)**2)
    o*=np.where(e<pk,(e/pk)**2,((1-e)/(1-pk))**1.5);return o/np.abs(o).max()
def thump():
    t=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(52*t+22*(1-np.exp(-t*28))/28*3))*np.exp(-t*11)
def drip(d=1.3):
    return whoosh(d,90,1400,.35)
def _old(d=1.3):
    o=np.zeros(int(d*SR));r=np.random.default_rng(3)
    for q in range(20): b=pop(r.uniform(160,480),r.uniform(.06,.13));p=int(r.uniform(0,d-.15)*SR);o[p:p+len(b)]+=b*r.uniform(.3,.9)
    return o/np.abs(o).max()
def rev(y):return y[::-1]
def add(t,y,g,pan=0):
    p=int(t*SR);
    if p<0:y=y[-p:];p=0
    y=y[:L-p];bus[0,p:p+len(y)]+=y*g*min(1,1-pan);bus[1,p:p+len(y)]+=y*g*min(1,1+pan)
sh=clip('shutter',.40,.76)
def air(d=.5): return whoosh(d,120,1500,.6)
def low(): 
    y=thump();return np.convolve(y,np.ones(40)/40,'same')
for t in (0,2.09,4.88,8.57,13.24,14.28,17.34,18.72): add(t,low(),.9)
for t in (.72,3.02,7.6,10.42,11.8,13.47,15.9,18.02): add(t,low(),.5)
for t in (1.35,3.92,9.5,11.33,12.26,15.02,19.4): add(t-.32,air(.4),.45,.2 if int(t)%2 else -.2)
add(4.35,air(.6),.6);add(6.8,clip('tear',4.15,4.42),.5);add(14.2,air(1.2),.5)
for q in range(4): add(16.86+q*.085,sh,.45,(-.3,.3,.3,-.3)[q])
add(19.9,air(.95),.55)
# medium: loudest SFX moments sit ~1/8 (-18 dB) under the song
def r95(x): 
    m=x.mean(0);h=2205;e=np.sqrt((m[:len(m)//h*h].reshape(-1,h)**2).mean(1));return np.percentile(e[e>1e-4],90)
g=.12*r95(song)/r95(bus);pk=np.abs(song).max()*.5/ (np.abs(bus).max()*g);bus*=g
bus=np.tanh(bus/(.10))*.10  # soft cap: peaks never exceed about an eighth of the song's 0.80
out=song+bus;f=int(.45*SR);out[:,-f:]*=np.linspace(1,0,f)**1.3;k=min(1,.96/np.abs(out).max());out*=k
print('song r90 %.3f sfx r90 %.3f ratio %.2f | peaks song %.2f sfx %.2f mix %.2f'%(r95(song),r95(bus),r95(bus)/r95(song),np.abs(song).max(),np.abs(bus).max(),np.abs(out).max()))
sf.write('mix.wav',out.T,SR);sf.write('sfxbus.wav',bus.T,SR)
