"""Монтаж: материал -> «скан распечатки» с маркерами по контуру людей + титры + перебивки. 1440x1080 (4:3), 24 к/с.
python3 edit.py <рабочая папка: src/ mt/ obj/> <выход> <all | n,n> [шаг/остаток]"""
import sys,os;sys.dont_write_bytecode=True
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1440,1080;HERE=os.path.dirname(os.path.abspath(__file__));X0,Y0,X1,Y1=58,40,1382,1033;PW,PH=X1-X0,Y1-Y0
CY=(28,190,222);RED=(222,32,62);MAG=(190,78,196);YEL=(240,206,40);WHT=(242,238,228);BLU=(38,92,214);PUR=(108,84,196);BLK=(14,14,16);OLV=(150,160,30)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);R0=np.random.default_rng(7)
def nz(w,h,s,rg,o=3):
    a=0
    for k in range(o):a=a+cv2.resize(rg.normal(size=(max(2,int(h/s*2**k)),max(2,int(w/s*2**k)))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)/2**k
    return a
PAPER=nz(W,H,260,R0)*1.6+nz(W,H,5,R0,1)*1.5+R0.normal(size=(H,W))*2.2
FOLD=np.zeros((H,W),np.float32)
for _ in range(6):
    a=R0.random()<.5;c=int(R0.random()*(W if a else H));p=[(c+R0.normal()*3,t) if a else (t,c+R0.normal()*3) for t in range(0,(H if a else W)+60,60)];cv2.polylines(FOLD,[np.array(p,np.int32)],False,float(R0.uniform(8,22)),1,cv2.LINE_AA)
DRY=np.stack([cv2.GaussianBlur(R0.normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy) for sx,sy in((14,.9),(.9,14),(6,1.2))]);DRY/=DRY.std(axis=(1,2),keepdims=True)
WAX=cv2.GaussianBlur(R0.normal(size=(H,W)).astype(np.float32),(0,0),1.1);WAX/=WAX.std()
c45=np.cos(np.pi/4);CELL=5.4;DOT=(np.cos((xx+yy)*c45*2*np.pi/CELL)+np.cos((xx-yy)*c45*2*np.pi/CELL))/4+.5
RND=np.zeros((PH,PW),np.uint8);cv2.rectangle(RND,(26,0),(PW-26,PH),255,-1);cv2.rectangle(RND,(0,26),(PW,PH-26),255,-1)
for p in((26,26),(PW-27,26),(26,PH-27),(PW-27,PH-27)):cv2.circle(RND,p,26,255,-1)
def warp(im,rg,bv=0):
    a=np.radians(rg.normal()*.16);s=1+rg.normal()*.0015;M=np.float32([[s*np.cos(a),-np.sin(a),X0+rg.normal()*1.6],[np.sin(a),s*np.cos(a),Y0+rg.normal()*1.6]]);return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=bv),M
