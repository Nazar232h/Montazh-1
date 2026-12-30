import cv2,numpy as np,json,os,sys,subprocess
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H,FPS,N=1080,1920,30,1008
T=json.load(open('track.json'))
LUM=json.load(open('lum.json'))
HW=json.load(open('headw.json')) if os.path.exists('headw.json') else {}
OFF={1:-.94,2:14.41,3:-3.80,4:19.83,5:-1.23}
WHITE,YEL,RED,GRN,PINK,BLUE,DK=(255,255,255),(255,226,92),(226,24,40),(176,255,170),(255,196,226),(30,80,235),(40,16,60)
F=dict(m='MontserratAlternates-SemiBold',mi='MontserratAlternates-SemiBoldItalic',b='MontserratAlternates-ExtraBold',t='MontserratAlternates-Medium',s='Pacifico-Regular',l='Lobster-Regular',h='BadScript-Regular',c='Caveat',o='Oswald',g='GreatVibes-Regular',y='YesevaOne-Regular',x='FiraXC',r='SourceSerif4')
CREAM=(255,244,200)
# shot: start,end (beats = 1/3 s), clip, offset, bg, scale, face-x, face-y, enter, extras
S=[
(0,6,5,-16.3,'kust',1.30,540,980,'up',{}),
(6,10,5,None,'kust2',1.30,540,960,'left',{}),
(10,14,1,None,'cabin',1.38,560,960,'right',{}),
(14,18,3,None,'masl',1.28,540,960,'pop',{}),
(18,22,5,None,'road',1.36,540,960,'up',{'deer':-1}),
(22,26,3,None,'kust',1.42,540,1000,'pop',{}),
(26,30,1,None,'kust2',1.38,560,960,'left',{'echo':'lo'}),
(30,34,3,None,'cabin',1.30,540,960,'right',{}),
(34,38,5,None,'masl',1.30,540,980,'pop',{}),
(38,42,2,12.68,'road',1.75,540,980,'up',{}),
(42,46,5,None,'kust2',1.32,540,980,'right',{'echo':'hi'}),
(46,50,5,None,'cabin',1.22,540,1060,'pop',{}),
(50,54,5,None,'kust',1.30,540,980,'left',{'echo':'hi'}),
(54,58,1,8.3,'road',1.34,560,960,'right',{'deer':-1}),
(58,62,2,3.58,'road',1.75,540,980,'pop',{}),
(62,66,2,None,'kust2',1.75,540,980,'left',{}),
(66,70,4,None,'kust',1.70,540,1000,'right',{'echo':'lo'}),
(70,74,4,None,'night',1.70,540,1000,'pop',{'snow':1}),
(74,78,2,None,'night3',1.65,540,980,'up',{'deer':1}),
(78,82,4,None,'night2',1.70,540,1000,'left',{'echo':'lo'}),
(82,86,2,None,'night',1.65,540,980,'right',{'deer':-1,'dy':900}),
(86,90,4,None,'night3',1.70,540,1000,'pop',{'echo':'lo'}),
(90,94,4,None,'night2',1.80,540,1000,'pop',{}),
(94,101,4,None,'kust',1.70,540,1000,'up',{'echo':'lo','snow':1}),
]
# text: t_in, t_out, x, y (centre), size, font, colour, string, opts
X=[
(.15,1.95,540,330,150,'s','frost','Жаңа жыл',{'an':'wipe'}),(.7,1.95,540,500,120,'b',RED,'2027',{'ol':9,'an':'pop'}),
(2.0,3.3,400,360,190,'b',RED,'aahh',{'ol':10,'rot':10,'an':'pop'}),(2.95,3.3,745,1500,150,'b',RED,'әне',{'ol':9,'rot':-12,'an':'pop'}),
(3.4,4.65,400,330,84,'m',WHITE,'қайсы',{}),(3.98,4.65,600,450,200,'l',YEL,'кәне?',{'an':'wipe','rot':4}),
(4.72,5.98,280,1440,62,'m',WHITE,'бізге',{}),(4.96,5.98,560,1460,150,'h',WHITE,'қарап',{'an':'wipe','bold':3}),(5.4,5.98,800,1560,62,'mi',WHITE,'отыр',{}),
(6.0,7.3,360,1360,74,'m',WHITE,'көрмей',{}),(6.3,7.3,560,1470,96,'m',WHITE,'тұрсың',{'box':BLUE}),(6.64,7.3,760,1580,120,'s',YEL,'ба не?',{'an':'wipe'}),
(7.33,8.63,540,330,230,'b',YEL,'aaaa',{'rot':-6,'back':1,'sh':1}),(7.86,8.63,540,1500,190,'s',WHITE,'сәлем',{'an':'wipe','rot':6}),
(8.67,9.98,540,320,140,'l',YEL,'көңіл-күйің',{'an':'wipe'}),(9.44,9.98,700,450,80,'m',WHITE,'қалай?',{}),
(10.02,11.3,330,1430,92,'r',WHITE,'әсе',{}),(10.36,11.3,540,1430,92,'r',WHITE,'сенің',{}),(10.7,11.3,560,1570,150,'s',PINK,'бақытты',{'an':'wipe'}),
(11.35,12.6,540,1500,82,'m',WHITE,'болғаныңды',{'box':RED}),(11.98,12.6,690,1630,150,'h',WHITE,'қалай',{'an':'wipe','bold':3}),
(12.68,13.98,400,330,130,'b',GRN,'(alem-мен)',{'an':'rise'}),(13.2,13.98,520,460,72,'m',WHITE,'бірге',{}),(13.6,13.98,730,460,72,'mi',WHITE,'бол,',{}),
(14.02,15.3,350,1420,70,'m',WHITE,'күнде',{}),(14.28,15.3,610,1420,70,'mi',WHITE,'сен де',{}),(14.6,15.3,540,1580,210,'l',YEL,'тойла',{'an':'wipe','circ':1}),
(15.35,16.63,540,330,150,'s',WHITE,'арманыңа',{'an':'wipe'}),(15.98,16.63,760,470,104,'r',WHITE,'қарай',{}),
(16.68,17.97,300,1455,66,'m',WHITE,'шығар',{}),(16.8,17.97,540,1570,190,'x',CREAM,'ШАБЫТЫҢДЫ',{'an':'rise'}),(17.26,17.97,770,1690,66,'mi',WHITE,'бойда',{}),
(18.02,19.3,370,320,210,'g',YEL,'Ойна',{'an':'wipe','bold':3}),(18.7,19.3,660,455,110,'b',WHITE,'[bala-дай]',{'an':'rise'}),
(19.38,20.63,540,1370,150,'s',PINK,'күлімде',{'an':'wipe'}),(20.1,20.63,650,1500,90,'m',WHITE,'мойыма!',{'box':BLUE}),
(20.75,21.97,330,300,220,'x',CREAM,'АЗ-АҚ',{'an':'rise'}),(21.3,21.97,610,400,72,'m',WHITE,'уақыт',{}),(21.66,21.97,740,480,72,'mi',WHITE,'қалды',{}),
(22.02,23.3,540,320,160,'l',RED,'мерекеге',{'an':'wipe','ol':8}),(22.6,23.3,660,460,72,'m',WHITE,'сондықтан',{}),
(23.4,24.63,540,320,250,'x',CREAM,'ДЕРЕУ',{'an':'rise'}),(23.96,24.63,600,460,92,'r',WHITE,'дайындал,',{'glow':1}),
(24.75,25.97,350,340,92,'r',WHITE,'бәріне',{'glow':1}),(25.2,25.97,620,440,190,'s',YEL,'үлгер!',{'an':'wipe'}),
(26.02,27.3,540,330,180,'s','frost','сиқырға',{'an':'wipe'}),
(27.35,28.63,300,330,92,'r',WHITE,'толы',{'glow':1}),(27.62,28.63,560,430,150,'l',PINK,'ғажайып',{'an':'wipe'}),(28.05,28.63,750,550,92,'r',WHITE,'күндер',{'glow':1}),
(28.7,29.98,540,350,230,'b',WHITE,'БІРГЕ',{'back':1,'glow':1,'an':'pop'}),
(30.0,31.3,330,330,170,'b',YEL,'БОЛ',{'sh':1,'an':'pop'}),(30.5,31.3,620,480,140,'b',YEL,'БІЗБЕН',{'sh':1,'an':'pop'}),
(31.35,33.7,540,340,220,'s','frost','бірге!',{'an':'wipe'}),(32.0,33.7,540,520,54,'m',WHITE,'Жаңа жыл құтты болсын',{'box':RED}),
]
ease=lambda u:1-(1-np.clip(u,0,1))**3
def back(u):u=np.clip(u,0,1);return 1+2.4*(u-1)**3+1.4*(u-1)**2
def over(dst,src,x,y,op=1.):       # premultiplied float src
    h,w=src.shape[:2];x,y=int(round(x)),int(round(y));a,b,c,d=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if c<=a or d<=b:return
    s=src[b-y:d-y,a-x:c-x];r=dst[b:d,a:c];r*=1-s[...,3:]*op;r+=s[...,:3]*op
