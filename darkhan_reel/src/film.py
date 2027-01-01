import skia,numpy as np,cv2,math,sys,os,subprocess
W,H,FPS=1080,1920,30; OFF=.6; DUR=26.5; N=int(DUR*FPS)
INK=(78,72,80); BLUE=(70,60,208); PAPER=(250,248,250); YEL=(255,226,74)
TF={k:skia.Typeface.MakeFromFile(f"f/{f}.ttf") for k,f in dict(L="inter-tight-300",B="inter-tight-700",X="inter-tight-800",H="pangolin-400",S="marck-script-400").items()}
cl=lambda x,a=0,b=1:max(a,min(b,x))
def ss(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def eo(a,b,x): x=cl((x-a)/(b-a)); return 1-(1-x)**3
def P(c,a=1,w=None,blur=0):
    p=skia.Paint(AntiAlias=True,Color=skia.Color(*c,int(255*cl(a))))
    if w: p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(skia.Paint.kRound_Cap);p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return p
def img(a): return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType,copy=True)
def pimg(a):
    a=a.astype(np.float32); al=np.maximum(a[...,3:],1)/255; return img(np.dstack([(a[...,:3]/al).clip(0,255),a[...,3]]).astype(np.uint8))
_C={}
def SK(n,v):
    if (n,v) not in _C:
        a=np.load(f"c/{n.rstrip('F')}{v}.npy")
        if n in("beanieF","magF"): h=a.shape[0]; f=np.clip((h*.97-np.arange(h)[:,None]+40*np.sin(np.arange(a.shape[1])/37))/(h*.2),0,1)[...,None]; a=(a*f).astype(np.uint8)
        _C[n,v]=pimg(a)
    return _C[n,v]
SO=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def put(c,im,cx,cy,w,rot=0,a=1,glow=None):
    s=w/im.width(); c.save();c.translate(cx,cy);c.rotate(rot);c.scale(s,s);c.translate(-im.width()/2,-im.height()/2)
    if glow:
        p=skia.Paint(ImageFilter=skia.ImageFilters.DropShadowOnly(0,0,glow[1]/s,glow[1]/s,skia.Color(*glow[0]))); c.drawImage(im,0,0,SO,p); c.drawImage(im,0,0,SO,p)
    c.drawImage(im,0,0,SO,skia.Paint(Alphaf=a)); c.restore()
# ---------- текст
def tw(s,f,z): return skia.Font(TF[f],z).measureText(s)-(z*.045*(len(s)-1) if f in "LBX" else 0)
def txt(c,s,x,y,z,f="B",col=(255,255,255),a=1,blur=0,al="c",p=None):
    F=skia.Font(TF[f],z);F.setSubpixel(True);F.setEdging(skia.Font.Edging.kAntiAlias)
    x-= {"c":tw(s,f,z)/2,"l":0,"r":tw(s,f,z)}[al]; p=p or P(col,a,blur=blur)
    for ch in s: c.drawString(ch,x,y,F,p); x+=F.measureText(ch)-(z*.045 if f in "LBX" else 0)
def word(c,T,t0,s,x,y,z,f="L",t1=99,hi=True,al="c",col=(255,255,255),sh=True,a=1):
    """появление слова: снизу, из блюра, жёлтое -> белое"""
    if T<t0 or T>t1+.18: return
    k=eo(t0,t0+.28,T); o=1-ss(t1,t1+.18,T); m=ss(t0+.16,t0+.5,T) if hi else 1
    cc=tuple(int(YEL[i]*(1-m)+col[i]*m) for i in range(3)); yy=y+(1-k)*z*.45-(1-o)*z*.2; b=(1-k)*z*.13+(1-o)*z*.1
    if sh: txt(c,s,x,yy+3,z,f,(0,0,0),.5*k*o*a,z*.09+5,al)
    txt(c,s,x,yy,z,f,cc,k*o*a,b if b>.4 else 0,al)
