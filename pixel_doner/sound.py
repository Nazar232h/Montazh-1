"""Оригинальный чиптюн + эффекты, 20 с, 120 BPM = ровно 40 долей, хвосты заворачиваются в начало петли."""
import numpy as np
from scipy.io import wavfile
SR=48000;N=20*SR
def build(path):
    R=np.random.default_rng(4);mus=np.zeros((N,2));fx=np.zeros((N,2))
    def put(b,t,x,v,pan=0.):
        i=(int(round(t*SR))+np.arange(len(x)))%N;np.add.at(b[:,0],i,x*v*min(1,1-pan));np.add.at(b[:,1],i,x*v*min(1,1+pan))
    tt=lambda d:np.arange(int(d*SR))/SR
    def ph(f):return np.cumsum(f)/SR
    def pulse(f,d,duty=.5,k=5.,a=.003,vib=0):
        t=tt(d);p=ph(f*(1+vib*np.sin(2*np.pi*6*t)))if np.isscalar(f)else ph(f);x=np.where(p%1<duty,1.,-1.)-(2*duty-1);return x*np.minimum(1,t/a)*np.exp(-t*k)*np.minimum(1,(d-t)/.004)
    def tri(f,d,k=1.5):
        t=tt(d);p=ph(np.broadcast_to(np.asarray(f,float),t.shape))%1;x=np.round((4*np.abs(p-.5)-1)*7)/7;return x*np.minimum(1,t/.002)*np.exp(-t*k)*np.minimum(1,(d-t)/.006)
    def noise(d,rate,k):
        n=int(d*SR);h=max(1,int(SR/rate));x=np.repeat(np.sign(R.standard_normal(n//h+1)),h)[:n];return x*np.exp(-tt(d)*k)
    m=lambda n:440*2**((n-69)/12)
    # гармония: 10 тактов, дорийский минор от D
    ch=[(50,[62,65,69,74]),(50,[62,65,69,72]),(55,[62,67,71,74]),(48,[60,64,67,72]),(46,[58,62,65,70]),(53,[60,65,69,72]),(50,[62,65,69,74]),(48,[60,64,67,71]),(55,[62,67,71,74]),(57,[61,64,69,73])]
    mel=[[(0,74,.75),(1.5,77,.4),(2,76,.4),(2.5,74,.4),(3,69,.8)],[(0,72,.75),(1.5,74,.4),(2.5,69,.4),(3,65,.8)],[(0,71,.4),(.5,74,.4),(1,79,.9),(2.5,78,.4),(3,74,.8)],[(0,76,.9),(1.5,72,.4),(2,67,.9),(3.5,69,.4)],[(0,70,.75),(1,74,.4),(1.5,77,.4),(2,82,.9),(3,81,.8)],[(0,79,.4),(.5,77,.4),(1,72,.9),(2.5,69,.4),(3,72,.8)],[(0,74,.4),(.5,76,.4),(1,77,.9),(2,81,.9),(3,86,.8)],[(0,84,.75),(1.5,83,.4),(2,79,.4),(2.5,76,.4),(3,72,.8)],[(0,74,.4),(.5,79,.4),(1,83,.4),(1.5,86,.9),(3,83,.8)],[(0,81,.4),(.5,85,.4),(1,88,.9),(2,85,.4),(2.5,81,.4),(3,76,.4),(3.5,73,.4)]]
    B=.5
    for b,(root,c) in enumerate(ch):
        T=b*4*B;sub=2<=b<=2   # желудок слышен приглушённее
        for i in range(16):put(mus,T+i*B/4,pulse(m(c[[0,1,2,3,2,1,2,3][i%8]]+12*(i%16>11)),.12,.125 if b%2 else .25,16),.13,(-.35 if i%2 else .35))
        for i,o in enumerate((0,0,12,0,0,12,7,12)):put(mus,T+i*B/2,tri(m(root-12+o),.235,2.5),.42)
        for q,n,d in mel[b]:
            if b in(0,):continue
            put(mus,T+q*B,pulse(m(n),d*B*1.15,.5,3.2,vib=.006),.15);put(mus,T+q*B+.19,pulse(m(n),d*B,.25,5),.05,.6)
        for i in range(4):
            if i%2==0:put(mus,T+i*B,tri(150*np.exp(-tt(.16)*26)+42,.16,9),.62)
            else:put(mus,T+i*B,noise(.14,11000,26),.17)
            for h in(0,.5):put(mus,T+(i+h)*B,noise(.035,30000,90),.055,.2)
        if b==9:
            for i in range(4):put(mus,T+3*B+i*B/4,noise(.07,8000+i*1500,40),.12)
    E=lambda t,x,v,p=0.:put(fx,t,x,v,p)
    sw=lambda a,b,d,duty=.5,k=4:pulse(a*(b/a)**(tt(d)/d),d,duty,k)
    blip=lambda t,v=.13:[E(t+i*.045,pulse(m(84+[0,5,12][i]),.06,.25,20),v,.3) for i in range(3)]
    tick=lambda t,n:[E(t+i/45,pulse(1500+(i%3)*160,.012,.5,60),.05,-.3) for i in range(n)]
    f=lambda k:k/30
    # укус: движение -> хруст -> жевание
    E(f(0),noise(.3,2600,5)*np.linspace(.3,1,int(.3*SR)),.10)
    E(f(10),noise(.16,5200,22),.55);E(f(10)+.03,noise(.12,2300,26),.45);E(f(10),tri(210*np.exp(-tt(.2)*16)+50,.2,8),.75);E(f(11),noise(.3,14000,14),.2)
    for k in(18,24,29,35):E(f(k),noise(.07,3000,40),.24);E(f(k),tri(130.,.07,20),.3)
    E(f(36),sw(220,1500,.55,.25,1.5),.13);E(f(44),sw(1600,300,.4,.5,4),.12)
    # пищевод
    E(f(58),sw(330,90,.35,.5,3),.17)
    for i in range(6):E(f(62)+i*.33,tri(95+25*np.sin(2*np.pi*7*tt(.22)),.22,7),.5)
    tick(f(44)+.45,10);tick(f(135)+.3,13);tick(f(270)+.12,14);tick(f(330)+.12,13);tick(f(501),5)
    for t in(f(44)+.55,f(44)+1.0,f(135)+.75,f(135)+1.9,f(270)+.35,f(270)+.95,f(330)+.4,f(330)+1.85,f(438)+.2,f(438)+1.05,f(501)+.25):blip(t)
    # желудок: всплеск и бульканье
    E(f(128),noise(.25,1800,8),.18);E(f(135)+.6,noise(.45,6500,8),.38);E(f(135)+.6,sw(420,70,.3,.5,6),.2)
    for i in range(30):
        q=f(135)+.9+i*.115+R.random()*.05;a=R.uniform(170,420);E(q,sw(a,a*2.1,.07,.5,12),.085,R.uniform(-.6,.6))
    # привратник: порции
    for c in range(3):E(f(270)+c*.8+.1,sw(120,260,.34,.25,3),.16);E(f(270)+c*.8+.22,noise(.25,2200,10),.17)
    # всасывание
    E(f(323),noise(.23,2600,9),.18)
    for i in range(34):
        q=f(330)+.62+i*.085;E(q,pulse(m([74,77,81,84,86,89][int(R.integers(6))]),.05,.125,28),.06,R.uniform(-.7,.7))
    # энергия клеткам
    E(f(430),sw(200,900,.27,.25,2),.12)
    for i in range(18):E(f(438)+.35+i*.085,pulse(m(62+[0,3,7,10,12,15][i%6]+12*(i//6)),.08,.25,14),.075,(-1)**i*.4)
    for i in range(3):E(f(438)+i*.6+.1,tri(70*np.exp(-tt(.18)*6)+40,.18,9),.45)
    E(f(489),sw(1500,400,.4,.25,3),.12)
    # соус, язык, новый заход
    E(f(545),sw(500,1100,.16,.5,5),.14);E(f(553),pulse(m(91),.1,.25,14),.1)
    E(f(562),sw(260,1300,1.2,.25,.6)*np.linspace(.15,1,int(1.2*SR)),.085)
    E(f(560),noise(1.33,2600,.0)*np.linspace(0,.3,int(1.33*SR)),.10)
    env=np.convolve(np.abs(fx).max(1),np.ones(2400)/2400,'same');x=mus*(1-.4*np.clip(env/.12,0,1))[:,None]*.8+fx
    x-=x.mean(0);x=np.tanh(x*1.15);x*=.82/np.abs(x).max();wavfile.write(path,SR,(x*32767).astype('int16'))
if __name__=='__main__':build('doner_chip.wav')
