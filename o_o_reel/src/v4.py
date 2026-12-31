import sys,math,subprocess,functools,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from lib import noise,shot,matte,gray,hx,ease,ss,over,F,A
FPS=24;N=504;VW,VH=1080,1920
YEL=hx('ffd91a');WHT=hx('fbf8f2');CRM=hx('efe6d8');RD=hx('c8141c');MAG=hx('c3123f');PK=hx('d2487c');TEAL=hx('1f8f7a');AQ=hx('86c4c2');BE=[.21+.4645*q for q in range(46)]
YF,XF=np.mgrid[0:VH,0:VW].astype(np.float32)
def mv(a,dx,dy): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
def up(a,w=VW,h=VH): return cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR)
CL=[up(noise(270,480,90,300+k,3).astype(np.float32)) for k in range(2)]
r_=np.random.default_rng(4);GRN=[cv2.GaussianBlur(r_.normal(0,1,(VH,VW)).astype(np.float32),(0,0),.75)*1.7 for _ in range(4)]
# wax pastel: paper tooth broken by a sideways hatch
def pastel_tex(k):
    r=np.random.default_rng(70+k);a=cv2.GaussianBlur(r.normal(0,1,(VH,VW)).astype(np.float32),(0,0),1.5);a/=a.std();b=cv2.GaussianBlur(r.normal(0,1,(VH,VW)).astype(np.float32),(0,0),sigmaX=9,sigmaY=2.4);b/=b.std();c=cv2.resize(r.normal(0,1,(48,27)).astype(np.float32),(VW,VH),interpolation=cv2.INTER_CUBIC)
    return np.clip((a*.85+b*.6+c*.5-.02)*1.15,0,1)
PT=[pastel_tex(k) for k in range(4)]
STREAK=[np.clip(.86+.16*cv2.GaussianBlur(np.random.default_rng(90+k).normal(0,1,(VH,VW)).astype(np.float32),(0,0),sigmaX=2,sigmaY=9)*6,.55,1) for k in range(3)]
@functools.lru_cache(200)
def tm(txt,fn,size,sx=1.,ls=0.):
    f=ImageFont.truetype(f'fonts/{fn}.ttf',size)
    if fn=='InterBlack':
        try: f.set_variation_by_axes([32,900])
        except Exception: pass
    x=60;im=Image.new('L',(int(size*len(txt)*1.2)+160,int(size*1.9)),0);d=ImageDraw.Draw(im)
    for ch in txt: d.text((x,size*.3),ch,font=f,fill=255);x+=d.textlength(ch,font=f)+ls*size
    a=np.asarray(im,np.float32)/255;q=np.where(a.max(0)>0)[0];p=np.where(a.max(1)>0)[0];a=a[max(p[0]-2,0):p[-1]+3,max(q[0]-2,0):q[-1]+3]
    return cv2.resize(a,None,fx=sx,fy=1) if sx!=1 else a
def word(c,txt,x,y,size,col,t,t0,fn='InterBlack',anchor='l',glow=0.,ls=-.045,rise=46,w=None,h=None,ang=0,shadow=.55,t1=None):
    """kinetic word: comes out of blur, rises, settles"""
    if t<t0: return
    p=ease((t-t0)/.22);m=tm(txt,fn,size,1.,ls)
    if w: m=cv2.resize(m,(int(w),int(h or m.shape[0]*w/m.shape[1])),interpolation=cv2.INTER_AREA)
    z=1+.10*(1-p)+.012*(t-t0);m=cv2.resize(m,None,fx=z,fy=z,interpolation=cv2.INTER_LINEAR);P=70;m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT)
    if ang: m=cv2.warpAffine(m,cv2.getRotationMatrix2D((m.shape[1]/2,m.shape[0]/2),ang,1),(m.shape[1],m.shape[0]))
    if p<.97: m=cv2.GaussianBlur(m,(0,0),max(.1,15*(1-p)))
    X=x-P if anchor=='l' else x-m.shape[1]/2 if anchor=='c' else x-m.shape[1]+P;Y=y-m.shape[0]/2+rise*(1-p)
    o=min(1,p*1.3)*(1 if t1 is None else 1-ss((t-t1)/.12))
    if shadow: over(c,np.zeros(3,np.float32),cv2.GaussianBlur(m,(0,0),13),X+3,Y+9,shadow*o)
    if glow:
        g=cv2.GaussianBlur(cv2.resize(m,None,fx=.25,fy=.25),(0,0),7);g=cv2.resize(g,(m.shape[1],m.shape[0]));over(c,col,np.clip(g*1.3,0,1),X,Y,glow*o)
    over(c,col,m,X,Y,o)
