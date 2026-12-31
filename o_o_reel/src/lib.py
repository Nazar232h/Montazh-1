import numpy as np,cv2,math,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
FPS=24;N=504;W,H=1280,960;MX,MY=140,106;CW,CH=W+2*MX,H+2*MY
F={n:np.load(f'clips/f{n}.npy',mmap_mode='r') for n in (1,2,3,4)}
A={n:np.load(f'clips/a{n}.npy',mmap_mode='r') for n in (1,2,3,4)}
R=np.random.default_rng(7)
def noise(w,h,sc,seed=0,oct=3):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(oct):
        s=max(1,sc/2**k);g=r.random((int(h/s)+3,int(w/s)+3)).astype(np.float32)
        o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC);t+=a;a*=.55
    return o/t
TOOTH=[np.clip((noise(CW,CH,3.2,40+k,2)*.65+noise(CW,CH,26,60+k,2)*.35-.36)*7,0,1) for k in range(3)]
GR=[(np.random.default_rng(k).normal(0,1,(CH,CW)).astype(np.float32)) for k in range(4)]
WX=[(noise(CW,CH,22,80+k,2)-.5)*13 for k in range(3)];WY=[(noise(CW,CH,22,90+k,2)-.5)*13 for k in range(3)]
YY,XX=np.mgrid[0:CH,0:CW].astype(np.float32)
def hx(s): return np.array([int(s[i:i+2],16) for i in (4,2,0)],np.float32)
PINK,RED,PURP,ORG,YEL,GRN,TURQ,CREAM,BLUE=map(hx,['ff3d7f','d8103f','6a2cf5','f08a24','f7d548','19a34a','35c4d6','fbeedd','2f55ff'])
def ease(x): x=min(max(x,0),1);return 1-(1-x)**3
def back(x): x=min(max(x,0),1);c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ss(x): x=min(max(x,0),1);return x*x*(3-2*x)
def lut(g,c=1.12):
    x=np.arange(256)/255.;y=x**g;y=(y-.45)*c+.45;return (np.clip(y,0,1)*255).astype(np.uint8)
LUT={1:lut(.62),2:lut(.60),3:lut(.74),4:lut(.80,1.08)}
def shot(n,i,sat=1.12):
    i=min(max(i,0),N-1);f=cv2.LUT(np.asarray(F[n][i]),LUT[n])
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32)
    return np.clip(g+(f.astype(np.float32)-g)*sat,0,255)
def matte(n,i):
    a=cv2.resize(np.asarray(A[n][min(max(i,0),N-1)]),(W,H)).astype(np.float32)/255
    a[690:]=np.maximum.accumulate(a[690:],0) if n in(2,3) else a[690:];a=np.clip((a-.3)/.5,0,1)
    if n==4 and i<68: b=matte(4,74);a[640:,:520]=np.maximum(a[640:,:520],b[640:,:520])
    return a
def gray(f): return np.repeat(cv2.cvtColor(np.clip(f,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)[...,None],3,2).astype(np.float32)
def cell(frame=None):
    c=np.zeros((CH,CW,4),np.float32)
    if frame is not None: c[MY:MY+H,MX:MX+W,:3]=frame;c[MY:MY+H,MX:MX+W,3]=1
    return c
def over(c,rgb,a,x=0,y=0,op=1.):
    h,w=a.shape[:2];x=int(round(x));y=int(round(y));x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,c.shape[1]),min(y+h,c.shape[0])
    if x1<=x0 or y1<=y0:return
    al=(a[y0-y:y1-y,x0-x:x1-x]*op)[...,None];s=rgb if getattr(rgb,'ndim',1)==1 else rgb[y0-y:y1-y,x0-x:x1-x]
    d=c[y0:y1,x0:x1];d[...,:3]=d[...,:3]*(1-al)+s*al
    if c.shape[2]==4:d[...,3:]=np.maximum(d[...,3:],al)
def full(a): # frame mask -> cell mask
    m=np.zeros((CH,CW),np.float32);m[MY:MY+H,MX:MX+W]=a;return m
@functools.lru_cache(64)
def font(name,size): return ImageFont.truetype(f'fonts/{name}.ttf',size)
@functools.lru_cache(256)
def tmask(txt,name,size,fat=0,sx=1.,sp=4):
    f=font(name,size);d=ImageDraw.Draw(Image.new('L',(4,4)));b=d.multiline_textbbox((0,0),txt,font=f,spacing=sp,align='center',stroke_width=fat)
    p=14;im=Image.new('L',(int(b[2]-b[0]+2*p),int(b[3]-b[1]+2*p)),0);ImageDraw.Draw(im).multiline_text((p-b[0],p-b[1]),txt,font=f,fill=255,spacing=sp,align='center',stroke_width=fat)
    if sx!=1: im=im.resize((int(im.width*sx),im.height),Image.LANCZOS)
    return np.asarray(im,np.float32)/255
