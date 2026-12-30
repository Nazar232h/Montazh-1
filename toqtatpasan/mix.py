"""Сведение: песня из клипа + синтезированные эффекты -> wav. mix.py <клип1.mp4> <выход.wav>"""
import sys,os,subprocess,wave,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sfx import *
DUR=27.6;B=lambda k:5.69+k*.5875;n=int(DUR*SR)
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-t',str(DUR),'-map','0:a:0','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)[:n]
fx=np.zeros((n,2))
def put(x,t,g,at=0.):
    i=int((t-at)*SR);a=max(0,-i);x=x[a:];i=max(i,0);k=min(len(x),n-i)
    if k>0:fx[i:i+k]+=x[:k]*g
def shutter():                                                          # затвор фотоаппарата: два щелчка
    a=strobe(.9);b=strobe(.7);o=np.zeros((len(a)+int(.07*SR),2));o[:len(a)]+=a;o[int(.07*SR):]+=b[:len(a)]*.7;return norm(o)
bo,hi,rc,sh=boom(),hit(),revc(),shutter();wh=[whoosh(.7,.6),whoosh(.5,.5),whoosh(.8,.7)[:,::-1]]
def slat(t,g=.22):                                                      # полосы: дробь коротких щелчков + свист
    put(wh[1],t,g,.22)
    for j in range(5):put(strobe(1.1+.1*j),t+j*.045,g*.62)
put(drone(5.2),0,.10);put(sh,.12,.26);slat(1.62);put(wh[0],3.37,.30,.40);put(rc,4.6,.20,1.1);put(sh,4.6,.24)
put(riser(1.0),B(0),.34,1.);put(bo,B(0),.62);put(hi,B(0),.3)
for k in(2,10,14,20,24):slat(B(k))
for k in(6,28):put(wh[0],B(k)+.02,.30,.40);put(hi,B(k)+.3,.16)
for k in(4,8,12,18,22,26,30):put(sh,B(k),.22);put(hi,B(k),.20);put(wh[2],B(k),.12,.55)
for j in range(4):put(sh,B(16+j*.5),.36)
put(riser(1.6),B(32),.36,1.6);put(rc,B(32),.24,1.1);put(bo,B(32),.70);put(hi,B(32),.32);slat(B(32),.16);put(drone(3.),B(32)+.1,.10)
c=clickd();t=np.arange(n)/SR;d=np.ones(n)
for x,q in((B(0),.30),(B(32),.35)):u=t-x;d*=1-q*np.where(u>=0,np.exp(-np.maximum(u,0)*6),0)
m=m/np.sqrt((m[6*SR:24*SR]**2).mean())*.17;mu=m*d[:,None];f=np.minimum(1,(DUR-t)/1.0)[:,None];x=np.tanh((mu+fx*.8)*1.25)*f
with wave.open(sys.argv[2],'wb') as h:h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
r=lambda a:[round(20*np.log10(np.sqrt((a[int(k*SR):int((k+1)*SR)]**2).mean())+1e-6)) for k in range(27)];print('песня',r(mu));print('эффекты',r(fx*.8));print('пик',round(float(np.abs(x).max()),3))
