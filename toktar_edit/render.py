"""Toktar edit renderer. usage: render.py WORKDIR part nparts   (writes WORKDIR/out/%05d.jpg)
       render.py WORKDIR sheet t0 t1 step out.jpg"""
import sys,os,json,math,functools
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from prep import R
cv2.setNumThreads(1)
WD=sys.argv[1]; W,H,FPS=1440,1080,60; DUR=14.35; N=round(DUR*FPS)
SF={'ig1':60,'ig2':59.9,'ig3':59.94,'ig4':30}
HITS=[1.62,2.99,4.72,5.45,6.24,7.34,8.06,8.91,9.63,10.55,11.45,12.24]
f32=np.float32
def rmp(im,x,y,*a,**k): return cv2.remap(im,np.asarray(x,f32),np.asarray(y,f32),*a,**k)
def rng(*a): return np.random.default_rng(__import__('zlib').crc32(repr(a).encode()))
def ss(a,b,x):
    x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def interp(k,t):
    a=np.array(k,float); return [np.interp(t,a[:,0],a[:,i]) for i in range(1,a.shape[1])]

# ---------- sources
ELL={'wolfB':[(.49,.54,.24,.22),(.49,.74,.42,.34)],'wolfC':[(.72,.40,.42,.30),(.78,.62,.36,.45)]}
@functools.lru_cache(12)
def frame(k,i):
    im=cv2.imread(f'{WD}/fr/{k}/{i:04d}.jpg').astype(f32)/255
    return im
@functools.lru_cache(maxsize=12)
def mask(k,i):
    if k in ELL:   # wolf pelt is not detected as a person: soft hand-placed mask
        o=np.zeros((960,540),f32)
        for x,y,a,b in ELL[k]: cv2.ellipse(o,(int(x*540),int(y*960)),(int(a*540),int(b*540)),0,0,360,1.,-1)
        return cv2.resize(cv2.GaussianBlur(o,(0,0),26),(1080,1920))
    # temporal average hides detector flicker (cut-out shot keeps the exact mask)
    v=2 if k=='win' else (3 if R[k][0]=='ig4' else 7)
    js=[i] if k=='win' else range(i-v,i+v+1)
    fs=[p for p in (f'{WD}/fr/{k}/{j:04d}_m.png' for j in js) if os.path.exists(p)]
    return np.mean([cv2.imread(p,0) for p in fs],0).astype(f32)/255
