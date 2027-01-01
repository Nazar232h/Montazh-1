"""Neon fisheye lyric reel. usage: render.py WORKDIR OUT.mp4 | render.py WORKDIR --still t1,t2,... out.jpg"""
import sys,os,math,json,subprocess as sp,numpy as np,cv2
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); WK=sys.argv[1]
W,H,FPS=1080,1920,30; D=1064; R=D/2; CX,CY=W//2,H//2; END=20.1
LAG={'a':1.57,'b':2.53,'c':-.79,'d':-.84}                       # source time = song time + lag (lip-sync)
YEL,WHT,RED,BLU,BLK=(250,209,30),(255,255,255),(214,10,22),(20,30,235),(8,8,10)
BEATS=[.06+.4405*i for i in range(50)]

# ---------- edit: t0, clip, background, half-size of view in source px, roll deg, extras
SH=[(0,'a','hill',470,0,{}),(.80,'b','moon',430,-16,{}),
 (1.29,'a','storm',430,0,{'star':(RED,.30,-.35,.62)}),(1.80,'a','storm',310,6,{'star':(RED,.30,-.35,.62)}),
 (2.29,'b','hill',475,18,{}),(3.05,'a','burst',470,0,{}),
 (3.71,'b','moon',435,12,{'star':(BLU,-.45,-.3,.66)}),(4.14,'b','moon',355,18,{'star':(BLU,-.45,-.3,.66)}),
 (4.67,'a','burst',450,-6,{'sil':1}),(5.29,'a','hill',360,5,{}),
 (6.04,'b','storm',475,17,{'card':RED}),
 (6.96,'a','moon',470,0,{}),(7.70,'b','hill',425,21,{'star':(RED,.5,.35,.5)}),
 (8.40,'a','burst',470,4,{'sil':1}),
 (9.17,'b','storm',465,14,{}),(9.75,'a','storm',380,-5,{'star':(BLU,.4,-.3,.7)}),
 (10.66,'a','hill',470,0,{'collage':1}),
 (11.71,'b','moon',285,19,{}),(12.45,'a','moon',270,0,{}),
 (13.12,'a','burst',460,-7,{'star':(RED,-.4,-.3,.55)}),(13.50,'b','hill',455,15,{}),
 (14.04,'ab','storm',400,0,{}),(14.88,'ba','hill',340,0,{}),
 (15.46,'b','burst',475,17,{'card':BLU}),(16.0,'a','moon',400,4,{'card':BLU}),
 (16.50,'a','storm',470,-4,{}),(16.88,'b','storm',415,20,{'star':(RED,-.5,.3,.5)}),
 (17.62,'a','hill',330,8,{}),(18.12,'b','burst',475,15,{}),
 (18.72,'a','storm',470,0,{'sil':1}),(19.38,'a','burst',420,0,{'sil':1})]
