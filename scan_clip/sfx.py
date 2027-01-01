"""python3 sfx.py <full.wav материала> <выход.wav> — синхронный звук материала + щелчки/шорох на склейках"""
import sys;sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from edit import CUTS,SHOTS,T0,DUR
sr,a=wavfile.read(sys.argv[1]);s=int(T0/24*sr);n=int(DUR/24*sr);x=a[s:s+n].astype(float)/32768;r=np.random.default_rng(3);bp=lambda l,h,y:sosfilt(butter(2,[l,h],'bandpass',fs=sr,output='sos'),y)
def put(y,t,g,p=0):
    i=max(0,int(t*sr));y=y[:n-i];x[i:i+len(y),0]+=y*g*(1-p);x[i:i+len(y),1]+=y*g*(1+p)
def click():t=np.arange(int(.07*sr))/sr;return bp(900,7000,r.normal(size=len(t)))*(np.exp(-t*110)+.6*np.exp(-np.abs(t-.035)*260))
def swish(d=.28):t=np.linspace(0,1,int(d*sr));return bp(1800,7500,r.normal(size=len(t)))*np.sin(np.pi*t)**2*(.55+.45*np.sin(2*np.pi*t*7)**2)
for c in CUTS:put(click(),c[1],.20);put(click(),c[2],.14);put(swish(.2),c[1]-.16,.05,.3)
for c in SHOTS[1:]:put(click(),c[1],.10)
for c in SHOTS:put(swish(.45),c[1]+.05,.045,-.3)
f=int(.35*sr);x[-f:]*=np.linspace(1,0,f)[:,None];k=int(.01*sr);x[:k]*=np.linspace(0,1,k)[:,None];p=np.abs(x).max();x*=min(1,.97/p);print('peak',p);wavfile.write(sys.argv[2],sr,(x*32767).astype(np.int16))