# ---------- рисованная линия
def nz(n,amp,r,step=7):
    m=max(4,n//step+2); return np.interp(np.linspace(0,m-1,n),np.arange(m),r.randn(m)*amp)
def line(c,pts,col=INK,w=3,amp=2,seed=0,a=.9,double=True,prog=1):
    pts=np.asarray(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; 
    if d[-1]<1 or prog<=0: return
    n=max(6,int(d[-1]/9)); u=np.linspace(0,d[-1],n); q=np.c_[np.interp(u,d,pts[:,0]),np.interp(u,d,pts[:,1])]
    for k in range(2 if double else 1):
        r=np.random.RandomState(seed*7+k); z=q+np.c_[nz(n,amp,r),nz(n,amp,r)]; z=z[:max(2,int(n*prog))]
        b=skia.Path();b.moveTo(*z[0]); [b.lineTo(*v) for v in z[1:]]; c.drawPath(b,P(col,a*(1 if k==0 else .5),w*(1 if k==0 else .6)))
def poly(pts): b=skia.Path(); b.addPoly([skia.Point(float(x),float(y)) for x,y in pts],True); return b
def hatch(c,pts,ang=40,gap=7,seed=0,a=.8,w=3.2,col=INK,fill=True,edge=True):
    pts=np.asarray(pts,float); b=poly(pts)
    if fill: c.drawPath(b,P(PAPER))
    c.save();c.clipPath(b,True); cx,cy=pts.mean(0); R=np.hypot(*(pts-[cx,cy]).T).max()+10; r=np.random.RandomState(seed)
    c.translate(cx,cy);c.rotate(-ang)
    if gap:
        y=-R
        while y<R: 
            c.drawLine(-R,y+r.randn()*3,R,y+r.randn()*3,P(col,a*r.uniform(.6,1),w*r.uniform(.6,1.2))); y+=gap*r.uniform(.6,1.4)
    c.restore()
    if edge: line(c,np.r_[pts,pts[:1]],col,2.6,1.3,seed)
def scrib(c,cx,cy,R,n,seed,prog=1,col=BLUE,w=3.2,a=.85,ph=0,sq=1):
    r=np.random.RandomState(seed); m=int(n*46); th=np.linspace(0,n*2*np.pi,m)+ph
    rad=R*np.clip(.72+nz(m,.24,r,22),.15,1.25); ox,oy=nz(m,R*.11,r,40),nz(m,R*.11,r,40)
    x,y=cx+ox+rad*np.cos(th),cy+oy+rad*sq*np.sin(th); k=max(2,int(m*cl(prog)))
    b=skia.Path();b.moveTo(x[0],y[0]); [b.lineTo(u,v) for u,v in zip(x[1:k],y[1:k])]; c.drawPath(b,P(col,a,w))
_pap=None
def paper(c,bo):
    global _pap
    if _pap is None:
        r=np.random.RandomState(1); n=cv2.GaussianBlur(r.randn(H,W).astype(np.float32),(0,0),1.1)*5
        _pap=img(np.dstack([np.clip(np.array(PAPER)+n[...,None]-1,0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]))
    c.drawImage(_pap,0,0)
def frame_(c,bo):
    for a,b in [((44,52),(1036,46)),((1036,46),(1030,1868)),((1030,1868),(48,1872)),((48,1872),(44,52))]: line(c,[a,b],INK,3,2.5,bo*3+a[0],.65)
def hand(c,T,rows,y=250,z=92,x=92):
    """рукописный текст; rows=[[(t,слово,синее?)],...]; подложка-бумага, чтобы читалось"""
    for ri,row in enumerate(rows):
        zz=max(q[3] if len(q)>3 else z for q in row); xx=x
        if ri: y+=max(zz*.98,pz*.9)
        pz=zz
        for t,s,bl,*_ in row:
            if T>=t:
                n=1+int((T-t)/.028); q=s[:n]; zk=(_[0] if _ else z); txt(c,q,xx,y,zk,"H",al="l",p=(lambda p:(p.setColor(skia.Color(*PAPER)),p)[1])(P(PAPER,1,18)))
                txt(c,q,xx,y,zk,"H",BLUE if bl else (64,58,66),al="l")
            xx+=tw(s+" ","H",_[0] if _ else z)
# ---------- живой план
def live(c,T,d,i,z,cy=.40,bg=None,front=None):
    i=int(cl(i,1,len(os.listdir(d)))); im=cv2.imread(f"{d}/{i:04d}.jpg")[:,:,::-1].astype(np.float32); m=cv2.imread(f"{d}m/{i:04d}.png",0)
    im=im+.5*(im-cv2.GaussianBlur(im,(0,0),1.3)); x=im/255; x=x.clip(0,1); x=x*.94+.10*(x*x*(3-2*x)-x)*3; im=(x*255).clip(0,255)
    s=W/im.shape[1]*z; fx,fy=.5*im.shape[1],cy*im.shape[0]
    M=np.float32([[s,0,W/2-fx*s],[0,s,cy*H-fy*s]])
    im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0,255); m=cv2.warpAffine(m,M,(W,H))
    a=np.dstack([im,np.full((H,W),255)]).astype(np.uint8); c.drawImage(img(a),0,0)
    if bg: bg(c); a[...,3]=m; c.drawImage(img(a),0,0)
    g=skia.GradientShader.MakeRadial(skia.Point(W/2,H*.45),1150,[skia.Color(0,0,0,0),skia.Color(0,0,0,25),skia.Color(0,0,0,165)],[0,.55,1]); c.drawPaint(skia.Paint(Shader=g))
    if front: front(c)
# ---------- сцены (T = время голоса)
def s_sit(c,T,bo):
    u=(T+OFF)/7.2; z=1.0+.30*(u*.75+.25*u*u)                    # медленный непрерывный зум
    def bg(c):
        zz=640; y=690-30*u; on=eo(2.2,2.5,T); off=1-ss(4.5,4.8,T)
        if T<2.2 or off<=0: return
        txt(c,"3",285-8*u,y+(1-on)*120,zz,"X",YEL if T<2.5 else (255,246,214),on*off,(1-on)*50+(1-off)*40)
        k=eo(3.42,3.75,T)
        c.save();c.clipRect(skia.Rect(540,0,1080,y+12)); 
        if k<1: txt(c,"6",800+8*u,y+(1-on)*120-k*560,zz,"X",YEL if T<2.5 else (255,246,214),on*off*(1-k*.6),(1-on)*50)
        if k>0: txt(c,"7",800+8*u,y+(1-k)*560,zz,"X",YEL,off,(1-k)*18+(1-off)*40)
        c.restore()
    def fr(c):
        y=1120
        word(c,T,.0,"знаешь,",235,y,60,t1=1.95); word(c,T,.54,"я",540,y,60,t1=1.95); word(c,T,.66,"думал",835,y,60,t1=1.95)
        word(c,T,.98,"буду жить",540,y+112,128,"B",t1=1.95)
        word(c,T,2.0,"до",540,y+40,96,t1=3.0); word(c,T,3.08,"до",400,y+40,96,t1=4.5); word(c,T,3.96,"лет",660,y+52,150,"S",t1=4.5,col=(255,240,190))
        word(c,T,4.5,"и,",140,y+46,76,t1=6.9); word(c,T,5.5,"короче…",585,y+46,138,"B",t1=6.9)
    live(c,T,"A",1+(T+OFF)*30,z,.36,bg,fr)
def digit(c,s,x,y,z,seed):
    f=skia.Font(TF["X"],z); p=f.getPath(f.textToGlyphs(s)[0]); p.transform(skia.Matrix.Translate(x,y)); c.drawPath(p,P(PAPER)); c.save();c.clipPath(p,True); r=np.random.RandomState(seed)
    for k in range(-40,60): c.drawLine(x+k*9-100,y+20,x+k*9+120,y-z-20,P(INK,r.uniform(.4,.8),3))
    c.restore(); c.drawPath(p,P(INK,.9,4)); b=p.getBounds(); return b.centerX(),b.top()
def s_cake(c,T,bo):
    paper(c,bo); c.save(); k=1+.05*ss(6.6,8.3,T); c.translate(540,1150);c.scale(k,k);c.translate(-540,-1150)
    el=lambda cx,cy,a,b,s=0,e=2*np.pi:[(cx+a*math.cos(u),cy+b*math.sin(u)) for u in np.linspace(s,e,40)]
    hatch(c,el(540,1640,400,48),8,10,bo,.45); 
    for (a,b,yt,yb,g) in [(330,62,1340,1610,13),(235,46,1130,1330,9)]:
        side=el(540,yb,a,b,0,np.pi)+el(540,yt,a,b,np.pi,0)[::1]; hatch(c,side,48,g,bo+g,.75); hatch(c,el(540,yt,a,b),0,0,bo)
        xs=np.linspace(540-a,540+a,60); base=yt+b*np.sqrt(np.clip(1-((xs-540)/a)**2,0,1)); dr=base+28+26*np.abs(np.sin(np.arange(60)*.55+g)); hatch(c,list(zip(xs,base))+list(zip(xs,dr))[::-1],0,0,bo+3); 
    out=eo(7.24,7.44,T)
    for s,x,sd in [("3",388,1),("7",552,2)]:
        cx,ty=digit(c,s,x,1140,250,bo*2+sd); line(c,[(cx,ty),(cx+3,ty-26)],INK,5,1,bo); 
        if T<7.44:
            r=np.random.RandomState(bo*5+sd); h=92*(1-out)+r.randn()*6; lx=out*70+r.randn()*5; fy=ty-20
            for q in (1,.55): 
                v=np.linspace(0,1,14); wd=26*q*np.sin(np.pi*v**.75); L=[(cx-d+lx*a*a,fy-h*q*a) for d,a in zip(wd,v)]+[(cx+d+lx*a*a,fy-h*q*a) for d,a in zip(wd,v)][::-1]; line(c,L+L[:1],BLUE,4,1.5,bo+sd)
            if T<7.2: scrib(c,cx,fy-50,95,3,bo+sd,1,w=2,a=.35)
        else:
            g=cl((T-7.4)/.9); v=np.linspace(0,1,40); line(c,[(cx+50*math.sin(a*7+sd+T*3)*a**.6+a*60,ty-30-a*430) for a in v],INK,3.4,2,bo,.75,prog=eo(0,1,g)**.7)
    c.restore(); frame_(c,bo); hand(c,T,[[(6.95,"и",0),(7.24,"умру",1,150)],[(7.94,"потом…",0)]],300,120)
    c.drawRect(skia.Rect(0,0,W,H),P((30,26,34),.28*ss(7.3,7.9,T)))
def path_y(x): return 1290+70*np.sin(x/330)+40*np.sin(x/140+1)
def lifeline(c,x0,x1,bo,amp=2): 
    xs=np.linspace(x0,x1,max(8,int((x1-x0)/22))); line(c,np.c_[xs,path_y(xs)],BLUE,7,amp,bo%3)
def tick(c,x,s,bo,z=64,col=INK):
    y=path_y(x); line(c,[(x,y-26),(x,y+26)],INK,5,1.5,bo+int(x)%50); txt(c,s,x,y+96,z,"H",col)
def s_life(c,T,bo):
    paper(c,bo); v=bo%3; u=ss(8.25,10.1,T)*.9+.1*cl((T-8.3)/2.2); hx=420+u*2750; cam=hx-620
    c.save(); c.translate(-cam,0)
    for x in range(-200,4200,46): c.drawLine(x,1560+8*math.sin(x),x+30,1560+8*math.sin(x*1.3),P(INK,.25,3))
    for n,x,y,w,ro in [("cap",560,900,640,-3),("beanie",1290,860,640,2),("mag",2010,870,900,-2)]:
        put(c,SK(n+'F',v),x,y+6*math.sin(x+T*3),w,ro)
    c.save();c.translate(2700,830);c.rotate(3+math.sin(T*3));c.drawRect(skia.Rect(-246,-326,246,326),P((40,36,44),.25,blur=14));c.drawRect(skia.Rect(-240,-320,240,320),P((255,255,255)));put(c,SK("paint",0),0,0,450);c.restore()
    lifeline(c,-100,min(hx,3100),bo)
    for x,s in [(300,"0"),(1000,"10"),(1700,"20"),(2400,"30")]: 
        if hx>x: tick(c,x,s,bo)
    if hx>=2960:
        y=path_y(3100); k=ss(2960,3130,hx); txt(c,"37",3085,y+150,130,"H",BLUE,k)
        if hx>3060: line(c,[(3040,y-60),(3160,y+60)],BLUE,11,2,bo,prog=ss(9.9,10.05,T)); line(c,[(3160,y-60),(3040,y+60)],BLUE,11,2,bo+1,prog=ss(10.02,10.18,T))
    if hx<3100: c.drawCircle(hx,path_y(hx),15,P(BLUE))
    c.restore(); frame_(c,bo); hand(c,T,[[(8.3,"я примерно так",0)],[(9.18,"представлял",0)],[(10.04,"свою жизнь",1,118)]],230,90)
def star(cx,cy,R,rot=0): return [(cx+(R if k%2==0 else R*.45)*math.sin(k*math.pi/5+rot),cy-(R if k%2==0 else R*.45)*math.cos(k*math.pi/5+rot)) for k in range(11)]
def s_stage(c,T,bo):
    paper(c,bo); v=bo%3; z=1+.06*ss(10.5,12.3,T)+.22*eo(12.34,12.5,T); c.save();c.translate(540,1000);c.scale(z,z);c.translate(-540,-1000)
    for x,tx,s in [(120,330,1),(960,760,2)]:
        q=[(x-20,120),(x+20,120),(tx+230,1700),(tx-230,1700)]; hatch(c,q,70 if s==1 else 110,26,bo+s,.22,fill=False,edge=False); line(c,[q[0],q[3]],INK,2,2,bo,.4);line(c,[q[1],q[2]],INK,2,2,bo+1,.4)
    g=eo(11.3,12.2,T)
    for k in range(7):
        if T>11.25: line(c,star(540,1000,(250+k*62)*max(.05,g),.03*k*math.sin(bo+k)),BLUE,4,7,bo*3+k,.9,prog=cl(g*2-k*.1))
    if T<12.34: put(c,SK("stage",v),600,1190,1290)
    else: put(c,SK("mag",v),560,1130,1500)
    for row,(y0,n,sc) in enumerate([(1690,9,.8),(1800,7,1.1)]):               # зал
        for k in range(n):
            r=np.random.RandomState(k+row*40); x=(k+.5+r.uniform(-.2,.2)+(row*.3))*1180/n-40; y=y0+r.randn()*14-15*abs(math.sin(T*7+k*1.7)); q=sc
            if r.rand()<.45: e=r.choice([-1,1]); hatch(c,[(x+e*62*q,y+130*q),(x+e*78*q,y-120*q),(x+e*104*q,y-125*q),(x+e*100*q,y+140*q)],60,7,bo+k,.9)
            hatch(c,[(x-95*q,y+400),(x-88*q,y+105*q),(x-40*q,y+66*q),(x+40*q,y+66*q),(x+88*q,y+105*q),(x+95*q,y+400)],44,6.5,bo+k,.9)
            hatch(c,[(x+45*q*math.cos(a),y+56*q*math.sin(a)) for a in np.linspace(0,6.28,20)],30+k*9,5.5,bo+k,.95)
    c.restore(); frame_(c,bo); hand(c,T,[[(10.6,"я думал,",0),(11.1,"сейчас",0)],[(11.24,"я буду",0)],[(11.68,"звездой",1,170)]],220,90)
_cos=None
def cosmos(c,T):
    global _cos
    if _cos is None:
        r=np.random.RandomState(4); s=skia.Surface(1500,2400); q=s.getCanvas(); q.clear(skia.Color(9,7,16)); cols=[(120,62,190),(34,140,120),(60,84,210),(214,112,44),(178,44,110)]
        for k in range(75):
            col=cols[r.randint(5)]; x,y=r.uniform(0,1500),r.uniform(0,2400); L=r.uniform(90,260); a=math.atan2(y-1200,x-750)+r.randn()*.25
            for j in range(34):
                px,py=x+r.randn()*55,y+r.randn()*55; q.drawLine(px,py,px+L*math.cos(a),py+L*math.sin(a),P(col,r.uniform(.07,.3),r.uniform(3,9)))
        a=s.toarray(colorType=skia.kRGBA_8888_ColorType); n=cv2.GaussianBlur(r.rand(2400,1500).astype(np.float32),(0,0),1); a=a.copy(); a[...,:3]=(a[...,:3]*np.clip((n-.38)*6,.15,1)[...,None]); _cos=img(a)
    return _cos
def s_boom(c,T,bo):
    u=T-13.3; col=ss(14.12,14.62,T); z=1+.16*eo(0,1.2,u); c.clear(skia.Color(0,0,0)); sh=(1-eo(13.48,14.0,T))*16 if T>13.48 else 0; r=np.random.RandomState(int(T*30))
    c.save();ir=skia.Path();ir.addCircle(540,860,max(.1,1300*(1-col)));c.clipPath(ir,True);c.translate(540+r.randn()*sh,960+r.randn()*sh);c.scale(z,z); c.drawImage(cosmos(c,T),-750,-1200)
    r=np.random.RandomState(7); k=eo(13.48,14.15,T); cs=[YEL,(255,120,70),(90,225,215),(190,120,255),(255,255,255),(255,80,140)]
    for i in range(70): x,y=r.uniform(-700,700),r.uniform(-1100,1100); s=r.uniform(3,10)*(1+.4*math.sin(T*12+i)); w=P((255,255,255),.8,2.5); c.drawLine(x-s,y,x+s,y,w);c.drawLine(x,y-s,x,y+s,w)
    if T>13.48:
        for i in range(130):
            a=r.uniform(0,6.283); R0=r.uniform(.25,1.1); L=r.uniform(.12,.4); q=cs[r.randint(6)]; r1=R0*1150*k; r0=max(0,r1-L*700*(1.15-k)-30); c.drawLine(math.cos(a)*r0,math.sin(a)*r0,math.cos(a)*r1,math.sin(a)*r1,P(q,.9,r.uniform(3,11)))
        for i in range(4): line(c,[(x-540,y-960) for x,y in star(540,960,(260+i*190)*k+30,i*.1)],cs[i],7,6,bo+i,.85*(1-.5*k))
    put(c,SK("beanie",bo%3),0,330+12*math.sin(T*5),1060,-4+4*u,glow=((225,225,255),9)); c.restore()
    if T>13.48 and col<.5:
        ks=eo(13.48,13.7,T); x=540-tw("ВЗРЫВАТЬ","X",196)/2; c.save();c.translate(540,400);c.scale(1.5-.5*ks,1.5-.5*ks);c.translate(-540,-400)
        for i,ch in enumerate("ВЗРЫВАТЬ"): txt(c,ch,x,430+14*math.sin(i*2+T*9),196,"X",(0,0,0),.6*ks,16,"l"); txt(c,ch,x,430+14*math.sin(i*2+T*9),196,"X",[YEL,(255,110,90),(110,235,230),(215,170,255)][i%4],ks,0,"l"); x+=tw(ch,"X",196)-196*.045
        c.restore()
    if 13.48<=T<13.58: c.drawPaint(P((255,255,255),.85*(1-(T-13.48)/.1)))
    if T>14.1: word(c,T,14.16,"а",380,960,62,sh=False); word(c,T,14.6,"потом",640,960,62,sh=False)
def s_black(c,T,bo):
    c.clear(skia.Color(0,0,0)); word(c,T,14.16,"а",380,960,62,sh=False,t1=15.45); word(c,T,14.6,"потом",640,960,62,sh=False,t1=15.45); word(c,T,14.9,"всё.",540,1100,150,"B",t1=15.5,sh=False)
def s_mind(c,T,bo):
    u=(T-15.7)/2.5; z=1.34+.10*u; un=ss(17.3,18.05,T); cx,cy=540,560
    def bg(c):
        if un<1: 
            scrib(c,cx,cy,330*(1-.5*un),15*(1-un)+.6,bo%4+3,1,(122,112,255),5,.95*(1-un),T*2.2); scrib(c,cx,cy,240*(1-.5*un),8*(1-un)+.5,bo%4+9,1,(190,184,255),3,.7*(1-un),-T*2)
        if un>0: xs=np.linspace(-20,1100,60); line(c,np.c_[xs,cy-10+(1-un)*150*np.sin(xs/60+T*9)*np.exp(-((xs-cx)/330)**2)],(140,130,255),9,1.2,bo,1,prog=un*1.05)
    def fr(c):
        y=1180; word(c,T,15.9,"но",170,y,60,t1=17.1); word(c,T,16.2,"в какой-то",500,y,60,t1=17.1); word(c,T,16.64,"момент",880,y,60,t1=17.1); word(c,T,16.84,"что-то я",540,y+84,60,t1=17.3)
        f,z2=[("B",170),("S",215),("X",176),("B",170)][int(cl((T-17.4)/.17,0,3))]; word(c,T,17.38,"передумал",540,y+80,z2 if f!="S" else 205,f)
    live(c,T,"B",1+(T-15.7)*30,z,.36,bg,fr)
def photo(c,n,cx,cy,w,rot,bo,h): 
    im=SK(n,bo%3); s=w/im.width(); c.save();c.translate(cx,cy);c.rotate(rot); R=skia.Rect(-w/2,-h/2,w/2,h/2); c.save();c.clipRect(R,True);put(c,im,0,0,max(w,h*im.width()/im.height()));c.restore()
    q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2),(-w/2,-h/2)]; line(c,q,INK,5,2.5,bo); c.restore()
