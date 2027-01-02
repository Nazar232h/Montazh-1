"""Tiny 2.5D kinetic-typography compositor: textured planes + camera + motion blur."""
import cv2, numpy as np, math, os, glob
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
W,H,F,FPS=1440,1080,1400.,30
S=os.environ.get("KK_WORK","/tmp/claude-0/s/585546403421/scratchpad")
cv2.setNumThreads(1)
def rgb(h): return (int(h[1:3],16),int(h[3:5],16),int(h[5:7],16))
CREAM,INK,RED,NAVY,YEL,SKY,GOLD,DRED,ORG="#EFEAE0","#14110F","#D63A12","#0B1B52","#F2A81D","#0FA3C7","#FFC91F","#8E160C","#FF7A1A"
clamp=lambda x,a=0.,b=1.:max(a,min(b,x))
def expo(u): u=clamp(u); return 1-2**(-10*u) if u<1 else 1.
def back(u,s=1.9): u=clamp(u)-1; return u*u*((s+1)*u+s)+1
def smooth(u): u=clamp(u); return u*u*(3-2*u)

# ---------- textures (premultiplied BGRA uint8) ----------
def premul(pil):
    a=np.asarray(pil.convert("RGBA")).astype(np.float32); al=a[...,3:]/255
    return np.dstack([a[...,2::-1]*al,a[...,3]]).round().astype(np.uint8)
@lru_cache(None)
def font(sz,name="Oswald",wg=700):
    f=ImageFont.truetype(f"{S}/fonts/{name}.ttf",sz)
    try: f.set_variation_by_axes([wg])
    except OSError: pass                                  # static font
    return f
