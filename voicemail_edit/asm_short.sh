set -e
: > out/log
for g in "s0 s1 s8" "s3 s5" "s4 s7" "s2 s6"; do python3 render.py $g >> out/log 2>&1 & done; wait
[ $(grep -c done out/log) = 9 ] || { cat out/log; exit 1; }
python3 - <<'P'
import numpy as np,soundfile as sf
from cut import *; from chat import SEG
v,r=sf.read('voc.wav'); m,_=sf.read('mus.wav'); fx=sf.read('buzz.wav')[0]
T=[0]
for j in range(len(CUT)): _,a,b,_z=frames(j); T.append(T[-1]+(b-a)/FPS)
n=int(T[-1]*r); print('total',T[-1],[round(t,2) for t in T]); out=np.zeros((n,2))
b0=frames(4)[1]/FPS-T[4]; out+=m[int(b0*r):int(b0*r)+n]; f=int(.08*r); out[:f]*=np.linspace(0,1,f)[:,None]
for j in range(len(CUT)):
    _,a,b,_z=frames(j); x=v[int(a/FPS*r):int(b/FPS*r)].copy(); k=int(.02*r); w=np.linspace(0,1,k)[:,None]; x[:k]*=w; x[-k:]*=w[::-1]; p=int(T[j]*r); x=x[:n-p]; out[p:p+len(x)]+=x
    for s in SEG:
        if a/FPS<=s[4]<b/FPS:
            t=np.arange(int(.16*r))/r; q=520+360*np.clip(t/.05,0,1); y=np.sin(2*np.pi*np.cumsum(q)/r)*np.exp(-t/.032)*np.clip(t/.004,0,1)*.13; p2=int((T[j]+s[4]-a/FPS)*r); out[p2:p2+len(y)]+=y[:,None]
out[:len(fx)]+=fx[:,None]; k=int(.7*r); out[-k:]*=np.linspace(1,0,k)[:,None]
pk=abs(out).max(); out*=min(1,.97/pk); sf.write('short.wav',out,r)
open('ls.txt','w').write(''.join(f"file 'sh/{j}.mp4'\n" for j in range(len(CUT)))); open('dur','w').write(str(T[-1]))
P
D=$(cat dur); F=$(python3 -c "print($D-.55)")
V=/home/user/Montazh-1/voicemail_edit/voicemail_edit_3x4_short.mp4
ffmpeg -v error -y -f concat -safe 0 -i ls.txt -i short.wav -vf "fade=t=out:st=$F:d=0.5" -map 0:v -map 1:a -c:v libx264 -preset fast -crf 20 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart $V
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -show_entries format=size -of csv $V
ffmpeg -v error -y -i $V -vf "fps=3,scale=180:-1,tile=12x5" -frames:v 1 fs.jpg
