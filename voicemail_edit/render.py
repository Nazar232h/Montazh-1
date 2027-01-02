import sys,cv2,numpy as np,subprocess,random
from shots import *; from grade import *; import text,chat,cut
cv2.setNumThreads(1)
OW,OH=1080,1920; CT,CB=90,1530; T=text.build()
#      zoom0 zoom1 cx cy
Z={0:(1,1.22,.53,.47),1:(1,1.06,.38,.38),2:(1.04,1,.45,.35),3:(1.1,1.15,.36,.45),4:(1,1.05,.4,.3),5:(1.0,1.08,.36,.45),6:(1.06,1.1,.42,.35),7:(1,1.07,.45,.35),8:(1.08,1.16,.36,.45),9:(1,1.07,.55,.55),10:(1,1.06,.4,.3),11:(1,1.07,.45,.4),12:(1,1.03,.5,.5)}
vx,vy=np.meshgrid(np.linspace(-1,1,OW),(np.arange(OH)-810)/720.); VG=(1-.42*np.clip((vx**2*.55+vy**2*.75),0,1.3)**1.3).astype('f')[...,None]
rs=np.random.RandomState(1); GR=[cv2.GaussianBlur(rs.randn(OH+64,OW+64).astype('f'),(0,0),.9)*.030 for _ in range(4)]
def layer(img,t,which,z):
    for w in T:
        if w['layer']!=which or not w['t']<=t<w['end']: continue
        k=(t-w['t'])*FPS; a=min(1,.55+.25*k)*min(1,(w['end']-t)*FPS/4)
        s=(1+.05*max(0,1-k/4) if w['big'] else 1)*z; h,ww=w['m'].shape
        cx,cy=540+(w['x']+ww/2-540)*z,760+(w['y']+h/2-760)*z
        W2,H2=int(ww*s)+4,int(h*s)+4; x0,y0=int(np.floor(cx-W2/2)),int(np.floor(cy-H2/2))
        M=np.float32([[s,0,cx-ww*s/2-x0],[0,s,cy-h*s/2-y0]]); m=cv2.warpAffine(w['m'],M,(W2,H2),flags=cv2.INTER_LINEAR)
        X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(OW,x0+W2),min(OH,y0+H2)
        if X1<=X0 or Y1<=Y0: continue
        sh=cv2.GaussianBlur(m,(0,0),max(5,w['sz']*.07)); off=int(w['sz']*.03)+2
        sh=cv2.warpAffine(sh,np.float32([[1,0,off],[0,1,off]]),(W2,H2))
        sl=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0)); r=img[Y0:Y1,X0:X1]
        r*=1-(sh[sl]*a*.6)[...,None]; mm=(m[sl]*a)[...,None]; r*=1-mm; r+=mm*w['c']
def run(i,only=None,seg=None):
    fa,fb,c,t0=rng(i); A=np.load(f'matte/{i}.npy',mmap_mode='r'); cap=cv2.VideoCapture(f'src/{c}.mp4'); cap.set(1,t0); g=None
    if only is None: p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {OW}x{CB-CT} -r 30000/1001 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 sh/{seg}.mp4'.split(),stdin=subprocess.PIPE)
    n=fb-fa
    for k in range(n):
        ok,f=cap.read(); assert ok
        gg=gain(f,A[k]); g=gg if g is None else g*.9+gg*.1
        if only is not None and k not in only: continue
        if seg is not None:
            _,sa,sb,pz=cut.frames(seg)
            if fa+k<sa: continue
            if fa+k>=sb: break
        t=(fa+k)/FPS; im=grade(f,A[k],g)
        z0,z1,cx,cy=Z[i]; u=k/n; z=(z0+(z1-z0)*u)*(pz if seg is not None else 1); s=1.5*z
        M=np.float32([[s,0,cx*OW-cx*720*s],[0,s,cy*OH-cy*1280*s]])
        im=cv2.warpAffine(im,M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); im=np.clip(im,0,1)
        bl=cv2.GaussianBlur(im,(0,0),1.6); im=np.clip(im+(im-bl)*.5,0,1)*VG
        tz=1+.025*u; cs=chat.active(t)
        if cs is None and any(w['layer']=='b' and w['t']<=t<w['end'] for w in T):
            al=np.clip(cv2.warpAffine(A[k],M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f')/255,0,1)[...,None]
            tx=im.copy(); layer(tx,t,'b',tz); im=tx*(1-al)+im*al
        if cs is None: layer(im,t,'f',tz)
        else: im=chat.draw(im,t,cs).astype('f')
        sm_=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA); hl=cv2.GaussianBlur(np.clip(sm_-.55,0,1),(0,0),9)*np.array([.25,.35,.6],'f')
        im+=cv2.resize(hl,(OW,OH))
        rr=random.Random(fa+k); ox,oy=rr.randrange(64),rr.randrange(64)
        im+=GR[(fa+k)%4][oy:oy+OH,ox:ox+OW,None]*(.35+.65*np.clip(im.mean(2,keepdims=True)*2.5,0,1))
        im*=min(1,t/.6)*min(1,max(0,(56.5-t)/1.3))
        o=(np.clip(im[CT:CB],0,1)*255+.5).astype('u1')
        if only is None: p.stdin.write(o.tobytes())
        else: cv2.imwrite(f'still/{i:02d}_{k:03d}.jpg',cv2.resize(o,(540,720),interpolation=3))
    if only is None: p.stdin.close(); p.wait(); print('done',i,flush=True)
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a[0]=='s': run(cut.CUT[int(a[1:])][0],None,int(a[1:]))
        else: i,_,ks=a.partition(':'); run(int(i),set(map(int,ks.split(','))))
