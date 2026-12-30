# gold frame, santa hat, backgrounds, glow sprites  (all drawn here except PD paintings)
import cv2,numpy as np,json
rng=np.random.default_rng(3);W,H=1080,1920
def frame():
    B=96;S=2  # border px
    # strip height map (along x tile 240, across y 0..B), y=0 outer edge
    Tn=240;T=Tn*S;b=B*S
    h=np.zeros((b,T),np.float32);y=np.linspace(0,1,b)[:,None]
    prof=.55*np.exp(-((y-.07)/.05)**2)+.35*np.exp(-((y-.17)/.025)**2)+.25*np.sin(np.clip((y-.2)/.5,0,1)*np.pi)+.65*np.exp(-((y-.78)/.055)**2)+.3*np.exp(-((y-.95)/.035)**2)
    h+=prof
    orn=np.zeros((b,T*3),np.uint8)
    def spiral(cx,cy,r0,dir,flip,th):
        p=[];
        for a in np.linspace(0,2.6*np.pi,70):
            r=r0*(1-a/(3.0*np.pi));p.append([cx+flip*r*np.cos(a),cy+dir*r*np.sin(a)])
        p=np.array(p)
        for i in range(len(p)-1):cv2.line(orn,tuple(np.int32(p[i])),tuple(np.int32(p[i+1])),255,max(3,int(th*(1-i/90))),cv2.LINE_AA)
    cy=b*.46
    for k in range(-1,4):
        x=k*T
        spiral(x+T*.27,cy,b*.19,1,1,15);spiral(x+T*.73,cy,b*.19,1,-1,15)
        for a,l in((-90,.2),(-50,.17),(-130,.17),(90,.19),(50,.15),(130,.15)):   # leaf fan
            q=np.deg2rad(a);c=(int(x+T*.5+np.cos(q)*b*l*.6),int(cy+np.sin(q)*b*l*.6));cv2.ellipse(orn,c,(int(b*l*.62),int(b*.045)),a,0,360,255,-1,cv2.LINE_AA)
        cv2.circle(orn,(int(x),int(cy)),int(b*.09),255,-1,cv2.LINE_AA)
        for a in range(0,360,60):q=np.deg2rad(a);cv2.circle(orn,(int(x+np.cos(q)*b*.15),int(cy+np.sin(q)*b*.15)),int(b*.05),255,-1,cv2.LINE_AA)
    d=cv2.distanceTransform((orn>127).astype(np.uint8),cv2.DIST_L2,5);d=np.sqrt(np.clip(d/12,0,1))
    h+=cv2.GaussianBlur(d,(0,0),1.6)[:,T:2*T]*.55
    n=16
    for i in range(n+1):  # beads
        yy,xx=np.mgrid[0:b,0:T];r=np.hypot(xx-(i+.0)*T/n,yy-b*.875);h=np.maximum(h,np.sqrt(np.clip(1-(r/(T/n*.46))**2,0,1))*.55)
    h=h*14
    hm=np.zeros((H*S,W*S),np.float32)
    yy,xx=np.mgrid[0:H*S,0:W*S];dt,db,dl,dr=yy,H*S-1-yy,xx,W*S-1-xx
    dm=np.minimum(np.minimum(dt,db),np.minimum(dl,dr));hor=np.minimum(dt,db)<=np.minimum(dl,dr);m=dm<b
    along=np.where(hor,np.abs(xx-W*S//2),np.abs(yy-H*S//2))%T
    hm[m]=h[dm[m],along[m]]
    gy,gx=np.gradient(cv2.GaussianBlur(hm,(0,0),1.1));nz=1/np.sqrt(gx**2+gy**2+1);nx,ny=-gx*nz,-gy*nz
    L=np.array([-.5,-.68,.54]);df=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1);sp=np.clip(nx*-.33+ny*-.45+nz*.83,0,1)**28
    v=np.clip(.08+.95*df,0,1)
    ramp=np.array([[18,28,52],[22,74,140],[42,140,214],[92,196,248],[190,238,255]],np.float32);xp=np.linspace(0,1,5)
    c=np.stack([np.interp(v,xp,ramp[:,i]) for i in range(3)],-1)+sp[...,None]*np.array([150,200,215])
    c*= (1+rng.normal(0,.03,c.shape[:2])[...,None])
    a=np.clip((b-dm)/2+.5,0,1)*255
    o=np.dstack([np.clip(c,0,255),a]).astype(np.uint8);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)
    # corner medallions, shaded the same way
    R=62;q=np.zeros((2*R*4,2*R*4),np.float32);yy,xx=np.mgrid[0:8*R,0:8*R]/4.-R;r=np.hypot(xx,yy);t=np.arctan2(yy,xx)
    q=np.sqrt(np.clip(1-(r/(R*(.86+.1*np.abs(np.cos(4*t)))))**2,0,1))*16+6*np.exp(-((r-24)/4)**2)+9*np.sqrt(np.clip(1-(r/16)**2,0,1))+3*np.cos(8*t)*np.exp(-((r-38)/9)**2)
    q=cv2.GaussianBlur(q,(0,0),2)*4;gy,gx=np.gradient(q);nz=1/np.sqrt(gx**2+gy**2+1)
    df=np.clip((gx*.5+gy*.68+.54)*nz,0,1);sp=np.clip((gx*.33+gy*.45+.83)*nz,0,1)**28;v=np.clip(.08+.95*df,0,1)
    c=np.stack([np.interp(v,xp,ramp[:,i]) for i in range(3)],-1)+sp[...,None]*np.array([150,200,215]);al=np.clip((R*(.86+.1*np.abs(np.cos(4*t)))-r)*2,0,1)[...,None]
    c=cv2.resize(np.dstack([np.clip(c,0,255),al*255]).astype(np.float32),(2*R,2*R),interpolation=cv2.INTER_AREA)
    for X in(2,W-2*R-2):
        for Y in(2,H-2*R-2):
            z=o[Y:Y+2*R,X:X+2*R].astype(np.float32);k=c[...,3:]/255;z[...,:3]=z[...,:3]*(1-k)+c[...,:3]*k;z[...,3:]=np.maximum(z[...,3:],c[...,3:]);o[Y:Y+2*R,X:X+2*R]=z
    cv2.imwrite('A_frame.png',o)
