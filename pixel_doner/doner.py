#!/usr/bin/env python3
"""«Донер -> желудок»: пиксельный ролик 270x480, 600 кадров, 30 к/с, бесшовная петля.
Нужно: pip install numpy scipy pillow ; ffmpeg.
  python3 doner.py               -> doner_reels.mp4 (видео + звук)
  python3 doner.py sheet a.png 0 30 60 ...   -> раскадровка выбранных кадров"""
import sys,os,math,subprocess as sp
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,N,FPS=270,480,600,30
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
B4=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47).astype(np.float32)
BAY=np.tile(B4,(H//4+1,W//4+1))[:H,:W]
R=np.random.default_rng(7)
S,C,PI=math.sin,math.cos,math.pi
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
def ss(a,b,x):x=cl((x-a)/(b-a));return x*x*(3-2*x)
lerp=lambda a,b,u:a+(b-a)*u
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.uint8)
def rnd(n):x=S(n*127.1+11.7)*43758.5453;return x-math.floor(x)
# ---------------- палитры (тёмный -> светлый)
P=dict(skin=hx('5a2430 8f3f3a c4684a e2935f f6bd85 ffe0b0'),skinb=hx('4a1c2c 7a3236 a8553f c97a50 e39f6c f3c38f'),hair=hx('1c0f1e 3a1a26 6b2b24 9c4426 cf6d2e f2a24a'),
 lav=hx('5c3420 94592c c98a48 e6b56c f7d798 fff0c4'),meat=hx('2e120f 57231a 853a20 b0582c d8813f f4b065'),tom=hx('4a0a16 8a1520 c42a26 ec5236 ff8a5c ffc09a'),let=hx('0f2e1c 1e5a2a 3a8c34 6cba42 a8dc5e dff59a'),
 sauce=hx('8a6a58 c4a48a e8d2b4 faecd2 fffaea ffffff'),foil=hx('2a3350 4c5c80 7c90ae abbed0 d8e6ec ffffff'),shirt=hx('0c2438 123f58 1c6478 2c8f94 54bcae 9ce4c8'),
 lips=hx('4a1a20 7c3030 a84a40 cc6e56 e69474 f8bc98'),mouth=hx('1c0612 3a0c1c 5e1626 8a2632 b43c44 d86062'),muc=hx('5a1430 942448 cc4668 ee7488 ffa8ac ffd8ce'),sub=hx('6a4a3c 9c7650 c8a468 e6cc8c f8e8b8 fffbe0'),
 circ=hx('3e0a1c 741426 ac2630 d8463c f47454 ffae80'),long=hx('2c0a26 581638 8c2646 bc4052 e26a60 ffa07c'),fat=hx('5a2c10 96541a cc8628 f0b43c ffd86a fff2a8'),deep=hx('030b14 061824 0a2a36 104450 1c6468 36908a'),
 acid=hx('3a4210 5e6a14 8c981c bcc42c e2e450 f8fa9c'),chy=hx('4a2c14 74481e a26c2c c89444 e4bc68 f8e09c'),cav=hx('16060f 2c0c1c 481428 662036 8a3044 b04c56'),bile=hx('12300e 235412 3f8418 6cb424 a4dc3c dcfa84'),
 cap=hx('4a0614 8a0e1c c82028 f04438 ff7c60 ffbca0'),vein=hx('1a1450 2c2a86 4450b8 6c84e0 9cb8f8 d4e6ff'),lac=hx('4a5a2c 6e8a3c 9cb858 c4d880 e4f0b0 fafce0'),rbc=hx('4c0412 8c0c1c c41c24 ec3c34 ff7258 ffb494'),
 plasma=hx('2c0a1a 4a1024 6c1a30 902c3c b04a4c d0745e'),glu=hx('0c3a5c 1468a0 22a0d8 50d4f4 a0f2ff f0ffff'),ami=hx('4a1460 7c28a0 b04cd4 dc84f4 f4b8ff fff0ff'),lip=hx('6a4008 a86c10 e0a020 fcd040 fff080 ffffd8'),
 iron=hx('181c2c 2c3448 4a5468 748090 a8b4bc e4ecec'))
INK=np.array([20,8,20],np.uint8)
# ---------------- текстуры
def worley(cell,seed,h=700,w=700):
    r=np.random.default_rng(seed);gy,gx=h//cell,w//cell;p=r.random((gy,gx,2));y,x=np.mgrid[0:h,0:w];cy,cx=y//cell,x//cell
    f1=np.full((h,w),1e9);f2=f1.copy();idd=np.zeros((h,w))
    for a in(-1,0,1):
        for b in(-1,0,1):
            i,j=(cy+a)%gy,(cx+b)%gx;q=p[i,j];d=np.hypot(cy+a+q[...,0]-y/cell,cx+b+q[...,1]-x/cell);m=d<f1
            f2=np.where(m,f1,np.minimum(f2,d));idd=np.where(m,(i*31+j*17)%97/97,idd);f1=np.where(m,d,f1)
    return f1.astype('f4'),(f2-f1).astype('f4'),idd.astype('f4')
WF=worley(16,1);WS=worley(9,2);WM=worley(12,3)
NZ=[gf(np.random.default_rng(i).standard_normal((700,700)),s,mode='wrap') for i,s in((5,1.1),(6,3.),(8,9.))];NZ=[(n/n.std()).astype('f4') for n in NZ]
def smp(t,y,x):return t[np.floor(y).astype(int)%700,np.floor(x).astype(int)%700]
def ramp(pal,v,dith=.55):return pal[np.clip(np.floor(np.clip(v,0,.999)*6+BAY[:v.shape[0],:v.shape[1]]*dith),0,5).astype(int)]
# ---------------- растр без сглаживания
def spline(p,k=8):
    p=np.asarray(p,float);n=len(p);t=np.linspace(0,1,k,endpoint=False)[:,None];o=[]
    for i in range(n):
        a,b,c,d=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o)
def mask(pts,smooth=True):
    im=Image.new('1',(W,H));q=spline(pts) if smooth else np.asarray(pts,float);ImageDraw.Draw(im).polygon([tuple(z) for z in q],fill=1);return np.array(im)
def rot(p,a,o):p=np.asarray(p,float)-o;return np.stack([p[:,0]*C(a)-p[:,1]*S(a),p[:,0]*S(a)+p[:,1]*C(a)],1)+o
def capsule(a,b,r1,r2=None):
    r2=r1 if r2 is None else r2;d=np.array(b,float)-a;L=max(1e-6,d@d);u=np.clip(((XX-a[0])*d[0]+(YY-a[1])*d[1])/L,0,1);return np.hypot(XX-a[0]-u*d[0],YY-a[1]-u*d[1])<r1+(r2-r1)*u
