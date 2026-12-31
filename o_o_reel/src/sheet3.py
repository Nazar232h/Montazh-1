import sys,subprocess;from lib import *
Z=np.load('clips/z.npy',mmap_mode='r');OW,OH=1440,1080;PX,PY=W+165,H+62
PAPER=np.clip(np.float32([232,247,241])+(noise(OW,OH,500,1)-.5)[...,None]*9+np.random.default_rng(1).normal(0,1.6,(OH,OW,1)),0,255).astype(np.float32)
BE=[.21+.4645*q for q in range(46)];CUTS=[0];LO,HI=.79,1.128
LO=.90
FULL=[(1.35,1.78),(3.92,6.48),(9.5,10.4),(11.33,11.8),(12.26,13.24),(15.02,15.46),(16.86,18.02),(19.4,19.72)]
def cam(t):
    if t>=19.95: return LO*(.225/LO)**ss((t-19.95)/.95)
    if any(a<=t+1e-6<b for a,b in FULL) or t<.36: return HI
    if t<.72: return HI*(LO/HI)**ss((t-.36)/.34)
    p=min((t-b for b in BE if t>=b),default=9);return LO*(1+.008*math.exp(-p*9))
def label(i): return tmask(f'O_o_{i:03d}.png','Arimo',24,0,.9)
def frame(i):
    t=i/FPS;s=cam(t);k=i//3;r=np.random.default_rng(i//2);sc=[q for q in CUTS if t>=q-1e-6];n=len(sc)
    out=PAPER.copy();dy=[0,26,-24,10,-30,18,-12,28,0,-22,24,12,-14,8][n-1]*(0 if s<=LO*1.02 else max(0,(HI-s)/(HI-LO)))
    jx,jy=r.uniform(-1.6,1.6,2) if s<1 else (0,0);jx*=min(1,s/LO);jy*=min(1,s/LO);cx,cy=OW/2+jx,OH/2+dy+jy;rot=float(r.uniform(-.12,.12)) if s<1 else 0
    ex=int(OW/2/(PX*s)+.62);ey=int(OH/2/(PY*s)+.62);wall=t>=19.95
    cs=sorted([(a,b) for a in range(-ex,ex+1) for b in range(-ey,ey+1)],key=lambda q:-(abs(q[0])+abs(q[1])))
    for a,b in cs:
        j=i if (a,b)==(0,0) else ((i+a*3+b*9) if not wall else (i+a*3+b*9 if abs(a)+abs(b)<2 and t<20.0 else int((a*47+b*131+230+i//3)%470)))
        j=min(max(j,0),N-1);z=np.asarray(Z[j]);M=cv2.getRotationMatrix2D((CW/2,CH/2),rot,s);M[0,2]+=cx+a*PX*s-CW/2;M[1,2]+=cy+b*PY*s-CH/2
        if s<.5: z=cv2.resize(z,(CW//2,CH//2),interpolation=cv2.INTER_AREA);M[:,:2]*=2
        z=z.astype(np.float32);z[...,:3]*=z[...,3:]/255
        bx=[M@np.float32([X,Y,1]) for X in(0,z.shape[1]) for Y in (0,z.shape[0])];x0=max(0,int(min(q[0] for q in bx)));x1=min(OW,int(max(q[0] for q in bx))+2);y0=max(0,int(min(q[1] for q in bx)));y1=min(OH,int(max(q[1] for q in bx))+2)
        if x1-x0<2 or y1-y0<2: continue
        M2=M.copy();M2[:,2]-=[x0,y0];q=cv2.warpAffine(z,M2.astype(np.float32),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);d=out[y0:y1,x0:x1];d[:]=d*(1-q[...,3:]/255)+np.clip(q[...,:3],0,255)
        if .5<s<1.0:
            m=label(j+1);m=cv2.resize(m,None,fx=s/.79*.75,fy=s/.79*.75,interpolation=cv2.INTER_AREA);over(out,np.float32([60,66,62]),m,cx+a*PX*s-m.shape[1]/2,cy+b*PY*s+H*s/2+5,.85)
    if s<1.0:
        pass
    out=out*.955+np.float32([9,11,9])                       # faded print blacks
    if s>=1.0: # small film marks as in ref2
        e=min(1,(s-1.0)/.1)
        for txt,x,y in (('O_o',34,26),('NINETY ONE',OW-150,26)): over(out,np.full(3,235,np.float32),tmask(txt,'Arimo',19,0,.95),x-14,y-14,.75*e)
    if t>20.6: out*=1-ss((t-20.6)/.36)
    return np.clip(out,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':
        r=[cv2.resize(frame(int(float(x)*24)),(720,540),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        while len(r)%3:r.append(r[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[q:q+3]) for q in range(0,len(r),3)]))
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1440x1080 -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -threads 1 -preset medium -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 48 {o}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close();p.wait()
