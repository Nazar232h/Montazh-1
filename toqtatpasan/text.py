# типографика: разные шрифты в одной фразе, слово проявляется, когда поётся
hx=lambda s:np.float32([int(s[i:i+2],16)/255 for i in(4,2,0)]);CREAM,PINK,GREEN,WHITE,ICE='fbf6ae','f9cdea','baf7b4','ffffff','bfe6ff'
FONT=dict(rub=('Rubik',[900],-.03),bold=('Montserrat',[800],-.045),light=('Montserrat',[500],-.05),cond=('Oswald',[700],-.012),ital=('FiraSansExtraCondensed-ExtraBoldItalic',None,-.02),script=('GreatVibes-Regular',None,0),hand=('BadScript-Regular',None,0),comic=('ShantellSans',None,-.02))
_f={}
def F(k,s):
    if (k,s) not in _f:
        n,w,_=FONT[k];f=ImageFont.truetype(f'{P_}/fonts/{n}.ttf',s,layout_engine=ImageFont.Layout.BASIC)
        if w:f.set_variation_by_axes(w)
        if k=='comic':f.set_variation_by_axes([{b'Weight':800}.get(a['name'],a['default']) for a in f.get_variation_axes()])
        _f[k,s]=f
    return _f[k,s]
class T:
    """k шрифт, sz кегль, x/y базовая линия, t0..t1; sy вытянуть по вертикали; ring — обводка от руки, box — плашка, glow — неон"""
    def __init__(s,tx,k,sz,col,x,y,t0,t1,al='l',sy=1.,dur=.26,ring=None,box=None,glow=0,cut=0,pop=0,back=0):
        f=F(k,sz);tr=FONT[k][2]*sz;xs=[f.getlength(tx[:i])+tr*i for i in range(len(tx))];w=f.getlength(tx)+tr*(len(tx)-1);g=90;w0,h0=int(w)+2*g+int(sz*.3),int(sz*1.75)+2*g;b=g+int(sz*1.15);a=np.zeros((h0,w0),np.float32)
        if k in('script','hand'):i=Image.new('L',(w0,h0));q=max(1,sz//(70 if k=='script' else 48));ImageDraw.Draw(i).text((g,b),tx,font=f,fill=255,anchor='ls',stroke_width=q,stroke_fill=255);a=np.asarray(i,np.float32)/255
        else:
            for ch,q in zip(tx,xs):i=Image.new('L',(w0,h0));ImageDraw.Draw(i).text((g+q,b),ch,font=f,fill=255,anchor='ls');a=np.maximum(a,np.asarray(i,np.float32)/255)
        s.sy=sy
        if sy!=1:a=cv2.resize(a,(w0,int(h0*sy)),interpolation=cv2.INTER_CUBIC).clip(0,1);b*=sy;h0=a.shape[0]
        c=a[...,None]*hx(col)
        if glow:q=np.clip(cv2.GaussianBlur(a,(0,0),9)*.8+cv2.GaussianBlur(a,(0,0),26)*.9,0,1)*(1-a)*.75;s.sp=np.dstack([c+q[...,None]*hx(col),a+q*.25])
        else:q=np.clip(cv2.GaussianBlur(a,(0,0),18)*.75+cv2.GaussianBlur(a,(0,0),5)*.2,0,1)*.5*(1-a);s.sp=np.dstack([c+q[...,None]*np.float32([.07,.04,.03]),a+q])
        s.sp=s.sp.astype(np.float32);s.x0=x-{'l':0,'c':w/2,'r':w}[al];s.x=s.x0-g+w0/2;s.y=y-b+h0/2;s.by=y;s.w=w;s.sz=sz;s.g=g;s.t0,s.t1,s.dur=t0-.06,t1,dur;s.wipe=k in('script','hand');s.ring,s.box,s.cut,s.tx,s.pop=ring,box,cut,tx,pop;s.back=back
    def draw(s,im,t):
        if not s.t0<=t<s.t1:return
        u=(t-s.t0)/s.dur;a=1. if s.cut else ss((s.t1-t)/.18);sp=s.sp
        if s.box:                                                       # цветная плашка раскрывается слева
            e=out(u*.8);x0,x1=int(s.x0-18),int(s.x0-18+(s.w+36)*e);y0,y1=int(s.by-s.sz*.90),int(s.by+s.sz*.30);r=im[max(y0,0):y1,max(x0,0):x1];r*=1-.92*a;r+=hx(s.box)*.92*a
        if s.wipe:X=np.arange(sp.shape[1],dtype=np.float32);sp=sp*np.clip((s.g+(s.w+240)*ss(u*.55)-X)/150,0,1)[None,:,None]
        elif not s.cut:a*=ss(u)
        k=1. if s.cut else (.955+.045*out(u*.8))*(1+.008*(t-s.t0))
        if s.pop:k=(1+.10*(1-out(u*1.2)))*(1+.006*(t-s.t0));a=min(a,ss((s.t1-t)/.18))
        h,w=sp.shape[:2];y=s.y+(0 if s.cut or s.pop else(1-out(u))*12);M=np.float32([[k,0,s.x-k*w/2],[0,k,y-k*h/2]]);x0,y0=max(int(M[0,2])-1,0),max(int(M[1,2])-1,0);x1,y1=min(int(M[0,2]+k*w)+2,W),min(int(M[1,2]+k*h)+2,H)
        if x1<=x0 or y1<=y0:return
        M[:,2]-=(x0,y0);q=cv2.warpAffine(sp,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)*a;r=im[y0:y1,x0:x1];r*=1-q[...,3:];r+=q[...,:3]
        if s.ring and u>.5:                                             # овал «маркером», рисуется по ходу
            e=ss((u-.5)*.42);th=np.linspace(-2.5,-2.5+4*np.pi*1.02,200)[:max(2,int(200*e))];cx,cy=s.x0+s.w/2,s.by-s.sz*.34;j=th+2.5;px=cx+np.cos(th)*(s.w/2+46+j*1.6)+np.sin(th*1.3)*6;py=cy+np.sin(th)*(s.sz*.62+j*1.4)+np.cos(th*.7)*5
            m=np.zeros((H,W),np.uint8);cv2.polylines(m,[np.stack([px*8,py*8],1).astype(np.int32)],False,255,7,cv2.LINE_AA,3);m=(m.astype(np.float32)/255*a)[...,None];im*=1-m;im+=m*hx(s.ring)
def texts(im,t,back):
    for w in TX:
        if bool(w.back)==back:w.draw(im,t)
    return im
RED2='8e0610'
w_=lambda l,i=0:[w for w in WD if w[0]==l][i][2]                       # когда поётся i-е слово строки l
TX=[
 T('таң','rub',300,CREAM,70,470,w_(0,0),1.62),T('қалдым','hand',190,WHITE,80,690,w_(0,1),1.62),
 T('деген','light',96,WHITE,150,250,w_(0,2),3.35),T('сөз','rub',230,PINK,430,300,w_(0,3),3.35),T('ЖЕТПЕЙДІ','cond',250,CREAM,W/2,590,w_(0,4),3.35,al='c'),
 T('[beckth]','bold',112,WHITE,95,570,.12,.88),
 T('себебі','script',340,PINK,W/2+20,1005,w_(1),B(0),al='c'),
 T('ТОҚТАТПАСАҢ','cond',222,CREAM,W/2,1000,w_(2),B(2),al='c',sy=1.6,pop=1),
 T('дер','light',150,WHITE,790,400,w_(2,1),B(4)),T('кезінде','rub',138,PINK,775,590,w_(2,2),B(4)),
 T('мен де','bold',104,WHITE,110,520,w_(3,0),B(6)),T('есімді','script',250,CREAM,860,640,w_(3,2),B(6)),
 T('білмей','ital',200,WHITE,90,1000,w_(3,3),B(8)),T('КЕТЕМ','cond',250,CREAM,760,1000,w_(3,4),B(8)),
 T('бұл','light',130,WHITE,90,760,w_(4,0),B(10)),T('сезімді','rub',176,PINK,80,930,w_(4,1),B(10)),
 T('еш','rub',330,CREAM,800,480,w_(4,2),B(12)),T('сезімге','script',270,WHITE,775,740,w_(4,3),B(12)),
 T('ТЕҢЕУГЕ','cond',330,CREAM,W/2,400,w_(5,0),B(14),al='c',back=1,sy=1.12),T('теңеуге','bold',120,WHITE,850,590,w_(5,0)+.12,B(14)),T('де','script',230,PINK,1090,760,w_(5,1),B(14)),
 T('келмейді','ital',172,WHITE,60,470,w_(5,2),B(16)),T('екен','rub',220,CREAM,60,690,w_(5,3),B(16)),
 T('суретіңнен','ital',250,CREAM,W/2,1005,w_(6,0),B(18),al='c'),
 T('көзімді','bold',98,WHITE,1010,330,w_(6,1),B(20)),T('алмай','script',170,PINK,1010,510,w_(6,2),B(20)),
 T('күнде','rub',180,CREAM,70,330,w_(7,0),B(22)),T('осылай','script',250,WHITE,90,560,w_(7,1),B(22)),
 T('өзімді','bold',118,WHITE,W/2-60,985,w_(7,2),B(24),al='r'),T('алдаймын','ital',158,PINK,W/2-10,985,w_(7,3),B(24)),
 T('ТАБАЙЫҚШЫ','cond',170,CREAM,60,790,w_(8,0),B(26),sy=1.25),T('ау','script',250,PINK,110,985,w_(8,1),B(26)),
 T('бір','light',170,WHITE,790,420,w_(8,2),B(28)),T('амалын','rub',146,CREAM,775,620,w_(8,3),B(28)),
 T('бара','script',280,WHITE,90,360,w_(9,0),B(30)),T('ЖАТЫР','cond',215,CREAM,100,630,w_(9,1),B(30)),
 T('төзім','rub',190,PINK,70,320,w_(9,2),B(32)),T('қалмай','bold',130,WHITE,80,480,w_(9,3),B(32)),
 T('ТОҚТАТПАСАҢ','cond',228,CREAM,W/2,1015,w_(10,0),99,al='c',sy=1.6,pop=1),
 T('дер','light',90,WHITE,85,420,w_(10,1),99),T('кезінде','hand',110,WHITE,1040,420,w_(10,2),99)]