def shade(f,m,pal,Rr=20,tex=None,amp=.16,out=INK,gain=1.,lift=0.,L=(-.5,-.62,.6)):
    ys=np.flatnonzero(m.any(1));
    if not len(ys):return
    xs=np.flatnonzero(m.any(0));y0,y1,x0,x1=max(0,ys[0]-1),min(H,ys[-1]+2),max(0,xs[0]-1),min(W,xs[-1]+2);sl=(slice(y0,y1),slice(x0,x1));q=m[sl]
    pd=np.pad(q,1,mode='edge') ;d=edt(pd)[1:-1,1:-1]
    u=np.clip(d/Rr,0,1);h=gf(np.sqrt(1-(1-u)**2)*Rr,.8);gy,gx=np.gradient(h);n=1/np.sqrt(gx*gx+gy*gy+1)
    lum=(-gx*L[0]-gy*L[1]+L[2])*n;v=.16+.72*np.clip(lum,0,1)*gain+lift
    if tex is not None:v=v+tex[sl]*amp
    col=pal[np.clip(np.floor(np.clip(v,0,.999)*6+BAY[sl]*.45),0,5).astype(int)]
    f[sl][q]=col[q]
    if out is not None:e=q&(d<=1.01);f[sl][e]=out
def disc(f,x,y,r,pal,hl=True):
    x0,x1,y0,y1=int(max(0,x-r-1)),int(min(W,x+r+2)),int(max(0,y-r-1)),int(min(H,y+r+2))
    if x0>=x1 or y0>=y1:return
    X,Y=XX[y0:y1,x0:x1]-x,YY[y0:y1,x0:x1]-y;d=np.hypot(X,Y);m=d<=r;v=.62-(X+Y)/(r+.5)*.3-(d/r)**3*.25 if r>1.5 else np.full(d.shape,.75)
    q=f[y0:y1,x0:x1];q[m]=pal[np.clip((v*6).astype(int),0,5)][m]
    if hl and r>=3:
        a,b=int(x-r*.4),int(y-r*.45)
        if 0<=a<W and 0<=b<H:f[b,a]=pal[5]
def px(f,x,y,c,s=1):
    x,y=int(x),int(y)
    if -s<x<W and -s<y<H:f[max(0,y):max(0,y+s),max(0,x):max(0,x+s)]=c
# ---------------- текст
FC,FL=ImageFont.truetype('ps2p_cyrillic.ttf',8),ImageFont.truetype('ps2p_latin.ttf',8)
_tc={}
def tmask(s):
    if s not in _tc:
        im=Image.new('1',(8*len(s)+2,10));d=ImageDraw.Draw(im);d.fontmode='1'
        for i,c in enumerate(s):d.text((8*i+1,1),c,fill=1,font=FC if '\u0400'<=c<='\u04ff' else FL)
        _tc[s]=np.array(im)
    return _tc[s]
def text(f,s,x,y,c,tall=1,n=None):
    m=tmask(s if n is None else s[:n])
    if m.shape[1]<4:return
    m=np.repeat(m,tall,0);o=np.pad(m,2);d=np.zeros_like(o)
    for a in(-1,0,1):
        for b in(-1,0,1,2):d|=np.roll(o,(b,a),(0,1))
    h,w=o.shape;x,y=int(x)-2,int(y)-2;w=min(w,W-x);f[y:y+h,x:x+w][d[:,:w]]=INK;f[y:y+h,x:x+w][o[:,:w]]=c
TEAL=np.array([64,240,220],np.uint8);IV=np.array([255,246,220],np.uint8)
def timer(f,s,t):
    n=int(t*45)
    if n<=0:return
    k=int(t*8)%2 if t<1 else 0
    for j in(0,8):
        for i in range(6):
            q=np.array([[1+37+j+i+k,53+i-1,53+13-i-1]]);x,a,b=q[0]
            if a<=b:f[a-1:b+2,x-1:x+2]=np.where((f[a-1:b+2,x-1:x+2]==TEAL).all(-1,keepdims=True),TEAL,INK);f[a:b+1,x]=TEAL
    text(f,s,57,49,TEAL,2,n)
def label(f,s,x,y,tx,ty,t,end=9.,below=False):
    """выноска: ломаная линия от текста к точке (tx,ty), которая едет вместе с деталью"""
    if t<=0 or t>end:return
    u=cl(t/.28);w=8*len(s);sx=x+w/2;sy=y+10 if ty>y else y-3;p=[(sx,sy),(sx,sy+(6 if ty>y else -6)),(tx,sy+(6 if ty>y else -6)+abs(tx-sx)*0),(tx,ty)]
    el=(sx,(sy+ty)/2 if abs(ty-sy)<30 else sy+(12 if ty>y else -12));p=[(sx,sy),el,(tx,ty)]
    L=[math.dist(p[0],p[1]),math.dist(p[1],p[2])];g=u*(L[0]+L[1])
    pts=[]
    for i in(0,1):
        q=min(L[i],g);g-=q;k=int(max(abs(p[i+1][0]-p[i][0]),abs(p[i+1][1]-p[i][1])))+1
        pts+=[(lerp(p[i][0],p[i+1][0],j/k*q/max(L[i],.01)),lerp(p[i][1],p[i+1][1],j/k*q/max(L[i],.01))) for j in range(k+1)]
    for a,b in pts:px(f,a-1,b-1,INK,3)
    for a,b in pts:px(f,a,b,IV)
    if u>=1:px(f,tx-3,ty-3,INK,7);px(f,tx-2,ty-2,IV,5);px(f,tx-1,ty-1,TEAL if int(t*6)%2 else IV,3)
    text(f,s,x,y,IV,1,int(t*50)+1)