def rs(img,a,scale,ang):
    """rotate+scale premultiplied; returns rgb,a"""
    h,w=a.shape;sz=int(math.hypot(w,h)*scale)+6
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,scale);M[0,2]+=sz/2-w/2;M[1,2]+=sz/2-h/2
    it=cv2.INTER_AREA if scale<.6 else cv2.INTER_LINEAR
    if scale<.6:
        k=max(1,int(.8/scale));
        if k>1:
            a=cv2.resize(a,(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA);img=cv2.resize(img,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA) if img is not None and img.ndim==3 else img
            return rs(img,a,scale*k,ang)
    al=np.clip(cv2.warpAffine(a,M,(sz,sz)),0,1)
    if img is None or img.ndim==1:return img,al
    return cv2.warpAffine(img,M,(sz,sz),borderMode=cv2.BORDER_REPLICATE),al
def put(c,img,a,cx,cy,scale=1,ang=0,shadow=.45,off=9,op=1):
    if scale<=.02:return
    r,al=rs(img,a,scale,ang);s=al.shape[0]
    if shadow: over(c,np.zeros(3,np.float32),cv2.blur(al,(13,13)),cx-s/2+off,cy-s/2+off,shadow*op)
    over(c,r,al,cx-s/2,cy-s/2,op)
def tooth(m,k): return m*TOOTH[k%3][:m.shape[0],:m.shape[1]]
def warp(m,k):
    h,w=m.shape;return cv2.remap(m,XX[:h,:w]+WX[k%3][:h,:w],YY[:h,:w]+WY[k%3][:h,:w],cv2.INTER_LINEAR)
def crayon(c,txt,x,y,size,col,k,p=1.,name='ShantellSans',ang=0,fat=2,shade=True):
    if p<=0:return
    m=warp(np.pad(tmask(txt,name,size,fat),14),k);w=m.shape[1]
    if p<1: m=m*np.clip((p*(w+40)-np.arange(w))/40,0,1)[None]
    oy,ox=(k*137)%200,(k*61)%200;T=TOOTH[k%3][oy:oy+m.shape[0],ox:ox+w];m=m[:T.shape[0]]
    if ang:
        _,m=rs(None,m*(.70+.30*T),1,ang);x-=(m.shape[1]-w)/2;y-=(m.shape[0]-T.shape[0])/2
    else:m=m*(.70+.30*T)
    if shade: over(c,col*.42,m,x+5,y+5,.85)
    over(c,col,m,x,y)
def caption(c,t,sylls,y=None,size=56,x=None):
    """ref4: thin condensed, syllable by syllable [(t0,text)]"""
    cur=None
    for t0,s in sylls:
        if t>=t0:cur=s
    if not cur:return
    m=tmask(cur,'Arimo',size,0,.80);cx=CW/2 if x is None else x;cy=CH/2 if y is None else y
    over(c,np.zeros(3,np.float32),cv2.GaussianBlur(np.pad(m,12),(0,0),6),cx-m.shape[1]/2-12,cy-m.shape[0]/2-10,.8)
    over(c,np.full(3,255,np.float32),m,cx-m.shape[1]/2,cy-m.shape[0]/2)
@functools.lru_cache(128)
def puffy(ch,size,col,seed=0):
    m=np.pad(tmask(ch,'BalsamiqSans',size,max(1,int(size*.014))),20);m=cv2.GaussianBlur(m,(0,0),size*.010)
    b=(m>.5).astype(np.uint8);d=cv2.distanceTransform(b,cv2.DIST_L2,5);Rr=max(size*.10,1)
    q=np.clip(d/Rr,0,1);h=np.sqrt(1-(1-q)**2);h=cv2.GaussianBlur(h,(0,0),size*.025)
    gx=cv2.Sobel(h,5,1,0)*size*.055;gy=cv2.Sobel(h,5,0,1)*size*.055
    L=np.clip((-gx*.55-gy*.8)*-1,-1,1)
    base=np.array(col,np.float32);sh=np.clip(.88+.42*(-L),.45,1.45)[...,None]
    rgb=base*np.minimum(sh,1);hi=np.clip(sh-1,0,.5)*1.4;rgb=rgb*(1-hi)+np.array([240,235,255],np.float32)*hi
    hh,ww=m.shape;dots=((np.sin(XX[:hh,:ww]*1.25)*np.sin(YY[:hh,:ww]*1.25))>.25);rgb*=np.where(dots,.90,1.0)[...,None]
    a=cv2.GaussianBlur((m>.5).astype(np.float32),(0,0),.8)
    return rgb.astype(np.float32),a
def puffword(c,txt,cx,cy,size,cols,t,t0,step=.045,k=0,arc=0,gap=.72,out=None,seed=1):
    r=np.random.default_rng(seed+len(txt));ims=[puffy(ch,size,tuple(cols[j%len(cols)])) for j,ch in enumerate(txt)]
    ws=[(im[1].shape[1]-40)*(gap+.20) for im in ims];tot=sum(ws);x=cx-tot/2
    for j,im in enumerate(ims):
        s=back((t-t0-j*step)/.26);ra,rb=r.uniform(-11,11),r.uniform(-.09,.09)*size
        if out: s*=1-ease((t-out-j*.02)/.15)
        u=(j-(len(txt)-1)/2)/max(1,len(txt)/2)
        rk=np.random.default_rng(k*31+j)
        if s>0: put(c,im[0],im[1],x+ws[j]/2+rk.uniform(-2,2),cy+rb+arc*u*u+rk.uniform(-2,2),s,ra-arc*u*.12+rk.uniform(-1.6,1.6),shadow=.5,off=11)
        x+=ws[j]
def poly(c,pts,col,th,k,jit=3,frac=1.,op=1,tex=True):
    r=np.random.default_rng(k*77+len(pts));p=np.asarray(pts,np.float32);p=p[:max(2,int(len(p)*frac))]
    p=p+cv2.GaussianBlur(r.normal(0,1,p.shape).astype(np.float32),(1,7),2)*jit*2
    m=np.zeros((CH,CW),np.uint8);cv2.polylines(m,[(p*8).astype(np.int32)],False,255,int(th),cv2.LINE_AA,3)
    m=m.astype(np.float32)/255;m=tooth(m,k)*.75+m*.25 if tex else m
    over(c,col,m,0,0,op)
def outline(a,grow=16,step=9):
    b=(a>.5).astype(np.uint8);s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_NEAREST);g=max(1,grow//4)
    s=cv2.dilate(s,cv2.getStructuringElement(2,(2*g+1,2*g+1)));cs,_=cv2.findContours(np.pad(s,1),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    q=max(cs,key=len)[:,0].astype(np.float32)-1;q=q[(q[:,1]<H/4-2)&(q[:,0]>1)&(q[:,0]<W/4-2)]
    if len(q)<20:return np.zeros((2,2),np.float32)
    d=np.hypot(*np.diff(q,axis=0,append=q[:1]).T);j=int(d.argmax());q=np.roll(q,-(j+1),0) # start after biggest gap
    q=q[::max(1,step//4)]*4
    return cv2.blur(q,(1,5))+[MX,MY]
def scribble_outline(c,a,col,k,frac=1,n=3,th=5,grow=16,jit=5):
    for j in range(n): poly(c,outline(a,grow+j*7),col*(1 if j%2==0 else .6),th if j==0 else max(2,th-2),k*5+j,jit+j*3,frac)
def star(sz,col,pts=4,inner=.36):
    n=pts*2;p=[(sz+sz*.95*(1 if q%2==0 else inner)*math.sin(q*math.pi/pts),sz-sz*.95*(1 if q%2==0 else inner)*math.cos(q*math.pi/pts)) for q in range(n)]
    m=np.zeros((2*sz,2*sz),np.uint8);cv2.fillPoly(m,[np.int32(np.array(p)*8)],255,cv2.LINE_AA,3);m=m.astype(np.float32)/255
    g=np.linspace(1.12,.8,2*sz)[:,None,None];return np.clip(np.broadcast_to(col*g,(2*sz,2*sz,3)),0,255).astype(np.float32),m
star=functools.lru_cache(64)(lambda sz,col,pts=4,inner=.36,_s=star:_s(sz,np.array(col,np.float32),pts,inner))
def stars(c,L,t,k):
    for j,(x,y,s,col,t0,p) in enumerate(L):
        r=np.random.default_rng(k+j*9);im=star(s,tuple(col),p);put(c,*im,x,y,back((t-t0)/.25)*r.uniform(.93,1.05),r.uniform(-9,9)+j*20,.4,6)
def spiral(c,x,y,rad,col,k,frac=1,turns=3.2,th=7):
    q=np.linspace(0,1,90)[:,None];an=q*turns*2*np.pi+k*.25;poly(c,np.hstack([x+rad*q*np.cos(an),y+rad*q*np.sin(an)]),col,th,k,1.2,frac)
def jag(n,amp,seed,sc=60): # fractal curve
    r=np.random.default_rng(seed);o=np.zeros(n,np.float32)
    for s,a in ((sc*3,1),(sc,.6),(sc/4,.22),(5,.10),(2,.05)):
        g=r.normal(0,1,int(n/s)+3).astype(np.float32);o+=a*np.interp(np.arange(n)/s,np.arange(len(g)),g)
    return o*amp
def tear(c,rgb,xl,xr,seed,edge=26,k=0):
    """paper strip rgb(cell-size) between torn vertical edges"""
    x=XX[:,:];jl=xl+jag(CH,16,seed);jr=xr+jag(CH,16,seed+5);el=edge*.6+np.abs(jag(CH,9,seed+9,30));er=edge*.6+np.abs(jag(CH,9,seed+13,30))
    outm=np.clip(x-(jl-el)[:,None],0,1)*np.clip((jr+er)[:,None]-x,0,1);inn=np.clip(x-jl[:,None],0,1)*np.clip(jr[:,None]-x,0,1)
    bnd=np.zeros((CH,CW),np.float32);bnd[MY-14:MY+H+14]=1;outm*=bnd;inn*=bnd
    over(c,np.zeros(3,np.float32),cv2.blur(outm,(25,25)),6,8,.55);over(c,np.clip(246+GR[k%4][...,None]*5,0,255)+np.array([-3,0,0]),outm);over(c,rgb,inn)
def imread(p,w=None):
    im=cv2.imread(p).astype(np.float32)
    if w: im=cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA)
    return im
def cover(im,w=W,h=H,z=1.,fx=.5,fy=.4):
    ih,iw=im.shape[:2];s=max(w/iw,h/ih)*z;tx=-(iw*s-w)*fx;ty=-(ih*s-h)*fy
    return cv2.warpAffine(im,np.float32([[s,0,tx],[0,s,ty]]),(w,h),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
@functools.lru_cache(32)
def grid(seed=0):
    g=np.zeros((CH,CW),np.float32)
    for q in range(20,CW,92): g[:,q:q+2]=.5
    for q in range(12,CH,92): g[q:q+2]=.5
    g*=np.clip(noise(CW,CH,160,seed+3)*2-.6,0,1);b=34+g*70+(noise(CW,CH,300,seed)-.5)*26+GR[0]*5
    dots=(np.sin(XX*1.2)*np.sin(YY*1.2))*4;return np.clip(np.repeat((b+dots)[...,None],3,2)*np.array([.97,1,1.02]),0,255).astype(np.float32)
def polaroid(im,w,h,txt=None,col=PINK,pad=26,foot=96):
    q=np.empty((h+pad+foot,w+2*pad,3),np.float32);q[:]=CREAM;q+=GR[1][:q.shape[0],:q.shape[1],None]*4;q[pad:pad+h,pad:pad+w]=im
    if txt:
        m=tmask(txt,'RubikMonoOne' if False else 'ClimateCrisis',int(foot*.42),0,.8);over(q,col,m,(q.shape[1]-m.shape[1])/2,h+pad+(foot-m.shape[0])/2)
    return np.clip(q,0,255),np.ones(q.shape[:2],np.float32)
@functools.lru_cache(64)
def bubble(txt,size,col,tail=1):
    m=tmask(txt,'Pangolin',size,1);w,h=m.shape[1]+60,m.shape[0]+26;T=44
    q=np.zeros((h+T+10,w+10,3),np.float32);a=np.zeros((h+T+10,w+10),np.uint8);x0=w*.25 if tail>0 else w*.62
    pts=np.int32([[5,5],[w,5],[w,h],[x0+46,h],[x0-10*tail,h+T],[x0,h],[5,h]]);cv2.fillPoly(a,[pts],255,cv2.LINE_AA);q[:]=np.array(col,np.float32)
    hh,ww=a.shape;q*=np.where((np.sin(XX[:hh,:ww]*1.1)*np.sin(YY[:hh,:ww]*1.1))>.2,.88,1)[...,None]
    e=np.zeros_like(a);cv2.polylines(e,[pts],True,255,7,cv2.LINE_AA);over(q,np.float32([18,14,18]),e.astype(np.float32)/255);over(q,np.float32([18,14,18]),m,(w-m.shape[1])/2+3,(h-m.shape[0])/2+2)
    return q,a.astype(np.float32)/255
def sticker(im,a,b=9):
    a=np.pad(a,b+3);im=cv2.copyMakeBorder(im,b+3,b+3,b+3,b+3,cv2.BORDER_REPLICATE);o=cv2.dilate(a,cv2.getStructuringElement(2,(2*b+1,2*b+1)));o=cv2.GaussianBlur(o,(0,0),1)
    return im*a[...,None]+np.float32([240,247,250])*(1-a[...,None]),o
def glow(img,s=18,g=.9): return np.clip(img+cv2.resize(cv2.GaussianBlur(cv2.resize(img,None,fx=.25,fy=.25),(0,0),s/4),(img.shape[1],img.shape[0]))*g,0,255)
