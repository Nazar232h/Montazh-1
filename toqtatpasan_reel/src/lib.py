import cv2,numpy as np,json,subprocess,math,functools,os
from PIL import Image,ImageDraw,ImageFont
S=os.environ['SC'];W,H,FPS=1440,1080,30
cv2.setNumThreads(1)
OFF={1:.788,2:.838,3:.838,4:.838};NF={1:581,2:578,3:704,4:1170};LOOP=18.8235
B=lambda k:.147+.58833*k
YEL=(251,250,190);PNK=(255,208,226);WHT=(255,255,255);RED=(226,18,24);BLK=(12,10,12)
V={}
def clean(F):
    F=[f if f and f[2]<480 else None for f in F]
    # drop spurious detections: wrong size or teleporting away from the local median
    A=np.array([f if f else [np.nan]*14 for f in F]);med=np.nanmedian(A[:,3]);c=A[:,:2]+A[:,2:4]/2;out=[]
    for i,f in enumerate(F):
        w=slice(max(0,i-20),i+21);m=np.nanmedian(c[w],0) if np.isfinite(c[w,0]).any() else c[i]
        out.append(f if f and .6*med<f[3]<1.7*med and np.hypot(*(c[i]-m))<1.3*med else None)
    return out
for i in OFF:
    F=json.load(open(f'{S}/mat/f{i}.json'));n=len(F);F=clean(F);ok=[k for k in range(n) if F[k]]
    A=np.array([F[k] for k in ok]);V[i]=np.stack([np.interp(range(n),ok,cv2.medianBlur(A[:,c].astype(np.float32).reshape(-1,1),5)[:,0]) for c in range(14)],1)
def sm(a,s=9):
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum();return np.convolve(np.pad(a,3*s,'edge'),k,'valid')
TR={i:np.stack([sm(V[i][:,c]) for c in range(14)],1) for i in V}
def vidx(cam,t,loop=False):
    return int(np.clip(round((t-(LOOP if loop else 0)-OFF[cam])*FPS),0,NF[cam]-1))
