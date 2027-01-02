"""15 s sound + seamless instrumental outro (8-beat loop = 203540 samples), final hit and fade."""
import soundfile as sf,numpy as np,sys
S=sys.argv[1]; x,sr=sf.read(f"{S}/work/song.wav"); v,_=sf.read(f"{S}/work/inst.wav"); P=203540; N=int(20.9*sr)
y=np.zeros((N,2)); y[:len(x)]=x; c=int(14.84*sr); k=int(.05*sr)
i=np.arange(c,N); j=i.copy()
while (j>=c).any(): j=np.where(j>=c,j-P,j)
g=np.sqrt((x[:c]**2).mean()/(v[:c]**2).mean()); o=v[j]*min(g,1.25)
w=np.clip((i-c)/k,0,1)[:,None]; y[c:]=y[c:]*(1-w)+o*w
e=int(20.37*sr); y[e:]*=np.exp(-np.arange(N-e)/(.12*sr))[:,None]; y[-441:]*=np.linspace(1,0,441)[:,None]
p=np.abs(y).max(); y*=.95/p; sf.write(f"{S}/work/mix.wav",y,sr); print("peak",p,"gain",g)