def scan(src,f,mode,rg):
    im=cv2.resize(src,(PW,PH),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;l=im@np.float32([.3,.55,.15])
    l=l+1.1*(l-cv2.GaussianBlur(l,(0,0),2.2))+.35*(l-cv2.GaussianBlur(l,(0,0),22));l=np.clip(l,0,1)**.60*1.30;l=np.clip((l-.10)*1.12,0,1.05)
    ht=DOT[Y0:Y1,X0:X1];g=rg.normal(size=(PH,PW)).astype(np.float32);g=g*.5+cv2.GaussianBlur(g,(0,0),.9)*1.3
    lh=l+.055*g;d=1/(1+np.exp(-(lh-(1-ht)*.86-.05)*13));v=.52*d+.48*lh
    v=np.clip(v,0,1)[...,None]
    if mode=='bw':A,B,C=np.float32([16,15,18]),np.float32([112,104,108]),np.float32([238,232,224]);k=0
    else:A,B,C=np.float32([14,20,21]),np.float32([82,128,118]),np.float32([240,234,212]);k=.62
    o=np.where(v<.5,A+(B-A)*v*2,B+(C-B)*(v*2-1));ch=im-im.mean(2,keepdims=True);o=o+ch*255*k*np.clip(v*1.7,0,1)
    dust=rg.random((PH,PW))>.99965;o[cv2.dilate(dust.astype(np.uint8),np.ones((2,2)))>0]=225
    for _ in range(rg.integers(1,4)):x=rg.integers(0,PW);o[:,x]+=(rg.uniform(10,40)*(rg.random(PH)>.4))[:,None]
    return o
class Pen:
    def __init__(s,img,rg,hero):s.im=img;s.rg=rg;s.hero=hero
    def lay(s,m,col,kind='marker',op=.95,behind=False):
        m=m.astype(np.float32)/255
        if kind=='marker':
            d=DRY[s.rg.integers(0,3)];d=np.roll(d,s.rg.integers(0,900),1);t=np.clip(1.25+.42*d,0,1)*(.9+.1*np.clip(cv2.GaussianBlur(m,(0,0),5)*1.2,0,1));a=m*t*op
        elif kind=='wax':w=np.roll(WAX,tuple(s.rg.integers(0,700,2)),(0,1));a=m*np.clip((w+.55)*1.6,0,1)*op
        else:a=m*op
        if behind:a=a*(1-s.hero)
        a=a[...,None];s.im[:]=s.im*(1-a)+np.float32(col)*a
    def line(s,P,w,col,kind='marker',op=.95,behind=False,wob=3,upto=1.,close=False):
        P=np.array(P,np.float32)
        if close:P=np.vstack([P,P[:1]])
        if len(P)<2:return
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(3,int(d[-1]/9));t=np.linspace(0,d[-1]*min(1,upto),n);Q=np.stack([np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])],1)
        k=max(2,n//5);Q=Q+np.stack([np.interp(np.arange(n),np.linspace(0,n,k+1),s.rg.normal(size=k+1)*wob) for _ in(0,1)],1)+s.rg.normal(size=(n,2))*.35
        m=np.zeros((H,W),np.uint8);ww=w*(1+.22*np.interp(np.arange(n),np.linspace(0,n,k+1),s.rg.normal(size=k+1)))
        for i in range(n-1):cv2.line(m,tuple(int(v*8) for v in Q[i]),tuple(int(v*8) for v in Q[i+1]),255,max(1,int(ww[i])),cv2.LINE_AA,3)
        s.lay(m,col,kind,op,behind)
    def hatch(s,box,w,col,kind='marker',step=26,upto=1.,behind=True,vert=True,op=.95,wob=7):
        x0,y0,x1,y1=box;P=[];L=(x1-x0) if vert else (y1-y0);n=max(2,int(L/step))
        for i in range(n+1):
            q=i/n
            if vert:P.append((x0+L*q+s.rg.normal()*step*.3,(y0 if i%2 else y1)+s.rg.normal()*22))
            else:P.append(((x0 if i%2 else x1)+s.rg.normal()*22,y0+L*q+s.rg.normal()*step*.3))
        s.line(P,w,col,kind,op,behind,wob,upto)
def contour(hero,off,smooth=18):
    h2=(hero>.5).astype(np.uint8)*255;q=np.where(h2[Y1-90:Y1-15].any(0))[0]
    if len(q):h2[Y1-60:,q.min():q.max()]=255
    h2[:,:X0+12]=h2[:,X0+12:X0+13];h2[:,X1-12:]=h2[:,X1-13:X1-12];m=cv2.resize(h2,(W//4,H//4));m=cv2.copyMakeBorder(m,60,60,60,60,cv2.BORDER_REPLICATE)
    if off>0:r=int(off/4);m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    m=cv2.GaussianBlur(m,(0,0),smooth/4);m=((m>127)*255).astype(np.uint8);cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not cs:return np.zeros((0,2))
    c=max(cs,key=cv2.contourArea)[:,0]-60;i=int(np.argmax(c[:,1]-.001*c[:,0]));c=np.roll(c,-i,0)*4.;k=(c[:,1]<Y1-4)&(c[:,0]>-10)&(c[:,0]<W+10);c=c[k]
    if len(c)>3:
        g=np.hypot(*np.diff(np.vstack([c,c[:1]]),axis=0).T);j=int(np.argmax(g))
        if g[j]>60:c=np.roll(c,-(j+1),0)
    return c[::2]
def P2(M,nx,ny):return M@np.array([nx*PW,ny*PH,1])   # доли кадра -> холст
# ---------- монтажная сетка
T0=320;FPS=24;DUR=789;BEAT=60/134.3;PH0=.364          # T0 — первый кадр материала; бит музыки
bt=lambda n:PH0+BEAT*n
SHOTS=[('lead',0,5.46,.53),('face',5.46,8.79,.50),('bass',8.79,12.17,.38),('light',12.17,15.42,.47),('top',15.42,18.63,.50),('xcu',18.63,23.46,.62),('keys',23.46,24.63,.50),('neck',24.63,25.88,.50),('lead2',25.88,27.34,.60),('drums',27.34,29.34,.50),('end',29.34,99,.52)]
# перебивки: вид, начало, конец (с), исходный кадр, центр кадрирования
CUTS=[('hat',bt(5),bt(7),0,0),('rib',bt(15),bt(16.5),1742,.52),('split',bt(22),12.17,0,0),('thermo',bt(31),bt(32.5),1380,.52),('iris',bt(38),bt(40),1592,.50),('pip',bt(45),bt(47),1690,.56),('trumpet',bt(50),23.46,0,0),('mic',bt(58.5),27.34,0,0),('xray',bt(62.8),29.34,1887,.52)]
def shot(t):return next(s for s in SHOTS if s[1]-.001<=t<s[2]-.001)
def doodle(pn,f,t,name,a,M,hr):
    i=int(round((t-a)*12));rg=pn.rg;q=(t-PH0)/BEAT;beat=1-(q%1);pt=lambda x,y:P2(M,x,y)
    for _ in range(rg.integers(0,3)):
        x=rg.choice([rg.uniform(5,90),rg.uniform(W-95,W-8)]);y=rg.uniform(0,H*.7);pn.line([(x+rg.normal()*18,y+k*rg.uniform(30,60)) for k in range(6)],2.5,[WHT,RED,OLV][rg.integers(3)],'wax',.7,wob=9)
    def rainbow(j,cols,o0=14):
        o=o0
        for k,(w,c) in enumerate(cols):
            o+=w*.5
            if j>=k*3:
                C=contour(hr,o+5*beat);n=C+np.stack([np.cos(np.arange(len(C))*.9),np.sin(np.arange(len(C))*.9)],1)*(w*.34);pn.line(n,w,c,behind=True,wob=3,upto=(j-k*3+1)/6)
            o+=w*.75
    def halo(w=12,c=WHT,o=14,kind='marker',up=1.,sm=12):pn.line(contour(hr,o+5*beat,sm),w,c,kind,behind=True,wob=4,upto=up)
    def dots(o=16):
        for p in contour(hr,o,8)[::5]:
            if rg.random()<.75:cv2.circle(pn.im,tuple(int(v) for v in p+rg.normal(size=2)*4),int(rg.integers(2,7)),WHT,-1,cv2.LINE_AA)
    def rays(c,r0,n,cols,w=16,a0=0,a1=2*np.pi,beh=True,sx=1.25):
        for k in range(n):
            g=a0+(a1-a0)*k/n;A=r0*(1+.12*rg.random());B=A+90+170*beat*rg.uniform(.7,1.2);pn.line([c+[A*np.cos(g)*sx,A*np.sin(g)],c+[B*np.cos(g)*sx,B*np.sin(g)]],w,cols[k%len(cols)],behind=beh,wob=3)
    if name=='lead':
        if t<bt(5):
            if i<8:halo(7,WHT,12,up=(i+1)/5)
            else:rainbow(i-8,((13,YEL),(25,MAG),(31,CY)))
        else:
            halo(20,RED,18);j=int((t-bt(7))*12)
            if j>5:rays(pt(.55,.33),330,16,(RED,WHT),15)
    if name=='face':
        if t<bt(15):rainbow(i,((20,CY),(28,WHT),(34,RED)),8)
        else:pn.hatch((20,40,W-20,H-40),30,MAG,step=60,upto=(t-bt(16.5))*3+.3,wob=12);halo(13,BLK,8)
    if name=='bass':
        for k in range(5):
            c=(YEL,CY,WHT,RED,MAG)[k];pn.line([(W*j/18,150+62*k+(18+46*beat)*np.sin(j*(.75+.11*k)+f*1.3+k)) for j in range(19)],9,c,wob=3,upto=(i+2-k)/5 if i+2>k else .01)
    if name=='light':
        if t<bt(31):rays(pt(.70,.22),105,15,(YEL,WHT,YEL),15,beh=True,sx=1);halo(9,YEL,14,'wax')
        else:halo(20,CY,18);pn.hatch((40,60,520,620),20,CY,step=46,upto=(t-bt(32.5))*3+.2)
    if name=='top':
        u=(t-a)/3.2;c=pt(.5,.66);g=np.linspace(0,2*np.pi*min(3,.5+u*4),120);r=1+.06*g/np.pi;pn.line(c+np.stack([395*r*np.cos(g+u*2),225*r*np.sin(g+u*2)],1),15,CY if t<bt(38) else RED,wob=6)
        for k in range(14):x=W*(k+.5)/14+rg.normal()*12;y=235+70*((2*k/13-1)**2)-60*beat*(k%2==int(q)%2);pn.line([(x-22,y+26),(x,y),(x+22,y+26)],8,WHT if k%2 else YEL,'wax',wob=2)
    if name=='xcu':
        if t<bt(45):halo(22,RED,10,up=(i+1)/5);pn.hatch((20,40,800,H-40),11,OLV,'wax',46,(i-6)/10 if i>6 else .01)
        elif t<bt(50):pn.hatch((20,30,W-20,H-20),38,CY,step=54,upto=(t-bt(47))*2.2+.25,wob=12);halo(14,BLK if int(q)%2 else WHT,6)
    if name in('keys','neck'):
        for k,c in enumerate((RED,YEL,CY,MAG)):pn.line([(W*j/16,120+40*k+50*np.sin(j*.62+f*.5+k*.3)) for j in range(17)],12,c,wob=4)
    if name=='lead2':rainbow(i,((16,WHT),(28,PUR),(30,YEL)));
    if name=='drums':
        halo(14,WHT,16);dots(40);rays(pt(.5,.5),470,22,(PUR,CY),17)
    if name=='end':
        if t<30.6:halo(18,RED,16,up=(i+1)/6)
        else:rainbow(99,((16,YEL),(30,RED),(36,CY)));rays(pt(.5,.35),420,18,(WHT,YEL),14)
        if t>31.9:pn.hatch((-20,-20,W+20,H+20),60,BLK,step=52,upto=(t-31.85)/.72,behind=False,wob=14,op=1)
# ---------- титры в духе IZI: каллиграфия + тонкий рукописный + плотный гротеск, [скобки]
FN=dict(gv='great-vibes-400-normal',bs='bad-script-400-normal',ma='montserrat-alternates-600-normal',mi='montserrat-alternates-700-italic');_fc={}
def font(k,s):
    if (k,s) not in _fc:_fc[k,s]=ImageFont.truetype(f'{HERE}/fonts/{FN[k]}.ttf',s)
    return _fc[k,s]
_gc={}
def glyphs(txt,k,s):
    """слово -> альфа-маска; «қ/Қ/ң» в каллиграфическом = к/К/н + свой хвостик"""
    if (txt,k,s) in _gc:return _gc[txt,k,s]
    AC={'Ń':'N','Ǵ':'G','ǵ':'g'};sub={**AC,**({'қ':'к','Қ':'К','ң':'н'} if k=='gv' else {})};F=font(k,s);base=''.join(sub.get(c,c) for c in txt);tr=-.055*s if k in('ma','mi') else 0;im=Image.new('L',(int(len(txt)*s*1.1+s*2),int(s*2.2)));d=ImageDraw.Draw(im);x=s*.6;y=s*1.45
    if tr:
        for c,o in zip(base,txt):
            d.text((x,y),c,font=F,fill=255,anchor='ls')
            if o in AC:m=x+F.getlength(c)*.5+s*(.10 if k=='mi' else 0);h=y-s*(.78 if o!='ǵ' else .62);d.line([(m-s*.03,h),(m+s*.10,h-s*.13)],fill=255,width=max(3,int(s*.085)))
            x+=F.getlength(c)+tr
    else:
        d.text((x,y),base,font=F,fill=255,anchor='ls')
        for i,c in enumerate(txt):
            if c in AC:
                m=x+F.getlength(base[:i+1])-F.getlength(base[i])*.45;h=y-s*.34;d.line([(m,h),(m+s*.08,h-s*.10)],fill=255,width=max(2,int(s*.022)))
            elif c in sub:
                e=x+F.getlength(base[:i+1])-s*.05;t=np.linspace(0,1,14)
                for q in t:r=s*(.022-.013*q);cx=e-s*.03*q-s*.10*q*q;cy=y-s*.01+s*.17*q;d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=255)
    a=np.asarray(im,np.float32)/255;ys,xs=np.where(a>0);a=a[:,max(0,xs.min()-8):xs.max()+9];_gc[txt,k,s]=(a,y);return _gc[txt,k,s]
def word(img,txt,k,s,x,y,col,t,out=9,line=False,light=False):
    """t — секунд с появления; каллиграфия пишется слева направо, гротеск выплывает из размытия; x,y — левый край и базовая линия"""
    if t<0 or out<=0:return
    a,by=glyphs(txt,k,s);h,w=a.shape;e=lambda q:1-(1-min(1,max(0,q)))**3
    if k in('gv','bs'):
        q=e(t/.45);r=(np.arange(w)[None]-np.arange(h)[:,None]*-.0)/w;a=a*np.clip((q*1.25-r)/.18,0,1);dy=0
    else:
        q=e(t/.25);dy=(1-q)*26
        if q<1:a=cv2.GaussianBlur(a,(0,0),.1+9*(1-q))
        a=a*q
    a=a*min(1,out/.12)
    if line:
        b=int(by+s*.17);a=a.copy();a[b:b+max(3,s//22),8:8+int((w-16)*e(t/.4))]=min(1,out/.12)
    X,Y=int(round(x)),int(round(y-by+dy));x0,y0=max(0,X),max(0,Y);x1,y1=min(W,X+w),min(H,Y+h)
    if x1<=x0 or y1<=y0:return
    a=a[y0-Y:y1-Y,x0-X:x1-X];sh=cv2.GaussianBlur(a,(0,0),9)*(0 if light else .60);R=img[y0:y1,x0:x1];R*=(1-sh)[...,None];a=(a*(.93+.07*np.clip(DRY[2][y0:y1,x0:x1]+1,0,1)))[...,None];R[:]=R*(1-a)+np.float32(col)*a
CR=(244,239,226);RO=(246,40,86);PK=(248,160,200);LB=(96,150,255);PY=(247,229,150)
# (план, текст, шрифт, кегль, x, y, цвет, появление в долях от начала плана)
INK=(24,26,30);DR=(196,20,58);DB=(20,64,190)
# (ключ плана/перебивки, текст, шрифт, кегль, x, y, цвет, появление с, конец с)
TXT=[('lead','Бір ақшам','gv',225,110,800,CR,.36,2.55),('lead','[біз біргеміз]','mi',76,560,895,RO,1.15,2.55),
 ('hat','Тақия','gv',300,90,300,DR,2.60,3.5),('hat','[біздің стиль]','mi',74,800,985,DB,2.85,3.5),
 ('lead','Жүрегім','bs',175,120,820,CR,3.5,5.46),('lead','[соғып тұр]','mi',104,560,930,RO,4.1,5.46),
 ('face','ән болып','ma',76,110,880,CR,5.6,7.06),('face','шырқалады','gv',185,150,1000,RO,6.1,7.06),('rib','- сезесің бе?','ma',60,130,900,CR,7.1,7.8),
 ('face','Сезесің!','gv',230,110,985,CR,7.85,8.79),
 ('bass','- естисің бе?','ma',62,790,600,PY,8.9,10.19),('bass','[ырғақ]','mi',150,720,760,CR,9.3,10.19),
 ('split','бас','bs',150,120,970,CR,10.22,11.17),('split','керней','bs',150,850,970,CR,10.45,11.17),('split','пернелер','bs',135,80,970,CR,11.19,12.2),('split','тромбон','bs',135,820,970,CR,11.45,12.2),
 ('light','Жарық','gv',250,150,870,PY,12.3,14.2),('light','[сөнбесін]','mi',92,560,965,CR,12.95,14.2),('light','ешқашан','bs',165,130,900,CR,14.95,15.42),
 ('top','бәріміз','bs',175,110,175,CR,15.6,17.33),('top','[бір шеңберде]','mi',92,590,185,RO,16.2,17.33),('iris','- сабыр...','ma',60,960,860,CR,17.5,18.3),
 ('xcu','Даусыңды','bs',180,90,900,CR,18.8,20.46),('xcu','[көтер!]','mi',130,420,1015,RO,19.5,20.46),
 ('pip','- ойланба','ma',58,600,1000,CR,20.55,21.4),('xcu','Айқайла!','gv',265,90,960,CR,21.45,22.69),
 ('trumpet','Керней','gv',260,95,270,DR,22.72,23.5),('keys','тағы','bs',190,140,930,PY,23.55,24.63),('neck','бір рет','mi',130,150,930,CR,24.68,25.88),
 ('lead2','Бірге','gv',270,110,840,RO,25.95,26.5),('lead2','ән саламыз','ma',80,480,930,CR,26.15,26.5),('mic','[ән салайық]','mi',84,90,960,DB,26.55,27.34),
 ('drums','бір!','mi',150,120,980,CR,27.35,28.42),('drums','екі!','mi',150,560,980,PK,27.72,28.42),('drums','үш!','mi',150,980,980,RO,28.1,28.42),
 ('end','Тоқтама!','gv',290,100,860,CR,29.45,99),('end','[дәл қазір]','mi',108,480,985,RO,30.3,99)]
def titles(img,key,t):
    for n,x,k,s,X,Y,c,a,b in TXT:
        if n==key and a<=t<b:word(img,x,k,s,X,Y,c,t-a,b-t,x=='бір рет',key in('hat','trumpet','mic'))
# ---------- перебивки
D='.'
def load(n,cx,z=1.,g=.62):
    im=cv2.cvtColor(cv2.imread(f'{D}/src/{n:05d}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255;return crop(im,cx,z)**g
def crop(im,cx,z=1.,w=W,h=H):
    HH,WW=im.shape[:2];ch=HH/z;cw=ch*w/h;x=np.clip(cx*WW-cw/2,0,WW-cw);y=(HH-ch)*.35;M=np.float32([[w/cw,0,-x*w/cw],[0,h/ch,-y*h/ch]]);return np.clip(cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
def matte(n,cx,z=1.,w=W,h=H):return crop(cv2.resize(cv2.imread(f'{D}/mt/{n:05d}.png',0),(1052,592)).astype(np.float32)/255,cx,z,w,h)
lum=lambda i:i@np.float32([.3,.55,.15])
def gmap(l,st):
    p=np.array([s[0] for s in st]);return np.stack([np.interp(l,p,[s[1][k] for s in st]) for k in range(3)],-1).astype(np.float32)
CARD=np.full((H,W),255,np.uint8);CARD[:]=0;cv2.rectangle(CARD,(34,12),(W-34,H-12),255,-1);cv2.rectangle(CARD,(12,34),(W-12,H-34),255,-1)
for p in((34,34),(W-35,34),(34,H-35),(W-35,H-35)):cv2.circle(CARD,p,22,255,-1,cv2.LINE_AA)
RAD=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2));VIG=np.clip(1.25-.62*RAD**2,0,1)[...,None]
TEAL=[(0,(6,18,24)),(.35,(28,86,92)),(.7,(120,200,184)),(1,(232,250,236))];ORG=[(0,(22,6,2)),(.35,(140,52,8)),(.7,(236,140,40)),(1,(255,232,190))]
def cutaway(k,t,a,b,n0,cx,rg):
    u=(t-a)/(b-a);j=int(round((t-a)*24))
    if k in('hat','trumpet','mic'):
        im=np.ones((H,W,3),np.float32)*np.float32([182,229,210])*(1.05-.10*RAD[...,None]**2);o=cv2.imread(f'{D}/obj/{k}/{min(23,j):02d}.png',-1).astype(np.float32);s=1.95+.14*u;M=np.float32([[s,0,W/2-400*s+{'trumpet':-95,'mic':190,'hat':40}[k]],[0,s,H/2-300*s+(60 if k=='trumpet' else 50)]]);o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC);al=np.clip(o[...,3:]/255,0,1);sh=cv2.GaussianBlur(cv2.warpAffine(al[...,0],np.float32([[1,0,26],[0,1,46]]),(W,H)),(0,0),30)[...,None];im*=1-.38*sh;c=np.clip(o[...,2::-1],0,255);c=c+.6*(c-cv2.GaussianBlur(c,(0,0),3));im=im*(1-al)+c*al
        if j<2:im=255-im
    elif k=='rib':
        im=load(n0+j,cx,1.25+.12*u,.55);sw=30;q=((xx%sw)/sw-.5);mx=(xx-xx%sw+sw/2+q*sw*3.4).astype(np.float32);im=cv2.remap(im,mx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);im=cv2.blur(im,(5,1));l=lum(im);sh=(.72+.5*np.cos(q*np.pi)**2)[...,None];im=(gmap(np.clip(l*1.15+.10,0,1),TEAL)*.72+im*255*.38)*sh*VIG
    elif k=='split':
        w=W//2;h=(b-a)/2;s=0 if t-a<h else 1;jj=j if not s else int(round((t-a-h)*24));L,R=((540+jj,.30,1.1,0),(250+jj,.38,1.,0)) if not s else ((886+jj,.55,1.1,0),(2112+jj,.62,1.15,0))
        im=np.zeros((H,W,3),np.float32)
        for x0,(n,c,z,_),m in((0,L,TEAL if not s else ORG),(w,R,ORG if not s else TEAL)):
            i=cv2.cvtColor(cv2.imread(f'{D}/src/{n:05d}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255;l=lum(crop(i,c,z+.1*u,w,H)**.50);l=l+.8*(l-cv2.GaussianBlur(l,(0,0),3));im[:,x0:x0+w]=gmap(np.clip(l*1.25-.1,0,1),m)
        im[:,w-4:w+4]=8
    elif k=='thermo':
        l=cv2.GaussianBlur(lum(load(n0+j,cx,1.05+.1*u,.45)),(0,0),2.5);im=gmap(np.clip(l*1.15-.08,0,1),[(0,(6,8,70)),(.22,(14,52,190)),(.42,(10,170,190)),(.58,(60,210,60)),(.74,(246,226,40)),(.9,(246,90,20)),(1,(255,240,220))]);im*=(.90+.10*(yy%5>1))[...,None]
    elif k=='iris':
        i=load(n0+j,cx,1.15,.60);m=matte(n0+j,cx,1.15)[...,None];l=lum(i);bg=np.float32([120,214,200])*(1.1-.35*RAD[...,None]);fg=gmap(np.clip(l*1.1,0,1),[(0,(8,16,26)),(.4,(60,78,92)),(1,(244,236,216))]);im=bg*(1-m)+fg*m;r=np.hypot(xx-W/2,yy-H/2);R=470*min(1,.35+.65*(1-(1-min(1,u*3))**3))
        e=[np.clip((R+d-r)/16,0,1) for d in(7,0,-7)];im=im*np.stack(e,-1)+np.float32([4,6,10])
    elif k=='pip':
        bgc=load(1700+j//2,.66,2.6,.5);im=gmap(np.clip(lum(cv2.GaussianBlur(bgc,(0,0),14)),0,1),[(0,(4,10,20)),(.5,(30,74,110)),(1,(150,200,214))]);w,h=620,465;s=cv2.cvtColor(cv2.imread(f'{D}/src/{n0+j:05d}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255;i=crop(s,cx,1.1,w,h)**.55;m=matte(n0+j,cx,1.1,w,h)[...,None];fg=gmap(np.clip(lum(i)*1.1,0,1),[(0,(10,20,22)),(.5,(90,150,140)),(1,(240,250,236))]);X,Y=(W-w)//2,(H-h)//2-20;im[Y:Y+h,X:X+w]=np.float32([168,226,206])*(1-m)+fg*m;cv2.rectangle(im,(X,Y),(X+w,Y+h),(235,240,230),3)
    elif k=='xray':
        i=load(n0+j,cx,1.1,.5);m=matte(n0+j,cx,1.1);l=lum(i);e=np.abs(l-cv2.GaussianBlur(l,(0,0),3))*5;v=np.clip(.16+.62*l+e,0,1)*(.25+.75*m);dx=(np.sin(yy*.09+j*1.7)*5*(rg.random()<.5)).astype(np.float32);v=cv2.remap(v.astype(np.float32),xx+dx,yy,cv2.INTER_LINEAR);im=gmap(v,[(0,(4,8,16)),(.35,(40,84,120)),(.7,(150,200,222)),(1,(248,252,255))])*(.82+.18*(yy%4>1))[...,None]
    titles(im,k,t);im=im+rg.normal(size=(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None]*5
    return im*(CARD[...,None]/255.)+6*(1-CARD[...,None]/255.)
def profile(n):
    """крупный профиль: нейросеть теряет щёку — берём левый край лица по строкам и заливаем до правого края кадра"""
    m=cv2.resize(cv2.imread(f'{D}/mt/{n:05d}.png',0),(1052,592))>110;m[:,:int(.555*1052)]=0;e=np.where(m.any(1),m.argmax(1),1052).astype(np.float32);k=31;p=np.pad(e,k//2,mode='edge');e=np.median(np.lib.stride_tricks.sliding_window_view(p,k),1);e=cv2.GaussianBlur(e[:,None].astype(np.float32),(1,0) if 0 else (1,21),0)[:,0]
    return crop(cv2.GaussianBlur((np.arange(1052)[None]>=e[:,None]).astype(np.float32),(0,0),1.5),.62,1,PW,PH)
def hero(n,cx):
    if cx==.62:return profile(n)
    m=cv2.resize(cv2.imread(f'{D}/mt/{n:05d}.png',0),(1052,592));b=(m>110).astype(np.uint8);c,L,S,_=cv2.connectedComponentsWithStats(b);keep=np.zeros_like(b)
    if c>1:
        A=S[1:,4];[keep.__setitem__(L==i+1,1) for i in range(c-1) if A[i]>.5*A.max()]
    return crop((m*cv2.dilate(keep,np.ones((5,5)))).astype(np.float32)/255,cx,1,PW,PH)
def main(g,t):
    f=g//2;tf=f*2/24;n=T0+1+2*f;name,a,z,cx=shot(t);rg=np.random.default_rng(1000+f);i=int(round((tf-a)*12));first=i<=1 or any(0<=tf-c[2]<.09 for c in CUTS)
    im=cv2.cvtColor(cv2.imread(f'{D}/src/{n:05d}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255;src=(crop(im,cx,1,PW,PH)**.92*.96).clip(0,1)*255;he=(hero(n,cx)*255).astype(np.uint8)
    o=scan(src,f,'bw' if first and t>.2 else 'col',rg);bg=np.float32([33,35,33])+PAPER[...,None]*np.float32([1,1.02,.98])+FOLD[...,None]*.7;st=rg.bit_generator.state;ph,M=warp(o.astype(np.float32),rg);rg.bit_generator.state=st;al,_=warp(RND,rg);rg.bit_generator.state=st;hr,_=warp(he,rg);al=(al/255.)[...,None].astype(np.float32);hr=hr.astype(np.float32)/255
    im=(bg*(1-al)+(ph+FOLD[...,None]*.8+PAPER[...,None]*.8)*al).astype(np.float32).copy();doodle(Pen(im,rg,hr),f,tf,name,a,M,hr);titles(im,name,t)
    return im*max(0,min(1,(DUR/24-t)/.20))
if __name__=='__main__':
    D,O,a=sys.argv[1:4];os.makedirs(O,exist_ok=True);fr=range(DUR) if a=='all' else [int(x) for x in a.split(',')]
    if len(sys.argv)>4:s,r=map(int,sys.argv[4].split('/'));L=len(fr);fr=fr[L*r//s:L*(r+1)//s]
    for g in fr:
        t=g/24;c=next((c for c in CUTS if c[1]-.02<=t<c[2]-.02),None);im=cutaway(c[0],t,*c[1:],np.random.default_rng(g)) if c else main(g,t)
        cv2.imwrite(f'{O}/{g:04d}.jpg',cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[1,95])
