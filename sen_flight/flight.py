#!/usr/bin/env python3
"""«Sen!» — один непрерывный пролёт камеры между парнем и девушкой, слова облетают их в глубине.
flight.py <выход> <часть/всего | секунды через запятую>"""
import sys,os,json,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);P_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,DUR,F_=1440,1080,30,29.4,1100.
L=json.load(open(P_+'/lyrics_timing.json'));L[7]['words'][3]['c']=[19.95,20.3,20.65,21.0,21.35,21.7];PUL=json.load(open(P_+'/pulse.json'))
cl=lambda x:min(max(x,0.),1.);ss=lambda x:cl(x)**2*(3-2*cl(x));s5=lambda x:cl(x)**3*(cl(x)*(cl(x)*6-15)+10);out=lambda x:1-(1-cl(x))**3
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)]);CR,INK,YE,WH='a8001f','121114','ffdf1c','ffffff'
def prem(i):i=i.astype(np.float32);i[...,:3]*=i[...,3:]/255;i[...,3]/=255;return i
def blur(i,s):
    if s<.4:return i
    p=int(s*3);return cv2.GaussianBlur(cv2.copyMakeBorder(i,p,p,p,p,cv2.BORDER_CONSTANT),(0,0),s)
_c={}
def S(n,b=0):
    if (n,b) not in _c:_c[n,b]=blur(prem(cv2.imread(f'{P_}/sprites/{n}.webp',-1)),b)
    return _c[n,b]
def put(im,sp,x,y,s=1.,rot=0.,a=1.,sx=1.):
    if a<=.004 or s<=.01:return
    h,w=sp.shape[:2];c,n=math.cos(rot)*s,math.sin(rot)*s;M=np.float32([[c*sx,-n,0],[n*sx,c,0]]);M[:,2]=[x-M[0,0]*w/2-M[0,1]*h/2,y-M[1,0]*w/2-M[1,1]*h/2]
    P=M@np.float32([[0,w,0,w],[0,0,h,h],[1,1,1,1]]);x0,y0=np.maximum(np.floor(P.min(1)).astype(int)-1,0);x1=min(int(P[0].max())+2,W);y1=min(int(P[1].max())+2,H)
    if x1<=x0 or y1<=y0:return
    M[:,2]-=(x0,y0);q=cv2.warpAffine(sp,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if s<.5 else cv2.INTER_LINEAR);r=im[y0:y1,x0:x1];r*=1-q[...,3:]*a;r+=q[...,:3]*a
YY,XX=np.mgrid[0:H,0:W].astype(np.float32);R2=((XX-W/2)/(W*.62))**2+((YY-H/2)/(H*.62))**2
def noise(w,h,s,seed):
    n=0
    for k in range(5):
        r=np.random.default_rng(seed+k).normal(size=(max(int(h/s*2**k),2)+3,max(int(w/s*2**k),2)+3)).astype(np.float32);n=n+cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)*.55**k
    return (n-n.min())/(n.max()-n.min())
# ---- станции: центр в мире, мир W бумага / E огонь / S небо, время прилёта
ST=[(0,0,-9),(1750,-220,3.32),(3500,140,4.97),(5450,0,6.88),(7200,240,8.66),(8950,-40,10.45),(10750,180,13.9),(10900,-2050,17.78),(12750,-2230,19.93),(14550,-2020,22.44),(14700,-4250,25.32)]
TR=.72;EW,ESY,SWY=4480,-930,-3130
def cam(t):
    """положение камеры: медленный дрейф у станции + плавный перелёт с отъездом"""
    def pose(k):
        x,y,ta=ST[k];tb=ST[k+1][2] if k+1<len(ST) else DUR;u=(t-ta if k else t)/max(tb-max(ta,0),.1);d=1 if k%2 else -1;u=min(max(u,-.6),1.6);m=min((tb-max(ta,0))/2.4,1.6)*(.55 if k==0 else 1)
        return np.array([x+d*(70-140*u)*m*.6,y+(18-36*u)*m,-1175+(95*u)*m,d*(.012-.024*u)])
    k=max(i for i,s in enumerate(ST) if t>=s[2]-TR/2);u=(t-ST[k][2]+TR/2)/TR
    if k==0 or u>=1:return pose(k)
    w=s5(u);p=pose(k-1)*(1-w)+pose(k)*w;b=math.sin(math.pi*u)**2;up=abs(ST[k][1]-ST[k-1][1])>1000;p[2]-=330*b;p[3]+=(.0 if up else .045)*b*(1 if k%2 else -1);p[1]-=0 if up else 90*b;return p
