"""First sound up to 13 s, then the longer recording of the same track (sung ending), then its instrumental for the last beats."""
import soundfile as sf,numpy as np,sys
S=sys.argv[1]; a,sr=sf.read(f"{S}/work/song.wav"); b,_=sf.read(f"{S}/work/song5.wav"); v,_=sf.read(f"{S}/work/inst5.wav")
OFF,G=2210,1.037; N=int(20.1*sr); sh=lambda x:np.vstack([np.zeros((OFF,2)),x*G])[:N]   # longer take starts 2210 samples earlier
b,v=sh(b),sh(v); i=np.arange(N)/sr; w=lambda t,d:np.clip((i-t)/d,0,1)[:,None]
y=np.zeros((N,2)); y[:len(a)]=a[:N]; y=y*(1-w(13.0,.03))+b*w(13.0,.03); y=y*(1-w(18.40,.05))+v*w(18.40,.05)
e=int(19.63*sr); y[e:]*=np.exp(-np.arange(N-e)/(.1*sr))[:,None]; y[-441:]*=np.linspace(1,0,441)[:,None]
y*=.95/np.abs(y).max(); sf.write(f"{S}/work/mix.wav",y,sr); print("ok",N/sr)
