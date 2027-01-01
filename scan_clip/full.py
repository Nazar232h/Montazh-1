"""Полная версия (95 с) — весь материал целиком, перебивки только из самого материала.
python3 full.py <рабочая папка> <выход> <all | n,n> [доли/номер]   |   python3 full.py <рабочая папка> sound <выход.wav>"""
import sys,os;sys.dont_write_bytecode=True
import edit as E
from edit import *
CARD=np.full_like(CARD,255)                 # без рамок: вставки на весь кадр
DUR=2285;BEAT=60/135;PH0=.008
def sn(t):return PH0+BEAT*round((t-PH0)/BEAT*2)/2     # к ближайшей половине бита
# начало, конец, центр кадра (None = следить за человеком), стиль рисунка
SEG=[(0,1.17,.45,'rb1'),(1.17,8.38,.52,'ring'),(8.38,10.38,.50,'rays1'),(10.38,11.54,.50,'waves'),(11.54,13.5,.55,'stars'),
 (13.5,16.1,.53,'rb2'),(16.1,18.79,.53,'rays2'),(18.79,20.9,.50,'rb3'),(20.9,22.12,.50,'hatchM'),(22.12,25.5,.38,'waves'),(25.5,27.9,.47,'sun'),(27.9,28.75,.47,'hatchC'),
 (28.75,31.96,.50,'ring'),(31.96,34.2,.62,'prof1'),(34.2,36.79,.62,'prof2'),(36.79,37.96,.50,'waves'),(37.96,39.21,.50,'waves'),(39.21,40.67,.60,'rb4'),(40.67,42.67,.50,'dots'),
 (42.67,44.3,.52,'red'),(44.3,46.21,.52,'rb1'),(46.21,48.42,.45,'up'),(48.42,50.21,None,'hatchY'),(50.21,52.42,None,'rb3'),(52.42,54.62,.60,'rays1'),(54.62,56.83,.52,'dots'),(56.83,59.46,.55,'up'),
 (59.46,62.4,None,'rb2'),(62.4,65.2,None,'hatchP'),(65.2,67.9,None,'rays2'),(67.9,70.1,None,'rb4'),(70.1,72.3,None,'hatchO'),(72.3,74.75,None,'halo'),
 (74.75,76.5,.45,'waves'),(76.5,78.21,.55,'strings'),(78.21,80.46,.48,'rays1'),(80.46,83,.50,'stars'),(83,85.33,.50,'up'),(85.33,87.54,.55,'dots'),(87.54,89.08,.55,'sun2'),(89.08,92,None,'rb3'),(92,99,None,'rb1')]
HARD={s[0] for s in SEG}-{16.1,20.9,27.9,34.2,44.3,62.4,65.2,67.9,70.1,72.3,83,92}
MINT=(182,229,210);WPAP=(240,238,230);PNK=(246,190,212);YPAP=(246,226,150)
# перебивки: вид, номер такта, исходный кадр, центр, параметр; каждая длится ровно такт
BAR=4*BEAT;SLOW=.62                         # материал внутри вставок идёт медленнее, чтобы глаз успевал
CUTS=[(k,PH0+BAR*n,PH0+BAR*(n+1),f,c,p) for k,n,f,c,p in[
 ('thermo',4,1381,.52,0),('rib',12,1743,.52,0),('split',14,(541,249),(.30,.38),0),('strips',22,(1801,885,2105),.5,0),('xray',24,1887,.52,0),('thermo',45,2021,.50,0),('xray',49,1891,.50,0)]]