class V:
    def __init__(s,t):s.x,s.y,s.z,s.r=cam(t);s.c,s.n=math.cos(s.r),math.sin(s.r)
    def __call__(s,x,y,z):
        d=z-s.z
        if d<70:return None
        k=F_/d;X,Y=(x-s.x)*k,(y-s.y)*k;return W/2+X*s.c-Y*s.n,H/2+X*s.n+Y*s.c,k
def near(d):return cl((d-90)/170)          # всё, что вплотную к объективу, растворяется
# ---- текст
F=lambda s:ImageFont.truetype(P_+'/fonts/Montserrat.ttf',s,layout_engine=ImageFont.Layout.BASIC)
SS=1.2
def glyph(sz,ch,col,mode):
    sz=int(sz*SS);f=F(sz);g=36;w=int(f.getlength(ch))+2*g;h=int(sz*1.5)+2*g;o=(g,int(sz*1.05)+g);k=max(3,sz//38)
    def m(sw=0):i=Image.new('L',(w,h));ImageDraw.Draw(i).text(o,ch,font=f,fill=255,anchor='ls',stroke_width=sw,stroke_fill=255);return np.asarray(i,np.float32)/255
    a=m()
    if mode=='line':a=np.clip(m(k)-cv2.erode(a,np.ones((2,2))),0,1)
    r=np.dstack([a[...,None]*hx(col),a])
    if mode=='edge':e=cv2.GaussianBlur(m(max(6,sz//19)),(0,0),1.1);u=np.dstack([e[...,None]*np.float32([253]*3),e]);r=r+u*(1-a[...,None])
    if mode=='glow':
        e=np.clip(cv2.GaussianBlur(a,(0,0),13)*.7,0,1);d=np.clip(cv2.GaussianBlur(m(max(5,sz//22)),(0,0),2.2)*.9,0,1);u=np.dstack([e[...,None]*hx(col)*.45*(1-d[...,None])+d[...,None]*np.float32([6,14,34]),np.maximum(e*.6,d)]);r=r+u*(1-a[...,None])
    return r.astype(np.float32),o
class Word:
    """слово в пространстве. way: b — облетает персонажа сзади, f — спереди, z — вылетает из-за камеры, u — из глубины"""
    def __init__(s,k,x,y,z,sz,pi,wi,col,mode='edge',way='b',al='l',mw=None,ax=0,rot=0.,txt=None,t=None,step=.05,a=1.,keep=False):
        w=L[pi]['words'][wi] if pi is not None else None;s.tx=(txt or w['w']).upper();s.k,s.way,s.a,s.keep=k,way,a,keep
        if mw:sz=min(sz,int(100*mw/F(100).getlength(s.tx)))
        f=F(sz);T=f.getlength(s.tx);x0={'l':x,'c':x-T/2,'r':x-T}[al];s.w=T;c,n=math.cos(rot),math.sin(rot);s.rot=rot;s.g=[];X,Y=ST[k][:2];s.te=ST[k+1][2] if k+1<len(ST) else 99;s.ax=X+ax
        for i,ch in enumerate(s.tx):
            if ch==' ':continue
            sp,o=glyph(sz,ch,col,mode);dx=x0+f.getlength(s.tx[:i])-x+(sp.shape[1]/2-o[0])/SS;dy=(sp.shape[0]/2-o[1])/SS+sz*.36
            s.g.append((sp,X+x+dx*c-dy*n,Y+y+dx*n+dy*c,z,w['c'][i]-.04 if w else t+i*step,i))
    def items(s,Q,v,t):
        for sp,x,y,z,ti,i in s.g:
            u=(t-ti+.52)/.60
            if u<=0:continue
            e=out(u);a=cl(u*2.2)*s.a;sx=1.;r=s.rot
            if u<1:
                if s.way in'bf':
                    g=1 if s.way=='b' else -.62;mx=2*s.ax-x;x=mx+(x-mx)*e;z=z+g*430*math.sin(math.pi*e);y=y-70*math.sin(math.pi*e)*g;sx=.35+.65*abs(math.cos(math.pi*e*.98)) if s.way=='b' else .55+.45*e;r+=(1-e)*.25*g
                elif s.way=='z':z=z-760*(1-e);y=y+240*(1-e);r+=(1-e)*.5
                else:z=z+1500*(1-e);y=y-160*(1-e);r-=(1-e)*.3
            q=(t-s.te+.14-.010*i)/.50                            # уход: пролетает мимо камеры
            if q>0 and not s.keep:z-=900*q*q*(1 if i%2 else .75);y+=(150 if i%3 else -170)*q*q;r+=q*q*(.5 if i%2 else -.4);a*=1-ss((q-.55)/.45)
            if a>.01:Q.append((z,lambda im,P,sp=sp,sx=sx,r=r,a=a,d=z-v.z:put(im,sp,P[0],P[1],P[2]/SS,r+v.r,a*near(d),sx),x,y))
class Ring:
    """кольцо из букв вокруг персонажа: дальняя половина проходит за спиной, ближняя — перед грудью"""
    def __init__(s,k,ax,y,R,txt,sz,col,mode,sp=.55,tilt=.12,t0=None,t1=None):
        s.k,s.R,s.sp,s.tilt=k,R,sp,tilt;X,Y=ST[k][:2];s.x,s.y=X+ax,Y+y;s.t0=ST[k][2]-.3 if t0 is None else t0;s.t1=(ST[k+1][2]+.3 if k+1<len(ST) else 99) if t1 is None else t1;f=F(sz);n=max(1,int(2*math.pi*R/f.getlength(txt)));tx=txt*n;T=f.getlength(tx);s.g=[]
        for i,ch in enumerate(tx):
            if ch!=' ':g,o=glyph(sz,ch,col,mode);s.g.append((g,2*math.pi*(f.getlength(tx[:i])+f.getlength(ch)/2)/T))
    def items(s,Q,v,t):
        a=ss((t-s.t0)/.6)*ss((s.t1-t)/.4)
        if a<=0:return
        for g,th in s.g:
            q=th-(t-s.t0)*s.sp-1.2;c=math.cos(q);x,z=s.x+s.R*math.sin(q)*(.6+.4*a),-s.R*.62*c;y=s.y+s.tilt*s.R*math.sin(q)+c*34
            if abs(c)>.06:Q.append((z,lambda im,P,g=g,c=c,q=q,d=z-v.z:put(im,g,P[0],P[1],P[2]/SS,s.tilt*c*.9+v.r,a*(.95 if c>0 else .6)*near(d),c),x,y))
WD=[]
def words():
    if WD:return
    A=WD.append
    # 0 парень
    k=0;q=dict(ax=330);A(Word(k,-590,-385,40,150,0,0,CR,way='z',mw=540,**q));A(Word(k,-585,-245,20,112,0,1,INK,way='b',**q));A(Word(k,-105,-245,20,112,0,2,INK,way='b',**q));A(Word(k,-585,-90,-40,165,0,3,CR,way='b',mw=520,**q))
    A(Word(k,-585,70,-40,112,0,4,INK,way='f',mw=520,**q));A(Word(k,-545,285,-150,175,0,5,CR,way='f',mw=420,rot=-.03,**q));A(Word(k,-95,271,-150,175,0,6,INK,way='f',mw=560,rot=-.03,**q))
    # 1 девушка
    k=1;q=dict(ax=-300);A(Word(k,110,-300,60,150,1,0,INK,mw=520,**q));A(Word(k,110,-125,30,150,1,1,INK,mw=520,**q));A(Word(k,0,280,-150,205,1,2,CR,way='f',al='c',mw=1040,rot=-.03,**q))
    # 2 парень
    k=2;q=dict(ax=310);A(Word(k,-640,-290,60,150,2,0,INK,mw=600,**q));A(Word(k,-640,-120,30,150,2,1,INK,mw=560,**q));A(Word(k,0,285,-150,205,2,2,CR,way='f',al='c',mw=1010,rot=.03,**q))
    # 3 девушка, огонь
    k=3;q=dict(ax=-300,mode='glow');A(Word(k,90,-330,60,150,3,0,WH,way='z',**q));A(Word(k,90,-165,40,150,3,1,WH,way='z',**q));A(Word(k,90,0,10,112,3,2,WH,mw=540,**q));A(Word(k,0,285,-150,195,3,3,YE,way='f',al='c',mw=1030,rot=-.03,**q))
    # 4 парень, огонь
    k=4;q=dict(ax=310,mode='glow');A(Word(k,-645,-300,50,140,4,0,WH,mw=600,**q));A(Word(k,-645,-130,20,140,4,1,WH,mw=560,**q));A(Word(k,-545,285,-150,175,4,2,YE,way='f',mw=420,rot=.02,**q));A(Word(k,-60,295,-150,175,4,3,YE,way='f',mw=560,rot=.02,**q))
    # 5 девушка, огонь
    k=5;q=dict(ax=-300,mode='glow');A(Word(k,130,-320,60,160,5,0,WH,mw=440,**q));A(Word(k,130,-140,30,150,5,1,WH,mw=440,**q));A(Word(k,-575,285,-150,175,5,2,YE,way='f',mw=740,rot=-.02,**q));A(Word(k,215,270,-150,150,5,3,WH,way='z',mw=290,rot=-.02,**q))
    A(Ring(k,-300,235,560,'сен  ✦  '.replace('✦','·'),74,YE,'glow',.7,.10,t1=11.3))
    # 6 вдвоём, сердце
    k=6;q=dict(ax=0,mode='glow');A(Word(k,0,-370,70,200,6,0,YE,way='u',al='c',mw=1180,**q));A(Word(k,0,215,-110,160,6,1,WH,way='b',al='c',mw=980,**q));A(Word(k,0,338,-110,110,6,2,YE,way='f',al='c',mw=560,**q))
    # 7 девушка, облака
    k=7;q=dict(ax=300);A(Word(k,-645,-300,-15,200,7,0,CR,mw=600,**q));A(Word(k,-655,-110,0,160,7,1,INK,mw=560,**q));A(Word(k,-655,60,-30,160,7,2,INK,way='f',**q));A(Ring(k,300,250,600,'махаббат  ·  ',66,CR,'edge',.5,-.09))
    # 8 парень, облака — длинная нота: слово эхом уходит в глубину
    k=8;q=dict(ax=-310)
    for i in range(4):A(Word(k,650,-300+i*150,130+i*30,185,None,0,CR,'line',al='r',mw=600,txt='жылдар',t=20.3+i*.28,step=.03,a=.75-.12*i,way='u',ax=-310))
    A(Word(k,0,285,-150,205,7,3,CR,way='f',al='c',mw=960,rot=-.02,**q))
    # 9 девушка на облаке
    k=9;q=dict(ax=390);A(Word(k,-660,-310,20,170,8,0,CR,mw=860,**q));A(Word(k,-655,-130,0,140,8,1,INK,mw=740,**q));A(Word(k,-655,75,-60,210,8,2,CR,way='f',mw=640,**q))
    for i in range(2):A(Word(k,-655,235+i*130,40+i*40,170,None,0,CR,'line',mw=520,txt='тыңда',t=24.45+.12*i,step=.02,a=.6-.15*i,way='u',ax=390))
    # 10 вместе
    k=10;q=dict(ax=0);A(Word(k,0,-425,-20,180,9,0,CR,way='b',al='c',mw=1080,**q));A(Word(k,-545,240,-90,150,9,1,INK,way='f',mw=560,**q));A(Word(k,75,240,-90,150,9,2,INK,way='f',mw=460,**q));A(Word(k,0,368,-90,165,9,3,CR,way='f',al='c',mw=860,**q))
# ---- фоны
def ridge(seed,amp,sh):
    n=noise(3400,8,420,seed)[4];yy=np.arange(620)[:,None];top=30+amp*(1-n)[None];m=np.clip(yy-top,0,1);d=np.clip((yy-top)/330,0,1);a=(m*(1-d)*sh*(.55+.8*noise(3400,620,60,seed+9))).astype(np.float32);return np.dstack([a[...,None]*np.float32([150,146,146]),a]).astype(np.float32)
RG=[ridge(1,240,.42),ridge(7,250,.6)];PAPER=np.dstack([(.965-.05*np.clip(R2,0,1.5)+.018*(noise(W,H,500,3)-.5))]*3)*np.float32([246,249,252])
_n=noise(3000,H+500,420,40);_g=np.linspace(0,1,H+500)[:,None];_e=np.exp(-((_g-.72)/.15)**2)*(.45+.8*_n);EMB=np.dstack([10+8*_e,15+58*_e+9*_n,40+165*_e+28*_n]).astype(np.float32)
SKY=(np.dstack([.60+.30*noise(3000,H+900,700,60)+.10*np.linspace(0,1,H+900)[:,None]]*3)*np.float32([248,250,252])).astype(np.float32)
FN=noise(720,1600,150,80)
def flames(im,t,m,h=300):
    w2,h2=W//4,h//4;y,x=np.mgrid[0:h2,0:w2].astype(np.float32);o=t*230
    smp=lambda X,Y:cv2.remap(FN,(X%719).astype(np.float32),(Y%1599).astype(np.float32),cv2.INTER_LINEAR)
    n=smp(x*1.7+24*smp(x+90,y*.9+o*.5),y*1.15+o);v=np.clip((y/h2)*1.25+(n-.5)*1.7-.66,0,1);v=cv2.resize(v,(W,h),interpolation=cv2.INTER_CUBIC).clip(0,1);im[H-h:]+=np.dstack([v**3*110,v**1.7*200,np.clip(v*1.9,0,1)*250])*.85*m
def crop(b,x,y):
    x=min(max(x,0),b.shape[1]-W-1);y=min(max(y,0),b.shape[0]-H-1);i,j=int(x),int(y);return cv2.warpAffine(b[j:j+H+1,i:i+W+1],np.float32([[1,0,i-x],[0,1,j-y]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def back(v):
    """граница миров проходит по самому пространству, поэтому монтажных склеек нет"""
    def edge(n,c,w):
        P=V.__call__(v,c if n=='x' else v.x,c if n=='y' else v.y,260);q=(XX-P[0]) if n=='x' else (YY-P[1]);return np.clip(q/w+.5,0,1)
    a=edge('x',EW,240)[...,None];e=edge('y',ESY,300)[...,None];s=edge('y',SWY,300)[...,None]      # правее / ниже / ниже
    low=v.y>-1000;fire=a*e if v.y>-2000 else a*0;sky=s*(1-e) if v.y<-60 and v.x>9000 else a*0;pap=1-fire-sky;im=np.zeros((H,W,3),np.float32)
    if pap.max()>.004:
        p=PAPER.copy();ox=v.x if v.y>-1500 else v.x-14000
        for i,g in enumerate(RG):
            y0=520+i*110-(v.y if v.y>-1500 else v.y+4250)*.12;M=np.float32([[1,0,-260-ox*(.18+.13*i)],[0,1,y0]]);r=cv2.warpAffine(g,M,(W,H));p=p*(1-r[...,3:])+r[...,:3]
        im+=p*pap
    if fire.max()>.004:im+=crop(EMB,(v.x-3800)*.17,250+v.y*.14)*fire
    if sky.max()>.004:im+=crop(SKY,(v.x-10300)*.2,450+(v.y+2100)*.22)*sky
    return im,fire
# ---- предметы
def daisy(Q,v,x,y,z,s,t,ti,k=0,b=0,leaf=1,warm=0):
    u=(t-ti)/.7
    if u<=0:return
    q=cl(u)-1;e=1+2*q**3+q*q;w=.05*math.sin(t*1.7+x)
    def f(im,P):
        a=near(z-v.z)
        if leaf:
            for r in(-.5,2.4):put(im,S('leaf',b),P[0]+math.cos(r+w+k)*150*s*P[2],P[1]+math.sin(r+w+k)*150*s*P[2],.8*s*e*P[2],r+w+k,a)
        put(im,S(f'daisy{k%3}'+('e' if warm else ''),b),P[0],P[1],s*e*P[2],(1-cl(u))*-1.4+w+x,a)
    Q.append((z,f,x,y))
def spr(Q,v,n,x,y,z,s=1.,rot=0.,sx=1.,b=0,a=1.):
    if abs(x-v.x)<2600 and abs(y-v.y)<2400:Q.append((z,lambda im,P:put(im,S(n,b),P[0],P[1],P[2]*s,rot+v.r,a*near(z-v.z),sx),x,y))
def pp(t,n,f):i=int(t*f)%(2*n-2);return i if i<n else 2*n-2-i
def girl(t,m):return f'smile{pp(t,8,8)}_{m}'
def boy(t,m):return f'blank{pp(t,8,6)}_{m}'
def hearts(im,P,t):
    s=P[2]*(1+.10*PUL[min(int(t*FPS),len(PUL)-1)]+.03*math.sin(t*6));R=int(420*s);x,y=int(P[0]),int(P[1]);x0,x1,y0,y1=max(x-R,0),min(x+R,W),max(y-R,0),min(y+R,H)
    if x1<=x0 or y1<=y0:return
    X=(XX[y0:y1,x0:x1]-P[0])/(150*s);Y=(YY[y0:y1,x0:x1]-P[1])/(150*s);o=t*300
    n=cv2.remap(FN,((X*120+300)%719).astype(np.float32),((Y*120+o+400)%1599).astype(np.float32),cv2.INTER_LINEAR)-.5;yy=-(Y+np.where(Y<0,.30*n*np.abs(Y),.15*n))*1.05+.1;xx=X*1.05+.2*n*np.clip(-Y,0,1)
    f=(xx*xx+yy*yy-1)**3-xx*xx*yy**3;d=np.cbrt(f);c=np.clip(-d*2.2,0,1);g=np.exp(-np.clip(np.hypot(X,Y)-.2,0,9)**2/1.3);r=im[y0:y1,x0:x1];r+=g[...,None]*np.float32([14,75,190])*.85;m=np.clip(-d*9+.4,0,1)[...,None];k=np.clip(.62*c+.10+1.1*n,0,1);r*=1-m;r+=m*np.dstack([20+150*k**2.5,50+190*k,225+30*k])
EMS=np.random.default_rng(3).uniform(size=(80,6))
def embers(im,t,m,v):
    for q in EMS:
        d=.5+q[5];y=H+20-((t*(60+150*q[2])+q[1]*1200+v.y*.4*d)%1200);x=(q[0]*W*1.2-v.x*.45*d+30*math.sin(t*(1+2*q[3])+q[4]*6))%(W*1.2)-60;r=1.2+3.2*q[5]**2;x0,y0=int(x)-12,int(y)-12
        if 0<=x0<W-25 and 0<=y0<H-25:im[y0:y0+25,x0:x0+25]+=(np.exp(-((XX[:25,:25]-12)**2+(YY[:25,:25]-12)**2)/(2*r*r))*(.5+.5*math.sin(t*7+q[3]*20))*m[y0+12,x0+12,0])[...,None]*np.float32([40,130,255])
PT=np.random.default_rng(8).uniform(size=(34,7))
def petals(Q,v,t):
    for q in PT:                                                  # лепестки живут вокруг камеры в глубине
        z=-650+1500*q[2];R=2300;x=v.x+((q[0]*R-t*70*(.6+q[3])-v.x)%R)-R/2;y=v.y+((q[1]*1900+t*110*(.6+q[4])-v.y)%1900)-950;b=0 if z>-350 else 5
        if (x>EW and y>ESY):continue
        Q.append((z,lambda im,P,q=q,z=z,b=b:put(im,S('petal',b),P[0],P[1],.16*P[2]*(.7+q[5]),t*(1+2*q[6])*.7+q[0]*9,near(z-v.z)*.95,.3+.7*abs(math.cos(t*(1+q[5])+q[0]*7))),x,y))
def scene(t):
    words();v=V(t);im,fm=back(v);Q=[];add=lambda *a,**k:spr(Q,v,*a,**k);bob=6*math.sin(t*1.5);on=lambda k,p=.75:ST[k][2]-p<t<(ST[k+1][2]+.6 if k+1<len(ST) else 99)
    for i in(7,8,9):                                              # дальние облака неба
        X,Y=ST[i][:2];add('cloud2',X-500,Y-260,700,1.5,a=.6);add('cloud3',X+620,Y-420,820,1.5,a=.6)
    if on(0):
        add('shock_w',330,170+bob,0,.98)
        for x,y,z,s,ti,k,b in((690,300,-120,.85,.05,0,0),(560,470,-200,.62,.3,1,0),(-60,520,-120,.5,1.6,2,0),(690,-160,60,.5,.9,2,0),(60,-420,120,.42,1.3,1,0),(-760,560,-420,.9,.1,0,8)):daisy(Q,v,x,y,z,s,t,ti,k,b)
    if on(1):
        X,Y=ST[1][:2];add('close_w',X-330,Y+150+bob,0,.86)
        for x,y,z,s,k in((-560,-330,-10,.42,0),(-440,-400,-12,.46,1),(-310,-420,-14,.50,2),(-180,-385,-12,.44,0),(-80,-315,-10,.36,1),(620,60,60,.55,2),(-700,470,-160,.75,1),(640,500,-150,.7,0)):daisy(Q,v,X+x,Y+y+(bob if y<-300 else 0),z,s,t,2.75+k*.08,k,0,0 if y<-300 else 1)
    if on(2):
        X,Y=ST[2][:2];add(boy(t,'w'),X+330,Y+165+bob,0,1.0,sx=-1)
        for x,y,z,s,k in((700,80,80,.6,0),(-700,480,-160,.72,1),(690,490,-170,.8,2),(-90,-420,150,.5,0)):daisy(Q,v,X+x,Y+y,z,s,t,4.5+k*.1,k)
    # граница бумага | огонь: пролетаем сквозь дым и лепестки
    if 6.<t<7.6:
        for x,y,z,s,r in((0,-300,-420,2.6,1.45),(60,420,-440,2.7,1.7),(-90,60,-520,2.2,1.55)):add('petal',EW+x,40+y,z,s,r,b=16)
    if on(3):X,Y=ST[3][:2];add(girl(t,'e'),X-300,Y+150+bob,0,.96)
    if on(4):X,Y=ST[4][:2];add(boy(t,'e'),X+320,Y+165+bob,0,1.0)
    if on(5):X,Y=ST[5][:2];add('close_e',X-330,Y+140+bob,0,.86)
    if on(6):
        X,Y=ST[6][:2];add('sitboy_e',X-400,Y+90+bob*.5,10,.86);add('sitgirl_e',X+430,Y+90-bob*.5,10,.86);Q.append((-10,lambda im,P:hearts(im,P,t),X+80,Y-60+bob))
    if t>16.9:
        for i in range(9):add(f'cloud{i%4}',10900+(i-4)*420,ESY+60*(i%3)-40,(-420,120,-250)[i%3],1.5,b=(7,0,3)[i%3])
    if on(7):
        X,Y=ST[7][:2];add(girl(t,'w'),X+350,Y+150+bob,0,.96,sx=-1)
        for x,y,s,k in((210,-330,.36,0),(290,-385,.42,1),(385,-390,.42,2),(470,-335,.36,0)):daisy(Q,v,X+x+20,Y+y+15+bob,-10,s,t,17.7+k*.1,k,0,0)
        add('cloud1',X+350,Y+640,-90,1.5);add('cloud0',X-520,Y+620,-130,1.4);add('cloud2',X+800,Y+520,-330,1.0,b=5)
    if on(8):
        X,Y=ST[8][:2];add(boy(t,'w'),X-330,Y+165+bob,0,1.0,sx=-1);add('cloud3',X-350,Y+650,-80,1.6);add('cloud1',X+500,Y+600,-60,1.4)
        for x,y,s,k in((-640,440,.5,0),(-60,470,.45,1)):daisy(Q,v,X+x,Y+y,-120,s,t,20.3+k*.2,k)
    if on(9):
        X,Y=ST[9][:2];add('sitgirl_w',X+410,Y-10+bob,0,1.02);add('cloud0',X+400,Y+440+bob,-30,1.35);add('cloud2',X+700,Y+560,-200,1.2,b=3);add('cloud3',X-420,Y+600,-60,1.4)
        for x,y,s,k in((230,350,.42,0),(600,330,.46,1),(430,430,.5,2)):daisy(Q,v,X+x,Y+y+bob,-60,s,t,22.6+k*.15,k)
    if t>24.3:
        for i in range(8):add(f'cloud{(i+1)%4}',14700+(i-3.5)*430,SWY+70*(i%3)-60,(-420,120,-250)[i%3],1.5,b=(7,0,3)[i%3])
    if on(10):
        X,Y=ST[10][:2];add(boy(t,'w'),X-370,Y+165+bob,20,.86);add(girl(t,'w'),X+390,Y+180-bob,0,.86,sx=-1)
        for x,y,s,k in((285,-265,.32,0),(365,-315,.38,1),(450,-320,.38,2),(530,-270,.32,0)):daisy(Q,v,X+x,Y+y+25-bob,-10,s,t,25.2+k*.1,k,0,0)
        for i,(x,y,z,s) in enumerate(((-690,470,-110,.8),(690,460,-110,.85),(0,60,-60,.42),(-700,120,60,.5),(715,110,60,.5),(-420,540,-100,.6),(420,545,-100,.6),(0,560,-90,.6),(-800,620,-420,1.,),(820,620,-420,1.))):daisy(Q,v,X+x,Y+y,z,s,t,25.4+i*.16,i,8 if z<-400 else 0)
    petals(Q,v,t)
    for w in WD:
        if ST[w.k][2]-.8<t<(ST[w.k+1][2]+.6 if w.k+1<len(ST) else 99):w.items(Q,v,t)
    if fm.max()>.01:Q.append((-100,None,0,0))
    for z,f,x,y in sorted(Q,key=lambda q:-q[0]):
        if f is None:flames(im,t,fm[H-300:]);continue
        P=v(x,y,z)
        if P:f(im,P)
    if fm.max()>.01:embers(im,t,fm,v)
    # смаз только на перелёте
    a,b=cam(t-.012),cam(t+.012);k=F_/-v.z;dx,dy=(b[0]-a[0])*k*.62,(b[1]-a[1])*k*.62;n=int(min(math.hypot(dx,dy),90))
    if n>9:
        K=np.zeros((n|1,n|1),np.float32);c=n//2;h=math.hypot(dx,dy);cv2.line(K,(int(c-dx/h*c),int(c-dy/h*c)),(int(c+dx/h*c),int(c+dy/h*c)),1,1,cv2.LINE_AA);im=cv2.filter2D(im,-1,K/K.sum(),borderType=cv2.BORDER_REPLICATE)
    return im
MASK=np.zeros((H,W),np.uint8);b_=16;r_=26
cv2.rectangle(MASK,(b_+r_,b_),(W-b_-r_,H-b_),255,-1);cv2.rectangle(MASK,(b_,b_+r_),(W-b_,H-b_-r_),255,-1)
for x in(b_+r_,W-b_-r_):
    for y in(b_+r_,H-b_-r_):cv2.circle(MASK,(x,y),r_,255,-1,cv2.LINE_AA)
MASK=(MASK.astype(np.float32)/255)[...,None]
def frame(n):
    t=n/FPS;im=scene(t)+np.random.default_rng(n).normal(0,2.,(H,W,1)).astype(np.float32);return (im*ss((t+.15)/.3)*ss((DUR-.05-t)/.9)*MASK).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    o,a=sys.argv[1:3];os.makedirs(o,exist_ok=True);N=int(DUR*FPS+.5)
    if '/' in a:p,q=map(int,a.split('/'));J=range(p,N,q)
    else:J=[int(float(x)*FPS+.5) for x in a.split(',')]
    for n in J:cv2.imwrite(f'{o}/{n:04d}.png',frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
