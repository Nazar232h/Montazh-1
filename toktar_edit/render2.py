"""Toktar edit V2: every punch contact sits on a measured kick, every cut on the eighth-note grid.
usage: render2.py WORKDIR part nparts | render2.py WORKDIR sheet t0 t1 step out.jpg"""
import render as B
from render import *
# ---------- beat map (seconds, measured from the song), snapped to video frames
q=lambda t:round(t*FPS)/FPS
g8=lambda n:q(5.459+.26145*n)            # eighth-note grid
KICK=dict(k1=1.545,k2=1.805,k3=2.990,k4=4.672,k5=5.455,k6=6.238,k7=7.281,k8=8.062,k9=8.846,r1=9.626,r2=9.740,r3=9.810,big=10.405,k11=11.455,k12=12.237,k13=13.019)
K={a:q(b) for a,b in KICK.items()}; HITS=sorted(K.values()); B.HITS[:]=HITS
B.SF.update(n1=60,n2=60,n3=30,n4=60,n5=30,n6=25)
CUT={'win','stare','roar'}
@functools.lru_cache(12)
def mask(k,i):
    if k in B.ELL: return _om(k,i)
    ex=lambda js:[p for p in (f'{WD}/fr/{k}/{j:04d}_m.png' for j in js) if os.path.exists(p)]
    v=2 if B.SF[R[k][0]]<=30 else 7
    fs=(ex([i]) or ex([i-1,i+1])) if k in CUT else ex(range(i-v,i+v+1))
    if not fs: return np.ones(frame(k,i).shape[:2],f32)
    return np.mean([cv2.imread(p,0) for p in fs],0).astype(f32)/255
_om=B.mask; B.mask=mask
@functools.lru_cache(8)
def flow(k,i):
    h,w=frame(k,i).shape[:2]
    a,b=[cv2.resize((frame(k,j)*255).astype(np.uint8),(360,round(360*h/w)),interpolation=cv2.INTER_AREA)[:,:,1] for j in(i,i+1)]
    return cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(a,b,None)
