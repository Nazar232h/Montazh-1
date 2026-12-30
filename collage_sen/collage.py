#!/usr/bin/env python3
"""Коллаж-лирик: collage.py <выход> [часть/всего | секунды через запятую]"""
import sys,os,json,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
H_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,DUR=1440,1080,30,29.4
L=json.load(open(H_+'/lyrics_timing.json'));PUL=json.load(open(H_+'/pulse.json'))
pulse=lambda t:PUL[min(max(int(t*30),0),len(PUL)-1)]
ss=lambda x:(lambda u:u*u*(3-2*u))(min(max(x,0.),1.))
out=lambda x:1-(1-min(max(x,0.),1.))**4
def back(x):x=min(max(x,0.),1.)-1;return 1+2.3*x**3+1.3*x*x
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)])
def prem(i):
    i=i.astype(np.float32);i[...,:3]*=i[...,3:]/255;i[...,3]/=255;return i
def blurp(i,s):
    if s<.5:return i
    p=int(s*3)+2;return cv2.GaussianBlur(cv2.copyMakeBorder(i,p,p,p,p,cv2.BORDER_CONSTANT),(0,0),s)
def put(im,sp,x,y,s=1.,rot=0.,a=1.,sx=1.,bord=0):
    """спрайт с предумноженной альфой, центр в (x,y)"""
    if a<=.004:return
    h,w=sp.shape[:2];c,n=math.cos(rot)*s,math.sin(rot)*s
    M=np.float32([[c*sx,-n,0],[n*sx,c,0]]);M[:,2]=[x-M[0,0]*w/2-M[0,1]*h/2,y-M[1,0]*w/2-M[1,1]*h/2]
    P=M@np.float32([[0,w,0,w],[0,0,h,h],[1,1,1,1]])
    x0,y0=np.maximum(np.floor(P.min(1)).astype(int)-1,0);x1=min(int(P[0].max())+2,W);y1=min(int(P[1].max())+2,H)
    if x1<=x0 or y1<=y0:return
    M[:,2]-=(x0,y0);q=cv2.warpAffine(sp,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR)
    r=im[y0:y1,x0:x1];r*=1-q[...,3:]*a;r+=q[...,:3]*a
def outline(i,k,shadow=1):
    """белая наклеечная обводка + мягкая тень"""
    p=k+34;j=cv2.copyMakeBorder(i,p,p,p,p,cv2.BORDER_CONSTANT);a=j[...,3]
    e=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,)*2)),(0,0),1.1)
    sh=cv2.GaussianBlur(np.roll(e,(12,8),(0,1)),(0,0),13)*.42*shadow
    o=np.zeros_like(j);o[...,3]=sh;o=o*(1-e[...,None]);o[...,:3]+=e[...,None]*252;o[...,3]+=e
    return o*(1-a[...,None])+j
_sp={}
def S(n,s,k=7):
    if (n,s,k) not in _sp:
        i=cv2.imread(f'{H_}/sprites/{n}.png',-1);i=prem(i);i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC).clip(0,255)
        i[...,3]=i[...,3].clip(0,1);_sp[n,s,k]=outline(i,k) if k else i
    return _sp[n,s,k]
# ---------- рисованные детали
def pil(w,h,f,sc=2):
    i=Image.new('RGBA',(w*sc,h*sc),(0,0,0,0));f(ImageDraw.Draw(i),sc);return prem(np.asarray(i.resize((w,h),Image.LANCZOS))[...,[2,1,0,3]])
def heartpts(n=120):
    t=np.linspace(0,2*np.pi,n);return 16*np.sin(t)**3/17,-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/17
def heart(sz,col,line=0):
    x,y=heartpts();P=[(sz*(.5+.42*a),sz*(.47+.42*b)) for a,b in zip(x,y)]
    def f(d,s):
        q=[(a*s,b*s) for a,b in P]
        if line:d.line(q+q[:2],fill=col,width=line*s,joint='curve')
        else:d.polygon(q,fill=col)
    return pil(sz,sz,f)