# ---- hand lettering made of strokes (unit box 0..1, y down)
def arc(cx,cy,rx,ry,a,b,n=14): return [(cx+rx*math.cos(math.radians(a+(b-a)*q/n)),cy+ry*math.sin(math.radians(a+(b-a)*q/n))) for q in range(n+1)]
LT={'А':[[(.02,1),(.44,0)],[(.42,.02),(.92,1.02)],[(.2,.66),(.76,.62)]],
'Қ':[[(.1,0),(.13,1)],[(.82,.0),(.14,.55)],[(.3,.44),(.84,.98),(.86,1.2)]],
'К':[[(.1,0),(.13,1)],[(.82,.0),(.14,.55)],[(.3,.44),(.88,1)]],
'И':[[(.1,0),(.12,1)],[(.12,.98),(.82,.04)],[(.82,0),(.84,1)]],
'Й':[[(.1,0),(.12,1)],[(.12,.98),(.82,.04)],[(.82,0),(.84,1)],arc(.47,-.24,.27,.085,165,15)],
'Т':[[(.0,.03),(.94,0)],[(.48,.02),(.5,1)]],
'Р':[[(.12,0),(.14,1.02)],[(.08,.04)]+arc(.4,.28,.42,.27,-80,92)+[(.14,.56)]],
'Ж':[[(.02,0),(.98,1)],[(.98,.0),(.0,1)],[(.5,-.02),(.5,1.02)]],
'Ү':[[(.04,0),(.48,.52)],[(.94,0),(.48,.52),(.49,1.02)]],
'Ұ':[[(.04,0),(.48,.52)],[(.94,0),(.48,.52),(.49,1.02)],[(.22,.72),(.78,.69)]],
'Е':[[(.12,0),(.13,1)],[(.1,.03),(.82,0)],[(.12,.5),(.7,.47)],[(.12,.99),(.84,.97)]],
'Г':[[(.12,0),(.13,1.02)],[(.1,.03),(.86,0)]],
'І':[[(.2,0),(.22,1.01)]],
'М':[[(.08,1),(.12,0)],[(.12,.02),(.5,.66),(.9,0)],[(.9,0),(.95,1)]],
'Д':[[(.2,.8),(.36,0),(.76,0),(.8,.8)],[(.02,1.06),(.04,.8),(.97,.79),(.99,1.05)]],
'П':[[(.1,.02),(.12,1)],[(.08,.03),(.86,0)],[(.84,0),(.86,1)]],
'Я':[[(.8,0),(.82,1.02)],[(.8,.03)]+arc(.5,.27,.4,.26,-80,-268)+[(.8,.53)],[(.5,.54),(.06,1.02)]],
'?':[arc(.42,.27,.36,.28,190,400)+[(.44,.62),(.43,.76)],[(.43,.98),(.45,1.0)]]}
WD={'І':.36,'Ж':1.5,'М':1.3,'?':.8,'Г':.75,'Е':.8,'Р':.8}
def dens(p,st=9):
    p=np.float32(p);o=[]
    for a,b in zip(p[:-1],p[1:]): n=max(1,int(np.hypot(*(b-a))/st));o+= [a+(b-a)*q/n for q in range(n)]
    o.append(p[-1]);return np.float32(o)
