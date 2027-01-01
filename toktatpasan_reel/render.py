import sys,os,subprocess,time
from multiprocessing import Pool
import cv2,numpy as np
from scenes import *
def chunk(a):
    j,ks=a; o=f'{WORK}/seg{j:03d}.mp4'; p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -threads 1 -preset veryfast -crf 12 -pix_fmt yuv420p {o}'.split(),stdin=subprocess.PIPE)
    for k in ks: p.stdin.write(render(k).tobytes())
    p.stdin.close(); p.wait(); return o
def still(t): im=render(int(t*FPS)); cv2.putText(im,str(t),(10,50),0,1.6,(0,255,0),4); return cv2.resize(im,(W//3,H//3),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    T=time.time()
    with Pool(4) as pool:
        if sys.argv[1]=='sheet':
            ts=[float(x) for x in sys.argv[3:]]; I=pool.map(still,ts,1); C=6; I+=[np.zeros_like(I[0])]*(-len(I)%C)
            cv2.imwrite(sys.argv[2],cv2.cvtColor(np.vstack([np.hstack(I[r:r+C]) for r in range(0,len(I),C)]),cv2.COLOR_RGB2BGR))
        else:
            N=int(DUR*FPS); S=pool.map(chunk,[(j,range(s,min(N,s+40))) for j,s in enumerate(range(0,N,40))],1); open(f'{WORK}/l.txt','w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in S))
            subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{WORK}/l.txt','-i',f'{WORK}/ref/tt.mp4','-map','0:v','-map','1:a','-t',str(DUR),'-af','afade=t=out:st=48.9:d=0.55','-c:v','libx264','-preset','medium','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],check=True)
    print(round(time.time()-T,1),'s')
