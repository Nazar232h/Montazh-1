# python3 film.py <frames_dir> <parts_dir> <out_dir> [номера кадров...]
import cv2,numpy as np,sys,os
from multiprocessing import Pool
cv2.setNumThreads(1)
F,G,O=sys.argv[1:4];os.makedirs(O,exist_ok=True)
N=715;Y0=560;H2=620;K=2;GY=1112;S=.232
R=lambda i:cv2.imread(f'{F}/{i:04d}.png').astype(np.float32)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
lin=lambda x,xs,ys:float(np.interp(x,xs,ys))
def plate():
    late=np.median(np.stack([R(i) for i in range(630,672,6)]),0);early=np.median(np.stack([R(i) for i in range(5,300,30)]),0)
    p=late.copy();m=np.zeros((1280,720),np.float32);m[60:180,125:270]=1;m=cv2.GaussianBlur(m,(0,0),6)[...,None];p=p*(1-m)+early*m
    fm=np.zeros((1280,720),np.uint8);fm[1104:1130,366:720]=255
    d=cv2.GaussianBlur(late,(0,0),30)-late;fm=((fm>0)&(d.sum(2)>14)).astype(np.uint8)*255;fm=cv2.dilate(fm,np.ones((7,7),np.uint8))
    return cv2.inpaint(np.clip(p,0,255).astype(np.uint8),fm,5,cv2.INPAINT_TELEA).astype(np.float32),late
PL,LATE=plate();TH=17
def matte(i,x0,x1,flip=False):
    """вырезает мужчину: разница с чистым фоном"""
    f=R(i);d=np.abs(cv2.GaussianBlur(f,(0,0),.7)-PL).max(2);d[:,:x0]=0;d[:,x1:]=0;d[:690]=0;d[1121:]=0
    b=(d>TH).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(b);k=1+s[1:,4].argmax();b=(l==k).astype(np.uint8)
    b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);b[:]=0;cv2.drawContours(b,c,-1,1,-1)
    a=np.clip(cv2.GaussianBlur(b.astype(np.float32),(0,0),.8)*2.6-1.6,0,1);a[1106:]*=~((f[1106:,:,2]>195)&(f[1106:,:,1]>120))
    return f,a
def rgba(f,a):return np.dstack([f*a[...,None],a*255])
def split(i,x0,x1,extra=None):
    f,a=matte(i,x0,x1);a=a if extra is None else np.maximum(a,extra);yy=np.arange(1280)[:,None]
    g=cv2.GaussianBlur(f,(0,0),1.2);leg=((g[...,2]>g[...,1]+7)&(yy>1000))|(yy>1019);leg=leg.astype(np.float32)
    leg=cv2.GaussianBlur(cv2.morphologyEx(leg,cv2.MORPH_OPEN,np.ones((3,3))),(0,0),.6)
    xs=np.nonzero(a[930:990].max(0)>.5)[0];return rgba(f,a*(1-leg)),rgba(f,a*(yy>990)),(xs[0]+xs[-1])/2
def poly(p):m=np.zeros((1280,720),np.float32);cv2.fillPoly(m,[np.int32(p)],1);return cv2.GaussianBlur(m,(0,0),.7)
hy=lambda p,ox:[(ox+x/1.6,690+y/1.6) for x,y in p]
W=split(121,410,720)
hm=np.ones((1280,720,1),np.float32)*0;hm[:803]=1      # голова выше шарфа
WALK={}
T0=cv2.cvtColor(R(121)[700:800,430:570].astype(np.uint8),6);xs121=W[2]
for i in range(1,68):   # трекинг шага из оригинала
    g=cv2.cvtColor(R(i)[690:815].astype(np.uint8),6);_,_,_,q=cv2.minMaxLoc(cv2.matchTemplate(g,T0,5));WALK[i]=(xs121+q[0]-430,q[1]-10)
def legs(i):
    x=int(WALK[i][0]);f,a=R(i),None
    d=np.abs(cv2.GaussianBlur(f,(0,0),.7)-PL).max(2);b=np.zeros((1280,720),np.uint8);b[1000:1120,max(0,x-58):x+95]=d[1000:1120,max(0,x-58):x+95]>30
    n,l,s,c=cv2.connectedComponentsWithStats(b);o=np.zeros_like(b)
    for k in range(1,n):
        if s[k,4]>60 and s[k,1]<1012:o|=(l==k).astype(np.uint8)
    o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));return rgba(f,np.clip(cv2.GaussianBlur(o.astype(np.float32),(0,0),.8)*2-1,0,1))