# ---------- lyrics: t, word, font, size, colour, x, y(centre), front, anim ; None row = clear
I,C='Inter','ShantellSans'
LY=[(.38,1.29,[(.38,'себебі',C,171,WHT,540,1410,1,'pop')]),
 (1.29,2.29,[(1.29,'тоқтатпасаң',I,172,YEL,540,455,0,'fly')]),
 (2.29,3.71,[(2.29,'дер',C,153,WHT,200,1225,1,'pop'),(2.54,'кезінде',I,215,WHT,560,1370,1,'fly')]),
 (3.71,4.67,[(3.71,'мен',C,135,WHT,200,640,1,'pop'),(3.92,'де',C,135,WHT,455,600,1,'pop'),(4.04,'есімді',I,262,YEL,540,1340,1,'fly')]),
 (4.67,6.04,[(4.67,'білмей',I,265,YEL,540,455,0,'fly'),(5.29,'кетем',C,189,WHT,700,1380,1,'pop')]),
 (6.04,6.96,[(6.04,'бұл',C,153,WHT,180,1330,1,'pop'),(6.25,'сезімді',I,225,YEL,540,455,0,'fly')]),
 (6.96,8.40,[(6.96,'еш',C,171,WHT,210,1210,1,'pop'),(7.25,'сезімге',I,220,YEL,540,1370,1,'fly')]),
 (8.40,9.17,[(8.44,'теңеуге',I,215,WHT,540,425,0,'fly')]),
 (9.17,10.66,[(9.17,'келмейді',I,198,YEL,540,1400,1,'fly'),(10.17,'екен',C,180,WHT,800,1540,1,'pop')]),
 (10.66,11.71,[(10.71,'суретіңнен',I,172,YEL,540,1420,1,'fly')]),
 (11.71,13.12,[(11.71,'көзімді',I,225,WHT,540,520,1,'fly'),(12.50,'алмай',C,189,YEL,700,1400,1,'pop')]),
 (13.12,14.04,[(13.12,'күнде',I,250,YEL,540,425,0,'fly'),(13.50,'осылай',C,180,WHT,540,1400,1,'pop')]),
 (14.04,15.46,[(14.04,'өзімді',I,240,WHT,540,540,1,'fly'),(14.88,'алдаймын',I,186,YEL,540,1400,1,'fly')]),
 (15.46,16.50,[(15.50,'табайықшы',I,172,YEL,540,455,0,'fly'),(16.33,'ау',C,207,WHT,850,1400,1,'pop')]),
 (16.50,17.62,[(16.50,'бір',C,189,WHT,220,1230,1,'pop'),(16.88,'амалын',I,225,YEL,560,1390,1,'fly')]),
 (17.62,18.72,[(17.62,'бара',I,290,WHT,540,560,1,'fly'),(18.12,'жатыр',I,255,YEL,540,1380,1,'fly')]),
 (18.72,20.5,[(18.75,'төзім',I,290,YEL,540,455,0,'fly'),(19.38,'қалмай',I,225,WHT,540,1390,1,'fall')])]

yy,xx=np.mgrid[0:D,0:D].astype(np.float32); U=(xx-R+.5)/R; V=(yy-R+.5)/R; RR=np.sqrt(U*U+V*V)
TH=math.radians(54); FS=np.tan(np.minimum(RR,1.02)*TH)/math.tan(TH)/np.maximum(RR,1e-4); PU,PV=U*FS,V*FS
CM=np.clip((.985-RR)*R/2.5,0,1); VIG=np.clip(1.12-.55*np.clip(RR,0,1)**5,0,1)
def blur(a,s,ds=1):
    if ds>1:
        b=cv2.resize(a,None,fx=1/ds,fy=1/ds,interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b,(0,0),s/ds),(a.shape[1],a.shape[0]))
    return cv2.GaussianBlur(a,(0,0),s)
def fnoise(seed,n=1024,o=6,base=4):
    r=np.random.RandomState(seed); z=np.zeros((n,n),np.float32)
    for k in range(o):
        m=base*2**k; g=r.rand(m,m).astype(np.float32); g=np.pad(g,2,mode='wrap')
        u=(np.arange(n)+.5)/n*m+1.5; z+=cv2.remap(g,*[q.astype(np.float32) for q in np.meshgrid(u,u)],cv2.INTER_CUBIC)*.55**k
    z-=z.min(); return z/z.max()
