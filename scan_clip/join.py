"""Сводит звук большого ролика с эффектами партии: python3 join.py <рабочая папка> <микс full.py> <эффекты juzz.py .npy> <выход.wav>"""
import sys,numpy as np
from scipy.io import wavfile
D,a,b,o=sys.argv[1:];sr,x=wavfile.read(a);_,m=wavfile.read(D+'/full.wav');x=x/32768.;f=np.load(b);T0=.008+4*60/135*33;i=int(T0*sr);f=f[:len(x)-i]
x[i:i+len(f)]+=f;pk=np.abs(x).max();x=np.where(np.abs(x)>.8,np.sign(x)*(.8+.17*np.tanh((np.abs(x)-.8)/.17)),x);print('peak',pk,abs(x).max());wavfile.write(o,sr,(x*32767).astype(np.int16))
