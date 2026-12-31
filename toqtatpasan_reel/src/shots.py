from lib import *
def T(*a,**k):return Tx(*a,**k)
def off2(L,d=18.79):
    return L
# ---------- live performance shot
def live(cam,t0,t1,z=(1,1.06),pos=(.5,.42),focus='face',g='hot',tx=(),loop=False,rot=(0,0),wi=None,wo=None,shake=0,punch=(),flash=0,split=0,post=None,clamp=True,ease='lin'):
    st={}
    def f(n,t):
        c=st.get('c') or st.setdefault('c',Clip(cam,t0,t1,loop))
        p=cl((t-t0)/(t1-t0));e=eo(p) if ease=='out' else ei(p) if ease=='in' else p
        zz=z[0]+(z[1]-z[0])*e
        for b in punch:
            if t>=b:zz*=1+.10*math.exp(-(t-b)*9)
        if wi=='zoom':zz*=1+.5*(1-eo((t-t0)/.2))
        if wo=='zoom':zz*=1+.8*ei(1-(t1-t)/.17)
        hx=6*math.sin(t*2.3)+3*math.sin(t*5.1+1);hy=5*math.sin(t*2.9+2)+2*math.sin(t*6.3)
        if shake:
            r=np.random.default_rng(n+77);k=shake*math.exp(-(t-t0)*5);hx+=r.normal()*k;hy+=r.normal()*k
        o,a,q=c.cam_view(t,zz,pos[0],pos[1],hx,hy,rot[0]+(rot[1]-rot[0])*e+.25*math.sin(t*1.7),focus,clamp)
        o=grade(o,a,g)
        o=draw_tx(o,tx,t,a,True)
        if post:o=post(o,a,q,n,t,c)
        o=draw_tx(o,tx,t,None,False)
        d=n-round((t0-T0)*FPS);k=round((t1-T0)*FPS)-1-n
        if wi in('L','R') and d<4:o=hblur(np.roll(o,int((1 if wi=='L' else -1)*[420,170,60,15][d]),1),[330,150,60,20][d])
        if wo in('L','R') and k<3:o=hblur(np.roll(o,int((-1 if wo=='L' else 1)*[520,190,50][k]),1),[380,170,60][k])
        if wi=='U' and d<4:o=hblur(np.roll(o,[380,150,50,12][d],0),[300,130,50,16][d],1)
        if wi=='zoom' and d<4:o=zblur(o,[.35,.2,.1,.04][d])
        if wo=='zoom' and k<4:o=zblur(o,[.6,.35,.18,.08][k])
        if split and d<6:o=rgbsplit(o,split*(1-d/6))
        if flash and d<4:o=o+(255-o)*[.85,.5,.25,.1][d]*flash
        return finish(o,n)
    return f
# ---------- photos / cutouts
@functools.lru_cache(None)
def photo(i):
    c=cv2.imread(f'{S}/ph/c{i}.jpg')
    if c is None:
        c=cv2.imread(f'{S}/ph/p{i}.jpg');return c[:,:,::-1].astype(np.float32),None
    return c[:,:,::-1].astype(np.float32),cv2.imread(f'{S}/ph/a{i}.png',0).astype(np.float32)/255
@functools.lru_cache(None)
def cut(i,h,pol=1,thr=.5,flip=False,box=None):
    """stencil cutout from a photo -> (ink, alpha) scaled to height h"""
    c,a=photo(i);a=np.where(a>.35,a,0)
    if i==4 or i==5 or True:
        nb,lb,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));k=1+st[1:,4].argmax();a=a*cv2.dilate((lb==k).astype(np.uint8),np.ones((7,7)))
    ys,xs=np.where(a>.5);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();c,a=c[y0:y1,x0:x1],a[y0:y1,x0:x1]
    if box:hh=int(box*len(a));c,a=c[:hh],a[:hh]
    k=h/len(a);sz=(int(a.shape[1]*k),h);c=cv2.resize(c,sz,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);a=cv2.resize(a,sz)
    l=c@LW;lo,hi=np.percentile(l[a>.5],[3,97]);l=np.clip((l-lo)/(hi-lo),0,1);bl=cv2.GaussianBlur(l,(0,0),h/14)
    d=l*.6+(l-bl)*1.1+.2+np.random.default_rng(i).normal(0,.09,l.shape);ink=np.clip((d-thr)*9+.5,0,1).astype(np.float32)
    if flip:ink,a=ink[:,::-1],a[:,::-1]
    return ink,cv2.GaussianBlur(a,(0,0),.8)