pm=lambda a:np.dstack([a[...,:3].astype(np.float32)*(a[...,3:]/255.),a[...,3].astype(np.float32)/255]).astype(np.float32)
FRAME=pm(cv2.imread('A_frame.png',-1));HAT=pm(cv2.imread('A_hat.png',-1))
_s=cv2.GaussianBlur(np.pad(FRAME[96:-96,96:-96,3]*0,96,constant_values=1),(0,0),22)[...,None];FSH=1-.55*_s
@lru_cache(12)
def bgim(n):return cv2.GaussianBlur(cv2.imread(f'A_bg_{n}.jpg'),(0,0),1.6)
@lru_cache(None)
def word(s,font,size,col,ol,box,glow,sh,bold,rot):
    ft=ImageFont.truetype(f'fonts/{F[font]}.ttf',size)
    if font in'co':ft.set_variation_by_axes([700])
    if font=='r':ft.set_variation_by_axes([560,60])
    P=60;b=ft.getbbox(s,stroke_width=bold);w,h=b[2]-b[0]+2*P,b[3]-b[1]+2*P
    m=Image.new('L',(w,h));ImageDraw.Draw(m).text((P-b[0],P-b[1]),s,font=ft,fill=255,stroke_width=bold,stroke_fill=255);m=np.asarray(m,np.float32)/255
    A=np.zeros((h,w,4),np.float32)
    def put(mask,c):
        k=mask[...,None];A[:]=A*(1-k);A[...,:3]+=k*np.array(c[::-1],np.float32);A[...,3]+=mask
    if box:
        z=np.zeros((h,w),np.float32);cv2.rectangle(z,(P-22,P-16),(w-P+22,h-P+16),1,-1);put(cv2.GaussianBlur(z,(0,0),12)*.35,DK);put(z,box)
    else:
        q=cv2.GaussianBlur(np.roll(m,5,0),(0,0),9);put(np.clip(q*1.5,0,.75),DK)
        if glow:put(np.clip(cv2.GaussianBlur(m,(0,0),16)*1.2,0,.7),(190,235,255))
    if ol:put(np.clip(cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(2,(2*ol+1,)*2)),(0,0),1.2),0,1),WHITE)
    if sh:
        for i in range(9,0,-1):put(np.roll(np.roll(m,i,0),i//2,1),(176,96,10))
    if col=='frost':
        put(np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),1.5),0,1),(110,150,222));put(m,(222,238,255))
        d=cv2.GaussianBlur(m,(0,0),3);g=np.clip((d-np.roll(d,6,0))*2.2,0,1)*m;put(g,WHITE);g=np.clip((d-np.roll(d,-6,0))*1.4,0,.6)*m;put(g,(128,168,232))
        r=np.random.default_rng(5);n=cv2.GaussianBlur((r.random((h,w))>.985).astype(np.float32)*6,(0,0),.9);put(np.clip(n,0,1)*m,WHITE)
    else:put(m,col)
    if rot:
        c=int(np.hypot(w,h))+4;M=cv2.getRotationMatrix2D((w/2,h/2),rot,1);M[:,2]+=[(c-w)/2,(c-h)/2];A=cv2.warpAffine(A,M,(c,c),flags=cv2.INTER_LINEAR)
    return A
