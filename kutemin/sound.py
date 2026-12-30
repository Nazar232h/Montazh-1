"""python3 sound.py <исходный клип> <out.wav>: интро + припев x2 (петля 32 доли) + интро как хвост."""
import sys,subprocess,numpy as np,wave
SR=44100;L=14.7692;X=3.02;END=X+L
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
y=np.frombuffer(raw,'<f4').reshape(-1,2)
n=lambda t:int(round(t*SR))
out=np.zeros((n(END+L+3.05),2),'f4')
def put(a,b,at,fi,fo):
    s=y[n(a):n(b)].copy()
    if fi:s[:n(fi)]*=np.sqrt(np.linspace(0,1,n(fi)))[:,None]
    if fo:s[-n(fo):]*=np.sqrt(np.linspace(1,0,n(fo)))[:,None]
    i=n(at);s=s[:len(out)-i];out[i:i+len(s)]+=s
put(0,END+.03,0,0,.06)
put(X-.03,END+.03,END-.03,.06,.06)
put(0.05,3.05,END+L,.05,.7)
# хвост последнего «бер»: затухающее эхо, чтобы петля и финал не обрывались
tail=y[n(END-.35):n(END)].copy()*np.hanning(n(END)-n(END-.35))[:,None]
for k in range(1,5):
    i=n(END+L-.35+.4615*k);s=tail[:len(out)-i]*(.45**k);out[i:i+len(s)]+=s
out/=max(1,abs(out).max()/.97)
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes());print(len(out)/SR)
