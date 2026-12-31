from lib import *
def png(n,w=None):
    im=cv2.imread(f'sv/cut_{n}.png',-1).astype(np.float32);ys,xs=np.where(im[...,3]>90);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
    if w: im=cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_CUBIC)
    return np.clip(im[...,:3],0,255).copy(),np.clip((im[...,3]/255-.35)*2.2,0,1)
ART={k:imread(f'sv/{k}.jpg') for k in ('pair','hug','mask')};ART['city']=ART['pair'][:250,:334].copy();POLA=imread('sv/polaflat.png')
GIF=np.load('sv/gif.npy').astype(np.float32);ART['gif']=GIF[3][...,:3]
ST={'miles':sticker(*png('mask_miles',430)),'gwen':sticker(*png('mask_gwen',360)),'pair':sticker(*png('pair',560))}
def dancer(who,i):
    GO=[31,32,33,35,37,0,2,3,5,6,8,9,11,14,15,17,18,20,21,23,24,26];g=GIF[GO[(i//3)%len(GO)] if who else (i//4)%len(GIF)];g=g[:,:540] if who==0 else g[:,540:];
    b=(g[...,3]>120).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((9,9),np.uint8));_,l,st,_=cv2.connectedComponentsWithStats(b);m=cv2.dilate((l==1+st[1:,4].argmax()).astype(np.uint8),np.ones((5,5)));return g[...,:3],g[...,3]/255*m
def ext(f): return cv2.copyMakeBorder(f,MY,MY,MX,MX,cv2.BORDER_REFLECT)
def tint(im,dk,lt): 
    g=gray(im)/255;return dk*(1-g)+lt*g
def cutout(n,i): return shot(n,i),matte(n,i)
def person(c,n,i,k,edge=True,x=0,y=0,sc=1.,img=None,poly_=False):
    f,a=cutout(n,i); f=f if img is None else img
    if edge:
        o=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(2,(17,17))),(0,0),1.5) if not poly_ else polycut(a,k)
        f=f*a[...,None]+(np.float32([238,246,248])*(1-a[...,None]) if not poly_ else f*(1-a[...,None]));a=o
    if sc!=1 or x or y:
        M=np.float32([[sc,0,W/2*(1-sc)+x],[0,sc,H*(1-sc)+y]]);f=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(a,M,(W,H))
    s=np.zeros((CH,CW),np.float32);b=cv2.blur(a,(19,19));s[MY:MY+H,MX:MX+W]=b;fm=full(np.ones((H,W),np.float32));sh=np.roll(s,(10,12),(0,1))*fm
    over(c,np.zeros(3,np.float32),sh,0,0,.5);over(c,f,a,MX,MY)
def polycut(a,k):
    b=cv2.dilate((a>.5).astype(np.uint8),cv2.getStructuringElement(2,(61,61)));cs,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    q=max(cs,key=len);q=cv2.approxPolyDP(q,30,True)[:,0].astype(np.float32);q+=np.random.default_rng(k).uniform(-7,7,q.shape)
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(q)],255,cv2.LINE_AA);return m.astype(np.float32)/255
def edge_line(c,a,k):
    m=full(a);e=np.clip(cv2.dilate(m,np.ones((9,9)))-m,0,1);over(c,np.float32([240,248,250]),e)