B.flow=flow
YX=np.mgrid[0:H,0:W].astype(f32)
def shock(c,d,cx=.5,cy=.45,amp=60):
    """expanding refraction ring"""
    if d<0 or d>.4: return c
    dy,dx=YX[0]-cy*H,YX[1]-cx*W; r=np.hypot(dx,dy)+1; R0=60+2600*d
    a=amp*math.exp(-d*9)*np.exp(-((r-R0)/90)**2)
    return rmp(c,YX[1]-dx/r*a,YX[0]-dy/r*a,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def fish(c,p):
    """ball-lens bulge, p 0..1"""
    if p<=.01: return c
    dy,dx=(YX[0]-H/2)/(H/2),(YX[1]-W/2)/(H/2); r2=dx*dx+dy*dy; s=(1-.55*p)*(1+.75*p*r2)
    return rmp(c,W/2+dx*s*H/2,H/2+dy*s*H/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def rays(l,cx=.5,cy=.4,th=.55):
    """light shafts: highlights smeared outwards from (cx,cy)"""
    s=cv2.resize(np.clip(l-th,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA); c=(cx*W/4,cy*H/4); Rm=W/3
    p=cv2.warpPolar(s,(400,512),c,Rm,cv2.INTER_LINEAR|cv2.WARP_FILL_OUTLIERS); o=np.zeros_like(p); a=np.zeros(512,f32)
    for i in range(400): a=np.maximum(a*.988,0)+p[:,i]*.09; o[:,i]=a
    o=cv2.warpPolar(o,(W//4,H//4),c,Rm,cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP|cv2.WARP_FILL_OUTLIERS); return cv2.resize(cv2.GaussianBlur(o,(0,0),1.2),(W,H))
@functools.lru_cache(4)
def orn():
    """ring of ram-horn (qoshqar muiz) motifs, line art, drawn from spirals"""
    o=np.zeros((1400,1400),f32); 
    def cur(P,w): cv2.polylines(o,[(np.asarray(P)*8).astype(np.int32)],False,1.,w,cv2.LINE_AA,3)
    n=12
    for i in range(n):
        a=2*np.pi*i/n; c,s=math.cos(a),math.sin(a)
        def tr(x,y,R=540): return (700+(R+y)*c-x*s,700+(R+y)*s+x*c)
        for sd in(1,-1):
            th=np.linspace(0,3.6*np.pi/1.5,60); r=52*(1-th/th[-1]*.86)
            cur([tr(sd*(56-r_*math.cos(u)),30+r_*math.sin(u)) for r_,u in zip(r,th)],5)
            cur([tr(sd*4,30-120*u) for u in np.linspace(0,.55,8)],5)
            cur([tr(sd*(40+30*math.sin(u*3.14)),-36-10*u) for u in np.linspace(0,1,12)],3)
        cur([tr(0,-36),tr(16,-60),tr(0,-84),tr(-16,-60),tr(0,-36)],3)
    for r in(430,446,622): cv2.circle(o,(700,700),r,1.,2,cv2.LINE_AA)
    return o
def ring(rot,sc,cx=.5,cy=.46):
    M=cv2.getRotationMatrix2D((700,700),rot,sc); M[0,2]+=cx*W-700; M[1,2]+=cy*H-700
    return cv2.warpAffine(orn(),M,(W,H),flags=cv2.INTER_AREA)
@functools.lru_cache(16)
def bigtext(tx,sz):
    i=Image.new('L',(W*2,H)); d=ImageDraw.Draw(i); d.text((W,H//2),tx,font=font('InterDisplay-Black.otf',sz),fill=255,anchor='mm'); return np.asarray(i).astype(f32)/255
def tlayer(tx,sz,cx=.5,cy=.5,s=1.,sx=1.):
    M=np.array([[s*sx,0,cx*W-s*sx*W],[0,s,cy*H-s*H/2]]); return cv2.warpAffine(bigtext(tx,sz),M,(W,H),flags=cv2.INTER_LINEAR)

def finish2(g,t,col,sat,ov=None,ca=0.,tint=1.):
    """dark filmic colour: teal shadows, warm skin. col = colour source, sat = scalar or map"""
    g=g+.2*blur(np.clip(g-.6,0,1),22)+.10*blur(np.clip(g-.5,0,1),70)
    y,x=YX[0]/H*2-1,YX[1]/W*2-1; g=g*(1-.42*np.clip(x*x*.6+y*y*.6-.15,0,1)); g=g/(1+np.clip(g-.8,0,None)*.6)
    out=np.stack([g]*3,2)
    if col is not None:
        l=col@np.array([.18,.45,.37],f32); ch=(col-l[...,None])*np.clip(g/(l+.05),0,2.2)[...,None]; ch=.33*np.tanh(ch/.33); s=np.asarray(sat,f32); out=out+ch*(s[...,None] if s.ndim else s)
    sh=np.clip(1-g*2,0,1)*tint; hi=np.clip(g-.25,0,1)*tint
    out[...,0]+=.030*sh-.055*hi; out[...,1]+=.017*sh; out[...,2]+=-.004*sh+.03*hi
    if ca>.4:
        s=int(round(ca)); out[...,2]=np.roll(out[...,2],s,1); out[...,0]=np.roll(out[...,0],-s,1)
    n=cv2.resize(rng('gr',int(t*60)).normal(0,1,(H//2+1,W//2+1)).astype(f32),(W,H))
    out=out+(n*.036*(.35+np.clip(g,0,1)*(1-np.clip(g,0,1))*2.4))[...,None]; out=np.clip(out,0,1)
    if ov is not None:
        a=ov[...,3:]; out=out*(1-a)+ov[...,:3]*a
    return out

# ---------- timeline
def hit(k,a,b,h,s0,sc,s1,cam,gr,hold=.085,**kw):
    """time map: fast in, contact exactly at beat h, short hit-stop, then away"""
    ds=.02
    return dict(k=k,a=a,b=b,h=h,tm=[(a,s0),(h-.10,sc-(sc-s0)*.42),(h,sc),(h+hold,sc+ds),(h+hold+.07,sc+ds+(s1-sc)*.32),(b,s1)],cam=cam,gr=gr,**kw)
def shot(k,a,b,s0,s1,cam,gr,**kw): return dict(k=k,a=a,b=b,h=None,tm=[(a,s0),(b,s1)],cam=cam,gr=gr,**kw)
D=dict
C=[
 shot('eye',0,q(.76),5.02,5.78,[(5,.42,.47,.70),(5.8,.42,.47,.60)],D(bg=1,gain=1.5,bl=.03),tout='zoom',fx='eye'),
 shot('wrapg',q(.76),q(1.1),2.66,3.18,[(2.6,.45,.5,.72),(3.2,.45,.52,.60)],D(bg=1,gain=1.5,bl=.03),tin='zoom',tout='whip',ang=0),
 dict(k='kd',a=q(1.1),b=g8(-12),h=K['k1'],h2=K['k2'],tm=[(q(1.1),.17),(K['k1']-.1,.30),(K['k1'],.41),(K['k1']+.07,.425),(K['k2']-.08,.50),(K['k2'],.567),(K['k2']+.08,.59),(g8(-12),1.12)],
   cam=[(.15,.42,.47,.56),(.41,.44,.475,.42),(.6,.44,.485,.42),(1.12,.52,.53,.62)],gr=D(bg=.42,gain=1.75),tin='whip',tout='liquid',ang=0),
 shot('king',g8(-12),g8(-11),59.3,59.6,[(59,.45,.33,.9),(60,.45,.31,.7)],D(bg=.35,gain=2.1),tin='liquid',tout='whip',ang=90,fx='electric'),
 shot('maskm',g8(-11),g8(-10),11.7,12.0,[(11.6,.5,.5,.70),(12.4,.5,.5,.56)],D(bg=1,gain=1.8,bl=.02),tin='whip',tout='fish',ang=90,fx='ring'),
 hit('over',g8(-10),g8(-8),K['k3'],27.62,27.97,28.33,[(27.5,.45,.35,.98),(27.97,.55,.34,.74),(28.4,.55,.36,.88)],D(bg=.4,gain=1.45),tin='fish',tout='whip',ang=-20,cx=.55),
 dict(k='title',a=g8(-8),b=g8(-4),h=None),
 hit('ko2',g8(-4),g8(-2),K['k4'],31.0,31.28,31.55,[(31.0,.46,.36,.95),(31.28,.42,.335,.66),(31.6,.44,.36,.85)],D(bg=.35,gain=1.7),tin='fish',tout='pst',ang=0),
 shot('wolfA',g8(-2),g8(-1),57.4,57.8,[(57,.58,.40,.72),(58,.58,.39,.55)],D(bg=.3,gain=1.5),tin='pst',tout='whip',ang=-35,fx='scrib'),
 hit('slip',g8(-1),g8(1),K['k5'],1.02,1.263,1.5,[(.9,.5,.40,.95),(1.263,.52,.37,.60),(1.6,.52,.38,.82)],D(bg=.35,gain=1.6),tin='whip',tout='zoom',ang=-35,trk=1),
 shot('flag',g8(1),g8(2),.75,1.25,[(.2,.5,.52,1.0),(1.9,.5,.5,.86)],D(bg=.55,gain=1.5),tin='zoom',tout='whip',ang=90),
 hit('cage',g8(2),g8(4),K['k6'],9.92,10.18,10.6,[(9.85,.5,.55,.82),(10.18,.52,.555,.60),(10.7,.54,.56,.80)],D(bg=.35,gain=2.4),tin='whip',tout='flash',ang=90),
 dict(k='split',a=g8(4),b=g8(6),h=None),
 hit('n1b',g8(6),g8(8),K['k7'],16.28,16.50,16.85,[(16.2,.5,.40,.95),(16.5,.46,.40,.66),(16.9,.46,.44,.82)],D(bg=.5,gain=1.7),tin='fish',tout='pst',ang=0),
 shot('smoke',g8(8),g8(9),79.0,79.5,[(77,.5,.45,.75),(81.5,.5,.42,.55)],D(bg=1,gain=1.6,bl=.06),tin='pst',tout='whip',ang=-90,fx='rays'),
 hit('ko3',g8(9),g8(11),K['k8'],39.42,39.70,40.38,[(39.3,.42,.56,.80),(39.7,.45,.545,.56),(40.5,.58,.60,.86)],D(bg=.4,gain=1.5),tin='whip',tout='fish',ang=-90,trk=1),
 shot('hood',g8(11),g8(12),13.5,13.85,[(13.2,.52,.55,.70),(13.95,.52,.5,.5)],D(bg=1,gain=1.6),tin='fish',tout='whip',ang=0),
 hit('corner',g8(12),g8(14),K['k9'],24.95,25.31,25.52,[(24.8,.5,.40,.95),(25.31,.47,.36,.62),(25.8,.5,.38,.85)],D(bg=.45,gain=1.5),tin='whip',tout='zoom',ang=0),
 shot('hook6',g8(14),q(9.25),26.66,26.86,[(26.6,.5,.5,.72),(27,.5,.5,.6)],D(bg=1,gain=1.7,bl=.03),mono=1,tin='zoom'),
 shot('side6',q(9.25),g8(15),27.4,27.55,[(27,.55,.5,.72),(27.8,.55,.5,.6)],D(bg=1,gain=1.5,bl=.03)),
 shot('pads',g8(15),K['r1'],19.02,19.2,[(19,.5,.5,.72),(19.4,.5,.5,.6)],D(bg=1,gain=1.7,bl=.03),mono=1,tout='flash'),
 shot('roar',K['r1'],K['r2'],41.0,41.1,[(40,.5,.30,.9),(42,.5,.30,.7)],D(bg=.3,gain=1.5),fx='neg'),
 shot('belt',K['r2'],K['r3'],32.45,32.6,[(32,.56,.45,.72),(33.4,.56,.45,.6)],D(bg=.5,gain=1.8),fx='pos'),
 dict(k='win',a=K['r3'],b=g8(21),h=None),
 shot('belt',g8(21),g8(22),32.6,32.95,[(32,.56,.45,.72),(33.4,.60,.45,.55)],D(bg=.6,gain=1.8),tin='whip',tout='whip',ang=0),
 hit('yellow',g8(22),g8(24),K['k11'],36.3,36.6,37.4,[(36.2,.50,.50,.85),(36.6,.43,.47,.58),(37.5,.48,.54,.9)],D(bg=.35,gain=1.35),tin='whip',tout='liquid',ang=0,trk=1),
 shot('wolfC',g8(24),g8(25),77.8,78.15,[(77.7,.6,.40,.95),(78.4,.58,.39,.75)],D(bg=.35,gain=1.2,gam=1.35),tin='liquid',tout='whip',ang=20,fx='scrib2'),
 hit('over',g8(25),g8(27),K['k12'],28.45,28.70,28.95,[(28.4,.5,.36,.95),(28.7,.55,.36,.70),(29,.55,.38,.88)],D(bg=.4,gain=1.45),tin='whip',tout='zoom',ang=20,cx=.5),
 shot('roar',g8(27),K['k13'],40.62,41.25,[(40.4,.5,.33,1.0),(41.9,.5,.29,.66)],D(bg=.3,gain=1.5),tin='zoom',tout='zoom',fx='raysub'),
 shot('photo',K['k13'],q(13.62),33.5,33.52,[(33.4,.5,.31,.40),(33.7,.5,.31,.40)],D(bg=1,gain=1.35),fx='final',tout='off'),
]
for x,y in zip(C,C[1:]): assert abs(x['b']-y['a'])<1e-6,(x['k'],x['b'],y['a'])
CUTS=[c['a'] for c in C[1:]]
def trans(c,kind,p,ang,t,out):
    """p 1 at the cut -> 0 away from it"""
    if p<=0: return c
    if kind=='whip': 
        s=(1 if out else -1)*p*p*W*.35; a=math.radians(ang); M=np.array([[1,0,-s*math.cos(a)],[0,1,-s*math.sin(a)]])
        return dirblur(cv2.warpAffine(c,M,(W,H),borderMode=cv2.BORDER_REFLECT),ang,420*p+4)
    if kind=='zoom': return zoomblur(c,.7*p,9)*(1+.5*p)
    if kind=='fish': return zoomblur(fish(c,p),.25*p,6)
    if kind=='liquid': return liquid(c,460*p,7,t*3,3)
    if kind=='pst': return pstretch(c,W*.5,1 if out else -1,p,int(t*30))
    if kind=='flash': return c+2.5*p*p
    if kind=='off': return c*(1-p)
    return c
TD=.085
def edges(c,x,t):
    c=trans(c,x.get('tout'),1-(x['b']-t)/TD,x.get('ang',0),t,True); return trans(c,x.get('tin'),1-(t-x['a']+.008)/TD,x.get('ang',0),t,False)
def soft(m): return cv2.GaussianBlur(cv2.erode(ss(.42,.62,m).astype(f32),np.ones((5,5))),(0,0),1.6)
def cam(x): return (x['k'],x['a'],x['b'],x['tm'],x['cam'],x['gr'])
def bgimg(k,ts,cx,cy,z):
    im,_,_=src(k,ts); h,w=im.shape[:2]; return cv2.warpAffine(im,aff(k,cx,cy,z,h=h,w=w),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
LW=np.array([.18,.45,.37],f32)
TB=[(g8(-8),0),(g8(-7),1),(g8(-6),2),(g8(-5),3)]; WB=[(K['r3'],0),(K['big'],1),(q(10.668),2)]; STROBE=(1,2)   # card switches: (time, variant)
def title(x,t):
    u=t-x['a']; t0,j=[b for b in TB if b[0]<=t+1e-6][-1]; d=t-t0; p=math.exp(-d*13)
    sh=('stare',x['a'],x['b'],[(x['a'],24.92),(x['b'],26.1)],[(24.9,.59,.50,.745),(25.2,.53,.50,.745),(26.2,.50,.50,.68)],D(bg=1,gain=1.65,bl=.035))
    c,m,M,i,ts,e=base(sh,t,False); g=grade(c,m,**sh[5]); mm=soft(m)
    s=1+.10*p; rot=u*26+30*p*(-1)**j; col=np.zeros_like(c); ov=Ov()
    if j==0:   # black, ornament ring
        bgd=.95*ring(rot,.80*s,.5,.46)*ss(0,.08,u)+.25*filaments(31,t*1.2,3); red=0
    elif j==1: # deep red card, black name
        T=tlayer('ТОҚТАР',335,.5,.40,s); bgd=.42*(1-T)*(1-.35*ring(rot,1.15*s,.5,.46)); red=1
    elif j==2: # white card
        T=tlayer('ТОҚТАР',335,.5,.40,s); bgd=.93*(1-T); red=0
    else:      # black with light shafts through the name
        T=tlayer('ТОҚТАР',335,.5,.40,s); bgd=T*.95+.16*rays(T,.5,.40,.3)*(1-T)+.35*ring(rot,1.15*s,.5,.46)*(1-T); red=0
    if red: col[...,2]=.62;col[...,1]=.06;col[...,0]=.05
    bgd=bgd*(1+.9*p); shd=blur(mm,40); bgd=bgd*(1-.45*shd*(1-mm)); rim=np.clip(blur(1-mm,8)*mm*1.8,0,1)
    g=bgd*(1-mm)+(g*(1+.5*p)+.35*rim)*mm; cc=col*(1-mm[...,None])+c*mm[...,None]
    satm=(1.5 if red else 0)*(1-mm)+(.8 if j!=2 else 0.)*mm
    ov.text(W/2,H*.93,scr('ЕРКЕБҰЛАН ТОҚТАР',min(1,u/.45),1,t),40,'InterDisplay-SemiBold.otf',(255,255,255) if j!=2 else RED,ss(0,.06,u),ls=.42)
    if t>=x['b']-TD: g,cc=[trans(z,'fish',1-(x['b']-t)/TD,0,t,True) for z in(g,cc)]
    if u<TD: g,cc=[trans(z,'whip',1-(u+.008)/TD,-20,t,False) for z in(g,cc)]
    return g,cc,satm,ov,10*p,1.
def winner(x,t):
    t0,j=[b for b in WB if b[0]<=t+1e-6][-1]; d=t-t0; p=math.exp(-d*10); u=t-x['a']
    sh=('win',x['a'],x['b'],[(x['a'],46.2),(x['b'],47.35)],[(45.9,.49,.42,1.),(46.5,.49,.415,.95),(47.6,.47,.405,.78)],D(bg=1,gain=1.6))
    c,m,M,i,ts,e=base(sh,t); g=grade(c,m,**sh[5]); mm=soft(m); s=1+.12*p; X,Y=YX[1],YX[0]; ov=Ov(); col=np.zeros_like(c)
    T=tlayer('ТОҚТАР',335,.5,.44,s); glow=np.exp(-((X/W-.5)**2/.12+(Y/H-.42)**2/.09))
    if j==0: bgd=.55*glow+.9*ring(u*30,1.12*s,.5,.42)+.8*dust(u,71)+.7*rays(glow*.7+dust(u,71,160),.5,.42,.4)
    elif j==1: bgd=T*.95+(1-T)*(.2*rays(T,.5,.42,.25)+.16*glow+.6*dust(u,71)); 
    else: bgd=.42*(1-T)*(.6+.6*glow)+.0; col[...,2]=.62;col[...,1]=.06;col[...,0]=.05
    if j==1: bgd=shock(bgd,d,.5,.42,90)
    bgd=bgd*(1+.9*p); rim=np.clip(blur(1-mm,9)*mm*2,0,1); g=bgd*(1-mm)+(g*(1+.4*p)+.5*rim)*mm; cc=col*(1-mm[...,None])+c*mm[...,None]
    if j==1 and d<.034: g=1-np.clip(g,0,1) if d<.016 else g+.6
    ov.line((W*.06,H*.93),(W*.06+W*.88*ss(.05,.5,u),H*.93),a=.5); ov.text(W*.06,H*.957,scr('ЕРКЕБҰЛАН ТОҚТАР',min(1,u*2.2),5,t),20,'Inter-SemiBold.otf',ls=.15,anchor='l'); ov.text(W*.83,H*.957,'ҚАЗАҚСТАН',20,'Inter-SemiBold.otf',ls=.15,anchor='l')
    we=t>=x['b']-TD
    if we: g,cc=[trans(z,'whip',1-(x['b']-t)/TD,0,t,True) for z in(g,cc)]
    return g,cc,1.2 if we else (1.5*(1-mm) if j==2 else 0)+.85*mm,ov,(14 if j==1 else 7)*p,1.
def split3(x,t):
    o=np.zeros((H,W),f32); cc=np.zeros((H,W,3),f32); ov=Ov(); gp=8; u=t-x['a']; hs=[x['a'],q(6.628),g8(5)]
    T=[('hook6',26.62,.5,.45,.27,W//3,'01  ЖЫЛДАМДЫҚ'),('hood',13.55,.52,.45,.27,W//3,'02  СЕНІМ'),('belt',32.5,.50,.42,.30,W//3,'03  ЖЕҢІС')]
    b0,_,_=src('hook6',26.62+u*.55); z0=1.34+.1*u; b0=cv2.resize(b0,(1920,1080)); b0=cv2.warpAffine(b0,np.array([[z0,0,W/2-z0*960],[0,z0,H/2-z0*560]]),(W,H)); o=.55*grade(b0,np.ones((H,W),f32),bg=1,gain=1.7,bl=.03)*(1+2*math.exp(-u*20))
    for n,(k,ts,cx,cy,z,w,lab) in enumerate(T):
        d=t-hs[n]+.012
        if d<0: continue
        w-=gp//2; im,_,_=src(k,ts+u*.55); hh,ww=im.shape[:2]; f=math.exp(-d*14); sc=H/hh*(1.02+.10*u+.22*f); M=np.array([[sc,0,w/2-sc*cx*ww],[0,sc,H/2-sc*max(min(cy,.5),.5)*hh]])
        c=cv2.warpAffine(im,M,(w,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); full=np.zeros((H,W,3),f32); full[:,:w]=c
        g=grade(full,np.ones((H,W),f32),bg=1,gain=1.7,bl=.03)[:,:w]*(1+1.6*f); off=int((1-min(1,d/.1))**3*H*(1 if n%2 else -1)); X=n*(W//3)+gp//4
        ya,yb=max(0,off),min(H,H+off); o[ya:yb,X:X+w]=g[ya-off:yb-off]; cc[ya:yb,X:X+w]=c[ya-off:yb-off]
        ov.text(X+20,34,scr(lab,min(1,d*5),n,t),22,MONO,RED,ss(0,.05,d),anchor='l')
    if x['b']-t<TD: o,cc=[trans(z,'fish',1-(x['b']-t)/TD,0,t,True) for z in(o,cc)]
    return o,cc,.8,ov,8*math.exp(-min([t-h for h in hs if h<=t+.02] or [1])*14),1.
def generic(x,t):
    k=x['k']; sh=cam(x); c,m,M,i,ts,e=base(sh,t,x['h'] is not None); g=grade(c,m,**x['gr']); u=t-x['a']; v=x['b']-t; ov=Ov(); fx=x.get('fx')
    sat=.45+.45*blur(m,8) if x['gr'].get('bg',1)<1 else .85; ca=0; tint=1.
    if x.get('mono'): sat=0; g=g*(1+1.3*math.exp(-u*22))
    P=pts(k,i,M) if (x['h'] or fx) and os.path.exists(f'{WD}/fr/{k}/0001.json') else []
    for h in [h for h in (x['h'],x.get('h2')) if h]:
        d=t-h; hx=x.get('cx',.5)
        if 0<=d+1e-6 and d<.4 and not(h==x['h'] and x.get('h2') and t>=x['h2']-1e-6):
            f=int(round(d*60)); ca=16*math.exp(-d*12)
            if x.get('soft') and f<3: g=shock(g*(1.5-.06*f),d,hx,.42); sat=sat*.6
            elif f==0: g=1-thr(g,.34); sat=0; tint=0         # impact frame: white-hot silhouette
            elif f in STROBE: g=thr(g,.34); sat=0; tint=0
            else:
                g=shock(g*(1+.32*math.exp(-(d-.05)*12)),d,hx,.42); g=g+.32*rays(g,hx,.42,.7)*math.exp(-d*5)
                g=streaks(g,int(h*100),x.get('ang',0)*.3-8,d*1.5,n=int(80*math.exp(-d*2)),k=.9*math.exp(-d*3)); sat=sat*ss(.03,.16,d)
                g=g+.55*dust(d,int(h*100)+1,200,hx,.42)*math.exp(-d*3.5)
        elif x.get('trk') and -.24<d<0 and P:
            q_=[p for p in P if sum(z is not None for z in p)>5]
            if q_: track(ov,min(q_,key=lambda p:np.mean([z[0] for z in p if z])),t,ss(-.24,-.18,d),joints=(0,5,6,7,8,9,10))
    if fx=='eye':
        g=g*ss(-.02,.28,u)*(.9+.12*math.sin(t*40)); lb=int(H*.5*(1-ss(0,.4,u)*.80)); g[:lb]=0; g[H-lb:]=0
        if t>=q(.60): g=g*(1+.8*math.exp(-(t-q(.60))*12)); 
    elif fx=='electric': g=g*(1+.35*math.exp(-u*14))+.9*filaments(21,t*1.6,3)*blur(np.clip(1-m,0,1)*blur(m,60)*2,8)*(.3+.7*ss(.05,.35,u))
    elif fx=='ring': g=g*(1+.9*math.exp(-u*14))+.55*ring(t*40,1.0+.1*math.exp(-u*12),.5,.5)*(1-ss(.16,.42,blur(np.clip(g,0,1),14)))
    elif fx in('scrib','scrib2'):
        inv=int(u*60+.5)//5%2; o=thr(g,.34)
        kf=[(57,.58,.375),(58,.60,.37)] if fx=='scrib' else [(77.7,.62,.30),(78.4,.60,.30)]; hx,hy=interp(kf,ts); cc=(M[0]@[hx*1080,hy*1920,1],M[1]@[hx*1080,hy*1920,1])
        n=int(12+80*u); scribble(o,cc,270,t,0.,2,n=n,wild=0); scribble(o,cc,390,t,1.,1,n=n,wild=9); g=(1-o)*.96 if inv else o; sat=0;tint=.4
    elif fx=='rays': g=g*(1+.8*math.exp(-u*14))+1.1*rays(g,.5,.25,.42)
    elif fx=='neg': g=np.clip(1-g*1.1,0,1) if u<.034 else thr(g,.34) if u<.1 else g; sat=0
    elif fx=='pos': g=g*(1+1.8*math.exp(-u*20)); ca=8*math.exp(-u*14)
    elif fx=='raysub':
        mm=soft(m); g=g*(.5+.5*mm)+(1-mm)*(.5*dust(u,91)+.45*ring(t*40,1.1,.5,.42))*(1-.8*ss(.2,.5,g)); g=g*(1+.6*math.exp(-u*14))
    elif fx=='final':
        z=1+.10*(1-math.exp(-u*5))+.10*math.exp(-u*16); MM=np.array([[z,0,W/2*(1-z)],[0,z,H*.45*(1-z)]]); g=cv2.warpAffine(g,MM,(W,H),borderMode=cv2.BORDER_REFLECT); c=cv2.warpAffine(c,MM,(W,H),borderMode=cv2.BORDER_REFLECT)
        f=int(round(u*60)); ca=16*math.exp(-u*10)
        if f==0: g=1-thr(g,.4); sat=0
        elif f<3: g=thr(g,.4); sat=0
        else: g=shock(g*(1+1.1*math.exp(-u*10)),u,.5,.4,70); g=g+.7*rays(g,.5,.25,.6)*math.exp(-u*2)
        if .28<u<.33 and not x.get('soft'): g=1-np.clip(g,0,1);sat=0
    g=edges(g,x,t)
    if v<TD or u<TD: c=edges(c,x,t)
    if ov is not None and v<TD: ov=Ov()
    return g,c,sat,ov,ca,tint
def endcard2(t):
    u=t-C[-1]['b']; ov=Ov(); a=ss(0,.05,u)*(1-ss(.52,.68,u)); g=np.zeros((H,W),f32)
    ov.text(W/2,H/2,scr('ЕРКЕБҰЛАН ТОҚТАР',min(1,u/.22) if u<.48 else max(0,1-(u-.48)/.2),9,t),30,'Inter-SemiBold.otf',a=a,ls=.3)
    if u<.2: g=streaks(g,14,0,u*3,n=40,k=.8*(1-u/.2))
    return finish2(g+.28*ring(t*30,.55,.5,.5)*a,t,None,0,ov.arr())
def render(n):
    t=n/FPS
    if t>=C[-1]['b']-1e-6: return endcard2(t)
    x=[c for c in C if c['a']<=t+1e-6][-1]
    g,c,sat,ov,ca,tint=dict(title=title,win=winner,split=split3).get(x['k'],generic)(x,t)
    return finish2(np.asarray(g,f32),t,c,sat,ov.arr(),ca,tint)
if __name__=='__main__':
    if sys.argv[2]=='sheet':
        t0,t1,st=map(float,sys.argv[3:6]); im=[]
        for t in np.arange(t0,t1,st):
            n=int(round(t*FPS)); f=cv2.resize((render(n)*255).astype(np.uint8),(480,360),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{n/FPS:.3f}',(4,18),0,.55,(0,255,255),1); im.append(f)
        while len(im)%4: im.append(np.zeros_like(im[0]))
        cv2.imwrite(sys.argv[6],np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]))
    else:
        p,qn=int(sys.argv[2]),int(sys.argv[3]); os.makedirs(f'{WD}/out2',exist_ok=True)
        for n in range(N*p//qn,N*(p+1)//qn): cv2.imwrite(f'{WD}/out2/{n:05d}.jpg',(render(n)*255+.5).astype(np.uint8),[1,97])