def wob(p,k,j):
    r=np.random.default_rng(k);n=len(p);m=max(3,n//9);g=np.stack([np.interp(np.arange(n),np.linspace(0,n-1,m),r.normal(0,j,m)) for _ in (0,1)],1);return p+np.float32(g)
def brush(shape,p,th,k=0,flat=.0):
    """one marker pass: round nib, slight pressure change, dry streaks"""
    m=np.zeros(shape,np.uint8);n=len(p);r=np.random.default_rng(k+5);pr=np.interp(np.arange(n),np.linspace(0,n-1,5),r.uniform(.86,1.1,5))
    for q in range(n-1): cv2.line(m,tuple(int(v*8) for v in p[q]),tuple(int(v*8) for v in p[q+1]),255,max(1,int(th*pr[q])),cv2.LINE_AA,3)
    if n==1: cv2.circle(m,tuple(int(v) for v in p[0]),int(th/2),255,-1,cv2.LINE_AA)
    return m.astype(np.float32)/255
def letter(c,txt,cx,cy,w,h,col,t,t0,dur,th=26,op=.80,b=0,screen=False,ang=0):
    """marker word written stroke by stroke; passes overlap and get denser"""
    if t<t0:return
    ws=[WD.get(ch,.9) for ch in txt];gap=.17;tot=sum(ws)+gap*(len(txt)-1);u=w/tot;x=cx-w/2;S=[]
    for q,ch in enumerate(txt):
        r=np.random.default_rng(q*7+len(txt));dy=r.uniform(-.035,.035)*h;s_=r.uniform(.96,1.05)
        for s in LT[ch]: S.append(dens([(x+px*u*ws[q],cy-h/2+dy+py*h*s_) for px,py in s]))
        x+=u*(ws[q]+gap)
    R=cv2.getRotationMatrix2D((cx,cy),ang,1);tl=sum(len(s) for s in S);left=ease((t-t0)/dur)*tl if dur else tl
    y0=max(0,int(cy-h*1.0));y1=min(VH,int(cy+h*1.0))
    for q,s in enumerate(S):
        if left<=0:break
        s=s@R[:,:2].T+R[:,2];n=max(2,int(min(left,len(s))));left-=len(s);s=wob(np.float32(s),b*31+q,2.0)[:n]-np.float32([0,y0])
        m=brush((y1-y0,VW),s,th*(.62 if s[:,1].max()+y0<cy-h*.5+8 and abs(ang)<1 else 1),b+q);tx=STREAK[b%3][y0:y1]
        e=np.clip(cv2.GaussianBlur(m,(0,0),5)*1.2,0,1);m=m*(tx if op<.9 else .5+.5*tx);d=c[y0:y1];al=(m*op)[...,None];d[:]=d*(1-al)+(col*(1.0-.22*e[...,None]*(1-tx[...,None])*2))*al
# ---- picture
G=lambda g,k: (np.clip((((np.arange(256)/255.)**g-.42)*k+.42),0,1)*255).astype(np.uint8)
LUTS={1:G(.70,1.22),2:G(.70,1.2),3:G(.8,1.15),4:G(.92,1.16)}
def src(n,i,sat=1.16):
    i=min(max(i,0),N-1);f=cv2.LUT(np.asarray(F[n][i]),LUTS[n]);g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32);return np.clip(g+(f-g)*sat,0,255).astype(np.float32)
