import pro as P
from pro import *
RD=hx('c8141c');BE=[.21+.4645*q for q in range(46)]
def beat(t): return math.exp(-min((t-b for b in BE if t>=b),default=9)*6)
def shake(t,s=1.): return s*(5*math.sin(t*2.1)+3*math.sin(t*4.7+1)),s*(4*math.sin(t*1.7+2)+2.5*math.sin(t*5.3)),.22*s*math.sin(t*1.3+.5)
def camera(img,t,z,cx=W/2,cy=H/2,s=1.):
    dx,dy,r=shake(t,s);M=cv2.getRotationMatrix2D((cx,cy),r,z);M[0,2]+=dx;M[1,2]+=dy
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
R0=np.random.default_rng(21);DU=[(R0.uniform(0,W),R0.uniform(0,H),R0.uniform(.4,1),R0.uniform(0,6.28)) for _ in range(70)]
def dust(img,t,op=.5,near=True):
    l=np.zeros((H//2,W//2),np.float32)
    for x,y,d,p in DU: cv2.circle(l,(int((x+t*26*d+14*math.sin(t+p))%W/2),int((y-t*34*d)%H/2)),1,float(d*(.5+.5*math.sin(t*2+p))),-1,cv2.LINE_AA)
    b=cv2.GaussianBlur(l,(0,0),.8)
    if near:
        n=np.zeros_like(l)
        for x,y,d,p in DU[:9]: cv2.circle(n,(int((x*1.3-t*60*d)%W/2),int((y-t*50*d)%H/2)),int(7+10*d),.20,-1,cv2.LINE_AA)
        b+=cv2.GaussianBlur(n,(0,0),3)
    return img+cv2.resize(b,(W,H))[...,None]*255*op
def film(img,i,g=9.): # halation + soft contrast + luma grain
    img=np.clip(img,0,255).astype(np.float32);h=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(img-150,0,255),(W//4,H//4)),(0,0),7),(W,H))
    img=img+h*np.float32([.10,.13,.34]);n=GR[i%4][:H,:W];n=np.roll(n,(i*37%90,i*53%90),(0,1));l=img.mean(2,keepdims=True)/255
    v=1-.30*np.clip(np.hypot((XF-W/2)/W,(YF-H/2)/H)*1.5-.25,0,1)[...,None];return np.clip(img*v+n[...,None]*g*(.45+1.6*l*(1-l)),0,255)
def tone(f,k=1.): # natural b/w portrait, keeps mid tones
    x=gray(f)[...,0]/255;x=np.clip(x*k,0,1);x=x**1.08;x=x*x*(3-2*x)*.55+x*.45;return np.repeat((x*236+7)[...,None],3,2)*np.float32([1.0,1.,1.01])
def slices(q,t,t0,seed=0):
    u=t-t0
    if 0<=u<.17:
        r=np.random.default_rng(int(t*24)+seed);y=0;q=q.copy()
        while y<H: h=int(r.integers(8,60));q[y:y+h]=np.roll(q[y:y+h],int(r.normal(0,150*(1-u/.17))),1);y+=h
    return q
def text(img,txt,w,h,cx,cy,t,t0,col=IV,light=None,ol=0,op=1.):
    """type that belongs to the scene: lit by the same light, glitch-sliced on entry"""
    if t<t0:return img
    m=big(txt,'InterBlack',300,-.045,ol);z=1+.010*(t-t0);m=cv2.resize(m,(int(w*z),int(h*z)),interpolation=cv2.INTER_AREA);q=np.zeros((H,W,1),np.float32);over(q,np.float32([1]),m,cx-m.shape[1]/2,cy-m.shape[0]/2)
    q=slices(q[...,0],t,t0,len(txt));q=cv2.GaussianBlur(q,(0,0),1.1)[...,None]*op
    c=col if light is None else col*light
    return img*(1-q)+c*q
def hero(i,t,words,z0=1.,z1=1.06,t0=0,t1=1,sc=.86,dx=-120,lx=640,ly=330,power=1.,neg=False,front=False,extra=None,eyes=1.,smk=None):
    p=np.clip((t-t0)/(t1-t0),0,1);fl=power*(1+.10*beat(t))*(1-.05*(math.sin(t*31)>.93))
    d=np.hypot((XF-lx)/740,(YF-ly)/640);L=np.exp(-d*d*1.35)+.045;L=L*(1+.42*(drift(0,t*40)-.5)*2)*(.93+.14*NZ[1]);bg=RD*1.08*(L*fl)[...,None]+4
    if smk is not None: s=smoke(i,smk)[...,None];bg=bg*(1-.88*s)
    TL=np.clip(L*fl*.62+.50,.35,1.05)[...,None]
    if not front:
        for (w_,ww,hh,cy,t_) in words: bg=text(bg,w_,ww*.885,hh*.93,W/2,cy,t,t_,IV,TL)
        if smk is not None: bg=bg*(1-.45*s)
    f=tone(shot(1,i,1.),1.08*fl);a=matte(1,i);M=np.float32([[sc,0,W/2*(1-sc)+dx],[0,sc,H*(1-sc)+2]]);f=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(a,M,(W,H));a[H-4:]=a[H-5]
    # shadow cast on the wall, offset from key light; thin red spill on the edges
    q=lambda x,s:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//4,H//4)),(0,0),s),(W,H))
    sh=np.roll(q(a,9),(16,46),(0,1));bg=bg*(1-.52*sh[...,None]);e=np.clip(q(1-a,2.2)*1.5-.25,0,1)*np.clip(q(L.astype(np.float32),4)*1.2,0,1)
    f=f*(1-.35*e[...,None])+RD*(e*.75)[...,None];a=cv2.GaussianBlur(a,(0,0),.9)[...,None];img=bg*(1-a)+f*a
    if smk is not None: s2=smoke(i+300,smk*.8)[:,::-1]*np.clip((YF-430)/420,0,1)*.8;img=img*(1-s2[...,None])
    if front:
        for (w_,ww,hh,cy,t_) in words: img=text(img,w_,ww,hh,W/2,cy,t,t_,IV)
    if extra is not None: img=extra(img)
    img=dust(img,t,.38);img=camera(img,t,(z0+(z1-z0)*p)*1.02,W/2,H*.45)
    if neg: img=255-gray(img)
    return cell(film(img,i))
def cut4(i,t,t0,z=1.0,cx=590,cy=430,cap=None,red=0.,prt=0.,flip=False):
    """macro of the face"""
    f=tone(shot(4,i,1.),1.02);zz=z*(1+.05*(t-t0));M=np.float32([[zz,0,W/2-cx*zz],[0,zz,H/2-cy*zz]]);a=cv2.GaussianBlur(matte(4,i),(0,0),4)
    a=np.clip(a*1.6-.6,0,1);f=f*a[...,None]+np.float32([10,8,9])*(1-a[...,None]);f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);bl=cv2.GaussianBlur(f,(0,0),2);f=np.clip(f+(f-bl)*.7,0,255)
    if red: f=f*(1-red)+f*np.float32([.16,.12,1.0])*red*1.25
    if prt: f=warpdust(f,t,prt)
    f=camera(f,t,1.03,s=1.6);c=cell(film(f,i,11))
    if cap: caption(c,t,cap,MY+H-110,72)
    return c
WR=np.random.default_rng(5);WP=np.stack([WR.uniform(0,6.28,260),WR.uniform(0,1,260),WR.uniform(.4,1,260)],1)
def warpdust(img,t,op=1.,cx=640,cy=400,neg=False):
    m=np.zeros((H,W),np.uint8)
    for an,p,s in WP:
        r=((p+t*.55*s)%1)**2.2*1050+12;l=6+r*.10
        cv2.line(m,(int(cx+r*math.cos(an)),int(cy+r*math.sin(an)*.8)),(int(cx+(r+l)*math.cos(an)),int(cy+(r+l)*math.sin(an)*.8)),int(60+190*min(1,r/500)),1+int(r/420),cv2.LINE_AA)
    m=m.astype(np.float32)[...,None]*op;return img-m if neg else img+m
def window(i,t,t0,n=1,cap=None,streak=True,word_=None,wx=640):
    """silhouette against a light panel, side-streaks, wet floor reflection"""
    u=t-t0;on=ss(u/.18)*(1 if not(.24<u<.29) else .35)*(1+.12*beat(t));hz=700
    dx=np.maximum(np.abs(XF-wx)-400,0);dy=np.maximum(np.abs(YF-330)-165,0);d=np.hypot(dx,dy);pan=np.clip(1-d/3,0,1);gl=np.exp(-d/70)*.55+np.exp(-d/260)*.34
    lig=(pan*(.80+.35*drift(1,t*30))+gl*(.75+.5*drift(0,t*60)))*on;img=lig[...,None]*np.float32([246,240,236])+3
    a=matte(n,i);f=tone(shot(n,i,1.),.62);sc=.70;ox,oy={1:(790,30),3:(790,20),2:(770,20)}[n];M=np.float32([[sc,0,wx+30-ox*sc],[0,sc,hz-958*sc]]);a=cv2.warpAffine(a,M,(W,H));f=cv2.warpAffine(f,M,(W,H))
    if streak: # rows smear sideways
        has=a.max(1)>.5;x0=np.where(has,np.argmax(a>.5,1),W);r=np.random.default_rng(3);Ls=np.zeros(H);y=0
        while y<H: h=int(r.integers(3,15));Ls[y:y+h]=max(0,r.normal(120,150))*(.55+.45*math.sin(t*2.4+y*.06));y+=h
        Ls*=ss(u/.5)*np.clip((np.arange(H)-150)/220,0,1);k=np.clip((XF-(x0-Ls)[:,None])/np.maximum(Ls*.55,1)[:,None],0,1)*(XF<x0[:,None]+3);a=np.maximum(a,cv2.blur(k.astype(np.float32),(9,1))*has[:,None])
    q=cv2.GaussianBlur(a,(0,0),1)[...,None];edge=np.clip(cv2.GaussianBlur(1-a,(0,0),6)*1.5-.2,0,1)[...,None]*.35;img=img*(1-q)+(f*.42+img*edge*.8)*q;img[hz:]=2
    R_=img[hz-(H-hz):hz][::-1].copy();h=R_.shape[0];yy,xx=np.mgrid[0:h,0:W].astype(np.float32);rip=(np.sin(yy*.55+t*5)+np.sin(yy*.23-t*3))*(2+yy*.06);R_=cv2.remap(R_,xx+rip,np.clip(yy+np.sin(yy*.9+t*6)*2,0,h-1),cv2.INTER_LINEAR);R_=cv2.blur(R_,(31,5));img[hz:]=R_*(.62*np.exp(-yy/190))[...,None]+3
    if word_: img=text(img,word_[0],word_[1],word_[2],W/2,word_[3],t,word_[4],RD*1.15)
    img=dust(img,t,.30);img=camera(img,t,1.03+.05*u,s=1.2);c=cell(film(img,i))
    if cap: caption(c,t,cap,MY+H-90,72)
    return c
def dual(i,t,t0,w_=None):
    """double exposure: low-angle shot over the hero, dark sky"""
    u=t-t0;a=matte(3,i);b=tone(shot(3,i,1.),.95)*a[...,None];h=tone(shot(4,i,1.),.9)*matte(4,i)[...,None];h=cv2.warpAffine(h,np.float32([[1.15,0,-420-30*u],[0,1.15,-90]]),(W,H))
    sky=(np.clip(drift(0,t*50)*1.5-.55,0,1)*70+6)[...,None]*np.float32([1.02,1,1]);img=255-(255-sky)*(1-h/255*.62);img=img*(1-a[...,None]*.80)+b*.98*np.clip(a[...,None],0,1)
    d=np.hypot(XF-330,YF-300);ring=np.exp(-np.abs(d-215)/7)*np.clip(.35+(XF-330)/500+(300-YF)/700,0,1)*1.1+np.exp(-np.abs(d-215)/60)*.22;img=img+(ring*(1-a))[...,None]*235*ease(u/.4)
    img=warpdust(img,t,.45,330,300)
    if w_: img=text(img,w_[0],w_[1],w_[2],W/2,w_[3],t,w_[4],IV)
    return cell(film(camera(img,t,1.03+.03*u,s=1.3),i))
def side(i,t,t0,cap=None,z=1.12):
    """profile, single light, real curtain light kept as texture"""
    f=tone(shot(2,i,1.),.92);a=matte(2,i)[...,None];lx=np.clip((XF-250)/700,0,1)[...,None];f=f*a+(f*.42*(1-lx*.6)+np.float32([4,3,18]))*(1-a);zz=z+.05*(t-t0);f=cv2.warpAffine(f,np.float32([[zz,0,W/2-760*zz],[0,zz,H/2-470*zz]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    c=cell(film(camera(dust(f,t,.4),t,1.03,s=1.5),i,11))
    if cap: caption(c,t,cap,MY+H-110,72)
    return c
P.S.caption=lambda *a,**k:None
def ring(i,t):
    c=P.S.s4(i,t);fr=gray(c[MY:MY+H,MX:MX+W,:3]);c=cell(film(camera(fr,t,1.03),i));caption(c,t,[(5.4,'қайтар')],MY+H-110,72);return c
def prints(i,t):
    """photo prints lying on a dark table, hard light"""
    u=t-16.86;L=np.exp(-(np.hypot((XF-560)/760,(YF-400)/560))**2);img=(26+NZ[1]*26+GR[0][:H,:W]*2)[...,None]*np.ones(3,np.float32);c=cell(img)
    for q,(x,y,an,s) in enumerate([(370,300,-7,1.42),(920,270,5,1.42),(880,690,-4,1.42),(340,700,8,1.12)]):
        v=(u-q*.085)/.10
        if v>0: im,al=CARDS[q];g=gray(im);im2=(g*.45+im*.55)*.86;put(c,im2,al,MX+x+(1-ease(v))*60,MY+y,s*(1.12-.12*ease(v)),an,.75,20,min(1,v*3))
    fr=c[MY:MY+H,MX:MX+W,:3]*(.30+.95*L)[...,None];return cell(film(camera(fr,t,1.04+.06*u,s=1.4),i))
def tornhero(i,t):
    u=t-6.48;op=ease((t-6.80)/.5);h=hero(i,t,[],1.02,1.05,6.48,7.6,power=.72);fc=ext(h[MY:MY+H,MX:MX+W,:3]);m=cut4(i,t,6.48,1.75,600,400,red=.95);c=m;g=170*op;xm=MX+655;k=i//4
    tear(c,np.roll(fc,int(-g),1),-200,xm-g,31,22,k);tear(c,np.roll(fc,int(g),1),xm+g,CW+200,31,22,k);z=cell();z[MY:MY+H,MX:MX+W]=c[MY:MY+H,MX:MX+W];caption(z,t,[(6.48,'суы-'),(6.85,'суырыл-'),(7.2,'суырылған')],MY+H-110,72);return z
def thr(k,t0):
    def f(img):
        z=cell(img);m,sh=threads(k,ease((f.t-t0)/1.2));hole=1-full(cv2.GaussianBlur(f.face,(0,0),30))*.92;fm=full(np.ones((H,W),np.float32));over(z,np.zeros(3,np.float32),sh*hole*fm,0,0,.6);over(z,IV*.92,m*hole*fm);return z[MY:MY+H,MX:MX+W,:3]
    f.face=np.zeros((H,W),np.float32);cv2.ellipse(f.face,(645,470),(130,190),0,0,360,1,-1);return f
def door(i,t): return P.s12(i,t)
def bar(t0):
    def f(img): return img
    return f
def scene(i,t):
    H_=lambda words,t0,t1,**q:hero(i,t,words,t0=t0,t1=t1,**q)
    if t<.72:  return H_([('БӘРІ',1200,400,270,0)],0,.72,z0=1.10,z1=1.02,power=ss(t/.12+.25))
    if t<1.35: return H_([('АНЫҚТАЛДЫ',1240,330,250,.72)],.72,2.09)
    if t<1.78: return cut4(i,t,1.35,1.9,600,400,prt=.0)
    if t<2.09: return H_([('АНЫҚТАЛДЫ',1240,330,250,.72)],.72,2.09)
    if t<3.02: return H_([('БІРАҚ',1200,400,270,2.09)],2.09,3.02,z0=1.0,z1=1.07)
    if t<3.92: return H_([('ҚАБЫЛДАҒЫҢ',1260,330,250,3.02)],3.02,3.92,z0=1.0,z1=1.05)
    if t<4.88: return side(i,t,3.92,[(3.92,'кел-'),(4.25,'келмеді')])
    if t<5.66: return window(i,t,4.88,1,[(4.98,'қай-'),(5.4,'қайтар')])
    if t<6.48: return ring(i,t)
    if t<7.60: return tornhero(i,t)
    if t<8.57: return H_([('ЖҮРЕГІМДІ',1240,350,255,7.6)],7.6,8.57,z0=1.02,z1=1.10)
    if t<9.50: return H_([('ҚАЙДА',1200,400,270,8.62)],8.57,9.5,z0=1.08,z1=1.0,lx=640-260*math.cos((t-8.57)*2.2))
    if t<10.40: return window(i,t,9.5,3,wx=600)
    if t<11.33:
        f=thr(i//2,10.42);f.t=t;return H_([('БАЙЛАДЫҢ',1240,350,255,10.42)],10.4,11.8,extra=f)
    if t<11.80: return cut4(i,t,11.33,2.0,590,400,red=.9)
    if t<12.26:
        return H_([('МЕНІ?',1200,400,270,11.8)],11.8,12.26,z0=1.06,z1=1.12)
    if t<13.24: return dual(i,t,12.26,('БҰЛ ҚИЯЛ',1000,170,800,12.3))
    if t<13.47: return H_([('ТЫМ',1200,420,275,13.24)],13.24,13.47,neg=t<13.33)
    if t<14.28: return H_([('ЗИЯН',1200,420,275,13.47)],13.47,14.28,z0=1.02,z1=1.10,neg=t<13.55)
    if t<15.02: return H_([('У',480,420,275,14.28)] if t<14.58 else [('ҚҰЙҒАНДАЙ',1250,360,255,14.58)],14.28,15.88,smk=t-14.2)
    if t<15.46: return cut4(i,t,15.02,1.45,600,470,prt=.55)
    if t<15.88: return H_([('ҚҰЙҒАНДАЙ',1250,360,255,14.58)],14.28,15.88,smk=t-14.2)
    if t<16.86: return H_([('ҚҰПИЯ',1200,400,270,15.92)],15.88,16.86,z0=1.0,z1=1.05,power=.55+.45*ss((t-15.95)/.5))
    if t<17.34: return prints(i,t)
    if t<18.02: return window(i,t,17.34,2,[(17.4,'ашыл-'),(17.75,'ашылды')],streak=True)
    if t<18.72: return H_([('АШЫЛДЫ',1220,380,262,17.4)],18.02,18.72,z0=1.0,z1=1.06)
    if t<19.40: return H_([('АРАМЫЗДА',1240,360,255,18.76)],18.72,21,z0=1.0,z1=1.08)
    if t<19.72: return cut4(i,t,19.4,1.9,600,400)
    return H_([('АРАМЫЗДА',1240,360,255,18.76)],18.72,21,z0=1.0,z1=1.08)
CUTAWAY=[(1.35,1.78),(3.92,6.48),(9.5,10.4),(11.33,11.8),(12.26,13.24),(15.02,15.46),(16.86,18.02),(19.4,19.72)]
def render(i): c=scene(i,i/FPS);return np.dstack([np.clip(c[...,:3],0,255),np.clip(c[...,3],0,1)*255]).astype(np.uint8)