def bigheart(sz=620):
    h=heart(sz,(255,255,255,255));a=h[...,3];y,x=np.mgrid[0:sz,0:sz]/sz
    c=hx('ff2f55')*(1-y[...,None])+hx('a80a3c')*y[...,None];g=np.exp(-(((x-.3)/.13)**2+((y-.25)/.10)**2))[...,None]
    d=cv2.distanceTransform((a>.5).astype(np.uint8),cv2.DIST_L2,5)/sz;c=c*(.72+.38*np.clip(d/.12,0,1))[...,None]
    c=c+(255-c)*g*.75;return np.dstack([(c*a[...,None]),a]).astype(np.float32)
def wing(c1,c2):
    """крылья бабочки: правая половина, раскладывается через сжатие по x"""
    w,h=230,300
    def cur(p):
        p=np.float32(p);o=[];n=len(p)
        for i in range(n):
            a,b,c,d=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
            for u in np.linspace(0,1,14,endpoint=False):o.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
        return o
    up=cur([(6,150),(40,70),(120,14),(205,12),(214,60),(180,120),(110,155),(40,165)]);lo=cur([(6,158),(70,160),(140,172),(168,215),(140,268),(90,282),(46,235),(16,185)])
    def f(d,s):
        for poly,cc in((lo,c2),(up,c1)):
            c0=np.mean(poly,0);d.polygon([(x*s,y*s) for x,y in poly],fill=(24,18,26,255))
            q=[(6+(x-6)*.86+(c0[0]-6)*.03,150+(y-150)*.86+(c0[1]-150)*.05) for x,y in poly];d.polygon([(x*s,y*s) for x,y in q],fill=cc)
            m=[(6+(x-6)*.5,152+(y-152)*.5) for x,y in poly];d.polygon([(x*s,y*s) for x,y in m],fill=tuple(int(v+(255-v)*.35) for v in cc[:3])+(255,))
            for k in range(6,len(poly)-10,13):d.line([(8*s,153*s),(poly[k][0]*s,poly[k][1]*s)],fill=(24,18,26,255),width=int(2.4*s))
            for k in range(20,len(poly)-22,6):
                x,y=6+(poly[k][0]-6)*.94,151+(poly[k][1]-151)*.94;d.ellipse([(x-3)*s,(y-3)*s,(x+3)*s,(y+3)*s],fill=(255,250,240,255))
    return pil(w,h,f)
BF={'o':wing((250,150,30,255),(235,105,30,255)),'b':wing((40,150,235,255),(60,90,220,255)),'p':wing((250,120,170,255),(225,80,150,255)),'v':wing((165,110,245,255),(110,70,215,255))}
BL={}
def fly(im,k,x,y,s,rot,t,sp=9.,blur=0,a=1.):
    if (k,blur) not in BL:
        w=BF[k];r=np.hstack([w[:,::-1],w]);b=np.zeros(r.shape,np.float32);cv2.ellipse(b,(230,160),(7,52),0,0,360,(26,18,24,1),-1,cv2.LINE_AA);r=r*(1-b[...,3:])+b;BL[k,blur]=blurp(r,blur)
    put(im,BL[k,blur],x,y+10*math.sin(t*2.1+x),s,rot,a,.28+.72*abs(math.cos(t*sp+x*.01)))
