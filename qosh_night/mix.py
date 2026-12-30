"""Сведение: песня из клипа + синтезированные эффекты -> wav. mix.py <клип.mp4> <выход.wav> [эффекты отдельно.wav]"""
import sys,os,subprocess,wave,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sfx import *
DUR=35.6;A0=4.9;BT=lambda k:14.57-A0+k*.48435;n=int(DUR*SR);END=BT(42);TI=END+1.58
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(A0),'-t',str(DUR),'-i',sys.argv[1],'-map','0:a:0','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float);m=np.r_[m,np.zeros((max(0,n-len(m)),2))][:n]
fx=np.zeros((n,2))
def put(x,t,g,at=0.):                                                   # at — какая точка звука попадает на t
    i=int((t-at)*SR);a=max(0,-i);x=x[a:];i=max(i,0);k=min(len(x),n-i)
    if k>0:fx[i:i+k]+=x[:k]*g
bo,hi,wh,st,za,rc=boom(),hit(),[whoosh(.7,.6),whoosh(.55,.5),whoosh(.9,.7)[:,::-1]],[strobe(1.),strobe(.8),strobe(1.25)],[zap(.32),zap(.22)],revc()
# пролог: удары из темноты
put(bo,.20,.62);put(za[0],.24,.30);put(st[0],.36,.3);put(za[1],.40,.26);put(hi,.68,.45);put(za[0],.76,.30);put(st[1],1.0,.3);put(st[2],1.12,.26);put(wh[1],1.32,.22,.28)
put(drone(8.6),1.25,.13);put(rc,5.12,.30,1.1);put(bo,5.12,.70);put(za[0],5.16,.30);put(st[0],5.32,.3);put(za[1],5.44,.26);put(st[2],5.6,.28);put(wh[0],5.84,.24,.42)
# смены планов и слова
for k,t in enumerate((7.52,9.20,11.24,12.10,13.28,15.36,17.20,19.20,21.72)):put(wh[k%3],t,.26,(.42,.27,.63)[k%3])
put(rc,BT(0),.26,1.1);put(bo,BT(0),.50)
for k,g in((4,.30),(6,.26),(8,.34),(12,.34),(16,.30),(20,.36),(24,.32)):put(hi,BT(k),g)
for t in(BT(0),BT(6),BT(16),BT(20)):put(st[1],t,.24)
c=clickd()
for t in(7.66,11.32,13.35,15.43,16.21,18.16,19.30,20.09,21.88):put(c,t,.10)
# нарастание и стробоскоп
put(riser(2.4),BT(27),.42,2.4);put(bo,BT(27),.72)
for k in range(27,36):
    put(st[k%3],BT(k),.26);put(st[(k+1)%3],BT(k+.5),.18)
    if k%4==0:put(za[0],BT(k),.28)
    if k%2:put(hi,BT(k),.24)
put(riser(2.8),END,.46,2.8)
for k in range(36,42):
    for j,q in enumerate((0,.24,.41,.58,.74)):put(st[(k+j)%3],BT(k+q),.24)
    put(za[1],BT(k)+.40,.30);put(hi,BT(k),.30)
# тишина, трубки, титул
put(bo,END,.55);put(drone(4.6),END+.4,.15)
for i,g in((1,.30),(3,.36),(5,.42)):put(za[i%2],END+.52+i*2/25,g)
put(rc,TI,.34,1.1);put(bo,TI,.85);put(hi,TI,.40)
# песня: после обрыва уходит под воду, на ударах чуть приседает
i=int(END*SR);lo=np.stack([bp(m[:,c],0,420) for c in(0,1)],1);t=np.arange(n)/SR;w=np.clip((t-END)/.05,0,1)[:,None];g=np.where(t<END,1,np.maximum(0,.55*(1-(t-END)/(DUR-END-.3))))[:,None]
d=np.ones(n)
for x,q in((.20,.3),(5.12,.3),(BT(0),.25),(BT(27),.35),(TI,.4)):u=t-x;d*=1-q*np.where(u>=0,np.exp(-np.maximum(u,0)*6),0)
m=m/np.sqrt((m[int(12*SR):int(28*SR)]**2).mean())*.155;mu=(m*(1-w)+lo/np.sqrt((lo**2).mean())*.10*w)*g*d[:,None];quiet=np.clip((9.6-t)/.3,0,1)[:,None];mu*=1+.5*quiet
fx*=.88;x=mu+fx;f=np.minimum(1,(DUR-t)/.9)[:,None];x=np.tanh(x*1.28)*f
def sv(p,x):
    with wave.open(p,'wb') as h:h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
sv(sys.argv[2],x)
if len(sys.argv)>3:sv(sys.argv[3],fx*f)
r=lambda a:[round(20*np.log10(np.sqrt((a[int(k*SR):int((k+1)*SR)]**2).mean())+1e-6)) for k in range(35)];print('песня',r(mu));print('эффекты',r(fx));print('пик',round(float(np.abs(x).max()),3))
