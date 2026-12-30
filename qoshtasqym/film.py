#!/usr/bin/env python3
"""«Қоштасқым келмейді» — гравюрный коллаж. film.py <выход> [часть/всего | секунды]"""
import sys,os,json,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);P_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,T0,DUR=1440,1080,30,10.5,24.6
L=json.load(open(P_+'/lyrics_timing.json'))
cl=lambda x:min(max(x,0.),1.);ss=lambda x:cl(x)**2*(3-2*cl(x));out=lambda x:1-(1-cl(x))**3;io=lambda x:.5-.5*math.cos(math.pi*cl(x))
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)])
CR,INK,YE='a3001f','121114','ffdf1c'
def prem(i):i=i.astype(np.float32);i[...,:3]*=i[...,3:]/255;i[...,3]/=255;return i
def pad(i,p):return cv2.copyMakeBorder(i,p,p,p,p,cv2.BORDER_CONSTANT)
def blur(i,s):return cv2.GaussianBlur(pad(i,int(s*3)),(0,0),s) if s>.4 else i
_c={}
def S(n,s=1.,b=0):
    k=(n,round(s,3),b)
    if k not in _c:
        i=prem(cv2.imread(f'{P_}/sprites/{n}.webp',-1));_c[k]=blur(cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s!=1 else i,b)
    return _c[k]
def put(im,sp,x,y,s=1.,rot=0.,a=1.,sx=1.):
    if a<=.004 or s<=.01:return
    h,w=sp.shape[:2];c,n=math.cos(rot)*s,math.sin(rot)*s;M=np.float32([[c*sx,-n,0],[n*sx,c,0]]);M[:,2]=[x-M[0,0]*w/2-M[0,1]*h/2,y-M[1,0]*w/2-M[1,1]*h/2]
    P=M@np.float32([[0,w,0,w],[0,0,h,h],[1,1,1,1]]);x0,y0=np.maximum(np.floor(P.min(1)).astype(int)-1,0);x1=min(int(P[0].max())+2,W);y1=min(int(P[1].max())+2,H)
    if x1<=x0 or y1<=y0:return
    M[:,2]-=(x0,y0);q=cv2.warpAffine(sp,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR);r=im[y0:y1,x0:x1];r*=1-q[...,3:]*a;r+=q[...,:3]*a
YY,XX=np.mgrid[0:H,0:W].astype(np.float32);R2=((XX-W/2)/(W*.62))**2+((YY-H/2)/(H*.62))**2
def noise(w,h,s,seed):
    n=0
    for k in range(5):
        r=np.random.default_rng(seed+k).normal(size=(max(int(h/s*2**k),2)+3,max(int(w/s*2**k),2)+3)).astype(np.float32);n=n+cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)*.55**k
    return (n-n.min())/(n.max()-n.min())
# ---- камера: мир -> экран
class Cam:
    def __init__(s,x=720,y=540,z=1.):s.x,s.y,s.z=x,y,z
    def __call__(s,x,y,p=1.):q=1+(s.z-1)*p;return W/2+(x-s.x*p-W/2*(1-p))*q,H/2+(y-s.y*p-H/2*(1-p))*q,q
