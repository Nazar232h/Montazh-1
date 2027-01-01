"""Партия Darkhan Juzz — кинетическая типографика: бумага, вырезки-наклейки, камера летает от строки к строке.
python3 juzz.py <рабочая папка> <выход> <all | сек,сек> [доли/номер]   |   python3 juzz.py <рабочая папка> sound <выход.wav>
В рабочей папке: src/ и mt/ (кадры и маски клипа), full.wav, dj/*.png (вырезанные фото), dj/mural.jpg, dj/Fira-*.ttf."""
import sys,os;sys.dont_write_bytecode=True
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
WIDE=bool(os.environ.get('WIDE'))          # WIDE=1 — 4:3, 24 к/с, вставка в большой ролик
W,H,FPS=(1440,1080,24) if WIDE else (1080,1440,30);BEAT=60/135;T0=.008+4*BEAT*33;T1=.008+4*BEAT*45;N=int(round((T1-T0)*FPS));K=lambda k:T0+BEAT*k
GR=(46,176,92);CR=(244,235,229);BK=(18,20,19);RD=(226,38,48);DG=(20,112,56);YL=(250,206,60)
D=sys.argv[1] if len(sys.argv)>1 else '.'
# ---------- картинки ----------
def pm(a):a=np.ascontiguousarray(a).astype(np.float32);a[...,:3]*=a[...,3:]/255.;return a      # premultiplied RGBA
def pil(w,h,fn,ss=2):
    im=Image.new('RGBA',(w*ss,h*ss),(0,0,0,0));fn(ImageDraw.Draw(im),ss);return np.array(im.resize((w,h),Image.LANCZOS))
def sticker(a,o=9,sh=.38,pad=46):
    """белая бумажная кромка и мягкая тень"""
    a=cv2.copyMakeBorder(a,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=(0,0,0,0));m=a[...,3].astype(np.float32)/255;f=pm(a)
    r=cv2.dilate((m>.4).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*o+1,2*o+1))) if o else (m*255).astype(np.uint8)
    r=(cv2.GaussianBlur(r,(0,0),3)>120).astype(np.float32);r=np.maximum(cv2.GaussianBlur(r,(0,0),1),m) if o else m
    s=cv2.GaussianBlur(cv2.warpAffine(r,np.float32([[1,0,14],[0,1,20]]),r.shape[::-1]),(0,0),13)*sh
    out=np.zeros(a.shape,np.float32);out[...,3]=s*255;wh=np.dstack([r*252,r*249,r*242,r*255]);out=out*(1-r[...,None])+wh;return out*(1-m[...,None])+f
def photo(n,h,o=9,bw=False,flip=False):
    a=cv2.cvtColor(cv2.imread(f'{D}/dj/{n}.png',-1),cv2.COLOR_BGRA2RGBA);a=cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA if h<a.shape[0] else cv2.INTER_CUBIC)
    c=a[...,:3].astype(np.float32);l=c@np.float32([.3,.59,.11])
    if bw:c=np.repeat(l[...,None],3,2)
    c=c+.5*(c-cv2.GaussianBlur(c,(0,0),2.2));y,x=np.mgrid[:a.shape[0],:a.shape[1]];c+=(np.cos((x+y)*.9)*np.cos((x-y)*.9)*9*(1-abs(l/127.5-1)))[...,None]   # лёгкий растр печати
    a[...,:3]=np.clip(c*1.04,0,255);a=a[:,::-1] if flip else a;return sticker(a,o)
_f={}
def font(s,b='Black'):
    if (s,b) not in _f:_f[s,b]=ImageFont.truetype(f'{D}/dj/Fira-{b}.ttf',s)
    return _f[s,b]
def glyph(ch,s,c,line=0,sh=True):
    f=font(s);w=int(f.getlength(ch))+80;h=int(s*1.35)+80;im=Image.new('RGBA',(w,h),c+(0,));d=ImageDraw.Draw(im)
    if line:d.text((40,40),ch,font=f,fill=c+(0,),stroke_width=line,stroke_fill=c+(255,));k=Image.new('L',(w,h),0);ImageDraw.Draw(k).text((40,40),ch,font=f,fill=255);a=np.array(im);a[...,3]=(a[...,3]*(1-np.array(k)/255.)).astype(np.uint8)
    else:d.text((40,40),ch,font=f,fill=c+(255,));a=np.array(im)
    return sticker(a,0,.30,10) if sh and not line else pm(a)
# ---------- мир: слои на большом листе ----------
L=[]      # dict(im=массив|функция(t), x,y, s, r, t, e, a=вид появления, w=качание, sc=сцена)
S=[]      # сцены: время прихода камеры, центр, поворот, цвет
SX,SY=(2060,1620) if WIDE else (1620,2060)
def scene(k,cx,cy,rot,col,z0=1.0,z1=1.045):S.append(dict(t=K(k),x=cx*SX,y=cy*SY,r=rot,c=col,z=(z0,z1)))
def put(im,x,y,t,s=1,r=0,a='pop',w=0,e=1e9,d=.22,z=0):
    c=S[-1];L.append(dict(im=im,x=c['x']+x-W/2,y=c['y']+y-H/2,s=s,r=r,t=t,e=e,a=a,w=w,sc=len(S)-1,d=d,seed=len(L)))
def word(txt,x,y,s,c,t,r=0,arc=0,line=0,fit=None,st=.028,track=0,a='rise'):
    """слово по буквам; x,y — центр. arc — радиус дуги (0 = прямо), fit — вписать в ширину"""
    f=font(s)
    if fit:
        s=int(s*min(1.,fit/f.getlength(txt)));f=font(s)
    adv=[f.getlength(txt[:i]) +track*i for i in range(len(txt)+1)];tw=adv[-1];q=np.radians(r)
    for i,ch in enumerate(txt):
        if ch==' ':continue
        u=(adv[i]+adv[i+1]-track)/2-tw/2;v=0;ro=0
        if arc:g=u/arc;u,v,ro=arc*np.sin(g),arc*(1-np.cos(g)),np.degrees(g)
        put(glyph(ch,s,c,line),x+u*np.cos(q)-v*np.sin(q),y+u*np.sin(q)+v*np.cos(q),t-.05+i*st,1,r+ro,a,.35,d=.17)