def sun(c,x,y,R,bo,p=1):
    scrib(c,x,y,R,7,bo%3+2,p)
    for k in range(14): 
        a=k*math.tau/14+bo*.02; line(c,[(x+R*1.3*math.cos(a),y+R*1.3*math.sin(a)),(x+R*(1.75+.12*(k%2))*math.cos(a),y+R*(1.75+.12*(k%2))*math.sin(a))],BLUE,5,2,bo+k,prog=cl(p*2-1))
def s_health(c,T,bo):
    paper(c,bo); z=1+.05*(T-18.1)
    c.save();c.translate(540,1150);c.scale(z,z);c.translate(-540,-1150)
    if T<20.3: photo(c,"yurt",540,1250,930,-1,bo,985); sun(c,330,930,86,bo,eo(18.9,19.7,T))
    else:
        photo(c,"bar",540,1190,880,1.2,bo,1180); g=eo(20.44,21.0,T)
        for k,(x,y,s) in enumerate([(165,720,60),(915,780,76),(880,1690,54),(200,1660,70)]):
            v=np.linspace(0,math.tau,40); line(c,[(x+s/16*16*math.sin(a)**3,y-s/16*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in v],BLUE,7,3,bo+k,prog=cl(g*1.6-k*.15))
    c.restore(); frame_(c,bo)
    if T<20.3: hand(c,T,[[(18.12,"захотелось",0)],[(18.96,"быть",0)],[(19.78,"здоровым,",1,160)]],215,92)
    else: hand(c,T,[[(20.44,"счастливым",1,164)]],300)
def walker(c,x,y,h,age,ph,bo):
    """фигурка, идущая по линии: с годами сутулится и берёт трость"""
    s=h/300; b=age*55*s; hip=(x,y-140*s); sh=(x+b*.5,y-235*s); hd=(x+b,y-285*s+age*14*s)
    for q in (0,math.pi):
        a=.5*math.sin(ph+q)*(1-.45*age); k=(x+70*s*math.sin(a)+6*s,y-72*s); f=(k[0]+60*s*math.sin(a-.25),y-4*s-max(0,math.cos(ph+q))*16*s)
        o=15*s; hatch(c,[(hip[0]-o,hip[1]),(hip[0]+o,hip[1]),(k[0]+o*.8,k[1]),(f[0]+o*.7,f[1]),(f[0]-o*.7,f[1]),(k[0]-o*.8,k[1])],40,5,bo+int(q),.95); line(c,[f,(f[0]+26*s,f[1]+2)],INK,6,1,bo)
    hatch(c,[(hip[0]-24*s,hip[1]+6),(hip[0]+24*s,hip[1]+6),(sh[0]+30*s,sh[1]+6*s),(sh[0]+14*s,sh[1]-16*s),(sh[0]-18*s,sh[1]-14*s),(sh[0]-30*s,sh[1]+14*s)],50,7,bo,.8)
    hatch(c,[(hd[0]+25*s*math.cos(a),hd[1]+30*s*math.sin(a)) for a in np.linspace(0,6.28,18)],0,0,bo); hatch(c,[(hd[0]+27*s*math.cos(a),hd[1]-3*s+31*s*math.sin(a)) for a in np.linspace(2.4,5.6,12)],60,4 if age<.5 else 9,bo,.9,edge=False); scrib(c,hd[0]-30*s,hd[1]-14*s,13*s,3,bo,1,INK,2.5)
    a=.6*math.sin(ph); hn=(sh[0]+(62 if age>.4 else 50*math.sin(ph)+10)*s,sh[1]+85*s); line(c,[sh,((sh[0]+hn[0])/2-8*s,sh[1]+50*s),hn],INK,5*s+2,1,bo)
    if age>.4: line(c,[hn,(hn[0]+18*s,path_y(hn[0]+18*s)+3)],INK,6,1,bo)
def s_old(c,T,bo):
    paper(c,bo); u=ss(21.05,22.95,T); hx=3080+u*3350; cam=hx-430-90*u
    c.save();c.translate(-cam,0)
    for x in range(2400,7400,46): c.drawLine(x,1560+8*math.sin(x),x+30,1560+8*math.sin(x*1.3),P(INK,.25,3))
    mx=np.arange(2300,7700,130); r=np.random.RandomState(3); my=900-r.rand(len(mx))*260*(np.arange(len(mx))%2); off=cam*.55-1400
    hatch(c,[(mx[0]+off,1130),*[(x+off,y) for x,y in zip(mx,my)],(mx[-1]+off,1130)],55,17,bo%3,.3,fill=False)
    lifeline(c,2300,max(hx+40,3080),bo); y=path_y(3100); txt(c,"37",3090,y+150,130,"H",(150,146,156)); line(c,[(3000,y+100),(3190,y+112)],BLUE,10,3,bo,prog=ss(21.1,21.3,T))
    for x,s in [(3700,"45"),(4350,"55"),(5000,"65"),(5650,"75"),(6300,"85")]:
        if hx>x-60: tick(c,x,s,bo,90)
    walker(c,hx,path_y(hx)-2,470,cl((u-.25)/.6),u*34,bo); c.restore()
    frame_(c,bo); hand(c,T,[[(21.18,"до",0),(21.96,"старости",1,160)],[(22.66,"дожить",0,120)]],290,110)
def s_kids(c,T,bo):
    paper(c,bo); z=1.09-.06*ss(22.95,24.2,T); c.save();c.translate(560,1300);c.scale(z,z);c.translate(-560,-1300)
    c.save();c.clipRect(skia.Rect(0,0,W,1130));sun(c,560,905,175,bo,eo(22.95,23.5,T));c.restore()
    hatch(c,[(60,1130),(210,960),(330,1060),(470,900),(590,1040),(730,930),(860,1060),(1010,950),(1020,1130)],55,15,bo%3,.4); line(c,[(50,1132),(1030,1128)],INK,3,2,bo)
    for k in range(40): r=np.random.RandomState(k); x,y=r.uniform(70,1000),r.uniform(1160,1780); line(c,[(x,y),(x+8,y-26)],INK,2.5,1,bo,.4,False)
    def back(x,y,s,sd,bun,g):                                               # фигура со спины
        hatch(c,[(x-135*s,y),(x-150*s,y-150*s),(x-128*s,y-262*s),(x-50*s,y-305*s),(x+50*s,y-305*s),(x+128*s,y-262*s),(x+150*s,y-150*s),(x+135*s,y)],48,g,bo+sd,.85)
        hatch(c,[(x-26*s,y-296*s),(x-24*s,y-345*s),(x+24*s,y-345*s),(x+26*s,y-296*s)],0,0,bo); hatch(c,[(x+66*s*math.cos(a),y-400*s+78*s*math.sin(a)) for a in np.linspace(0,6.28,22)],70,g*1.5 if bun else 6,bo+sd+1,.8)
        for e in(-1,1): line(c,[(x+e*66*s,y-412*s),(x+e*80*s,y-402*s),(x+e*66*s,y-378*s)],INK,3,1,bo)
        if bun: hatch(c,[(x+30*s*math.cos(a),y-462*s+27*s*math.sin(a)) for a in np.linspace(0,6.28,16)],20,8,bo,.8)
    lean=5*math.sin(T*4)
    back(430,1500,1.0,1,True,10); back(700+lean,1500,.60,2,False,15); back(880-lean,1500,.52,3,False,9)
    hatch(c,[(480,1262),(560,1275),(690,1345),(742,1362),(736,1398),(680,1392),(540,1335),(470,1330)],20,9,bo+8,.85)   # рука на плече
    for k,y in enumerate((1420,1490,1560)): hatch(c,[(150,y),(1000,y-3),(1000,y+44),(150,y+46)],3,13,bo+k,.5)
    for x in(215,915): hatch(c,[(x,1605),(x+34,1605),(x+38,1745),(x-4,1745)],80,7,bo,.8)
    c.restore(); frame_(c,bo); hand(c,T,[[(23.04,"внуков",0,120)],[(23.42,"увидеть",1,176)]],290)
def s_end(c,T,bo):
    u=(T-24.15)/1.75; z=1.44+.05*u
    def bg(c): xs=np.linspace(-20,1100,60); line(c,np.c_[xs,550+14*np.sin(xs/120+T*2)],(140,130,255),9,1.2,bo,1)
    def fr(c):
        word(c,T,24.45,"голос:",540,1560,44,a=.8); word(c,T,24.55,"Darkhan Juzz",540,1630,68,"B")
        c.drawPaint(P((0,0,0),ss(25.45,25.88,T)))
    live(c,T,"B",95+(T-24.15)*30,z,.36,bg,fr)
def torn(c,T,t0,t1,A,B,bo,flip=1):
    """рваный край: B открывается под оторванной A"""
    B(c,T,bo); k=ss(t0,t1,T); x0=(1.25-1.6*k)*W; r=np.random.RandomState(12); ys=np.linspace(-20,H+20,90); e=x0+nz(90,26,r,6)+r.randn(90)*9+(ys-H/2)*.16
    w=e+16+np.abs(r.randn(90))*16; L=lambda q:poly([(-50,-20),*zip(q,ys),(-50,H+20)]); c.drawPath(L(w+10),P((0,0,0),.5,blur=22)); c.drawPath(L(w),P((245,243,240)))
    c.save();c.clipPath(L(e),True);c.translate(-k*60,0);A(c,T,bo);c.restore()
CUTS=[(6.6,s_sit),(8.28,s_cake),(10.52,s_life),(13.06,s_stage),(14.78,s_boom),(15.7,s_black),(18.0,s_mind),(21.08,s_health),(22.98,s_old),(24.12,s_kids),(99,s_end)]
def scene(c,T,bo):
    for t0,t1,A,B in [(6.56,6.86,s_sit,s_cake),(13.0,13.42,s_stage,s_boom),(18.02,18.36,s_mind,s_health)]:
        if t0<=T<t1: return torn(c,T,t0,t1,A,B,bo)
    next(f for e,f in CUTS if T<e)(c,T,bo)
def render(i):
    T=i/FPS-OFF; s=skia.Surface(W,H); c=s.getCanvas(); scene(c,T,i//4); a=s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32)
    g=np.random.RandomState(i%9).randn(H//2,W//2).astype(np.float32); return (a+cv2.resize(g,(W,H))[...,None]*3.2).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    cv2.setNumThreads(1)
    if sys.argv[1]=="still":
        for t in sys.argv[2:]: cv2.imwrite(f"out/t{float(t):05.2f}.jpg",cv2.resize(render(int(round((float(t)+OFF)*FPS)))[:,:,::-1],(540,960),interpolation=cv2.INTER_AREA))
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -threads 1 -preset veryfast -crf 12 -pix_fmt yuv420p {o}".split(),stdin=subprocess.PIPE)
        for i in range(a,min(b,N)): p.stdin.write(render(i).tobytes())
        p.stdin.close();p.wait()