# ---------------- кривые слои стенки: d = расстояние от просвета
def wall(d,s,squeeze=0.,th=1.,glow=0.):
    """d,s — поля (px от просвета / координата вдоль). Слои: слизистая, подслизистая, кольцевая и продольная мышцы, жир"""
    dd=d/th;o=np.zeros(d.shape+(3,),np.uint8);hh,ww=d.shape
    b1=11+2*np.sin(s*.35);b2=27+2.5*np.sin(s*.11+1);b3=56+2*np.sin(s*.07);b4=86+3*np.sin(s*.05+2);b5=112+4*np.sin(s*.08)
    m=dd<b1;v=.92-dd/18+.13*np.sin(s*1.25)+.05*smp(NZ[0],s,dd*2);o[m]=ramp(P['muc'],v)[m]
    m=(dd>=b1)&(dd<b2);v=.56+.15*smp(NZ[1],s*.8,dd*3)+.12*np.sin(dd*1.2+2*np.sin(s*.13));q=ramp(P['sub'],v)
    ves=np.hypot((np.mod(s+9,46)-23),(dd-19)*1.2);q=np.where((ves<6.2)[...,None],ramp(P['cap'],.95-ves/8),q);vv=np.hypot((np.mod(s+32,46)-23),(dd-20)*1.2);q=np.where((vv<4.6)[...,None],ramp(P['vein'],.95-vv/6),q);o[m]=q[m]
    m=(dd>=b2)&(dd<b3);cw,ch=9.,10.;row=np.floor((dd-27)/cw);yy=np.mod(s+row*5,ch)-ch/2;xx=np.mod(dd-27,cw)-cw/2;rr=np.hypot(xx*1.05,yy)/4.9;v=.86-.62*rr**2-.12*(xx+yy)/5+glow+.05*smp(NZ[0],s,dd);o[m]=ramp(P['circ'],v)[m]
    m=(dd>=b3)&(dd<b4);q=dd+1.8*np.sin(s*.06)+.8*np.sin(s*.17);v=.5+.3*np.sin(q*1.05)+.1*np.sin(s*.9+np.floor(q/6)*2)+glow*.7;o[m]=ramp(P['long'],v)[m]
    m=(dd>=b4)&(dd<b5);w1,w2=smp(WF[0],s,dd),smp(WF[1],s,dd);v=np.where(w2<.09,.1,.98-w1*.75);o[m]=ramp(P['fat'],v)[m]
    m=dd>=b5;v=.25+.09*smp(NZ[2],s,dd)+.05*np.sin(s*.4+dd*.2);o[m]=ramp(P['deep'],v)[m]
    for b in(b1,b2,b3,b4,b5):o[np.abs(dd-b)<.55]=INK
    return o
# ---------------- уличная сцена
def make_bg():
    f=np.zeros((H,W,3),np.uint8);f[:]=ramp(hx('16204e 243a78 3a62a0 5e92bc 94c0c8 f2d8b0'),(YY/330)**1.25*.98,.9)
    for i in range(46):
        x,y=int(rnd(i)*W),int(rnd(i+90)*150);f[y,x]=(230,240,255) if i%3 else (150,190,230)
    def ridge(base,amp,seed,k):
        r=np.random.default_rng(seed);x=np.arange(W);return base-sum(amp/2**i*np.interp(x,np.linspace(0,W,int(k*2**i)),r.random(int(k*2**i))) for i in range(5))
    y1=ridge(262,120,3,5);m=YY>y1[None];v=.42+.16*smp(NZ[1],YY,XX)+.1*np.sign(np.gradient(y1))[None];snow=(YY-y1[None]<30+9*smp(NZ[1],YY,XX));f[m]=ramp(hx('1e2c5c 2e4678 466894 6a90b0 a4c4d4 eef8fa'),np.where(snow,v+.42,v-.12))[m]
    y2=ridge(290,56,9,8);m=YY>y2[None];f[m]=ramp(hx('0e2040 163456 204c68 2e6876 448a84 6caa94'),.35+.1*smp(NZ[0],YY,XX)+(300-YY)/200)[m]
    for i,(x,w,h) in enumerate([(-6,40,120),(30,30,92),(56,44,150),(97,30,100),(124,50,130),(170,40,160),(206,36,110),(238,46,140)]):
        y=360-h;m=(XX>=x)&(XX<x+w)&(YY>=y);f[m]=ramp(hx('10183a 182650 223668 2e4a7c 40648e 5a86a0'),.3+(XX-x)/w*.25+(YY-y)/900)[m]
        for a in range(x+4,x+w-5,8):
            for b in range(y+7,352,11):
                if rnd(a*3.1+b*7.7)>.42 and a>=0:f[b:b+6,a:a+4]=[(255,206,110),(255,164,78),(250,236,170),(110,190,210)][int(rnd(a+b*3)*4)]
    for i in range(9):
        x,s=i*33-6,.8+rnd(i)*.7
        for j in range(4):m=(np.abs(XX-x)<(YY-(330-46*s+j*13*s))*.62)&(YY<330-46*s+(j+2)*13*s+6)&(YY>330-46*s+j*13*s);f[m]=ramp(hx('08202c 0e343a 16504a 246e58 3e9468 78bc88'),.5-(XX-x)/50+.1*smp(NZ[0],YY,XX))[m]
    m=YY>346;f[m]=ramp(hx('141a38 202c50 32466c 4c688a 7492a6 a8c0c4'),.32+(YY-346)/500+.09*smp(NZ[0],YY*2,XX))[m]
    return f
BG=make_bg()
J=np.array([226.,250.])
def doner(f,ox,oy,a,bite,t,hand=True):
    """открытый край в (ox,oy), корпус уходит влево"""
    X=lambda p:rot(np.asarray(p,float)+[ox,oy],a,np.array([ox,oy]))
    c,s=C(-a),S(-a);lx=(XX-ox)*c-(YY-oy)*s;ly=(XX-ox)*s+(YY-oy)*c
    bm=np.zeros((H,W),bool)
    if bite:
        for(bx,by,r)in((8,-24,19),(-2,-6,20),(0,14,19),(9,30,18)):bm|=np.hypot(lx-bx,ly-by)<r
    if hand: # ладонь и предплечье позади
        shade(f,capsule(X([[-96,34]])[0],X([[-176,150]])[0],24,34),P['skin'],26,smp(NZ[1],YY,XX),.05)
        shade(f,mask(X([[-128,-6],[-70,-10],[-58,24],[-80,50],[-124,48]])),P['skinb'],18)
    fil=[(2,-26,13,'let'),(6,24,14,'let'),(8,-12,13,'meat'),(9,8,14,'meat'),(4,-1,11,'tom'),(1,33,9,'tom'),(0,-34,9,'let'),(10,-22,7,'tom'),(12,18,8,'meat'),(13,-3,6,'sauce'),(9,-31,5,'sauce'),(12,27,5,'sauce')]
    if bite:fil=[(x-20,y,r,p) for x,y,r,p in fil]
    for i,(x,y,r,p) in enumerate(fil):
        q=X([[x,y]])[0];ang=np.arctan2(YY-q[1],XX-q[0]);m=np.hypot(XX-q[0],YY-q[1])<r*(1+.16*np.sin(ang*(5 if p=='let' else 3)+i))
        shade(f,m&~(bm if bite else np.zeros_like(bm)),P[p],r*.8,smp(NZ[0],ly+50,lx+50+i*40),.12)
    body=mask(X([[0,-38],[4,-20],[1,0],[4,20],[0,38],[-40,40],[-100,33],[-146,24],[-150,0],[-146,-23],[-100,-33],[-40,-39]]))&~bm
    tex=smp(NZ[1],ly+200,lx+200);toast=smp(NZ[2],ly*2+90,lx*1.4+300)
    shade(f,body,P['lav'],34,tex-.9*(toast>.75),.13)
    m=body&(np.abs(ly-(lx+75)*.22+9)<1.1)&(lx>-70);f[m]=P['lav'][1]
    fo=body&(lx<-54+4*np.sin(ly*.9)+3*np.sin(ly*.33));k=np.sin(lx*.55+ly*.25)+np.sin(lx*.2-ly*.6);shade(f,fo,P['foil'],30,k,.13)
    m=fo&(np.mod(lx+ly*.5,34)<8);f[m]=(f[m]*np.array([1.,.62,.3])).astype(np.uint8)
    if hand:
        for i,(x,l) in enumerate(((-66,23),(-82,28),(-98,27),(-113,21))):
            shade(f,capsule(X([[x-5,40]])[0],X([[x+3,40-l*1.75]])[0],9.5,8.2),P['skin'],9);q=X([[x+4,40-l*1.95]])[0];disc(f,q[0],q[1],4,P['skin'][2:].repeat(2,0)[:6])