def fit(text,w,name="Oswald",wg=700): return int(200*w/font(200,name,wg).getlength(text))
@lru_cache(600)
def glyph(ch,sz,col,style,sy,name,wg):
    f=font(sz,name,wg); p=int(sz*(.42 if style=="glow" else .12))+6
    w=int(f.getlength(ch))+2*p; asc,desc=f.getmetrics(); h=asc+desc+2*p
    im=Image.new("L",(w,h)); d=ImageDraw.Draw(im)
    if style=="line":
        o=Image.new("L",(w,h)); k=max(2,sz//60); ImageDraw.Draw(o).text((p,p),ch,font=f,fill=255,stroke_width=k)
        d.text((p,p),ch,font=f,fill=255); m=np.asarray(o).astype(int)-np.asarray(im); m=m.clip(0,255).astype(np.uint8)
    else: d.text((p,p),ch,font=f,fill=255); m=np.asarray(im)
    c=np.array(rgb(col)[::-1],np.float32); a=m.astype(np.float32)/255
    if style=="glow":
        g=np.maximum(cv2.GaussianBlur(a,(0,0),sz*.1)*.75,cv2.GaussianBlur(a,(0,0),sz*.035)*.8)
        out=np.dstack([c*a[...,None]+c*(g*(1-a))[...,None], (a+g*(1-a)*.55)*255])
    elif style=="shadow":
        k=max(4,sz//28); sh=cv2.GaussianBlur(np.roll(a,(k,k),(0,1)),(0,0),k*.7)*.5
        al=a+sh*(1-a); out=np.dstack([c*a[...,None],al*255])
    else: out=np.dstack([c*a[...,None],a*255])
    out=out.clip(0,255).astype(np.uint8)
    if sy!=1: out=cv2.resize(out,(w,int(h*sy)),interpolation=cv2.INTER_CUBIC)
    cap=f.getbbox("Н"); cy=(p+(cap[1]+cap[3])/2)*sy     # vertical centre of cap height
    return out,w/2,cy
@lru_cache(None)
def phrase(text,sz,col,name,wg,bold,style):              # whole word as one texture: keeps joined handwriting intact
    f=font(sz,name,wg); p=int(sz*.45); w=int(f.getlength(text))+2*p; a_,d_=f.getmetrics(); h=a_+d_+2*p
    im=Image.new("L",(w,h)); ImageDraw.Draw(im).text((p,p),text,font=f,fill=255,stroke_width=bold)
    a=np.asarray(im).astype(np.float32)/255; c=np.array(rgb(col)[::-1],np.float32)
    if style=="glow": g=np.maximum(cv2.GaussianBlur(a,(0,0),sz*.09)*.9,cv2.GaussianBlur(a,(0,0),sz*.03)*.7); o=np.dstack([c*(a+g*(1-a))[...,None],(a+g*(1-a)*.5)*255])
    elif style=="shadow": sh=cv2.GaussianBlur(np.roll(a,(5,5),(0,1)),(0,0),5)*.6; o=np.dstack([c*a[...,None],(a+sh*(1-a))*255])
    else: o=np.dstack([c*a[...,None],a*255])
    b=f.getbbox("н"); return o.clip(0,255).astype(np.uint8),w/2,p+(b[1]+b[3])/2
@lru_cache(90)
def man(clip,i,style,flip=False):
    n=len(glob.glob(f"{S}/cut/{clip}/*.webp")); i=max(0,min(n-1,i))
    im=cv2.imread(f"{S}/cut/{clip}/{i:04d}.webp",-1)
    if flip: im=im[:,::-1]
    im=cv2.resize(im,(1440,810),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a=np.clip((im[...,3]/255-.06)/.88,0,1); c=im[...,:3]/255
    c=np.clip(c+.7*(c-cv2.GaussianBlur(c,(0,0),2.2)),0,1); g=c@np.array([.114,.587,.299],np.float32)
    lo,hi=(.02,.88) if clip[0] in "bc" else (.03,1.02)
    con=lambda v:(lambda u:u*u*(3-2*u)*.55+u*.45)(np.clip((v-lo)/(hi-lo),0,1))
    if style=="mono": m=con(g)[...,None]; c=m*np.array([.90,.96,1.],np.float32)+(1-m)*np.array([.06,.05,.06],np.float32)
    elif style=="half":
        yy,xx=np.mgrid[:810,:1440]; q=7; u,v=(xx+yy)/q,(xx-yy)/q
        dots=(np.sin(u*np.pi/1.4)*np.sin(v*np.pi/1.4)+1)/2; m=(con(g)>dots*.85+.08).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),.8)[...,None]
        c=m*np.array([.86,.94,.97],np.float32)+(1-m)*np.array([.07,.06,.08],np.float32)
    else: m=con(c); gg=m@np.array([.114,.587,.299],np.float32); c=gg[...,None]*.35+m*.65
    if style=="dark" and clip[0]=="c": a=a*np.clip((np.arange(810)/810-.01)/.2,0,1)[:,None].astype(np.float32)   # hide the cropped hair in shadow
    P=40; a=cv2.copyMakeBorder(a,P,0,P,P,0); c=cv2.copyMakeBorder(c,P,0,P,P,0); out_a=a; out=c*a[...,None]
    if style!="dark":                                   # paper-cut outline
        k=cv2.getStructuringElement(2,(13,13)); e=cv2.GaussianBlur(cv2.dilate((a>.35).astype(np.float32),k),(0,0),1.1)
        out=out+(e*(1-a))[...,None]*np.array([.88,.94,.96],np.float32); out_a=a+e*(1-a)
    sh=np.roll(out_a,(12,16),(0,1)); sh[:12]=0; sh[:,:16]=0; sh=cv2.GaussianBlur(sh,(0,0),13)*.45
    al=out_a+sh*(1-out_a)
    return np.dstack([out*255,al*255]).clip(0,255).astype(np.uint8)
@lru_cache(None)
def heads(clip):                                         # smoothed head-centre x per frame (fraction of width)
    X=[]
    for f in sorted(glob.glob(f"{S}/cut/{clip}/*.webp")):
        a=cv2.resize(cv2.imread(f,-1)[...,3],(288,162),interpolation=cv2.INTER_AREA)>128; top=int(np.argmax(a.any(1)))
        X.append(np.nonzero(a[top:top+50])[1].mean()/288)
    X=np.pad(X,4,mode="edge"); return np.convolve(X,np.hanning(11)[1:-1]/np.hanning(11).sum(),"valid")
def ss(w,h,fn):                                          # supersampled vector sprite
    im=Image.new("RGBA",(w*2,h*2)); fn(ImageDraw.Draw(im)); return im.resize((w,h),Image.LANCZOS)
@lru_cache(None)
def sprite(kind,blur=0):
    if kind=="plane":
        def f(d):
            d.polygon([(30,250),(770,40),(300,330)],fill="#F4EBD8"); d.polygon([(300,330),(770,40),(340,460)],fill="#B9AB90")
            d.polygon([(340,460),(770,40),(430,365)],fill="#8D8068"); d.polygon([(430,365),(770,40),(620,440)],fill="#E2D6BE")
            d.line([(30,250),(770,40)],fill="#FFFFFF",width=4)
        im=ss(400,250,f)
    elif kind=="arrow": im=ss(360,200,lambda d:d.polygon([(20,130),(420,130),(420,30),(700,200),(420,370),(420,270),(20,270)],fill=GOLD))
    elif kind=="sun":
        def f(d):
            for k in range(32):
                a=k*math.pi/16; q=lambda r,o:(700+r*math.cos(a+o),700+r*math.sin(a+o))
                d.polygon([q(390,-.045),q(560,-.075),q(680,0),q(560,.075),q(390,.045)],fill=GOLD)
            d.ellipse((340,340,1060,1060),fill=GOLD)
        im=ss(700,700,f)
    elif kind=="flame":
        def f(d):
            def fl(s,col,dx,dy):
                P=[(0,-1),(.18,-.62),(.48,-.38),(.34,-.72),(.72,-.2),(.78,.3),(.5,.75),(0,.92),(-.5,.75),(-.78,.3),(-.66,-.12),(-.42,-.5),(-.36,-.1),(-.2,-.5)]
                P=np.array(P); Q=P
                for _ in range(3): Q=np.stack([.75*Q+.25*np.roll(Q,-1,0),.25*Q+.75*np.roll(Q,-1,0)],1).reshape(-1,2)
                d.polygon([(300+dx+x*s*260,420+dy+y*s*400) for x,y in Q],fill=col)
            fl(1,"#D9300A",0,0); fl(.7,"#FF7A1A",0,110); fl(.42,"#FFD23C",0,210)
        im=ss(300,420,f)
    elif kind=="plate":                                  # real beshbarmak photo, paper-cut outline + shadow
        im=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"assets/besh.png")); im=im.resize((900,int(900*im.height/im.width)),Image.LANCZOS)
        t=cv2.copyMakeBorder(premul(im),40,40,40,40,cv2.BORDER_CONSTANT).astype(np.float32); a=t[...,3]/255
        e=cv2.GaussianBlur(cv2.dilate((a>.4).astype(np.float32),cv2.getStructuringElement(2,(13,13))),(0,0),1.1)
        t[...,:3]+=(e*(1-a))[...,None]*np.array([224,240,245],np.float32); oa=a+e*(1-a)
        sh=cv2.GaussianBlur(np.roll(oa,(10,10),(0,1)),(0,0),10)*.45; t[...,3]=(oa+sh*(1-oa))*255
        return t.clip(0,255).astype(np.uint8)
    elif kind=="streak": im=ss(900,16,lambda d:[d.line([(k*18,16),(k*18+20,16)],fill=(255,255,255,int(2.2*k)),width=max(1,k//5)) for k in range(100)])
    elif kind=="dot": im=ss(24,24,lambda d:d.ellipse((8,8,40,40),fill="white"))
    t=cv2.copyMakeBorder(premul(im),40,40,40,40,0)
    return cv2.GaussianBlur(t,(0,0),blur) if blur else t

AS=os.path.join(os.path.dirname(os.path.abspath(__file__)),"assets")
@lru_cache(None)
def cut(name,style="color",part=None):                   # collage object: graded photo + paper edge + shadow
    im=np.asarray(Image.open(f"{AS}/obj/{name}.png").convert("RGBA")).astype(np.float32); H0=im.shape[0]
    if part: im=im[int(part[0]*H0):int(part[1]*H0)]
    a=im[...,3]/255; c=im[...,2::-1]/255; g=(c@np.array([.114,.587,.299],np.float32))[...,None]
    if style=="raw": return np.dstack([c*a[...,None]*255,a*255]).clip(0,255).astype(np.uint8),0
    c=np.clip((g*.3+c*.7)*1.18-.015,0,1); c=c*c*(3-2*c)*.45+c*.55
    if style=="half":
        yy,xx=np.mgrid[:im.shape[0],:im.shape[1]]; u,v=(xx+yy)/10,(xx-yy)/10; d=(np.sin(u*np.pi/1.4)*np.sin(v*np.pi/1.4)+1)/2
        m=cv2.GaussianBlur((g[...,0]>d*.85+.1).astype(np.float32),(0,0),.8)[...,None]; c=m*np.array([.86,.94,.97],np.float32)+(1-m)*.07
    P=36; B=cv2.BORDER_CONSTANT; a=cv2.copyMakeBorder(a,P,P,P,P,B); c=cv2.copyMakeBorder(c,P,P,P,P,B); o=c*a[...,None]
    e=cv2.GaussianBlur(cv2.dilate((a>.35).astype(np.float32),cv2.getStructuringElement(2,(15,15))),(0,0),1.1)
    o=o+(e*(1-a))[...,None]*np.array([.88,.94,.96],np.float32); oa=a+e*(1-a)
    sh=cv2.GaussianBlur(np.roll(oa,(14,14),(0,1)),(0,0),11)*.5
    return np.dstack([o*255,(oa+sh*(1-oa))*255]).clip(0,255).astype(np.uint8),P
@lru_cache(40)
def tvtex(clip,i):                                       # the performer inside an old TV screen
    t,P=cut("tv"); t=t.astype(np.float32); h,w=t.shape[:2]; m=man(clip,i,"dark").astype(np.float32); x=int(heads(clip)[i]*1440)+40
    bg=np.zeros((720,960,3),np.float32); bg[:]=rgb(RED)[::-1]; src=cv2.copyMakeBorder(m[40:760],0,0,500,500,cv2.BORDER_CONSTANT)[:, x+20:x+980]
    bg=bg*(1-src[...,3:]/255)+src[...,:3]; bg*=(.86+.14*np.sin(np.arange(720)*1.3))[:,None,None]; bg+=10
    q=np.float32([[172,200],[838,152],[832,630],[180,700]])+P; M=cv2.getPerspectiveTransform(np.float32([[0,0],[960,0],[960,720],[0,720]]),q)
    k=np.zeros((720,960),np.float32); cv2.rectangle(k,(60,60),(900,660),1,-1); k=(cv2.GaussianBlur(k,(0,0),38)>.16).astype(np.float32); k=cv2.warpPerspective(cv2.GaussianBlur(k,(0,0),2),M,(w,h))[...,None]
    t[...,:3]=t[...,:3]*(1-k)+(cv2.warpPerspective(bg,M,(w,h))*.92+t[...,:3]*.35)*k
    return t.clip(0,255).astype(np.uint8)
# ---------- renderer ----------
def R(rx,ry,rz):
    a,b,c=[math.radians(v) for v in (rx,ry,rz)]; ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c)
    return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
class Ctx:
    def __init__(s,t,cam): s.t=t; s.L=[]; s.cam=cam
    def plane(s,tex,pos,anchor,sc=1,rot=(0,0,0),al=1,local=(0,0,0)):
        """tex plane; anchor=(px,py) tex pixel mapped to pos; local = offset in the rotated parent frame"""
        if al<=.01: return
        h,w=tex.shape[:2]; M=R(*rot); O=np.array(pos,float)+M@np.array(local,float)
        sx,sy=(sc if isinstance(sc,tuple) else (sc,sc)); X=M[:,0]*sx; Y=M[:,1]*sy; O=O-X*anchor[0]-Y*anchor[1]
        cx,cy,cz,cr=s.cam; C=R(0,0,-cr); O=C@(O-np.array([cx,cy,cz])); X=C@X; Y=C@Y; O[2]+=F
        zs=[(O+X*u+Y*v)[2] for u in(0,w) for v in(0,h)]
        if min(zs)<60: return
        K=np.array([[F,0,W/2],[0,F,H/2],[0,0,1.]]); s.L.append((tex,K@np.stack([X,Y,O],1),al))
    def word(s,text,x,y,w,col,t0,z=0,rot=(0,0,0),anim="rise",dt=.035,d=.28,style="fill",sy=1.25,al=1,name="Oswald",wg=700,track=0,cut=0):
        if s.t<t0: return
        dt=min(dt,.07/max(1,len(text)-1)); d=min(d,.15)      # the whole word must be readable on its sung onset
        sz=fit(text,w,name,wg); f=font(sz,name,wg); L=f.getlength(text)+track*(len(text)-1)
        for i,ch in enumerate(text):
            if ch==" ": continue
            u=(s.t-t0-i*dt)/d
            if u<=0: continue
            e=expo(u); b=back(u); r=1-e; lx=f.getlength(text[:i+1])-f.getlength(ch)+track*i+f.getlength(ch)/2-L/2; ly=lz=0; sc=1.; a=clamp(u*3)
            if anim=="rise": ly=r*sz*.8
            elif anim=="drop": ly=-r*sz*1.2
            elif anim=="slam": sc=1+1.6*r; 
            elif anim=="left": lx-=r*1300
            elif anim=="right": lx+=r*1300
            elif anim=="front": lz=-1000*r
            elif anim=="pop": sc=max(.01,b)
            elif anim=="up": ly=r*1100+ -18*max(0,s.t-t0)*(i%3)
            tex,ax,ay=glyph(ch,sz,col,style,sy,name,wg)
            if cut:                                     # sliced word: halves shear apart
                k=int(ay); o=cut*expo((s.t-t0-.3)/.18)
                s.plane(tex[:k],(x,y,z),(ax,ay),sc,rot,a*al,(lx-o,ly-o*.18,lz)); s.plane(tex[k:],(x,y,z),(ax,0),sc,rot,a*al,(lx+o,ly+o*.18,lz))
            else: s.plane(tex,(x,y,z),(ax,ay),sc,rot,a*al,(lx,ly,lz))
    def script(s,text,x,y,w,col,t0,z=0,rot=(0,0,0),d=.3,name="GreatVibes",wg=700,bold=3,style="fill",al=1):
        """handwritten word that writes itself on, left to right"""
        u=(s.t-t0)/min(d,.15)
        if u<=0: return
        tex,ax,ay=phrase(text,fit(text,w,name,wg),col,name,wg,bold,style)
        if u<1.15:
            n=tex.shape[1]; e=smooth(u/1.15)*(n*1.25); m=np.clip((e-np.arange(n))/(n*.2),0,1)[None,:,None]; tex=(tex*m).astype(np.uint8)
        s.plane(tex,(x,y,z),(ax,ay),1+.12*(1-expo(u)),rot,al)
    def line(s,x,y,w,col,t0,z=0,rot=(0,0,0),th=9,d=.2):  # underline that shoots out from its left end
        u=expo((s.t-t0)/d)
        if s.t<=t0: return
        c=np.array([*rgb(col)[::-1],255],np.uint8); t=np.zeros((20,104,4),np.uint8); t[4:16,2:102]=c
        s.plane(t,(x,y,z),(2,10),(w*u/100+1e-3,th/12),rot,1,(-w/2,0,0))
    def man(s,clip,f0,x,sc,style="mono",z=0,bottom=640,fps=15,t0=0,flip=False,rot=(0,0,0),al=1,enter=None,d=.3):
        """head centre is tracked onto x; bottom edge pinned below the frame"""
        i=int(f0+max(0,s.t-t0)*fps); tex=man(clip,i,style,flip); hx=heads(clip); ax=hx[max(0,min(len(hx)-1,i))]; r=1-expo((s.t-t0)/d) if enter else 0
        if s.t<t0: return
        dx={"left":-1200,"right":1200}.get(enter,0)*r; dy=900*r if enter=="up" else 0
        s.plane(tex,(x+dx,bottom+dy,z),(40+(1-ax if flip else ax)*1440,tex.shape[0]),sc,rot,al)
    def obj(s,name,x,y,h,t0=-9,z=0,rot=(0,0,0),style="color",flip=False,pulse=0,part=None,al=1,pivot=.5):
        """object h px tall centred on (x,y); pops in on t0"""
        if s.t<t0: return
        t,P=cut(name,style,part); k=h/(t.shape[0]-2*P)*(back((s.t-t0)/.16,1.6)*.4+.6)*(1+pulse)
        s.plane(t,(x,y,z),(t.shape[1]/2,P+(t.shape[0]-2*P)*pivot),(-k if flip else k,k),rot,al)
    def spr(s,kind,x,y,sc=1,z=0,rot=(0,0,0),al=1,blur=0):
        t=sprite(kind,blur); s.plane(t,(x,y,z),(t.shape[1]/2,t.shape[0]/2),sc,rot,al)
_y,_x=np.mgrid[:H,:W].astype(np.float32); _r=np.hypot((_x-W/2)/(W/2),(_y-H/2)/(H/2))
VIG=(1-.34*np.clip(_r-.45,0,1)**1.5)[...,None]; EDGE=(np.clip((_r-.88)/.45,0,1)**1.2)[...,None]
_g=np.random.default_rng(1); GR=[cv2.GaussianBlur(_g.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*9 for _ in range(5)]
PAPER=cv2.resize(_g.normal(0,1,(H//6,W//6)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*1.6
def draw(ctx,bg):
    if isinstance(bg,str): cv=np.empty((H,W,3),np.float32); cv[:]=rgb(bg)[::-1]
    else: cv=bg
    for tex,M,al in ctx.L:
        h,w=tex.shape[:2]; p=M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]); p=p[:2]/p[2]
        x0,y0=max(0,int(p[0].min())-1),max(0,int(p[1].min())-1); x1,y1=min(W,int(p[0].max())+2),min(H,int(p[1].max())+2)
        if x1-x0<2 or y1-y0<2: continue
        o=cv2.warpPerspective(tex,np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR).astype(np.float32)
        r=cv[y0:y1,x0:x1]; r*=1-o[...,3:]*(al/255); r+=o[...,:3]*al
    return cv
def finish(cv,i,flash=0,dark=0):
    cv=(cv+PAPER)*VIG; b=cv2.resize(cv2.GaussianBlur(cv2.resize(cv,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),2.6),(W,H))
    cv=cv*(1-EDGE)+b*EDGE; cv+=GR[i%5]
    if flash: cv+=(255-cv)*flash
    if dark: cv*=1-dark
    return cv.clip(0,255).astype(np.uint8)
