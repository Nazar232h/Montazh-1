#!/usr/bin/env python3
"""Лирик-видео на виниловой пластинке. vinyl.py <папка кадров 1066x720@30> <выход> [часть/всего | список секунд]"""
import sys,os,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__));SRC,OUT=sys.argv[1:3]
W,H,FPS,DUR=1440,1080,30,29.4;K=H/720          # геометрия задана в кадре 960x720
SHUT=.013
FLIP=10.22                                       # чёрная -> белая пластинка
R0,PITCH,LAB=.845,.128,.36;PX=1000;AX=PX*R0;SH=240
ss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
mix=lambda a,b,u:a+(b-a)*u
L=json.load(open(HERE+'/lyrics_timing.json'))
BIG={0:{4},1:{2},2:{2},3:{3},4:{2,3},5:{2},6:{0},7:{0},8:{1},9:{0}}

def build(lines,white,offset):
    """полярная лента с текстом + ключи (время, угол)"""
    fn=lambda s:ImageFont.truetype(HERE+('/playfair_bolditalic.ttf' if white else '/oswald_bold.ttf'),s)
    img=Image.new('L',(16000,SH*2),0);x=60.;keys=[]
    seq=[(li,wi,w) for li in lines for wi,w in enumerate(L[li]['words'])]
    for n,(li,wi,w) in enumerate(seq):
        big=wi in BIG[offset+li-offset];s=w['w'] if white else w['w'].upper()
        fs=(96 if big else 74) if white else (78 if big else 60);f=fn(fs);ys=1. if white else 1.42
        tl=8 if not white else 1
        adv=[f.getlength(s[:i])+tl*i for i in range(len(s)+1)]
        im=Image.new('L',(int(adv[-1])+80,300),0);d=ImageDraw.Draw(im)
        for i,c in enumerate(s):
            if white:d.text((30+adv[i],180),c,font=f,fill=255,anchor='ls')
            else:d.text((30+adv[i],180),c,font=f,fill=255,anchor='ls')
        # середина строки на дорожке: по высоте х-строчной / заглавной
        mid=(f.getbbox('х' if white else 'Н',anchor='ls')[1])/2
        im=im.transform((im.width,SH*2),Image.AFFINE,(1,0,0,0,1/ys,180+mid-SH/ys),Image.BICUBIC)
        img.paste(Image.new('L',im.size,255),(int(x)-30,0),im)
        nxt=seq[n+1] if n+1<len(seq) else None
        end=w['c'][-1]+.28
        if nxt:end=min(end,L[nxt[0]]['words'][nxt[1]]['c'][0]-.02)
        end=max(end,w['c'][-1]+.04)
        for i,t in enumerate(w['c']):keys.append((t,(x+adv[i])/AX))
        keys.append((end,(x+adv[-1])/AX))
        x+=adv[-1]+((120 if white else 130) if nxt and nxt[1]==0 else (26 if white else 30))
    a=np.asarray(img)[SH//2:SH//2+SH].astype(np.float32)/255
    T=[keys[0][0]-1.2]+[k[0] for k in keys]+[keys[-1][0]+4];A=[keys[0][1]-.16]+[k[1] for k in keys]+[keys[-1][1]+.22]
    tt=np.arange(-1,DUR+1,1/240);v=np.interp(tt,T,A);g=np.exp(-.5*(np.arange(-36,37)/12)**2)
    v=np.convolve(np.pad(v,36,'edge'),g/g.sum(),'valid')
    glow=cv2.GaussianBlur(a,(0,0),9)
    return dict(txt=np.dstack([a,glow]),tt=tt,P=v,a1=keys[-1][1])
DISC=[build(range(0,5),False,0),build(range(5,10),True,0)]
play=lambda d,t:float(np.interp(t,d['tt'],d['P']))

# ролик в центре: (начало, секунда исходника, скорость, cx, cy, размер) 
CLIPS=[(-1,.35,.6,690,300,540),(1.1,1.1,1,470,340,600),(1.73,1.75,1,690,350,600),(3.6,3.65,1,800,400,450),
 (5.13,5.2,1,500,330,600),(7.33,7.4,1,600,350,610),(8.9,8.95,1,730,360,600),
 (FLIP,10.65,.42,400,335,600),(11.4,12.4,.33,570,330,610),(12.75,13.3,.48,850,420,400),(13.95,15.12,.4,550,360,600),
 (15.35,23.1,.2,690,430,480),(16.45,16.65,.36,880,300,480),(17.95,17.7,.3,445,440,600),(20.0,19.6,.4,570,330,610),
 (21.2,20.5,.32,850,420,400),(22.4,22.35,.5,550,360,600),(23.4,23.8,.28,880,300,480),(25.3,24.95,.11,440,350,715)]
_c={}
def srcf(n):
    n=min(max(n,1),len(os.listdir(SRC)))
    if n not in _c:
        if len(_c)>40:_c.clear()
        _c[n]=cv2.imread(f'{SRC}/{n:04d}.jpg').astype(np.float32)/255
    return _c[n]
def clip(i,t):
    a,s,v,cx,cy,sz=CLIPS[i];f=(s+max(t-max(a,0),0)*v)*30+1;n=int(f);u=f-n
    im=srcf(n) if u<.02 else srcf(n)*(1-u)+srcf(n+1)*u
    if cx in(440,445):im=im[44:672];cy-=44                # парочка: без чёрных полос, края отражаем
    sz=sz*(1-(.028 if t<25 else .012)*(t-max(a,0)));M=np.float32([[512/sz,0,256-cx*512/sz],[0,512/sz,256-cy*512/sz]])
    im=cv2.warpAffine(im,M,(512,512),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    if a<FLIP-.01:                                # куплет чёрно-белый
        g=im@np.float32([.2,.5,.3]);g=np.clip((g-.06)*1.18,0,1)**1.12;im=np.dstack([g*.95,g*.985,g])
    return im
def label(t):
    i=max(k for k,c in enumerate(CLIPS) if c[0]<=t);im=clip(i,t);u=(t-CLIPS[i][0])/.16
    if 0<i and u<1:im=mix(clip(i-1,t),im,float(ss(u)))
    a=CLIPS[max(i,0)][0];b=CLIPS[i+1][0] if i+1<len(CLIPS) else DUR
    ang=lambda j,t:(-1)*np.radians(9)*((t-max(CLIPS[j][0],0))-.7) if j<len(CLIPS)-1 else -np.radians(1.2)*(t-28)
    r=ang(i,t) if not(0<i and u<1) else mix(ang(i-1,t),ang(i,t),float(ss(u)))
    return im,r

# камера: 0 крупно, 1 общий план
WIDE=[(4.2,4.95),(8.2,8.6),(9.95,10.75),(13.25,13.95),(17.1,17.95),(21.7,22.4),(24.5,25.3)]
def camera(t,P):
    w=max(float(ss((t-a+.5)/.55)*ss((b+.5-t)/.55)) for a,b in WIDE)
    rn=R0-PITCH*P/(2*np.pi);rc=[R0-PITCH*play(d,t)/(2*np.pi) for d in DISC];rc=mix(rc[0],rc[1],float(ss((t-FLIP+.45)/.9)))
    zc=640+10*np.sin(t*.7);R=np.exp(mix(np.log(zc),np.log(338),w))
    nx,ny=mix(452,480,w),mix(196,98,w);c=np.array([nx-14*(1-w),ny+rc*R])
    e=max(1-float(ss(t/.75)),float(ss((t-26.95)/1.25)))
    if e>0:
        R2=1330+(40*(t-27) if t>20 else 0);R=np.exp(mix(np.log(R),np.log(R2),e));c=mix(c,np.array([480,390]),e)
    return R*K,c[0]*K,c[1]*K,rn
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(4)
def cloth():
    n=rng.normal(size=(H,W)).astype(np.float32);a=cv2.GaussianBlur(n,(0,0),sigmaX=14,sigmaY=.8);b=cv2.GaussianBlur(n[::-1],(0,0),sigmaX=.8,sigmaY=14)
    return (a/a.std()+b/b.std())*.008
CL=cloth();VG=((XX-W/2)/(W*.62))**2+((YY-H/2)/(H*.62))**2
BG=[np.clip(.93+CL-.24*VG,0,1)[...,None]*np.float32([.80,.90,.93]),np.clip(.075+CL*.35-.035*VG,0,1)[...,None]*np.float32([1.1,1,.98])]
gr=rng.normal(size=4000);gr=np.convolve(gr,np.ones(3)/3,'same');GR=np.float32(gr/gr.std())
for q in(.955,.93,.42,.395):GR[int(q*4000)-3:int(q*4000)+3]-=2.6
RED=np.float32([.10,.09,.93])
def over(im,col,a):return im+(col-im)*a[...,None]
def scene(k,t,cam,lab):
    d=DISC[k];P=play(d,t);R,cx,cy,rn=cam;aa=lambda x:np.clip(x*R+.5,0,1)
    dx,dy=XX-cx,YY-cy;r,th=cv2.cartToPolar(dx,dy);r=r/R
    im=BG[k].copy()
    s=cv2.magnitude(dx-14*R/500,dy-18*R/500)/R;im*=(1-.62*np.clip((1.045-s)/.075,0,1)**1.3)[...,None]
    # винил
    lob=np.abs(np.cos(th-np.float32(2.55)))**26*.8+np.abs(np.cos(th-np.float32(2.2)))**60*.35+np.abs(np.cos(th-np.float32(.72)))**30*.3
    g=GR[np.clip(r*4000,0,3999).astype(np.int32)]*np.float32(min(1,R/700))
    if k==0:v=.043+.004*g+lob*(.10+.012*g)*np.clip((r-.3)*3,0,1);col=v[...,None]*np.float32([.94,1,1.02])
    else:v=.865+.006*g+lob*(.06+.006*g)-.05*r;col=v[...,None]*np.float32([.925,.985,1])
    rim=np.exp(-((r-.988)/.006)**2)*(.10 if k==0 else -.10);col+=rim[...,None]
    im=over(im,col,aa(1-r))
    # текст по спирали
    al=th+np.float32(np.pi/2);al=np.where(al>np.pi,al-2*np.pi,al)+np.float32(P)   # угол под пикселем
    n=np.round((R0-r-PITCH*al/(2*np.pi))/PITCH);a=al+2*np.pi*n.astype(np.float32)
    v=(r-(R0-PITCH*a/(2*np.pi)));ok=(np.abs(v)<PITCH*.62)&(r<1)
    tx=cv2.remap(d['txt'],np.where(ok,a*AX,-50).astype(np.float32),(SH/2-v*PX).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
    sung=np.clip((P-a)*AX/2.2+.5,0,1);ahead=np.clip(1-(a-P-.1)/3.6,0,1);old=np.clip((P-a-5.0)/1.4,0,1)
    m,gl=tx[...,0],tx[...,1]
    trail=np.exp(-(v/.0032)**2)*np.clip(1-(P-a)/1.15,0,1)**1.4*(a<=P)*ok
    thal=np.exp(-(v/.013)**2)*np.clip(1-(P-a)/1.0,0,1)**2*(a<=P)*ok
    if k==0:
        im=over(im,np.float32([.62,.66,.68]),m*(1-sung)*.36*ahead)
        im+=(gl*sung*(.42-.2*old))[...,None]*np.float32([.75,.92,1])
        im=over(im,np.float32([.88,.96,1]),m*sung*(1-.35*old))
        im+=thal[...,None]*RED*.35;im=over(im,RED,trail*.9)
    else:
        im=over(im,np.float32([.50,.52,.54]),m*(1-sung)*.62*ahead)
        im=over(im,np.float32([.13,.09,.76]),m*sung*(1-.25*old))
        im=over(im,np.float32([.35,.35,.95]),thal*.28);im=over(im,RED,trail*.8)
    # яблоко с аниме
    li,rot=lab;c,s=np.cos(rot),np.sin(rot);u=256/(LAB*R)
    lx=((dx*c-dy*s)*u+256).astype(np.float32);ly=((dx*s+dy*c)*u+256).astype(np.float32)
    pic=cv2.remap(li,lx,ly,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    pic*=(1-.32*np.clip(r/LAB,0,1)**5)[...,None]
    im=over(im,np.float32([.02,.02,.02]) if k==0 else np.float32([.70,.74,.76]),aa(LAB+.012-r)*.85)
    im=over(im,pic,aa(LAB-r))
    im=over(im,np.float32([.86,.9,.92]),aa(.0065-r))
    # игла и тонарм
    nx,ny=cx,cy-rn*R;q=lambda x,y:(nx+x*R,ny-y*R)
    e=np.exp(-(((XX-nx)**2+(YY-ny)**2)/(R*.013)**2));im+=e[...,None]*RED*(1. if k==0 else .35)
    im=over(im,np.float32([.12,.08,1]),np.clip((.0085*R-cv2.magnitude(XX-nx,YY-ny))+.5,0,1))
    ax=np.array([.835,.55]);h=np.array([.095,.0626]);dr=(ax-h)/np.linalg.norm(ax-h);nn=np.array([-dr[1],dr[0]])
    far=h+dr*1.9
    def poly(im,pts,col,a=1,off=0,bl=0):
        p=np.array([q(*z) for z in pts])+off;g=int(bl*3)+3
        x0,y0=np.clip(p.min(0)-g,0,(W,H)).astype(int);x1,y1=np.clip(p.max(0)+g,0,(W,H)).astype(int)
        if x1-x0<2 or y1-y0<2:return im
        mk=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(mk,[np.round((p-(x0,y0))*16).astype(np.int32)],255,cv2.LINE_AA,4)
        mk=mk.astype(np.float32)/255
        if bl:mk=cv2.GaussianBlur(mk,(0,0),bl)
        im[y0:y1,x0:x1]=over(im[y0:y1,x0:x1],np.float32(col),mk*a);return im
    bar=lambda w,o=0:[h+nn*(w+o),far+nn*(w+o),far+nn*(o-w),h+nn*(o-w)]
    hd=[np.array([.012,.004]),h+nn*.016-dr*.012,h+nn*.016+dr*.02,h-nn*.016+dr*.02,h-nn*.016-dr*.022,np.array([.030,.002])]
    im=poly(im,bar(.010),[0,0,0],.38,R*.02,R*.009)
    im=poly(im,bar(.0085),[.60,.64,.66] if k==0 else [.07,.07,.075]);im=poly(im,bar(.0032,.002),[.93,.95,.96] if k==0 else [.20,.20,.21])
    im=poly(im,hd,[.07,.07,.075] if k==0 else [.86,.90,.92]);im=poly(im,[h+nn*.012,h+nn*.012+dr*.016,h+nn*.004+dr*.016,h+nn*.004],[.2,.2,.21] if k==0 else [1,1,1],.7)
    return im
def sub(t,lab):
    f=float(ss((t-FLIP+.17)/.34));o=[]
    for k in(0,1):
        if (f<1 and k==0) or (f>0 and k==1):o.append(scene(k,t,camera(t,play(DISC[k],t)),lab))
    return o[0] if len(o)==1 else mix(o[0],o[1],f)
def frame(n):
    t=n/FPS;lab=label(t);k=0 if t<FLIP else 1
    c0=np.array(camera(t,play(DISC[k],t))[:3]);c1=np.array(camera(t+SHUT,play(DISC[k],t+SHUT))[:3])
    mv=np.abs(c1-c0).max();N=int(np.clip(np.ceil(mv/3),1,7))
    im=sum(sub(t+SHUT*j/N,lab) for j in range(N))/N
    im*=(1-.16*np.clip(VG,0,1.6))[...,None]
    im+=np.random.default_rng(n).normal(0,.011,(H,W,1)).astype(np.float32)
    im*=float(ss((t+.1)/.3)*ss((DUR-.05-t)/.8))
    return (np.clip(im,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);a=sys.argv[3];N=int(DUR*FPS)
    if '/' in a:p,q=map(int,a.split('/'));F=range(p,N,q)
    else:F=[int(float(x)*FPS) for x in a.split(',')]
    for n in F:cv2.imwrite(f'{OUT}/{n:04d}.jpg',frame(n),[cv2.IMWRITE_JPEG_QUALITY,96])