seg=lambda t:next(s for s in SEG if s[0]-.001<=t<s[1]-.001)
# текст, шрифт, кегль, x, y, цвет, с, по ; для перебивок — номер в CUTS
TXT=[('Ал, кеттік!','gv',250,110,900,CR,.15,1.17),
 ('бәріміз','bs',175,110,205,CR,1.4,3.95),('[бір жерде]','mi',92,590,215,RO,2.1,3.95),('бүгін түнде','bs',160,110,205,CR,4.95,6.6),('[біз біргеміз]','mi',84,690,292,RO,5.5,6.6),
 ('[шапалақ!]','mi',140,120,970,CR,8.5,9.45),('- естисің бе?','ma',62,820,880,PY,10.5,11.54),('үлкен де','bs',160,110,890,CR,11.65,13.5),('[кіші де]','mi',110,480,990,RO,12.3,13.5),
 ('Бір ақшам','gv',225,110,800,CR,13.7,16.1),('[тыныш емес]','mi',80,560,895,RO,14.6,16.1),('Жүрегім','bs',175,120,820,CR,16.2,18.79),('[соғып тұр]','mi',104,560,930,RO,16.8,18.79),
 ('ән болып','ma',76,110,880,CR,18.95,20.5),('шырқалады','gv',185,150,1000,RO,19.5,20.5),('Сезесің!','gv',230,110,985,CR,21.2,22.12),
 ('[ырғақ]','mi',150,720,760,CR,22.4,23.5),('Жарық','gv',250,150,870,PY,25.7,27.5),('[сөнбесін]','mi',92,560,965,CR,26.3,27.5),
 ('бір үн','bs',180,110,205,CR,28.95,30.65),('[бір жүрек]','mi',92,540,215,RO,29.5,30.65),('Даусыңды','bs',180,90,900,CR,32.1,33.75),('[көтер!]','mi',130,420,1015,RO,32.8,33.75),
 ('қаттырақ!','mi',150,100,960,CR,34.8,36.79),('тағы','bs',190,140,930,PY,36.9,37.96),('бір рет','mi',130,150,930,CR,38.05,39.21),('Бірге','gv',270,110,840,RO,39.3,40.67),('ән саламыз','ma',80,480,930,CR,39.7,40.67),
 ('бір!','mi',150,120,980,CR,40.75,41.8),('екі!','mi',150,560,980,PK,41.1,41.8),('үш!','mi',150,980,980,RO,41.5,41.8),
 ('Тоқтама!','gv',290,100,860,CR,42.8,44.9),('[дәл қазір]','mi',108,480,985,RO,43.6,44.9),('Қолыңды','bs',180,110,880,CR,46.35,48.42),('[көтер!]','mi',140,520,1000,RO,47.0,48.42),
 ('бірге болсақ','ma',76,120,960,CR,49.95,50.21),('Достар','gv',250,110,860,PY,50.35,52.42),('[қасыңда]','mi',110,500,970,CR,51.0,52.42),('Айқайла!','gv',265,90,960,CR,52.5,53.45),
 ('Биле!','gv',290,110,880,RO,54.75,56.83),('[ұялма]','mi',110,640,975,CR,55.5,56.83),('бір үн','bs',160,110,205,CR,56.95,57.95),
 ('- тыңда','ma',64,140,960,CR,59.7,61.0),('ақырын','bs',170,110,960,PY,61.1,62.4),('сосын','bs',170,110,960,CR,62.5,63.55),('[қаттырақ]','mi',120,110,970,RO,64.6,65.9),('- сабыр...','ma',64,140,960,CR,66.0,66.75),
 ('- хм...','ma',64,940,940,CR,68.1,69.15),('- ойланба','ma',64,140,960,CR,70.3,71.4),('Әсем','bs',200,110,880,CR,72.5,74.75),('[ән]','mi',150,520,985,RO,73.1,74.75),
 ('тағы да','bs',180,720,930,PY,74.9,76.5),('жүрекпен','bs',165,90,960,CR,76.55,77.15),('ойна!','mi',140,120,960,RO,78.25,79.45),('Той болсын!','gv',230,90,880,CR,80.6,82.5),('[бүгін түнде]','mi',100,520,985,RO,81.3,82.5),
 ('Той болсын!','gv',230,90,990,RO,83.6,85.33),('түн әлі','bs',175,110,880,CR,85.45,86.35),('[бітпейді]','mi',110,540,985,RO,85.9,86.35),('Күшті!','bs',210,120,930,PY,87.65,89.08),
 ('Біз біргеміз','gv',230,90,900,CR,89.3,91.1),('Рақмет!','gv',280,110,900,CR,92.4,99),('[біз біргеміз]','mi',96,560,1000,RO,93.1,99)]
