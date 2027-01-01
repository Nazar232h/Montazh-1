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
FACE={1641:[(420,319,274),(356,321,274),(363,307,274),(394,292,274),(402,292,274),(342,320,274)],1593:[(400,330,282),(408,310,282),(407,285,282),(382,264,282),(322,256,282),(212,270,282)],1743:[(813,245,256),(707,214,256),(674,220,256),(678,200,256),(740,215,256),(782,235,256)],1515:[(827,223,298),(735,245,298),(600,228,298),(440,193,298),(277,160,298),(129,147,298)],1891:[(446,224,253),(465,241,253),(474,241,253),(475,230,253),(469,214,253),(458,198,253)],2105:[(456,278,226),(449,233,226),(446,240,226),(447,266,226),(450,276,226),(454,236,226)]}   # центр и высота лица в исходнике: кадры 0, 6 … 30
# вид, номер такта, исходный кадр, центр, параметр; каждая длится ровно такт
FX=[(k,PH0+BAR*n,PH0+BAR*(n+1),f,c,p) for k,n,f,c,p in[      # хор, общие планы и инструменты с обводкой
 ('shot',2,985,.50,'dots'),('shot',6,1317,.52,'rays1'),('shot',10,1079,.52,'up'),('shot',17,287,.52,'stars'),('shot',20,2103,.50,'rb2'),
 ('shot',27,131,.52,'ring'),('shot',29,1985,.52,'dots'),('shot',31,883,.50,'waves'),('shot',47,721,.50,'ring'),('shot',51,1385,.55,'up')]]
# партия Darkhan Juzz: его фото в том же стиле, вперемешку с хором и инструментами; границы — в долях от начала партии
_v=VERSE[0]
FX+=[(k,_v+BEAT*a,_v+BEAT*b,f,c,p) for k,a,b,f,c,p in[
 ('photo',0,4,'katana',.56,'rays1'),('photo',4,7,'tee',.56,'rb2'),('shot',7,10,1941,.50,'stars'),('shot',10,14,1325,.52,'hatchO'),('photo',14,18,'jacket',.52,'hatchP'),('shot',18,22,61,.52,'ring'),
 ('photo',22,24,'mic',.55,'rb1'),('photo',24,27,'arm',.56,'hatchC'),('photo',27,30,'guitar',0,'rb3'),('shot',30,33,1799,.45,'waves'),('shot',33,37,2141,.52,'dots'),('photo',37,39.5,'stage',0,'rays2'),
 ('shot',39.5,42,2103,.50,'rb2'),('photo',42,45,'mural',0,'halo'),('photo',45,48,'smile',0,'rb3')]]
