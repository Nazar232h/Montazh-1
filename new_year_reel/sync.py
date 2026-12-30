import librosa,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
def feat(y):
    M=librosa.feature.melspectrogram(y=y,sr=22050,hop_length=256,n_mels=64,fmin=100)
    L=librosa.power_to_db(M);D=np.maximum(0,np.diff(L,axis=1));D-=D.mean(1,keepdims=True)
    return D/(D.std(1,keepdims=True)+1e-6)
def run(k):
    y,_=librosa.load(f'a{k}.wav',sr=22050);s,_=librosa.load('song.wav',sr=22050)
    A=feat(y);S=feat(s);out=[f"c{k} rms {np.sqrt((y**2).mean()):.4f}"]
    W=int(6*22050/256)
    for a in range(0,A.shape[1]-W+1,W//2):
        q=A[:,a:a+W];n=S.shape[1]+W
        c=sum(np.fft.irfft(np.fft.rfft(S[i],n)*np.conj(np.fft.rfft(q[i],n)),n) for i in range(64))[:S.shape[1]]/(W*64)
        j=c.argmax();out.append(f"  clip {a*256/22050:5.1f}s -> song {j*256/22050:6.2f}s off {(j-a)*256/22050:6.2f} peak {c[j]:.3f} z {(c[j]-c.mean())/c.std():.1f}")
    return "\n".join(out)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as e: print("\n".join(e.map(run,range(1,6))))