class Clip:
    def __init__(s,cam,t0,t1,loop=False,matte=True):
        s.cam,s.loop=cam,loop;s.a=vidx(cam,t0,loop);s.b=vidx(cam,t1,loop)+1
        s.f=s.rd(f'{S}/src/v{cam}.mp4',1280,960,'rgb24',3)
        s.m=s.rd(f'{S}/mat/m{cam}.mp4',960,720,'gray',1) if matte else None
    def rd(s,p,w,h,pf,c):
        n=s.b-s.a
        o=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{max(0,s.a/FPS-.01):.4f}','-i',p,'-frames:v',str(n),'-vf','fps=30','-f','rawvideo','-pix_fmt',pf,'-'],capture_output=True).stdout
        a=np.frombuffer(o,np.uint8);return a[:len(a)//(w*h*c)*(w*h*c)].reshape(-1,h,w,c) if c>1 else a[:len(a)//(w*h)*(w*h)].reshape(-1,h,w)
    def at(s,t):
        i=vidx(s.cam,t,s.loop);k=min(max(i-s.a,0),len(s.f)-1);return s.f[k],s.m[min(k,len(s.m)-1)] if s.m is not None else None,TR[s.cam][i]
    def cam_view(s,t,z=1.,tx=.5,ty=.42,dx=0,dy=0,rot=0,focus='face',clamp=True):
        """z=1 -> full frame; focus point lands at (tx,ty) of output"""
        f,m,q=s.at(t);sc=1.125*z
        if focus=='face':cx,cy=q[0]+q[2]/2,q[1]+q[3]/2
        elif focus=='mouth':cx,cy=(q[10]+q[12])/2,(q[11]+q[13])/2
        elif focus=='eyes':cx,cy=(q[4]+q[6])/2,(q[5]+q[7])/2
        elif focus=='eyeR':cx,cy=q[4],q[5]
        elif focus=='eyeL':cx,cy=q[6],q[7]
        X=tx*W+dx-sc*cx;Y=ty*H+dy-sc*cy
        if clamp:X=min(0,max(W-sc*1280,X));Y=min(0,max(H-sc*960,Y))
        else:Y=max(Y,H-sc*960)  # never show the cut-off bottom edge of the source
        M=np.array([[sc,0,X],[0,sc,Y]],np.float64)
        if rot:
            k=1/(math.cos(abs(math.radians(rot)))-0)+abs(math.sin(math.radians(rot)))*W/H if clamp else 1
            R=cv2.getRotationMatrix2D((W/2,H/2),rot,k);M=R[:,:2]@M+np.c_[np.zeros((2,2)),R[:,2]]
        o=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        N=M.copy();N[:,:2]*=1280/960
        a=cv2.warpAffine(m,N,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/255 if m is not None else None
        P=(M[:,:2]@np.array([q[0]+q[2]/2,q[1]+q[3]/2])+M[:,2]);return o.astype(np.float32),a,(P[0],P[1],q[3]*sc)
# ---- easing
cl=lambda x:min(1,max(0,x))
eo=lambda x:1-(1-cl(x))**3
ei=lambda x:cl(x)**3
back=lambda x:1+2.7*(cl(x)-1)**3+1.7*(cl(x)-1)**2
# ---- looks
rng=np.random.default_rng(4)
GR=[cv2.GaussianBlur(rng.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.9)*1.7 for _ in range(5)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);RAD=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
VIG=(1-.42*np.clip(RAD-.45,0,1)**1.6)[...,None]
LW=np.array([.32,.55,.13],np.float32)
def curve(x,c=1.0):
    x=np.clip(x/255,0,1);return 255*(x*(1-c)+c*(x*x*(3-2*x)))
def duo(l,cols):
    x=np.linspace(0,255,len(cols));return np.stack([np.interp(l,x,[c[k] for c in cols]) for k in range(3)],-1).astype(np.float32)
def grade(f,a,mode='hot'):
    if mode=='hot':
        o=curve(f*np.array([1.02,.97,.95],np.float32),.65)
    elif mode=='cold':   # icy wall, red subject
        l=curve((f@LW)*1.05,.8);bg=duo(l,[(3,10,16),(8,58,70),(70,160,165),(215,245,238)])
        fg=curve(f*np.array([1.0,1.03,1.12],np.float32),.65);o=bg*(1-a[...,None])+fg*a[...,None]
    elif mode=='bw':
        l=curve((f@np.array([.45,.5,.05],np.float32))*1.15,1.0);o=np.repeat(l[...,None],3,2)
        o*=np.clip(1.25-RAD*.85,0.05,1)[...,None]
    elif mode=='raw':return f
    return o
def halation(o):
    s=cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA);s=np.clip(s-150,0,255);s=cv2.GaussianBlur(s,(0,0),7);s=cv2.resize(s,(W,H))
    return o+s*np.array([.42,.16,.08],np.float32)
def finish(o,n,grain=7,vig=True,hal=True):
    if hal:o=halation(o)
    if vig:o=o*VIG
    g=GR[n%5];r=np.random.default_rng(n);x,y=r.integers(0,64,2);g=g[y:y+H,x:x+W]
    if n%2:g=g[:,::-1]
    return np.clip(o+g[...,None]*grain,0,255)
def stencil(f,a,thr=.5,pol=1,chan=(.25,.7,.05),n=0,soft=18):
    """1-bit photocopy look; returns ink map 0..1 (1=bright)"""
    l=f@np.array(chan,np.float32);mk=a>.5
    lo,hi=np.percentile(l[mk][::53],[3,97]) if mk.sum()>5000 else (0,255)
    l=np.clip((l-lo)/(hi-lo+1e-3),0,1);bl=cv2.GaussianBlur(cv2.resize(l,(W//4,H//4)),(0,0),22);bl=cv2.resize(bl,(W,H))
    d=l*.62+(l-bl)*1.0+.38*thr
    g=GR[n%5][:H,:W];d=d+g*.05
    return np.clip((d-thr)*soft+.5,0,1)
def over(o,col,al):
    al=al[...,None] if al.ndim==2 else al;return o*(1-al)+np.asarray(col,np.float32)*al
def hblur(o,k,ang=0):
    k=int(k)|1
    if k<3:return o
    if ang==0:return cv2.blur(o,(k,1))
    return cv2.blur(o,(1,k))
def zblur(o,amt,n=6):
    r=np.zeros_like(o)
    for i in range(n):
        s=1+amt*i/n;r+=cv2.warpAffine(o,cv2.getRotationMatrix2D((W/2,H/2),0,s),(W,H))
    return r/n
def rgbsplit(o,d):
    d=int(d)
    if d==0:return o
    r=o.copy();r[...,0]=np.roll(o[...,0],d,1);r[...,2]=np.roll(o[...,2],-d,1);return r
# ---- type
FD=S+'/fonts/'
@functools.lru_cache(None)
def font(n,s):
    nm,w=(n.split(':')+[None])[:2];f=ImageFont.truetype(FD+nm+'.ttf',s)
    if w:f.set_variation_by_axes([int(w)])
    return f
@functools.lru_cache(400)
def glyph(txt,fn,size,col,track=0,skew=0,rot=0,sh=True,out=0,arc=0):
    f=font(fn,size);p=int(size*.75)+20
    xs=[];x=0
    if fn.startswith(('Great','Bad','Cav','Pac','Lob')):xs=[(txt,0)];x=f.getlength(txt)
    else:
        for i,c in enumerate(txt):
            xs.append((c,x));k=f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2]) if i+1<len(txt) else f.getlength(c);x+=k+track*size
    w,h=int(x+2*p),int(size*1.4+2*p);im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
    if fn=='Great' and 'ң' in txt:
        k=txt.index('ң');xs=[(txt.replace('ң','н'),0)];ex=p+f.getlength(txt[:k]+'н')-size*.045;y=p+size-size*.03
        q=[(ex+size*(.03*math.sin(u*3)-.10*max(0,u-.45)**1.2*1.6),y+size*.17*u) for u in np.linspace(0,1,14)]
        d.line(q,fill=255,width=max(3,int(size*.026)),joint='curve')
    for c,q in xs:d.text((p+q,p+size),c,font=f,fill=255,anchor='ls',stroke_width=out)
    a=np.array(im).astype(np.float32)
    if skew:a=cv2.warpAffine(a,np.float32([[1,-skew,skew*(p+size)],[0,1,0]]),(w+int(abs(skew)*h),h))
    if arc:
        h0,w0=a.shape;ex=int(arc);b=np.zeros((h0+ex,w0),np.float32);b[:h0]=a
        Y,X=np.mgrid[0:h0+ex,0:w0].astype(np.float32);u=(X-w0/2)/(w0/2);a=cv2.remap(b,X,Y-ex*u*u,cv2.INTER_LINEAR)
    if rot:
        h0,w0=a.shape;R=cv2.getRotationMatrix2D((w0/2,h0/2),rot,1);c,s=abs(R[0,0]),abs(R[0,1]);nw,nh=int(h0*s+w0*c),int(h0*c+w0*s);R[0,2]+=nw/2-w0/2;R[1,2]+=nh/2-h0/2;a=cv2.warpAffine(a,R,(nw,nh))
    ys,xs2=np.where(a>20);y0,y1,x0,x1=ys.min(),ys.max(),xs2.min(),xs2.max();q=30
    a=np.pad(a,q)[y0:y1+2*q,x0:x1+2*q]
    return a/255
def put(o,a,cx,cy,col,al=1,scale=1,blur=0,mask=None,shadow=0):
    if al<=.003:return o
    if scale!=1:a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    if blur>.4:a=cv2.GaussianBlur(np.pad(a,int(blur*2)),(0,0),blur)
    h,w=a.shape;x,y=cx-w/2,cy-h/2;ix,iy=math.floor(x),math.floor(y)
    if (x-ix)+(y-iy)>.02:a=cv2.warpAffine(np.pad(a,((0,1),(0,1))),np.float32([[1,0,x-ix],[0,1,y-iy]]),(w+1,h+1));h+=1;w+=1
    def blit(a,ix,iy,col,al):
        h,w=a.shape;x0,y0,x1,y1=max(ix,0),max(iy,0),min(ix+w,W),min(iy+h,H)
        if x1<=x0 or y1<=y0:return
        k=np.clip(a[y0-iy:y1-iy,x0-ix:x1-ix],0,1)*al
        if mask is not None:k=k*(1-mask[y0:y1,x0:x1])
        k=k[...,None];o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-k)+np.asarray(col,np.float32)*k
    if shadow:blit(cv2.GaussianBlur(np.pad(a,24),(0,0),9),ix-24,iy-18,(10,0,0),al*shadow)
    blit(a,ix,iy,col,al);return o
HV='RubikM';MT='Mont:800';ML='Mont:500';OS='Osw:700';SC='Great';DG='Dela'
TK={HV:-.055,MT:-.07,ML:-.065,OS:-.035,DG:-.03}
class Tx:
    """word: anim = fade|slam|rise|drop ; back=True -> behind the person"""
    def __init__(s,txt,fn,size,x,y,t0,t1,col=WHT,back=False,anim='fade',rot=0,skew=0,arc=0,shadow=.35,dx=0,fx=None):
        s.__dict__.update(locals())
    def draw(s,o,t,mask):
        if t<s.t0-.02 or t>s.t1+.14:return o
        p=(t-s.t0+.034)/.2;q=1-cl((t-s.t1)/.14);a=glyph(s.txt,s.fn,s.size,s.col,TK.get(s.fn,0),s.skew,s.rot,arc=s.arc)
        x,y=s.x+s.dx*(t-s.t0),s.y;sc,bl,al=1,0,cl(p*1.5)*q
        if s.anim=='fade':bl=(1-eo(p))*9;y+=(1-eo(p))*10
        elif s.anim=='slam':sc=1+.55*(1-eo(p*1.3));bl=(1-eo(p*1.3))*7
        elif s.anim=='rise':y+=(1-eo(p))*90
        elif s.anim=='drop':y-=(1-eo(p))*160;bl=(1-eo(p))*5
        elif s.anim=='pop':sc=max(.05,back(p))
        if q<1:bl=(1-q)*8
        a2=a
        return put(o,a2,x,y,s.col,al,sc,bl,mask if s.back else None,s.shadow)
def draw_tx(o,T,t,mask,back):
    for w in T:
        if w.back==back:o=w.draw(o,t,mask)
    return o
