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
for q,t in enumerate((0,.23,.46)): add(t,clip('page2',.19,.55) if q%2 else sh,.55,(-.3,.3)[q%2])
add(.62,whoosh(.45),.5);add(.74,clip('pencil2',2.56,4.0)[:int(1.1*SR)],.6,-.2);add(1.05,clip('felt',.2,1.0),.4,.3)
for q in range(5): add(2.12+q*.05,pop(330+q*70),.55,-.4+q*.2)
for q in range(4): add(2.35+q*.09,pop(700+q*90,.06),.28,.4)
add(3.0,clip('tear',1.15,1.45),.8,-.2);add(3.12,clip('tear',2.70,2.96),.7,.3);add(3.9,clip('pencil',.12,.64),.5,.2);add(4.45,clip('ball',.2,.7),.35)
add(4.55,whoosh(.55,200,3000,.7),.65);add(4.88,thump(),.8);add(5.3,whoosh(.7,150,1800),.35,-.4);add(5.85,whoosh(.7,150,2200),.35,.4);add(6.2,whoosh(.4),.5)
add(6.5,clip('pencil2',2.6,3.0),.45,-.3);add(6.88,clip('tear',4.15,4.42),.95);add(7.02,clip('tear',5.77,6.0),.7,.2)
for b in (6.71,7.17,7.64,8.08): add(b,thump(),.42)
for q in range(9): add(7.62+q*.04,pop(300+q*45),.42,-.5+q*.12)
add(8.4,whoosh(.35),.5);add(8.57,clip('page1',.03,.6),.6)
for q,t in enumerate((8.95,9.1,9.2,9.3)): add(t,pop(420+q*80),.38,(-.3,.3,.4,.4)[q])
add(9.03,clip('tape',.5,.66),.55,.4);add(9.26,clip('tape',.84,.98),.55,-.4);add(9.5,pop(260,.12),.6,-.2);add(9.62,clip('pencil',.12,.5),.35,.3);add(10.15,whoosh(.4),.45)
add(10.4,clip('tape3',.07,1.4),.45);add(10.45,clip('chalk',9.1,9.95),.4,-.3)
for q in range(5): add(11.8+q*.04,pop(360+q*60),.45,.3)
add(12.1,whoosh(.4,300,6000),.5);add(12.26,pop(180,.16),.7);add(12.35,clip('tape',.06,.22),.45,-.4);add(12.5,clip('tape',1.1,1.3),.4,.1);add(12.4,clip('felt',.3,.9),.35,.3)
add(12.85,rev(whoosh(.42,300,7000,.35)),.55);
for t in (13.24,13.47,13.70,13.94): add(t,sh,.5)
add(14.05,whoosh(.35),.45);add(14.28,drip(1.4),.6);add(14.3,whoosh(1.0,120,900,.4),.4)
for q in range(4): add(16.86+q*.075,sh,.5,(-.3,.3,-.3,.3)[q])
add(.23,thump(),.6);add(.46,thump(),.6);add(13.46,thump(),.8);add(13.24,thump(),.8)
for x in (2.09,7.62,8.62,10.42,10.9,11.8,12.3,14.28,14.42,15.92,17.4,18.78): add(x,thump(),.7);add(x-.06,whoosh(.3,250,5000,.3),.35)
add(15.85,clip('scissors',.54,1.25),.5);add(16.39,clip('marker',4.1,4.33),.6,.2);add(16.52,clip('marker',4.92,5.14),.6,.2);add(16.0,clip('pencil2',4.56,5.2),.4,-.3);add(16.6,clip('pencil',.12,.4),.35,.2)
add(17.34,clip('tear',7.30,7.55),.8,-.3);add(17.48,clip('tear',10.85,11.1),.9,.3);add(17.79,clip('tape',1.46,1.62),.55,.4)
for q in range(6): add(17.42+q*.05,pop(340+q*60),.42,-.4+q*.15)
add(18.70,clip('felt',.13,.75),.6);add(18.6,whoosh(.35),.4)
for q in range(8): add(18.82+q*.05,pop(320+q*50),.4,-.5+q*.13)
for q,t in enumerate((18.95,19.16,19.4,19.64)): add(t,sh,.5,(-.4,.4,.4,-.4)[q])
add(19.95,whoosh(.9,150,3500,.55),.6);add(20.1,clip('slide',4.78,5.33),.3)
# medium: loudest SFX moments sit ~quarter (-12 dB) under the song
def r95(x): 
    m=x.mean(0);h=2205;e=np.sqrt((m[:len(m)//h*h].reshape(-1,h)**2).mean(1));return np.percentile(e[e>1e-4],90)
g=.25*r95(song)/r95(bus);pk=np.abs(song).max()*.5/ (np.abs(bus).max()*g);bus*=g
bus=np.tanh(bus/(.21))*.21  # soft cap: peaks never exceed about a quarter of the song's 0.80
out=song+bus;f=int(.45*SR);out[:,-f:]*=np.linspace(1,0,f)**1.3;k=min(1,.96/np.abs(out).max());out*=k
print('song r90 %.3f sfx r90 %.3f ratio %.2f | peaks song %.2f sfx %.2f mix %.2f'%(r95(song),r95(bus),r95(bus)/r95(song),np.abs(song).max(),np.abs(bus).max(),np.abs(out).max()))
sf.write('mix.wav',out.T,SR);sf.write('sfxbus.wav',bus.T,SR)