def place(n,i,sc,cx,sx,z=1.,bw=False,dy=0,t=0,hh=1.):
    """clip n scaled so its bottom edge sits under the frame edge; sx = source x put at screen cx"""
    s=sc*z;hx_=5*math.sin(t*1.9)+3*math.sin(t*4.3);hy=4*math.sin(t*1.5+1)+2*math.sin(t*5);M=np.float32([[s,0,cx-sx*s+hx_*hh],[0,s,VH+14-960*s+dy+hy*hh+6]])
    f=src(n,i);a=matte(n,i)
    if bw:
        x=gray(f)[...,0]/255;x=np.clip(x*1.1,0,1);x=x*x*(3-2*x)*.5+x*.5;f=np.repeat((x*238+6)[...,None],3,2)
    f=cv2.warpAffine(f,M,(VW,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(a,M,(VW,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if n in(2,3) else cv2.BORDER_CONSTANT)
    l=cv2.GaussianBlur(f,(0,0),1.6);f=np.clip(f+(f-l)*.55,0,255);return f,cv2.GaussianBlur(a,(0,0),1.3)
def q4(a,s): return up(cv2.GaussianBlur(cv2.resize(a,(VW//4,VH//4),interpolation=cv2.INTER_AREA),(0,0),s))
def comp(bg,f,a,rim=None,rk=.6,shade=.0):
    if shade: sh=mv(q4(a,11),50,18);bg=bg*(1-shade*sh[...,None])
    if rim is not None:
        e=np.clip(q4(1-a,3)*1.6-.3,0,1)[...,None]*np.clip((q4(bg.mean(2),8)/90)[...,None],0,1);f=f*(1-.25*e)+rim*e*rk
    return bg*(1-a[...,None])+f*a[...,None]
def beat(t): return math.exp(-min((t-b for b in BE if t>=b),default=9)*7)
def stage(col,x,y,rad,t,base=5,k=1.):
    d=np.hypot((XF-x)/rad,(YF-y)/(rad*1.15));L=np.exp(-d*d*1.3)*k*(1+.10*beat(t))*(.80+.45*(mv(CL[0],t*30,0)-.5)*2);return col*np.clip(L,0,1.4)[...,None]+base
R1=np.random.default_rng(12);GB=[]
for q in range(34): x,y,an=R1.uniform(-60,1140),R1.uniform(-40,1500),R1.choice([-52,38,-48,44])+R1.uniform(-6,6);GB.append((x,y,an,R1.uniform(90,260),R1.uniform(16,30)))
@functools.lru_cache(4)
def gobo_m(k):
    m=np.zeros((VH,VW+200),np.uint8);r=np.random.default_rng(8);rows=0
    for y in range(-60,1700,74):
        x=-80+r.uniform(0,120)
        while x<VW+240: l=r.uniform(120,420);cv2.line(m,(int(x),int(y+x*-.20)),(int(x+l),int(y-(x+l)*.20)),255,int(r.uniform(12,21)),cv2.LINE_AA);x+=l+r.uniform(50,150)
    m=m.astype(np.float32)/255*np.clip(.35+1.2*np.pad(CL[0],((0,0),(0,200)),'edge'),.3,1);return cv2.GaussianBlur(m,(0,0),4.6)+.35*cv2.GaussianBlur(m,(0,0),22)
def gobo(t,on=1.,col=np.float32([255,247,238])):
    m=gobo_m(0);dx=60+30*math.sin(t*.8);m=cv2.warpAffine(m,np.float32([[1,0,-dx],[0,1,12*math.sin(t*.6)]]),(VW,VH));fall=np.exp(-((XF-330)/820)**2-((YF-560)/900)**2)
    wall=(24+18*CL[1])[...,None]*np.float32([1.12,1.0,.9])*(.35+.8*fall[...,None]);return wall+col*(m*fall*on*.86)[...,None]
def pastel(c,a,col,b,t,t0,lo=46,hi=330,dens_=1.):
    """soft wax fill hugging the silhouette, redrawn 8 times a second"""
    s=(cv2.resize(a,(VW//4,VH//4))<.4).astype(np.uint8);d=up(cv2.GaussianBlur(cv2.distanceTransform(s,cv2.DIST_L2,5)*4,(0,0),3));n=(CL[b%2]-.5)*150
    H_=lo+(hi-lo)*ease((t-t0)/.45);m=np.clip((d-lo+n*.12)/14,0,1)*np.clip((H_-d+n)/60,0,1);tx=PT[b%4];m=m*tx*dens_
    c[:]=c*(1-m[...,None]*.92)+col*(.86+.2*tx[...,None])*m[...,None]*.92
def contour(c,a,ds,b,t,t0,col=WHT,th=8,dur=.5):
    s=(cv2.resize(cv2.GaussianBlur(a,(0,0),12),(VW//2,VH//2))<.45).astype(np.uint8);d=cv2.GaussianBlur(cv2.distanceTransform(s,cv2.DIST_L2,5)*2,(0,0),5);d[-6:]=d[-7]
    for q,D in enumerate(ds):
        p=ease((t-t0-q*.05)/dur)
        if p<=0: continue
        cs,_=cv2.findContours((cv2.copyMakeBorder(d,40,0,40,40,cv2.BORDER_REPLICATE)<D).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        if not cs: continue
        l=max(cs,key=len)[:,0].astype(np.float32)*2-80;k=(l[:,0]>-70)&(l[:,0]<VW+70)&(l[:,1]>-70)&(l[:,1]<VH-16)
        idx=np.where(~k)[0]
        if len(idx): l=np.roll(l,-idx[0],0);k=np.roll(k,-idx[0])
        seg=np.split(np.arange(len(l)),np.where(~k)[0])
        for s_ in seg:
            s_=s_[k[s_]]
            if len(s_)<60: continue
            v=l[s_][::7];kk=np.ones(9)/9;v=np.stack([np.convolve(np.pad(v[:,j],4,'edge'),kk,'valid') for j in(0,1)],1);v=wob(np.float32(v),b*13+q,3.0)[:max(2,int(len(v)*p))]
            m=brush((VH,VW),v,th*(1-.05*q),b+q)*np.clip(STREAK[b%3]*1.1,0,1);m=m*(.94)
            c[:]=c*(1-m[...,None])+col*m[...,None]
R2=np.random.default_rng(3);SP=[(R2.uniform(0,VW),R2.uniform(0,VH),R2.uniform(.6,2.2),R2.integers(0,40)) for _ in range(700)]
def finish(c,i,g=8.,z=1.,leak=0.,leakc=None,warm=1.):
    if z!=1: c=cv2.warpAffine(c,cv2.getRotationMatrix2D((VW/2,VH*.45),0,z),(VW,VH),borderMode=cv2.BORDER_REFLECT)
    c=np.clip(c,0,255).astype(np.float32);b=q4(np.clip(c.max(2)-165,0,255).astype(np.float32),9);c=c+b[...,None]*np.float32([.14,.18,.26])
    if leak>0:
        s=24*leak
        if s>1: c=up(cv2.GaussianBlur(cv2.resize(c,(VW//4,VH//4)),(0,0),s/4))
        w=np.clip(1.25-np.hypot((XF-200)/1100,(YF-900)/1300),0,1)[...,None];c=c+leakc*w*leak*.95
    l=c.mean(2,keepdims=True)/255;v=1-.34*np.clip(np.hypot((XF-VW/2)/VW,(YF-VH/2)/VH)*1.35-.30,0,1);k=i//2;gr=np.roll(GRN[k%4],(k*91%700,k*57%500),(0,1));c=c*v[...,None]+gr[...,None]*g*(.55+1.5*l*(1-l))
    for x,y,r,ph in SP:
        if (k+ph)%40==0: cv2.circle(c,(int(x),int(y)),int(r),(205,212,214),-1,cv2.LINE_AA)
    return np.clip(c*.968+np.float32([7,6,7]),0,255).astype(np.uint8)
# ---- red set
def redset(i,t,txt,t0,ta,tb,neg=False,hgt=560,cy=420,extra=None,z0=1.,z1=1.07):
    p=(t-ta)/(tb-ta);bg=stage(RD*1.05,640,760,900,t,4,1.05);m=tm(txt,'InterBlack',300,1,-.045);u=t-t0
    if u>=0:
        m=cv2.resize(m,(1000,hgt),interpolation=cv2.INTER_AREA);e=ease(u/.16);q=np.zeros((VH,VW,1),np.float32);over(q,np.float32([1]),m,40,cy-hgt/2+70*(1-e))
        q=q[...,0]
        if e<.97: q=cv2.GaussianBlur(q,(0,0),sigmaX=.8,sigmaY=22*(1-e)+.8)
        q=cv2.GaussianBlur(q,(0,0),1.1)[...,None];L=np.clip(1.08-np.hypot((XF-640)/1500,(YF-700)/1500),.4,1.05)[...,None];bg=bg*(1-q)+CRM*L*q
    f,a=place(1,i,1.42,545,800,1+(z1-z0)*max(p,0),True,t=t);c=comp(bg,f,a,RD*1.2,.75,.5)
    if extra: extra(c,a)
    return 255-gray(c)*.96 if neg else c
# ---- cord board
def paper(w,h):
    r=np.random.default_rng(17);n=cv2.resize(noise(w//4,h//4,160,5,4).astype(np.float32),(w,h));fi=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1.2)*4;cr=np.zeros((h,w),np.float32)
    for x in range(420,w,640): cr+=np.exp(-np.abs(np.arange(w)-x+0.)/5)[None]*-9+np.exp(-np.abs(np.arange(w)-x-14.)/9)[None]*7
    for y in range(380,h,620): cr+=np.exp(-np.abs(np.arange(h)-y+0.)/5)[:,None]*-9+np.exp(-np.abs(np.arange(h)-y-14.)/9)[:,None]*7
    return np.float32([92,140,184])*(.62+.62*n)[...,None]+(fi*2.2+cr)[...,None]
CARD=[(620,860,-5),(1560,700,4),(2050,1600,-4),(2960,1240,3)]
@functools.lru_cache(1)
def board():
    w,h=3640,2300;b=paper(w,h);import os
    ims=[None,'sv/pair.jpg','sv/hug.jpg','sv/mask.jpg']
    P=np.float32([(-80,1500),(330,1240),CARD[0][:2],(1050,1120),CARD[1][:2],(2060,560),(2250,1050),CARD[2][:2],(2250,2010),(2640,1860),CARD[3][:2],(3420,900),(3700,700)])
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(np.arange(len(P)),P);c=cs(np.linspace(0,len(P)-1,900)).astype(np.float32);sh=np.zeros((h,w),np.uint8);cv2.polylines(sh,[np.int32((c+[10,18])*8)],False,255,17,cv2.LINE_AA,3);b*=1-.5*(cv2.GaussianBlur(sh,(0,0),8).astype(np.float32)/255)[...,None]
    m=np.zeros((h,w),np.uint8);cv2.polylines(m,[np.int32(c*8)],False,255,15,cv2.LINE_AA,3);hl=np.zeros((h,w),np.uint8);cv2.polylines(hl,[np.int32((c-[2,3])*8)],False,255,4,cv2.LINE_AA,3)
    tw=.82+.18*np.sin((np.mgrid[0:h,0:w][0]+np.mgrid[0:h,0:w][1])*.55).astype(np.float32);mm=(m/255.).astype(np.float32)[...,None];b=b*(1-mm)+(hx('b80f1c')*tw[...,None]+(hl/255.)[...,None]*50)*mm
    for (x,y,an),p in zip(CARD,ims):
        if p: im=cv2.imread(p).astype(np.float32);s=700/im.shape[1];im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);card(b,im,x,y,an)
    return b
def card(b,im,x,y,an,rad=34,pad=16):
    h,w=im.shape[:2];H,W_=h+2*pad,w+2*pad;P=90;m=np.zeros((H+2*P,W_+2*P),np.uint8);cv2.rectangle(m,(P+rad,P),(P+W_-rad,P+H),255,-1);cv2.rectangle(m,(P,P+rad),(P+W_,P+H-rad),255,-1)
    for a_,b_ in((P+rad,P+rad),(P+W_-rad,P+rad),(P+rad,P+H-rad),(P+W_-rad,P+H-rad)): cv2.circle(m,(a_,b_),rad,255,-1,cv2.LINE_AA)
    I=np.full(m.shape+(3,),236,np.float32);I[P+pad:P+pad+h,P+pad:P+pad+w]=im;M=cv2.getRotationMatrix2D((m.shape[1]/2,m.shape[0]/2),an,1);sz=(m.shape[1],m.shape[0]);m=cv2.warpAffine(m,M,sz,flags=cv2.INTER_LINEAR).astype(np.float32)/255;I=cv2.warpAffine(I,M,sz,borderMode=cv2.BORDER_REPLICATE)
    X,Y=x-sz[0]/2,y-sz[1]/2;over(b,np.zeros(3,np.float32),cv2.GaussianBlur(m,(0,0),24),X+8,Y+26,.55);over(b,I,m,X,Y)
def cord(i,t):
    b=board().copy();f=np.asarray(src(2,i));card(b,cv2.resize(f[120:900,360:1260],(660,572),interpolation=cv2.INTER_AREA)*np.float32([.92,.94,1.]),*CARD[0])
    K=[(10.4,640,900,1.0),(10.86,680,880,1.04),(11.12,1560,760,1.12),(11.40,1580,740,1.16),(11.62,2050,1580,1.12),(11.86,2060,1590,1.15),(12.06,2940,1270,1.1),(12.3,2960,1260,1.14)]
    def pos(t):
        for p,q in zip(K[:-1],K[1:]):
            if t<=q[0]: e=ss((t-p[0])/(q[0]-p[0]));return [p[j]+(q[j]-p[j])*e for j in(1,2,3)]
        return K[-1][1:]
    o=0;x0,y0,_=pos(t);x1,y1,_=pos(t+.035);n=int(min(9,1+np.hypot(x1-x0,y1-y0)/14))
    for q in range(n): x,y,s=pos(t+.03*q/n);o=o+cv2.warpAffine(b,np.float32([[s,0,VW/2-x*s],[0,s,VH/2-y*s]]),(VW,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    c=o/n*(1.06-.5*np.clip(np.hypot((XF-430)/1300,(YF-700)/1500),0,1))[...,None]
    word(c,'байладың',540,430,150,WHT,t,10.44,'Serif','c',ls=-.02);word(c,'МЕНІ?',540,1540,300,YEL,t,11.8,'InterBlack','c',glow=.0)
    return c
@functools.lru_cache(1)
def smk():
    return [cv2.resize(noise(135,240,60,600+k,4).astype(np.float32),(VW,VH),interpolation=cv2.INTER_CUBIC) for k in range(3)]
def haze(t,k=1.):
    a,b,c=smk();v=mv(a,0,-t*110)*.5+mv(b,t*50,-t*170)*.5+.25*(mv(c,0,-t*230)-.5);return np.clip((v-.43)*3.2,0,1)*k
# ---- timeline
def scene(i,t):
    b=int(t*8);i2=i//2*2;L=0;lc=np.float32([40,190,170]);z=1.
    def lk(t0,c=(40,190,170),k=1.,d=.17):
        nonlocal L,lc
        if 0<=t-t0<d: L=max(L,k*(1-(t-t0)/d)**1.4);lc=np.float32(c)
    if t<2.09:                                    # talk-to-camera set, stage light
        bg=stage(TEAL,190,560,680,t,6,.95)
        if t<1.35:
            f,a=place(1,i,1.50,590,800,1+.03*t,t=t);c=comp(bg,f,a,AQ,.45);word(c,'бәрі',70,330,230,WHT,t,.05);word(c,'анықталды',540,505,178,YEL,t,.74,anchor='c',glow=.6,ang=2)
        else: f,a=place(4,i,2.02,520,560,1+.05*(t-1.35),t=t);c=comp(bg,f,a,AQ,.3);word(c,'анықталды',540,1590,178,YEL,t,.74,anchor='c',glow=.6,ang=2)
        lk(1.35,(60,60,200),.8)
    elif t<3.02: c=redset(i,t,'БІРАҚ',2.09,2.09,3.02);lk(2.09,(40,60,230),.8)
    elif t<4.88:                                  # profile, slashes of light
        zz=1+.045*(t-3.02);f,a=place(2,i,1.60,590,830,zz,t=t);f=f*np.float32([.92,.95,1.0]);bg=gobo(t,.35+.65*ss((t-3.0)/.25));c=comp(bg,f,a,np.float32([215,225,235]),.35)
        word(c,'қабылдағың',540,300,170,WHT,t,3.06,'Serif','c',ls=-.02);word(c,'КЕЛМЕДІ',540,500,300,YEL,t,3.94,anchor='c',w=900,h=210,glow=.25);lk(3.02,(190,200,200),.8);z=1+.05*max(0,1-(t-3.94)/.2) if t>3.94 else 1
    elif t<6.48:                                  # drawn: pastel + marker word
        T=i2/FPS;f,a=place(1,i2,1.52,580,800,1+.03*(t-4.88),t=T);bg=stage(TEAL,900,500,620,T,5,.75);c=comp(bg,f,a,AQ,.4);pastel(c,a,AQ,b,t,4.95,60,300)
        letter(c,'ҚАЙТАР',540,1650,900,270,hx('f02560'),t,5.0,.62,36,.95,b);lk(4.88,(70,70,40),.8)
        if t>5.7: contour(c,a,[34],b,t,5.7,WHT,9,.45)
    elif t<8.57:                                  # drawn: pink wax, white contour
        T=i2/FPS;f,a=place(2,i2,1.60,560,830,1+.03*(t-6.48),t=T);bg=np.full((VH,VW,3),7,np.float32)+stage(PK*.35,300,700,700,T,0,.7);c=comp(bg,f,a,PK,.35);pastel(c,a,PK,b,t,6.48,70,620);contour(c,a,[44],b,t,6.55,WHT,10,.5)
        word(c,'суырылған',540,250,170,WHT,t,6.6,'Serif','c',ls=-.02);letter(c,'ЖҮРЕГІМДІ',540,475,960,270,WHT,t,7.55,.6,23,.95,b);lk(6.48,(120,50,190),.8)
    elif t<10.4:                                  # drawn: lines radiate from the silhouette
        T=i2/FPS;f,a=place(1,i2,1.52,560,800,1+.035*(t-8.57),t=T);c=comp(np.full((VH,VW,3),6,np.float32),f,a,None);ph=((t-8.57)*70)%74
        contour(c,a,[40+74*q+(ph if t>9.1 else 0) for q in range(1+int(ease((t-8.6)/1.2)*13))],b,t,8.57,WHT,9,.4);letter(c,'ҚАЙДА?',540,1650,840,270,hx('f02560'),t,8.62,.5,36,.95,b);lk(8.57,(60,60,60),.8)
    elif t<12.26: c=cord(i,t);lk(10.4,(60,140,220),.9)
    elif t<13.24:                                 # slashes of light, colder
        f,a=place(1,i,1.52,540,800,1.0+.05*(t-12.26),t=t);bg=gobo(t+20,1.,np.float32([255,226,190]));c=comp(bg,f,a,np.float32([235,215,190]),.4)
        word(c,'бұл',90,270,210,WHT,t,12.28,'Serif',ls=-.02);word(c,'ҚИЯЛ',540,470,400,YEL,t,12.55,anchor='c',w=900,h=260,glow=.35);lk(12.26,(190,190,120),.9)
    elif t<14.28:
        c=redset(i,t,'ТЫМ' if t<13.47 else 'ЗИЯН',13.24 if t<13.47 else 13.47,13.24,14.28,neg=13.24<=t<13.33,hgt=620,cy=430);lk(13.47,(40,60,230),.6)
    elif t<15.88:                                 # smoke pours over the set
        u=t-14.28;zz=1.0+.04*u if t<15.02 else 1.34+.05*(t-15.02);f,a=place(1,i,1.50,560,800,1+.04*u,t=t) if t<15.02 else place(4,i,2.02,520,560,1+.05*(t-15.02),t=t);bg=stage(hx('5f8f1c'),760,620,820,t,5,.95);hz=haze(t,ss(u/.5+.25));bg=bg*(.55+.75*hz[...,None]);c=comp(bg,f,a,hx('9cc23a'),.55)
        s=haze(t+9,.9)*np.clip((YF-1050)/500,0,1)*ss(u/.9);c=c*(1-s[...,None]*.75)+hx('56751f')*s[...,None]*.75
        if t<14.44: pass
        
        if t<15.02: word(c,'у',90,270,330,WHT,t,14.28)
        word(c,'құйғандай',540,505 if t<15.02 else 1590,186,YEL,t,14.46,anchor='c',glow=.6,ang=2);lk(14.28,(40,170,110),.9);lk(15.02,(40,150,110),.7)
    elif t<17.34:                                 # drawn: secret, marker ring around the word
        T=i2/FPS;f,a=place(2,i2,1.60,590,830,1+.03*(t-15.88),t=T);bg=np.full((VH,VW,3),6,np.float32)+stage(hx('3a1a5c'),760,560,700,T,0,.8);c=comp(bg,f,a,hx('8b62c9'),.45);pastel(c,a,hx('5b57b8'),b,t,15.9,80,460,.9)
        letter(c,'ҚҰПИЯ',540,430,740,280,hx('e8265c'),t,15.94,.45,34,.90,b)
        p=ease((t-16.5)/.5)
        if p>0:
            v=np.float32([(540+(500+14*q/100)*math.cos(-2.1+q*.0715),445+(235+20*q/100)*math.sin(-2.1+q*.0715)) for q in range(101)])[:max(2,int(101*p))];m=brush((VH,VW),wob(v,b,3.),13,b)[...,None]*STREAK[b%3][...,None];c=c*(1-m)+WHT*m
        lk(15.88,(110,50,90),.8)
    elif t<18.72:                                 # light opens
        u=t-17.34;f,a=place(1,i,1.50,560,800,1.0+.045*u,t=t);on=ss(u/.10)*(.35 if .16<u<.22 else 1);bg=gobo(t+7,on*1.1);k=.22+.78*on;c=comp(bg,f*k,a,np.float32([245,238,225])*on,.45)
        word(c,'АШЫЛДЫ',540,440,300,YEL,t,17.42,anchor='c',w=960,h=290,glow=.4)
    else:
        def ex(c,a): 
            if t>19.4: contour(c,a,[34,86],b,t,19.4,CRM,9,.5)
        c=redset(i,t,'АРАМЫЗДА',18.76,18.72,21,hgt=470,cy=430,extra=ex);lk(18.72,(40,60,230),.9)
    o=finish(c,i,z=z,leak=L,leakc=lc)
    if t>20.45: o=(o*(1-ss((t-20.45)/.5))).astype(np.uint8)
    return o
if __name__=='__main__':
    if sys.argv[1]=='p':
        r=[cv2.resize(scene(int(float(x)*24),int(float(x)*24)/24),(450,800),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]
        while len(r)%4:r.append(r[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[q:q+4]) for q in range(0,len(r),4)]))
    else:
        cv2.setNumThreads(1);a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {VW}x{VH} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -threads 1 -preset fast -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 48 {o}'.split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(scene(i,i/FPS).tobytes())
        p.stdin.close();p.wait()