ease=lambda u:np.clip(u,0,1)
def back(u):u=ease(u)-1;return 1+2.1*u**3+1.1*u*u          # лёгкий перелёт
def out(u):return 1-(1-ease(u))**3
def affine(l,t):
    u=(t-l['t'])/l['d']
    if u<=0 or t>=l['e']:return None
    s,r,x,y,al=l['s'],l['r'],l['x'],l['y'],1.;a=l['a']
    if a=='pop':s*=max(.02,back(u))
    elif a=='rise':s*=.35+.65*back(u);y+=70*(1-out(u));r+=16*(1-out(u));al=ease(u*2.5)
    elif a=='left':x-=900*(1-out(u))
    elif a=='right':x+=900*(1-out(u))
    elif a=='up':y+=1100*(1-out(u))
    elif a=='drop':y-=1000*(1-out(u));r+=14*(1-out(u))
    elif a=='fade':al=out(u)
    elif a=='draw':s*=.96+.04*out(u)
    if l['w']:k=int(t*8);g=np.random.default_rng(l['seed']*977+k);r+=g.normal()*l['w'];x+=g.normal()*l['w']*1.2;y+=g.normal()*l['w']*1.2       # покадровая анимация «на восьмёрках»
    return x,y,s,r,al
# ---------- рисованные предметы ----------
def note():
    """купюра с гравировкой: гильош и тонкие рамки"""
    def f(d,q):
        d.rectangle((3*q,3*q,417*q,197*q),fill=(222,232,214,255),outline=DG+(255,),width=2*q)
        g=np.linspace(0,2*np.pi,500);ln=lambda x,y,c,wd:d.line([(a*q,b*q) for a,b in zip(x,y)],fill=c,width=wd)
        x=np.linspace(22,398,260)
        for k in range(13):ln(x,100+(70-k*3)*np.sin(x*.045+k*.24)*np.cos(k*.5),(120,172,136,255),q)
        d.rectangle((14*q,14*q,406*q,186*q),outline=DG+(255,),width=3*q);d.rectangle((21*q,21*q,399*q,179*q),outline=DG+(255,),width=q)
        d.ellipse((143*q,33*q,277*q,167*q),fill=(206,222,198,255))
        for k in range(7):ra=58+5*np.cos(g*12+k*.45);ln(210+ra*np.cos(g),100+ra*np.sin(g),DG+(255,),q)
        d.ellipse((164*q,54*q,256*q,146*q),fill=DG+(255,))
        for y in(72,88):d.rectangle((186*q,y*q,234*q,(y+7)*q),fill=(232,240,226,255))
        d.rectangle((206*q,88*q,214*q,132*q),fill=(232,240,226,255))
        for cx in(58,362):
            for k in range(4):ra=20+4*np.cos(g*8+k*.8);ln(cx+ra*np.cos(g),100+ra*np.sin(g),DG+(255,),q)
    return pil(420,200,f,3)
def pack(n=6):
    b=note();h=200+n*17;o=np.zeros((h,420+n*3,4),np.uint8)
    for i in range(n):
        y,x=h-200-i*17,(i%2)*5+i*2;m=b[...,3:]/255.;o[y:y+200,x:x+420]=(o[y:y+200,x:x+420]*(1-m)+b*m).astype(np.uint8)
    o[17*0+4:h-4-0,int(190):int(190)][:]=0;return o
def heart(s,c):
    g=np.linspace(0,2*np.pi,90);x=16*np.sin(g)**3;y=-(13*np.cos(g)-5*np.cos(2*g)-2*np.cos(3*g)-np.cos(4*g));return pil(s,s,lambda d,q:d.polygon([(s*q*(.5+a/36),s*q*(.48+b/36)) for a,b in zip(x,y)],fill=c+(255,)))
def spark(s,c):
    g=np.arange(8)*np.pi/4;return pil(s,s,lambda d,q:d.polygon([(s*q*(.5+(.48 if i%2==0 else .11)*np.sin(a)),s*q*(.5-(.48 if i%2==0 else .11)*np.cos(a))) for i,a in enumerate(g)],fill=c+(255,)))
def arrow(w,h,c,th=.34):
    return pil(w,h,lambda d,q:d.polygon([(q*a*w,q*b*h) for a,b in((.02,.5-th/2),(.58,.5-th/2),(.58,.04),(.98,.5),(.58,.96),(.58,.5+th/2),(.02,.5+th/2))],fill=c+(255,)))
def curve(w,h,c,n=3):
    def f(d,q):
        for k in range(n):
            P=[(q*(20+k*34+(w-130)*np.sin(u*1.45)),q*(h-20-k*8-(h-70)*(1-np.cos(u*1.45))*1.1)) for u in np.linspace(0,1,40)];d.line(P,fill=c+(255,),width=9*q,joint='curve');e=P[-1];d.line([(e[0]-32*q,e[1]+22*q),e,(e[0]+24*q,e[1]+34*q)],fill=c+(255,),width=9*q,joint='curve')
    return pil(w,h,f)
def grid(c,w=1700,h=560):
    def f(d,q):
        for i in range(-12,13):d.line([(q*(w/2+i*42),0),(q*(w/2+i*190),q*h)],fill=c+(255,),width=5*q)
        for k in range(9):y=q*h*(k/8)**1.8;d.line([(0,y),(q*w,y)],fill=c+(255,),width=5*q)
    a=pil(w,h,f);a[...,3]=(a[...,3]*np.clip(np.linspace(0,2.2,h),0,1)[:,None]).astype(np.uint8);return a
def face(s,c,ai=False):
    def f(d,q):
        e=lambda x,y,r,**k:d.ellipse(((x-r)*s*q,(y-r)*s*q,(x+r)*s*q,(y+r)*s*q),**k);ln=lambda P,w:d.line([(x*s*q,y*s*q) for x,y in P],fill=BK+(255,),width=int(w*s*q),joint='curve')
        e(.5,.5,.46,fill=c+(255,),outline=BK+(255,),width=int(.025*s*q))
        for x in(.34,.66):e(x,.47,.085,fill=(255,255,255,255),outline=BK+(255,),width=int(.015*s*q));e(x+(0 if ai else .02),.49,.04,fill=BK+(255,))
        ln([(.20,.30),(.43,.40)],.035);ln([(.80,.30),(.57,.40)],.035)
        if ai:e(.5,.73,.11,fill=BK+(255,))
        else:ln([(.5+.17*np.cos(a),.80-.10*np.sin(a)) for a in np.linspace(.3,np.pi-.3,16)],.035)
    return pil(s,s,f)