ST=split(242,480,720)
RE=split(302,362,720,np.maximum(poly(hy([(32,349),(47,327),(85,323),(100,308),(165,268),(165,335),(105,360),(60,371),(37,366)],330)),poly(hy([(131,424),(160,383),(193,385),(192,415),(165,441),(138,436)],330))))
HU=split(446,300,720)
fh,ah=matte(446,300,720);sh=poly(hy([(80,240),(155,238),(152,300),(165,350),(150,440),(50,440),(40,330),(60,250)],280))  # чужой платок убрать
_h=cv2.GaussianBlur(R(446),(0,0),1);_b=cv2.dilate(((_h[...,0]>_h[...,2]+12)).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32);HUG=HU[0]*(1-sh[...,None])*(1-cv2.GaussianBlur(_b,(0,0),.7)[...,None])
z=HUG[770:850,418:470];z[(z[...,2]>185)&(z[...,1]<205)&(z[...,2]-z[...,1]>25)]=0
f3=R(330);ARM=rgba(f3,poly(hy([(98,290),(125,282),(150,292),(200,290),(238,262),(290,236),(322,262),(300,300),(262,330),(214,342),(152,338),(142,330),(110,326),(94,310)],220)))
fp=os.listdir(G);PT={}
for k in fp:
    p=cv2.imread(f'{G}/{k}',-1).astype(np.float32);p[...,:3]*=p[...,3:]/255;PT[k[:-4]]=cv2.resize(p,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def put(L,im,M):
    M=np.array(M,np.float64);M[0]*=K;M[1]*=K;M[1,2]-=Y0*K
    w=cv2.warpAffine(im,M,(720*K,H2*K),flags=cv2.INTER_LINEAR);L*=1-w[...,3:]/255;L+=w
def mul(*m):
    r=np.eye(3)
    for a in m:r=r@a
    return r[:2]
tr=lambda x,y:np.array([[1,0,x],[0,1,y],[0,0,1.]])
sc=lambda x,y:np.diag([x,y,1.])
def rot(d,x,y):r=np.radians(d);c,s=np.cos(r),np.sin(r);return tr(x,y)@np.array([[c,-s,0],[s,c,0],[0,0,1]])@tr(-x,-y)
def dadput(L,im,cx,x,y=0,flip=False,op=1,r=None):
    m=[tr(x,y),sc(-1 if flip else 1,1),tr(-cx,0)]
    if r:m.append(rot(*r))
    put(L,im*op if op<1 else im,mul(*m))
def girl(L,x,face,ph=0,st=0,arm=0,hd=0,head='smile',hold=0,lean=0,sq=1,only=None,y=0,farm=None):
    bob=-abs(np.sin(ph))*7*st;base=[tr(x,GY+y),sc(S*face*sq,S),rot(lean,0,0),tr(-350,-1060)]
    P=lambda k,*m,op=1:put(L,PT[k]*op if op<1 else PT[k],mul(*base,*m,sc(2,2)))
    a=np.sin(ph)*24*st
    if only!='arm':
        lf=max(0,np.cos(ph))*16*st;ln=max(0,-np.cos(ph))*16*st
        P('legF',tr(22*(1-st)+4,-lf-6),rot(a,350,840));P('legN',tr(-20*(1-st),-ln),rot(-a,350,840))
        if farm is not None:P('arm',tr(70,bob+8),rot(farm,320,505))
        P('body',tr(0,bob))
        h=[tr(0,bob),rot(hd,350,460),tr(350,460),sc(1.1,1.1),tr(-350,-452)]
        P('braid',tr(0,bob),rot(hd*.4+np.sin(ph*2)*5*st,262,400));P(head,*h)
    if hold<1:P('arm',tr(0,bob),rot(arm,320,505),op=1-hold)
    if hold>0:P('hold',tr(0,bob),op=hold)
XD=268;XH=292;GX=356   # где стоит папа / где обнимаются
VX=118
def dadx(i):
    if i<=62:return WALK[max(1,i)][0]-VX
    return lin(i,[62,250,290],[WALK[62][0]-VX,WALK[62][0]-VX,XH])
XS=WALK[62][0]-VX
def gx(t):return lin(t,[0,2.6,5.85],[0,0,1])
def girlx(i):
    t=i/24
    if i<=62:return dadx(i)+124
    if t<11.6:return lin(t,[62/24,5.85],[XS+124,540])
    if t<13.15:return lin(t,[11.6,13.15],[540,GX])
    if t<24.35:return GX
    return GX+(t-24.35)*205
def phase(i):
    t=i/24
    if t<5.9:return np.pi*(t-.0)
    if t<13.2:return (t-11.6)*np.pi*2.5
    return (t-24.35)*np.pi*2.2
_smooth=[dadx(i) for i in range(1,63)]
KN=84
def dad(L,i,arm=False):
    t=i/24;br=np.sin(t*2.2)*.7
    if arm:
        if t>=12.95:put(L,ARM*float(ss(13.0,13.14,t)),mul(tr(XH-4,KN+31+br*.5),sc(-.8,1),tr(-cx330,0)))
        return
    if i<=62:
        x=dadx(i);dadput(L,legs(max(1,i)),WALK[max(1,i)][0],x);y=WALK[max(1,i)][1]
        dadput(L,W[0],W[2],x,y);return
    kn=ss(10.0,11.0,t);x=dadx(i)
    if kn<.85:dadput(L,ST[1],ST[2],x,0,True)
    if kn>=.85:
        put(L,PT['knee'],mul(tr(x-4,GY),sc(.30*(.5+.5*kn),.30),tr(-330,-1056),sc(2,2)))
    y=KN*kn+br*.6
    re=ss(11.0,11.13,t);hg=ss(13.0,13.14,t);ln=ss(12.5,13.05,t)
    if hg<1:
        if re<1:
            u=ss(62,68,i);bd=ST[0]*(1-hm)          # тело стоя + голова с улыбкой, взгляд вниз на дочку
            if u<1:dadput(L,W[0]*(1-hm),W[2],x,y)
            dadput(L,bd,ST[2],x,y,True,op=u)
            sad=ss(8.6,9.0,t)
            dadput(L,W[0]*hm,W[2],x+1*u,y+1,False,op=1,r=(lin(t,[2.6,3.4,6,8,10],[0,5,1,1,4]),W[2],805))
        if re>0:dadput(L,RE[0],RE[2]-6,x+6*ln,y,True,op=re,r=(-9*ln,RE[2],1005))
    if hg>0:dadput(L,HUG,HU[2],XH,y,True,op=hg)
cx330=None
_f,_a=matte(330,340,720);_x=np.nonzero(_a[960:995].max(0)>.5)[0];cx330=(max(_x[0],398)+_x[-1])/2
NOI=cv2.GaussianBlur(np.random.default_rng(3).random((H2*K//4,720*K//4)).astype(np.float32),(0,0),4);NOI=cv2.resize((NOI-NOI.min())/np.ptp(NOI),(720*K,H2*K))
D0,D1=13.9,17.7;TOP,BOT=790,1125
def born(yy,n):return D0+(D1-D0)*(.88*(BOT-yy)/(BOT-TOP)+.12*n)
def layer(i,fn):
    L=np.zeros((H2*K,720*K,4),np.float32);fn(L);return L
def dadfull(i):
    A=layer(i,lambda L:dad(L,i));B=layer(i,lambda L:dad(L,i,True));return A,B
def particles():
    A,B=dadfull(400);L=A*(1-B[...,3:]/255)+B;r=np.random.default_rng(7);ys,xs=np.nonzero(L[...,3]>200);k=r.choice(len(ys),5200);ys,xs=ys[k],xs[k]
    y=ys/K+Y0;return dict(x=xs/K,y=y,b=born(y,NOI[ys,xs])+r.normal(0,.08,5200),c=L[ys,xs,:3],life=r.uniform(1.7,3.1,5200),s=r.uniform(.5,1.5,5200),p=r.uniform(0,6.28,5200),g=r.random(5200))
P_=particles();STAR=(196,117)
def dust(img,t):
    q=P_;u=(t-q['b'])/q['life'];m=(u>0)&(u<1);
    if not m.any():return img
    u=u[m];x0,y0,p,g=q['x'][m],q['y'][m],q['p'][m],q['g'][m];e=u**1.7
    sp=np.sin(np.pi*u)*(18+60*g);x=x0+(STAR[0]-x0)*e-np.sin(np.pi*u)*70*(1-g*.6)+np.cos(p+u*5)*sp;y=y0+(STAR[1]-y0)*e+np.sin(p+u*4)*sp*.6
    a=np.minimum(1,u*8)*np.minimum(1,(1-u)*5)*(.6+.4*np.sin(p+t*14));add=np.zeros((1280*2,720*2,3),np.float32)
    gold=np.array([95,200,255.]);c=gold*(.55+.45*u[:,None])+np.array([200,235,255])*.45*u[:,None]
    for X,Y,A,s,cc in zip(x,y,a,q['s'][m],c):cv2.circle(add,(int(X*2*8),int(Y*2*8)),int(s*(1.7)*8),tuple(float(v*A) for v in cc),-1,cv2.LINE_AA if False else 8,3)
    add=cv2.resize(add,(720,1280),interpolation=cv2.INTER_AREA);gl=cv2.GaussianBlur(add,(0,0),5)*1.1+cv2.GaussianBlur(add,(0,0),1.4)*.5
    cov=np.clip(add.max(2)/255*1.3,0,1)[...,None];img=img*(1-cov)+np.maximum(img,add)*cov
    return 255-(255-np.clip(img,0,255))*(1-np.clip(add*.75+gl,0,255)/255)
def prints(bg,i):
    m=np.zeros((1280,720),np.float32);t=i/24
    def st(x,k,w,t0,v=1):
        if t>t0:
            z=np.zeros((1280,720),np.float32);cv2.ellipse(z,(int(x*8),int((1113+k*7)*8)),(int(w*8),int(w*.27*8)),0,0,360,1,-1,8,3);m[:]=np.maximum(m,z*v*min(1,(t-t0)*5))
    fade=1-.0*t
    for n in range(3):st(dadx(int(n*24)+1)+38,n%2,14,n+.35)
    st(XS-14,1,14,2.9)
    for n in range(6):st(girlx(int(n*24)+1)+18,(n+1)%2,9,n+.4)
    for n in range(4):st(530-n*48,n%2,9,11.85+n*.4)
    for n in range(9):st(GX+30+n*42,n%2,9,24.5+n*.2)
    m=cv2.GaussianBlur(m,(0,0),1.1)[...,None]*.8;c=np.where(np.arange(720)[None,:,None]<362,np.array([.05,.14,.24]),np.array([.2,.24,.08])).astype(np.float32);return bg*(1-m*c)
def shadow(bg,x,w,a):
    z=np.zeros((1280,720),np.float32);cv2.ellipse(z,(int(x),1114),(int(w),5),0,0,360,1,-1);z=cv2.GaussianBlur(z,(0,0),4)[...,None]*a;return bg*(1-z*np.array([.12,.28,.3],np.float32))
def over(img,L):
    l=cv2.resize(L,(720,H2),interpolation=cv2.INTER_AREA);o=img.copy();r=o[Y0:Y0+H2];r[:]=r*(1-l[...,3:]/255)+l[...,:3];return o
def girlargs(i):
    t=i/24;x=girlx(i);ph=phase(i);bl=any(abs(t-b)<.07 for b in(1.3,3.2,5.2,6.6,8.9,10.4,11.3,20.0,21.6))
    d=dict(x=x,face=1,ph=ph,st=0,head='smile')
    if t<5.95:
        d['st']=1-ss(5.75,5.95,t);h=1-ss(3.1,3.7,t);d['arm']=h*68+(1-h)*np.sin(ph)*18*d['st'];d['hd']=-5*ss(.6,1.2,t)*(1-ss(2,2.6,t));d['st']*=.95
    elif t<7.35:
        u=ss(6,6.4,t)*(1-ss(7.0,7.35,t));d.update(arm=-72*u,hd=11*u,head='sad' if t>6.3 else 'smile')
    elif t<11.55:
        q=(t-7.35)/.34;d.update(sq=max(.5,abs(np.cos(np.pi*np.clip(q,0,1)))),face=1 if q<.5 else -1,head='sad' if t<11.05 else 'smile',hd=-3+np.sin(t*1.7))
        d['arm']=-20*ss(10.9,11.5,t)
    elif t<13.15:
        u=ss(12.3,13.0,t);d.update(face=-1,st=1.1*(1-ss(12.95,13.15,t)),lean=6*(1-u),arm=np.sin(ph)*30*(1-u)-88*u,farm=-85*u-15,head='smile')
    elif t<24.0:
        rl=ss(17.35,17.6,t);up=ss(18.5,19.1,t)*(1-ss(22.4,23.0,t));dn=ss(22.4,23.0,t)
        d.update(face=-1,arm=-88+30*rl,hd=4*(1-ss(17.6,18.5,t))-17*up+9*dn,hold=rl,head='closed' if t<14.3 else 'cry' if t<18.65 else 'up' if t<20.9 else 'upsmile' if t<22.65 else 'closed')
        if t<17.6:d['farm']=-100
        d['y']=np.sin(t*2)*.4
        if t>23.95:pass
    else:
        q=(t-24.0)/.34;d.update(sq=max(.5,abs(np.cos(np.pi*np.clip(q,0,1)))),face=-1 if q<.5 else 1,hold=1,st=ss(24.3,24.55,t),hd=6*(1-ss(24.6,25.2,t)),head='closed' if q<.5 else 'smile')
    if bl and d['head'] in('smile','sad','up','upsmile'):d['head']='sadclosed' if d['head'] in('sad','up') else 'closed'
    return d
def frame(i):
    t=i/24;img=prints(PL,i)
    dadon=t<D1+.3;da=1-ss(14,15.3,t);hugp=ss(12.8,13.2,t)
    g=girlargs(i);gx_=g['x']
    if dadon:img=shadow(img,dadx(i),34,.8*da)
    if gx_<800:img=shadow(img,gx_,22,.8)
    if dadon:
        A,B=dadfull(i)
        if t>D0-.2:
            yy=(np.arange(H2*K)/K+Y0)[:,None];k=np.clip((born(yy,NOI)-t)/.22,0,1).astype(np.float32)[...,None];hot=np.exp(-((born(yy,NOI)-t-.12)/.14)**2)[...,None]
            for L in(A,B):al=L[...,3:]/255;L[...,:3]+= (np.array([110,205,255])*al-L[...,:3])*hot*.75;L*=k
        if t<3.72:   # держатся за руки: дальняя рука папы
            h=1-ss(3.1,3.7,t);r=np.radians(68*h);hx=gx_-30*S-np.sin(r)*245*S;hy_=GY-555*S+np.cos(r)*245*S;x0,y0=dadx(i)+12,872
            ln=np.hypot(hx-x0,hy_-y0);ln=min(ln,150);an=np.degrees(np.arctan2(-(hx-x0),hy_-y0));F_=np.zeros_like(A)
            put(F_,PT['sleeve'],mul(tr(x0,y0),rot(an*(h if h<1 else 1),0,0),sc(.29,(ln if h==1 else ln*h+118*(1-h))/325),tr(-325,-500),sc(2,2)));A=F_*(1-A[...,3:]/255)+A
        img=over(img,A)
    if gx_<800:img=over(img,layer(i,lambda L:girl(L,**g)))
    if dadon and t>12.9:img=over(img,B)
    img=dust(img,t)
    if t>19.3:
        f=R(i);m=np.zeros((1280,720),np.float32);m[70:165,145:250]=1;m=cv2.GaussianBlur(m,(0,0),8)[...,None]*ss(19.3,19.8,t);gain=1
        if i>665:
            gain=min(1,f[500:900,400:].mean()/LATE[500:900,400:].mean())
            f=np.clip(f/max(gain,.02),0,255) if gain>.02 else LATE
        img=(img*(1-m)+f*m)*gain
    img=img+np.random.default_rng(i).normal(0,.6,(1280,720,1))
    cv2.imwrite(f'{O}/{i:04d}.png',np.clip(img,0,255).astype(np.uint8))
if __name__=='__main__':
    L=[int(a) for a in sys.argv[4:]] or range(1,N+1)
    with Pool(4) as p:p.map(frame,L,chunksize=4)