def paint(c,mask,col,k,seed=0):
    """thick marker/gouache with ridges"""
    r=cv2.resize(noise(60,CH//2,3,seed+5,2),(CW,CH));r=.86+.3*r+.06*GR[k%4]*TOOTH[k%3];over(c,np.clip(col*r[...,None],0,255),mask)
def fillsweep(p,seed,ang=.25,bleed=46):
    """brush fill mask sweeping left->right in horizontal strokes, spilling over the frame"""
    m=np.zeros((CH,CW),np.uint8);n=13;r=np.random.default_rng(seed)
    for s in range(n):
        q=np.clip(p*n*.42-s*.36+.2,0,1);
        if q<=0: continue
        y=MY+H*(s+.5)/n+r.uniform(-8,8);x0=MX-bleed*r.uniform(.2,1);x1=MX+W+bleed*r.uniform(.2,1);cv2.line(m,(int(x0),int(y+20)),(int(x0+(x1-x0)*q),int(y-20)),255,int(H/n*1.5),cv2.LINE_AA)
    return warp(m.astype(np.float32)/255,seed)
def flat(col): q=np.empty((H,W,3),np.float32);q[:]=col;return q
def artbg(key,t0,t,fx=.5,fy=.3,z=1.05): return cover(ART[key],z=z+.05*(t-t0),fx=fx,fy=fy)

def paper(col,k,vig=.35,dots=True):
    d=np.clip(np.hypot(XX[:H,:W]-640,YY[:H,:W]-460)/800,0,1.2)[...,None];q=col*(1.10-vig*d)*(.93+.12*TOOTH[k%3][:H,:W,None])
    if dots: q=q*np.where((np.sin(XX[:H,:W]*.5)*np.sin(YY[:H,:W]*.5))>1.25-1.0*d[...,0],.72,1)[...,None]
    return np.clip(q,0,255)
TH=np.zeros((256,3),np.float32)
for ch in range(3): TH[:,ch]=np.interp(np.arange(256),[0,60,115,165,215,255],[[40,60,40,10,60,230],[8,0,40,120,225,255],[20,90,225,255,255,255]][ch])
def thermal(f,g=1.): return TH[np.clip(gray(f)[...,0]*g,0,255).astype(np.uint8)]
def burst(cx,cy,c1,c2,n=16,rot=0.,k=0):
    x,y=XX[:H,:W]-cx,YY[:H,:W]-cy;w=np.clip(np.sin(np.arctan2(y,x)*n+rot)*14+.5,0,1)[...,None];d=np.clip(np.hypot(x,y)/900,0,1)[...,None]
    q=(c1*w+c2*(1-w))*(1.12-.45*d);dots=(np.sin(XX[:H,:W]*.5)*np.sin(YY[:H,:W]*.5))>(1.05-1.0*d[...,0]);q*=np.where(dots,.80,1)[...,None];return np.clip(q*(.94+.10*TOOTH[k%3][:H,:W,None]),0,255)
def big(txt,name,h,tr=-.045,ol=0):
    """heavy tight-tracked word, optional outline"""
    f=font(name,h);x=20.;im=Image.new('L',(int(sum(f.getlength(c) for c in txt)*1.05+60),int(h*1.35)),0);d=ImageDraw.Draw(im)
    for c in txt: d.text((x,4),c,font=f,fill=0 if ol else 255,stroke_width=ol,stroke_fill=255);x+=f.getlength(c)*(1+tr)
    m=np.asarray(im,np.float32)/255;xs=np.where(m.max(0)>.3)[0];ys=np.where(m.max(1)>.3)[0];return m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
big=functools.lru_cache(64)(big)
def dotted(c,y,col):
    for x in range(MX+10,MX+W,18): cv2.circle(c,(x,int(y)),3,tuple(float(v) for v in col)+(1.,),-1,cv2.LINE_AA)
def s1(i,t):
    k=i//3;j=i//2*2
    if t<.70: # ref: giant stretched words behind the performer, flat graphic backgrounds
        v=min(int(t/.2334),2);bg,fg=[(hx('17067e'),hx('f1ece4')),(hx('e9e2d6'),hx('1b181b')),(hx('ff5a1c'),hx('2b14d8'))][v]
        q=flat(bg)*(1.05-.22*(np.hypot(XX[:H,:W]-640,YY[:H,:W]-480)/800)[...,None]);c=cell(np.clip(q,0,255));u=ease(t/.62);n=1+int(u*3.2)
        for r,(w,y,d) in enumerate((('Б'+'Ә'*(n+1)+'РІ',215,1),('БӘ'+'Р'+'І'*(n+1),560,-1))):
            m=big(w,'InterBlack',330,ol=9 if v==1 else 0);sx=(W+40)/m.shape[1];m=cv2.resize(m,(W+40,300),interpolation=cv2.INTER_AREA);xo=MX-20+d*(1-u)*420
            z=cell();over(z,fg,m,xo,MY+y-60);over(c,z[...,:3][MY:MY+H,MX:MX+W],z[...,3][MY:MY+H,MX:MX+W],MX,MY)
        dotted(c,MY+96,fg);dotted(c,MY+H-60,fg)
        if v==0: person(c,4,j,k,edge=False,img=np.clip(thermal(shot(4,j),.95)*.75+hx('ff2a1a')*.35,0,255))
        else: person(c,4,j,k)
        return c
    c=cell(paper(hx('17459c'),k));a=matte(4,j);person(c,4,j,k,edge=False)
    scribble_outline(c,a,ORG,k,ease((t-.7)/.55),3,8,14)
    crayon(c,'анық-',MX+6,MY+50,135,ORG,k,(t-.74)/.3,ang=5);crayon(c,'талды',MX+862,MY+110,135,ORG,k,(t-1.15)/.35,ang=-5)
    for q in range(3): poly(c,[(MX+960+q*50+x*8,MY+650+q*46+22*math.sin(x*.9)) for x in range(18-q*2)],ORG,8,k+q,2,ease((t-1.5-q*.08)/.3))
    return c
def s2(i,t):
    k=i//3;j=i//2*2;f=shot(1,j);a=matte(1,j);u=t-2.09
    c=cell(burst(800,430,hx('b98cff'),hx('9a63f5'),12,t*1.2,k))
    m=np.clip(cv2.resize(tmask('?','ShantellSans',700,20),(620,900)),0,1);over(c,PURP,warp(m,k)*TOOTH[k%3][:900,:620],MX+20,MY+20,.8)
    person(c,1,j,k)
    puffword(c,'бірақ',CW/2,MY+H-190,330,[PINK,RED,hx('ff7fa8'),hx('ff2f6a')],t,2.12,.05,k,arc=-46)
    stars(c,[(MX+150,MY+190,58,YEL,2.3,4),(MX+1130,MY+150,72,CREAM,2.4,4),(MX+1160,MY+560,44,ORG,2.5,4),(MX+90,MY+560,40,PURP,2.45,3)],t,k)
    spiral(c,MX+1030,MY+330,64,CREAM,k,ease((t-2.35)/.35));spiral(c,MX+300,MY+120,46,PINK,k,ease((t-2.45)/.3));return c
def s3(i,t):
    k=i//3;j=i//2*2;f=shot(2,j);u=t-3.02
    g=np.clip(gray(f)*.72+38+GR[k%4][:H,:W,None]*13,0,255);c=cell(g);w=ease(u/.35);o=1-ease((t-4.62)/.25)
    xc=MX+680+20*math.sin(u*2);hw=(110+260*w)*max(o,.02)
    tear(c,ext(np.clip(f*1.12+np.float32([4,8,16]),0,255)),xc-hw,xc+hw,3+(i//4)%3,30,k)
    a=matte(2,j);scribble_outline(c,a,hx('d8f224'),k,ease((t-3.9)/.4),2,6,10)
    caption(c,t,[(3.02,'қабыл-'),(3.4,'қабылдағың'),(3.92,'қабылдағың кел-'),(4.25,'қабылдағың келмеді')],MY+H-120,74)
    return c
def s4(i,t):
    """ref2: glowing silhouettes orbiting on black"""
    u=t-4.88;c=cell(flat(np.float32([7,5,6])));C=c[...,:3];cx,cy=CW/2,CH/2
    f=shot(1,i);a=matte(1,i)*np.clip((H-np.arange(H)[:,None])/300,0,1);g=gray(f)/255;gl=np.clip(cv2.absdiff(g[...,0],cv2.GaussianBlur(g[...,0],(0,0),6))*5+g[...,0]*.62+.08,0,1.)*a
    lay=np.zeros((CH,CW),np.float32);sm=cv2.resize(gl[60:820,280:1200],None,fx=.28,fy=.28,interpolation=cv2.INTER_AREA);D=[]
    for who in (0,1):
        dg,da=dancer(who,i);D.append(cv2.resize(np.clip((gray(dg)[...,0]/255*.8+.32)*da,0,1),None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA))
    beat=(t-.21)%.4645;pu=math.exp(-beat*7)
    for ring,(rad,num,sc,sp,d) in enumerate([(400,8,.72,.9,0),(700,10,1.25,-.6,.46),(1010,10,1.9,.45,.93)]):
        v=ease((u-d)/.6)
        for q in range(num):
            if v<=0 or (u-d)*16<q*.6: continue
            an=q*2*math.pi/num+u*sp;r=rad*(1.7-.7*v)*(1+.05*pu);_,m=rs(None,D[q%2],sc,-math.degrees(an)+90);s=m.shape[0]
            x,y=int(cx+r*math.cos(an)-s/2),int(cy+r*math.sin(an)*.86-s/2);x0,y0,x1,y1=max(x,0),max(y,0),min(x+s,CW),min(y+s,CH)
            if x1>x0 and y1>y0: lay[y0:y1,x0:x1]=np.maximum(lay[y0:y1,x0:x1],m[y0-y:y1-y,x0-x:x1-x]*(.95 if ring!=2 else .5))
    # radial streak blur
    sm2=cv2.resize(lay,(CW//2,CH//2));acc=sm2*0
    for q in range(8): acc+=cv2.warpAffine(sm2,cv2.getRotationMatrix2D((CW/4,CH/4),q*.5,1+q*.011*(1+pu)*.6),(CW//2,CH//2))
    st=cv2.resize(acc/8,(CW,CH))*.38+lay*.62
    ch=np.dstack([np.roll(st,7,1),st,np.roll(st,-7,1)])
    cs=.62+.05*u;M=np.float32([[cs,0,cx-790*cs],[0,cs,cy-470*cs]]);cen=cv2.warpAffine(gl,M,(CW,CH))
    ch=ch*(1-np.clip(cen*2,0,.9))[...,None]+cen[...,None]*ss(u/.35+.2)
    out=glow(ch*255+7,26,.5);C[MY:MY+H,MX:MX+W]=out[MY:MY+H,MX:MX+W]
    caption(c,t,[(5.1,'қай-'),(5.75,'қайтар')],MY+H-120,88);return c
def heart(cx,cy,s,n=70,rot=0):
    q=np.linspace(0,2*np.pi,n);return np.stack([cx+s*16*np.sin(q)**3,cy-s*(13*np.cos(q)-5*np.cos(2*q)-2*np.cos(3*q)-np.cos(4*q))],1)
@functools.lru_cache(4)
def pheart(sz):
    m=np.zeros((2*sz+60,2*sz+60),np.uint8);cv2.fillPoly(m,[np.int32(heart(sz+30,sz+24,sz/17))],255,cv2.LINE_AA);m=m.astype(np.float32)/255
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5);h=np.sqrt(1-(1-np.clip(d/(sz*.42),0,1))**2);h=cv2.GaussianBlur(h,(0,0),sz*.03)
    L=(cv2.Sobel(h,5,1,0)*.55+cv2.Sobel(h,5,0,1)*.8)*sz*.09;sh=np.clip(.86+.55*L,.35,1.5)[...,None];hi=np.clip(sh-1,0,.5)*1.5
    r=RED*np.minimum(sh,1);r=r*(1-hi)+np.float32([235,220,255])*hi;hh,ww=m.shape;r*=np.where((np.sin(XX[:hh,:ww]*1.1)*np.sin(YY[:hh,:ww]*1.1))>.25,.88,1)[...,None];return r,m
def s5(i,t):
    """tear the photo in half -> heart"""
    k=i//3;j=i//2*2;f=paper(hx('128a8c'),k);a3=matte(3,j)[...,None];f=f*(1-a3)+shot(3,j,1.2)*a3;c=cell(burst(745,500,hx('ff5f9a'),hx('8a0a45'),14,t*1.6,k))
    u=t-6.48;op=ease((t-6.9)/.55);gap=235*op;fc=ext(f);xm=MX+805
    beat=(t-.21)%.4645;pu=math.exp(-beat*8)
    if t>6.9: put(c,*pheart(230),xm-60,MY+H/2+30,op*(.92+.16*pu),-6+3*math.sin(t*5),.5)
    def half(l):
        dx=-gap*1.25 if l else gap*.95;src=np.roll(fc,int(dx),1);
        if l: tear(c,src,-200,xm+dx,11,34,k)
        else: tear(c,src,xm+dx,CW+200,11+0,34,k)
    # keep halves within the frame area
    keep=c.copy();half(True);half(False);fm=full(np.ones((H,W),np.float32))[...,None];out=keep*(1-fm)+c*fm;out[...,3]=np.maximum(keep[...,3],fm[...,0]);c=out
    if t<6.98: crayon(c,'суы-\nрыл-\nған',MX+40,MY+60,170,YEL,k,(t-6.5)/.45,ang=5)
    if t>7.6: puffword(c,'жүрегімді',CW/2,MY+H-165,205,[PINK,hx('ffa3c0'),RED],t,7.62,.04,k,arc=-30,gap=.70)
    return c
def s6(i,t):
    """ref3 dark grid collage"""
    k=i//3;j=i//2*2;u=t-8.57;c=cell(grid()[MY:MY+H,MX:MX+W]);cx,cy=CW/2-20,CH/2-10
    lt=hx('8f8073')
    for q,(x,y,s) in enumerate([(MX+40,MY+90,330),(MX+960,MY+500,360)]): crayon(c,'?',x,y,s,lt,k,ease((t-8.9-q*.3)/.3),fat=12,shade=False,ang=-12+q*26)
    poly(c,[(MX+30+x*12,MY+620+80*math.sin(x*.16)) for x in range(105)],lt,26,k,2,ease((t-8.7)/.6),.8)
    put(c,*ST['gwen'],cx+430,cy-110,back((t-9.03)/.28)*.98,9+1.2*math.sin(k),.5);put(c,*ST['miles'],cx-440,cy+110,back((t-9.26)/.28)*1.0,-7+1.2*math.cos(k),.5)
    im=cv2.resize(shot(3,j,1.25)[40:900,420:1200],(470,518),interpolation=cv2.INTER_AREA);p=polaroid(im,470,518,'қайда?',PINK)
    put(c,*p,cx-10,cy-10+(1-ease(u/.25))*500,1.18,-4+2.5*math.sin(u*1.7),.6,14)
    for q,(x,y,r_,col,t0) in enumerate([(-330,-300,70,PURP,8.95),(330,260,86,PINK,9.1),(395,190,44,ORG,9.2),(440,275,34,ORG,9.3)]):
        s=back((t-t0)/.2)
        if s>0: m=np.zeros((200,200),np.uint8);cv2.circle(m,(100,100),int(r_),255,-1,cv2.LINE_AA);put(c,np.broadcast_to(col,(200,200,3)).astype(np.float32),m.astype(np.float32)/255,cx+x,cy+y,s,0,.4)
    put(c,*bubble('қайда?!',70,tuple(ORG)),cx-300,cy-330,back((t-9.5)/.25)*1.05,-6,.5);put(c,*bubble('мені жоғалтпа',50,tuple(PINK),-1),cx+330,cy+345,0,4,.5)
    stars(c,[(cx+300,cy-380,56,YEL,9.6,4),(cx-520,cy-280,40,CREAM,9.7,4),(cx+560,cy+80,46,PINK,9.75,4),(cx-300,cy+390,50,TURQ,9.85,8)],t,k);spiral(c,cx+520,cy-330,60,PINK,k,ease((t-9.6)/.35));spiral(c,cx-540,cy+330,56,ORG,k,ease((t-9.8)/.35));return c
def s7(i,t):
    """'байладың мені' - tied by red thread"""
    k=i//3;j=i//2*2;f=shot(4,j);c=cell(paper(hx('ece4d6'),k,.25));a=matte(4,j);person(c,4,j,k,edge=False)
    p=ease((t-10.4)/1.35);r=np.random.default_rng(5);pts=[]
    for q in range(11):
        y0=MY+180+q*76;y1=y0+r.uniform(-190,190);L=np.linspace(0,1,26);xs=(MX-50+L*(W+100)) if q%2==0 else (MX+W+50-L*(W+100));pts+=list(zip(xs,y0+(y1-y0)*L+26*np.sin(L*np.pi)*(1 if q%3 else -1)))
        pts+=[(xs[-1]+(26 if q%2==0 else -26),y1+38)]
    pts=[(x,min(max(y,MY-34),MY+H+34)) for x,y in pts]
    n=max(2,int(len(pts)*p));m=np.zeros((CH,CW),np.uint8);z=np.int32((np.array(pts[:n])+cv2.blur(np.random.default_rng(k).normal(0,2,(n,2)).astype(np.float32),(1,5)))*8)
    cv2.polylines(m,[z],False,255,9,cv2.LINE_AA,3);m=m.astype(np.float32)/255
    face=np.zeros((H,W),np.float32);cv2.ellipse(face,(600,470),(215,320),0,0,360,1,-1);hole=1-full(cv2.GaussianBlur(face,(0,0),10));m*=hole
    over(c,np.zeros(3,np.float32),cv2.blur(np.roll(m,(9,7),(0,1)),(9,9)),0,0,.6);over(c,RED*(.8+.35*(np.sin((XX+YY)*.9)>0))[...,None],m)
    crayon(c,'байла-\nдың',MX+18,MY+40,150,hx('3d5cff'),k,(t-10.45)/.5,ang=5);puffword(c,'мені?',MX+W-250,MY+H-140,200,[RED,PINK],t,11.8,.04,k)
    return c
def eclipse(u,i):
    x,y=XX[:H,:W]-790,YY[:H,:W]-330;d=np.hypot(x,y);an=np.arctan2(y,x);p=ease(u/.4)
    ray=(.55+.45*np.sin(an*9+u*2)*np.sin(an*23-u*3));nb=cv2.resize(noise(W//4,H//4,70,9),(W,H))
    b=np.float32([120,20,14])*(.55+1.1*nb[...,None])*np.clip(1.25-d/1100,0,1)[...,None]
    b+=np.float32([255,170,40])*(np.exp(-d/190)*(1.0+.5*ray)*p)[...,None]*1.5+np.float32([255,240,215])*(np.exp(-d/42)*p*1.8)[...,None]
    b+=np.float32([255,190,90])*(np.exp(-np.abs(y)/5)*np.exp(-np.abs(x)/420)*p)[...,None]*.9
    r=np.random.default_rng(2);st=np.zeros((H,W),np.uint8)
    for q in range(170): cv2.circle(st,(int(r.uniform(0,W)),int(r.uniform(0,H))),int(r.integers(1,3)),int(r.uniform(70,230)),-1,cv2.LINE_AA)
    b+=st[...,None]*.8;R_=255;dc=np.hypot(XX[:H,:W]-(540+40*(1-p)),YY[:H,:W]-400);disc=np.clip(R_-dc,0,1)[...,None];rim=(np.exp(-np.abs(dc-R_)/7)*np.clip((x+420)/420,0,1)*p)[...,None]
    return np.clip(b*(1-disc)+np.float32([26,8,8])*disc+np.float32([255,215,150])*rim,0,255)
def s8(i,t):
    """dream collage"""
    k=i//3;j=i//2*2;u=t-12.26;c=cell(eclipse(u,i))
    put(c,*sticker(*dancer(0,i)),MX+215,MY+500-34*math.sin(u*3),back((t-12.35)/.25)*1.4,14+6*math.sin(u*4),.5);put(c,*sticker(*dancer(1,i)),MX+565,MY+470+34*math.sin(u*3),back((t-12.5)/.25)*1.2,-12-6*math.sin(u*4),.5);person(c,3,j,k,sc=1.08,x=150,y=70)
    crayon(c,'бұл қиял',MX+400,MY+14,170,YEL,k,(t-12.3)/.6,ang=-3);stars(c,[(MX+560,MY+260,40,YEL,12.6,4),(MX+1180,MY+230,54,CREAM,12.7,4),(MX+90,MY+90,50,YEL,12.5,4)],t,k);return c
def s9(i,t):
    """ref: huge word in difference blend over gradient-mapped shots"""
    u=t-13.24;v=min(int(u/.2322),4);f=shot(1,i);a=matte(1,i)[...,None];d=(np.hypot(XX[:H,:W]-700,YY[:H,:W]-480)/800)[...,None]
    if v in (0,3): bg=np.clip(hx('ff7a14')*(1.15-.75*d),0,255);p=thermal(f,.62)
    elif v==1: bg=flat(np.float32([8,6,6]));g=gray(f)/255;inv=np.clip(1.25-g*1.7,0,1);p=np.float32([255,255,255])*inv+np.float32([245,225,40])*(1-inv)
    elif v==2: bg=np.clip(hx('f1ece4')*(1.05-.3*d),0,255);p=thermal(f,1.25)
    else: bg=np.clip(hx('2410c8')*(1.2-.7*d),0,255);p=thermal(255-gray(f),.9)
    c=bg
    for q in (3,2,1):
        sc=1+q*.13*(.3+u*.7);aa=cv2.warpAffine(matte(1,i-q*2),np.float32([[sc,0,800*(1-sc)],[0,sc,520*(1-sc)]]),(W,H))[...,None]*.14;c=c*(1-aa)+p.mean((0,1))*1.3*aa
    c=np.clip(c*(1-a)+p*a,0,255)
    m=big('ТЫМ' if t<13.46 else 'ЗИЯН','RobotoCondensedBlack',420,-.02);z=1+.05*(t-(13.24 if t<13.46 else 13.46));w=int(1080*z) if t>=13.46 else int(900*z);m=cv2.resize(m,(w,int(400*z)),interpolation=cv2.INTER_LINEAR);q=np.zeros((H,W,1),np.float32);over(q,np.float32([1]),m,W/2-w/2,H*.60-m.shape[0]/2)
    if v in(1,3) and u%.2322<.09: # pixel-block glitch
        r=np.random.default_rng(i)
        for _ in range(9): y0,x0=int(r.integers(0,15)*64),int(r.integers(0,18)*64);o=int(r.integers(-3,4)*32);c[y0:y0+64,x0:x0+128]=np.roll(c,o,1)[y0:y0+64,x0:x0+128]
    c=np.abs(c-np.float32([255,250,245])*q);c=cell(glow(c,24,.12))
    over(c,np.full(3,240,np.float32) if v!=2 else np.zeros(3,np.float32),tmask('O_o   NINETY ONE   ТЫМ ЗИЯН   ТЫМ ЗИЯН   ТЫМ ЗИЯН','Arimo',18,0,.9),CW/2-260,MY+H-70,.8);return c
def s10(i,t):
    """poison pour"""
    k=i//3;j=i//2*2;u=t-14.28;c=cell(paper(hx('3a1466'),k,.6));person(c,4,j,k,edge=False);r=np.random.default_rng(4);col=hx('5fdc2a');n=26;m=np.zeros((CH,CW),np.uint8)
    a=matte(4,j);base=ease(u/1.35)
    for q in range(n):
        x=MX-30+(W+60)*q/(n-1);L=(110+r.uniform(60,640)*r.uniform(.35,1))*ease((u-r.uniform(0,.35))/1.15);w=r.uniform(24,46);cv2.line(m,(int(x),MY-36),(int(x+r.uniform(-6,6)),int(MY-20+L)),255,int(w),cv2.LINE_AA);cv2.circle(m,(int(x),int(MY-20+L)),int(w*.62),255,-1,cv2.LINE_AA)
    cv2.rectangle(m,(MX-40,MY-46),(MX+W+40,int(MY+100*base)),255,-1);m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),9);m=np.clip((m-.45)*9,0,1)
    face=full(a);behind=1-face*np.clip((YY-MY-250)/60,0,1);m*=behind
    d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,3);h=cv2.GaussianBlur(np.sqrt(1-(1-np.clip(d/20,0,1))**2),(0,0),3);Lg=(cv2.Sobel(h,5,1,0)*.6+cv2.Sobel(h,5,0,1)*.5)*2.2
    sh=np.clip(.9+.5*Lg,.4,1.6)[...,None];hi=np.clip(sh-1,0,.6)*1.5;over(c,np.zeros(3,np.float32),cv2.blur(np.roll(m,(12,8),(0,1)),(15,15)),0,0,.45);over(c,col*np.minimum(sh,1)*(1-hi)+255*hi,m)
    scribble_outline(c,a,col,k,ease((u-.3)/.5),2,6,12)
    crayon(c,'у',MX+40,MY+300,240,hx('f2fff0'),k,(t-14.29)/.15,'RubikWetPaint',4);crayon(c,'құйғандай',MX+250,MY+H-215,170,hx('f2fff0'),k,(t-14.4)/.7,'RubikWetPaint');return c
def s11(i,t):
    """polygon cut-out + X eyes"""
    k=i//3;j=i//2*2;c=cell(grid()[MY:MY+H,MX:MX+W])
    a=matte(3,j);o=polycut(a,k//2);f=np.clip(shot(3,j,1.25)*1.08,0,255)*a[...,None]+paper(hx('ff3d7f'),k)*(1-a[...,None]);e=cv2.dilate(o,np.ones((11,11)));over(c,np.zeros(3,np.float32),cv2.blur(full(e),(25,25)),14,14,.6);over(c,np.float32([242,249,250]),e,MX,MY);over(c,f,o,MX,MY)
    # track eyes from matte head top
    hy=np.argmax(a[:,600:960].max(1)>.5);col=a[hy+150]>.5;xs=np.where(col[500:1000])[0]+500;ex=(xs.min()+xs.max())/2 if len(xs) else 780;ey=hy+135
    for q,(dx,dy) in enumerate([(-42,0),(42,-4)]):
        p=ease((t-16.39-q*.12)/.15);z=26
        if p>0:
            for sgn in (1,-1): poly(c,[(MX+ex+dx-z+2*z*l,MY+ey+dy-sgn*z+sgn*2*z*l) for l in np.linspace(0,1,9)],np.float32([255,255,255]),9,k+q+sgn,2,p)
    for q in range(5): poly(c,[(MX+ex+(150+60*l)*math.cos(-2.6+q*.52),MY+hy+60+(150+70*l)*math.sin(-2.6+q*.52)) for l in np.linspace(0,1,8)],YEL,9,k+q,2,ease((t-16.6-q*.05)/.15))
    crayon(c,'құпия',MX+30,MY+50,235,hx('e9dcff'),k,(t-15.95)/.6,ang=6);return c
def s12(i,t):
    """opens"""
    k=i//3;j=i//2*2;u=t-17.34;f=shot(2,j,1.25);c=cell(f);op=ease((u-.1)/.8);a=matte(2,j)
    art=ext(burst(640,520,hx('ffb01f'),hx('ff5a1c'),13,-t*1.5,k));hw=20+470*op;x0=MX+640
    # colour world in the middle of torn b/w paper
    c=cell(grid()[MY:MY+H,MX:MX+W]);tear(c,np.clip(art*1.02,0,255),x0-hw,x0+hw,5,34,k);person(c,2,j,k)
    put(c,*polaroid(cover(ART['hug'],330,260,fx=.45),330,260,pad=16,foot=54),MX+180,MY+500,back((t-17.95)/.22)*1.05,-9+math.sin(k),.5)
    put(c,*ST['pair'],MX+1010,MY+720,back((t-17.79)/.25)*.95,5,.5)
    puffword(c,'ашылды',CW/2+20,MY+150,240,[PURP,hx('9a6bff'),hx('c9adff')],t,17.4,.05,k,arc=36)
    stars(c,[(MX+80,MY+380,50,YEL,18.0,4),(MX+1200,MY+330,60,PINK,18.1,4),(MX+980,MY+300,34,CREAM,18.2,4)],t,k);return c
def s13(i,t):
    k=i//3;j=i//2*2;u=t-18.72;sw=fillsweep(np.clip(u/.45,0,1),3);c=cell(paper(hx('fbeedd'),k,.2));paint(c,sw,PINK,k,2)
    m2=sw*np.clip((XX*.25+YY-MY-H*.72+jag(CW,10,4)[None])/3,0,1);paint(c,m2*(u>.25),PURP,k,3)
    P=lambda im,w,h,**q:polaroid(cover(im,w,h,**q),w,h,pad=16,foot=50)
    L=[(P(ART['hug'],300,240,fx=.45),180,215,-8,18.95),(P(ART['pair'],310,240,fx=.62),1100,205,8,19.16),(P(ART['mask'],280,250,fx=.95),1120,560,7,19.4),((POLA,np.ones(POLA.shape[:2],np.float32)),190,610,6,19.64)]
    for p,x,y,an,t0 in L: put(c,*p,MX+x,MY+y,back((t-t0)/.22)*(.72 if p[0] is POLA else 1.12),an+1.2*math.sin(k+x),.5)
    person(c,1,j,k);a=matte(1,j);scribble_outline(c,a,CREAM,k,ease((t-19.0)/.5),2,6,26)
    puffword(c,'арамызда',CW/2,MY+H-140,225,[hx('fff0c2'),YEL,hx('ffc23a')],t,18.8,.05,k,arc=-34);stars(c,[(MX+420,MY+130,46,YEL,19.3,4),(MX+860,MY+100,40,CREAM,19.5,4)],t,k);spiral(c,MX+540,MY+90,44,CREAM,k,ease((t-19.5)/.3));return c
def sP(i,t):
    """photo cards on their own"""
    k=i//3;u=t-16.86;c=cell(grid()[MY:MY+H,MX:MX+W]);lt=hx('8f8073');poly(c,[(MX+20+x*12,MY+500+300*math.sin(x*.11)) for x in range(105)],lt,30,k,2,ease(u/.3),.8)
    P=lambda im,w,h,**q:polaroid(cover(im,w,h,**q),w,h,pad=22,foot=74)
    L=[(P(ART['mask'],430,330,fx=.5),330,320,-9,1.05),(P(ART['pair'],430,330,fx=.75),930,300,7,1.05),((POLA,np.ones(POLA.shape[:2],np.float32)),300,690,6,.86),(P(ART['hug'],470,340,fx=.5),880,680,-6,1.1)]
    for q,(p,x,y,an,sc) in enumerate(L):
        v=(u-q*.075)/.12
        if v>0: put(c,*p,MX+x,MY+y,sc*(1.5-.5*ease(v)),an*(2-ease(v))+math.sin(k+q),.55,14,min(1,v*2))
    stars(c,[(MX+640,MY+130,54,YEL,17.05,4),(MX+610,MY+850,46,PINK,17.1,4),(MX+1200,MY+500,50,TURQ,17.12,8)],t,k);return c
CUT=[(0,s1),(2.09,s2),(3.02,s3),(4.88,s4),(6.48,s5),(8.57,s6),(10.4,s7),(12.26,s8),(13.24,s9),(14.28,s10),(15.88,s11),(16.86,sP),(17.34,s12),(18.72,s13)]
def render(i):
    t=i/FPS;s=[f for a,f in CUT if t>=a-1e-6][-1]
    c=s(i,t);g=GR[i//2%4]*5;c[...,:3]=np.clip(c[...,:3]+g[...,None],0,255);return np.dstack([c[...,:3],np.clip(c[...,3],0,1)*255]).astype(np.uint8)
