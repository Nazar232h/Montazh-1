import sys,os,subprocess
from multiprocessing import get_context
def job(a):
    k,step=a
    import numpy as np,cv2
    from edl import shot,S,W,H
    s,e,f=shot(k);d=os.environ['OUT']
    if step:
        L=sorted({min(e-1,s+int((e-s)*q)) for q in (.12,.5,.88)});
        r=np.vstack([cv2.resize(f(n).astype(np.uint8),(360,270),interpolation=cv2.INTER_AREA) for n in L][:3]);cv2.putText(r,f'{k} {.3+s/30:.2f}',(4,20),0,.6,(0,255,0),2);np.save(f'{d}/{k:02d}.npy',r);return k
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-threads','1','-c:v','libx264','-preset','ultrafast','-crf','6','-pix_fmt','yuv444p',f'{d}/{k:02d}.mkv'],stdin=subprocess.PIPE)
    for n in range(s,e):p.stdin.write(f(n).astype(np.uint8).tobytes())
    p.stdin.close();assert p.wait()==0;return k
if __name__=='__main__':
    from edl import E
    prev=sys.argv[1]=='prev';ks=[int(x) for x in sys.argv[2:]] or range(len(E));os.makedirs(os.environ['OUT'],exist_ok=True)
    import numpy as np,cv2
    ks=sorted(ks,key=lambda k:-(E[k][1]-E[k][0]))
    with get_context('spawn').Pool(4,maxtasksperchild=3) as p:
        for k in p.imap_unordered(job,[(k,prev) for k in ks],1):print(k,end=' ',flush=True)
    if prev:
        R=[np.load(f"{os.environ['OUT']}/{k:02d}.npy") for k in sorted(ks)]
        for i in range(0,len(R),12):
            c=R[i:i+12];c+= [np.zeros_like(c[0])]*(-len(c)%6);rows=[np.hstack(c[j:j+6]) for j in range(0,len(c),6)];cv2.imwrite(f"{os.environ['OUT']}/s{i//12}.jpg",np.vstack(rows)[:,:,::-1],[1,88])
