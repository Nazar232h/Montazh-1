#!/bin/bash
# needs work/graded.mp4, work/matte.mp4, work/face.npy, and SRC=<original clip>
set -e; cd "$(dirname "$0")"; : "${SRC:?set SRC}"
N=$(python3 render.py --total); rm -f work/list.txt
P=()
for i in 0 1 2 3; do python3 render.py work/p$i.mp4 $((N*i/4)) $((N*(i+1)/4)) & P+=($!); echo "file p$i.mp4" >> work/list.txt; done
for p in "${P[@]}"; do wait $p; done
python3 - "$SRC" <<'PY'
import numpy as np,subprocess,sys,wave
sys.argv,src=["x"],sys.argv[1]
import render as r
sr=48000
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-vn","-ac","2","-ar",str(sr),"-af","highpass=f=60,afftdn=nr=8:nf=-45,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=4500:t=q:w=1:g=2","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
s=lambda t:int(t*sr)
A=x[:s(r.NA/r.FPS)];B=x[s(r.SB/r.FPS):s((r.SB+r.NB)/r.FPS)].copy()
A=A*2.4                                                   # speech is quieter than the song
f=s(.02);A[-f:]*=np.linspace(1,0,f)[:,None];B[:f]*=np.linspace(0,1,f)[:,None]
e=s(1.0);B[-e:]*=np.linspace(1,0,e)[:,None]**1.5
o=np.concatenate([A,B,np.zeros((s(r.NC/r.FPS),2),np.float32)])
off=(r.NA-r.SB)/r.FPS;g=np.random.default_rng(1)
def add(t,w,a):
    i=s(t+off);w=w[:len(o)-i];o[i:i+len(w)]+=(w*a)[:,None]
def whoosh(d,pk):
    n=s(d);t=np.linspace(0,1,n);w=g.normal(0,1,n);F=np.fft.rfft(w);q=np.fft.rfftfreq(n,1/sr);F*=np.exp(-((np.log(q+1)-np.log(1400))/.8)**2);w=np.fft.irfft(F,n);w/=abs(w).max()
    return w*np.where(t<pk,(t/pk)**2.5,np.exp(-(t-pk)*9))
def boom():
    t=np.arange(s(1.1))/sr;return np.sin(2*np.pi*(44*t+9*(1-np.exp(-t*14))))*np.exp(-t*4.2)
add(3.86,whoosh(1.1,.73),.12);add(4.66,boom(),.34)
for b in(13.02,25.03,30.78):add(b-.35,whoosh(.6,.58),.07);add(b,boom(),.16)
with wave.open("work/a.wav","wb") as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(o/max(1,abs(o).max()),-1,1)*32767).astype("<i2").tobytes())
PY
ffmpeg -v error -y -f concat -i work/list.txt -i work/a.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart -shortest reel.mp4