def ellipse(dst,cx,cy,rx,ry,u):
    if u<=0:return
    z=np.zeros((H,W),np.uint8);e=np.linspace(0,4*np.pi*min(u,1),160);k=1+.07*np.sin(e*.5+.6)
    cv2.polylines(z,[np.int32(np.stack([cx+rx*k*np.cos(e-2.4),cy+ry*k*np.sin(e-2.4)],1)*8)],False,255,9,cv2.LINE_AA,3)
    k=z[...,None]/255.;dst*=1-k;dst+=k*np.array(BLUE[::-1])
def texts(im,t,back_):
    for a,b,x,y,sz,f,c,s,o in X:
        if not s or bool(o.get('back'))!=back_ or t<a or t>=b:continue
        A=word(s,f,sz,c,o.get('ol',0),o.get('box'),o.get('glow'),o.get('sh'),o.get('bold',0),o.get('rot',0));an=o.get('an','fade');u=(t-a)/.22;op=1.
        lim=836/max(1,A.shape[1]-120)
        if lim<1:A=cv2.resize(A,None,fx=lim,fy=lim,interpolation=cv2.INTER_AREA)
        h,w=A.shape[:2]
        if an=='wipe':
            v=ease((t-a)/.34);g=np.clip((v*(w+90)-np.arange(w))/80,0,1)[None,:,None];A=(A*g).astype(np.float32)
        elif an=='pop':
            z=max(.05,float(back(u)));A=cv2.resize(A,None,fx=z,fy=z);op=min(1,u*2)
        elif an=='rise':
            v=ease(u);dy=int((1-v)*(h-100));A=np.roll(A,dy,0).copy();A[:dy]=0;A[h-55:]=A[h-55:] if v>.98 else 0
        else:op=ease(u);y=y+14*(1-op)
        if b<33:op*=np.clip((b-t)/.08,0,1)
        h,w=A.shape[:2];q=w/2-60;x=np.clip(x,122+q,958-q) if q<418 else 540;over(im,A.astype(np.float32),x-w/2,y-h/2,float(op))
        if o.get('circ'):ellipse(im,x,y,min(w,800)/2-10,h/2-20,(t-a-.15)/.4)