@functools.lru_cache(maxsize=None)
def cnt(k): return len([x for x in os.listdir(f'{WD}/fr/{k}') if x.endswith('.jpg')])
@functools.lru_cache(maxsize=8)
def flow(k,i):
    a,b=[cv2.resize((frame(k,j)*255).astype(np.uint8),(360,640),interpolation=cv2.INTER_AREA)[:,:,1] for j in(i,i+1)]
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return d.calc(a,b,None)
def warp(im,fl,s):
    h,w=im.shape[:2]; f=cv2.resize(fl,(w,h))*(w/360*s)
    y,x=np.mgrid[0:h,0:w].astype(f32); return rmp(im,x-f[...,0],y-f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def src(k,ts,speed=1):
    v,s,d=R[k]; x=(ts-s)*SF[v]+1; n=cnt(k); x=min(max(x,1),n-.001); i=int(x); fr=x-i
    if i+1>n or fr<.08: im,m=frame(k,i),mask(k,i)
    elif fr>.92: im,m=frame(k,i+1),mask(k,i+1)
    else:
        fl=flow(k,i); im=warp(frame(k,i),fl,fr)*(1-fr)+warp(frame(k,i+1),fl,fr-1)*fr
        m=mask(k,i)*(1-fr)+mask(k,i+1)*fr
    return im,m,i
def aff(k,cx,cy,z,rot=0,dx=0,dy=0,h=None,w=None):
    s=W/(w*z); c,sn=math.cos(rot)*s,math.sin(rot)*s
    X,Y=cx*w,cy*h
    return np.array([[c,-sn,W/2+dx-c*X+sn*Y],[sn,c,H/2+dy-sn*X-c*Y]],np.float64)

# ---------- effects
def blur(g,s):
    if s<8: return cv2.GaussianBlur(g,(0,0),s)
    q=max(2,int(s/4)); sm=cv2.resize(g,(W//q,H//q),interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(sm,(0,0),s/q),(W,H),interpolation=cv2.INTER_LINEAR)
def dirblur(g,ang,L):
    if L<4: return g
    n=int(L/2)|1; sm=cv2.resize(g,(W//2,H//2),interpolation=cv2.INTER_AREA)
    K=np.zeros((n,n),f32); c=n//2; a=math.radians(ang)
    cv2.line(K,(round(c-c*math.cos(a)),round(c-c*math.sin(a))),(round(c+c*math.cos(a)),round(c+c*math.sin(a))),1.,1)
    return cv2.resize(cv2.filter2D(sm,-1,K/K.sum()),(W,H))
def zoomblur(g,k,n=7):
    o=np.zeros_like(g)
    for i in range(n):
        s=1+k*i/n; M=np.array([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]); o+=cv2.warpAffine(g,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return o/n
def fbm(seed,t,base=4,octv=4,w=W//2,h=H//2):
    o=np.zeros((h,w),f32); a=1;tot=0
    for q in range(octv):
        gx,gy=int(base*2**q*4/3)+3,base*2**q+3; tt=t*(1+q*.5); i=int(tt);u=tt-i;u=u*u*(3-2*u)
        g=rng(seed,q,i).random((gy,gx))*(1-u)+rng(seed,q,i+1).random((gy,gx))*u
        o+=a*cv2.resize(g.astype(f32),(w,h),interpolation=cv2.INTER_CUBIC); tot+=a; a*=.5
    return o/tot
def filaments(seed,t,base=3,p=14):
    """electric / smoke threads: domain-warped ridged noise"""
    n=fbm(seed,t,base,5); a=fbm(seed+1,t*.7,2,3); b=fbm(seed+2,t*.7,2,3)
    h,w=n.shape; y,x=np.mgrid[0:h,0:w].astype(f32)
    n=rmp(n,x+(a-.5)*w*.5,y+(b-.5)*h*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    r=1-np.abs(2*n-1); o=r**p*.9+r**(p*5)*1.2+.12*r**4
    return cv2.resize(o,(W,H))
def cells(seed,t,n=70):
    r=rng(seed); p=r.random((n,2)); v=r.random((n,2))-.5; w,h=W//2,H//2
    im=np.full((h,w),255,np.uint8)
    for (x,y),(vx,vy) in zip(p,v): cv2.circle(im,(int((x+vx*t*.12)*w),int((y+vy*t*.12)*h)),1,0,-1)
    _,lab=cv2.distanceTransformWithLabels(im,cv2.DIST_L2,5); d=cv2.distanceTransform(im,cv2.DIST_L2,5)
    e=(cv2.morphologyEx(lab.astype(f32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0).astype(f32)
    return cv2.resize(np.clip(cv2.GaussianBlur(e,(0,0),1.2)*1.4+(d/70)**3*.5,0,1),(W,H))
def liquid(g,amp,seed,t,base=4):
    a=cv2.resize(fbm(seed,t,base,3),(W,H))-.5; b=cv2.resize(fbm(seed+9,t,base,3),(W,H))-.5
    y,x=np.mgrid[0:H,0:W].astype(f32); return rmp(g,x+a*amp,y+b*amp,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def streaks(g,seed,ang,p,n=70,k=1.):
    """light lines drawn from highlights, moving along ang; p 0..1 progress"""
    r=rng(seed); o=np.zeros((H,W),f32); ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    b=blur(g,6)
    for i in range(n):
        x,y,s,l,q=r.random(5); u=(p*(1+2*s)+q)%1
        X=x*W+ca*(u-.5)*W; Y=y*H+sa*(u-.5)*W; L=(60+520*l**2)*math.sin(math.pi*u)
        xi,yi=int(np.clip(X,0,W-1)),int(np.clip(Y,0,H-1)); br=.25+1.2*float(b[yi,xi])
        cv2.line(o,(int(X*8),int(Y*8)),(int((X+ca*L)*8),int((Y+sa*L)*8)),br*k,1+int(3*s**3),cv2.LINE_AA,3)
    return np.clip(g+o+.6*blur(o,7),0,2)
def scribble(o,c,rad,t,val,seed=0,n=26,wild=5):
    s=rng('sc',seed,int(t*15)); st=rng('st',seed)
    th=np.linspace(0,2*np.pi,90)
    for i in range(n+wild):
        w=i>=n; r0=rad*(.45+.55*st.random())*(1.0 if not w else 1.15)
        x=np.cos(th+st.random()*6); y=np.sin(th*(1 if st.random()<.7 else 2)+st.random()*6)
        for h in (2,3,5):
            x=x+(s.random()-.5)*1.1/h*np.sin(h*th+s.random()*6); y=y+(s.random()-.5)*1.1/h*np.cos(h*th+s.random()*6)
        if w:
            dr=-1 if st.random()<.6 else 1
            env=np.exp(-((th-np.pi)/.9)**2)*(1.2+2.2*st.random()); x=x+dr*env; y=y+env*(st.random()-.7)*.7
        P=np.stack([c[0]+x*r0+(s.random()-.5)*14,c[1]+y*r0*1.05+(s.random()-.5)*14],1)
        cv2.polylines(o,[(P*8).astype(np.int32)],False,val,int(1+3*st.random()**2),cv2.LINE_AA,3)
def rocks(t,seed,cx=.5,cy=.45,n=150,front=False):
    r=rng(seed,front); o=np.zeros((H,W),f32); A=np.zeros((H,W),f32)
    for i in range(n if not front else 16):
        a=r.random()*2*np.pi; sp=.25+r.random(); d0=r.random(); sz=(4+46*r.random()**4) if not front else 22+50*r.random()
        d0=d0 if not front else .55+.45*d0; d=(d0+.55*sp*(1-math.exp(-1.7*t)))*(1 if not front else 1.25); X=cx*W+math.cos(a)*d*W*.75; Y=cy*H+math.sin(a)*d*H*.75
        k=5+int(r.random()*4); rot=r.random()*6+t*(r.random()-.5)*3
        an=np.sort(r.random(k))*2*np.pi+rot; rr=sz*(.6+.5*r.random(k)); P=np.stack([X+np.cos(an)*rr,Y+np.sin(an)*rr*.8],1)
        P=(P*8).astype(np.int32); cv2.fillPoly(A,[P],1.,cv2.LINE_AA,3)
        if not front: cv2.polylines(o,[P],True,.35+.5*r.random(),1,cv2.LINE_AA,3)
    return (o,A) if not front else (blur(o,7),blur(A,7))
def dust(t,seed,n=420,cx=.5,cy=.42):
    r=rng(seed); o=np.zeros((H,W),f32)
    for i in range(n):
        a=r.random()*6.283; d=r.random()**.7+.5*(1-math.exp(-1.7*t))*(.3+r.random()); z=r.random()
        cv2.circle(o,(int((cx+math.cos(a)*d*.8)*W*8),int((cy+math.sin(a)*d*.9)*H*8)),int((1+5*z**4)*8),.25+.7*r.random(),-1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(o,(0,0),1.3)+.4*blur(o,9)
def pstretch(g,x0,side,p,seed):
    """horizontal pixel stretch from column x0, in jittered bands"""
    r=rng(seed); o=g.copy(); y=0
    while y<H:
        h=int(4+60*r.random()**2); x=int(np.clip(x0+(r.random()-.5)*260*p,2,W-3))
        if r.random()<.35+.65*p:
            if side>0: o[y:y+h,x:]=g[y:y+h,x:x+1]
            else: o[y:y+h,:x]=g[y:y+h,x:x+1]
        y+=h
    return g*(1-min(1,p*3))+o*min(1,p*3)

# ---------- grading
def grade(bgr,m,bl=.05,gain=1.7,bg=.25,det=.8,gam=1.15):
    g=bgr@np.array([.18,.45,.37],f32)
    g=g+det*(g-blur(g,28))+.5*(g-blur(g,3))
    g=np.clip((g-bl)*gain,0,2.5)**gam; g=np.where(g>.5,.5+.42*np.tanh((g-.5)/.75),g)
    ms=blur(m,10); g=g*(bg+(1-bg)*ms)
    return g.astype(f32)
def thr(g,lo=.36,inv=False,soft=.05):
    o=np.clip((cv2.GaussianBlur(g,(0,0),1.6)-lo)/soft+.5,0,1); return 1-o if inv else o
def finish(g,t,ov=None,grain=.045,col=None,sat=0.):
    g=g+.22*blur(np.clip(g-.6,0,1),22)+.10*blur(np.clip(g-.5,0,1),70)
    y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype(f32); g=g*(1-.38*np.clip(x*x*.6+y*y*.6-.15,0,1))
    g=g/(1+np.clip(g-.8,0,None)*.6)
    out=np.stack([g*1.03+.014,g*1.0+.008,g*.955+.004],2)   # B,G,R cool mono
    if col is not None and sat>0:
        l=col@np.array([.18,.45,.37],f32); out=out+sat*(col-l[...,None])*np.clip(g*2.2,0,1)[...,None]
    n=rng('gr',int(t*60)).normal(0,1,(H//2+1,W//2+1)).astype(f32); n=cv2.resize(n,(W,H))*.7+rng('g2',int(t*60)).normal(0,.5,(H,W)).astype(f32)
    out=out+(n*grain*(.35+np.clip(g,0,1)*(1-np.clip(g,0,1))*2.4))[...,None]
    out=np.clip(out,0,1)
    if ov is not None:
        a=ov[...,3:]; out=out*(1-a)+ov[...,:3]*a
    return out

# ---------- overlays (PIL RGBA -> BGR float)
FB='/usr/share/fonts/opentype/inter/'
@functools.lru_cache(maxsize=None)
def font(n,s): return ImageFont.truetype(FB+n if '/' not in n else n,s)
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
class Ov:
    def __init__(s): s.i=Image.new('RGBA',(W,H),(0,0,0,0)); s.d=ImageDraw.Draw(s.i)
    def text(s,x,y,tx,sz=40,f='InterDisplay-SemiBold.otf',c=(255,255,255),a=1,ls=0.,anchor='c'):
        ft=font(f,sz); ws=[ft.getlength(q)+ls*sz for q in tx]; tw=sum(ws)-ls*sz
        X=x-tw/2 if anchor=='c' else x
        for q,w in zip(tx,ws): s.d.text((X,y),q,font=ft,fill=(*c,int(255*a)),anchor='lm'); X+=w
        return tw
    def line(s,p,q,c=(255,255,255),a=.7,w=1): s.d.line([p,q],fill=(*c,int(255*a)),width=w)
    def arr(s):
        o=np.asarray(s.i).astype(f32)/255; return o[...,[2,1,0,3]]
RED=(255,64,52)
def scr(tx,p,seed,t):
    r=rng(seed,int(t*24)); G='АӘБГҒДЕЖЗИКҚЛМНОӨПРСТУҰҮФХШЫІ/—+x'
    return ''.join(c if c==' ' or i/len(tx)<p*1.3-.3+.3*r.random()*p else G[r.integers(len(G))] for i,c in enumerate(tx))
def pts(k,i,M):
    for j in (i,i-1):
        f=f'{WD}/fr/{k}/{j:04d}.json'
        if os.path.exists(f): break
    else: return []
    o=[]
    for P in json.load(open(f)): o.append([(M[0]@[x,y,1],M[1]@[x,y,1]) if c>.45 else None for x,y,c in P])
    return o
JN={0:'HEAD',5:'SHD_R',6:'SHD_L',7:'ELB_R',8:'ELB_L',9:'FIST_R',10:'FIST_L',11:'HIP_R',12:'HIP_L',13:'KNEE_R',14:'KNEE_L'}
def track(ov,P,t,a=1,c=RED,boxes=True,seed=0,joints=(0,5,6,7,8,9,10,11,12)):
    if not P: return
    q=[(j,P[j]) for j in joints if P[j] and 10<P[j][0]<W-10 and 10<P[j][1]<H-10]
    E=[(9,7),(7,5),(5,6),(6,8),(8,10),(5,11),(6,12),(0,5),(0,6)]; D=dict(q)
    for u,v in E:
        if u in D and v in D: ov.line(D[u],D[v],c,.55*a)
    for j,(x,y) in q:
        if boxes: ov.d.rectangle([x-9,y-9,x+9,y+9],outline=(*c,int(230*a)))
        ov.d.ellipse([x-2,y-2,x+2,y+2],fill=(*c,int(255*a)))
        ov.text(x+14,y-9,f'{JN[j]}',17,MONO,c,.95*a,anchor='l'); ov.text(x+14,y+8,f'x:{x:06.1f} y:{y:06.1f}',14,MONO,c,.75*a,anchor='l')
def bbox(ov,P,a=1,c=(255,255,255),pad=60,lab=''):
    q=[p for p in P if p]
    if len(q)<4: return
    x0,y0=min(p[0] for p in q)-pad,min(p[1] for p in q)-pad; x1,y1=max(p[0] for p in q)+pad,max(p[1] for p in q)+pad
    for X,Y,sx,sy in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):
        ov.line((X,Y),(X+sx*34,Y),c,a,2); ov.line((X,Y),(X,Y+sy*34),c,a,2)
    if lab: ov.text(x0+4,y0-14,lab,18,MONO,c,a,anchor='l')

# ---------- timeline: key, out range, time map (out->src), cam (src t,cx,cy,z), grade params
S=[
 ('wolfA',0,.77,[(0,57.1),(.77,57.75)],[(57,.55,.42,.66),(58,.53,.41,.60)],dict(bg=.25,gain=1.5)),
 ('stance',.77,1.28,[(.77,2.55),(1.28,3.0)],[(2.5,.42,.33,.80),(3.1,.42,.33,.70)],dict(bg=.16,gain=1.8)),
 ('over',1.28,2.31,[(1.28,27.5),(1.5,27.72),(1.62,27.97),(1.9,28.1),(2.12,28.35),(2.31,28.75)],[(27.5,.42,.35,.95),(27.97,.55,.35,.82),(28.75,.55,.38,.95)],dict(bg=.22,gain=1.45)),
 ('king',2.31,2.87,[(2.31,59.15),(2.87,59.75)],[(59,.45,.34,.95),(60,.45,.31,.78)],dict(bg=.22,gain=2.1)),
 ('ko2',2.87,3.46,[(2.87,31.1),(2.99,31.3),(3.2,31.4),(3.46,31.72)],[(31.1,.46,.36,.95),(31.3,.42,.34,.80),(31.8,.45,.38,.95)],dict(bg=.2,gain=1.7)),
 ('wolfB',3.46,4.72,[(3.46,63.75),(4.72,65.0)],[(63.6,.48,.57,.86),(65.1,.48,.56,.74)],dict(bg=.22,gain=1.25,gam=1.4)),
 ('back',4.72,5.12,[(4.72,64.27),(5.12,64.55)],[(64.2,.50,.40,1.0),(64.6,.50,.40,.88)],dict(bg=.3,gain=1.8)),
 ('slip',5.12,5.88,[(5.12,.92),(5.3,1.08),(5.45,1.27),(5.7,1.4),(5.88,1.62)],[(.9,.5,.40,.95),(1.27,.52,.375,.72),(1.7,.52,.38,.9)],dict(bg=.17,gain=1.6)),
 ('cage',5.88,6.9,[(5.88,9.85),(6.1,10.08),(6.24,10.3),(6.55,10.5),(6.9,11.55)],[(9.85,.5,.55,.85),(10.3,.52,.56,.68),(11.6,.55,.57,.85)],dict(bg=.22,gain=2.3)),
 ('split',6.9,7.7,None,None,None),
 ('ko3',7.7,8.5,[(7.7,39.3),(7.94,39.5),(8.06,39.72),(8.28,39.85),(8.5,40.45)],[(39.3,.42,.56,.80),(39.7,.45,.55,.68),(40.5,.58,.60,.90)],dict(bg=.2,gain=1.6)),
 ('corner',8.5,9.42,[(8.5,24.85),(8.78,25.1),(8.91,25.32),(9.12,25.45),(9.42,25.78)],[(24.8,.5,.40,.95),(25.3,.5,.37,.78),(25.8,.52,.38,.9)],dict(bg=.38,gain=1.6)),
 ('win',9.42,10.97,[(9.42,45.95),(9.63,46.45),(10.97,47.5)],[(45.9,.49,.42,1.),(46.5,.49,.415,.97),(47.6,.47,.405,.80)],dict(bg=.0,gain=1.7)),
 ('yellow',10.97,11.89,[(10.97,35.95),(11.2,36.2),(11.45,36.62),(11.6,36.75),(11.89,37.45)],[(35.9,.50,.50,.88),(36.6,.43,.49,.80),(37.5,.45,.54,.95)],dict(bg=.15,gain=1.5)),
 ('wolfC',11.89,12.79,[(11.89,77.75),(12.79,78.3)],[(77.7,.6,.40,.95),(78.4,.58,.39,.82)],dict(bg=.22,gain=1.2,gam=1.35)),
 ('raise',12.79,13.09,[(12.79,27.85),(13.09,28.15)],[(27.8,.62,.36,1.0),(28.2,.60,.37,.9)],dict(bg=.2,gain=1.7)),
]
def hitenv(t,k=9.):
    e=0
    for h in HITS:
        if t>=h-.001: e=max(e,math.exp(-(t-h)*k))
    return e
def base(sh,t,punch=True):
    k,a,b,tm,cam,gr=sh; ts=interp(tm,t)[0]; e=hitenv(t) if punch else 0
    # motion blur over the shutter
    im,m,i=src(k,ts); h,w=im.shape[:2]; cx,cy,z=interp(cam,ts); z*=1-.09*e
    r=rng('sh',int(t*30)); am=26*e
    M=aff(k,cx,cy,z,rot=.02*e*(r.random()-.5)*2,dx=am*(r.random()-.5)*2,dy=am*(r.random()-.5)*2,h=h,w=w)
    c=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    mm=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)
    sp=(interp(tm,min(t+.008,b))[0]-interp(tm,max(t-.008,a))[0])/.016
    if sp>1.7 or 0:   # fast ramp -> optical-flow style blur approximated by neighbours
        q=0
        for d in np.linspace(-.009,.009,6)*sp:
            i2=src(k,ts+d)[0]; c=c+cv2.warpAffine(i2,M,(W,H),borderMode=cv2.BORDER_REFLECT); q+=1
        c=c/(q+1)
    return np.clip(c,0,1),mm,M,i,ts,e

def split(t):
    p=t-6.9+.035; o=np.zeros((H,W),f32); e=hitenv(t)
    def tile(k,ts,cx,cy,z,gr,x0,y0,w,h,dl,ax):
        im,m,i=src(k,ts); hh,ww=im.shape[:2]; s=w/(ww*z*(1-.05*e)); q=1-(1-min(1,max(0,(p-dl)/.15)))**4
        off=(1-q)*(w+80 if ax=='x' else h+80)
        M=np.array([[s,0,w/2-s*cx*ww],[0,s,h/2-s*cy*hh]])
        c=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); mm=cv2.warpAffine(m,M,(w,h))
        full=np.zeros((H,W,3),f32); fm=np.zeros((H,W),f32); full[:h,:w]=c; fm[:h,:w]=mm
        g=grade(full,fm,**gr)[:h,:w]
        X=int(x0+(off if ax=='x' else 0)*(1 if x0>0 else -1)); Y=int(y0+(off if ax=='y' else 0))
        xa,xb,ya,yb=max(X,0),min(X+w,W),max(Y,0),min(Y+h,H)
        if xb>xa and yb>ya: o[ya:yb,xa:xb]=g[ya-Y:yb-Y,xa-X:xb-X]
    g=8
    tile('wolfB',64.1+p*.6,.48,.55,.62-.05*p,dict(bg=.25,gain=1.25,gam=1.4),0,0,W//2-g//2,H//2-g//2,0,'x')
    tile('king',59.5+p*.5,.44,.285,.62-.05*p,dict(bg=.3,gain=2.2),W//2+g//2,0,W//2-g//2,H//2-g//2,.02,'x')
    tile('arms',30.65+p*.7,.5,.555,1.0-.06*p,dict(bg=.25,gain=1.6),0,H//2+g//2,W,H//2-g//2,.05,'y')
    ov=Ov(); a=ss(.2,.3,p)
    for x,y,l in((22,26,'01  БӨРІ'),(W//2+26,26,'02  ПАТША'),(22,H//2+30,'03  ЖЕҢІС')): ov.text(x,y,scr(l,min(1,p*3.5),l,t),22,MONO,RED,a,anchor='l')
    return o,ov

def render(n):
    t=n/FPS
    if t>=13.09: return endcard(t)
    j=[i for i,s in enumerate(S) if s[1]<=t+1e-6][-1]; sh=S[j]; k,a,b=sh[:3]; u=t-a; v=b-t; ov=Ov(); col=None; sat=0
    if k=='split': g,ov=split(t)
    else:
        c,m,M,i,ts,e=base(sh,t,k not in('wolfA','king')); g=grade(c,m,**sh[5]); P=pts(k,i,M); col=c
    def P_(pred=min):   # Toktar = left/right-most fighter
        q=[p for p in P if sum(x is not None for x in p)>5]
        return pred(q,key=lambda p:np.mean([x[0] for x in p if x])) if q else None
    if k=='wolfA':
        inv=int(t/.128)%2; hh,ww=1920,1080; hx,hy=interp([(57.1,.58,.375),(57.75,.60,.37)],ts); cc=(M[0]@[hx*ww,hy*hh,1],M[1]@[hx*ww,hy*hh,1])
        o=thr(g,.34); nn=int(14+30*min(1,t/.45)); scribble(o,cc,250,t,0.,2,n=nn,wild=0); scribble(o,cc,330+40*math.sin(t*9),t,1.,1,n=nn,wild=9)
        g=(1-o)*.96 if inv else o
        if v<.1: g=dirblur(liquid(g,220*(1-v/.1),5,t*3),-60,260*(1-v/.1)+6)
    elif k=='stance':
        if u<.1: g=dirblur(g,-60,240*(1-u/.1)+5)*(1+2*(1-u/.1))
        p=P_(min); 
        if p and u>.08: track(ov,p,t,a=1); bbox(ov,p,.9,lab='TRK_01')
        if v<.06: g=zoomblur(g,.35*(1-v/.06))
    elif k=='over':
        d=t-1.62
        if 0<=d<.05: g=thr(g,.33,True)
        elif .05<=d<.1: g=thr(g,.33)
        elif d>=.1:
            g=streaks(g,3,-8,d*1.3,n=int(90*math.exp(-d*2.5)),k=.9*math.exp(-d*2)); g=g*(1+1.1*math.exp(-(d-.1)*11))
            fl=filaments(11,t*2.2,3)*blur(np.clip(cv2.dilate(m,np.ones((9,9)))-m*.8,0,1),55); g=g+1.5*fl*math.exp(-d*1.6)
        if v<.08: g=dirblur(g,0,300*(1-v/.08)+4)
    elif k=='king':
        if u<.08: g=dirblur(g,0,300*(1-u/.08)+4)
        fl=filaments(21,t*1.5,3)*blur(np.clip(1-m,0,1)*blur(m,60)*2,8); g=g+1.0*fl*ss(0,.25,u)
        if v<.1: g=liquid(g,160*(1-v/.1),7,t*3)
        col_,sat=None,.0
        if u>.1: 
            for q in P[:1]: track(ov,q,t,min(1,(u-.1)*8),joints=(0,5,6,9,10,13,14))
    elif k=='ko2':
        d=t-2.99
        if 0<=d<.05: g=thr(g,.36,True)
        elif .05<=d<.084: g=thr(g,.36)
        elif d>=.084: g=streaks(g*(1+.9*math.exp(-(d-.08)*12)),4,28,d*1.4,n=70,k=.8*math.exp(-d*2.2))
        if 3.17<=t<3.2 or 3.33<=t<3.36: g=thr(g,.36,t<3.3)
        if v<.1: g=liquid(g,420*(1-v/.1),8,t*2,3)
    elif k=='wolfB':
        q=np.exp(-u*7); g=liquid(g,520*q+ (26 if u<.9 else 0),8,t*2,3)
        w=blur(np.clip(g,0,1),30); fl=filaments(31,t*1.1,3,12); fl2=cells(41,t)*blur(1-m,20)
        hx,hy=.48*1080,.55*1920; cx,cy=M[0]@[hx,hy,1],M[1]@[hx,hy,1]; Y,X=np.mgrid[0:H,0:W].astype(f32); rd=np.hypot(X-cx,Y-cy)
        ring=ss(330,560,rd)*(1-ss(620,1000,rd)*.6)
        g=g*(1-.75*ss(300,620,rd))+ (1.25*fl*ring + .38*fl2*ring*ss(.45,.6,u)*(1-ss(.95,1.15,u)))*ss(0,.12,u)
        if .52<=u<.553: g=1-np.clip(g*1.3,0,1)
        a1=ss(0,.05,u)*(1-ss(1.14,1.22,u))
        y=H*.84
        sh_=np.exp(-((Y-y)/70)**2)*ss(0,.2,u); g=g*(1-.72*sh_)
        ov.text(W/2,y,scr('ЕРКЕБҰЛАН',min(1,u/.3),1,t) if u<.52 else ('ЕРКЕБҰЛАН ТОҚТАР' if u>.75 else 'ЕРКЕБҰЛАН '+scr('ТОҚТАР',(u-.52)/.23,2,t)),58,'InterDisplay-SemiBold.otf',(255,255,255),a1,ls=.30-.05*u)
        if v<.14: g=pstretch(g,W*.5,1,1-v/.14,int(t*30)); g=dirblur(g,0,140*(1-v/.14)+4)
    elif k=='back':
        if u<.04: g=thr(g,.3,True)
        g=g*(1+1.0*math.exp(-u*12))
        x0,y0=W*.18,H*.80; p=1-(1-min(1,u/.2))**3
        ov.line((x0,H*.5-H*.45*p),(x0,H*.5+H*.45*p)); ov.line((W-x0,H*.5-H*.45*p),(W-x0,H*.5+H*.45*p)); ov.line((x0-60,y0),(x0-60+W*.66*p,y0))
        ov.text(W*.05,H*.07,scr('ТОҚТАР  —  БӨРІ',min(1,u*7),3,t),24,'Inter-SemiBold.otf',a=1,ls=.12,anchor='l')
        if v<.09: g=dirblur(g,-35,330*(1-v/.09)+4)
    elif k=='slip':
        if u<.09: g=dirblur(g,-35,330*(1-u/.09)+4)
        d=t-5.45
        if 0<=d<.034: g=thr(g,.36,True)
        if d>0: g=streaks(g*(1+1.0*math.exp(-d*12)),6,-14,d*1.5,n=80,k=.95*math.exp(-d*3))
        if d>.05 and P: track(ov,P_(min),t,1-ss(.25,.35,d),boxes=True,joints=(0,5,7,9,6,8,10))
        if v<.08: g=zoomblur(g,.5*(1-v/.08))
    elif k=='cage':
        if u<.08: g=zoomblur(g,.5*(1-u/.08))
        d=t-6.24
        if 0<=d<.05: g=thr(g,.3)
        elif d>=.05:
            g=g*(1+1.0*math.exp(-d*10)); g=streaks(g,61,-20,d*1.4,n=60,k=.8*math.exp(-d*2.4))+.7*dust(d,62,240,.6,.42)*math.exp(-d*1.6)
        if v<.1: g=pstretch(g,W*.45,-1,1-v/.1,int(t*30))
    elif k=='ko3':
        if u<.08: g=dirblur(g,90,300*(1-u/.08)+4)
        d=t-8.06
        if 0<=d<.05: g=thr(g,.36,True)
        elif d>=.05: g=streaks(g*(1+1.0*math.exp(-d*11)),7,6,d*1.5,n=80,k=.95*math.exp(-d*2.8))
        if u>.1 and d<0:
            for q in P[:2]: bbox(ov,q,.9,pad=40)
            track(ov,P_(min),t)
        if v<.08: g=dirblur(g,12,330*(1-v/.08)+4)
    elif k=='corner':
        if u<.08: g=dirblur(g,12,330*(1-u/.08)+4)
        d=t-8.91
        if 0<=d<.034: g=thr(g,.36)
        if d>0: 
            g=streaks(g*(1+.9*math.exp(-d*11)),8,-30,d*1.4,n=90,k=1.0*math.exp(-d*1.6))
            g=g+1.1*filaments(51,t*2.5,4)*blur(np.clip(1-m,0,1)*blur(m,40)*2,6)*math.exp(-d*2)
        if v<.1: g=liquid(g,260*(1-v/.1),9,t*3); g=g+3*(1-v/.1)**2
    elif k=='win':
        d=t-9.63; tt=max(0,u); Y,X=np.mgrid[0:H,0:W].astype(f32)
        fl=np.exp(-((X/W-.5)**2/.10+(Y/H-.42)**2/.055)); anam=np.exp(-((Y/H-.42)/.012)**2)*np.exp(-((X/W-.5)/.42)**2)
        pul=.75+.5*hitenv(t,5)
        bgd=(fl*1.05+.6*anam)*pul+.9*dust(tt,71)+.35*filaments(73,t*.9,3)*(.25+fl)
        o,A=rocks(tt,72); bgd=bgd*(1-A*.93)+o*.45*A
        mm=cv2.GaussianBlur(cv2.erode(ss(.45,.6,m).astype(f32),np.ones((7,7))),(0,0),1.8); rim=np.clip(blur(1-mm,9)*mm*2.0,0,1)
        g=bgd*(1-mm)+(g*.92+rim*.55*pul)*mm
        fo,FA=rocks(tt,74,front=True); g=g*(1-FA*.95)
        if u<.12: g=g+3*(1-u/.12)**2
        if 10.55<=t<10.6: g=1-np.clip(g,0,1)
        a1=ss(.25,.45,u)*(1-ss(1.38,1.5,u))
        ov.line((W*.06,H*.94),(W*.06+W*.88*ss(.2,.7,u),H*.94),a=.5*a1); ov.text(W*.06,H*.965,scr('ЕРКЕБҰЛАН ТОҚТАР',min(1,(u-.2)*2.5),5,t),19,'Inter-SemiBold.otf',a=a1,ls=.15,anchor='l'); ov.text(W*.86,H*.965,'KZ / БӨРІ',19,'Inter-SemiBold.otf',a=a1,ls=.15,anchor='l')
        if v<.1: g=dirblur(g,0,380*(1-v/.1)+4)
    elif k=='yellow':
        if u<.08: g=dirblur(g,0,340*(1-u/.08)+4)
        d=t-11.45
        if 11.22<=t<11.25: g=thr(g,.4)
        if 0<=d<.05: g=thr(g,.42,True)
        elif d>=.05: g=streaks(g*(1+.8*math.exp(-d*11)),12,10,d*1.4,n=70,k=.9*math.exp(-d*2.6))
        if v<.14: g=pstretch(g,W*.55,1,1-v/.14,int(t*30))
    elif k=='wolfC':
        g=g*(1+1.1*math.exp(-u*10)); d=t-12.24
        if u<.09: g=pstretch(g,W*.4,-1,1-u/.09,int(t*30))
        fl=filaments(81,t*1.3,3)*blur(np.clip(blur(g,40)*2,0,1)*(1-ss(.5,.9,blur(g,14))),10); g=g+.8*fl
        if 0<=d<.12: o=thr(g,.38); g=(1-o)*.96 if d<.06 else o
        p=1-(1-min(1,u/.25))**3
        ov.line((W*.12,H*.5-H*.42*p),(W*.12,H*.5+H*.42*p)); ov.line((W*.30,H*.02),(W*.30,H*.02+H*.96*p)); ov.line((0,H*.76),(W*.48*p,H*.76))
        ov.text(W*.05,H*.07,scr('БӨРІ   —   ТОҚТАР',min(1,u*3),4,t),24,'Inter-SemiBold.otf',ls=.1,anchor='l')
        if v<.08: g=dirblur(g,-90,340*(1-v/.08)+4)
    elif k=='raise':
        if u<.08: g=dirblur(g,-90,340*(1-u/.08)+4)
        g=streaks(g,13,-65,u*2,n=60,k=.8); 
        if v<.12: p=1-v/.12; g=dirblur(pstretch(g,W*.5,1,p,int(t*30)),0,300*p+4)*(1-p*.8)
    # chromatic split on impacts
    out=finish(g.astype(f32),t,ov.arr(),col=col if sat else None,sat=sat)
    e=hitenv(t,14)
    if e>.08 and k!='split':
        s=int(9*e); out[:,:,2]=np.roll(out[:,:,2],s,1); out[:,:,0]=np.roll(out[:,:,0],-s,1)
    return out
def endcard(t):
    u=t-13.09; ov=Ov(); a=ss(0,.06,u)*(1-ss(1.0,1.16,u)); p=min(1,u/.3) if u<.95 else max(0,1-(u-.95)/.2)
    ov.text(W/2,H/2,scr('ЕРКЕБҰЛАН ТОҚТАР',p,9,t),26,'Inter-SemiBold.otf',a=a,ls=.2)
    g=np.zeros((H,W),f32)
    if u<.15: g=streaks(g,14,0,u*3,n=40,k=.8*(1-u/.15))
    return finish(g,t,ov.arr(),grain=.02)

if __name__=='__main__':
    if sys.argv[2]=='sheet':
        t0,t1,st=map(float,sys.argv[3:6]); im=[]
        for t in np.arange(t0,t1,st):
            x=(cv2.resize(render(int(round(t*FPS))),(480,360),interpolation=cv2.INTER_AREA)*255).astype(np.uint8); cv2.putText(x,f'{t:.2f}',(4,18),0,.55,(0,255,255),1); im.append(x)
        while len(im)%4: im.append(np.zeros_like(im[0]))
        cv2.imwrite(sys.argv[6],np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]))
    else:
        p,q=int(sys.argv[2]),int(sys.argv[3]); os.makedirs(f'{WD}/out',exist_ok=True)
        for n in range(N*p//q,N*(p+1)//q): cv2.imwrite(f'{WD}/out/{n:05d}.jpg',(render(n)*255+.5).astype(np.uint8),[1,97])