def house():
    def f(d,q):
        p=lambda P,**k:d.polygon([(x*q,y*q) for x,y in P],**k);d.rectangle((90*q,230*q,430*q,500*q),fill=CR+(255,));p([(260,30),(500,250),(20,250)],fill=BK+(255,));d.rectangle((210*q,330*q,310*q,500*q),fill=DG+(255,));d.ellipse((284*q,412*q,300*q,428*q),fill=YL+(255,));d.rectangle((345*q,290*q,405*q,350*q),fill=YL+(255,));d.rectangle((115*q,290*q,175*q,350*q),fill=YL+(255,))
    return pil(520,520,f)
def rdc(n):return cv2.cvtColor(cv2.imread(f'{D}/src/{n:05d}.jpg'),cv2.COLOR_BGR2RGB)
def duo(im,a,b,g=.55):
    l=np.clip(((im@np.float32([.3,.59,.11]))/255)**g*1.15-.06,0,1)[...,None];l=np.clip(l,0,1);return np.float32(a)*(1-l)+np.float32(b)*l
def clipwin(n0,t0,w,h,cx,a,b,z=1.,fr=0,rad=0):
    """живой кусок клипа в окне (материал идёт в половину скорости)"""
    mk=pil(w,h,lambda d,q:d.rounded_rectangle((0,0,w*q-1,h*q-1),rad*q,fill=(255,)*4))[...,3:].astype(np.float32)
    def f(t):
        n=n0+2*(max(0,int((t-t0)*8))%40);s=rdc(n);HH,WW=s.shape[:2];ch=HH/z;cw=ch*w/h
        if cw>WW:cw=WW;ch=cw*h/w
        x=np.clip(cx*WW-cw/2,0,WW-cw);y=(HH-ch)*.35;i=cv2.warpAffine(s,np.float32([[w/cw,0,-x*w/cw],[0,h/ch,-y*h/ch]]),(w,h),flags=cv2.INTER_CUBIC);return np.dstack([duo(i,a,b)*mk/255.,mk])
    return f
def person(n0,t0,h,y0=0,y1=1,x0=0,x1=1):
    """живая вырезка человека из клипа"""
    def f(t):
        n=n0+2*(max(0,int((t-t0)*8))%14);s=rdc(n);m=cv2.resize(cv2.imread(f'{D}/mt/{n:05d}.png',0),s.shape[1::-1]);HH,WW=m.shape;c=lambda v:v[int(y0*HH):int(y1*HH),int(x0*WW):int(x1*WW)];i,m=c(s),c(m);b=(m>110).astype(np.uint8);k,Lb,A,_=cv2.connectedComponentsWithStats(b)
        if k>1:m=m*cv2.dilate((Lb==1+np.argmax(A[1:,4])).astype(np.uint8),np.ones((5,5)))
        w=int(i.shape[1]*h/i.shape[0]);i=cv2.resize(i,(w,h),interpolation=cv2.INTER_CUBIC);m=np.clip((cv2.GaussianBlur(cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32),(0,0),4)-127)*3+127,0,255)
        return sticker(np.dstack([np.clip(duo(i,(14,18,16),(252,246,236)),0,255),m]).astype(np.uint8),9)
    return f