R=np.random.default_rng(11);FL=[(R.uniform(0,W),R.uniform(0,H),R.uniform(.3,1),R.uniform(0,6.28)) for _ in range(230)]
def snow(im,t,front):
    L=np.zeros((H//2,W//2),np.float32)
    for i,(x,y,z,p) in enumerate(FL):
        if (z>.72)!=front:continue
        yy=(y+t*(130+z*330))%(H+40)-20;xx=(x+np.sin(t*1.3+p)*34*z)%W;r=(1.2+z*3.2) if not front else 3+(z-.72)*22
        cv2.circle(L,(int(xx*4),int(yy*4)),int(r*4),.9 if not front else .62,-1,cv2.LINE_AA,3)
    if front:L=cv2.GaussianBlur(L,(0,0),2.2)
    L=cv2.resize(L,(W,H))[...,None];im+= (255-im)*L*.85
def flake(sz,ang,soft):
    L=np.zeros((960,540),np.float32);c=np.array([270,480.])
    for k in range(6):
        a=ang+k*np.pi/3;d=np.array([np.cos(a),np.sin(a)]);cv2.line(L,tuple(np.int32(c)),tuple(np.int32(c+d*sz)),1,max(2,int(sz*.075)),cv2.LINE_AA)
        for q in(.35,.58,.8):
            for s in(-1,1):
                e=np.array([np.cos(a+s*.95),np.sin(a+s*.95)]);p=c+d*sz*q;cv2.line(L,tuple(np.int32(p)),tuple(np.int32(p+e*sz*.27*(1.2-q))),1,max(2,int(sz*.05)),cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(L,(0,0),soft),(W,H))[...,None]
KEYS={k:np.array(sorted(int(i) for i in v)) for k,v in T.items()}
@lru_cache(4000)
def face(k,n):   # smoothed landmarks: eyes mid, mouth mid, box w
    q=KEYS[str(k)];q=q[(np.abs(q-n)<=4)]
    if len(q)<2:
        q=KEYS[str(k)];j=np.abs(q-n).argmin();q=q[j:j+1]
    w=np.exp(-((q-n)/1.6)**2)+1e-9;v=np.array([T[str(k)][f'{i:04d}'] for i in q]);w=w*v[:,14];v=(v*w[:,None]).sum(0)/w.sum()
    return (v[4:6]+v[6:8])/2,(v[10:12]+v[12:14])/2,v[2],v[8:10],v[6:8]-v[4:6]
GR={1:(.80,(1.20,1.03,.96)),2:(.62,(1.22,1.05,.98)),3:(.80,(1.22,1.03,.95)),4:(.62,(1.22,1.05,.98)),5:(.78,(1.20,1.03,.96))}
HP={1:(1.47,0),2:(1.36,0),3:(1.45,0),4:(1.36,0),5:(1.47,0)}
def film(f,n):  # soft contrast, cool lifted shadows, natural warm skin, fine grain (BGR)
    l=f@np.array([.114,.587,.299],np.float32);l=l[...,None]
    f=l+(f-l)*np.array([.90,.90,.92],np.float32)                       # calmer, less orange
    f=f+(f-f*f)*(f-.40)*.75                                            # gentle S
    sh=(1-np.clip(l/.45,0,1))**1.5;hi=np.clip((l-.45)/.55,0,1)
    f=f+sh*np.array([.050,.036,.008],np.float32)+hi*np.array([-.055,.004,.022],np.float32)
    f=.030+f*.945                                                      # matte blacks / soft whites
    g=np.random.default_rng(n).normal(0,1,(f.shape[0]//2,f.shape[1]//2)).astype(np.float32);g=cv2.resize(g,(f.shape[1],f.shape[0]))
    return np.clip(f+(g*.020)[...,None]*(1-.5*l),0,1).astype(np.float32)
@lru_cache(8)
def cut(k,n,sc,head=False):  # graded person + hat, premultiplied, at scale, padded
    a=cv2.imread(f'm/{k}_{n:04d}.jpg');m=cv2.imread(f'm/{k}_{n:04d}a.png',0)
    if a is None or m is None:raise SystemExit(f'missing {k} {n}')
    g,wb=GR[k];q=[LUM[str(k)][f'{i:04d}'] for i in range(n-7,n+8) if f'{i:04d}' in LUM[str(k)]];lum=np.mean(q) if q else .4;g=float(np.clip(np.log(.66)/np.log(np.clip(lum,.05,.9)),.52,1.));f=(cv2.bilateralFilter(a,5,14,3)/255.).astype(np.float32)**g*np.array(wb,np.float32);f=film(np.clip(f,0,1),n)
    m=m.astype(np.float32)/255;m=np.clip((m-.38)/.34,0,1)
    nn,lb,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8));
    for i in range(1,nn):
        if st[i,4]<9000:m[lb==i]=0
    if head:   # head-only sticker: ellipse around face + hair, tapering at the neck
        e,mo,bw,no,ev=face(k,n);u=e-mo;fh=np.hypot(*u);u/=fh;yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]].astype(np.float32);c=e+u*fh*.15
        a1=(xx-c[0])*u[0]+(yy-c[1])*u[1];a2=(xx-c[0])*-u[1]+(yy-c[1])*u[0];f0=max(bw,fh*1.75)
        m=m*np.clip((1-np.hypot(np.where(a1<0,a1/(f0*1.12),a1/(f0*1.5)),a2/(f0*1.05)))*40,0,1)
        _,lb,st,_=cv2.connectedComponentsWithStats((m>.3).astype(np.uint8))
        if len(st)>1:m=m*(lb==1+st[1:,4].argmax())
    P=300
    im=cv2.resize(np.dstack([f*m[...,None]*255,m]).astype(np.float32),None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    im=np.clip(im,0,None);im[...,3]=np.minimum(im[...,3],1);b=cv2.GaussianBlur(im[...,:3],(0,0),2.2);im[...,:3]=np.clip(im[...,:3]*1.45-b*.45,0,255*im[...,3:])
    im=np.pad(im,((P,0),(0,0),(0,0)))
    e,mo,bw,no,ev=face(k,n);up=e-mo;fh=np.hypot(*up);up=up/fh;rt=np.array([-up[1],up[0]])
    if np.dot(rt,ev)<0:rt=-rt
    wm,hm=HP[k];yaw=np.dot(no-e,rt)/bw
    fw=max(bw,fh*1.75);hl,hr=HW[f'{k}_{n}'];c=e+up*fw*.40+rt*fw*(hr-hl)/2
    s=fw*float(np.clip((hl+hr)*1.10,1.12,1.62))*sc/530;ang=np.arctan2(up[0],-up[1]);co,si=np.cos(ang)*s,np.sin(ang)*s
    flip=-1 if yaw>.0 else 1;flip=1
    M=np.array([[co,-si*.9,0],[si,co*.9,0]],np.float32);cc=np.array([c[0]*sc,c[1]*sc+P]);M[:,2]=cc-M[:,:2]@np.array([450,655])
    h=cv2.warpAffine(HAT,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
    # soft shadow of brim on the forehead
    z=cv2.GaussianBlur(np.roll(h[...,3],int(10*sc),0),(0,0),9*sc)[...,None];im[...,:3]*=1-.45*z
    im=im*(1-h[...,3:]);im+=h
    return im
def sticker(k,n,sc,ol=13,col=(255,255,255),head=False):
    p=cut(k,n,sc,head);a=p[...,3];q=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    d=cv2.dilate((q>.45).astype(np.float32),cv2.getStructuringElement(2,(ol+1,ol+1)));d=cv2.GaussianBlur(d,(0,0),3);d=np.clip((d-.5)*3.2+.5,0,1)
    d=cv2.resize(d,(a.shape[1],a.shape[0]));o=np.zeros_like(p);o[...,:3]=np.array(col[::-1]);o[...,3]=1;o*=d[...,None];r=o*(1-p[...,3:])+p
    return r.astype(np.float32)
def crv(P,n=10,closed=False):
    P=np.array(P,np.float32);Q=P if closed else np.vstack([P[:1],P,P[-1:]]);o=[];L=len(Q)
    for i in (range(L) if closed else range(1,L-2)):
        a,b,c,d=Q[(i-1)%L],Q[i],Q[(i+1)%L],Q[(i+2)%L]
        for u in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(o+([] if closed else [P[-1]]))
BODY=[(0,1600),(34,860),(66,600),(92,450),(92,345),(128,265),(200,238),(272,284),(338,312),(368,345),(342,378),(272,388),(214,416),(194,480),(204,600),(240,860),(290,1600)]
ANT1=[(128,265),(112,195),(58,165),(30,100),(60,72),(84,132),(122,150),(104,72),(134,20),(164,62),(140,140),(160,205),(168,246)]
ANT2=[(186,240),(196,178),(246,156),(268,92),(306,96),(294,158),(240,190),(222,248)]
EAR=[(96,318),(44,282),(8,300),(38,342),(94,346)]
def deer(im,cx,cy,sc,t,u,flip):
    if u<=0:return
    w,h=int(560*sc),int(1700*sc);nod=5*np.sin(t*4.7)
    def tr(P,k):
        q=crv(P);q=q+np.stack([4*np.sin(t*5+q[:,1]*.02+k),3*np.sin(t*4.1+q[:,0]*.03+k)],1);d=np.clip((560-q[:,1])/320,0,1);q[:,0]+=nod*d*1.6;q[:,1]+=nod*d
        q=(q+[90,50])*sc
        if flip:q[:,0]=w-q[:,0]
        return q
    L=np.zeros((h,w),np.float32);Fm=np.zeros((h,w),np.float32);cut=lambda q:q[:max(2,int(len(q)*min(1,u)))]
    b=tr(BODY,0);cv2.fillPoly(Fm,[np.int32(b*8)],1.,cv2.LINE_AA,3)
    th=max(3,int(8*sc))
    for P,k in((BODY,0),(ANT1,1),(ANT2,2),(EAR,3)):cv2.polylines(L,[np.int32(cut(tr(P,k))*8)],False,1.,th,cv2.LINE_AA,3)
    e=tr([(222,306),(223,306)],0)[0];r=24*sc
    if u>.8:
        blink=(t%2.3)<.1
        cv2.ellipse(L,tuple(np.int32(e)),(int(r),int(r*(.15 if blink else 1))),0,0,360,1.,th-1,cv2.LINE_AA)
        if not blink:cv2.circle(L,tuple(np.int32(e+[(-7 if flip else 7)*sc,2*sc])),int(7*sc),1.,-1,cv2.LINE_AA)
        no=tr([(352,338),(353,338)],0)[0];cv2.circle(L,tuple(np.int32(no)),int(15*sc),1.,-1,cv2.LINE_AA)
    fl=.93+.07*np.sin(t*23);g1=cv2.GaussianBlur(L,(0,0),7*sc);g2=cv2.GaussianBlur(cv2.resize(L,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),7*sc);g2=cv2.resize(g2,(w,h))
    yy=np.linspace(0,1,h)[:,None,None];col=np.array([110,110,255.])*(1-yy)+np.array([200,70,255.])*yy
    x,y=int(cx-w/2),int(cy-430*sc);a,b2,c,d=max(0,x),max(0,y),min(W,x+w),min(H,y+h);sl=(slice(b2-y,d-y),slice(a-x,c-x));R0=im[b2:d,a:c]
    v=min(1,u)*fl;k=(Fm[sl][...,None]*.55*v);R0*=1-k;R0+=k*col[sl[0]]
    gl=np.clip((g1*1.1+g2*2.6)[sl][...,None]*v,0,1);R0+=(np.array([190,110,255.])-R0*.55)*gl*.72
    k=np.clip(L[sl][...,None]*fl,0,1);R0*=1-k;R0+=k*np.array([246,248,255.])
def render(i):
    t=i/FPS;b=t*3;sh=next(s for s in S if s[0]<=int(b+1e-6)<s[1]);b0,b1,k,off,bg,sc,fx,fy,ent,ex=sh;off=OFF[k] if off is None else off
    t0=b0/3;lt=t-t0;u=lt*3/(b1-b0);first=b0==0
    beat=(b/2)%1;pulse=np.exp(-beat*5)*.022
    # background
    B=bgim(bg);z=1.0+.05*u+pulse;kick=(1-ease(lt/.3))*(60 if not first else 0);dx={'left':-1,'right':1}.get(ent,0)*kick
    M=np.array([[z,0,W/2-620*z+dx+26*np.sin(b0)*(.5-u)],[0,z,H/2-1102*z]],np.float32);im=cv2.warpAffine(B,M,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if lt<.12 and not first:im=cv2.blur(im,(61,1) if ent in('left','right') else (1,61))
    snow(im,t,False);texts(im,t,True)
    n=int(round((t-off)*30000/1001));n=min(n,400) if k==4 else n;e=np.mean([face(k,int(round((t0+j*.12-off)*29.97)))[0] for j in range(int((b1-b0)/3/.12))],0)
    v=back(lt/.3) if not first else 1.
    ox=oy=0;zz=1+pulse
    if ent=='pop':zz*=.86+.14*v
    if ent=='up':oy=(1-v)*520
    if ent=='left':ox=-(1-v)*620
    if ent=='right':ox=(1-v)*620
    if ex.get('deer'):fx=540-ex['deer']*95
    st=sticker(k,n,sc);h,w=st.shape[:2]
    px=float(np.clip(fx-e[0]*sc,W-86-w+(-20),86+20));py=max(fy-e[1]*sc-300,H-60-h)
    late=[]
    if ex.get('echo'):
        for q,(sx,c) in enumerate(((-1,RED),(1,(255,196,40)))):
            uu=back((lt-.33-.12*q)/.3)
            if lt<.33+.12*q:continue
            A=cv2.resize(sticker(k,n,sc,17,c,True),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
            hx=face(k,n)[0][0]*sc*.5;hy=(face(k,n)[0][1]*sc+300)*.5;hi=ex['echo']=='hi';late.append((A,W/2+sx*285-hx,(470 if hi else 1560)-hy+(1-uu)*(-300 if hi else 400)+14*np.sin(t*9.42+q*2)))
    M=np.array([[zz,0,px*zz+(1-zz)*W/2+ox],[0,zz,py*zz+(1-zz)*H*.7+oy]],np.float32);st=cv2.warpAffine(st,M,(W,H),flags=cv2.INTER_LINEAR)
    if ex.get('deer'):
        dd=ex['deer'];deer(im,540+dd*285,ex.get('dy',860),.92,t,(lt-.05)/.45,dd>0)
        g=np.clip(1-np.abs(np.arange(W)-(540+dd*330))/620,0,1)**1.6*min(1,lt/.4);st[...,:3]+=(st[...,3:]*255-st[...,:3])*g[None,:,None]*np.array([.17,.06,.26])*(st[...,3:]>.5)
    # paper shadow
    q=cv2.resize(st[...,3],(W//4,H//4),interpolation=cv2.INTER_AREA);q=cv2.resize(cv2.GaussianBlur(np.roll(np.roll(q,5,0),4,1),(0,0),6),(W,H))[...,None]
    im*=1-.42*q;im*=1-st[...,3:];im+=st[...,:3]
    for A,x,y in late:over(im,A,x,y)
    texts(im,t,False);snow(im,t,True)
    # transitions
    if ex.get('snow') and lt<.4:
        a=1-lt/.4;im+=(255-im)*np.clip(flake(120+900*(1-a),1.2*lt*3,3+7*(1-a))*min(1,a*2.2),0,1)
    elif not first and lt<.1:im+=(255-im)*.38*(1-lt/.1)
    im*=FSH;im=im*(1-FRAME[...,3:])+FRAME[...,:3]
    # frame glints
    for j,(gx,gy) in enumerate(((66,66),(1014,66),(48,960),(1032,700),(66,1854),(1014,1854),(540,48))):
        a=max(0,np.sin(t*2.6+j*1.9))**14
        if a>.05:
            r=int(70*a);cv2.line(im,(gx-r,gy),(gx+r,gy),(225,248,255),3,cv2.LINE_AA);cv2.line(im,(gx,gy-r),(gx,gy+r),(225,248,255),3,cv2.LINE_AA);cv2.circle(im,(gx,gy),7,(255,255,255),-1,cv2.LINE_AA)
    if t<.25:im*=ease(t/.25)
    if t>33.3:im*=np.clip((33.62-t)/.3,0,1)
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':  # preview sheet: part/of, times
        ts=[float(x) for x in sys.argv[3:]]
        for t in ts:cv2.imwrite(f'pv/{t:06.2f}.jpg',cv2.resize(render(int(round(t*30))),(405,720),interpolation=cv2.INTER_AREA))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-threads','1','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(render(i).tobytes())
        p.stdin.close();p.wait()