CT={0:[('Тақия','gv',250,70,255,DR,0),('[біздің стиль]','mi',72,80,990,DB,.25)],2:[('- естисің бе?','ma',60,130,900,CR,.05)],3:[('Керней','gv',260,70,270,DR,0)],4:[('- сезесің бе?','ma',60,130,900,CR,.05)],
 5:[('бас','bs',150,120,970,CR,0),('керней','bs',150,850,970,CR,.25)],6:[('пернелер','bs',135,80,970,CR,0),('тромбон','bs',135,820,970,CR,.25)],8:[('- сабыр...','ma',60,960,860,CR,.1)],9:[('- ойланба','ma',58,600,1000,CR,.05)],
 11:[('[бәрі бірге]','mi',110,420,590,CR,.1)],14:[('Бірге!','gv',270,70,270,DR,0),('[әрқашан]','mi',80,930,990,DB,.25)],15:[('бас','bs',150,120,970,CR,0),('пернелер','bs',135,790,970,CR,.25)],
 17:[('[бәріміз]','mi',110,470,590,CR,.1)],19:[('Биле!','gv',260,70,260,DR,0),('[ұялма]','mi',90,830,250,DB,.25)],21:[('- әдемі','ma',60,1000,860,CR,.1)],22:[('- тоқтама','ma',58,590,1000,CR,.05)],23:[('Керемет!','gv',230,60,250,DR,0)]}
def crop2(im,cx,z,yf,w,h):
    HH,WW=im.shape[:2];ch=HH/z;cw=ch*w/h;x=np.clip(cx*WW-cw/2,0,WW-cw);y=(HH-ch)*yf;M=np.float32([[w/cw,0,-x*w/cw],[0,h/ch,-y*h/ch]]);return np.clip(cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
def big(n,thr=.5):
    m=cv2.resize(cv2.imread(f'{E.D}/mt/{n:05d}.png',0),(1052,592));b=(m>110).astype(np.uint8);c,L,S,C=cv2.connectedComponentsWithStats(b);k=np.zeros_like(b);x=None
    if c>1:
        A=S[1:,4];x=C[1+int(np.argmax(A))][0]/1052;[k.__setitem__(L==i+1,1) for i in range(c-1) if A[i]>thr*A.max()]
    return (m*cv2.dilate(k,np.ones((5,5)))).astype(np.float32)/255,x
def clean(m,sg=6):
    """ровный контур: закрыть дырки, убрать рваные края"""
    b=cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)));c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not c:return m
    k=np.zeros(m.shape,np.uint8);cv2.drawContours(k,[max(c,key=cv2.contourArea)] if sg==3 else c,-1,255,-1);return np.clip((cv2.GaussianBlur(k.astype(np.float32)/255,(0,0),sg)-.5)*sg*.9+.5,0,1)
