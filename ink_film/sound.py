"""Звук к фильму: ветер, шаги, фонарь, угли и тихое войлочное пианино (мелодия своя). 40 с, 48 кГц."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;N=40*SR;R=np.random.default_rng(3);T=np.arange(N)/SR
F=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
out=np.zeros((N,2));wet=np.zeros((N,2))
def put(t,x,v,pan=0,w=.3):
    i=int(t*SR);x=x[:max(0,N-i)];
    for c,k in((0,1-pan),(1,1+pan)):out[i:i+len(x),c]+=x*v*k;wet[i:i+len(x),c]+=x*v*k*w
tt=lambda d:np.arange(int(d*SR))/SR
gate=lambda a,b,f=.8:np.clip((T-a)/f,0,1)*np.clip((b-T)/f,0,1)
# ветер: два канала, порывы; стихает, когда зажигается свет
for c in(0,1):
    n=R.standard_normal(N);g=.55+.3*np.sin(T*.9+c)+.15*np.sin(T*2.3+c*2);lv=np.interp(T,[0,1.5,11,17,21,33,38,40],[0,1,1,.75,.4,.35,.45,0])
    out[:,c]+=(F(n,120,420)*1.0+F(n,500,900)*.35*g)*g*lv*.20
# шаги
def step(t,v,f=1.,pan=0):
    d=tt(.2);x=F(R.standard_normal(len(d)),300*f,2200*f)*np.exp(-d*30)*1.3+np.sin(2*np.pi*70*f*d)*np.exp(-d*32)*.8;put(t,x,v*R.uniform(.8,1.1),pan,.15)
def walk(a,b,w,v,f=1.,pan=0):
    n=0
    while(np.pi/2+n*np.pi)/w<b-a:step(a+(np.pi/2+n*np.pi)/w,v,f,pan);n+=1
walk(0,7,2.7,.34);walk(12.8,14.9,8.8,.09,2.2,.4);walk(17,19.4,5.4,.16,1.6,.35)
walk(33,39.4,2.3,.17);walk(33,39.4,4.2,.09,1.6,.2);walk(33,39.4,6.8,.05,2.2,-.3)
# выдох путника, вздох пса
for t,v,p in((8.6,.10,0),(28.9,.13,.25)):d=tt(1.3);put(t,F(R.standard_normal(len(d)),350,1500)*np.sin(np.pi*d/1.3)**2,v,p)
# фонарь: скрип и звон
for t in(17.5,18.6,19.5):
    d=tt(.5);put(t,(np.sin(2*np.pi*2350*d)+.5*np.sin(2*np.pi*3790*d))*np.exp(-d*14),.022,.4,.6)
# угли / огонёк
for i in range(170):
    t=R.uniform(19.5,39.3);d=tt(.02);put(t,F(R.standard_normal(len(d)),1800,8000)*np.exp(-d*R.uniform(200,500)),R.uniform(.05,.22)*(1 if t<33 else .5),R.uniform(-.4,.4),.1)
# пианино под сурдинку
m=lambda n:440*2**((n-69)/12)
def pn(t,n,v=.12,d=4.5):
    q=tt(d);f=m(n);x=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*q+k)*a*np.exp(-q*(.75+.55*k)*(f/260)**.4) for k,a in((1,1),(2,.42),(3,.16),(4,.07),(5,.03)))
    x*=np.minimum(1,q/.012)*np.minimum(1,(d-q)/.3);x[:900]+=F(R.standard_normal(900),200,900)*np.linspace(1,0,900)*.05;put(t,x,v,(n-62)/60,.75)
# ля минор -> фа -> до: сначала редкие ноты, потом теплее
for t,n in((2.2,57),(3.4,64),(4.9,60),(7.4,53),(8.4,60),(9.7,57),(11.9,52),(13.1,59),(14.6,64),(16.2,62)):pn(t,n,.10)
B=1.0
bars=[(17.4,[48,55],[(0,64),(1.5,67),(2.5,71)]),(21,[53,60],[(0,69),(1,72),(2.3,67)]),(24.9,[45,52],[(0,64),(1.2,72),(2.2,71)]),(28.7,[53,57],[(0,69),(1,67),(1.9,64),(2.8,65)]),(32.6,[48,55],[(0,67),(1,72),(2,76)]),(35.9,[43,50],[(0,74),(1.1,71)]),(38.0,[48,52],[(0,72)])]
for t,l,ml in bars:
    for i,n in enumerate(l):pn(t+i*.45,n,.12,6)
    for a,n in ml:pn(t+a*B+.02,n,.10,5)
d=tt(2.2);ir=np.stack([R.standard_normal(len(d))*np.exp(-d*3.2) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
for c in(0,1):out[:,c]+=F(fftconvolve(wet[:,c],ir[:,c])[:N],150,4500)*.8
out*=(np.clip(T/.4,0,1)*np.clip((40-T)/1.1,0,1))[:,None];out=np.tanh(out*2.2);out*=.8/np.abs(out).max();wavfile.write('sound.wav',SR,(out*32767).astype('int16'))