def face(f,op,eye,sauce=0,tongue=0,head=0,happy=0,cheek=0,t=0):
    """профиль влево; op — угол раскрытия челюсти"""
    dy=np.array([0,head]);rj=lambda p:rot(p,-op,J)+dy;up=lambda p:np.asarray(p,float)+dy
    shade(f,mask(up([[176,280],[184,330],[170,400],[165,500],[300,500],[300,260],[230,250]])),P['skinb'],46,smp(NZ[1],YY,XX),.04)
    shade(f,mask([[120,500],[128,438],[160,404],[200,392],[300,372],[300,500]]),P['shirt'],40,np.sin(XX*.8+YY*.25)*.6+smp(NZ[0],YY,XX)*.4,.07)
    shade(f,mask([[160,404],[200,386],[300,362],[300,380],[204,402],[166,418]]),P['shirt'],9,lift=.12)
    if 1:
        if op<.12:f[mask(np.vstack([up([[118,240],[212,240]]),rj([[205,262],[118,262]])]),False)]=P['mouth'][0]
        m=mask(np.vstack([up([[116,238],[150,236],[212,240]]),rj([[205,262],[150,268],[118,262]])]),False);shade(f,m,P['mouth'],40,gain=.55,out=None)
        tg=rj([[132,256],[150,246],[190,247],[206,262],[150,270]]);shade(f,mask(tg)&m,P['tom'],9,out=None)
    jaw=mask(rj([[113,254],[106,264],[110,276],[106,290],[116,307],[142,312],[186,303],[224,284],[242,254],[222,240],[180,256],[146,256]]));shade(f,jaw,P['skin'],34,smp(NZ[0],YY,XX),.03)
    bd=rj([[110,284],[107,294],[116,309],[132,311],[130,300],[120,296]]);shade(f,mask(bd),P['hair'],7,np.sin(XX*1.7),.2,None)
    if op>.16:
        for i in range(5):
            q=rj([[117+i*9,249],[124.6+i*9,249],[124.6+i*9,257],[117+i*9,257]]);m=mask(q,False);f[m]=(238,232,214);e=mask(q[[2,3]].repeat(2,0)+[[0,0],[0,0],[0,1],[0,1]],False);f[e]=(180,160,160)
    lip=rj([[110,251],[107,259],[116,263],[134,258],[152,254],[134,252]]);shade(f,mask(lip),P['lips'],6,gain=.9,out=P['lips'][0])
    head_=mask(up([[142,96],[126,128],[121,160],[115,172],[118,186],[103,206],[95,219],[101,229],[113,230],[107,239],[111,247],[140,248],[172,250],[196,262],[222,272],[250,262],[300,262],[300,60],[200,58]]));shade(f,head_,P['skin'],52,smp(NZ[1],YY,XX),.035)
    f[mask(up([[113,241],[140,247],[172,251],[172,253],[138,250],[112,246]]),False)]=P['skin'][1]
    if op>.16:
        for i in range(5):
            x=115+i*9;w=8 if i else 7;y=int(247+head);f[y:y+9-(i==4)*2,x:x+w]=(250,246,232);f[y+8-(i==4)*2,x:x+w]=(190,176,176);f[y:y+8,x+w]=(120,60,70)
    lu=up([[104,238],[108,247],[124,250],[140,249],[124,243],[112,235]]);shade(f,mask(lu),P['lips'],6,gain=.9,out=P['lips'][0])
    if cheek:shade(f,np.hypot((XX-176)/25,(YY-246-head)/19)<1,P['skin'],30,out=None,lift=.1)
    # щека, веснушки, ноздря, ухо
    for i in range(9):px(f,136+rnd(i)*34,208+rnd(i+20)*16+head,P['skin'][2],2 if i%3==0 else 1)
    f[mask(up([[172,251],[180,246],[182,241],[184,247],[176,254]]),False)]=P['skin'][0];f[mask(up([[108,222],[114,220],[117,224],[112,227]]),False)]=P['skin'][0]
    shade(f,mask(up([[214,182],[232,176],[242,192],[238,214],[224,228],[214,216]])),P['skinb'],12);shade(f,mask(up([[220,190],[231,186],[235,197],[229,212],[222,212]])),P['skinb'],5,gain=.6,out=None)
    m=mask(up([[158,150],[154,120],[132,132],[118,118],[128,104],[112,92],[134,82],[130,60],[156,64],[164,40],[186,54],[206,34],[222,52],[250,40],[300,46],[300,250],[252,246],[244,222],[240,176],[222,170],[208,196],[202,176],[196,150],[176,134]]),False)
    shade(f,m,P['hair'],24,np.sin(XX*.42+YY*.5+2*np.sin(YY*.07))+.5*smp(NZ[0],YY*.6,XX*2),.13)
    # глаз
    ey=int(178+head);b=int(happy*5)
    if eye>.15:
        w=mask([[127,ey+1],[133,ey-9*eye],[148,ey-9*eye],[158,ey+1],[148,ey+8*eye],[133,ey+8*eye]]);f[w]=(250,246,236);sh=w&(YY<ey-4*eye);f[sh]=(190,180,196);iris=w&(np.hypot(XX-137,(YY-ey))<7.5);f[iris]=(36,120,96);f[iris&(YY>ey+2)]=(84,190,130);f[w&(np.hypot(XX-136,YY-ey)<4)]=INK
        if w[ey-3,138]:f[ey-4:ey-1,138:141]=255
        ed=w&~np.roll(w,(1),0);f[ed]=INK;f[np.roll(ed,-1,0)]=INK
    else:
        for x in range(127,160):
            y=ey+int(((x-143)/16)**2*7*(1 if happy else -1))+(-2 if happy else 3);f[y:y+3,x]=INK
    for x in range(124,164):
        y=ey-19-b+int(((x-146)/18)**2*4)-(3 if eye>.8 else 0);f[y:y+5-(x>156)*2,x]=P['hair'][2];f[y,x]=P['hair'][4]
    if sauce>0:
        m=mask(up([[112,236],[120,228],[128,232],[136,230],[138,238],[128,243],[118,243]]))&(XX<112+27*sauce);shade(f,m,P['sauce'],6)
    if tongue>0:
        a=lerp(0,-26,tongue);q=np.array([[128,250],[112,250],[106+tongue*6,238],[112+tongue*10,226-tongue*2],[124+tongue*8,230],[128,241]])+dy;shade(f,mask(q),P['tom'],8,lift=.08)
