# synthesises the whole soundtrack -> argv[1] (wav)
import numpy as np,sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;N=SR*30;L=np.zeros((N,2));rng=np.random.default_rng(4)
T=lambda d:np.arange(int(d*SR))/SR
def put(x,t,g=1,p=0):
    i=int(t*SR);x=x[:max(0,N-i)];L[i:i+len(x),0]+=x*g*np.sqrt((1-p)/2)*1.41;L[i:i+len(x),1]+=x*g*np.sqrt((1+p)/2)*1.41
def filt(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def noise(d,lo,hi):return filt(rng.standard_normal(int(d*SR)),lo,hi)*3
def sweep(f0,f1,d,curve=1):
    u=np.linspace(0,1,int(d*SR))**curve;return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**u)/SR)
env=lambda d,a,k:np.minimum(T(d)/a,1)*np.exp(-T(d)*k)
hump=lambda d,s=2:np.sin(np.pi*np.linspace(0,1,int(d*SR)))**s
mid=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5):
    t=T(d);f=mid(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+4*k))/k for k in(1,2,3,4))*np.minimum(t/.003,1)
def bell(m,d=1.4):
    t=T(d);f=mid(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*3)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*10))
def string(m,d,a=.04):
    t=T(d);f=mid(m);x=sum(np.sign(np.sin(2*np.pi*f*q*t+q))*0+2*((f*q*t)%1)-1 for q in(.996,1,1.005));x=sosfilt(butter(2,min(2600,f*7),fs=SR,output='sos'),x)
    e=np.minimum(t/a,1)*np.minimum((d-t)/.05,1);return x*e*.33
def drum(f=70,d=.6):return sweep(f*2.4,f,d,.25)*env(d,.002,7)+noise(d,200,2500)*env(d,.001,45)*.3
def whoosh(d,lo=400,hi=3500):
    x=noise(d,lo,hi)*hump(d,3);return x*.5
def pop(f=500,d=.12):return sweep(f,f*2.4,d)*hump(d,1)
def click():return noise(.03,1500,7000)*env(.03,.0005,160)
def zing(d=.7):return sum(np.sin(2*np.pi*f*T(d))*np.exp(-T(d)*k) for f,k in((2100,7),(3170,9),(4730,12),(6300,16)))*.4+noise(d,3000,9000)*env(d,.001,18)*.5
def boom(d=1.6):return sweep(150,32,d,.3)*env(d,.003,3)+noise(d,40,900)*env(d,.003,6)*.6
# room tone, crickets
put(noise(30,60,400)*.012,0)
for a,b in((0,8),(25,28)):
    for t in np.arange(a+.2,b,.8):
        for k in range(3):put(np.sin(2*np.pi*4300*T(.04))*hump(.04),t+k*.06,.012,.6)