def paste(o,ink,a,cx,cy,mode,al=1,pol=1):
    """mode 'red' blob or 'ink'"""
    h,w=a.shape;x,y=int(cx-w/2),int(cy-h/2);x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return o
    s=np.s_[y0-y:y1-y,x0-x:x1-x]
    if mode=='red':
        b=cv2.GaussianBlur(a,(0,0),9)[s][...,None]*al;o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-b)+np.float32(RED)*b
    else:
        k=ink[s][...,None];k=k if pol==1 else 1-k
        b=a[s][...,None]*al;o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-b)+(k*244+6)*b
    return o
def clones(items,t0,t1,cam=None,loop=False,bg=0,invert=(),tx=(),camkw=None,out=None,scr=()):
    """items: (photo,h,cx,cy,t_in,flip,box). Reference look: red blob -> photocopy cutout, colour inversion on beats"""
    st={}
    def f(n,t):
        inv=any(a<=t<b for a,b in invert);o=np.full((H,W,3),8. if bg==0 else 250.,np.float32)
        t_=t
        if cam:
            c=st.get('c') or st.setdefault('c',Clip(cam,t0,t1,loop))
        ph=0
        def items_draw(o,front):
            for i,h,cx,cy,ti,fl,bx,fr in items:
                if fr!=front or t<ti:continue
                if out and t>out+.05*(items.index((i,h,cx,cy,ti,fl,bx,fr))):continue
                ink,a=cut(i,h,thr=.5,flip=fl,box=bx);dr=10*(t-ti)*(1 if cx<W/2 else -1)
                o=paste(o,ink,a,cx+dr,cy,'red' if t-ti<.1 else 'ink')
            return o
        lit=(bg==1)!=inv
        o=items_draw(o,False);o=draw_tx(o,[TC(w,RED) if lit and w.col==YEL else w for w in tx],t,None,True)
        a=None
        if cam:
            k=dict(z=1.25,tx=.5,ty=.42);k.update(camkw or {});ti=k.pop('ti',t0);pol=k.pop('pol',1);thr=k.pop('thr',.5);ch=k.pop('chan',(.75,.25,0))
            dz=k.pop('dz',.05);k['z']*=1+dz*(t-t0)
            fr,a,q=c.cam_view(t,clamp=False,**k)
            if t>=ti:
                if t-ti<.1:o=over(o,RED,cv2.GaussianBlur(a,(0,0),9))
                else:
                    s=stencil(fr,a,thr,n=n,chan=ch);s=s if pol==1 else 1-s;o=over(o,np.repeat((s*244+6)[...,None],3,2),a)
        o=items_draw(o,True)
        for q in scr:o=scribble(o,*q,t=t,n=n)
        if inv:o=o+(255-o.max(-1,keepdims=True)-o.min(-1,keepdims=True))
        o=draw_tx(o,[TC(w,RED if w.col==YEL else BLK) if lit and w.col in(YEL,WHT) else TC(w,WHT) if not lit and w.col==BLK else w for w in tx],t,None,False)
        return finish(o,n,grain=9,vig=False,hal=False)
    return f