CR=[(rnd(i*3.3)*2.7+1.9,40+rnd(i+7)*130,rnd(i+31),['lav','meat','let','tom','sauce'][i%5]) for i in range(44)]
def street(k):
    """k — кадр 0..599 (крайние сцены)"""
    f=BG.copy();t=k/FPS
    if k<300:
        op=.62*(1-ss(4,11,k)) if k<12 else .1*max(0,S((k-14)*.55))*(k<50)
        ox=lerp(118,151,cl(k/9)) if k<13 else lerp(151,40,ss(13,40,k));oy=258+(k>13)*20*ss(13,40,k);bite=k>=11;eye=lerp(1,0,ss(3,8,k));hd=(3*S(cl((k-8)/8)*PI) if k<16 else 1.5*S((k-14)*.55))
        shk=(k in(10,11,12))*(2 if k%2 else -2)
    else:
        v=k-501;op=0.;eye=1;hd=S(v*.09)*1.2*(1-ss(80,99,v));ox,oy,bite=-90,300,False;shk=0
        if k>=558:u=(k-558)/42;ox=lerp(-36,118,u);oy=lerp(300,258,ss(0,.8,u));op=.62*ss(.35,1,u)
    if k<300:
        face(f,op,eye,0,0,hd,1 if k>7 else 0,cheek=14<k,t=t)
        # раскрытый рот принимает край донера: еда за верхней губой и зубами
        g=f.copy();doner(g,ox,oy,-.03,bite,t)
        if k<13:
            fr=BG.copy();face(fr,op,eye,0,0,hd,1 if k>7 else 0,t=t);h2=mask(np.array([[96,170],[300,170],[300,250+hd],[172,251+hd],[140,249+hd],[108,246+hd]]),False)&(fr!=BG).any(-1);jw=mask(rot([[104,256],[136,257],[176,262],[230,240],[260,300],[180,330],[100,320]],-op,J)+[0,hd],False)&(fr!=BG).any(-1);ck=(XX>172)&(fr!=BG).any(-1);z=h2|jw|ck;g[z]=fr[z]
            if op>.16:
                for i in range(5):
                    x=115+i*9;y=int(247+hd);g[y:y+8,x:x+8]=(250,246,232);g[y+7,x:x+8]=(190,176,176);g[y:y+8,x+7]=(120,60,70)
        f=g
        if k>=10:
            for i,(a,vv,r,p) in enumerate(CR):
                q=(k-10)/FPS*1.25
                if q<1.1:x,y=128+C(a)*vv*q*1.5,252+S(a)*vv*q*1.5-70*q+330*q*q;disc(f,x,y,1.3+r*2.8,P[p])
            if k<17:
                for i in range(12):
                    a=i/12*2*PI;r0,r1=26+(k-10)*9,40+(k-10)*11
                    for r in np.arange(r0,r1,.7):px(f,126+C(a)*r,250+S(a)*r,(255,250,210),2 if k<14 else 1)
    else:
        v=k-501;face(f,op,eye if not(24<v<30) else 0,1-ss(50,56,v),S(cl((v-44)/16)*PI) if 44<v<60 else 0,hd,happy=.8 if v<40 else 0,t=t)
        if k>=558:
            g=f.copy();doner(g,ox,oy,-.03,False,t);f=g if ox<96 else f
            if ox>=96:
                fr=f;face_m=(fr!=BG).any(-1);z=face_m&((YY<250)&(XX>104)|(XX>172)|mask(rot([[104,256],[136,257],[176,262],[230,240],[260,300],[180,330],[100,320]],-op,J)+[0,hd],False));g[z]=fr[z];f=g
        if v<44:label(f,'СЛЕД СОУСА',40,330,126,237+hd,v/FPS-.25)
    if shk:f=np.roll(f,shk,1)
    return f
# ---------------- разрезы
FOOD=['lav','meat','tom','let','meat','lav','sauce']
def chunk(f,x,y,r,pal,seed,rough=.2,sq=1.,m0=None):
    if r<1.2:return
    if r<3.2:return disc(f,x,y,r,P[pal])
    a=np.arctan2(YY-y,XX-x);m=np.hypot(XX-x,(YY-y)*sq)<r*(1+rough*(np.sin(a*3+seed)*.6+np.sin(a*5+seed*2.3)*.4+.35*np.sin(a*9+seed*5)))
    if m0 is not None:m&=m0
    shade(f,m,P[pal],r*.75,smp(NZ[0],YY-y+seed*31,XX-x+seed*17),.13)
def esoph(t):
    by=-30+t*205;cx=135+7*np.sin(YY/70+1);bw=np.exp(-((YY-by)/40)**2);sq=np.exp(-((YY-by+74)/30)**2)
    w=7+25*bw-6*sq;d=np.abs(XX-cx)-w;f=wall(np.maximum(d,0),YY+400,th=1+.2*sq-.12*bw,glow=.2*sq)
    lum=d<0;f[lum]=ramp(P['cav'],.35-.03*np.abs(d)+.1*np.sin(YY*.5))[lum]
    m=np.hypot(XX-cx,(YY-by)*.76)<w-1.5
    m&=np.abs(YY-by)<44;shade(f,m,P['chy'],18,smp(NZ[0],YY-by+100,XX),.14)
    for i in range(15):a,r=rnd(i)*6.3,rnd(i+9)**.6*21;chunk(f,cx[int(cl(by,0,479)),0]+C(a)*r*.82,by+S(a)*r*1.35,3.4+rnd(i+3)*4.6,FOOD[i%7],i)
    for i in range(18):
        y=by+34+rnd(i)*46;x=cx[int(cl(y,0,479)),0]+(rnd(i+5)-.5)*10
        if y<H:disc(f,x,y+3*S(t*9+i),1+rnd(i)*1.4,P['foil'])
    yy=lambda q:int(cl(q,0,479));ww=lambda q:7+25*math.exp(-((q-by)/40)**2)-6*math.exp(-((q-by+74)/30)**2)
    timer(f,'5–8 СЕКУНД',t-.45)
    ly=cl(by-74,130,330);label(f,'ВОЛНА МЫШЦ',142,96,cx[yy(ly),0]+ww(ly)+45,ly,t-1.0)
    label(f,'ПИЩЕВОД',40,376,cx[yy(300),0]-ww(300)-6,300,t-.55,1.35)
    return f
