import sys,numpy as np,wave
from scipy.signal import butter,sosfilt
w=wave.open(sys.argv[1]);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768
x=sosfilt(butter(4,150,'low',fs=sr,output='sos'),x);n=sr//30;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);e=np.clip(e/np.percentile(e,97),0,1)**1.5
for i in range(1,len(e)): e[i]=max(e[i],e[i-1]*.8)
open('env.js','w').write('const ENV='+str([round(float(v),2) for v in e])+';\n')
