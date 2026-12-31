import scenes as S
from scenes import *
IV=hx('efe9df');INK=hx('121013');CR=hx('c4121f');XF,YF=XX[:H,:W],YY[:H,:W]
NZ=[cv2.resize(noise(W//4,H//4,s,200+s,4),(W,H)) for s in (90,46)]
NW=[np.hstack([n,n[:,::-1]]) for n in NZ]
def drift(q,o): return np.roll(NW[q],-int(o),1)[:,:W]
def studio(col,lx=760,ly=360,r=720,base=.05,k=0,haze=.35,i=0):
    d=np.hypot(XF-lx,(YF-ly)*1.1)/r;l=np.exp(-d*d*1.4)+base;h=1+haze*(drift(0,i*2)-.5)*2
    return np.clip(col*(l*h)[...,None]+7,0,255)
def bw(f,g=1.1,c=1.25): x=gray(f);return np.clip((x-95)*c+95*g,0,255)*np.float32([1.02,1.,.98])
def lit(bgr,n,i,img=None,rim=None,rs_=.9,sc=1.,dx=0,sh=.55):
    """composite performer with contact shadow + rim light; returns frame, alpha"""
    f=shot(n,i,1.05) if img is None else img;a=matte(n,i)
    if sc!=1 or dx:
        M=np.float32([[sc,0,W/2*(1-sc)+dx],[0,sc,H*(1-sc)]]);f=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REPLICATE if n in(2,) else cv2.BORDER_CONSTANT)
        yb=H-3;a[yb:]=a[yb-1]
    if rim is not None:
        s=cv2.resize(cv2.GaussianBlur(cv2.resize(1-a,(W//4,H//4)),(0,0),5),(W,H));f=np.clip(f+rim*(np.clip(s*1.7,0,1)**1.6*rs_)[...,None],0,255)
    b=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4)),(0,0),8),(W,H))*sh;A3=a[...,None]
    return (bgr*(1-b[...,None]))*(1-A3)+f*A3,a
def word(img,txt,w,cx,cy,t,t0,col=IV,mode='n',h=None,font_='InterBlack',ol=0,dur=.28,frm=1,mask=None,op=1.,tr=-.045):
    if t<t0:return img
    p=ease((t-t0)/dur);m=big(txt,font_,300,tr,ol);z=1.07-.07*p+.012*(t-t0);w2=int(w*z);h2=int((h or m.shape[0]*w/m.shape[1])*z);m=cv2.resize(m,(w2,h2),interpolation=cv2.INTER_AREA)
    q=np.zeros((H,W,1),np.float32);over(q,np.float32([1]),m,cx-w2/2+frm*(1-p)*170,cy-h2/2)
    if p<.985: L=int(130*(1-p))*2+1;q=cv2.blur(q,(L,1))[...,None] if L>1 else q
    if mask is not None:q=q*mask[...,None]
    q=q*op*min(1,(t-t0)/.05+.3)
    return np.abs(img-np.float32([250,250,250])*q) if mode=='d' else img*(1-q)+col*q
def tiny(img,txt,x,y,col=IV,op=.75,size=19):
    m=tmask(txt,'Arimo',size,0,.95);over(img,col,m,x-14,y-14,op);return img
def marks(img,t,name,col=IV):
    tiny(img,name,44,H-58,col);tiny(img,f'00:{int(t):02d}:{int(t%1*24):02d}',W-150,H-58,col);return img
def bloom(img,g=.22,s=30): return np.clip(img+cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(img-90,0,255),(W//4,H//4)),(0,0),s/4),(W,H))*g,0,255)
def fin(img,g=.2): return cell(bloom(np.clip(img,0,255).astype(np.float32),g))
def pen(c,a,k,p,col=IV,n=2,grow=12): scribble_outline(c,a,col,k,p,n,3,grow,4)
def card(im,w,h,**q): return polaroid(cover(im,w,h,**q),w,h,pad=14,foot=14)
CARDS=lambda:[card(ART['mask'],400,250,fx=.5),card(ART['pair'],400,250,fx=.8),card(ART['hug'],400,250,fx=.45),(cv2.resize(POLA,(330,343)),np.ones((343,330),np.float32))]
CARDS=CARDS()
_s1=S.s1
def s1(i,t):
    if t<.70:return _s1(i,t)
    k=i//3;j=i//2*2;bg=studio(hx('2a3f63'),700,380,760,.05,i=i);bg=word(bg,'АНЫҚТАЛДЫ',1500,W/2-90*(t-.7),300,t,.70,hx('6f86ad'),op=.5)
    img,a=lit(bg,4,j,rim=hx('8fb4ff'));img=word(img,'АНЫҚТАЛДЫ',1190,W/2,835,t,.76,mode='d',h=170);marks(img,t,'АНЫҚТАЛДЫ');c=fin(img);pen(c,a,k,ease((t-1.1)/.5));return c
def s2(i,t):
    j=i//2*2;bg=studio(hx('d01a22'),640,330,820,.10,i=i);bg=word(bg,'БІРАҚ',1200,W/2,270,t,2.09,h=400)
    img,a=lit(bg,1,j,img=bw(shot(1,j),1.25,1.35),rim=hx('ff3b32'),rs_=.75,sc=.86,dx=-120);marks(img,t,'БІРАҚ');return fin(img)
def s3(i,t):
    k=i//3;j=i//2*2;f=shot(2,j);u=t-3.02;g=np.clip(bw(f)*.62+16,0,255);c=cell(g);w=ease(u/.35);o=1-ease((t-4.62)/.25);xc=MX+680+20*math.sin(u*2);hw=(110+260*w)*max(o,.02)
    tear(c,ext(np.clip(f*1.08,0,255)),xc-hw,xc+hw,3+(i//4)%3,26,k);pen(c,matte(2,j),k,ease((t-3.7)/.5))
    caption(c,t,[(3.02,'қабыл-'),(3.4,'қабылдағың'),(3.92,'қабылдағың кел-'),(4.25,'қабылдағың келмеді')],MY+H-120,74);return c
def s5(i,t):
    k=i//3;j=i//2*2;bg=studio(hx('5b5a60'),820,360,700,.08,i=i);full_,a=lit(bg,3,j,img=bw(shot(3,j),1.05,1.2),rim=hx('ffffff'),rs_=.25);fc=ext(full_)
    op=ease((t-6.9)/.55);gap=250*op;xm=MX+805
    z=1.55+.06*(t-6.5);cl=cv2.warpAffine(thermal(shot(4,j),.80),np.float32([[z,0,745-545*z],[0,z,440-430*z]]),(W,H),borderMode=cv2.BORDER_REPLICATE);pu=math.exp(-((t-.21)%.4645)*7);cl=np.clip(cl*(.82+.3*pu),0,255)
    c=cell(cl);tear(c,np.roll(fc,int(-gap*1.2),1),-200,xm-gap*1.2,11,28,k);tear(c,np.roll(fc,int(gap*.8),1),xm+gap*.8,CW+200,11,28,k)
    keep=np.zeros_like(c);keep[MY:MY+H,MX:MX+W]=c[MY:MY+H,MX:MX+W];c=keep
    fr=c[MY:MY+H,MX:MX+W,:3].copy()
    if t>7.55: fr=word(fr,'ЖҮРЕГІМДІ',1200,W/2,770,t,7.6,mode='d')
    c[MY:MY+H,MX:MX+W,:3]=bloom(fr,.12);caption(c,t if t<7.55 else 0,[(6.48,'суы-'),(6.85,'суырыл-'),(7.2,'суырылған')],MY+H-120,84)
    if t>6.95: # pulse line
        x=np.linspace(-60,W+60,240);ph=(x/232.25-t*0)%1;y=430-np.where((ph>.42)&(ph<.58),np.sin((ph-.42)/.16*2*np.pi)*120*(1-abs(ph-.5)*4),0);m=np.zeros((CH,CW),np.uint8);n=int(240*ease((t-6.95)/1.2));cv2.polylines(m,[np.int32(np.stack([MX+x,MY+y],1)[:max(n,2)]*8)],False,255,3,cv2.LINE_AA,3);over(c,np.full(3,255,np.float32),m.astype(np.float32)/255*full(np.ones((H,W),np.float32)),0,0,.9)
    return c
def s6(i,t):
    k=i//3;j=i//2*2;u=t-8.57;c=cell(grid()[MY:MY+H,MX:MX+W]);cx,cy=CW/2,CH/2
    img=c[MY:MY+H,MX:MX+W,:3].copy();img=word(img,'ҚАЙДА',1500,W/2,H/2,t,8.62,hx('4a4746'),h=760);marks(img,t,'ҚАЙДА?');c[MY:MY+H,MX:MX+W,:3]=img
    put(c,*ST['gwen'],cx+440,cy-90,back((t-9.03)/.28)*.98,6+.6*math.sin(k),.6);put(c,*ST['miles'],cx-440,cy+130,back((t-9.26)/.28),-5+.6*math.cos(k),.6)
    im=cv2.resize(shot(3,j,1.1)[40:900,420:1200],(500,552),interpolation=cv2.INTER_AREA);p=polaroid(im,500,552,None,pad=22,foot=92);m=big('ҚАЙДА?','InterBlack',50);over(p[0],INK,m,(p[0].shape[1]-m.shape[1])/2,552+22+28)
    put(c,*p,cx,cy+(1-ease(u/.25))*500,1.12,-3+1.6*math.sin(u*1.5),.65,16)
    q=ease((t-9.6)/.4)
    if q>0: poly(c,[(cx+30+185*math.cos(x),cy-95+215*math.sin(x)) for x in np.linspace(-1.2,5.6,60)],CR,8,k,2,q)
    return c
def threads(k,p):
    r=np.random.default_rng(12);m=np.zeros((CH,CW),np.uint8);sh=m.copy();n=30
    for q in range(n):
        s=np.clip(p*n*.5-q*.45,0,1)
        if s<=0:continue
        a0=np.float32([r.choice([-30,W+30]),r.uniform(-20,H+20)]);b0=np.float32([W-a0[0],r.uniform(0,H)]);e=a0+(b0-a0)*s;pts=np.int32(np.array([a0+[MX,MY],e+[MX,MY]])*8);cv2.polylines(m,[pts],False,255,3,cv2.LINE_AA,3)
        cv2.polylines(sh,[pts+48],False,255,5,cv2.LINE_AA,3)
    return m.astype(np.float32)/255,cv2.blur(sh.astype(np.float32)/255,(7,7))
def s7(i,t):
    k=i//3;j=i//2*2;bg=np.clip(IV*(1.03-.24*(np.hypot(XF-600,YF-400)/800))[...,None]+(NZ[1]-.5)[...,None]*14,0,255)
    bg=word(bg,'БАЙЛА',1260,W/2,280,t,10.42,INK,h=350,op=.20);bg=word(bg,'ДЫҢ',1260,W/2,690,t,10.9,INK,h=350,frm=-1,op=.20)
    img,a=lit(bg,4,j,img=bw(shot(4,j),1.0,1.15),sh=.35);c=cell(img);m,sh=threads(k,ease((t-10.5)/1.6)*1.0)
    face=np.zeros((H,W),np.float32);cv2.ellipse(face,(560,470),(175,250),0,0,360,1,-1);hole=1-full(cv2.GaussianBlur(face,(0,0),30))*.9
    over(c,np.zeros(3,np.float32),sh*hole*full(np.ones((H,W),np.float32)),0,0,.45);over(c,CR,m*hole)
    if t<11.78: fr=c[MY:MY+H,MX:MX+W,:3].copy();c[MY:MY+H,MX:MX+W,:3]=word(fr,'БАЙЛАДЫҢ',1190,W/2,830,t,10.5,CR,h=190)
    if t>11.78: fr=c[MY:MY+H,MX:MX+W,:3].copy();c[MY:MY+H,MX:MX+W,:3]=word(fr,'МЕНІ?',900,W/2,800,t,11.8,CR,h=250)
    return c
def s8(i,t):
    j=i//2*2;u=t-12.26;bg=eclipse(u,i);bg=word(bg,'БҰЛ ҚИЯЛ',1180,W/2,160,t,12.3)
    for who,(x,y,s,t0) in enumerate([(215,560,1.25,12.4),(545,560,1.10,12.55)]):
        g,a=dancer(who,i);g=np.clip(g*.92,0,255);a=cv2.GaussianBlur(a,(0,0),1)*np.clip((a.shape[0]-np.arange(a.shape[0])[:,None]-4)/90,0,1);v=ease((t-t0)/.3)
        if v>0:
            y2=y+(1-v)*160-26*math.sin(u*3+who);ha,hm=rs(None,cv2.GaussianBlur(a,(0,0),16),s,0);over(bg,np.float32([255,190,110]),hm,x-hm.shape[0]/2,y2-hm.shape[0]/2,.55*v);put(bg,g,a,x,y2,s,(5 if who==0 else -5)*math.sin(u*3),0,0,v)
    img,a=lit(bg,3,j,rim=np.float32([255,200,120]),rs_=1.,sc=1.05,dx=150);marks(img,t,'ҚИЯЛ');return fin(img,.25)
def tri(v,n): v=np.mod(v,2*n);return np.where(v>n,2*n-v,v).astype(np.float32)
def smoke(i,u):
    q=[]
    x=XF[::4,::4];y=YF[::4,::4];n1=NZ[0][::4,::4];n2=NZ[1][::4,::4];f=lambda n,X,Y:cv2.remap(n,tri(X/4,W//4-1),tri(Y/4,H//4-1),cv2.INTER_LINEAR)
    a=f(n1,x*.8+i*3.,y*.8-i*5.);b=f(n1,x*.8+400-i*2.,y*.8+300-i*4.);d=f(n2,x+(a-.5)*620,y+(b-.5)*620-i*4.);e=f(n1,x+(d-.5)*500,y-i*6.+(a-.5)*400)
    s=np.clip((d*.55+e*.55-.42)*3.2,0,1);front=np.clip((u*1500-y*.9+(a-.5)*700)/420,0,1);return cv2.resize((s*front).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def s10(i,t):
    """poison: acid light + smoke pouring down"""
    j=i//2*2;u=t-14.28;AC=hx('b6ff2e');s=smoke(i,u+.12);l=np.exp(-((XF-820)/520)**2-((YF-80)/760)**2);bg=np.clip(AC*(s*l*1.05)[...,None]*np.float32([.55,.85,.75])+hx('0c120a'),0,255)
    bg=word(bg,'У',300,165,300,t,14.28,IV,h=420);bg=bg*(1-.55*(s*l)[...,None])+AC*(s*l*.42)[...,None]
    img,a=lit(bg,4,j,img=np.clip(bw(shot(4,j),.95,1.25)*np.float32([.72,1.0,.92]),0,255),rim=AC,rs_=.85);s2_=s[:,::-1]*np.clip((YF-560)/420,0,1)*.42;img=img*(1-s2_[...,None])+AC*np.float32([.5,.8,.7])*s2_[...,None]
    img=word(img,'ҚҰЙҒАНДАЙ',1200,W/2,810,t,14.42,IV,h=230);marks(img,t,'У');return fin(img,.3)
def s11(i,t):
    k=i//3;j=i//2*2;img=grid()[MY:MY+H,MX:MX+W].copy();img=word(img,'ҚҰПИЯ',1200,W/2,250,t,15.92,IV,h=360);marks(img,t,'ҚҰПИЯ');c=cell(img);a=matte(3,j);o=polycut(a,k//2)
    f=bw(shot(3,j),1.12,1.25)*a[...,None]+CR*(.75+.35*TOOTH[k%3][:H,:W,None])*(1-a[...,None]);M=np.float32([[.92,0,W*.04-60],[0,.92,H*.08]]);f=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REPLICATE);a2=cv2.warpAffine(a,M,(W,H));o=cv2.warpAffine(o,M,(W,H));e=cv2.dilate(o,np.ones((9,9)))
    over(c,np.zeros(3,np.float32),cv2.blur(full(e),(31,31)),14,16,.65);over(c,hx('f7f4ee'),e,MX,MY);over(c,f,o,MX,MY)
    hy=int(np.argmax(a2[:,560:900].max(1)>.5));xs=np.where(a2[min(hy+135,H-1),440:940]>.5)[0]+440;ex=xs.mean() if len(xs) else 720;ey=hy+122;p=ease((t-16.35)/.14)
    if p>0: w=290*p;pts=np.int32([[MX+ex-150,MY+ey-34],[MX+ex-150+w,MY+ey-40],[MX+ex-150+w,MY+ey+26],[MX+ex-150,MY+ey+32]]);m=np.zeros((CH,CW),np.uint8);cv2.fillPoly(m,[pts],255,cv2.LINE_AA);over(c,INK,m.astype(np.float32)/255)
    return c
def sP(i,t):
    k=i//3;u=t-16.86;img=grid()[MY:MY+H,MX:MX+W].copy();c=cell(marks(img,t,'MILES / GWEN'))
    for q,(x,y,an,s) in enumerate([(350,290,-4,1.32),(930,270,3,1.32),(900,690,-3,1.32),(330,690,4,1.08)]):
        v=(u-q*.07)/.13
        if v>0: put(c,*CARDS[q],MX+x,MY+y,s*(1.35-.35*ease(v)),an*(2-ease(v)),.6,15,min(1,v*2))
    return c
def s12(i,t):
    """doors of light open"""
    k=i//3;j=i//2*2;u=t-17.34;op=ease((u-.02)/.75);hw=6+500*op;x0=640;d=np.abs(XF-x0);sl=np.clip((hw-d)/1.5+.5,0,1);glow_=np.exp(-np.clip(d-hw,0,None)/(60+130*op))
    L=(sl*(1.0-.22*np.clip(YF/H-.2,0,1)))[...,None];bg=hx('0d0c0e')*(1-L)+hx('f4efe6')*L+hx('ffd9b0')*(glow_*(1-sl)*.42)[...,None]
    img,a=lit(bg,2,j,rim=hx('fff0dc'),rs_=.8,sh=.25);img=word(img,'АШЫЛДЫ',1210,W/2,770,t,17.40,mode='d',h=270);marks(img,t,'АШЫЛДЫ',hx('8a8580'));c=fin(img,.12)
    for q,(n,x,y,an) in enumerate([(2,215,190,-3),(1,1105,165,3)]):
        v=(t-17.8-q*.23)/.14
        if v>0: put(c,*CARDS[n],MX+x,MY+y,.80*(1.3-.3*ease(v)),an,.55,13,min(1,v*2))
    return c
def s13(i,t):
    k=i//3;j=i//2*2;bg=studio(hx('a3141e'),640,360,640,.07,i=i)
    img,a=lit(bg,1,j,rim=hx('ff5a48'),rs_=.7,sc=.98,dx=-120);cc=cell(img)
    for q,(n,x,y,an,t0) in enumerate([(2,205,200,-2.5,18.95),(1,1075,200,2.5,19.16),(3,195,500,2,19.4),(0,1085,490,-2,19.64)]):
        v=(t-t0)/.14
        if v>0: put(cc,*CARDS[n],MX+x,MY+y,(.86 if n!=3 else .78)*(1.3-.3*ease(v)),an,.6,14,min(1,v*2))
    fr=cc[MY:MY+H,MX:MX+W,:3].copy();fr=word(fr,'АРАМЫЗДА',1210,W/2,800,t,18.78,mode='d',h=230);cc[MY:MY+H,MX:MX+W,:3]=bloom(fr,.18);return cc
S.CUT=[(a,globals().get(f.__name__,f)) for a,f in S.CUT]