def pc(im,c,sp,x,y,s=1.,rot=0.,a=1.,p=1.,sx=1.):X,Y,q=c(x,y,p);put(im,sp,X,Y,s*q,rot,a,sx)
# ---- текст
F=lambda s:ImageFont.truetype(P_+'/fonts/Montserrat.ttf',s,layout_engine=ImageFont.Layout.BASIC)
def glyph(sz,ch,col,mode):
    f=F(sz);g=34;w=int(f.getlength(ch))+2*g;h=int(sz*1.5)+2*g;o=(g,int(sz*1.05)+g);k=max(3,sz//40)
    def m(sw=0):i=Image.new('L',(w,h));ImageDraw.Draw(i).text(o,ch,font=f,fill=255,anchor='ls',stroke_width=sw,stroke_fill=255);return np.asarray(i,np.float32)/255
    a=m()
    if mode=='line':a=np.clip(m(k)-cv2.erode(a,np.ones((2,2))),0,1)
    r=np.dstack([a[...,None]*hx(col),a])
    if mode=='edge':e=cv2.GaussianBlur(m(max(5,sz//22)),(0,0),1.2);u=np.dstack([e[...,None]*np.float32([252]*3),e]);r=r+u*(1-a[...,None])
    if mode=='glow':e=np.clip(cv2.GaussianBlur(a,(0,0),13)*.75+cv2.GaussianBlur(a,(0,0),5)*.3,0,1);d=cv2.GaussianBlur(np.roll(a,(5,4),(0,1)),(0,0),4)*.6;d=np.maximum(d,0);u=np.dstack([e[...,None]*hx(col)*.8,np.maximum(e,d)]);r=r+u*(1-a[...,None])
    return r.astype(np.float32),o
class Word:
    def __init__(s,x,y,sz,li,wi,col,mode='edge',rot=0.,al='l',txt=None,t=None,step=.05,mw=None):
        w=L[li]['words'][wi] if li is not None else None;s.tx=(txt or w['w']).upper()
        if mw:sz=min(sz,int(100*mw/F(100).getlength(s.tx)))
        f=F(sz);W_=f.getlength(s.tx);x0={'l':x,'c':x-W_/2,'r':x-W_}[al];c,n=math.cos(rot),math.sin(rot);s.g=[];s.sz=sz;s.rot=rot
        for i,ch in enumerate(s.tx):
            if ch==' ':continue
            sp,o=glyph(sz,ch,col,mode);dx=x0+f.getlength(s.tx[:i])-x-o[0]+sp.shape[1]/2;dy=sp.shape[0]/2-o[1]+sz*.36
            ti=(w['c'][i]-T0-.08) if w else t+i*step;s.g.append((sp,x+dx*c-dy*n,y+dx*n+dy*c,ti))
    def draw(s,im,cam,t,a=1.,p=1.,dy=0):
        for sp,x,y,ti in s.g:
            u=(t-ti)/.30
            if u>0:
                e=out(u);X,Y,q=cam(x+(1-e)*s.sz*.35,y+(1-e)*s.sz*.18+dy,p);put(im,sp,X,Y,q*(.86+.14*e),s.rot+(1-e)*.10,a*min(1,u*1.6),1+.5*(1-e))
# ---- фоны
PAPER=np.dstack([(.965-.05*np.clip(R2,0,1.5)+.018*(noise(W,H,500,3)-.5))]*3)*np.float32([246,249,252])
def ridge(seed,y,amp,sh):
    n=noise(1900,8,420,seed)[4];im=np.zeros((700,1900,4),np.float32);yy=np.arange(700)[:,None];top=y+amp*(1-n)[None];m=np.clip(yy-top,0,1);d=np.clip((yy-top)/330,0,1);tx=noise(1900,700,60,seed+9);a=m*(1-d)*sh*(.55+.8*tx);im[...,:3]=a[...,None]*np.float32([150,146,146]);im[...,3]=a;return im
RG=[ridge(1,40,240,.38),ridge(7,120,260,.55)]
EMB=np.zeros((H,W,3),np.float32);_g=np.clip(YY/H,0,1);_n=noise(W,H,420,40)
for k,(a,b,c) in enumerate(((10,16,40),(14,60,190),(30,140,246))):EMB[...,k]=a+(b-a)*np.exp(-((_g-.80)/.17)**2)*(.5+.8*_n)+(c-b)*.0
EMB[...,2]+=28*_n;EMB[...,1]+=9*_n
SKY=np.dstack([(.60+.30*noise(W+300,H+200,700,60)+.10*np.linspace(0,1,H+200)[:,None])]*3)*np.float32([248,250,252])
PET=[S('petal',.32,b) for b in(0,2,6)]
def petals(im,cam,t,n,seed,a=1.,sz=1.):
    r=np.random.default_rng(seed)
    for i in range(n):
        d=r.uniform(.5,1.9);x=(r.uniform(-100,1540)+t*r.uniform(-60,-15)*d)%1640-100;y=(r.uniform(0,1300)+t*r.uniform(50,110)*d)%1300-110;w=r.uniform(.8,2.2)
        put(im,PET[0 if d<1.2 else 1 if d<1.6 else 2],x+26*math.sin(t*w+i),y,.42*d*sz,t*w*.7+i,a,.35+.65*abs(math.cos(t*w*1.3+i)))
def daisy(im,cam,x,y,s,t,ti,k=0,b=0,p=1.,leaf=1):
    u=(t-ti)/.75
    if u<=0:return
    e=1+2.0*(cl(u)-1)**3+1.0*(cl(u)-1)**2;w=.05*math.sin(t*1.7+x)
    if leaf:
        for q in(-.5,2.4):X=x+math.cos(q+w+k)*150*s;Y=y+math.sin(q+w+k)*150*s;pc(im,cam,S('leaf',.8,b),X,Y,s*e,q+w+k,1,p)
    pc(im,cam,S(f'daisy{k%3}',1,b),x,y,s*max(e,0),(1-cl(u))*-1.4+w+x,1,p)
EMS=np.random.default_rng(3).uniform(size=(90,6))
def embers(im,t):
    for q in EMS:
        y=H+20-((t*(60+150*q[2])+q[1]*1200)%1200);x=q[0]*W+30*math.sin(t*(1+2*q[3])+q[4]*6);r=1.2+3.2*q[5]**2;f=.5+.5*math.sin(t*7+q[3]*20)
        x0,y0=int(x)-12,int(y)-12
        if 0<=x0<W-25 and 0<=y0<H-25:g=np.exp(-((XX[:25,:25]-12)**2+(YY[:25,:25]-12)**2)/(2*r*r));im[y0:y0+25,x0:x0+25]+=g[...,None]*np.float32([40,130,255])*f
FN=noise(720,1600,150,80)
def flames(im,t,h=360,a=1.):
    w2,h2=W//4,h//4;y,x=np.mgrid[0:h2,0:w2].astype(np.float32);o=t*230
    def smp(X,Y):return cv2.remap(FN,(X%719).astype(np.float32),(Y%1599).astype(np.float32),cv2.INTER_LINEAR)
    n=smp(x*1.7+24*smp(x+90,y*.9+o*.5),y*1.15+o);v=np.clip((y/h2)*1.25+(n-.5)*1.7-.62,0,1);v=cv2.resize(v,(W,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
    im[H-h:]+=np.dstack([v**3*110,v**1.7*205,np.clip(v*1.9,0,1)*255])*a*.9
# ---- видео-планы
def vid(n):
    if n not in _c:
        c=cv2.VideoCapture(f'{P_}/video/{n}.mp4');f=[]
        while True:
            ok,i=c.read()
            if not ok:break
            f.append(i)
        _c[n]=f
    return _c[n]
def footage(n,f,warm=.78):
    V=vid(n);f=min(max(f,0),len(V)-1.01);i=int(f);u=f-i;a=V[i].astype(np.float32)*(1-u)+V[i+1].astype(np.float32)*u;a*=min(1.,60/float(a.mean()));g=(a@np.float32([.15,.5,.35]))/255
    g=np.clip((g-.02)*1.35,0,1)**.78;s=np.float32([[6,8,16],[10,26,84],[24,92,214],[84,170,250],[205,238,255]]);q=np.linspace(0,1,256);lut=np.dstack([np.interp(q,np.linspace(0,1,5),s[:,k]) for k in range(3)])[0].astype(np.float32)
    d=lut[(g*255).astype(np.uint8)];return d*warm+np.clip(a*1.35,0,255)*(1-warm)
def anim(n,fr,s=1.):
    k=len(glob.glob(f'{P_}/sprites/{n}[0-9][0-9].webp'));i=int(fr)%(2*k-2);i=i if i<k else 2*k-2-i;return S(f'{n}{i:02d}',s)
# ---- сцены
T={}
def words():
    if T:return
    T['A']=[Word(720,835,190,0,0,CR,rot=-.03,al='c',mw=1220),Word(720,975,150,0,1,INK,rot=-.03,al='c',mw=900)]
    T['A2']=[Word(720,150+i*150,190,None,0,CR,'line',rot=-.035,al='c',mw=1330,txt='қоштасқым',t=3.7+.18*i,step=.02) for i in range(2)]
    T['B']=[Word(1345,400,130,1,0,'ffffff','glow',rot=.045,al='r',mw=600),Word(1345,560,190,1,1,YE,'glow',rot=.045,al='r',mw=640)]
    T['C']=[Word(70,765,150,2,0,'ffffff','glow',rot=-.03),Word(70,935,190,2,1,YE,'glow',rot=-.03,mw=860),Word(975,908,150,2,2,'ffffff','glow',rot=-.03,mw=330)]
    T['D']=[Word(60,190,220,3,0,CR,rot=-.03,mw=790),Word(60,385,185,3,1,INK,rot=-.03),Word(60,985,150,3,2,INK,rot=-.03),Word(400,975,150,3,3,INK,rot=-.03)]
    a=L[3]['words'][2]['c'][0]-T0
    T['D2']=[Word(60,560+i*130,150,None,0,CR,'line',rot=-.03,txt='әлі де',t=a+.25*(2-i)+.2,step=.03) for i in range(3)]
    T['E']=[Word(720,165,200,None,0,CR,rot=-.03,al='c',mw=1160,txt='қоштасқым',t=18.7,step=.055),Word(720,335,165,None,0,INK,rot=-.03,al='c',mw=960,txt='келмейді',t=19.4,step=.055)]
def sA(t):
    im=PAPER.copy().astype(np.float32);z=1+.62*(1-io(t/2.1))+.012*t;c=Cam(720,540-190*(1-io(t/2.1)),z)
    pc(im,c,RG[0],720,640,1,0,.8,.3);pc(im,c,RG[1],700,760,1,0,.9,.5)
    for w in T['A2']:w.draw(im,c,t,.55,.8)
    D=[(330,560,.62,1.5,0),(1150,560,.66,1.8,1),(560,150,.42,2.2,2),(960,170,.40,2.5,0),(1250,330,.36,2.9,1),(215,330,.34,3.0,2)]
    for x,y,s,ti,k in D[:2]+D[4:]:daisy(im,c,x,y,s,t,ti,k)
    e=anim('ear',t*6,1);pc(im,c,e,742,1080-e.shape[0]/2+70)
    for x,y,s,ti,k in D[2:4]:daisy(im,c,x,y,s*.8,t,ti,k,0,1,1)
    daisy(im,c,60,1010,.95,t,.2,1,7,1.5);daisy(im,c,1400,1000,1.05,t,.5,2,8,1.55);petals(im,c,t,14,2)
    for w in T['A']:w.draw(im,c,t)
    return im
def sB(t):
    q=t-5.1;im=EMB.copy();f=footage('gold',33+q/4.9*20);k=1.03+.012*q;f=cv2.warpAffine(f,np.float32([[k,0,-210-14*q],[0,k,-20-4*q]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    m=np.clip((1120-XX)/430,0,1)[...,None];im=im*(1-m)+f*m+im*m*.25;im*=(1-.38*np.clip(R2-.25,0,1))[...,None];flames(im,t,330);embers(im,t);c=Cam(720,540,1+.012*q)
    for w in T['B']:w.draw(im,c,t)
    return im
def sC(t):
    q=t-9.2;f=footage('pillow',2+q*10.5,.86);k=1.0+.014*q;f=cv2.warpAffine(f,np.float32([[k,0,-110-10*q],[0,k,-30]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    d=np.clip((YY-560)/420,0,1)[...,None];im=f*(1-.62*d)*(1-.30*np.clip(R2-.3,0,1))[...,None];embers(im,t);c=Cam(720,540,1+.012*q)
    for w in T['C']:w.draw(im,c,t)
    return im
LAD=None
def ladder(h=1500,w=150):
    im=np.zeros((h,w*2,4),np.float32);a=np.zeros((h,w*2),np.uint8)
    for x in(30,w*2-30):cv2.line(a,(int(w+(x-w)*.62),0),(x,h),255,13,cv2.LINE_AA)
    for i in range(19):
        y=30+int(i*i*1.1+i*58);u=y/h;x=(w-30)*(.62+.38*u);cv2.line(a,(int(w-x),y),(int(w+x),y),255,9,cv2.LINE_AA)
    a=a.astype(np.float32)/255;g=70+90*np.roll(a,-4,1);im[...,:3]=(g*a)[...,None];im[...,3]=a;return im
def sD(t):
    global LAD
    q=t-13.1;x=int(60+q*14);im=SKY[40:40+H,x:x+W].copy();c=Cam(720,540-30*(1-io(q/3)),1.05-.02*q+.02)
    if LAD is None:LAD=ladder()
    pc(im,c,S('cloud2',1),250+q*10,330,1.0,0,.55,.4);pc(im,c,S('cloud3',1),1250-q*8,190,.9,0,.6,.4)
    s=anim('sit',t*7,1);pc(im,c,LAD,760,1120,1,.30);pc(im,c,S('cloud0',1.45),1130,1010,1);pc(im,c,s,1010-12,455+6*math.sin(t*1.4),.96)
    pc(im,c,S('cloud1',1.3),1150,955+6*math.sin(t*1.4),1,0,1,1.05);pc(im,c,S('cloud2',1.1),760,1090,1,0,1,1.1)
    for a,b,z,ti,k in((1330,800,.42,14.2,0),(960,880,.36,14.6,1),(1130,905,.46,15.0,2)):daisy(im,c,a,b,z,t,ti,k,0,1.05)
    petals(im,c,t,16,5)
    for w in T['D2']:w.draw(im,c,t,.8)
    for w in T['D']:w.draw(im,c,t)
    pc(im,c,S('cloud3',1,9),-40-q*22,1040,1.0,0,.0,1.5);return im
def sE(t):
    q=t-17.7;im=PAPER.copy().astype(np.float32);c=Cam(720,540,1.22-.20*io(q/3.2)-.004*q);pc(im,c,RG[0],720,600,1,0,.8,.3);pc(im,c,RG[1],700,740,1,0,.9,.5)
    pc(im,c,S('cloud0',1.3),330,830,1.1,0,.95,.8);pc(im,c,S('cloud1',1.3),1130,830,1.1,0,.95,.8)
    e=S('front00',.68);pc(im,c,e,930,1080-e.shape[0]/2+190+5*math.sin(t*1.3),1,.012*math.sin(t*.9))
    for i,(x,y,s) in enumerate(((540,520,.30),(615,455,.34),(710,430,.38),(805,455,.34),(880,520,.30))):daisy(im,c,x,y,s,t,17.6+.12*i,i,0,1,i in(0,4))
    R=[(300,900,.78,18.2,0),(1190,880,.80,18.4,1),(500,1040,.55,18.7,2),(960,1050,.55,18.9,0),(735,1085,.50,19.1,1),(150,720,.50,19.4,2),(1330,690,.52,19.5,0),(420,740,.42,19.8,1),(1110,700,.40,20.0,2),(60,930,.62,20.1,1),(1410,960,.66,20.2,2)]
    for x,y,s,ti,k in R:daisy(im,c,x,y,s,t,ti,k)
    daisy(im,c,20,1080,1.1,t,18.0,1,8,1.5);daisy(im,c,1430,1090,1.15,t,18.1,2,8,1.5);petals(im,c,t,26,11)
    for w in T['E']:w.draw(im,c,t)
    return im
CUT=[5.15,9.35,13.25,17.85]
def vpan(a,b,u,kb=0):
    """камера уходит вверх: b приезжает сверху"""
    o=int(io(u)*H);r=np.empty_like(a);r[o:]=a[:H-o];r[:o]=b[H-o:]
    m=np.clip(1-np.abs(YY-o)/170,0,1)[...,None];s=cv2.GaussianBlur(r,(0,0),38);r=r*(1-m*m)+s*m*m;v=int(math.sin(math.pi*cl(u))*58);return cv2.blur(r,(1,v)) if v>2 else r
def scene(t):
    a,b,c,d=CUT
    if t<a:im=sA(t)
    elif t<a+.6:                                    # лепесток закрывает кадр
        u=(t-a)/.6;x=W+500-u*(W+1500);im=np.where((XX>x+260)[...,None],sB(t),sA(t));p=S('petal',4.2,34);put(im,p,x+260,540,1.25,1.45+.25*u,1,1);put(im,p,x+90,540,1.25,1.75+.2*u,1,1);put(im,p,x+430,560,1.25,1.3+.2*u,1,1)
    elif t<b:im=sB(t)
    elif t<b+.7:im=vpan(sB(t),sC(t),(t-b)/.7)
    elif t<c:im=sC(t)
    elif t<c+.7:im=vpan(sC(t),sD(t),(t-c)/.7)
    elif t<d-.35:im=sD(t)
    elif t<d+.5:                                    # облака накрывают кадр
        u=(t-d+.35)/.85;im=sD(t) if t<d else sE(t);g=math.sin(math.pi*cl(u))
        for x,y,k in((250,900,0),(800,820,1),(1300,920,2),(500,420,3),(1080,360,0)):put(im,S(f'cloud{k}',1,3),x,y+(1-u)*900-450*u,2.0,0,1)
        w=ss(1-abs(t-d)/.28);im=im*(1-w)+250*w
    else:im=sE(t)
    return im
MASK=np.zeros((H,W),np.uint8);b_=16;r_=26
cv2.rectangle(MASK,(b_+r_,b_),(W-b_-r_,H-b_),255,-1);cv2.rectangle(MASK,(b_,b_+r_),(W-b_,H-b_-r_),255,-1)
for x in(b_+r_,W-b_-r_):
    for y in(b_+r_,H-b_-r_):cv2.circle(MASK,(x,y),r_,255,-1,cv2.LINE_AA)
MASK=(MASK.astype(np.float32)/255)[...,None]
def frame(n):
    words();t=n/FPS;im=scene(t);im=im+np.random.default_rng(n).normal(0,2.2,(H,W,1)).astype(np.float32);return (im*ss((t+.1)/.3)*ss((DUR-.05-t)/1.0)*MASK).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    o,a=sys.argv[1:3];os.makedirs(o,exist_ok=True);N=int(DUR*FPS)
    if '/' in a:p,q=map(int,a.split('/'));J=range(p*N//q,(p+1)*N//q)
    else:J=[int(float(x)*FPS+.5) for x in a.split(',')]
    for n in J:cv2.imwrite(f'{o}/{n:04d}.png',frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