def scribble(o,kind,cx,cy,r,ti,col,t=0,n=0):
    p=cl((t-ti)/.28)
    if p<=0:return o
    R=np.random.default_rng(int(cx)+n//4)
    if kind=='star':P=[(cx+r*math.sin(4*math.pi*k/5)+R.normal(0,r*.05),cy-r*math.cos(4*math.pi*k/5)+R.normal(0,r*.05)) for k in range(6)]
    else:P=[(cx+r*(1+.05*k/20)*math.cos(k*.33-1)+R.normal(0,1.5),cy+r*.62*math.sin(k*.33-1)+R.normal(0,1.5)-k*.3) for k in range(42)]
    if kind=='x':
        P=[(cx-r,cy-r),(cx+r,cy+r)]
    im=np.zeros((H,W),np.uint8);L=len(P)-1;m=p*L
    for k in range(L):
        if k>=m:break
        q=min(1,m-k);a,b=P[k],P[k+1];cv2.line(im,(int(a[0]*8),int(a[1]*8)),(int((a[0]+(b[0]-a[0])*q)*8),int((a[1]+(b[1]-a[1])*q)*8)),255,7,cv2.LINE_AA,3)
    return over(o,col,im.astype(np.float32)/255)
def TC(w,c):
    import copy;w=copy.copy(w);w.col=c;w.shadow=0;return w
# ---------- paper inserts
r0=np.random.default_rng(9);PT=np.float32(cv2.GaussianBlur(r0.normal(0,1,(H,W)).astype(np.float32),(0,0),1.2)*4+cv2.resize(cv2.GaussianBlur(r0.normal(0,1,(68,90)).astype(np.float32),(0,0),6),(W,H))*26)
def paper(tint=(236,232,224)):return np.float32(tint)[None,None]+PT[...,None]*np.float32([1,1,1.1])
def warp(o,z,dx,dy,rot,bg=(236,232,224)):
    M=cv2.getRotationMatrix2D((W/2,H/2),rot,z);M[0,2]+=dx;M[1,2]+=dy;return cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def graph(t0,t1,mode,tx=(),wi='R',wo=None):
    """Sprite-style chart: feeling goes up, patience goes down"""
    base=paper();im=base.astype(np.uint8).copy()
    for x in range(120,1400,64):cv2.line(im,(x,90),(x,900),(205,206,212),1,cv2.LINE_AA)
    for y in range(90,901,64):cv2.line(im,(110,y),(1360,y),(205,206,212),1,cv2.LINE_AA)
    cv2.line(im,(110,900),(1370,900),(40,40,46),3,cv2.LINE_AA);cv2.line(im,(110,900),(110,80),(40,40,46),3,cv2.LINE_AA)
    I=Image.fromarray(im);d=ImageDraw.Draw(I)
    for k,x in enumerate(range(174,1360,64)):d.text((x,918),str(k*4),font=font(ML,20),fill=(70,70,76),anchor='mt')
    im=np.array(I).astype(np.float32);sg=lambda x:1/(1+np.exp(-(x-.5)*8))
    X=np.linspace(0,1,120);up=np.stack([150+1090*X,820-640*sg(X)],1);dn=np.stack([150+1090*X,820-640*(1-sg(X))],1)
    dn2=np.stack([150+1090*X,200+620*np.clip(X,0,1)**3.2],1)
    def f(n,t):
        p=eo((t-t0)/min(.8,(t1-t0)*.8));o=im.copy();u8=o.astype(np.uint8)
        def line(P,col,p):
            m=int(p*(len(P)-1));Q=(P[:m+1]*8).astype(np.int32)
            cv2.polylines(u8,[Q],False,col,4,cv2.LINE_AA,3)
            for k in range(0,m+1,9):cv2.circle(u8,(int(P[k][0]*8),int(P[k][1]*8)),8*8,col,-1,cv2.LINE_AA,3)
            return P[m]
        if mode=='vs':
            line(dn,(60,62,78),p);e=line(up,(206,22,30),p)
        else:
            line(up,(60,62,78),1);e=line(dn2,(206,22,30),p)
        # pointer stick + shadow
        tip=e;bx,by=e[0]+260,1240;s=np.zeros((H,W),np.uint8);cv2.line(s,(int(tip[0]+18),int(tip[1]+30)),(int(bx+40),by+30),255,20,cv2.LINE_AA)
        o=u8.astype(np.float32);o=over(o,(90,84,80),cv2.GaussianBlur(s,(0,0),11).astype(np.float32)/255*.45)
        u=o.astype(np.uint8);cv2.fillConvexPoly(u,np.int32([[tip[0]-3,tip[1]],[tip[0]+3,tip[1]],[bx+16,by],[bx-16,by]]),(150,112,74),cv2.LINE_AA);cv2.fillConvexPoly(u,np.int32([[tip[0]-3,tip[1]],[tip[0],tip[1]],[bx-4,by],[bx-16,by]]),(196,160,116),cv2.LINE_AA)
        o=draw_tx(u.astype(np.float32),tx,t,None,False)
        o=warp(o,1.12+.05*(t-t0),-70*(p-.5),20*(p-.5),-2.2+1.2*p)
        d=n-round((t0-T0)*FPS)
        if d<3:o=hblur(np.roll(o,-[380,140,40][d],1),[300,130,40][d])
        o*=np.clip(1.12-RAD*.35,0,1.05)[...,None]
        return finish(o,n,grain=6,vig=False,hal=False)
    return f
def halft(l,s=7,ang=.5):
    h,w=l.shape;Y,X=np.mgrid[0:h,0:w].astype(np.float32);u=(X*math.cos(ang)+Y*math.sin(ang))*math.pi/s;v=(-X*math.sin(ang)+Y*math.cos(ang))*math.pi/s
    return np.clip((l/255-.5+.5*(np.cos(u)*np.cos(v))*.75)*4+.5,0,1)
def polaroid(img,w,rot):
    h=int(w*1.0);H0,W0=img.shape[:2];s=max(w/W0,h/H0);im=cv2.resize(img,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);y=int((im.shape[0]-h)*.35);x=(im.shape[1]-w)//2;im=im[y:y+h,x:x+w]
    b=int(w*.06);B=int(w*.2);c=np.full((h+b+B,w+2*b,4),0,np.float32);c[...,:3]=(244,240,230);c[...,3]=1;c[b:b+h,b:b+w,:3]=np.clip(im*1.02+6,0,255)
    c=np.pad(c,((60,60),(60,60),(0,0)));H1,W1=c.shape[:2];R=cv2.getRotationMatrix2D((W1/2,H1/2),rot,1);k=abs(math.sin(math.radians(rot)))*max(H1,W1)*.6;R[0,2]+=k;R[1,2]+=k
    return cv2.warpAffine(c,R,(int(W1+2*k),int(H1+2*k)),flags=cv2.INTER_CUBIC)
def putrgba(o,c,cx,cy,sc=1):
    if sc!=1:c=cv2.resize(c,None,fx=sc,fy=sc)
    a=c[...,3];sh=cv2.GaussianBlur(a,(0,0),14)
    def b(al,col,cx,cy,k):
        h,w=al.shape;x,y=int(cx-w/2),int(cy-h/2);x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
        if x1<=x0 or y1<=y0:return
        s=np.s_[y0-y:y1-y,x0-x:x1-x];q=np.clip(al[s],0,1)[...,None]*k;cc=col if isinstance(col,tuple) else col[s];o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-q)+np.float32(cc)*q
    b(sh,(0,0,0),cx+14,cy+20,.5);b(a,c[...,:3],cx,cy,1);return o
