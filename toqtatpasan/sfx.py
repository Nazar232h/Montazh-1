"""Синтез саунд-эффектов (без чужих сэмплов). Все функции отдают стерео 48 кГц float."""
import numpy as np
from scipy.signal import butter,sosfilt
SR=48000;R=np.random.default_rng(7)
tt=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi):
    k='band' if lo and hi else('high' if lo else 'low');return sosfilt(butter(2,[lo,hi] if k=='band' else(lo or hi),k,fs=SR,output='sos'),x)
def rev(x,d=1.6,mix=.35,seed=1):                                       # простой зал: свёртка с затухающим шумом
    r=np.random.default_rng(seed);n=int(d*SR);out=[]
    for c in(0,1):
        ir=bp(r.standard_normal(n)*np.exp(-np.arange(n)/SR*5/d),180,6500);ir/=np.sqrt((ir**2).sum());L=len(x)+n;w=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L);out.append(np.r_[x,np.zeros(n)]*(1-mix)+w*mix)
    return np.stack(out,1)
def norm(x,p=1.):return x/np.abs(x).max()*p
def boom(d=1.6):                                                        # кинематографический удар
    t=tt(d);f=34+95*np.exp(-t*16);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2);x=np.tanh(x*2.2)*.8;x+=bp(R.standard_normal(len(t)),900,5000)*np.exp(-t*45)*.35;return norm(rev(x,1.8,.28))
def hit(d=.45):                                                         # короткий сухой удар
    t=tt(d);x=np.sin(2*np.pi*np.cumsum(48+130*np.exp(-t*38))/SR)*np.exp(-t*11)+bp(R.standard_normal(len(t)),1500,8000)*np.exp(-t*70)*.5;return norm(rev(np.tanh(x*1.8),.7,.2))
def whoosh(d=.7,peak=.6):                                              # пролёт: шум с движущимся фильтром и панорамой
    t=tt(d);u=t/d;n=R.standard_normal(len(t));e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.6);a=bp(n,250,900)*(1-e)+bp(n,900,4200)*e;x=a*e;p=.15+.7*u;return norm(np.stack([x*np.sqrt(1-p),x*np.sqrt(p)],1))
def riser(d=2.):                                                        # нарастание, обрывается в тишину
    t=tt(d);u=t/d;n=R.standard_normal(len(t));x=bp(n,2500,9000)*u**3*.7+bp(n,500,2200)*u**2*.4+np.sin(2*np.pi*np.cumsum(110*2**(u*2))/SR)*u**2*.18;x*=1-.45*u*(np.sin(2*np.pi*np.cumsum(4+14*u)/SR)>0);x[-300:]*=np.linspace(1,0,300);return norm(rev(x,.4,.12)[:len(t)])
def strobe(k=1.):                                                       # щелчок стробоскопа
    t=tt(.09);x=bp(R.standard_normal(len(t)),2200*k,11000)*np.exp(-t*90)+np.sin(2*np.pi*1900*k*t)*np.exp(-t*140)*.4;return norm(rev(x,.25,.18,3))
def zap(d=.32):                                                         # электрический треск
    t=tt(d);g=np.repeat(R.random(int(d*240)+2)**3,SR//240)[:len(t)];x=(np.sign(np.sin(2*np.pi*100*t))*.35+bp(R.standard_normal(len(t)),1200,9000))*g*np.exp(-t*7);return norm(rev(x,.5,.2,4))
def revc(d=1.1):                                                        # обратная тарелка
    t=tt(d);x=bp(R.standard_normal(len(t)),3000,12000)*np.exp(-(d-t)*5.5);x[-200:]*=np.linspace(1,0,200);return norm(np.stack([x,np.roll(x,190)],1))
def drone(d):                                                           # низкий гул тёмных сцен
    t=tt(d);x=sum(np.sin(2*np.pi*f*t+p)*a for f,a,p in((41.2,.6,0),(41.6,.5,1),(82.4,.2,2),(123.7,.08,.5)))+bp(R.standard_normal(len(t)),60,240)*.25;x*=.75+.25*np.sin(2*np.pi*.23*t);e=np.minimum(1,np.minimum(t/.5,(d-t)/.5));return norm(np.stack([x*e,np.roll(x,400)*e],1))
def clickd():                                                           # лёгкий «тик» под слово
    t=tt(.05);x=bp(R.standard_normal(len(t)),3500,9000)*np.exp(-t*130);return norm(np.stack([x,x],1))
