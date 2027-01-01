"""Динамика поверх чистого слоя: короткие вспышки-вставки (всё из того же материала) и движение камеры в бит."""
from full import *
def _tex():
    r=np.random.default_rng(5);N=lambda s:cv2.normalize(cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),s),None,0,1,cv2.NORM_MINMAX);a,b=N(90),N(34)
    cl=np.clip((a*.6+b*.4-.38)*3.2,0,1);ln=np.abs(np.sin(a*46+b*9))**9;ra=np.abs(np.sin(np.arctan2(yy-H*.45,xx-W*.5)*26+a*7))**5;wv=.5+.5*np.sin(yy*.045+a*34);ms=np.clip(1-np.abs(b-.5)*9,0,1)
    C=lambda l,*c:gmap(np.clip(l,0,1).astype(np.float32),[(i/(len(c)-1),x) for i,x in enumerate(c)])
    return [C(cl,(38,70,120),(150,180,214),(252,252,255)),C(ln,(176,24,92),(240,90,150),(255,220,236)),C(ra,(16,52,120),(36,150,210),(220,246,255)),C(wv,(196,70,8),(250,170,40),(255,240,190)),C(ms,(20,26,40),(120,150,190),(255,244,214)),C(cl*.5+ln*.5,(96,10,16),(230,50,40),(255,206,150))]
_cx={}
TEX=_tex();BGS=[(206,24,30),(226,96,22),(18,24,30)]
POOL=[251,433,541,891,1201,1515,1641,1763,1801,2113,1327,1477,1891]
FACE={1641:[(405,320,277),(367,320,277),(361,310,277),(385,289,277),(429,263,277)],1593:[(396,335,281),(411,306,281),(406,284,281),(382,270,281),(347,264,281)],1763:[(677,219,248),(773,230,248),(777,227,248),(690,210,248),(549,186,248)],1515:[(800,232,293),(722,241,293),(625,235,293),(529,214,293),(460,200,293)],455:[(560,253,319),(616,251,319),(611,255,319),(544,265,319),(441,277,319)],1891:[(450,229,263),(463,237,263),(472,239,263),(479,236,263),(483,229,263)],2113:[(446,210,224),(447,254,224),(449,272,224),(451,264,224),(454,238,224)]}   # центр и высота лица в исходнике: кадры 0, 6, 12, 18, 23
# вид, время, доли бита, исходный кадр, центр, параметр
FX=[(k,sn(t),sn(t)+BEAT*n,f,c,p) for k,t,n,f,c,p in[
 ('slice',5.5,2,(1641,1593,1763),.50,0),('sil',8.45,1.5,1641,.40,0),('trail',12.3,2,1763,.50,0),('burst',14.6,1,4,.5,0),('slice',19.4,2,(1515,455,1891),.50,1),('sil',26.3,2,621,.47,1),
 ('trail',29.5,2,1327,.50,1),('burst',32.7,1,2,.5,0),('slice',35.3,2,(2113,1515,1763),.50,2),('water',37.2,1.5,901,.50,0),('sil',43.1,2,1031,.52,2),('burst',47.1,1,12,.5,0),('trail',51.0,2,1601,.50,2),
 ('slice',55.4,2,(1763,1641,1515),.50,1),('sil',60.5,2,1601,.42,0),('slice',65.6,2,(1641,455,2113),.50,2),('trail',68.3,1.5,1641,.50,0),('sil',73.4,2,1751,.52,1),
 ('burst',75.3,1,3,.5,0),('water',76.6,1.2,1841,.50,0),('slice',81.5,2,(1593,1515,1891),.50,0),('sil',84.1,2,1641,.40,2),('trail',88.2,2,2117,.50,1),('sil',92.6,1.5,1581,.45,0)]]
FX=[x for x in FX if not any(x[1]<c[2]+.15 and x[2]>c[1]-.15 for c in CUTS)]
def clean(m,sg=6):
    """ровный контур: закрыть дырки, убрать рваные края"""
    b=cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)));c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not c:return m
    k=np.zeros(m.shape,np.uint8);cv2.drawContours(k,[max(c,key=cv2.contourArea)] if sg==3 else c,-1,255,-1);return np.clip((cv2.GaussianBlur(k.astype(np.float32)/255,(0,0),sg)-.5)*sg*.9+.5,0,1)