N1,N2=fnoise(1),fnoise(2,base=8)
def samp(n,x,y): return cv2.remap(n,(x%1024).astype(np.float32),(y%1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
GX=np.array([0,.18,.42,.68,.88,1]); GC=np.array([[3,6,16],[9,28,54],[34,92,138],[120,196,226],[214,242,252],[255,255,255]],float)/255
LUT=np.stack([np.interp(np.linspace(0,1,1024),GX,GC[:,k]) for k in range(3)],1).astype(np.float32)
def grade(l): return LUT[(np.clip(l,0,1)*1023).astype(np.int32)]
ICE=np.array([.42,.80,1.],np.float32)

def src(c,t):
    i=int(round((t+LAG[c])*30000/1001))+1; n=len(HEAD[c]); i=min(max(i,1),n)
    f=cv2.imread(f'{WK}/fr/{c}_{i:04d}.jpg')[...,::-1]; p=cv2.imread(f'{WK}/fr/{c}p_{i:04d}.png',0); return f,p,HEAD[c][i-1]
CLIPS=[c for c in 'abcd' if os.path.exists(f'{WK}/fr/{c}p_0001.png')]
def heads():
    out={}
    for c in CLIPS:
        v=[];k=1
        while os.path.exists(f'{WK}/fr/{c}p_{k:04d}.png'):
            p=cv2.resize(cv2.imread(f'{WK}/fr/{c}p_{k:04d}.png',0),(320,240),interpolation=cv2.INTER_AREA)>128
            rows=np.where(p.sum(1)>12)[0]; y0=rows[0] if len(rows) else 30; h=p[y0:y0+75]; xs=np.where(h)[1]
            v.append((xs.mean()*4 if len(xs) else 640,(y0+40)*4)); k+=1
        v=np.array(v); g=np.exp(-.5*(np.arange(-30,31)/11)**2); g/=g.sum()
        out[c]=np.stack([np.convolve(np.pad(v[:,j],30,mode='edge'),g,'valid') for j in (0,1)],1).tolist()
    return out
def person(c,t,half,roll,zoom,dx=0,flip=False):
    """fisheye-sampled luma + matte for one camera"""
    f,p,(hx,hy)=src(c,t); hf=half/zoom
    cy=min(hy+hf*.30,958-hf); cx=min(max(hx,hf+2),1278-hf) if not dx else hx
    a=math.radians(roll); pu=(PU-dx)*(-1 if flip else 1); mx=cx+hf*(pu*math.cos(a)-PV*math.sin(a)); my=cy+hf*(pu*math.sin(a)+PV*math.cos(a))
    f=cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
    p=cv2.remap(p,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
    p=np.clip((p-.12)/.8,0,1); l=f@np.array([.42,.43,.15],np.float32)
    l=np.clip((l-.04)/.66,0,1)**.98; l=np.clip(l+.55*(l-blur(l,22,4)),0,1); l=np.clip(l+.5*(l-blur(l,2)),0,1)
    return l,p
def bolt(seed,x0,y0,x1,y1):
    r=np.random.RandomState(seed); im=np.zeros((D,D),np.float32)
    def go(a,b,w,d):
        pts=[np.array(a,float),np.array(b,float)]
        for k in range(6):
            q=[pts[0]]
            for s,e in zip(pts,pts[1:]):
                v=e-s; m=(s+e)/2+np.array([-v[1],v[0]])*r.uniform(-.22,.22); q+=[m,e]
            pts=q
        cv2.polylines(im,[np.array(pts,np.int32)],False,1.,w,cv2.LINE_AA)
        if d:
            for _ in range(3):
                j=r.randint(10,len(pts)-5); go(pts[j],pts[j]+np.array([r.uniform(-170,170),r.uniform(90,240)]),max(1,w-2),d-1)
    go((x0,y0),(x1,y1),5,1); return im
def backdrop(kind,t,t0,k):
    T=t*60; gl=np.zeros((D,D),np.float32)
    if kind=='hill':
        cl=samp(N1,PU*330+500+T,PV*260+300); l=.20+.20*np.clip(-PV+.2,0,1)+.22*cl*np.clip(.5-PV,0,1)
        e=.16+.13*PU+.02*samp(N2,PU*900+T,PV*0+77); g=np.clip((PV-e)*90,0,1); fog=np.exp(-((PV-e)/.13)**2)*samp(N2,PU*260+T*1.7,PV*200+90)
        l=l*(1-g)+g*(.05+.16*samp(N2,PU*900,PV*1500)*np.clip(1.1-PV,0,1))+.42*fog
    elif kind=='moon':
        cl=samp(N1,PU*300+T,PV*300+k*99); d=np.sqrt((PU-.05)**2+(PV+.22)**2); m=np.clip((.50-d)*60,0,1)
        l=.10+.16*cl+.30*np.exp(-np.maximum(d-.5,0)*3.2); gl=m*(.50+.35*samp(N2,PU*420+200,PV*420))
    elif kind=='burst':
        an=np.arctan2(PV+.1,PU); d=np.sqrt(PU**2+(PV+.1)**2)
        s=samp(N2,an*163*3+500,np.maximum(d*60-T*3.2,-9e3)+4000); s2=samp(N1,an*163*6+500,d*40-T*4+9000)
        l=.07+.12*np.exp(-d*1.5); gl=(np.clip((s-.52)*4.2,0,1)**2+np.clip((s2-.60)*4,0,1)**2)*np.clip(d*1.5-.22,0,1)*.85
    else:
        cl=samp(N1,PU*420+T*1.6+k*131,PV*520+T*.3); cl=np.clip((cl-.25)*1.5,0,1); l=.07+.52*cl*np.clip(.85-PV*.7,0,1)
        a=t-t0
        for j,(s,x0,x1) in enumerate(((0.02,-.35,-.62),(.30,.45,.68))):
            b=a-s
            if 0<=b<.28:
                f=(1,.35,.95,.7,.45,.3,.2,.1,.05)[min(8,int(b*30))]; m=bolt(k*7+j,R+x0*R,30,R+x1*R,D*.72)
                gl+=f*(m+1.1*blur(m,16,4)); l=l+.16*f*cl
    return l,gl
def starpoly(cx,cy,r,rot,n=9,seed=0,inner=.5):
    q=np.random.RandomState(seed); return np.array([[cx+math.cos(rot+i*math.pi/n)*r*(1 if i%2==0 else inner)*q.uniform(.85,1.12),cy+math.sin(rot+i*math.pi/n)*r*(1 if i%2==0 else inner)*q.uniform(.85,1.12)] for i in range(2*n)])
def poly(im,pts,col,sh=4): cv2.fillPoly(im,[np.round(pts*16).astype(np.int32)],col,cv2.LINE_AA,sh)

_g={}; WOBBLE=1; EDGE=0
def glyphs(word,font,size,col):
    key=(word,font,size,col)
    if key not in _g:
        ft=ImageFont.truetype(f'{HERE}/fonts/{font}.ttf',size); tr=-.045*size if font==I else -.01*size; x=0;o=[]
        ob=5 if font==I else 3
        for ch in word:
            pad=40; w=int(ft.getlength(ch))+2*pad; h=int(size*1.5)+2*pad; 
            im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((pad,pad),ch,font=ft,fill=255); g=np.asarray(im)
            # smooth outlines from a distance field (PIL's own stroke is bumpy on hand-drawn curves)
            dist=cv2.distanceTransform((g<128).astype(np.uint8),cv2.DIST_L2,5); wt=0 if font==I else 1.5
            ia=np.maximum(g.astype(np.float32)/255,np.clip(wt+.5-dist,0,1)*(wt>0))[...,None]; oa=np.clip(wt+ob+.5-dist,0,1)[...,None].astype(np.float32); al=np.maximum(ia,oa)
            rgb=np.array(col,np.float32)/255*ia; o.append((np.concatenate([rgb,al],2),x+w/2-pad,ch)); x+=ft.getlength(ch)+tr
        wd=x-tr; asc=ft.getbbox('н',anchor='lt')[3]; top=ft.getbbox('н')[1]; cyg=pad+top+asc/2
        _g[key]=(o,wd,cyg)
    return _g[key]
def paste(dst,spr,cx,cy,ax,ay,rot,sc,al=1):
    h,w=spr.shape[:2]; a=math.radians(rot); c,s=math.cos(a)*sc,math.sin(a)*sc; rad=int(math.hypot(w,h)*sc/2+abs(ay-h/2)*sc+4)
    x0,y0=int(cx)-rad,int(cy)-rad; X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+2*rad,W),min(y0+2*rad,H)
    if X1<=X0 or Y1<=Y0: return
    M=np.array([[c,-s,cx-X0-c*ax+s*ay],[s,c,cy-Y0-s*ax-c*ay]],np.float32)
    o=cv2.warpAffine(spr,M,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR if sc>=.9 else cv2.INTER_AREA)*al
    v=dst[Y0:Y1,X0:X1]; v[:]=v*(1-o[...,3:])+o
def back(x): x=min(max(x,0),1)-1; return 1+x*x*(2.5*x+1.5)
def text(t,front):
    L=np.zeros((H,W,4),np.float32); ts=math.floor(t*24+.01)/24; used=False
    for a,b,ws in LY:
        if not a-1e-6<=t<b: continue
        for wi,(t0,w,fn,sz,col,x,y,fr,an) in enumerate(ws):
            if fr!=front: continue
            gs,wd,cg=glyphs(w,fn,sz,col); n=len(gs); rs=np.random.RandomState(int(t0*100)+wi)
            big=1+.018*min(1,max(0,(t-t0)/.9))
            for i,(spr,gx,ch) in enumerate(gs):
                px,py=x+(gx-wd/2)*big,y; q=rs.uniform(-1,1,4); rot=0;sc=big
                if an=='pop':
                    d=ts-(t0-.03+i*.018)
                    if d<0: continue
                    e=back(d/.13+.35); sc*=.55+.45*e; rot=(1-e)*q[0]*25-3*WOBBLE; py+=math.sin(i*1.7)*sz*.025*WOBBLE
                else:
                    ap=t0-.10+i*.20/n; sn=t0+.07+i*.16/n
                    if ts<ap-1e-6 : continue
                    e=back((ts-sn)/.12) if ts>sn else 0
                    if EDGE: q=(q[0]*.4,abs(q[1])*.35*(1 if y>H/2 else -1),q[2]*.6,q[3])   # scatter outwards only, never across the face
                    px+=(1-e)*q[0]*240; py+=(1-e)*(q[1]*210+ (0 if EDGE else 60 if q[1]>0 else -60)); rot=(1-e)*q[2]*48
                    if an=='fall' and t>19.72+i*.022:
                        f=t-19.72-i*.022; py+=9000*f*f+120*f; px+=q[3]*330*f; rot+=q[2]*260*f
                px=min(max(px,70),W-70); paste(L,spr,px,py,spr.shape[1]/2,cg,rot,sc); used=True
    return L if used else None
def tiles(t,t0):
    """collage: frozen photo tiles + red squares, text-reference style"""
    L=np.zeros((H,W,4),np.float32); S=150; cells=[(0,3,1),(1,3,0),(0,4,0),(5,2,0),(6,2,2),(6,3,0),(1,2,2),(0,7,5),(1,8,0),(0,8,0),(6,6,0),(6,7,4),(5,8,0),(5,3,5),(6,8,0)]
    for j,(gx,gy,k) in enumerate(cells):
        if t<t0+j*.030: continue
        x0,y0=15+gx*S,250+gy*S; w=S
        if k:
            c='ab'[k%2]; f,p,(hx,hy)=src(c,k*3.1+1.4); h=170; X=int(min(max(hx,h),1280-h)); Y=int(min(max(hy+120,h),960-h))
            l=cv2.resize(f[Y-h:Y+h,X-h:X+h],(w,w),interpolation=cv2.INTER_AREA).astype(np.float32)/255@np.array([.42,.43,.15],np.float32); m=cv2.resize(p[Y-h:Y+h,X-h:X+h],(w,w)).astype(np.float32)[...,None]/255
            base=np.array((RED,YEL,BLU)[k%3],np.float32)/255; im=grade(np.clip(l*1.5,0,1)**.8)*m+base*(1-m)
        else: im=np.ones((w,w,3),np.float32)*np.array(RED,np.float32)/255
        L[y0:y0+w,x0:x0+w,:3]=im; L[y0:y0+w,x0:x0+w,3]=1
        q=np.random.RandomState(j+int(t*8)*50).uniform(-3,3,(4,2)); pt=np.array([[x0,y0],[x0+w,y0],[x0+w,y0+w],[x0,y0+w]])+q
        cv2.polylines(L,[np.round(pt*16).astype(np.int32)],True,(1,1,1,1),4,cv2.LINE_AA,4)
    return L
def over(d,L): return d*(1-L[...,3:])+L[...,:3]

def frame(fi):
    t=fi/FPS; k=max(i for i,s in enumerate(SH) if s[0]<=t+1e-4); t0,c,bg,half,roll,ex=SH[k]; a=t-t0
    t1=SH[k+1][0] if k+1<len(SH) else END; beat=max(math.exp(-(t-b)*9) for b in BEATS if b<=t) if t>=.06 else 0
    zoom=(1+.05*a/(t1-t0))*(1+.16*max(0,1-a/.12)**2)*(1+.02*beat); rl=roll+2.2*(a/(t1-t0)-.5)
    if len(c)==2:
        la,pa=person(c[0],t,half,14 if c[0]=='b' else 0,zoom,-.40); lb,pb=person(c[1],t,half,14 if c[1]=='b' else 0,zoom,.40,True); m=(U<0)
        l=np.where(m,la,lb); p=np.where(m,pa,pb)
    else: l,p=person(c,t,half,rl,zoom)
    bl,gl=backdrop(bg,t,t0,k); hb=blur(p,46,8)
    nz=samp(N2,xx*1.1+40*math.sin(t*3),yy*1.1+t*520); n3=samp(N1,xx*2.2+300,yy*1.5+t*760)
    sil=ex.get('sil',0)
    # inner rim light
    rim=p*np.clip(1-blur(p,11),0,1)*2.3*(.55+.9*nz); 
    # spectral flames: matte dragged upward through scrolling noise
    sm=cv2.resize(p,(D//2,D//2),interpolation=cv2.INTER_AREA); fl=np.zeros_like(sm); nh=cv2.resize(nz,(D//2,D//2)); nk=cv2.resize(n3,(D//2,D//2)); gy,gx=np.mgrid[0:D//2,0:D//2].astype(np.float32)
    for s in range(1,8):
        q=s*(7+(5 if sil else 0)); fl=np.maximum(fl,cv2.remap(sm,gx+(nh-.5)*q*2.4,gy+q*(.35+1.1*nk),cv2.INTER_LINEAR)*(1-s/8.5))
    fl=cv2.resize(fl,(D,D))*(1-p)*np.clip((n3*.6+nz*.6-.38)*2.6,0,1)
    if sil: pl=np.clip(.40+.62*l+rim*.6,0,1.1)
    else: pl=np.clip(l*.92+rim*.85,0,1.15)
    # background + shapes + text behind the person
    back_l=np.clip(bl*(1-.25*p),0,1); B=grade(back_l)+gl[...,None]*np.array([.62,.90,1.],np.float32)
    full=np.zeros((H,W,3),np.float32); x0,y0=CX-D//2,CY-D//2
    halo=(blur(gl,26,8)*.55)[...,None]*ICE; B=B+halo
    st=math.floor(t*12)
    if 'star' in ex:
        col,ux,uy,r=ex['star']; im=B.astype(np.float32).copy(); g=back(a/.16+.3) if k==0 or SH[k-1][5].get('star')!=ex['star'] else 1
        poly(im,starpoly(R+ux*R,R+uy*R,r*R*g,st*.09,8,int(r*100),.48),tuple(float(v)/255 for v in col)); B=im
    if 'card' in ex:
        im=B.astype(np.float32).copy(); g=back(a/.16+.3) if SH[k-1][5].get('card')!=ex['card'] else 1; q=np.random.RandomState(st).uniform(-5,5,(4,2))
        w=.50*R*g; h=.78*R*g; poly(im,np.array([[R-w,R-h],[R+w,R-h],[R+w*.96,R+h],[R-w*1.03,R+h]])+q,tuple(float(v)/255 for v in ex['card'])); B=im
    lens=CM*VIG; full[y0:y0+D,max(x0,0):x0+D]=(B*lens[...,None])
    TB=text(t,0)
    if TB is not None: full=over(full,TB)
    reg=full[y0:y0+D,x0:x0+D]; pm=(p*CM)[...,None]; reg[:]=reg*(1-pm)+(grade(pl)*VIG[...,None])*pm
    # light: flames + bloom
    hot=(rim*.55+fl*(1.0 if sil else .85)+p*np.clip(l-.80,0,1)*.8+(p*.20 if sil else 0))*CM
    bloom=(blur(hot,7)*.6+blur(hot,24,4)*.75+blur(hot,80,8)*(.85+.5*beat))[...,None]*ICE
    light=(fl*CM)[...,None]*np.array([.72,.93,1.],np.float32)*.95+bloom*lens[...,None]
    reg[:]=1-(1-np.clip(reg,0,1))*(1-np.clip(light,0,1))
    if len(c)==2: reg[:,int(R)-3:int(R)+3]=np.maximum(reg[:,int(R)-3:int(R)+3],CM[:,int(R)-3:int(R)+3,None])
    # lens: chromatic fringe, flash on cut, faint outer ring
    for ch,s in ((0,1.006),(2,.994)):
        M=np.float32([[s,0,R*(1-s)],[0,s,R*(1-s)]]); z=cv2.warpAffine(np.ascontiguousarray(reg[...,ch]),M,(D,D)); w=np.clip((RR-.45)*2,0,1)*CM; reg[...,ch]=reg[...,ch]*(1-w)+z*w
    if a<.10 and k: reg[:]=reg+(.30*(1-a/.10))*CM[...,None]*ICE
    ring=np.exp(-((RR-.992)/.006)**2)*.30*(.5+.5*samp(N1,np.arctan2(V,U)*160+500,RR*0+t*30)); reg[:]=reg+ring[...,None]*ICE
    gw=blur(cv2.resize(full,(W//8,H//8),interpolation=cv2.INTER_AREA),9); full=full+.10*cv2.resize(gw,(W,H))
    if ex.get('collage'): full=over(full,tiles(t,t0))
    # iris open / close
    ir=1.05
    if t<.36: ir=1.05*(1-(1-t/.36)**3)
    if t>19.80: ir=1.05*max(0,1-((t-19.80)/.26))**1.6
    if ir<1.05:
        Y,X=np.ogrid[0:H,0:W]; full*=np.clip((ir*R-np.sqrt((X-CX)**2+(Y-CY)**2))/4,0,1)[...,None].astype(np.float32)
    TF=text(t,1)
    if TF is not None: full=over(full,TF)
    gr=np.random.RandomState(fi).normal(0,1,(H//2,W//2)).astype(np.float32); gr=cv2.resize(gr,(W,H)); lum=full.mean(2)
    full=full+(gr*(.006+.030*np.clip(lum*3,0,1)*(1-.6*np.clip(lum,0,1))))[...,None]
    return (np.clip(full,0,1)*255+.5).astype(np.uint8)
hp=f'{WK}/heads.json'
if not os.path.exists(hp): json.dump(heads(),open(hp,'w'))
HEAD=json.load(open(hp))
if __name__=='__main__':
    if sys.argv[2]=='--still':
        ts=[float(x) for x in sys.argv[3].split(',')]
        with Pool(4) as p: ims=p.map(frame,[int(round(x*FPS)) for x in ts],1)
        ims=[cv2.resize(i,(360,640),interpolation=cv2.INTER_AREA) if len(ims)>1 else i for i in ims]; n=6
        while len(ims)%n and len(ims)>1: ims.append(ims[0]*0)
        g=np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]); cv2.imwrite(sys.argv[4],g[...,::-1],[1,93]); sys.exit()
    N=int(END*FPS); w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss','0','-t',str(END),'-i',f'{WK}/ref/song.mp4','-map','0:v','-map','1:a',
      '-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-af',f'afade=t=out:st={END-.18:.2f}:d=0.18','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',sys.argv[2]],stdin=sp.PIPE)
    with Pool(4) as p:
        for i,f in enumerate(p.imap(frame,range(N),4)):
            w.stdin.write(f.tobytes())
            if i%100==0: print(i,N,flush=True)
    w.stdin.close(); sys.exit(w.wait())