def hat():
    s=2;w,h=900*s,900*s   # anchor: brim centre (450,640); brim width ~520
    im=np.zeros((h,w,3),np.float32)
    P=np.array([[238,640],[222,530],[250,390],[330,270],[440,205],[555,205],[650,265],[722,370],[770,500],[790,590],[735,625],[700,640],[600,650],[430,655]],np.float32)*s
    t=[]
    n=len(P)
    for i in range(n):
        p0,p1,p2,p3=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n]
        for u in np.linspace(0,1,14,endpoint=False):t.append(.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3))
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.int32(t)],255,cv2.LINE_AA)
    d=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/s
    hh=np.sqrt(np.clip(d/120,0,1))*120
    folds=np.zeros((h,w),np.float32)
    for (a,b,c2) in (((690,330),(520,360),(380,560)),((725,420),(600,400),(560,560)),((600,240),(430,300),(300,470))):
        q=[(1-u)**2*np.array(a)+2*u*(1-u)*np.array(b)+u*u*np.array(c2) for u in np.linspace(0,1,40)]
        cv2.polylines(folds,[np.int32(np.array(q)*s)],False,1.,int(20*s),cv2.LINE_AA)
    hh-=cv2.GaussianBlur(folds,(0,0),13*s)*26
    # sequins
    seq=np.zeros((h,w),np.float32);g=9*s
    for r,yy in enumerate(range(0,h,int(g*.8))):
        for xx in range((r%2)*g//2,w,g):cv2.circle(seq,(xx,yy),int(g*.55),float(rng.uniform(0,1)),-1,cv2.LINE_AA)
    hh=cv2.GaussianBlur(hh,(0,0),4*s);gy,gx=np.gradient(hh);gx/=1;nz=1/np.sqrt(gx**2+gy**2+1)
    df=np.clip((gx*.5+gy*.6+.75)*nz,0,1)
    base=np.stack([24+30*df,14+26*df,70+165*df],-1)*(.72+.45*seq[...,None])
    sk=(seq>.93)*np.clip(df*1.3-.35,0,1);base+=cv2.GaussianBlur(sk.astype(np.float32),(0,0),1.5)[...,None]*np.array([130,150,255])
    im=base;A=m.astype(np.float32)/255
    def fur(cx,cy,rx,ry,n,bend=0):
        nonlocal im,A
        lay=np.zeros((h,w,4),np.uint8)
        r=np.sqrt(rng.uniform(0,1,n));th=rng.uniform(0,2*np.pi,n);o=np.argsort(-r)
        for i in o:
            ex=r[i]*np.cos(th[i]);ey=r[i]*np.sin(th[i]);
            if rx>ry*2: ex=rng.uniform(-1,1);ey=ey*np.sqrt(1-min(.98,abs(ex))**6)
            x=cx+ex*(rx);y=cy+ey*ry+bend*(ex**2)
            an=np.arctan2(ey*1.2+.25,ex*(.5 if rx>ry*2 else 1))+rng.normal(0,.55);l=rng.uniform(12,26)
            sh=np.clip(.80-.32*ey-.10*abs(ex)+rng.normal(0,.09),.35,1)
            col=(int(255*min(1,sh*1.02)),int(250*sh),int(248*sh),255)
            cv2.line(lay,(int(x*s),int(y*s)),(int((x+np.cos(an)*l)*s),int((y+np.sin(an)*l)*s)),col,s*2,cv2.LINE_AA)
        # cv2 AA against black: rebuild clean colour/alpha
        al=lay[...,3:].astype(np.float32)/255;c=lay[...,:3]/np.maximum(al,1/255)
        al=cv2.GaussianBlur(al[...,0],(0,0),.8);sh=cv2.GaussianBlur(al,(0,0),9*s);sh=np.roll(sh,10*s,0)
        im=im*(1-.45*sh[...,None]);im=im*(1-al[...,None])+np.clip(c,0,255)*al[...,None];A=np.maximum(A,al)
    fur(768,628,62,62,5200);fur(450,640,262,62,17000,bend=26)
    o=np.dstack([np.clip(im,0,255),A*255]).astype(np.uint8);o=cv2.resize(o,(900,900),interpolation=cv2.INTER_AREA);cv2.imwrite('A_hat.png',o)
def grade(a,top,bot,mix,gain=1.):
    a=a.astype(np.float32)/255;l=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)[...,None];g=np.linspace(0,1,a.shape[0])[:,None,None]
    tint=np.array(top,np.float32)*(1-g)+np.array(bot,np.float32)*g
    t=l*tint*1.25;t=t+np.clip(l-.72,0,1)*1.1
    return np.clip((a*(1-mix)+t*mix)*gain,0,1)**1.35*.93