ST=[(92,-40),(126,-40),(128,40),(136,82),(172,74),(222,98),(244,168),(236,262),(196,326),(128,348),(60,330),(10,322),(-40,320),(-40,290),(20,286),(66,268),(86,226),(84,150),(92,84),(94,30)]
CH=[(rnd(i*7.7),i*.075+.02,6+rnd(i+2)*8.5,FOOD[i%7],rnd(i*3.1+1)) for i in range(20)]
BU=[(rnd(i),rnd(i+50),1+rnd(i+80)*2.6) for i in range(46)]
def stom(t):
    p=np.array(ST,float);c=np.array([160,215]);
    for i in range(len(p)):
        a=math.atan2(p[i][1]-c[1],p[i][0]-c[0]);
        if p[i][1]>70:p[i]+=(c-p[i])*(.055+.075*S(a*2-t*3.4)*min(1,t))
    im=mask(p);dout=edt(~np.pad(im,40,mode='edge'))[40:-40,40:-40].astype('f4');din=edt(im).astype('f4')
    an=np.arctan2(YY-c[1],XX-c[0]);sc=an*150;rug=4.2*np.abs(np.sin(an*17+.4*np.sin(t*3)))
    d=np.where(im,-din,dout)+rug;d=np.where(YY<70,np.where(im,-din,dout),d)
    cw=.5+.5*np.sin(an*2-t*3.4);f=wall(np.maximum(d,0),np.where(YY<74,YY+300,sc+500),th=1.,glow=.14*(cw-.5));cav=d<0
    f[cav]=ramp(P['cav'],.42+.2*np.sin(YY*.13+2*np.sin(XX*.05)+XX*.03)+.05*smp(NZ[1],YY,XX)-np.exp(-np.abs(d)/14)*.25)[cav]
    e=cav&(d>-1.3);f[e]=P['muc'][5]
    sy=202+5*np.sin(XX*.07+t*5)+3*np.sin(XX*.13-t*7)+ (10*np.exp(-((XX-112)/22)**2)*S(t*16)*math.exp(-abs(t-.75)*2.2))
    mixf=ss(1.2,4.2,t);liq=cav&(YY>sy);v=.62-(YY-sy)/330+.1*smp(NZ[1],YY+20*np.sin(t+XX*.03),XX+t*30)+.07*np.sin(XX*.11+YY*.07+t*4)
    a,b=ramp(P['acid'],v),ramp(P['chy'],v+.05);pick=(BAY+.47)<mixf;f[liq]=np.where(pick[...,None],b,a)[liq];top=liq&(YY<sy+2.2);f[top]=P['acid'][5]
    pos=None
    for i,(rx,t0,r,pl,q) in enumerate(CH):
        v=t-t0
        if v<0:continue
        fall=-20+260*v*v+190*v;hit=205
        if fall<hit:x,y=110+5*S(i*2),fall
        else:
            th=(math.sqrt(190**2+4*260*(hit+20))-190)/520;w=v-th;R0=lerp(4,64,ss(0,1.1,w));A=rx*6.3+w*(1.5+q);x=lerp(112,158,ss(0,.9,w))+C(A)*R0*(.45+q*.65);y=lerp(212,262,ss(0,.8,w))+S(A)*R0*.6*(.5+q*.5)
        er=ss(.9,4.6,v)*(.75+.5*q);rr=r*(1-er*.95);chunk(f,x,y,rr,pl,i*1.7,.2+.16*er,m0=cav)
        if er>.15 and rr>2:
            for j in range(5):aa=j*1.3+i+t*2;disc(f,x+C(aa)*(rr+3+4*S(t*5+j)),y+S(aa)*(rr+3),1.2,P[pl])
        if i==5:pos=(x,y)
    for i,(a,b,r) in enumerate(BU):
        u=(b+t*(.35+a*.5))%1;x=86+a*150+4*S(t*6+i);y=330-u*130
        if 0<=int(x)<W and liq[int(y),int(x)]:
            if r>2:
                m=np.abs(np.hypot(XX-x,YY-y)-r)<.6;f[m]=P['acid'][5]
            else:disc(f,x,y,r,P['acid'],False)
    if .45<t<1.6:
        for i in range(26):
            u=(t-.45-rnd(i)*.6)
            if 0<u<.55:x=112+(rnd(i+3)-.5)*150*u*2;y=205-150*u*(.6+rnd(i))+420*u*u;disc(f,x,y,1.2+rnd(i+6)*1.8,P['acid'])
    if t<1.7:label(f,'КИСЛОТА',150,130,196,232,t-.75,1.0)
    if 1.85<t:label(f,'ФЕРМЕНТЫ РВУТ БЕЛОК',58,392,pos[0],pos[1]+4,t-1.9,2.3)
    timer(f,'ПЕРВЫЕ МИНУТЫ',t-.3)
    return f
def pyl(t):
    x0=138;cyc=(t*1.25)%1;o=S(min(1,cyc/.62)*PI)**1.3 if cyc<.62 else 0;o=max(o,.0)
    cy=228+6*np.sin(XX*.03);base=np.where(XX<x0,84-50*np.exp(-((x0-XX)/70)),62-30*np.exp(-((XX-x0)/34)));base=base*(1-.05*np.sin(XX*.05-t*5))
    ga=np.exp(-((XX-x0)/20)**2);h=base*(1-ga)+(1.5+17*o)*ga;gr=np.gradient(h[0]);a_=np.abs(YY-cy)-h;hs=gf(h[0],26,mode='nearest')[None];w_=np.clip((a_-6)/70,0,1);w_=w_*w_*(3-2*w_);d=a_*(1-w_)+(np.abs(YY-cy)-hs+14)*w_
    fold=np.where(XX<x0-20,3.6*np.abs(np.sin(XX*.16)),np.where(XX>x0+22,5*np.abs(np.sin(XX*.3)),0));d=d+fold
    f=wall(np.maximum(d,0),XX+np.where(YY<cy,0,90),th=1+.42*ga,glow=.22*ga*(1-o));cav=d<0
    f[cav]=ramp(P['cav'],.4+.12*np.sin(XX*.2)-np.exp(d/14)*.2)[cav];front=x0+8+cl(t/1.6)*150
    v=.58+.13*smp(NZ[1],YY,XX-t*60)+.09*np.sin(XX*.1+YY*.12-t*6)-(YY-cy)/500;L=cav&((XX<x0)|(XX<front+8*np.sin(YY*.2+t*9)))
    f[L]=ramp(P['chy'],v)[L];G=L&(XX>205)&((BAY+.47)<np.clip((XX-200)/75*ss(.5,1.6,t),0,.8));f[G]=ramp(P['bile'],v)[G];e=cav&(d>-1.3);f[e]=P['muc'][5]
    du=np.abs(XX-(214+4*np.sin(YY*.06)));m=(du<8)&(YY<176);f[(du<13)&(YY<172)]=P['bile'][0];f[m]=ramp(P['bile'],.75-du/12+.12*np.sin(YY*.35-t*16))[m]
    for i in range(60):
        u=(rnd(i)+t*(.33+.18*rnd(i+4)))%1;x=-14+u*300;ln=(rnd(i+8)-.5)*1.5;xi=int(cl(x,0,W-1));y=cy[0,xi]+ln*max(0,h[0,xi]-5)
        if x>front and x>x0:continue
        chunk(f,x,y,1.4+rnd(i+2)*3*(1 if x<x0 else .6),FOOD[i%7],i)
    for i in range(9):
        u=(t*1.4+rnd(i))%1;disc(f,214+(rnd(i+3)-.5)*20*u,170+u*50,2.2,P['bile'])
    timer(f,'ЧЕРЕЗ 2–4 ЧАСА',t-.12);label(f,'ПРИВРАТНИК',36,362,x0,cy[0,x0]+h[0,x0]+38,t-.35);label(f,'ЖЕЛЧЬ',176-24,92,214,136,t-.95)
    return f
