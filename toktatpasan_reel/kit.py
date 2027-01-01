"""Инструменты: кадры+маски, буквы, формы, фактуры, постобработка."""
import os, math, random, functools
import cv2, numpy as np, skia
cv2.setNumThreads(1)
WORK=os.environ.get('WORK','work'); HERE=os.path.dirname(os.path.abspath(__file__))
W,H,FPS=1080,1440,30
BEAT,PH=.58825,.42
YEL,RED,BLU,WHT,BLK=0xFFF7D417,0xFFD2060F,0xFF0A1EE0,0xFFFFFFFF,0xFF070707
OFF={1:2.79,2:1.83,3:5.14,4:5.19}      # время песни, на котором начинается каждый дубль
REP=18.82                               # сдвиг второго припева относительно первого
SFPS={1:30000/1001,2:30000/1001,3:30,4:30}
TF={k:skia.Typeface.MakeFromFile(f'{HERE}/fonts/{k}.ttf') for k in('Inter','Caveat','Oswald','Lobster')}
AL={n:np.load(f'{WORK}/m/a{n}.npy',mmap_mode='r') for n in OFF}
HEAD={n:np.load(f'{WORK}/m/h{n}.npy') for n in OFF}
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def eo(x,p=3): return 1-(1-cl(x))**p
def back(x,s=1.5): x=cl(x)-1; return 1+x*x*((s+1)*x+s)
def pulse(t,d=.1): return math.exp(-((t-PH)%BEAT)/d)
def P(col,**k):
    p=skia.Paint(Color=col,AntiAlias=True)
    if k.get('stroke'): p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(k['stroke']); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    if k.get('blur'): p.setImageFilter(skia.ImageFilters.Blur(k['blur'],k['blur']))
    if 'a' in k: p.setAlphaf(k['a'])
    return p

# ---------- исходники ----------
def idx(n,t,rep=False): return int(cl(round((t-OFF[n]-(REP if rep else 0))*SFPS[n]),0,len(HEAD[n])-1))
@functools.lru_cache(10)
def raw(n,i):
    f=cv2.cvtColor(cv2.imread(f'{WORK}/f/{n}/{i+1:04d}.jpg'),cv2.COLOR_BGR2RGB)
    a=cv2.resize(np.asarray(AL[n][min(i,len(AL[n])-1)]),(1280,960),interpolation=cv2.INTER_CUBIC)
    a=np.clip((a.astype(np.float32)-25)*(255/215),0,255).astype(np.uint8)
    return f,a
def lut(pts): return np.interp(np.arange(256),[p[0] for p in pts],[p[1] for p in pts]).astype(np.uint8)
CON=lut([(0,0),(60,42),(128,138),(200,226),(255,255)]); HARD=lut([(0,0),(40,10),(110,96),(180,176),(235,232),(255,248)])
def gray(f,hard=True):
    g=cv2.addWeighted(f[...,0],.25,f[...,1],.75,0)      # свет красный: рельеф лица живёт в G
    lo,hi=np.percentile(g[::8,::8],(2,99.7)); g=np.clip((g.astype(np.float32)-lo)*255/(hi-lo+1),0,255).astype(np.uint8)
    return (HARD if hard else CON)[g]
def duo(g,a,b): 
    a,b=np.array(a,np.float32),np.array(b,np.float32); L=(a+(b-a)*(np.arange(256)[:,None]/255)).astype(np.uint8); return L[g]
@functools.lru_cache(24)
def graded(n,i,mode):
    f,a=raw(n,i)
    if mode=='film':
        x=f.astype(np.float32)
        if n<3:                                       # убираем пересвет красного на коже
            l=x@np.array([.3,.55,.15],np.float32); x=l[...,None]+(x-l[...,None])*.66; x*=np.array([1.2,1.24,1.18],np.float32)
        else: l=x@np.array([.3,.55,.15],np.float32); x=l[...,None]+(x-l[...,None])*.78; x*=np.array([1.,1.06,1.08],np.float32)
        return CON[np.clip(x*1.06,0,255).astype(np.uint8)]
    if mode=='bw': return cv2.cvtColor(gray(f),cv2.COLOR_GRAY2RGB)
    if mode=='pink': return duo(gray(f),(40,0,15),(255,150,165))
    if mode=='green': return duo(gray(f),(0,22,20),(150,225,200))
    if mode=='red': return duo(gray(f),(20,0,0),(235,20,25))
