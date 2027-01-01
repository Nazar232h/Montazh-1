"""sound.py <твоё видео> <второй ролик> <выход.wav>: голоса + эффекты под кадр + тихое пианино (мелодия своя)."""
import sys,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=57.2;N=int(D*SR);O=5.0;R=np.random.default_rng(5)
def load(f,af):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
ln=lambda i:f'loudnorm=I={i}:TP=-2:LRA=9'
me=load(sys.argv[1],'atrim=0.4:4.85,asetpts=PTS-STARTPTS,highpass=f=80,afftdn=nr=8,'+ln(-15));tt=load(sys.argv[2],'highpass=f=60,'+ln(-15))
F=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
v=np.zeros((N,2));out=np.zeros((N,2));wet=np.zeros((N,2))
def ends(x,a,b):x=x.copy();i,j=int(a*SR),int(b*SR);x[:i]*=np.linspace(0,1,i)[:,None];x[-j:]*=np.linspace(1,0,j)[:,None];return x
me=ends(me,.02,.35);tt=ends(tt,.005,.25);v[:len(me)]+=me;i=int(O*SR);n=min(len(tt),N-i);v[i:i+n]+=tt[:n]
def put(t,x,g,pan=0,w=.3):
    i=int(t*SR);x=x[:max(0,N-i)]
    for c,k in((0,1-pan),(1,1+pan)):out[i:i+len(x),c]+=x*g*k;wet[i:i+len(x),c]+=x*g*k*w
T=lambda d:np.arange(int(d*SR))/SR
no=lambda d:R.standard_normal(int(d*SR))
def sw(t,d,g,lo=300,hi=3000,p=.6,pan=0):q=T(d)/d;e=np.where(q<p,(q/p)**2,((1-q)/(1-p))**1.5);put(t,F(no(d),lo,hi)*e,g,pan)
def thud(t,g,f=60,d=.35):q=T(d);put(t,np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*30))/6))*np.exp(-q*14)+F(no(d),150,900)*np.exp(-q*40)*.5,g,0,.2)
def clk(t,g,f=2200,pan=0):q=T(.05);put(t,np.sin(2*np.pi*f*q)*np.exp(-q*110)+F(no(.05),1500,7000)*np.exp(-q*180)*.6,g,pan,.15)
m=lambda n:440*2**((n-69)/12)
def bell(t,n,g,d=2.2,pan=0):q=T(d);f=m(n);put(t,sum(np.sin(2*np.pi*f*k*q)*a*np.exp(-q*s) for k,a,s in((1,1,2.2),(2.76,.35,5),(5.4,.12,9)))*np.minimum(1,q/.004),g,pan,.9)
def pn(t,n,g,d=4.2):
    q=T(d);f=m(n);x=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*q+k)*a*np.exp(-q*(.75+.5*k)*(f/260)**.4) for k,a in((1,1),(2,.42),(3,.16),(4,.07)))
    put(t,x*np.minimum(1,q/.014)*np.minimum(1,(d-q)/.4),g,(n-62)/60,.8)