F=lambda n,s:ImageFont.truetype(f'{H_}/fonts/{n}.ttf',s,layout_engine=ImageFont.Layout.BASIC)
NOTE=[]
for g in '♪♫♥✦':
    def f(d,s,g=g):d.text((80*s,80*s),g,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',110*s),fill=(255,255,255,255),anchor='mm')
    NOTE.append(pil(160,160,f))
def tint(sp,c):q=sp.copy();q[...,:3]=q[...,3:]*hx(c);return q
HEART=bigheart();H1=outline(HEART,8)
HG=np.zeros((900,900,4),np.float32);yy,xx=np.mgrid[-1:1:900j,-1:1:900j];HG[...,3]=np.exp(-(xx**2+yy**2)*4.2)*(1-np.clip((xx**2+yy**2),0,1));HG[...,:3]=HG[...,3:]*hx('ff7a5a')
# ---------- фоны
GY,GX=np.mgrid[0:135,0:180].astype(np.float32)/135
def flow(t,cols,k=1.):
    x,y=GX*k,GY*k;t=t*.55
    for i in range(1,4):x,y=x+.42/i*np.sin(i*1.7*y+t+i),y+.42/i*np.cos(i*1.6*x-t*.8+2*i)
    v=(.5+.5*np.sin(1.9*x+1.5*y+.4*t))*(len(cols)-1);C=np.stack([hx(c) for c in cols]);i=np.clip(v.astype(int),0,len(cols)-2);u=(v-i)[...,None];u=u*u*(3-2*u)
    return cv2.resize(C[i]*(1-u)+C[i+1]*u,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32);R2=((XX-W/2)/(W*.6))**2+((YY-H/2)/(H*.6))**2
rng=np.random.default_rng(7)
def cloud(s,seed):n=np.random.default_rng(seed).normal(size=(H//4,W//4)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),s);return cv2.resize((n-n.min())/(n.max()-n.min()),(W,H),interpolation=cv2.INTER_CUBIC)
def paper(base,ink,seed):
    n=cloud(26,seed)+.18*cloud(5,seed+1);m=1/(1+np.exp(-(n-.68)*60));e=np.exp(-((n-.68)/.012)**2)
    c=hx(base)*(1-(m*.55)[...,None])+hx(ink)*(m*.55)[...,None];c=c*(1-e*.20)[...,None];return (c*(1+.03*rng.normal(size=(H,W,1)))).clip(0,255).astype(np.float32)
PAP=paper('f7e3da','e08a72',3)
WHITE=(hx('ffffff')*(1-.07*np.clip(R2,0,1.6))[...,None]).astype(np.float32)
# ---------- текст
def ink(fn,s,ch,fill,st,sw):
    f=F(fn,s);w=int(f.getlength(ch))+2*sw+60;h=int(s*1.7);o=(30+sw,int(s*1.2))
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).text(o,ch,font=f,fill=255,anchor='ls');m=np.asarray(m,np.float32)/255
    k=Image.new('L',(w,h),0);ImageDraw.Draw(k).text(o,ch,font=f,fill=255,anchor='ls',stroke_width=sw,stroke_fill=255);k=np.asarray(k,np.float32)/255
    sh=cv2.GaussianBlur(np.roll(k,(max(4,s//26),0),(0,1)),(0,0),max(2,s/40))*.55
    A=np.zeros((h,w,4),np.float32);A[...,3]=sh*(1-k);A[...,:3]+=k[...,None]*hx(st);A[...,3]+=k
    c1,c2=(fill+fill)[:2] if len(fill)==1 else fill;g=np.clip((np.arange(h)-s*.45)/(s*.75),0,1)[:,None,None];c=hx(c1)*(1-g)+hx(c2)*g
    return A,np.dstack([m[...,None]*c,m]).astype(np.float32)
class Row:
    def __init__(s,li,ws,y,width,fn='Rubik',fill=('ffffff',),st='1a1020',x=W/2,al='c',arc=0,mx=230,up=True,tr=0):
        W_=[L[li]['words'][i] for i in ws];txt=[w['w'].upper() if up else w['w'] for w in W_]
        full='  '.join(txt);sz=min(mx,int(100*width/F(fn,100).getlength(full)));f=F(fn,sz);tot=f.getlength(full)
        x0=x-tot/2 if al=='c' else x;sw=max(5,int(sz*.055));s.g=[];pos=0;s.sz=sz
        for t,w in zip(txt,W_):
            t0=w['c'][0];ce=x0+f.getlength(full[:pos])+f.getlength(t)/2;n=len(t);span=min(.22,(w['c'][-1]-t0)*.6)
            for i,c in enumerate(t):
                cx=x0+f.getlength(full[:pos+i])+f.getlength(c)/2;u=(cx-W/2)/(W/2)
                s.g.append((ink(fn,sz,c,fill,st,sw),cx,y+arc*u*u,math.atan(2*arc*u/(W/2)),ce,t0-.07+span*i/max(n-1,1),t0,w['c'][-1]+.25))
            pos+=len(t)+2
    def draw(s,im,t):
        for ps in(0,1):
            for k,cx,y,rot,ce,ta,t0,t1 in s.g:
                u=(t-ta)/.24
                if u<=0:continue
                e=out(u);b=back(u);z=1+.05*math.sin(math.pi*min(max((t-t0)/(t1-t0),0),1))
                X=ce+(cx-ce)*(1+(1-e)*.55)*z;Y=y+(1-b)*s.sz*.8
                put(im,k[ps],X,Y-s.sz*.0,(.7+.3*b)*z,rot+(1-e)*.25*(1 if cx>ce else -1),min(1,u*2.5))
D='1a1020'
# ---------- сцены: (начало, конец, фон, рисунок, строки)
def bob(t,a=8,f=1.3,p=0):return a*math.sin(t*f*2+p)
def hearts(im,t,cols,n=9,seed=1,area=(0,W)):
    r=np.random.default_rng(seed)
    for i in range(n):
        x=r.uniform(*area);sp=r.uniform(90,190);y=H+80-((t*sp+r.uniform(0,1300))%1300);k=int(r.integers(0,2));s=r.uniform(.35,.95)
        key=('h',cols[i%len(cols)],k)
        if key not in _sp:_sp[key]=outline(heart(130,tuple(int(v) for v in hx(cols[i%len(cols)])[::-1])+(255,)),5) if k else heart(150,tuple(int(v) for v in hx(cols[i%len(cols)])[::-1])+(255,),9)
        put(im,_sp[key],x+20*math.sin(t*2+i),y,s,.3*math.sin(t*1.5+i*2))
def notes(im,t,n=8):
    r=np.random.default_rng(5)
    for i in range(n):
        side=i%2;x=r.uniform(20,250) if side else r.uniform(1190,1420);y=H-((t*r.uniform(90,170)+r.uniform(0,1200))%1200);c=['ffffff','ffe14d','ff5c9a'][i%3]
        if ('n',i%2,c) not in _sp:_sp['n',i%2,c]=outline(tint(NOTE[i%2],c),0)
        put(im,_sp['n',i%2,c],x+22*math.sin(t*2.4+i),y,r.uniform(.7,1.2),.35*math.sin(t*2+i))
def spark(im,t,c='ffffff',n=14,seed=2):
    if ('s',c) not in _sp:_sp['s',c]=tint(NOTE[3],c)
    r=np.random.default_rng(seed)
    for i in range(n):
        x,y,p=r.uniform(0,W),r.uniform(0,H*.75),r.uniform(0,6);put(im,_sp['s',c],x,y,.25+.45*r.random(),p,max(0,math.sin(t*4+p))**2*.9)
def base(im,n,sc,x,bot=H+26,k=7,dy=0,rot=0):s=S(n,sc,k);put(im,s,x,bot-s.shape[0]/2+34+dy,1,rot)
def full(im,n,sc,x,t,q):s=S(n,sc,8);z=1.05+.022*q+.012*pulse(t);put(im,s,x,s.shape[0]*z/2-58*z-14,z)
def d0(im,t,q):
    base(im,'shock',1.0,1060,dy=bob(t,6));fly(im,'b',250,820,.75,-.5+.1*q,t)
    u=(t-1.25)/.62
    if u>0:put(im,S('ball',.62),-250+1330*u,960-560*u*(1.05-.35*u),.9+.5*u,t*7)
def d1(im,t,q):
    z=1.1-.1*out(q/.3);s=S('hit',.92);put(im,s,700+bob(t,10,6)*max(0,1-q*1.4),H-s.shape[0]/2+175,z);spark(im,t,'fff2a8')
def d2(im,t,q):
    base(im,'fall',.93,735,H+130,dy=-40*math.sin(min(q/.5,1)*math.pi));fly(im,'o',170,420,.62,-.4,t);fly(im,'b',1290,420,.45,.5,t)
def d3(im,t,q):
    base(im,'shoot',.98,1130,H+30,dy=bob(t,5));a=(q*1.05)%1.05
    put(im,S('ball',.36),960-820*a*.9,250-520*a*(1-a)*1.0+240*a*a*2.2,1,-t*5);fly(im,'v',1340,820,.6,.4,t);spark(im,t)
def d4(im,t,q):
    if 'pol' not in _sp:
        p=S('photo',.72,0);f=np.zeros((p.shape[0]+150,p.shape[1]+60,4),np.float32);f[...,:3]=253;f[...,3]=1;f[30:30+p.shape[0],30:30+p.shape[1]]=p;_sp['pol']=outline(f,1)
    hearts(im,t,['ff4f7b','c2185b'],9,3);put(im,_sp['pol'],960,400,1+.02*q,.06+.02*math.sin(t*2));fly(im,'o',1330,110,.5,-.3,t);fly(im,'p',1330,640,.7,.35,t);fly(im,'o',150,600,.5,.3,t)
def d5(im,t,q):spark(im,t,'fff6c0',18);full(im,['smile08','smile10','smile13'][min(int(q*4),2)],1.12,730,t,q);fly(im,'o',180,330,.7,-.35,t);fly(im,'p',1310,250,.55,.4,t)
def d6(im,t,q):hearts(im,t,['ff3b6b','ffffff','ff7fa5'],20,8);full(im,['blank10','blank16','blank22','blank16'][int(t*4)%4],1.12,720,t,q)
def d7(im,t,q):
    p=pulse(t);put(im,HG,720,610,1.35+.25*p,0,.85);put(im,H1,720,650+bob(t,5),.80+.09*p);hearts(im,t,['ff8a5c','ff3b6b'],8,4)
    base(im,'boy',.80,360,H+18);base(im,'girl',.84,1130,H+18)
def d8(im,t,q):
    base(im,'shock',.74,300,dy=bob(t,5));base(im,'shoot',.60,1190,dy=bob(t,5,1.3,2));a=(t-17.95)%1.4/1.4;a=1-a if int((t-17.95)/1.4)%2 else a
    put(im,S('ball',.30),1040-600*a,560-260*a*(1-a)+90*a,1,-t*6);fly(im,'o',720,930,.62,-.2,t);fly(im,'b',830,760,.42,.4,t);fly(im,'p',620,740,.45,-.5,t)
def d9(im,t,q):spark(im,t,'ffffff',14,9);full(im,'pink',1.13,740,t,q);notes(im,t,10)
def d10(im,t,q):
    z=1+.02*q;hearts(im,t,['ff6f91','ffd166','ffffff'],14,12);base(im,'boy',.94,410,H+16);base(im,'girl',.98,1080,H+16);fly(im,'o',160,480,.6,-.3,t);fly(im,'v',1330,470,.55,.4,t)
flw=lambda *c,k=1.:(lambda t:flow(t,c,k))
Y=('fff27a','ffc21f');PK=('ffffff','ffd0e2')
SC=[
(0,1.86,flw('ff7a3d','ff4f7b','8a3ff0','ffb347'),d0,[Row(0,[0],190,760,x=60,al='l',mx=210),Row(0,[1],390,560,fill=Y,x=60,al='l',mx=210),Row(0,[2,3],580,700,x=60,al='l',mx=210)]),
(1.86,3.2,flw('3d1c8f','e0367a','ff8a3d','5a2fd0'),d1,[Row(0,[4],190,1300,fill=Y,mx=300),Row(0,[5,6],960,1300,mx=210)]),
(3.2,4.8,lambda t:WHITE.copy(),d2,[Row(1,[0,1],170,1240,'Oswald',('111111',),'ffffff',mx=230),Row(1,[2],950,1320,'Rubik',('ff2b4d','c4002f'),'ffffff',mx=300)]),
(4.8,6.78,flw('0b3fd6','2fb4ff','8a6bff','bfe9ff'),d3,[Row(2,[0],470,850,x=50,al='l',mx=220),Row(2,[1],680,850,x=50,al='l',mx=220),Row(2,[2],900,900,fill=Y,x=50,al='l',mx=250)]),
(6.78,8.58,lambda t:PAP.copy(),d4,[Row(3,[0,1],180,460,'Oswald',('b3123f',),'ffffff',x=50,al='l'),Row(3,[2],380,470,'Oswald',('b3123f',),'ffffff',x=50,al='l'),Row(3,[3],900,1200,'Lobster',('ff2f6d','c4124f'),'ffffff',mx=330,up=False)]),
(8.58,10.34,flw('ffb300','ff7a1a','ffe27a','ff9ec0'),d5,[Row(4,[0,1],760,1320,mx=200),Row(4,[2,3],960,1320,fill=Y,mx=250)]),
(10.34,13.92,flw('ff5fa2','ffd1e3','c04bff','ff8fb8'),d6,[Row(5,[0,1],770,1200,mx=210),Row(5,[2,3],970,1330,fill=('ffd6e6','ff5f98'),mx=240)]),
(13.92,17.97,flw('2a0a3a','8c1240','4a0d5e','c9304a'),d7,[Row(6,[0],165,1320,'Lobster',('ffffff','ffc3b0'),'5a0420',mx=300,up=False),Row(6,[1,2],405,1320,fill=Y,mx=170)]),
(17.97,22.4,lambda t:WHITE.copy(),d8,[Row(7,[0],200,1340,'Oswald',('111111',),'ffffff',mx=330),Row(7,[1,2,3],420,1300,'Rubik',('ff2b4d','c4002f'),'ffffff',mx=170)]),
(22.4,25.36,flw('18b7b0','7ae0d0','ff9ec0','3f8cff'),d9,[Row(8,[0],760,1320,fill=PK,mx=210),Row(8,[1,2],960,1340,fill=Y,mx=230)]),
(25.36,DUR+1,flw('2b1266','ff6a5c','7a2fb5','ffb45e'),d10,[Row(9,[0],190,1320,'Lobster',('ffffff','ffd7a0'),'3a0b45',mx=330,up=False),Row(9,[1,2,3],400,1300,fill=Y,mx=170)])]
def frame(n):
    t=n/FPS;i=max(k for k,s in enumerate(SC) if s[0]<=t);a,b,bg,dr,rows=SC[i];q=t-a
    im=bg(t);dr(im,t,q)
    for r in rows:r.draw(im,t)
    # смаз на склейке: уход одной сцены и влёт другой
    X=.10;v=0
    if q<X*1.4 and i:v=(1-out(q/(X*1.4)))
    elif b-t<X and i<len(SC)-1:v=-((1-(b-t)/X)**2)
    if abs(v)>.01:
        ax=i%2 if v>0 else (i+1)%2;D_=(W if ax==0 else H);o=int(v*D_*.32);k=max(int(abs(v)*190),1)
        im=cv2.warpAffine(im,np.float32([[1,0,o*(ax==0)],[0,1,o*(ax==1)]]),(W,H),borderMode=cv2.BORDER_REFLECT);im=cv2.blur(im,(k,1) if ax==0 else (1,k),borderType=cv2.BORDER_REFLECT)
    if i in(5,6,7,9) and q<.18:im+=(255-im)*(1-q/.18)*.55
    im*=ss((t+.12)/.25)*ss((DUR-.05-t)/.9);return im.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    o,a=sys.argv[1:3];os.makedirs(o,exist_ok=True);N=int(DUR*FPS)
    if '/' in a:p,q=map(int,a.split('/'));J=range(p*N//q,(p+1)*N//q)   # подряд, чтобы кэш спрайтов был мал
    else:J=[int(float(x)*FPS+.5) for x in a.split(',')]
    for n in J:cv2.imwrite(f'{o}/{n:04d}.png',frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