# 1 sneaky pizzicato
for i,m in enumerate([50,57,53,57,50,57,56,55]):put(pluck(m),i*.3,.2,-.2)
for i in range(7):put(pop(700+60*(i%2),.05),.25+i*.29,.07,-.4+.08*i)
put(click(),.96,.35);put(click(),1.06,.2);put(pop(900,.1),2.35,.2);put(pop(1200,.1),2.47,.2)
# 2 eyes
put(pop(300,.08),3.3,.1);put(sweep(260,1500,.22)*hump(.22,1),3.72,.25);put(bell(86),3.88,.14)
for m in(74,75):put(string(m,.95),3.9,.07)
# 3 cheeks + fling
put(sweep(140,330,.25)*hump(.25,1),5.33,.3);put(noise(.5,300,900)*hump(.5),5.35,.08)
for i in range(6):put(pluck(50+i,.3),5.7+i*.13,.16)
put(whoosh(.35),6.45,.6,-.3);put(whoosh(1.2,700,6000),6.7,.5,.3);put(sweep(700,1900,.9)*hump(.9,1),7.0,.09,.3)
# 4 cocoon
for i in range(9):put(whoosh(.16,800,4000),8+i*.11,.22,(-1)**i*.6)
for i in range(26):put(bell([74,78,81,86,90,93][i%6],1),8.75+i*.088,.05+.0015*i,np.sin(i)*.7)
for m in(50,57,62,66,69):x=string(m,2.35,1.8);put(x*np.linspace(.2,1,len(x)),8.75,.09)
for i,t in enumerate((10.35,10.55,10.75,10.9,11.0)):put(noise(.12,900,7000)*env(.12,.001,40),t,.4,(-1)**i*.3)
put(sweep(200,1600,.75)*np.linspace(0,1,int(.75*SR))**2,10.35,.1)
put(boom(),11.1,.75);put(noise(1.6,2000,11000)*env(1.6,.01,3),11.1,.22)
for i,m in enumerate((74,78,81,86,90)):put(bell(m,2),11.1+i*.03,.12)
# 5 moth
for m in(38,45):put(string(m,3.9,.5),12.05,.16)
put(whoosh(.7,80,900),12.6,1.0);put(boom(),12.95,.8);put(drum(55,1),12.95,.6)
for m in(50,53,56,62,65):put(string(m,2.9,.03),12.95,.1)
for i in range(3):put(whoosh(.6,90,700),13.6+i*.68,.6,(-1)**i*.3)
for m in(98,103):put(bell(m,1.2),13.72,.16)
put(sweep(900,2600,.3)*hump(.3,1),13.65,.08)
# 6-7 battle ostinato, D minor, 1/8 = .15s
b=.15;bass=[38,38,46,46,43,43,45,45];rif=[62,65,69,65,62,65,70,69]
t0=16.0
for i in range(int(6.1/b)):
    r=bass[(i//4)%8];put(string(r+(12 if i%4==2 else 0),b*.95,.006),t0+i*b,.17)
    put(string(rif[i%8]+(0 if i//16%2==0 else 3),b*.8,.006),t0+i*b,.08,.35)
    if i%8 in(0,3,6):put(drum(62),t0+i*b,.5)
    if i%4==2:put(noise(.14,1200,8000)*env(.14,.001,30),t0+i*b,.14)
    put(noise(.04,6000,14000)*env(.04,.001,90),t0+i*b,.07,-.3)
for i,h in enumerate((.75,1.45,2.15,2.75,3.3,4.25)):
    t=16+h;put(whoosh(.24,600,5000),t-.17,.7,-.3);put(sweep(1500,500,.55)*hump(.55),t-.6,.07,.5)
    put(zing(),t,.32,.1);put(drum(90,.35),t,.45);put(click(),t+.05,.4);put(sweep(700,2600,.4)*hump(.4),t+.03,.06,.5)
put(boom(1.2),20.25,.5)
put(sweep(160,620,.45)*hump(.45,1),21.35,.22);put(whoosh(.5,200,2500),21.8,1.0)
put(boom(1.8),22.25,.9);put(noise(.9,150,1800)*env(.9,.004,5),22.27,.5);put(noise(1.4,2500,9000)*hump(1.4),22.4,.07)
# larva falls
put(sweep(1700,420,.62)*hump(.62,.5),23.15,.14);put(pop(210,.14),23.77,.5);put(sweep(420,250,.12)*hump(.12,1),23.9,.2)
for i in range(6):put(bell(90+(i%3)*2,.4),23.95+i*.17,.05,(-1)**i*.5)
# 8 calm, then larvae
for i,m in enumerate([62,66,69,74]):put(pluck(m,.8),25.05+i*.16,.18)
put(click(),25.76,.4);put(click(),25.86,.25)
for k in range(12):put(click(),25.97+k*.1,.07,-.4)
for i,(d,m) in enumerate(((0,72),(.25,74),(.1,73),(.38,76),(.2,75))):put(pop(500+i*90,.1),26.12+d,.22,-.6+i*.2)
for i,m in enumerate([50,51,50,51,50,51,52,53]):put(pluck(m,.3),26.6+i*.17,.2)
# 9 horror sting
put(pop(300,.1),28.1,.1);put(boom(1.2),28.42,.55)
for m in(62,63,68,74,75,80,81):put(string(m,.93,.01)*(1+.35*np.sin(2*np.pi*13*T(.93))),28.42,.13)
L[int(29.35*SR):]*=np.exp(-np.arange(N-int(29.35*SR))/SR*30)[:,None]
put(pop(650,.09),29.62,.2)
# small room reverb
wet=np.zeros_like(L)
for d,g in((.031,.3),(.047,.25),(.071,.2),(.103,.15),(.149,.1),(.211,.07)):
    k=int(d*SR);wet[k:]+=L[:-k,::-1]*g
L=np.tanh((L+wet*.55)*1.15);L/=abs(L).max()/.9
wavfile.write(sys.argv[1],SR,(L*32767).astype(np.int16))