def bw(l,hi=1.25):return np.clip((l-.10)*hi*1.1,0,1)
def cut(n,cx,z):return np.clip(sp(load(n,cx,z,.58))*1.15,0,1),crop(clean(big(n,.95)[0],4),cx,z)
def card(im,rg):return (im+rg.normal(size=(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None]*4)*(CARD[...,None]/255.)+6*(1-CARD[...,None]/255.)
def render(x,t):
    k,a,b,n0,cx,p=x;j=int(round((t-a)*24));u=(t-a)/(b-a);rg=np.random.default_rng(int(t*24)+9);o=(j//2)*2;n=0 if k=="slice" else min(n0+o,2285)
    if k=='slice':     # три ровные панели — три разных человека, лица одного размера
        im=np.full((H,W,3),(250,247,238),np.float32);gp=10;w=(W-2*gp)//3;e=(1-min(1,u*5))**3;C=((238,236,230),(182,229,210),(246,226,150),(246,190,212))
        for i,n1 in enumerate(n0):
            K=FACE[n1];fx,fy,fh=(float(np.interp(o,(0,6,12,18,23),[v[c] for v in K])) for c in range(3));z=max(1.86,530/fh)*(1+.02*u);x0=i*(w+gp);M=np.float32([[z,0,w/2-fx*z],[0,z,np.clip(470-fy*z,H-592*z,0)]]);n2=n1+o
            l=(cv2.warpAffine(rd(n2),M,(w,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1))**.58;l=np.clip(sp(l)*1.15,0,1);m=cv2.warpAffine(clean(big(n2,.95)[0],3),M,(w,H),borderMode=cv2.BORDER_REPLICATE)[...,None]
            c=gmap(l,[(0,(16,18,22)),(.5,(128,120,112)),(1,(252,246,232))]);pn=np.float32(C[(p+i)%4])*(1-m)+c*m;dy=int(H*.35*e)*(1,-1,1)[i]
            if dy>0:im[dy:,x0:x0+w]=pn[:H-dy]
            elif dy<0:im[:dy,x0:x0+w]=pn[-dy:]
            else:im[:,x0:x0+w]=pn
    elif k=='sil':     # силуэт, внутри которого меняется фактура
        m=crop(clean(big(n,.95)[0],4),cx,1.05+.08*u)[...,None];im=np.ones((H,W,3),np.float32)*np.float32(BGS[p]);im*=(.82+.3*TEX[0][...,:1]/255.);r=np.hypot(xx-W*.5,yy-H*.36);R=300+40*u
        im+=np.float32([255,190,90])*np.clip(1-np.abs(r-R)/70,0,1)[...,None]**2*.9;im*=np.clip((r-R)/3+.5,0.03,1)[...,None]
        T=np.roll(TEX[(j//7+p*2)%6],(j*4,j*2),(0,1));l=lum(load(n,cx,1.05+.08*u,.55));im=im*(1-m)+(T*(.50+.75*l[...,None]))*m
    elif k=='trail':   # шлейф из прошлых кадров
        im=np.ones((H,W,3),np.float32)*np.float32([10,22,28])*(1.3-.5*RAD[...,None]);l0,m0=cut(n,cx,1.0);P=((246,40,86),(247,209,70),(28,190,222))
        for h in(3,2,1):
            m=cv2.warpAffine(cut(max(n0,n-h*2),cx,1.0)[1],np.float32([[1,0,h*(45+45*u)*(1 if p%2 else -1)],[0,1,0]]),(W,H),borderMode=cv2.BORDER_CONSTANT);im=im*(1-m[...,None]*.85)+np.float32(P[(h+p)%3])*m[...,None]*.85*(.6+.4*(yy%6>2))[...,None]
        im=im*(1-m0[...,None])+gmap(l0,[(0,(12,18,22)),(.5,(132,140,134)),(1,(250,246,230))])*m0[...,None]
    elif k=='water':   # рябь
        l=lum(load(n,cx,1.1,.5));am=46*(1-u)+6;im=cv2.remap(l.astype(np.float32),xx+(am*np.sin(yy*.035+j*.9)+am*.4*np.sin(yy*.11-j*1.3)).astype(np.float32),yy+(8*np.sin(xx*.02+j)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);im=gmap(bw(im,1.2),[(0,(8,6,8)),(.4,(150,50,16)),(.75,(246,150,50)),(1,(255,240,205))])
    else:              # мельканье: кадр меняется каждые 3 кадра
        i=j//6;n=POOL[(n0+i*5)%len(POOL)]+(j%6//2)*2;z=1.12+.01*(j%6);l=lum(load(n,.5,z,.52));v=bw(l,1.3)
        if (i+n0)%4==1:im=gmap(v,TEAL)
        elif (i+n0)%4==2:im=gmap(v,[(0,(40,4,8)),(.5,(190,24,34)),(1,(255,190,160))])
        elif (i+n0)%4==3:im=gmap(v,ORG)
        else:im=gmap(v,[(0,(6,8,10)),(1,(244,240,230))])
        if (i+n0)%2:h=int(H*.15);im=im.copy();im[:h]=5;im[-h:]=5
    return card(im,rg)
SEC=[(0,15.3),(44.1,58.6),(79.8,95.2)]
def move(im,t):
    """лёгкий толчок на долях и короткий смаз на склейках; на трёх панелях и карточках камера стоит"""
    x=active(t)
    if x and x[0]=='slice':return im
    q=(t-PH0)/BEAT;ch=any(a<=t<b for a,b in SEC);d=np.exp(-(q%1)*5);z=1+(.018 if ch and int(q)%2 else .008)*d;dx=0;w=0;c=min(HARD,key=lambda h:abs(h-t));v=t-c
    if c>0 and not x and -.05<v<.09:w=int(34*(1-abs(v)/.09));dx=v*160*(1 if int(c*7)%2 else -1)
    M=cv2.getRotationMatrix2D((W/2,H/2),0,z+abs(dx)*2/W);M[:,2]+=(dx,0);im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.blur(im,(w,1)) if w>6 else im
def active(t):return next((x for x in FX if x[1]-.02<=t<x[2]-.02),None)