VX=[24,98,172,246]
DOT=[(rnd(i*1.3),i%4,(-1 if i%2 else 1),rnd(i+44),['glu','glu','ami','lip'][i%4 if i%7 else 0]) for i in range(130)]
def villi(t):
    f=np.zeros((H,W,3),np.uint8);f[:]=ramp(P['deep'],.16+(YY/480)*.2+.05*smp(NZ[2],YY,XX+t*20)+.05*np.sin(YY*.1+XX*.04+t*2))
    sw=[5*S(t*2.4+i*1.2) for i in range(4)];tip=[182,166,176,160]
    dv=np.full((H,W),1e3,np.float32);wh=np.zeros((H,W),int);cxs=[]
    for i,x in enumerate(VX):
        b=np.clip((400-YY)/230,0,1);cx=x+sw[i]*b**2;cxs.append(cx);yy=np.maximum(0,tip[i]+27-YY);r=27+np.maximum(0,(YY-370))*.35;q=np.hypot(XX-cx,yy)-r;m=q<dv;dv=np.where(m,q,dv);wh=np.where(m,i,wh)
    ins=dv<0;cx=np.choose(wh,cxs);lx=XX-cx;dep=-dv
    f[ins]=ramp(P['long'],.42+.1*smp(NZ[1],YY,lx+300+wh*70)-np.abs(lx)/90)[ins]
    ep=ins&(dep<9);s=np.where(np.array(tip)[wh]+27>YY,np.arctan2(YY-(np.array(tip)[wh]+27),lx)*24,YY);f[ep]=ramp(P['muc'],.88-dep/14+.17*np.sin(s*1.05))[ep];nu=ins&(np.abs(dep-6)<1.6)&(np.mod(s,6)<3);f[nu]=P['ami'][0]
    f[ins&(np.abs(dep-9.5)<.6)]=INK;br=(dv>=0)&(dv<3.2)&(np.mod(s+0,2.)<1.1);f[br]=P['muc'][5]
    # капиллярная петля и млечный сосуд
    ty=np.array(tip)[wh];ar=np.where(YY<ty+34,np.abs(np.hypot(lx,(YY-ty-34))-12),np.abs(np.abs(lx)-12));m=ins&(ar<3.6)&(YY>ty+18);red=lx<0;v=.8-ar/6+.16*np.sin(YY*.5*np.where(red,1,-1)+t*14);f[m]=np.where(red[...,None],ramp(P['cap'],v),ramp(P['vein'],v))[m];m=ins&(np.abs(lx)<3.6)&(YY>ty+44);f[m]=ramp(P['lac'],.85-np.abs(lx)/7+.08*np.sin(YY*.4+t*8))[m]
    # нижние слои
    y=YY-404+3*np.sin(XX*.07);m=y>0;f[m]=wall(np.maximum(y,0)+12,XX+200)[m];m=np.abs(y-3)<7;f[m]=ramp(P['cap'],.85-np.abs(y-3)/10+.12*np.sin(XX*.35-t*14))[m];f[np.abs(np.abs(y-3)-7)<.6]=INK
    # пищевые частицы -> молекулы -> всасывание -> кровь
    for i in range(7):
        r=(11+rnd(i)*6)*(1-ss(.2,3.5,t+rnd(i)*.5));chunk(f,24+i*37+6*S(t*2+i),108+20*rnd(i+4)+8*S(t*3+i*2),r,FOOD[i%7],i,.2+.12*cl(t))
    tr=None
    for i,(a,vi,sd,b,pl) in enumerate(DOT):
        t0=.1+a*2.75;u=t-t0
        if u<0:continue
        sx,sy=24+(i*53%226),100+b*44;y1=tip[vi]+28+b*120;c1=float(cxs[vi][int(y1),0]);ex=c1+sd*28
        if u<.62:q=ss(0,.62,u);x=lerp(sx,ex+sd*6*(1-q),q)+4*S(u*12+i)*(1-q);y=lerp(sy,y1,q**1.3)
        elif u<.88:q=(u-.62)/.26;x,y=lerp(ex,c1+sd*12,q),y1+4*q
        else:
            y=y1+4+(u-.88)*190;x=float(cxs[vi][int(cl(y,0,479)),0])+sd*12
            if y>406:x=x+(y-406)*1.0;y=406
        if x<W+4:disc(f,x,y,3 if u<.62 else 2.4,P[pl])
        if i==12 and u>.0:tr=(x,y)
    timer(f,'ЕЩЁ 3–5 ЧАСОВ',t-.12)
    label(f,'ВОРСИНКА',38,352,float(cxs[1][300,0])-20,300,t-.4,1.35)
    label(f,'ПИТАНИЕ В КРОВЬ',74,372,float(cxs[2][330,0])-12,330,t-1.85)
    return f
