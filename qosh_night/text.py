# типографика: разные шрифты в одной фразе, слово проявляется, когда поётся
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)]);CREAM,PINK,GREEN,WHITE,ICE='fbf6ae','f9cdea','baf7b4','ffffff','bfe6ff'
FONT=dict(bold=('Montserrat',[800],-.045),light=('Montserrat',[500],-.05),cond=('Oswald',[700],-.012),ital=('FiraSansExtraCondensed-ExtraBoldItalic',None,-.02),script=('GreatVibes-Regular',None,0),hand=('BadScript-Regular',None,0),comic=('ShantellSans',None,-.02))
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
    def __init__(s,tx,k,sz,col,x,y,t0,t1,al='l',sy=1.,dur=.26,ring=None,box=None,glow=0,cut=0,pop=0):
        sz=int(sz*.76);x=x if al=='c' else x*.72;y=y if y>900 else y*.86+50;sy=sy*1.25 if sy>1 else sy      # раскладка под 4:3
        f=F(k,sz);tr=FONT[k][2]*sz;xs=[f.getlength(tx[:i])+tr*i for i in range(len(tx))];w=f.getlength(tx)+tr*(len(tx)-1);g=90;w0,h0=int(w)+2*g+int(sz*.3),int(sz*1.75)+2*g;b=g+int(sz*1.15);a=np.zeros((h0,w0),np.float32)
        if k in('script','hand'):i=Image.new('L',(w0,h0));q=max(1,sz//(70 if k=='script' else 48));ImageDraw.Draw(i).text((g,b),tx,font=f,fill=255,anchor='ls',stroke_width=q,stroke_fill=255);a=np.asarray(i,np.float32)/255
        else:
            for ch,q in zip(tx,xs):i=Image.new('L',(w0,h0));ImageDraw.Draw(i).text((g+q,b),ch,font=f,fill=255,anchor='ls');a=np.maximum(a,np.asarray(i,np.float32)/255)
        s.sy=sy
        if sy!=1:a=cv2.resize(a,(w0,int(h0*sy)),interpolation=cv2.INTER_CUBIC).clip(0,1);b*=sy;h0=a.shape[0]
        c=a[...,None]*hx(col)
        if glow:q=np.clip(cv2.GaussianBlur(a,(0,0),9)*.8+cv2.GaussianBlur(a,(0,0),26)*.9,0,1)*(1-a)*.75;s.sp=np.dstack([c+q[...,None]*hx(col),a+q*.25])
        else:q=np.clip(cv2.GaussianBlur(a,(0,0),18)*.75+cv2.GaussianBlur(a,(0,0),5)*.2,0,1)*.5*(1-a);s.sp=np.dstack([c+q[...,None]*np.float32([18,10,8]),a+q])
        s.sp=s.sp.astype(np.float32);s.x0=x-{'l':0,'c':w/2,'r':w}[al];s.x=s.x0-g+w0/2;s.y=y-b+h0/2;s.by=y;s.w=w;s.sz=sz;s.g=g;s.t0,s.t1,s.dur=t0-.06,t1,dur;s.wipe=k in('script','hand');s.ring,s.box,s.cut,s.tx,s.pop=ring,box,cut,tx,pop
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
def texts(im,t):
    for w in TX:w.draw(im,t)
    return im
END_T=BT(42)+1.58
TX=[
 # «қоштасқым келмейді»
 T('қоштасқым','bold',138,CREAM,90,330,7.66,9.20),
 T('қоштасқым','light',84,WHITE,90,250,9.16,11.20,dur=.01),T('келмейді','script',260,PINK,70,455,9.21,11.20),
 # «сеніменен мәңгіге»
 T('сеніменен','ital',215,WHITE,90,420,11.32,13.24),
 T('сеніменен','light',80,WHITE,120,250,13.28,15.30,dur=.01),T('МӘҢГІГЕ','cond',222,CREAM,110,490,13.35,15.30),
 # «қалай жіберемін мен»
 T('қалай','bold',150,GREEN,110,330,15.43,17.18),T('жіберемін','script',250,WHITE,120,540,16.21,17.18),
 T('жіберемін','script',300,WHITE,W/2,960,17.18,18.10,al='c',dur=.01),T('[мен]','bold',190,GREEN,110,470,18.16,19.18),
 # «сүйемін сені әлі де»
 T('СҮЙЕМІН','comic',150,WHITE,110,380,19.30,21.70,ring='2f6bff'),T('сені','script',340,PINK,230,690,20.09,21.70),
 T('әлі де','cond',290,CREAM,110,985,21.88,22.80),
 # вспышки названия на припеве
 *[T(*(('ҚОШТАСҚЫМ',) if k%2 else ('КЕЛМЕЙДІ',)),'cond',330,[WHITE,CREAM,WHITE,PINK][k%4],W/2,1000,BT(k+(.5 if k<35 else 0))+.06,BT(k+1),al='c',sy=1.45,cut=1) for k in(27,28,31,32,35,36)],
 # титул
 T('ҚОШТАСҚЫМ КЕЛМЕЙДІ','cond',172,WHITE,W/2,1000,END_T,99,al='c',sy=2.1,pop=1,dur=.2)]