PHO=dict(katana=(1.0,50),tee=(1.0,40),mic=(.90,-1),jacket=(1.02,45),arm=(1.6,-1))          # масштаб, верх (-1 = прижать к низу)
FUL=dict(guitar=('guitar',0,330,1200),stage=('stage',0,10,1080),smile=('stage',300,25,640),mural=('mural',0,500,900))     # файл, x, y, ширина кадра в фото
_p={}
def picture(n,cx,u):
    """фото -> кадр PW×PH и маска человека; медленный наезд"""
    fn=FUL[n][0]+'_full' if n in FUL else n
    if fn not in _p:_p[fn]=cv2.cvtColor(cv2.imread(f'{E.D}/dj/{fn}.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
    a=_p[fn];z=1+.05*u
    if n in FUL:_,x,y,w=FUL[n];s=PW/w;M=np.float32([[s*z,0,-x*s*z-(z-1)*PW/2],[0,s*z,-y*s*z-(z-1)*PH*.4]])
    else:s,top=PHO[n];h,w=a.shape[:2];s*=z;M=np.float32([[s,0,PW*cx-w*s/2],[0,s,top-(z-1)*200 if top>=0 else PH+12-h*s]])
    i=cv2.warpAffine(a[...,:3],M,(PW,PH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1);m=cv2.warpAffine(a[...,3],M,(PW,PH));l=lum(i)
    if n in FUL:l=l*(.62+.38*m)*.80 if n!='mural' else l*(1.0+.9*m)
    else:
        if n=='tee':l=l*.80
        y,x=np.mgrid[:PH,:PW].astype(np.float32);r=np.hypot((x-PW*cx)/PW,(y-PH*.42)/PH);l=(l*.92)*m+(1-m)*(.045+.15*np.clip(1-r/.62,0,1)**1.5)
    return np.repeat(l[...,None],3,2).astype(np.float32),m
def bw(l,hi=1.25):return np.clip((l-.10)*hi*1.1,0,1)
def cut(n,cx,z):return np.clip(sp(load(n,cx,z,.58))*1.15,0,1),crop(clean(big(n,.95)[0],4),cx,z)
def card(im,rg):return (im+rg.normal(size=(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None]*4)*(CARD[...,None]/255.)+6*(1-CARD[...,None]/255.)
def shot(x,t):
    """другой план из клипа в основном стиле: распечатка + маркер"""
    k,a,b,n0,cx,st=x;f=int(t*12+1e-6);tf=max(a,f/12);q=int((t-a+.02)*12);rg=np.random.default_rng(1000+f//2)
    if k=='photo':src,he=picture(n0,cx,q/12/(b-a));src=src.clip(0,1)*255;he=(he*255).astype(np.uint8)
    else:n=n0+int(q*SLOW)*2;src=(crop2(rd(n),cx,1.,.35,PW,PH)**.92*.96).clip(0,1)*255;he=(crop2(big(n)[0],cx,1.,.35,PW,PH)*255).astype(np.uint8)
    o=scan(src,f,'col',rg);s=rg.bit_generator.state;im,M=warp(o.astype(np.float32),rg);rg.bit_generator.state=s;hr,_=warp(he,rg)
    im=(im+FOLD[...,None]*.8+PAPER[...,None]*.8).astype(np.float32).copy();doodle2(Pen(im,rg,hr.astype(np.float32)/255),f,tf,st,a,M,hr.astype(np.float32)/255);im=np.clip(im,0,255).astype(np.uint8);return np.clip(cv2.resize(im[63:1011,88:1352],(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32),0,255)
def render(x,t):
    if x[0] in('shot','photo'):return shot(x,t)
    k,a,b,n0,cx,p=x;bt=int((t-a+.02)/BEAT);j=int(round((t-a)*24)*SLOW);u=(t-a)/(b-a);rg=np.random.default_rng(int(t*24)+9);o=(j//2)*2;n=0 if isinstance(n0,(str,tuple)) else min(n0+o,2285)
    if k=='slice':     # три ровные панели — три разных человека, лица одного размера
        im=np.full((H,W,3),(250,247,238),np.float32);gp=10;w=(W-2*gp)//3;e=(1-min(1,u*4))**3;C=((238,236,230),(182,229,210),(246,226,150),(246,190,212))
        for i,n1 in enumerate(n0):
            K=FACE[n1];fx,fy,fh=(float(np.interp(o,(0,6,12,18,24,30),[v[c] for v in K])) for c in range(3));z=max(1.86,530/fh)*(1+.02*u);x0=i*(w+gp);M=np.float32([[z,0,w/2-fx*z],[0,z,np.clip(470-fy*z,H-592*z,0)]]);n2=n1+o
            l=(cv2.warpAffine(rd(n2),M,(w,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1))**.58;l=np.clip(sp(l)*1.15,0,1);m=cv2.warpAffine(clean(big(n2,.95)[0],3),M,(w,H),borderMode=cv2.BORDER_REPLICATE)[...,None]
            c=gmap(l,[(0,(16,18,22)),(.5,(128,120,112)),(1,(252,246,232))]);pn=np.float32(C[(p+i)%4])*(1-m)+c*m;dy=int(H*.35*e)*(1,-1,1)[i]
            if dy>0:im[dy:,x0:x0+w]=pn[:H-dy]
            elif dy<0:im[:dy,x0:x0+w]=pn[-dy:]
            else:im[:,x0:x0+w]=pn
    elif k=='duo':     # двое крупно, кадр заполнен целиком
        im=np.ones((H,W,3),np.float32)*(np.float32([120,214,200])*(1.1-.35*RAD[...,None]) if p==0 else np.float32([10,22,28])*(1.3-.5*RAD[...,None]));P=((246,40,86),(247,209,70),(28,190,222))
        for i,n1 in enumerate(n0):
            K=FACE[n1];fx,fy,fh=(float(np.interp(o,(0,6,12,18,24,30),[v[c] for v in K])) for c in range(3));z=max(1.84,420/fh)*(1+.02*u);e=(1-min(1,u*4))**3;X=W*((.20,.77),(.24,.80))[p][i]+(-1,1)[i]*W*.5*e;M=np.float32([[z,0,X-fx*z],[0,z,np.clip(470-fy*z,H-592*z,0)]]);n2=n1+o
            l=np.clip(sp(cv2.warpAffine(rd(n2),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1)**.58)*1.15,0,1);m=cv2.warpAffine(clean(big(n2,.95)[0],3),M,(W,H))
            for h in(3,2,1) if p else(1,):mm=cv2.warpAffine(m,np.float32([[1,0,h*(26+22*u)*(-1,1)[i]],[0,1,0]]),(W,H))[...,None]*(.85 if p else .30);im=im*(1-mm)+(np.float32(P[h%3]) if p else np.float32([10,40,40]))*mm
            im=im*(1-m[...,None])+gmap(l,[(0,(10,18,26)),(.45,(84,98,106)),(1,(248,240,222))])*m[...,None]
    elif k=='sil':     # силуэт, внутри которого меняется фактура
        m=crop(clean(big(n,.95)[0],4),cx,1.05+.08*u)[...,None];im=np.ones((H,W,3),np.float32)*np.float32(BGS[p]);im*=(.82+.3*TEX[0][...,:1]/255.);r=np.hypot(xx-W*.5,yy-H*.36);R=300+40*u
        im+=np.float32([255,190,90])*np.clip(1-np.abs(r-R)/70,0,1)[...,None]**2*.9;im*=np.clip((r-R)/3+.5,0.03,1)[...,None]
        T=np.roll(TEX[(bt+p*2)%6],(j*4,j*2),(0,1));l=lum(load(n,cx,1.05+.08*u,.55));im=im*(1-m)+(T*(.50+.75*l[...,None]))*m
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
    """едва заметный вдох камеры на сильную долю; на панелях и карточках камера стоит"""
    x=active(t)
    if x and x[0]=='slice':return im
    q=(t-PH0)/BEAT/2;z=1+.012*np.exp(-(q%1)*4);M=cv2.getRotationMatrix2D((W/2,H/2),0,z);return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def active(t):return next((x for x in FX if x[1]-.02<=t<x[2]-.02),None)