_cx={}
def center(f):
    """плавное слежение за главным человеком на панорамах"""
    a,b,cx,_=seg(f/12)
    if cx is not None:return cx
    while True:   # панорама — одна непрерывная группа сегментов
        p=next((s for s in SEG if abs(s[1]-a)<.001),None)
        if p and p[2] is None and a not in HARD:a=p[0]
        else:break
    while True:
        p=next((s for s in SEG if abs(s[0]-b)<.001),None)
        if p and p[2] is None and b not in HARD:b=p[1]
        else:break
    if a not in _cx:
        F=range(int(np.ceil(a*12-1e-6)),min((DUR+1)//2,int(np.ceil(b*12))));X=[big(1+2*q)[1] for q in F];v=np.array([np.nan if x is None else x for x in X]);ok=~np.isnan(v);v=np.interp(np.arange(len(v)),np.where(ok)[0],v[ok]) if ok.any() else v*0+.5;p=np.pad(v,24,mode='edge');g=np.exp(-.5*(np.arange(-24,25)/8.)**2);_cx[a]=(F[0],np.convolve(p,g/g.sum(),'valid'))
    o,v=_cx[a];return float(np.clip(v[min(len(v)-1,max(0,f-o))],.375,.625))
def doodle2(pn,f,t,st,a,M,hr):
    i=int(round((t-a)*12));rg=pn.rg;q=(t-PH0)/BEAT;beat=1-(q%1);pt=lambda x,y:P2(M,x,y)
    for _ in range(rg.integers(0,3)):
        x=rg.choice([rg.uniform(5,90),rg.uniform(W-95,W-8)]);y=rg.uniform(0,H*.7);pn.line([(x+rg.normal()*18,y+k*rg.uniform(30,60)) for k in range(6)],2.5,[WHT,RED,OLV][rg.integers(3)],'wax',.7,wob=9)
    def halo(w=12,c=WHT,o=14,kind='marker',up=1.,sm=12):pn.line(contour(hr,o+5*beat,sm),w,c,kind,behind=True,wob=4,upto=up)
    def rainbow(cols):
        o=10
        for k,c in enumerate(cols):
            w=(14,26,32)[k];o+=w*.5
            if i>=k*3:C=contour(hr,o+5*beat);pn.line(C+np.stack([np.cos(np.arange(len(C))*.9),np.sin(np.arange(len(C))*.9)],1)*(w*.34),w,c,behind=True,wob=3,upto=(i-k*3+1)/6)
            o+=w*.75
    def rays(c,r0,n,cols,w=16,sx=1.25):
        for k in range(n):g=2*np.pi*k/n+.1;A=r0*(1+.12*rg.random());B=A+90+170*beat*rg.uniform(.7,1.2);pn.line([c+[A*np.cos(g)*sx,A*np.sin(g)],c+[B*np.cos(g)*sx,B*np.sin(g)]],w,cols[k%len(cols)],behind=True,wob=3)
    RB=dict(rb1=(YEL,RED,CY),rb2=(YEL,MAG,CY),rb3=(CY,WHT,RED),rb4=(WHT,PUR,YEL))
    if st in RB:rainbow(RB[st])
    elif st=='ring':
        u=(t-a)/3.5;c=pt(.5,.60 if a<5 else .66);g=np.linspace(0,2*np.pi*min(3,.4+u*3.4),120);r=1+.06*g/np.pi;pn.line(c+np.stack([395*r*np.cos(g+u*2),225*r*np.sin(g+u*2)],1),15,(CY,RED,YEL)[int(t/2)%3],wob=6)
        for k in range(14):x=W*(k+.5)/14+rg.normal()*12;y=245+70*((2*k/13-1)**2)-60*beat*(k%2==int(q)%2);pn.line([(x-22,y+26),(x,y),(x+22,y+26)],8,WHT if k%2 else YEL,'wax',wob=2)
    elif st=='rays1':halo(18,RED,16);rays(pt(.5,.45),430,20,(RED,WHT))
    elif st=='rays2':halo(18,YEL,16);rays(pt(.5,.42),400,18,(WHT,CY))
    elif st in('waves','strings'):
        lo=90 if st=='waves' else 60
        for k,c in enumerate((RED,YEL,CY,WHT,MAG)):pn.line([(W*j/18,lo+44*k+(16+42*beat)*np.sin(j*(.66+.09*k)+f*.9+k*.6)) for j in range(19)],10,c,behind=st=='strings',wob=3,upto=(i+2-k)/5 if i+2>k else .01)
    elif st=='stars':
        halo(10,WHT,14,'wax')
        for k in range(16):
            x,y=(k*.618%1)*W,40+(k*.381%1)*270
            if (k+int(q))%2:r=18+22*beat;[pn.line([(x-r*np.cos(g),y-r*np.sin(g)),(x+r*np.cos(g),y+r*np.sin(g))],7,(YEL,WHT,CY,MAG)[k%4],behind=True,wob=2) for g in(0,np.pi/3,2*np.pi/3)]
    elif st[:5]=='hatch':
        c=dict(M=MAG,C=CY,Y=YEL,P=PUR,O=OLV)[st[5]];pn.hatch((20,40,W-20,H-40),30,c,step=62,upto=(t-a)*2.6+.2,wob=12);halo(13,BLK if int(q)%2 else WHT,8)
    elif st=='sun':rays(pt(.70,.22),105,15,(YEL,WHT,YEL),15,1);halo(9,YEL,14,'wax')
    elif st=='sun2':halo(14,YEL,14);rays(pt(.66,.44),190,18,(YEL,RED,WHT),15,1)
    elif st in('prof1','prof2'):
        if st=='prof1':halo(22,RED,10,up=(i+1)/5);pn.hatch((20,40,800,H-40),11,OLV,'wax',46,max(.01,(i-6)/10))
        else:pn.hatch((20,30,W-20,H-20),38,CY,step=54,upto=(t-a)*2+.2,wob=12);halo(14,BLK if int(q)%2 else WHT,6)
    elif st=='dots':
        halo(14,WHT,16)
        for p in contour(hr,42,8)[::5]:
            if rg.random()<.75:cv2.circle(pn.im,tuple(int(v) for v in p+rg.normal(size=2)*4),int(rg.integers(2,7)),WHT,-1,cv2.LINE_AA)
        rays(pt(.5,.5),480,22,(PUR,CY),17)
    elif st=='red':halo(18,RED,16,up=(i+1)/6)
    elif st=='halo':halo(16,MAG,14,up=(i+1)/7);halo(7,WHT,40,'wax',max(.01,(i-4)/7));rays(pt(.5,.45),470,16,(PK,WHT),13)
    elif st=='up':
        for k in range(12):
            x=W*(k+.5)/12;y=210-90*beat*(k%2==int(q)%2);c=(YEL,CY,RED,WHT)[k%4];pn.line([(x,y+110),(x,y)],13,c,behind=True,wob=3);pn.line([(x-26,y+34),(x,y),(x+26,y+34)],13,c,behind=True,wob=3)
    if t>94.15:pn.hatch((-20,-20,W+20,H+20),60,BLK,step=52,upto=(t-94.1)/.75,behind=False,wob=14,op=1)
def put(im,L,t,light=False):
    if os.environ.get('NOTEXT'):return   # чистый слой без титров
    for x,k,s,X,Y,c,a,b in L:
        if a<=t<b:word(im,x,k,s,X,Y,c,t-a,b-t,x=='бір рет',light)
def rd(n):return cv2.cvtColor(cv2.imread(f'{E.D}/src/{n:05d}.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255
def sp(im):l=lum(im);return l+.8*(l-cv2.GaussianBlur(l,(0,0),3))
def cut2(ci,t):
    k,a,b,n0,cx,p=CUTS[ci];j=int(round((t-a)*24)*SLOW);u=(t-a)/(b-a);rg=np.random.default_rng(int(t*24));o=(j//2)*2;tl=[(x,f,s,X,Y,c,a+d,b) for x,f,s,X,Y,c,d in CT.get(ci,[])]
    if k=='card':   # вырезка из материала на цветной бумаге
        im=np.ones((H,W,3),np.float32)*np.float32(p)*(1.04-.09*RAD[...,None]**2);n=n0+o;z=1.05;m=crop(clean(big(n,.95)[0],3),cx,z)
        l=np.clip(sp(load(n,cx,z,.60))*1.18,0,1);d=1/(1+np.exp(-(l-(1-DOT)*.8-.06)*9));l=.25*d+.75*l;fg=gmap(l,[(0,(14,18,22)),(.45,(112,120,118)),(1,(250,246,232))])
        s=.86+.03*u;T=np.float32([[s,0,(1-s)*W*.62],[0,s,(1-s)*H+14]]);m=cv2.warpAffine(m,T,(W,H));fg=cv2.warpAffine(fg,T,(W,H),borderMode=cv2.BORDER_REPLICATE)
        r=(cv2.GaussianBlur(cv2.dilate((m>.5).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(0,0),5)>127).astype(np.float32);r=cv2.GaussianBlur(r,(0,0),1.1);sh=cv2.GaussianBlur(cv2.warpAffine(r,np.float32([[1,0,18],[0,1,20]]),(W,H)),(0,0),16)
        im*=(1-.34*sh)[...,None];im=im*(1-r[...,None])+np.float32([252,250,244])*r[...,None];im=im*(1-m[...,None])+fg*m[...,None]
        put(im,tl,t,True);tl=[]
    elif k=='rib':
        im=load(n0+j,cx,1.25+.12*u,.55);sw=30;q=((xx%sw)/sw-.5);im=cv2.remap(im,(xx-xx%sw+sw/2+q*sw*3.4).astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);im=cv2.blur(im,(5,1));im=(gmap(np.clip(lum(im)*1.15+.10,0,1),TEAL)*.72+im*255*.38)*(.72+.5*np.cos(q*np.pi)**2)[...,None]*VIG
    elif k=='split':
        im=np.zeros((H,W,3),np.float32);w=W//2
        for h,x0 in enumerate((0,w)):im[:,x0:x0+w]=gmap(np.clip(sp(crop(rd(n0[h]+j),cx[h],1.08+.1*u,w,H)**.5)*1.25-.1,0,1),ORG if (h==0)==bool(p) else TEAL)
        im[:,w-4:w+4]=8
    elif k=='strips':   # три горизонтальные полосы, въезжают с разных сторон
        im=np.full((H,W,3),8,np.float32);h=H//3;G=((TEAL,ORG,TEAL),(ORG,TEAL,ORG))[p];e=(1-min(1,u*4.5))**3
        for r in range(3):
            z=crop(rd(n0[r]+j),.5+.06*(u-.5)*(1,-1)[r%2],1.02,W,H)**.5;y=int(H*(.20,.34,.28)[r]);s=gmap(np.clip(sp(z)[y:y+h]*1.25-.08,0,1),G[r]);s=np.roll(s,int(W*e)*(1,-1)[r%2],1);im[r*h+4:(r+1)*h-4]=s[4:-4]
    elif k=='thermo':
        l=cv2.GaussianBlur(lum(load(n0+j,cx,1.05+.1*u,.45)),(0,0),2.5);im=gmap(np.clip(l*1.15-.08,0,1),[(0,(6,8,70)),(.22,(14,52,190)),(.42,(10,170,190)),(.58,(60,210,60)),(.74,(246,226,40)),(.9,(246,90,20)),(1,(255,240,220))])*(.90+.10*(yy%5>1))[...,None]
    elif k=='iris':
        i=load(n0+o,cx,1.12,.60);m=crop(clean(big(n0+o,.95)[0],3),cx,1.12)[...,None];bg=np.float32([120,214,200])*(1.1-.35*RAD[...,None]);im=bg*(1-m)+gmap(np.clip(lum(i)*1.1,0,1),[(0,(8,16,26)),(.4,(60,78,92)),(1,(244,236,216))])*m;r=np.hypot(xx-W/2,yy-H/2);R=330+620*min(1,u*2)**3;im=im*np.stack([np.clip((R+d-r)/16,0,1) for d in(7,0,-7)],-1)+np.float32([4,6,10])
    elif k=='pip':
        im=gmap(np.clip(lum(cv2.GaussianBlur(load(1700+j//2,.66,2.6,.5),(0,0),14)),0,1),[(0,(4,10,20)),(.5,(30,74,110)),(1,(150,200,214))]);w,h=620,465;i=crop(rd(n0+o),cx,1.1,w,h)**.55;m=matte(n0+o,cx,1.1,w,h)[...,None];X,Y=(W-w)//2,(H-h)//2-20;im[Y:Y+h,X:X+w]=np.float32([168,226,206])*(1-m)+gmap(np.clip(lum(i)*1.1,0,1),[(0,(10,20,22)),(.5,(90,150,140)),(1,(240,250,236))])*m;cv2.rectangle(im,(X,Y),(X+w,Y+h),(235,240,230),3)
    elif k=='xray':
        l=lum(load(n0+o,cx,1.1,.5));m=crop(big(n0+o)[0],cx,1.1);e=np.abs(l-cv2.GaussianBlur(l,(0,0),3))*5;v=np.clip(.16+.62*l+e,0,1)*(.25+.75*m);dx=(np.sin(yy*.09+j*1.7)*5*(rg.random()<.5)).astype(np.float32);im=gmap(cv2.remap(v.astype(np.float32),xx+dx,yy,cv2.INTER_LINEAR),[(0,(4,8,16)),(.35,(40,84,120)),(.7,(150,200,222)),(1,(248,252,255))])*(.82+.18*(yy%4>1))[...,None]
    put(im,tl,t);im=im+rg.normal(size=(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None]*4
    return im*(CARD[...,None]/255.)+6*(1-CARD[...,None]/255.)
def main2(g,t):
    f=g//2;tf=f/12;n=1+2*f;a,z,_,st=seg(tf);cx=center(f);rg=np.random.default_rng(1000+f//2);zm,yf=(1.12,1.) if tf<1.9 else (1.,.35)   # в начале записи сверху ползунок громкости — срезаем
    flash=False
    src=(crop2(rd(n),cx,zm,yf,PW,PH)**.92*.96).clip(0,1)*255;he=E.profile(n) if st[:4]=='prof' else crop2(big(n)[0],cx,zm,yf,PW,PH);he=(he*255).astype(np.uint8)
    o=scan(src,f,'bw' if flash else 'col',rg);bg=np.float32([33,35,33])+PAPER[...,None]*np.float32([1,1.02,.98])+FOLD[...,None]*.7;s=rg.bit_generator.state;ph,M=warp(o.astype(np.float32),rg);rg.bit_generator.state=s;al,_=warp(RND,rg);rg.bit_generator.state=s;hr,_=warp(he,rg);al=(al/255.)[...,None].astype(np.float32);hr=hr.astype(np.float32)/255
    im=(bg*(1-al)+(ph+FOLD[...,None]*.8+PAPER[...,None]*.8)*al).astype(np.float32).copy();doodle2(Pen(im,rg,hr),f,tf,st,a,M,hr);put(im,TXT,t);return im*max(0,min(1,(DUR/24-t)/.2))
def snap(h):return PH0+BEAT/2*round((h-PH0)/BEAT*2)      # склейка -> ближайшие полдоли
def sound(src,out):
    """мягкие низкие эффекты в тональности песни (ми мажор), пик каждого — ровно на доле"""
    from scipy.io import wavfile
    from scipy.signal import butter,sosfiltfilt,fftconvolve
    from fx import FX
    sr,a=wavfile.read(src);n=int(DUR/24*sr);x=a[:n].astype(float)/32768;r=np.random.default_rng(3);fx=np.zeros((n+sr*3,2));duck=np.ones(n+sr*3)
    lp=lambda c,y:sosfiltfilt(butter(4,c,'low',fs=sr,output='sos'),y);bp=lambda l,h,y:sosfiltfilt(butter(2,[l,h],'bandpass',fs=sr,output='sos'),y)
    def whoosh(up,dn):      # воздух без шипения: 120–1500 Гц, раскрывается к доле
        m=int((up+dn)*sr);t=np.arange(m)/sr-up;e=np.where(t<0,np.clip(1+t/up,0,1)**2.6,np.exp(-np.clip(t,0,9)*(3.2/dn)));e*=np.clip((m-np.arange(m))/(.06*sr),0,1);o=np.clip(1+t/up,0,1)*np.exp(-np.clip(t,0,9)*6)
        L=[]
        for _ in range(2):
            w=r.normal(size=m);A=bp(120,420,w);B=bp(380,1500,w);L.append((A/A.std()*(1-.45*o)+B/B.std()*.55*o)*e)
        pan=np.clip((t+up)/(up+dn),0,1);return np.stack([L[0]*np.sqrt(1-.7*pan),L[1]*np.sqrt(.3+.7*pan)],1)*.20
    def boom(d=.55,g=1.):   # глубокий удар: ми + октава, чтобы слышно и на телефоне
        t=np.arange(int(1.1*sr))/sr;f=82.4*(1+.9*np.exp(-t*38));p=2*np.pi*np.cumsum(f)/sr;y=np.sin(p)*np.exp(-t/d*3)+.42*np.sin(2*p)*np.exp(-t/d*6)+.16*np.sin(4*p)*np.exp(-t/d*14);k=lp(900,r.normal(size=len(t)));y+=k/k.std()*.16*np.exp(-t*55);y*=np.clip(t/.003,0,1);return np.stack([y,y],1)*.42*g
    def swell(d=1.0):       # тихий аккорд-подводка к крупным вставкам
        t=np.arange(int((d+.5)*sr))/sr;e=np.where(t<d,(t/d)**2.2,np.exp(-(t-d)*9));return np.stack([sum(np.sin(2*np.pi*f*(1+q*.0015)*t+f)*g for f,g in((164.8,1),(246.9,.7),(329.6,.55),(415.3,.3)))*e for q in(-1,1)],1)*.035
    def add(y,t,g=1.):
        i=int(t*sr)
        if i<0:y=y[-i:];i=0
        fx[i:i+len(y)]+=y[:len(fx)-i]*g
    def dk(t,d):i=max(0,int((t-.03)*sr));m=int(.45*sr);duck[i:i+m]=np.minimum(duck[i:i+m],1-d*np.hanning(2*m)[m:][:len(duck[i:i+m])])
    INS=sorted([(c[1],c[2],c[0]) for c in CUTS+FX])
    for b0,b1,k in INS:
        add(whoosh(BEAT,.40),b0-BEAT);add(boom(),b0);dk(b0,.22)
        if k in('slice','sil'):add(swell(2*BEAT),b0-2*BEAT)
        if any(abs(q[0]-b1)<.05 for q in INS):continue      # вставки встык: общий удар уже есть
        add(whoosh(BEAT/2,.28),b1-BEAT/2,.55);add(boom(.3,.45),b1)
    for h in sorted(HARD)[1:]:
        s=snap(h)
        if VERSE[0]-.3<s<VERSE[1]+.1:continue      # там своя озвучка (juzz.py)
        if not any(b0-.3<s<b1+.3 for b0,b1,_ in INS):add(whoosh(BEAT/2,.25),s-BEAT/2,.5);add(boom(.28,.4),s)
    m=int(1.3*sr);ir=np.stack([lp(1800,r.normal(size=m))*np.exp(-np.arange(m)/sr*4.2) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fftconvolve(fx[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1);fx=(fx+.28*wet)*GAIN
    y=x*duck[:n,None]+fx[:n];f=int(.7*sr);y[-f:]*=np.linspace(1,0,f)[:,None];pk=np.abs(y).max();y=np.where(np.abs(y)>.8,np.sign(y)*(.8+.17*np.tanh((np.abs(y)-.8)/.17)),y);wavfile.write(out,sr,(y*32767).astype(np.int16));wavfile.write(out.replace('.wav','_fx.wav'),sr,(np.clip(fx[:n],-1,1)*32767).astype(np.int16));print('peak',pk)
VERSE=(PH0+BAR*33,PH0+BAR*45)              # партия Darkhan Juzz: здесь стоит ролик из juzz.py
GAIN=.5   # общая громкость эффектов
if __name__=='__main__':
    E.D,O,a=sys.argv[1:4]
    if O=='sound':sound(E.D+'/full.wav',a);sys.exit()
    os.makedirs(O,exist_ok=True);fr=range(DUR) if a=='all' else [int(x) for x in a.split(',')]
    if len(sys.argv)>4:s,r=map(int,sys.argv[4].split('/'));fr=list(fr)[r::s]
    for g in fr:
        t=g/24;ci=next((i for i,c in enumerate(CUTS) if c[1]-.02<=t<c[2]-.02),None);im=main2(g,t) if ci is None else cut2(ci,t);cv2.imwrite(f'{O}/{g:04d}.jpg',cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[1,94])