def img(a): return skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType)
def rgba(rgb,a=None):
    o=np.empty(rgb.shape[:2]+(4,),np.uint8); o[...,:3]=rgb; o[...,3]=255 if a is None else a; return o
@functools.lru_cache(16)
def cut(n,i,mode): return img(rgba(graded(n,i,mode),raw(n,i)[1]))
@functools.lru_cache(16)
def mask(n,i,col,grow=0):
    a=raw(n,i)[1]
    if grow: a=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(2,(grow*2+1,)*2)),(3,3),0)
    return img(rgba(np.full((960,1280,3),[(col>>16)&255,(col>>8)&255,col&255],np.uint8),a))
@functools.lru_cache(8)
def room(n,i,mode,dim,blur):
    f=graded(n,i,mode); a=raw(n,i)[1]
    if blur:                                          # фон без ореола от человека
        s=cv2.resize(f,(320,240)).astype(np.float32); m=(255-cv2.dilate(cv2.resize(a,(320,240)),np.ones((7,7))))[...,None].astype(np.float32)/255
        k=(0,0); s=cv2.GaussianBlur(s*m,k,blur)/(cv2.GaussianBlur(m,k,blur)[...,None]+.02); f=cv2.resize(np.clip(s,0,255),(1280,960)).astype(np.uint8)
    f=f.astype(np.float32)*dim
    if mode=='film' and n<3: f*=np.array([.62,.95,1.0],np.float32)   # холодный фон против тёплой кожи
    return img(rgba(np.clip(f,0,255).astype(np.uint8)))
SAMP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kNone)
def cam(n,i,x,y,s,cover=True,rot=0):
    """Ставит голову в точку (x,y); cover не даёт краю исходника попасть в кадр."""
    hx,hy=HEAD[n][i]; tx,ty=x-hx*s,y-hy*s
    if cover: s=max(s,1.5); tx,ty=x-hx*s,y-hy*s; tx=min(0,max(W-1280*s,tx)); ty=min(0,max(H-960*s,ty))
    else:
        ty=max(ty,H-960*s)
        if 1280*s>=W and cover is not None: tx=min(0,max(W-1280*s,tx))
    m=skia.Matrix(); m.setScaleTranslate(s,s,tx,ty)
    if rot: m.postRotate(rot,W/2,H*.6)
    return m
def put(c,im,m,p=None): c.save(); c.concat(m); c.drawImage(im,0,0,SAMP,p); c.restore()