def rect(w,h,c):return pm(np.full((h,w,4),c+(255,),np.uint8))
def frame(src,w,h):
    """золотая рама"""
    a=cv2.cvtColor(cv2.imread(src),cv2.COLOR_BGR2RGB);k=max(w/a.shape[1],h/a.shape[0]);a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);y=int((a.shape[0]-h)*.82);a=np.clip(a[y:y+h,(a.shape[1]-w)//2:(a.shape[1]-w)//2+w]*1.25+6,0,255).astype(np.uint8);b=62;o=np.zeros((h+2*b,w+2*b,4),np.uint8);o[...,3]=255
    yy,xx=np.mgrid[:h+2*b,:w+2*b];d=np.minimum(np.minimum(xx,w+2*b-1-xx),np.minimum(yy,h+2*b-1-yy)).astype(np.float32);l=.62+.38*np.sin(d/b*9.4)+.10*np.sin((xx+yy)*.16)*(d<b*.6);l*=np.where((xx<yy),1.05,.88);o[...,:3]=np.clip(np.float32([214,160,62])*l[...,None]+20,0,255);o[b:-b,b:-b,:3]=a;return sticker(o,0,.5)
def ecg(t):
    im=np.zeros((420,1400,4),np.uint8);x=np.arange(0,1400,4);q=(x/1400*6)%1;y=210-150*np.exp(-((q-.5)/.035)**2)+95*np.exp(-((q-.58)/.03)**2)-26*np.exp(-((q-.28)/.05)**2);n=int(len(x)*np.clip((t-K(18))/1.15,0.02,1));P=np.stack([x,y],1)[:n].astype(np.int32);cv2.polylines(im,[P],False,RD+(255,),13,cv2.LINE_AA);cv2.circle(im,tuple(int(v) for v in P[-1]),17,CR+(255,),-1,cv2.LINE_AA);return pm(im)
def finder(w,h):      # уголки видоискателя
    def f(d,q):
        for x,y,a,b in((8,8,1,1),(w-8,8,-1,1),(8,h-8,1,-1),(w-8,h-8,-1,-1)):d.line([(q*(x+a*90),q*y),(q*x,q*y),(q*x,q*(y+b*90))],fill=BK+(255,),width=9*q,joint='curve')
    return pil(w,h,f)
def chev(w,h,c):return pil(w,h,lambda d,q:d.polygon([(q*a*w,q*b*h) for a,b in((.0,0),(.32,0),(1,.5),(.32,1),(.0,1),(.68,.5))],fill=c+(255,)))
def shade(w,h):a=np.zeros((h,w,4),np.uint8);a[...,:3]=(8,14,10);a[...,3]=(215*np.clip(1.15-np.linspace(0,1,w)*1.25,0,1))[None];return a
def waves(t):         # тонкие дуги звука от раструба
    im=np.zeros((620,620,4),np.uint8)
    for k in range(3):
        u=((t-K(39.5))/BEAT/2+k/3)%1;cv2.ellipse(im,(120,420),(int(90+330*u),)*2,0,-62,-8,CR+(int(255*(1-u)),),7,cv2.LINE_AA)
    return pm(im)
# ---------- раскадровка: строки песни по тактам ----------
def build():
    global SUP
    # 1. SOL QOLDA [KASTET]
    scene(0,0,0,-2,GR);put(pm(grid(DG)),540,1310,0,1,a='draw');put(photo('katana',1330),745,760,K(0)-.06,a='up',d=.34,w=.5)
    put(pm(curve(230,210,CR)),330,1085,K(.9),a='pop',r=-8,w=.6);word('darkhan juzz',300,1240,92,CR,K(.5),r=-4)
    word('SOL',290,300,330,CR,59.32,r=-4);word('QOLDA',315,560,250,CR,59.56,r=-4,fit=490);word('KASTET',330,815,255,BK,59.88,r=-4,fit=520)
    # 2. JESTKII [CONTENT]
    scene(4,1,0,2,CR);t=K(4);ph=pil(560,960,lambda d,q:(d.rounded_rectangle((0,0,560*q-1,960*q-1),70*q,fill=BK+(255,)),d.rounded_rectangle((22*q,22*q,538*q,938*q),52*q,fill=GR+(255,))));put(sticker(ph,0,.5),540,770,t-.1,a='up',d=.3,w=.3)
    m=photo('mic',830,0)[46:-46,46:-46];v=np.zeros((916,516,4),np.float32);x0=(m.shape[1]-516)//2+10;v[-830:]=m[:,x0:x0+516];v*=pil(516,916,lambda d,q:d.rounded_rectangle((0,0,516*q-1,916*q-1),52*q,fill=(255,)*4))[...,3:]/255.;put(v,540,770,t-.1,a='up',d=.3,w=.3)
    put(pm(pil(560,960,lambda d,q:(d.rounded_rectangle((200*q,44*q,360*q,74*q),15*q,fill=BK+(255,)),d.rounded_rectangle((60*q,876*q,500*q,888*q),6*q,fill=CR+(255,)),d.rounded_rectangle((60*q,876*q,310*q,888*q),6*q,fill=RD+(255,)),d.ellipse((296*q,866*q,328*q,898*q),fill=RD+(255,))))),540,770,t+.05,a='fade')
    for i,(x,y,s,c) in enumerate(((905,620,130,RD),(960,420,90,GR),(860,300,70,RD),(150,700,100,GR),(110,470,130,RD),(235,330,64,GR),(985,860,70,RD),(95,930,60,RD))):put(sticker(heart(s*2,c),6,.3),x,y,60.78+.07*i,.62,(i%3-1)*14,w=1.2)
    word('JESTKII',540,205,235,DG,60.44,arc=1250);word('CONTENT',540,1290,330,RD,60.78,r=-2,fit=940)
    # 3. SOSKA [BANKET]
    scene(7,1,1,-2,BK);t=K(7);put(clipwin(1983,t,1240,720,.55,(8,40,22),(206,250,214),1.,),540,700,t-.5,1,-3,'draw',d=.1)
    R=np.random.default_rng(4)
    for i in range(34):c=(GR,CR,RD,YL)[i%4];a=pil(54,54,(lambda c:lambda d,q:d.rectangle((6*q,16*q,48*q,36*q),fill=c+(255,)))(c));put(pm(a),R.uniform(20,1060),R.uniform(40,1400),t+.05+.02*i,R.uniform(.6,1.3),R.uniform(0,180),'drop',2.5,d=.45)
    word('SOSKA',540,235,360,CR,61.78,line=7,r=-3,fit=900);word('BANKET',540,1190,360,GR,62.10,r=-3,fit=960)
    # 4. ПАЧКА-ПАЧКА
    scene(10,0,1,3,GR);p=sticker(pack(7),0,.45);R=np.random.default_rng(8);nb=sticker(note(),0,.3)
    for i in range(12):put(nb,R.uniform(60,1020),(R.uniform(40,330) if i%2 else R.uniform(1120,1420)),K(10)+.05+.09*i,R.uniform(.42,.7),R.uniform(-60,60),'drop',1.,d=.4)
    put(p,350,520,63.05,1.35,-7,'drop',.5);put(p,735,960,63.49,1.35,6,'drop',.5)
    word('ПАЧКА',370,735,270,CR,63.11,r=-7,fit=590);word('ПАЧКА',710,1180,300,BK,63.55,r=5,fit=600)
    # 5. QATSHY QATSHY DAKE DAKE
    scene(14,0,2,-2,CR);t=K(14);put(pm(grid(GR)),540,1260,0,1,a='draw');j=photo('jacket',1010);a=cv2.cvtColor(cv2.imread(f'{D}/dj/jacket.png',-1),cv2.COLOR_BGRA2RGBA);a=cv2.resize(a,(int(a.shape[1]*1010/a.shape[0]),1010),interpolation=cv2.INTER_AREA)
    for i in(3,2,1):g=a.copy();g[...,:3]=(GR,(120,206,150),(176,226,192))[i-1];put(pm(g),560-i*95,820,t+.1+.07*(3-i),1,-2*i,'left',.4,d=.25)
    put(j,600,820,t-.08,a='left',d=.3,w=.6)
    word('QATSHY',540,210,290,DG,64.91,arc=1150,fit=760);word('QATSHY',275,545,190,BK,65.20,r=-9,fit=400)
    word('DAKE',290,1215,300,RD,65.57,r=-4,fit=450);word('DAKE',770,1300,330,BK,66.01,r=3,fit=480)
    # 6. Tamyrdaǵy [QANYM] + QARATER
    scene(18,1,2,2,BK);t=K(18);put(rect(1500,470,GR),540,690,t-.5,1,-5,'draw',d=.1)
    put(ecg,540,690,t,1,-5,'draw');put(photo('stage',1150),570,880,t-.06,a='up',d=.32,w=.5)
    word('Tamyrdaǵy',540,150,250,CR,66.69,fit=880,r=-2);word('QANYM',290,1075,290,RD,67.23,r=-4,fit=430);word('+QARATER',650,1310,270,CR,67.57,r=-3,fit=800)
    # 7. Jyltyraqqa [BÁRIBIR]
    scene(22,2,2,-3,GR);t=K(22);put(photo('mic',1030),560,830,t-.1,a='up',d=.3,w=.5)
    for i,(x,y,s) in enumerate(((618,548,230),(845,520,190),(170,640,120),(960,800,110),(260,420,90),(930,330,120),(130,930,80),(690,360,90))):put(pm(spark(s*2,(255,255,250) if i<2 else (YL if i%2 else CR))),x,y,t+.06+.05*i,.5,8*i,'pop',5,d=.16)
    word('Jyltyraqqa',540,205,280,CR,68.45,arc=1500,fit=930);word('BÁRIBIR',540,1260,350,CR,68.87,r=-3,fit=900)
    # 8. ÁRI QARAI [BARA BER]
    scene(24,2,1,2,CR);t=K(24);put(photo('arm',760),640,830,t-.06,a='right',d=.3,w=.5)
    for i in range(3):put(sticker(arrow(300,170,(GR,DG,GR)[i])[:,::-1],0,.3),250-i*14,770+i*190,t+.25+.11*i,.9,18-4*i,'right',.5)
    word('ÁRI QARAI',540,215,320,DG,69.39,fit=920,r=-3);word('BARA BER',540,1320,330,BK,69.79,r=-2,fit=920)
    # 9. ÁRI QARAI [BARA BER] — дальше
    scene(27,2,0,-2,GR);t=K(27);put(pm(grid(DG)),540,1300,0,1,a='draw');put(photo('guitar',1110),500,880,t-.08,a='left',d=.34,w=.5)
    for i in range(3):put(sticker(arrow(300,170,(CR,BK,CR)[i]),0,.3),905,780+i*170,t+.3+.11*i,.8,-4+3*i,'left',.5)
    word('ÁRI QARAI',540,210,310,CR,70.73,fit=900,r=2);word('BARA BER',540,1320,320,CR,71.13,r=-2,fit=940)
    # 10. TÚRIŃ QURYSYN [QARABET]
    scene(30,3,0,2,BK);t=K(30);put(clipwin(1799,t,1300,560,.45,(6,34,18),(150,236,176),1.05),540,690,t-.5,1,4,'draw',d=.1);put(sticker(face(560,YL),10,.5),540,690,t,1,-6,'pop',1.2,d=.26)
    word('TÚRIŃ',330,215,270,CR,72.03,r=-3);word('QURYSYN',640,390,210,CR,72.35,r=-3);word('QARABET',540,1190,350,RD,72.68,r=-3,fit=930)
    # 11. BÁRIŃ TÚRIŃ [BIRYŃǴAI] Ai!
    scene(33,3,1,-2,CR);t=K(33);put(rect(1500,420,GR),540,640,t-.5,1,0,'draw',d=.1)
    for i in range(3):put(sticker(face(300,YL),9,.45),200+340*i,640,73.36+.17*i,1,(-6,4,-3)[i],'pop',1.,e=74.2);put(sticker(face(300,YL,True),9,.45),200+340*i,640,74.2,1.04,(-6,4,-3)[i],'draw',2.2)
    word('BÁRIŃ TÚRIŃ',540,275,270,DG,73.36,fit=930);word('BIRYŃǴAI',540,990,310,BK,73.86,fit=930);word('Ai!',540,1260,430,RD,74.32,r=-7)
    # 12. SÚMIREI [ÚIGE QAIT]
    scene(37,3,2,2,GR);t=K(37);put(pm(grid(DG)),540,1310,0,1,a='draw');put(photo('tee',1150),330,930,t-.08,a='left',d=.32,w=.5);put(sticker(house(),9,.45),815,735,75.72,.86,3,'pop',.6);put(sticker(arrow(300,170,RD),0,.35),650,560,75.84,.72,24,'left',.6)
    word('SÚMIREI',540,220,310,CR,75.12,fit=900,r=-3);word('ÚIGE',800,1120,225,CR,75.84,r=-3);word('QAIT',790,1320,290,BK,76.02,r=-3)
    # 13. SUMYRAI
    scene(39.5,4,2,-2,BK);t=K(39.5);put(rect(1600,520,GR),540,790,t-.5,1,-6,'draw',d=.1);put(person(2103,t,960,.04,1,.14,.86),540,1010,t-.06,1,0,'up',d=.3)
    for i in range(6):g=.25-i*.33;put(pm(pil(150,30,lambda d,q:d.rounded_rectangle((0,0,150*q-1,30*q-1),15*q,fill=YL+(255,)))),930+90*np.cos(g),640+150*np.sin(g)-60,t+.1+.04*i,.8,np.degrees(g),'pop',1.5)
    word('SUMYRAI',540,265,350,CR,76.24,arc=1500,fit=900)
    # 14. имя — строчка без титров
    scene(42,4,1,0,GR,1.0,1.06);t=K(42);word('DARKHAN',540,190,370,CR,t+.02,fit=930);put(frame(f'{D}/dj/mural.jpg',600,700),400,790,t+.05,1,-4,'drop',.3,d=.34);put(photo('stage',1000),800,930,K(43),a='right',d=.32,w=.4)
    word('JUZZ',540,1255,440,BK,K(44),r=-3,track=10);put(pm(heart(300,RD)),900,1290,K(45.5),.52,10,'pop',1.5)
def build_wide():
    """та же раскадровка для 4:3"""
    R=np.random.default_rng(4);G=lambda:put(pm(grid(DG,2000,460)),720,920,0,1,a='draw')
    scene(0,0,0,-2,GR);G();put(photo('katana',1040),1120,560,K(0)-.06,a='up',d=.34,w=.5);put(pm(curve(230,210,CR)),735,915,K(.9),.8,14,'pop',.6);word('darkhan juzz',400,975,96,CR,K(.5),r=-3)
    word('SOL',350,210,330,CR,59.32,r=-4);word('QOLDA',450,470,290,CR,59.56,r=-4,fit=700);word('KASTET',460,740,310,BK,59.88,r=-4,fit=760)
    scene(4,1,0,2,CR);t=K(4);ph=pil(560,960,lambda d,q:(d.rounded_rectangle((0,0,560*q-1,960*q-1),70*q,fill=BK+(255,)),d.rounded_rectangle((22*q,22*q,538*q,938*q),52*q,fill=GR+(255,))));put(sticker(ph,0,.5),1050,540,t-.1,a='up',d=.3,w=.3)
    m=photo('mic',830,0)[46:-46,46:-46];v=np.zeros((916,516,4),np.float32);x0=(m.shape[1]-516)//2+10;v[-830:]=m[:,x0:x0+516];v*=pil(516,916,lambda d,q:d.rounded_rectangle((0,0,516*q-1,916*q-1),52*q,fill=(255,)*4))[...,3:]/255.;put(v,1050,540,t-.1,a='up',d=.3,w=.3)
    put(pm(pil(560,960,lambda d,q:(d.rounded_rectangle((200*q,44*q,360*q,74*q),15*q,fill=BK+(255,)),d.rounded_rectangle((60*q,876*q,500*q,888*q),6*q,fill=CR+(255,)),d.rounded_rectangle((60*q,876*q,310*q,888*q),6*q,fill=RD+(255,)),d.ellipse((296*q,866*q,328*q,898*q),fill=RD+(255,))))),1050,540,t+.05,a='fade')
    put(pm(finder(700,860)),390,520,60.72,a='draw');word('REC',200,185,64,BK,60.78,st=.02);put(pm(pil(44,44,lambda d,q:d.ellipse((2*q,2*q,42*q,42*q),fill=RD+(255,)))),112,190,60.78,a='pop')
    word('JESTKII',390,420,280,DG,60.44,fit=560);word('CONTENT',390,670,340,RD,60.78,fit=600)
    scene(7,1,1,-2,BK);t=K(7);put(clipwin(1983,t,1760,660,.5,(8,40,22),(206,250,214)),720,540,t-.5,1,-3,'draw',d=.1)
    for i in range(22):c=(GR,CR)[i%2];a=pil(54,54,(lambda c:lambda d,q:d.rectangle((6*q,16*q,48*q,36*q),fill=c+(255,)))(c));put(pm(a),R.uniform(20,1420),R.uniform(40,1040),t+.05+.02*i,R.uniform(.35,.8),R.uniform(0,180),'drop',2.5,d=.45)
    word('SOSKA',520,180,310,CR,61.78,line=7,r=-3,fit=860);word('BANKET',860,900,340,GR,62.10,r=-3,fit=1020)
    scene(10,0,1,3,GR);p=sticker(pack(7),0,.45);nb=sticker(note(),0,.3)
    for i in range(14):put(nb,R.uniform(60,1380),(R.uniform(30,170) if i%2 else R.uniform(940,1050)),K(10)+.05+.08*i,R.uniform(.42,.65),R.uniform(-60,60),'drop',1.,d=.4)
    put(p,385,430,63.05,1.35,-7,'drop',.5);put(p,1040,500,63.49,1.35,6,'drop',.5);word('ПАЧКА',390,690,290,CR,63.11,r=-7,fit=600);word('ПАЧКА',1035,780,310,BK,63.55,r=5,fit=640)
    scene(14,0,2,-2,CR);t=K(14);put(pm(grid(GR,2000,460)),720,920,0,1,a='draw');a=cv2.cvtColor(cv2.imread(f'{D}/dj/jacket.png',-1),cv2.COLOR_BGRA2RGBA);a=cv2.resize(a,(int(a.shape[1]*940/a.shape[0]),940),interpolation=cv2.INTER_AREA)
    for i in(3,2,1):g=a.copy();g[...,:3]=(GR,(120,206,150),(176,226,192))[i-1];put(pm(g),760-i*95,570,t+.1+.07*(3-i),1,-2*i,'left',.4,d=.25)
    put(photo('jacket',940),790,570,t-.08,a='left',d=.3,w=.6);word('QATSHY',340,215,270,DG,64.91,r=-5,fit=560);word('QATSHY',1210,270,230,BK,65.20,r=5,fit=400);word('DAKE',310,860,320,RD,65.57,r=-4,fit=480);word('DAKE',1140,850,340,BK,66.01,r=3,fit=500)
    scene(18,1,2,2,BK);t=K(18);put(rect(2000,390,GR),720,500,t-.5,1,-4,'draw',d=.1);put(ecg,640,490,t,1,-4,'draw');put(photo('stage',1000),1080,600,t-.06,a='up',d=.32,w=.5)
    word('Tamyrdaǵy',430,170,250,CR,66.69,fit=720,r=-2);word('QANYM',360,760,300,RD,67.23,r=-3,fit=560);word('+QARATER',430,965,250,CR,67.57,r=-3,fit=720)
    scene(22,2,2,-3,GR);t=K(22);put(photo('mic',1040),1040,590,t-.1,a='up',d=.3,w=.5)
    for i,(x,y,s) in enumerate(((1098,306,230),(1340,250,190),(470,560,120))):put(pm(spark(s*2,(255,255,250) if i<2 else CR)),x,y,t+.06+.05*i,.5,8*i,'pop',5,d=.16)
    word('Jyltyraqqa',365,230,260,CR,68.45,r=-5,fit=570);word('BÁRIBIR',470,900,330,CR,68.87,r=-3,fit=820)
    scene(24,2,1,2,CR);t=K(24);put(photo('arm',820),990,700,t-.06,a='right',d=.3,w=.5)
    for i in range(3):put(pm(chev(130,210,(DG,GR,(140,210,168))[i])[:,::-1]),130+i*115,560,t+.45-.10*i,1,0,'right')
    word('ÁRI QARAI',640,200,270,DG,69.39,fit=980,r=-2);word('BARA BER',470,950,290,BK,69.79,r=-2,fit=800)
    scene(27,2,0,-2,GR);t=K(27);G();put(photo('guitar',1030),470,600,t-.08,a='left',d=.34,w=.5)
    for i in range(3):put(pm(chev(120,190,(CR,CR,CR)[i])),960+i*105,570,t+.3+.10*i,1,0,'left')
    word('ÁRI QARAI',1060,300,280,CR,70.73,fit=640,r=2);word('BARA BER',1060,830,290,BK,71.13,r=-2,fit=640)
    scene(30,3,0,2,BK);t=K(30);put(clipwin(1799,t,1900,1400,.45,(5,24,14),(128,222,160),1.05),720,540,t-.5,1,0,'draw',d=.1);put(pm(shade(1900,1400)),720,540,t-.5,a='draw',d=.1)
    word('TÚRIŃ',360,230,290,CR,72.03);word('QURYSYN',470,490,290,CR,72.35,fit=780);word('QARABET',560,820,400,RD,72.68,fit=980)
    scene(33,3,1,-2,CR);t=K(33);put(clipwin(721,t,2000,520,.5,(6,30,16),(222,250,228),1.3),720,530,t-.5,1,0,'draw',d=.1)
    word('BÁRIŃ TÚRIŃ',720,165,250,DG,73.36,fit=1100);word('BIRYŃǴAI',560,915,300,BK,73.86,fit=880);word('Ai!',1210,880,360,RD,74.32,r=-4)
    scene(37,3,2,2,GR);t=K(37);G();put(photo('tee',1040),330,610,t-.08,a='left',d=.32,w=.5);[put(pm(chev(110,170,CR)[:,::-1]),760+i*100,480,75.80-.06*i,1,0,'right') for i in range(3)]
    word('SÚMIREI',970,210,300,CR,75.12,fit=800,r=-3);word('ÚIGE',840,790,300,CR,75.84,r=-3);word('QAIT',1190,790,300,BK,76.02,r=-3)
    scene(39.5,4,2,-2,BK);t=K(39.5);put(rect(2000,420,GR),720,600,t-.5,1,-5,'draw',d=.1);put(person(2103,t,860),740,710,t-.06,1,0,'up',d=.3)
    put(waves,1215,470,t+.05,a='draw')
    word('SUMYRAI',700,195,330,CR,76.24,arc=2200,fit=1000)
    scene(42,4,1,0,GR,1.0,1.05);t=K(42);put(frame(f'{D}/dj/mural.jpg',540,640),1120,510,t+.05,1,3,'drop',.3,d=.34);put(photo('stage',880),860,650,K(43),a='up',d=.32,w=.4)
    word('DARKHAN',360,270,300,CR,t+.02,fit=570,r=-3);word('JUZZ',350,620,430,BK,K(44),r=-3,fit=560);put(rect(520,12,CR),350,850,K(45.5),1,-3,'left')
# ---------- камера ----------
PRE,POST=.25,.10
def cam(t):
    i=max([k for k,s in enumerate(S) if s['t']-PRE<=t] or [0]);f=lambda k:(lambda s,e:np.array([s['x']+10*np.sin((t-s['t'])*.9),s['y']-14*np.clip((t-s['t'])/2,-1,2),s['r']+1.1*(t-s['t'])*(1 if k%2 else -1)*.5,s['z'][0]+(s['z'][1]-s['z'][0])*np.clip((t-s['t'])/max(.5,e-s['t']),0,1)]))(S[k],S[k+1]['t'] if k+1<len(S) else T1)
    c=f(i);u=(t-S[i]['t']+PRE)/(PRE+POST)
    if i and u<1:v=u*u*u*(u*(u*6-15)+10);p=f(i-1);c=p*(1-v)+c*v;c[3]*=1-.14*np.sin(np.pi*v)
    q=(t-T0)/BEAT;c[3]*=1+.010*np.exp(-(q%1)*5)*(1 if int(q)%2==0 else .4);return c
def cmat(c):a=np.radians(c[2]);s=c[3];R=s*np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);o=np.array([W/2,H/2])-R@c[:2];return np.hstack([R,o[:,None]])
def tile():
    """мятая бумага, бесшовная плитка 1024"""
    n=1024;r=np.random.default_rng(3);g=np.ones((n,n),np.float32)
    w=lambda a,s:cv2.GaussianBlur(np.tile(a.astype(np.float32),(3,3)),(0,0),s)[n:2*n,n:2*n];nz=lambda s:(lambda q:q/q.std())(w(r.normal(size=(n,n)),s));y,x=np.mgrid[:n,:n].astype(np.float32);x=x+nz(38)*26+nz(9)*3;y=y+nz(38)*26+nz(9)*3;cr=0
    for q,am in((34,1.),(130,.6)):      # складки двух размеров, изломанные шумом
        P=r.uniform(0,n,(q,2));d1=np.full((n,n),9e9,np.float32);d2=d1.copy();ix=np.zeros((n,n),int)
        for k,(a,b) in enumerate(P):dx=np.abs((x-a+n/2)%n-n/2);dy=np.abs((y-b+n/2)%n-n/2);d=np.hypot(dx,dy*1.5);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));ix=np.where(m,k,ix);d1=np.where(m,d,d1)
        th=r.uniform(0,6.28,q);dx=(x-P[ix,0]+n/2)%n-n/2;dy=(y-P[ix,1]+n/2)%n-n/2;sl=(dx*np.cos(th[ix])+dy*np.sin(th[ix]))/(d2+20);cr=cr+am*(np.clip(sl,-1,1)*.10+r.normal(size=q)[ix]*.018)
    return w(cr,1.3),w(r.normal(size=(n,n)),.8)*.016