def photos(t0,t1,items,tx=(),bgcam=None,loop=False,wall=(150,26,20)):
    """photos slapped down one by one"""
    st={}
    def f(n,t):
        if 'P' not in st:
            st['P']=[polaroid(photo(i)[0] if not isinstance(i,tuple) else grade(Clip(i[0],i[1],i[1],i[2]).cam_view(i[1],i[3],.5,.42)[0],None,'hot'),w,r) for i,w,r,x,y,ti in items]
        o=np.float32(wall)[None,None]*(1+PT[...,None]/110);o=o*np.clip(1.15-RAD*.55,.1,1.1)[...,None]
        for c,(i,w,r,x,y,ti) in zip(st['P'],items):
            if t<ti:continue
            p=(t-ti)/.16;o=putrgba(o,c,x,y,1+.5*(1-eo(p)))
        o=warp(o,1.03+.05*(t-t0),-12*(t-t0),0,.8*(t-t0))
        o=o*(1-.62*np.clip((yy-690)/170,0,1)*eo((t-t0)/.3))[...,None]
        o=draw_tx(o,tx,t,None,False)
        for *_,ti in items:
            k=(t-ti)*FPS
            if 0<=k<2.5:o=o+(255-o)*[.7,.3,.1][int(k)]
        return finish(o,n)
    return f