u=lambda x:O+x
# переход: влетаем в микрофон
sw(3.85,1.0,.30,200,2600,.8);q=T(.9);put(3.9,np.sin(2*np.pi*(70*q+120*q**3))*(q/.9)**2,.14);thud(4.72,.42,48,.6)
for k in range(34):clk(4.5+k*.011+R.uniform(0,.008),.02+.02*R.random(),R.uniform(900,4200),R.uniform(-.5,.5))
# смены кадров
for t in(4.95,6.78,9.46,11.93,13.3,16.1,19.15,25.25,26.42,32.8,38.66,43.0,48.35):sw(u(t)-.14,.3,.055,700,5200)
thud(u(5.78),.26,90,.2)
for k in range(10):clk(u(5.78)+R.uniform(0,.5),.035,R.uniform(3000,7000))
for t in(8.28,8.5):sw(u(t),.2,.16,900,4200,.4)
thud(u(8.9),.25,75);[clk(u(8.9)+R.uniform(0,.35),.05,R.uniform(1500,5000),R.uniform(-.5,.5)) for _ in range(14)]
for k in range(22):sw(u(9.5)+k*.105,.09,.04,1500,7000,.3,R.uniform(-.7,.7))
for k in range(11):bell(u(10.45)+k*.13,72+[0,2,4,7,9][k%5]+12*(k//5),.014,.5)
sw(u(13.55),1.3,.10,500,2500,.75,.3);thud(u(14.95),.24,85,.25);sw(u(15.0),.8,.05,300,1200,.2,.3)
d=3.1;q=T(d);put(u(16.1),F(no(d),900,7500)*np.minimum(1,q/.2)*np.minimum(1,(d-q)/.3),.022,-.2,.1);put(u(16.1),F(no(d),900,7500)*np.minimum(1,q/.2)*np.minimum(1,(d-q)/.3),.022,.2,.1)
clk(u(17.25),.10);clk(u(21.95),.10);clk(u(24.0),.10)
d=2.5;q=T(d);put(u(21.95),F(no(d),500,2200)*(.7+.3*np.sin(q*9))*np.minimum(1,q/.3)*np.clip((2.1-q)/.2,0,1),.035,0,.5)
for k in range(7):thud(u(25.3)+k*.233,.07,110,.1)
# рука достаёт звезду
sw(u(27.2),1.5,.09,400,3500,.93)
for k,n in enumerate((76,79,83,88,91)):bell(u(28.62)+k*.07,n,.060-.006*k,3.2,(-.4,.4)[k%2])
thud(u(28.62),.16,46,.7)
# ступени: каждая зажигает свою звезду
for k,n in enumerate((69,72,74,76,79,84)):bell(u(35.6)+.4*(k+1)-.05,n,.045,2.0,-.3+.12*k)
q=T(1.3);put(u(41.4),np.sin(2*np.pi*(95*q-18*q*q))*np.sin(np.pi*q/1.3),.06)
thud(u(43.05),.20,80,.2);clk(u(43.05),.16,1400)
for k in range(1,4):
    for p in(0,.13):thud(u(44.95+k*.27+p),.09,95,.12);clk(u(44.95+k*.27+p),.06,1600,-.4 if p==0 else .4)
# аплодисменты
for k in range(520):
    t=48.5+R.beta(1.3,1.6)*3.9;q=T(.03);put(u(t),F(no(.03),900,4200)*np.exp(-q*150),R.uniform(.02,.06),R.uniform(-.8,.8),.5)
for k,n in enumerate((72,76,79,84)):bell(u(48.4)+k*.06,n,.035,2.5)
# пианино под сурдинку: Am F C G, с 25-й секунды теплее
B=3.2;ch=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)];mel=[(76,72),(77,72),(79,76),(74,71)]
t=5.2;b=0
while t<D-2.5:
    c=ch[b%4];w=sm=np.clip((t-18)/16,0,1);g=.030+.034*w
    for k,nn in enumerate(c):pn(t+k*.4*(1 if k else 0),nn,g*(1.1 if k==0 else .8))
    if t>22:
        pn(t+1.6,c[2]+(12 if t>37 else 0),g*.6);pn(t+2.0,c[3],g*.6)
    if t>29:pn(t,mel[b%4][0],g*.8);pn(t+1.6,mel[b%4][1],g*.7)
    t+=B;b+=1
for k,nn in enumerate((48,55,60,64,67,72)):pn(D-3.0+k*.09,nn,.05,2.9)
# комната
q=T(2.2);
for c in(0,1):ir=R.standard_normal(len(q))*np.exp(-q*3.2);ir=F(ir,180,5200);ir/=np.sqrt((ir**2).sum());out[:,c]+=fftconvolve(wet[:,c],ir)[:N]*.55
# музыка уступает голосу
e=np.sqrt(sosfilt(butter(1,5,fs=SR,output='sos'),(v**2).mean(1)).clip(0));duck=1-.38*np.clip(e/.08,0,1)
y=v+out*duck[:,None];y[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None];y=np.where(abs(y)>.8,np.sign(y)*(.8+.19*np.tanh((abs(y)-.8)/.19)),y)
wavfile.write(sys.argv[3],SR,(y*32767).astype(np.int16));db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print('voice',db(v),'bed',db(out*duck[:,None]),'peak',abs(y).max())