def bg(M):
    """листы бумаги с неровным краем: у каждой сцены свой цвет"""
    im=np.full((H,W,3),BK,np.float32);st=np.zeros((H,W),np.float32)
    for k,s in enumerate(S):
        r=np.random.default_rng(k+50);a=s['x']-SX/2;b=s['y']-SY/2;E=lambda n:r.normal(size=n)*5;n=9;u=np.linspace(0,1,n);P=np.concatenate([np.stack([a+SX*u,b+E(n)],1),np.stack([a+SX+E(n),b+SY*u],1),np.stack([a+SX*(1-u),b+SY+E(n)],1),np.stack([a+E(n),b+SY*(1-u)],1)]);P=P@M[:,:2].T+M[:,2]
        if P[:,0].max()<0 or P[:,1].max()<0 or P[:,0].min()>W or P[:,1].min()>H:continue
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(P*16)],255,cv2.LINE_AA,4);m=(m/255.).astype(np.float32);im=im*(1-m[...,None])+np.float32(s['c'])*m[...,None];st=st*(1-m)+m*{GR:1.,CR:.28,BK:.9}[s['c']]
    c,f=(cv2.warpAffine(q,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP) for q in TL);return im*(1+c*st*1.5+f)[...,None]
def draw(t,tc):
    M=cmat(cam(tc));im=bg(M);ca=np.linalg.norm(M[:,0])
    for l in L:
        s=S[l['sc']]
        if t<s['t']-PRE-.1 or (l['sc']+1<len(S) and t>S[l['sc']+1]['t']+POST+.05):continue
        p=affine(l,t)
        if p is None:continue
        x,y,k,r,al=p;a=(IMG(l,t) if callable(l['im']) else l['im']);h,w=a.shape[:2];g=np.radians(r);A=k*np.array([[np.cos(g),-np.sin(g)],[np.sin(g),np.cos(g)]]);A=M[:,:2]@A;o=M[:,:2]@np.array([x,y])+M[:,2]-A@np.array([w/2,h/2])
        C=np.array([[0,0],[w,0],[w,h],[0,h]])@A.T+o;x0,y0=np.floor(C.min(0)).astype(int)-1;x1,y1=np.ceil(C.max(0)).astype(int)+1;x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
        if x1-x0<2 or y1-y0<2:continue
        v=cv2.warpAffine(a,np.float32([[A[0,0],A[0,1],o[0]-x0],[A[1,0],A[1,1],o[1]-y0]]),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)*al;R=im[y0:y1,x0:x1];R*=1-v[...,3:]/255.;R+=v[...,:3]
    return im