def eye(t0,t1,tx=(),z=(1.,1.35),cy=.55,g='hot',wi=None,wo=None):
    src=cv2.imread(S+'/ph/p7.jpg')[:,:,::-1].astype(np.float32);h,w=src.shape[:2]
    def f(n,t):
        p=(t-t0)/(t1-t0);s=W/w*(z[0]+(z[1]-z[0])*eo(p));ex,ey=590,1040
        j=[0,0]
        k=int((t-t0)*FPS);R=np.random.default_rng(k//5);j=R.normal(0,9,2)
        M=np.float32([[s,0,W*.47-s*ex*w/1125+j[0]],[0,s,H*cy-s*ey*h/2000+j[1]]]);M[0,2]=min(0,max(W-s*w,M[0,2]));o=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        if g=='st':
            l=o@LW;l=(l-l.min())/(np.percentile(l,99)-l.min());bl=cv2.GaussianBlur(l,(0,0),60);q=np.clip((l*.7+(l-bl)*.9-.27+GR[n%5][:H,:W]*.03)*9+.5,0,1);o=over(np.full((H,W,3),8,np.float32),(205,20,24),q)
        else:o=curve(o*1.08,.5)
        # eyelid blink-in
        b=eo((t-t0)/.2)
        if b<1:
            e=np.abs(yy-H*cy-60*((xx-W/2)/W)**2*4)/(H*.75*b+1);o*=np.clip((1-e)*9,0,1)[...,None]
        o=draw_tx(o,tx,t,None,False);return finish(o,n,grain=8)
    return f
def bigeyes(t0,t1,cam,tx=(),loop=False):
    """reference gag: head with giant eyes on white"""
    st={}
    src=cv2.imread(S+'/ph/p7.jpg')[:,:,::-1].astype(np.float32)
    sc=src.shape[1]/1125;E=src[int(800*sc):int(1330*sc),:int(1100*sc)];E=cv2.resize(E,(560,int(560*E.shape[0]/E.shape[1])),interpolation=cv2.INTER_AREA);l=E@LW
    l=(l-l.min())/(np.percentile(l,99)-l.min());h,w=l.shape
    ink=np.clip((l-.30+np.random.default_rng(3).normal(0,.03,l.shape))*8+.5,0,1).astype(np.float32);Y,X=np.mgrid[0:h,0:w]
    def f(n,t):
        c=st.get('c') or st.setdefault('c',Clip(cam,t0,t1,loop));o=np.full((H,W,3),250,np.float32)
        fr,a,q=c.cam_view(t,.95,.5,.44,clamp=False)
        s=stencil(fr,a,.5,n=n,chan=(.1,.9,0));o=over(o,np.repeat((s*244+6)[...,None],3,2),a)
        op=back((t-t0-.12)/.22);k=t-t0
        if k>.12:
            if .62<k<.74:op=.12
            u=((X-w/2)/(w*.49));v=((Y-h*.46)/(h*.46*max(op,.04)));al=np.clip((1-np.abs(v)-u*u)*6,0,1).astype(np.float32)
            gz=int(14*math.sin(k*7));e=np.roll(ink,gz,1)
            for sd in(-1,1):
                ee=e if sd<0 else e[:,::-1];aa=al if sd<0 else al[:,::-1]
                cx=W/2+sd*400;cy=H*.43;o=paste(o,ee,aa,cx,cy,'red' if k<.2 else 'ink')
        o=draw_tx(o,tx,t,None,False);return finish(o,n,grain=9,vig=False,hal=False)
    return f
def tri(t0,t1,cams,tx=(),loop=False,gs=('hot','bw','cold')):
    st={}
    def f(n,t):
        o=np.zeros((H,W,3),np.float32);w=W//3
        for k,cm in enumerate(cams):
            lp=loop if cm!=4 else False
            c=st.get(k) or st.setdefault(k,Clip(cm,t0,t1,lp));z={1:1.25,2:1.0,3:1.0,4:1.7}[cm]
            fr,a,q=c.cam_view(t,z*(1+.05*(t-t0)),.5,.45);fr=grade(fr,a,gs[k]);p=eo((t-t0-k*.09)/.24)
            s=fr[:,W//2-w//2:W//2-w//2+w-8];y=int((1-p)*H*(1 if k%2 else -1))
            if p>0:
                d=np.zeros_like(s)
                if y>=0:d[y:]=s[:H-y]
                else:d[:y]=s[-y:]
                o[:,k*w+4:k*w+4+s.shape[1]]=hblur(d,int((1-p)*200),1)
        o=draw_tx(o,tx,t,None,False);return finish(o,n)
    return f
def fit(t0,t1,s0,z=(1.05,1.15),cy=.4,g='bw',tx=(),speed=1.,cx=.5,wi=None):
    """cutaway from the fitting-room clip"""
    st={}
    def f(n,t):
        if 'f' not in st:
            k=int((t1-t0)*speed*30)+4;b=subprocess.run(['ffmpeg','-v','error','-ss',str(s0),'-i',S+'/src/x30.mp4','-frames:v',str(k),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;st['f']=np.frombuffer(b,np.uint8).reshape(-1,1280,720,3)
        fr=st['f'][min(int((t-t0)*speed*30),len(st['f'])-1)];p=(t-t0)/(t1-t0);s=2*(z[0]+(z[1]-z[0])*p)
        M=np.float32([[s,0,W/2-s*720*cx],[0,s,H/2-s*1280*cy]]);M[0,2]=min(0,max(W-s*720,M[0,2]));M[1,2]=min(0,max(H-s*1280,M[1,2]))
        o=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)
        if g=='bw':o=grade(o,None,'bw')
        elif g=='red':l=curve(o@LW*1.1,.9);o=duo(l,[(8,2,4),(120,8,10),(226,60,30),(255,214,150)])
        d=n-round((t0-T0)*FPS)
        if d<3:o=hblur(o,[260,110,40][d])
        o=draw_tx(o,tx,t,None,False);return finish(o,n)
    return f
def sketch(t0,t1,cam,tx=(),loop=False,labels=(),tf=None):
    """engraving portrait with call-outs, like the archival inserts"""
    st={}
    def f(n,t):
        if 's' not in st:
            tt=tf or t0;c=Clip(cam,tt,tt,loop);fr,a,q=c.cam_view(tt,1.12,.44,.47,clamp=False);g=fr@np.float32([.35,.6,.05]);m=a>.5
            lo,hi=np.percentile(g[m],[2,98]);g=np.clip((g-lo)/(hi-lo),0,1);g=cv2.bilateralFilter(g.astype(np.float32),9,.12,7)
            inv=1-g;d=np.clip(g/(1.001-cv2.GaussianBlur(inv,(0,0),14)),0,1)
            H1=.5+.5*np.sin((xx*.6+yy*.8+9*g*6)*2*math.pi/7);H2=.5+.5*np.sin((xx*.8-yy*.6)*2*math.pi/7.5)
            ink=1-np.clip(d,0,1);sh=np.clip((.62-g)*2.2,0,1)*np.clip((H1-.45)*4,0,1)*.75+np.clip((.32-g)*3,0,1)*np.clip((H2-.45)*4,0,1)*.7
            ed=cv2.Laplacian(cv2.GaussianBlur(a,(0,0),2),cv2.CV_32F);k=np.clip(ink*1.1+sh,0,1)*a;k=np.maximum(k,np.clip(np.abs(cv2.GaussianBlur(a,(0,0),1.2)-.5)<.3,0,1).astype(np.float32)*.8)
            st['s']=k;st['q']=q;st['a']=a;st['c']=np.float32(grade(fr,None,'hot'))
        p=cl((t-t0)/.45);rev=np.clip((p*1.5*(W+H)-(xx+yy))/160,0,1);o=paper();o=over(o,(34,30,36),st['s']*rev*.93)
        q=st['q'];u=o.astype(np.uint8)
        for k,(txt,rx,ry,lx,ly,ti) in enumerate(labels):
            v=eo((t-ti)/.2)
            if t<ti:continue
            a0=(q[0]+rx*q[2],q[1]+ry*q[2]);cv2.circle(u,(int(a0[0]),int(a0[1])),7,RED,-1,cv2.LINE_AA);cv2.line(u,(int(a0[0]),int(a0[1])),(int(a0[0]+(lx-a0[0])*v),int(a0[1]+(ly-a0[1])*v)),RED,3,cv2.LINE_AA)
        o=u.astype(np.float32);o=draw_tx(o,tx,t,None,False);o=warp(o,1.04+.05*(t-t0),0,0,-1.5+(t-t0));o*=np.clip(1.12-RAD*.35,0,1.05)[...,None]
        return finish(o,n,grain=6,vig=False,hal=False)
    return f
def mirror(t0,t1,cam,tx=(),loop=False,z=1.35,g='cold'):
    st={}
    def f(n,t):
        c=st.get('c') or st.setdefault('c',Clip(cam,t0,t1,loop));p=eo((t-t0)/.35);o,a,q=c.cam_view(t,z*(1+.06*(t-t0)),.5-.2*p,.45,clamp=False)
        base=c.at(t)[0];o=grade(o,a,g);h=W//2;L,LA=o[:,:h],a[:,:h];o=np.hstack([L,L[:,::-1]]);a=np.hstack([LA,LA[:,::-1]])
        o=draw_tx(o,tx,t,a,True);o=draw_tx(o,tx,t,None,False)
        d=n-round((t0-T0)*FPS)
        if d<5:o=rgbsplit(o,40*(1-d/5))
        return finish(o,n)
    return f
def endcard(t0,t1,flip):
    R=np.random.default_rng(12);N=150;C=[(R.uniform(-60,W+60),R.uniform(-60,H+60),R.uniform(8,78)*R.choice([.5,1,1.5]),R.uniform(.12,.5),R.uniform(-1,1),R.integers(0,3)) for _ in range(N)]
    A=glyph('ТОҚТАТПАСАҢ',OS,305,WHT,-.045,.2);A2=glyph('ДЕР КЕЗІНДЕ',OS,190,WHT,-.04,.2)
    A=cv2.resize(A,(1330,int(A.shape[0]*1330/A.shape[1]*1.12)));A2=cv2.resize(A2,(1010,int(A2.shape[0]*1010/A2.shape[1])))
    def f(n,t):
        cold=t>=flip;o=np.zeros((H,W,3),np.float32);o[:]=(96,6,8) if not cold else (150,190,196)
        o*=np.clip(1.3-RAD*.6,.2,1.2)[...,None];lay=np.zeros((H//2,W//2,3),np.float32);pal=[(255,60,30),(255,140,60),(200,14,20)] if not cold else [(240,255,255),(90,150,165),(200,230,235)]
        k=t-(flip if cold else t0);pu=1+.10*math.exp(-k*7)
        for x,y,r,al,v,c in C:
            X=W/2+(x-W/2)*(1+.16*k)*pu+v*30*t;Y=H/2+(y-H/2)*(1+.16*k)*pu-abs(v)*50*(t-t0);m=np.zeros((H//2,W//2),np.uint8)
            b=int(r/2)+3;x0,y0=int(X/2),int(Y/2)
            if x0<-b or y0<-b or x0>W//2+b or y0>H//2+b:continue
            xa,ya,xb,yb=max(0,x0-b),max(0,y0-b),min(W//2,x0+b),min(H//2,y0+b);yg,xg=np.mgrid[ya:yb,xa:xb]
            if xb<=xa or yb<=ya:continue
            d=np.hypot(xg-X/2,yg-Y/2)-r/2;w=np.clip(-d+.5,0,1)*(.55+.45*np.exp(-np.abs(d)/3));lay[ya:yb,xa:xb]+=w[...,None]*np.float32(pal[c])*al
        lay=cv2.resize(cv2.GaussianBlur(lay,(0,0),1.5),(W,H));o=o+lay
        col=YEL if not cold else (214,14,22);s=(1+.6*(1-eo((t-t0)/.16)))*(1+.05*math.exp(-k*8))*(1+.012*k)
        o=put(o,A,W/2,H*.42,col,cl((t-t0)/.06),s,(1-eo((t-t0)/.16))*8,None,.45)
        o=put(o,A2,W/2+20,H*.655,col,cl((t-t0-.18)/.08),s*(1+.3*(1-eo((t-t0-.18)/.16))),0,None,.45)
        if k<.12:o=o+(255-o)*(.8*(1-k/.12))
        q=cl((t-(t1-.3))/.26);o=o*(1-q)
        return finish(o,n,vig=False,hal=not cold)
    return f
T0=.30;T1=41.5