# ---------- фактуры ----------
def noise(seed,sc,w=W,h=H):
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); tot=0
    for s,a in sc: o+=a*cv2.resize(r.random((max(2,h//s+2),max(2,w//s+2)),np.float32),(w,h),interpolation=cv2.INTER_CUBIC); tot+=a
    return o/tot
@functools.lru_cache(None)
def paper(col,amt=.35,seed=1):
    n=noise(seed,[(2,1),(5,.8),(40,.5),(300,.8)]); n=1+(n-n.mean())*amt*3
    yy,xx=np.mgrid[0:H,0:W]; v=1-.45*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H)-.25,0,1)
    b=np.array([(col>>16)&255,(col>>8)&255,col&255],np.float32); return img(rgba(np.clip(b*(n*v)[...,None],0,255).astype(np.uint8)))
@functools.lru_cache(None)
def fog(seed=3,cx=.5,cy=.42,hi=215):
    n=noise(seed,[(260,1),(120,.6),(40,.25),(3,.12)]); yy,xx=np.mgrid[0:H,0:W]
    g=np.exp(-(((xx/W-cx)/.42)**2+((yy/H-cy)/.36)**2)); v=np.clip(g*(.45+n*1.1)*hi,6,240).astype(np.uint8); return img(rgba(np.repeat(v[...,None],3,2)))
GR=[np.random.default_rng(k).normal(0,1,(H//2,W//2)).astype(np.float32) for k in range(6)]; GR=[cv2.resize(g,(W,H)) for g in GR]
_y,_x=np.mgrid[0:H,0:W].astype(np.float32); VIG=(1-.5*np.clip(np.hypot((_x-W/2)/(W*.75),(_y-H/2)/(H*.72))-.45,0,1)**1.2)[...,None].astype(np.float32)
DOT=(np.sin((_x+_y)*math.pi/5)*np.sin((_x-_y)*math.pi/5)).astype(np.float32)

# ---------- формы ----------
def poly(pts):
    p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); return p
def star(c,x,y,r,col,n=7,seed=0,rot=0,inner=.38,blur=0):
    R=random.Random(seed); pts=[]
    for k in range(n*2):
        a=rot+math.pi*k/n+R.uniform(-.1,.1); q=r*(R.uniform(.72,1.15) if k%2==0 else inner*R.uniform(.85,1.1)); pts.append((x+q*math.cos(a),y+q*math.sin(a)))
    c.drawPath(poly(pts),P(col,blur=blur))
def aster(c,x,y,r,col,rot=0,arms=5):
    c.save(); c.translate(x,y); c.rotate(rot)
    for k in range(arms): c.drawPath(poly([(-r*.13,0),(r*.13,0),(r*.27,-r),(-r*.27,-r)]),P(col)); c.rotate(360/arms)
    c.drawCircle(0,0,r*.2,P(col)); c.restore()
def shards(c,t,x,y,rx,ry,col=RED,n=7,seed=0,a=1.,hz=8):
    """Рваные красные росчерки вокруг фигуры, как в клипе BAD."""
    R=random.Random(seed*999+int(t*hz))
    for k in range(n):
        g=2*math.pi*(k+R.uniform(-.3,.3))/n; px,py=x+rx*math.cos(g),y+ry*math.sin(g); pts=[(px,py)]; d=g+R.choice((-1,1))*R.uniform(.9,1.6)
        for _ in range(R.choice((1,2,2))): L=R.uniform(70,230); px+=L*math.cos(d); py+=L*math.sin(d); pts.append((px,py)); d+=R.choice((-1,1))*R.uniform(1.7,2.5)
        th=R.uniform(22,46); bk=[(u+th*R.uniform(.2,1),v+th*R.uniform(.2,1.4)) for u,v in pts[1:-1]][::-1]
        c.drawPath(poly(pts+bk if bk else pts+[(pts[0][0]+th,pts[0][1]+th*1.5)]),P(col,a=a,blur=R.choice((0,0,3))))
def blob(c,p,col,seed=0,rev=False):
    """Вайп бумажной заливкой: p 0..1 закрывает кадр."""
    if p<=0: return
    R=random.Random(seed); h=H*1.25*p; pts=[(-20,H+20)]+[(W*k/5,H-h*R.uniform(.72,1.2)) for k in range(6)]+[(W+20,H+20)]
    if rev: pts=[(x,H-y) for x,y in pts]
    c.drawPath(poly(pts),P(col))
def xs(c,x,y,s,seed=0,col=WHT,cols=8,rows=5,dens=.5):
    R=random.Random(seed)
    for j in range(rows):
        for i in range(cols):
            if R.random()<dens:
                u,v=x+i*s,y+j*s; k=s*.34; c.drawLine(u-k,v-k,u+k,v+k,P(col,stroke=s*.24)); c.drawLine(u-k,v+k,u+k,v-k,P(col,stroke=s*.24))
def arrow(c,t,t0,pts,col=WHT,w=11):
    q=eo((t-t0)/.4); 
    if q<=0: return
    p=skia.Path(); p.moveTo(*pts[0]); p.cubicTo(*pts[1],*pts[2],*pts[3]); m=skia.PathMeasure(p,False); L=m.getLength(); d=skia.Path(); m.getSegment(0,L*q,d,True); c.drawPath(d,P(col,stroke=w))
    if q>.9:
        (x,y),(u,v)=pts[3],pts[2]; a=math.atan2(y-v,x-u)
        for s in(-1,1): c.drawLine(x,y,x-52*math.cos(a+s*.55),y-52*math.sin(a+s*.55),P(col,stroke=w))

# ---------- буквы ----------
def layout(txt,font,w=None,size=None,track=None):
    track={'Inter':.955,'Oswald':.99}.get(font,1) if track is None else track
    f=skia.Font(TF[font],100); ad=[x*track for x in f.getWidths(f.textToGlyphs(txt))]; tot=sum(ad); size=size or w/tot*100; k=size/100
    f=skia.Font(TF[font],size); f.setSubpixel(True); xs_=[]; x=0
    for a in ad: xs_.append((x+a/2)*k); x+=a
    return f,size,tot*k,xs_,[a*k for a in ad]
def word(c,t,txt,on,x,y,w=None,size=None,font='Inter',col=WHT,rot=0,anim='fly',seed=0,line=0,sh=0,off=None,wob=1.,sy=1.,track=None):
    """x — центр, y — базовая линия, w — ширина слова. Буквы долетают к моменту, когда слово звучит."""
    f,size,tot,cx,ad=layout(txt,font,w,size,track); R=random.Random(hash((txt,seed)) if False else sum(map(ord,txt))*31+seed); n=len(txt); st=min(.035,.24/max(1,n)); J=random.Random(seed+int(t*12)*77)
    c.save(); c.translate(x,y); c.rotate(rot)
    for i,ch in enumerate(txt):
        r=[R.uniform(-1,1) for _ in range(5)]; jr,jx,jy=(J.uniform(-1,1)*wob for _ in range(3)); dur={'fly':.36,'pop':.2,'drop':.28,'fade':.16}[anim]
        q=(t-(on-dur*.55)-i*st)/dur
        if q<=0 or ch==' ': continue
        e=back(q,1.2) if anim=='pop' else eo(q,3.4); g=1-e; px=cx[i]-tot/2; py=0; an=jr*.9; s=1; al=cl(q*3)
        if anim=='fly': px+=r[0]*520*g; py+=r[1]*420*g; an+=r[2]*130*g; s=1+g*.7
        elif anim=='pop': s=max(.01,e)
        elif anim=='drop': py-=g*360; an+=r[2]*25*g
        if off and t>off+i*.05: z=(t-off-i*.05); py+=1500*z*z*1.6; an+=r[2]*240*z; px+=r[0]*160*z
        c.save(); c.translate(px+jx*.9,py+jy*.9); c.translate(0,-size*.35); c.rotate(an); c.scale(s,s*sy); c.translate(-ad[i]/2,size*.35)
        if sh: c.drawString(ch,sh,sh,f,P(BLK,a=.55*al,blur=sh*.6))
        if line: c.drawString(ch,0,0,f,P(BLK,stroke=line,a=al))
        c.drawString(ch,0,0,f,P(col,a=al)); c.restore()
    c.restore()
def band(c,t,y,h,col,txt,tcol,amp=26,sp=260,ph=0,rot=0,font='Oswald'):
    """Волнистая лента с бегущим текстом."""
    wv=lambda x: amp*math.sin(x/270+t*2.2+ph); c.save(); c.translate(W/2,y); c.rotate(rot); c.translate(-W/2,0); X=range(-120,W+160,40)
    c.drawPath(poly([(x,wv(x)-h/2) for x in X]+[(x,wv(x)+h/2) for x in reversed(X)]),P(col)); s=h*.86; f,_,tot,cx,ad=layout(txt+'  ',font,size=s); o=(t*sp)%tot if sp>0 else -((-t*sp)%tot)
    for k in range(-2,int(W/tot)+4):
        for i,ch in enumerate(txt):
            u=k*tot+cx[i]-o
            if -200<u<W+200: c.save(); c.translate(u,wv(u)+h*.315); c.rotate(math.degrees(math.atan(amp/270*math.cos(u/270+t*2.2+ph)))); c.drawString(ch,-ad[i]/2,0,f,P(tcol)); c.restore()
    c.restore()

# ---------- финальная обработка ----------
def post(a,t,bw=0,blur=0,ang=0,zoom=0,edge=0,inv=0,flash=0,fade=0,grain=7):
    k=int(t*FPS+.5)
    if blur>=3:
        K=int(blur)|1; ker=np.zeros((K,K),np.float32); ker[K//2]=1/K
        if ang: ker=cv2.warpAffine(ker,cv2.getRotationMatrix2D((K//2,K//2),ang,1),(K,K)); ker/=ker.sum()
        a=cv2.filter2D(a,-1,ker)
    if zoom:
        s=cv2.resize(a,(W//2,H//2)); acc=np.zeros(s.shape,np.float32)
        for j in range(12): acc+=cv2.warpAffine(s,cv2.getRotationMatrix2D((W/4,H/4.6),0,1+zoom*j/12),(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
        a=cv2.resize((acc/12).astype(np.uint8),(W,H))
    if edge:
        g=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),(5,5),0); e=np.abs(cv2.Laplacian(g,cv2.CV_32F,ksize=5)); e=np.clip(e*.5,0,190); a=np.clip(np.stack([246-e,246-e*.75,246-e*.8],2),0,255).astype(np.uint8)
    if inv: a=255-a
    x=a.astype(np.float32)
    if bw: x+=(DOT*(15*bw))[...,None]
    x=x*VIG+(GR[(k//2)%6]*grain)[...,None]
    if flash: x+=(255-x)*flash
    if fade: x*=1-fade
    return np.clip(x,0,255).astype(np.uint8)