_c={}
def IMG(l,t):
    k=(l['seed'],int(round(t*FPS*2)))
    if k not in _c:_c.clear() if len(_c)>8 else None;_c[k]=l['im'](t)
    return _c[k]
def render(g):
    t=T0+g/FPS;a,b=cam(t-.5/FPS),cam(t+.5/FPS);v=np.hypot(*(a-b)[:2])*a[3];n=int(min(9,1+v/22));im=sum(draw(t,t+(k/n-.5*(n-1)/n)/FPS*.8) for k in range(n))/n   # смаз только на перелётах
    r=np.random.default_rng(g//2);im+=cv2.resize(r.normal(size=(H//2,W//2)).astype(np.float32),(W,H))[...,None]*3.2
    return np.clip(im*(1 if WIDE else np.clip((T1-t)/.22,0,1)),0,255).astype(np.uint8)
def sound(out_):
    """партия + мягкие низкие переходы: пик каждого ровно на доле"""
    from scipy.io import wavfile
    from scipy.signal import butter,sosfiltfilt,fftconvolve
    sr,a=wavfile.read(D+'/full.wav');i0=int(T0*sr);n=int(N/FPS*sr);x=a[i0:i0+n].astype(float)/32768;r=np.random.default_rng(5);fx=np.zeros((n+3*sr,2));dk=np.ones(n)
    bp=lambda l,h,y:sosfiltfilt(butter(2,[l,h],'bandpass',fs=sr,output='sos'),y)
    def whoosh(up,dn,pan):
        m=int((up+dn)*sr);t=np.arange(m)/sr-up;e=np.where(t<0,np.clip(1+t/up,0,1)**2.4,np.exp(-np.clip(t,0,9)*(3.4/dn)))*np.clip((m-np.arange(m))/(.05*sr),0,1);A,B=(bp(*q,r.normal(size=m)) for q in((130,450),(400,1700)));y=(A/A.std()*.6+B/B.std()*.5*np.clip(1+t/up,0,1))*e;p=np.clip((t+up)/(up+dn),0,1);p=p if pan>0 else 1-p;return np.stack([y*np.sqrt(1-.75*p),y*np.sqrt(.25+.75*p)],1)*.17
    def boom(g=1.,d=.4):t=np.arange(int(.9*sr))/sr;p=2*np.pi*np.cumsum(82.4*(1+.9*np.exp(-t*38)))/sr;y=(np.sin(p)*np.exp(-t/d*3)+.45*np.sin(2*p)*np.exp(-t/d*6)+.2*np.sin(4*p)*np.exp(-t/d*14))*np.clip(t/.003,0,1);return np.stack([y,y],1)*.36*g
    def tok(f,g=1.):t=np.arange(int(.16*sr))/sr;y=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*60))*np.exp(-t*34)*np.clip(t/.002,0,1);return np.stack([y,y],1)*.13*g     # деревянный щелчок под наклейку
    def add(y,t,g=1.):
        i=int((t-T0)*sr)
        if i<0:y=y[-i:];i=0
        y=y[:len(fx)-i];fx[i:i+len(y)]+=y*g
    for k,s in enumerate(S):
        if k:add(whoosh(.30,.26,1 if k%2 else -1),s['t']-.30)
        add(boom(1. if k%2==0 else .8),s['t']);i=max(0,int((s['t']-T0-.02)*sr));m=int(.35*sr);w=1-.18*np.hanning(2*m)[m:];dk[i:i+m]=np.minimum(dk[i:i+m],w[:len(dk[i:i+m])])
    for j,(b,f) in enumerate(((2,659),(5,831),(8,988),(11,831),(13,988),(15,659),(16,831),(20,988),(23,1319),(25,831),(28,988),(31,659),(34,831),(35,1319),(38.5,831),(43,659),(44,988),(45.5,1319))):add(tok(f),K(b))
    m=int(1.1*sr);ir=np.stack([bp(150,2200,r.normal(size=m))*np.exp(-np.arange(m)/sr*5) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));fx+=.25*np.stack([fftconvolve(fx[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1);fx*=.68
    if WIDE:np.save(out_,fx[:n+sr].astype(np.float32));return      # только эффекты: сводит join.py
    y=x*dk[:,None]+fx[:n];y[:int(.008*sr)]*=np.linspace(0,1,int(.008*sr))[:,None];f=int(.45*sr);y[-f:]*=np.linspace(1,0,f)[:,None];print('peak',np.abs(y).max(),'fx/music dB',20*np.log10(fx[:n].std()/x.std()));y=np.where(np.abs(y)>.8,np.sign(y)*(.8+.17*np.tanh((np.abs(y)-.8)/.17)),y);wavfile.write(out_,sr,(y*32767).astype(np.int16))
if __name__=='__main__':
    O,a=sys.argv[2:4];(build_wide if WIDE else build)()
    if O=='sound':sound(a);sys.exit()
    TL=tile();os.makedirs(O,exist_ok=True);fr=list(range(N)) if a=='all' else [int((float(v)-T0)*FPS) for v in a.split(',')]
    if len(sys.argv)>4:s,r=map(int,sys.argv[4].split('/'));n=-(-len(fr)//s);fr=fr[r*n:(r+1)*n]
    for g in fr:cv2.imwrite(f'{O}/{g:04d}.jpg',cv2.cvtColor(render(g),cv2.COLOR_RGB2BGR),[1,95])