def cell(t):
    f=np.zeros((H,W,3),np.uint8);en=ss(.35,1.9,t)
    # мышечные волокна
    for i,(yc,r) in enumerate(((286,34),(352,32),(416,32),(476,30))):
        yy=(YY-yc-3*np.sin(XX*.03+i+t*2))/r;m=np.abs(yy)<1;lit=ss(.25+i*.22,.9+i*.25,t);X=XX+i*13;st=np.mod(X,15);b=np.where(st<5,-.2,np.where(np.abs(st-10)<1,.12,.04));v=.66-.42*yy**2-.12*yy+b+.05*np.sin(YY*1.4)+.26*lit*(.6+.4*np.sin(XX*.05-t*11))
        f[m]=ramp(P['circ'],v)[m];f[np.abs(np.abs(yy)-.98)<.035]=INK
        for j in range(5):
            x=20+j*58+i*17;y=yc+(rnd(i*5+j)-.5)*20;m=(np.hypot((XX-x)/11,(YY-y)/5.5)<1);shade(f,m,P['lip'] if lit>.5 else P['fat'],5,np.sin(XX*1.6),.2,lift=.1*lit)
    m=(YY>236)&(f.sum(-1)==0);f[m]=ramp(P['deep'],.35+.08*smp(NZ[1],YY,XX))[m]
    # сосуд
    y=YY+3*np.sin(XX*.035+t*2);m=y<=246;q=np.abs(y-150);f[m]=ramp(P['plasma'],.62-(q/90)**2*.45+.05*np.sin(XX*.08-t*20+YY*.1))[m]
    for s in(-1,1):
        w=(y-150)*s;k=(w>78)&(w<96);f[k]=ramp(P['muc'],.85-np.abs(w-85)/14+.1*np.sin(XX*.21))[k];nu=np.hypot((np.mod(XX+s*20,54)-27)/10,(w-87)/4)<1;f[nu]=ramp(P['ami'],.45-(w-87)/14)[nu];k=(np.abs(w-78)<.7)|(np.abs(w-96)<.7);f[k]=INK
    m=y<54;f[m]=ramp(P['long'],.35+.25*np.sin(YY*.9+np.sin(XX*.05))+.05*smp(NZ[0],YY,XX))[m]
    for i in range(24):
        sp=150+rnd(i)*70;x=(rnd(i*3)*330+t*sp)%330-30;yy=90+rnd(i+8)*118+4*S(t*4+i);a=.35+.65*abs(S(t*2.6+i*1.7));r=13;g=np.hypot((XX-x),(YY-yy)/a)/r;m=g<1
        v=np.where(g<.5,.42+g*.5,.95-(g-.62)**2*4)-(YY-yy)/60;f[m]=ramp(P['rbc'],v)[m];f[(g<1)&(g>.93)]=P['rbc'][0]
    pt=None
    for i in range(40):
        t0=rnd(i)*1.5-.25;u=t-t0;x=20+rnd(i*7)*230
        if u<0:continue
        if u<.45:xx,yy=x-(.45-u)*180,130+rnd(i+2)*80
        else:q=ss(.45,1.05,u);y0=130+rnd(i+2)*80;yy=lerp(y0,286+int(rnd(i+5)*3)*66,q);xx=x+3*S(u*14)
        if u<1.1:disc(f,xx,yy,3.4,P['glu'])
        elif u<1.4:
            r=(u-1.1)*46;m=np.abs(np.hypot(XX-xx,YY-yy)-r)<1.1;f[m]=P['lip'][5]
    x=lerp(120,176,(t*.45)%1);label(f,'ГЛЮКОЗА',40,112,150,196,t-.2,.95);disc(f,150,196,4,P['glu']) if t<1.2 else 0
    label(f,'ЭНЕРГИЯ КЛЕТКАМ',60,382-6,152,300,t-1.05)
    timer(f,'ЕЩЁ 3–5 ЧАСОВ',2)
    return f
# ---------------- монтаж
def zoom(f,z,cx,cy):
    x=np.clip((np.arange(W)+.5-W/2)/z+cx,0,W-1).astype(int);y=np.clip((np.arange(H)+.5-H/2)/z+cy,0,H-1).astype(int);return f[y][:,x]
def iris(a,b,r,cx=135,cy=240,ring=TEAL):
    d=np.hypot(XX-cx,YY-cy)+3*np.sin(np.arctan2(YY-cy,XX-cx)*9);o=np.where((d<r)[...,None],b,a);o[np.abs(d-r)<2]=ring;o[np.abs(d-r-4)<1]=INK;return o
def dis(a,b,u):return np.where(((BAY+.47)<u)[...,None],b,a)
CUT=[48,135,270,330,438,501]
def frame(k):
    t=k/FPS
    if k<36:return street(k)
    if k<58:
        z=1+3.2*((k-36)/22)**2;u=ss(0,1,(k-36)/18);a=zoom(street(k),z,lerp(135,205,u),lerp(240,285,u))
        return a if k<44 else iris(a,esoph((k-44)/FPS),(k-44)/14*285)
    if k<135:
        f=esoph((k-44)/FPS)
        return f if k<128 else np.roll(np.vstack([f,stom(0.)]),-int(ss(128,135,k)*480),0)[:H]
    if k<270:
        f=stom((k-135)/FPS)
        if k>=262:u=(k-262)/8;return dis(zoom(f,1+1.3*u*u,lerp(135,70,u),lerp(240,290,u)),pyl(0),u)
        return f
    if k<330:
        f=pyl((k-270)/FPS)
        return f if k<323 else np.roll(np.hstack([f,villi(0.)]),-int(ss(323,330,k)*270),1)[:,:W]
    if k<438:
        f=villi((k-330)/FPS)
        if k>=430:u=(k-430)/8;return dis(zoom(f,1+1.6*u*u,lerp(135,184,u),lerp(240,380,u)),cell(0),u)
        return f
    if k<501:
        f=cell((k-438)/FPS)
        return f if k<489 else iris(f,street(501),(k-489)/12*290,135,240,np.array([255,220,110],np.uint8))
    f=street(k)
    if k<582:timer(f,'ПОЗЖЕ',(k-501)/FPS)
    return f
def job(k):return frame(k).tobytes()
def main():
    from multiprocessing import Pool
    import sound;sound.build('doner_chip.wav')
    ff=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','doner_chip.wav','-vf','scale=1080:1920:flags=neighbor','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-t','20','-movflags','+faststart','doner_reels.mp4'],stdin=sp.PIPE)
    with Pool() as p:
        for b in p.imap(job,range(N),chunksize=6):ff.stdin.write(b)
    ff.stdin.close();ff.wait()
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='sheet':
        from multiprocessing import Pool
        ks=list(map(int,sys.argv[3:]))
        with Pool() as p:fs=[np.frombuffer(b,np.uint8).reshape(H,W,3) for b in p.map(job,ks,chunksize=1)]
        c=min(7,len(ks));o=np.zeros((((len(ks)-1)//c+1)*H,c*W,3),np.uint8)
        for i,a in enumerate(fs):o[i//c*H:i//c*H+H,i%c*W:i%c*W+W]=a
        Image.fromarray(o).save(sys.argv[2])
    else:main()