def bg():
    BW,BH=1240,2204   # 15% overscan
    def crop(a,cx):
        h,w=a.shape[:2];cw=int(h*BW/BH)
        if cw>w:ch=int(w*BH/BW);a=a[(h-ch)//2:(h-ch)//2+ch]
        else:x=int(np.clip(cx*w-cw/2,0,w-cw));a=a[:,x:x+cw]
        a=cv2.resize(a,(BW,BH),interpolation=cv2.INTER_CUBIC);return cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),3),-.35,0)
    def bokeh(a,n,seed,pal,ymax=.75,k=1.):
        r=np.random.default_rng(seed);L=np.zeros_like(a)
        for _ in range(n):
            x,y=r.integers(0,BW),r.integers(0,int(BH*ymax));R=int(r.uniform(5,26));c=np.array(pal[r.integers(len(pal))])*r.uniform(.25,.6)*k
            t=np.zeros_like(a[max(0,y-R-2):y+R+2,max(0,x-R-2):x+R+2]);cv2.circle(t,(min(x,R+2),min(y,R+2)),R,tuple(map(float,c)),-1,cv2.LINE_AA);L[max(0,y-R-2):y+R+2,max(0,x-R-2):x+R+2]+=t
        L=cv2.GaussianBlur(L,(0,0),2)+cv2.GaussianBlur(L,(0,0),26)*.9;return 1-(1-a)*(1-np.clip(L,0,1))
    def garland(a,seed,rows=2):
        r=np.random.default_rng(seed);L=np.zeros_like(a)
        for k in range(rows):
            y0=BH*(.10+.13*k)+r.uniform(-30,30);sag=r.uniform(120,210);y1=y0+r.uniform(-120,120)
            for u in np.linspace(0,1,34):
                x=u*BW;y=y0*(1-u)+y1*u+sag*4*u*(1-u);cv2.circle(L,(int(x),int(y+r.uniform(0,14))),int(r.uniform(6,9)),(.45,.8,1.),-1,cv2.LINE_AA)
        L=L+cv2.GaussianBlur(L,(0,0),9)*1.3+cv2.GaussianBlur(L,(0,0),34)*1.6;return 1-(1-a)*(1-np.clip(L,0,1))
    warm=[(.35,.72,1.),(.3,.55,1.),(.55,.85,1.)];cool=[(1.,.9,.6),(1.,.8,.75)]
    R=lambda n:cv2.imread(f'art/{n:02d}.jpg')
    lil,pnk,teal=(1.,.62,.78),(.86,.66,.98),(.95,.72,.12)
    o={}
    o['kust']=garland(bokeh(grade(crop(R(1),.72),lil,pnk,.55,.98),14,1,warm,.8,.7),1)
    o['kust2']=garland(bokeh(grade(crop(R(1),.2),(.95,.6,.95),lil,.5,.98),14,5,warm,.8,.7),8,1)
    o['cabin']=garland(bokeh(grade(crop(R(4),.60),lil,pnk,.68,1.1),26,2,warm),2)
    o['masl']=garland(bokeh(grade(crop(R(0),.35),lil,(.9,.75,.95),.5,1.),18,3,warm),3)
    o['road']=garland(bokeh(grade(crop(R(3),.5),(1.,.6,.72),pnk,.62,1.12),22,4,warm),4)
    o['night']=bokeh(grade(crop(R(4),.60),(1.,.62,.05),teal,.9,.62),26,6,cool,.8,.8)
    o['night2']=garland(bokeh(grade(crop(R(1),.72),(1.,.55,.05),teal,.88,.6),18,7,warm,.8,.8),6,1)
    o['night3']=garland(bokeh(grade(crop(R(3),.5),(1.,.6,.05),teal,.9,.8),22,9,cool,.8,.8),9,1)
    for k,v in o.items():cv2.imwrite(f'A_bg_{k}.jpg',(np.clip(v,0,1)*255).astype(np.uint8),[1,94])
    cv2.imwrite('fr/bgs.jpg',np.hstack([cv2.resize((np.clip(v,0,1)*255).astype(np.uint8),(300,533)) for v in o.values()]))
if __name__=="__main__":
    import sys;{'f':frame,'h':hat,'b':bg}[sys.argv[1]]()
