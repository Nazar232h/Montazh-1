#!/usr/bin/env python3
"""Чёткий текст песни поверх готового эдита; сами кадры не меняются.
overlay.py <видео> <выход.mp4> <часть/всего>   или   overlay.py <видео> <папка> 1.5,3.0,..."""
import sys,os,json,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);P_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,N=1600,1080,30,897
L=json.load(open(P_+'/lyrics_timing.json'));PUL=json.load(open(P_+'/pulse.json'))
cl=lambda x:min(max(x,0.),1.);ss=lambda x:cl(x)**2*(3-2*cl(x));back=lambda u:1+2.3*(cl(u)-1)**3+1.3*(cl(u)-1)**2
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)]);WH,YE,PK='ffffff','ffe11f','ff5c93'
def put(im,sp,x,y,s=1.,rot=0.,a=1.):
    if a<=.004 or s<=.01:return
    h,w=sp.shape[:2];c,n=math.cos(rot)*s,math.sin(rot)*s;M=np.float32([[c,-n,0],[n,c,0]]);M[:,2]=[x-M[0,0]*w/2-M[0,1]*h/2,y-M[1,0]*w/2-M[1,1]*h/2]
    P=M@np.float32([[0,w,0,w],[0,0,h,h],[1,1,1,1]]);x0,y0=np.maximum(np.floor(P.min(1)).astype(int)-1,0);x1=min(int(P[0].max())+2,W);y1=min(int(P[1].max())+2,H)
    if x1<=x0 or y1<=y0:return
    M[:,2]-=(x0,y0);q=cv2.warpAffine(sp,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_CUBIC).clip(0,255);q[...,3]=q[...,3].clip(0,1);r=im[y0:y1,x0:x1];r*=1-q[...,3:]*a;r+=q[...,:3]*a
F=lambda s:ImageFont.truetype(P_+'/fonts/Montserrat.ttf',s,layout_engine=ImageFont.Layout.BASIC)
def glyph(sz,ch,col,line=False):
    f=F(sz);g=46;w=int(f.getlength(ch))+2*g;h=int(sz*1.5)+2*g;o=(g,int(sz*1.05)+g)
    def m(sw=0):i=Image.new('L',(w,h));ImageDraw.Draw(i).text(o,ch,font=f,fill=255,anchor='ls',stroke_width=sw,stroke_fill=255);return np.asarray(i,np.float32)/255
    a=m()
    if line:b=np.clip(m(max(5,sz//22))-a,0,1);return np.dstack([b[...,None]*hx(col),b]).astype(np.float32),o,None
    e=m(max(8,sz//13));sh=cv2.GaussianBlur(np.roll(e,(7,0),(0,1)),(0,0),9)*.75                    # тёмная обводка + мягкая тень
    d=np.maximum(e,sh);under=np.dstack([e[...,None]*np.float32([26,10,16]),d]);yy=np.clip((np.arange(h)-o[1]+sz*.72)/(sz*.75),0,1)[:,None,None];c=hx(col)*(1-.13*yy)
    return np.dstack([a[...,None]*c,a]).astype(np.float32),o,under.astype(np.float32)
class Row:
    """строка: слова фразы p; буквы выпрыгивают, когда их поют; t0..t1 — в каких кадрах строка стоит"""
    def __init__(s,p,ws,x,y,sz,t0,t1,cols=(WH,),mw=1440,al='c',rot=0.):
        w=[L[p]['words'][i] for i in ws];tx=' '.join(q['w'] for q in w).upper();f1=F(100);gap=.34
        T=lambda q:f1.getlength(q)/100
        full=sum(T(q['w'].upper()) for q in w)+(len(w)-1)*gap;s.sz=sz=min(sz,int(mw/full));f=F(sz);s.t0,s.t1,s.y,s.rot=t0,t1,y,rot;s.g=[];X=x-(full*sz/2 if al=='c' else full*sz if al=='r' else 0);s.x=x
        for j,q in enumerate(w):
            t=q['w'].upper()
            for i,ch in enumerate(t):
                sp,o,u=glyph(sz,ch,cols[min(j,len(cols)-1)]);s.g.append((sp,u,X+f.getlength(t[:i])+sp.shape[1]/2-o[0],y+sp.shape[0]/2-o[1]+sz*.36,q['c'][i]-.05,(-1)**i))
            X+=(T(t)+gap)*sz
    def draw(s,im,t,n):
        if not s.t0<=t<s.t1:return
        z=(t-s.t1+.13)/.13;a=1-ss(z);k=1+.035*PUL[min(n,len(PUL)-1)]+.10*cl(z);D=[]
        for sp,u,x,y,ti,sg in s.g:
            q=(t-ti)/.20
            if q<=0:continue
            e=back(q);X=s.x+(x-s.x)*k;Y=s.y+(y-s.y)*k+(1-e)*70+2.5*math.sin(t*3+x*.01);D.append((sp,u,X,Y,k*(.45+.55*e),(1-e)*.35*sg+s.rot,a*cl(q*2.5)))
        for sp,u,X,Y,q,r,b in D:put(im,u,X,Y,q,r,b)
        for sp,u,X,Y,q,r,b in D:put(im,sp,X,Y,q,r,b)
class Echo:
    """контурный повтор слова в свободном месте кадра"""
    def __init__(s,tx,x,y,sz,t0,t1,col=WH,dx=0,a=.85,n=1,dy=0,st=.12):
        s.L=[];s.t0,s.t1,s.a,s.dx=t0,t1,a,dx;f=F(sz);tx=tx.upper();T=f.getlength(tx)
        for j in range(n):
            for i,ch in enumerate(tx):
                if ch!=' ':sp,o,_=glyph(sz,ch,col,True);s.L.append((sp,x-T/2+f.getlength(tx[:i])+sp.shape[1]/2-o[0],y+j*dy+sp.shape[0]/2-o[1]+sz*.36,t0+j*st+i*.02,1-.18*j))
    def draw(s,im,t,n):
        if not s.t0<=t<s.t1:return
        o=1-ss((t-s.t1+.15)/.15)
        for sp,x,y,ti,k in s.L:
            q=cl((t-ti)/.2)
            if q>0:put(im,sp,x+s.dx*(t-s.t0),y,.8+.2*back(q),0,q*o*s.a*k)
# ---- украшения
def shape(kind,col,S=160):
    Z=S*2;y,x=np.mgrid[0:Z,0:Z].astype(np.float32);u,v=(x-Z/2)/(Z*.30),(y-Z/2)/(Z*.30)
    if kind=='heart':V=-v*1.02+.12;f=-((u*u+V*V-1)**3-u*u*V**3);d=np.cbrt(f)*Z*.13
    elif kind=='star':d=(1-(np.abs(u/1.25)**.55+np.abs(v/1.25)**.55))*Z*.16
    else:d=0
    if kind=='note':
        i=Image.new('L',(Z,Z));q=ImageDraw.Draw(i);c=Z/2;q.ellipse((c-85,c+30,c-15,c+82),fill=255);q.ellipse((c+25,c+10,c+95,c+62),fill=255);q.rectangle((c-30,c-75,c-15,c+58),fill=255);q.rectangle((c+80,c-95,c+95,c+38),fill=255);q.polygon([(c-30,c-75),(c+95,c-95),(c+95,c-60),(c-30,c-40)],fill=255);b=np.asarray(i,np.uint8);d=cv2.distanceTransform(b,cv2.DIST_L2,5)-cv2.distanceTransform(255-b,cv2.DIST_L2,5)
    m=np.clip(d+.5,0,1);e=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)));e=cv2.GaussianBlur(e,(0,0),1.2);hl=np.exp(-(((u+.42)/.24)**2+((v+.38)/.16)**2))*.75 if kind=='heart' else 0*m
    c=hx(col)*(1-hl[...,None])+255*hl[...,None];g=cv2.GaussianBlur(e,(0,0),10)*.45;al=np.maximum(e,g);r=np.dstack([m[...,None]*c+(e-m*e)[...,None]*255+np.clip(g-e,0,1)[...,None]*hx(col),al]);return cv2.resize(r.astype(np.float32),(S,S),interpolation=cv2.INTER_AREA)
SP=[shape('heart','ff3d78'),shape('star','ffe26a'),shape('heart','ff86ad'),shape('note','ffffff' if 0 else '8a5cff'),shape('star','9fe8ff')]
R=np.random.default_rng(12);DR=[]
def drift(t0,t1,x0,x1,n,kinds=(0,1,2,4)):                                # плывут вверх по краям кадра
    for i in range(n):DR.append((t0,t1,R.uniform(x0,x1),R.uniform(0,1150),R.uniform(90,190),R.uniform(.35,.8),kinds[R.integers(len(kinds))],R.uniform(0,6)))
def burst(t,x,y,n=12,kinds=(0,1,2,4)):                                    # россыпь на сильном слове
    for i in range(n):q=R.uniform(0,6.28);BU.append((t,x+R.uniform(-260,260),y,math.cos(q)*R.uniform(200,560),-abs(math.sin(q))*R.uniform(160,420)-60,R.uniform(.3,.62),kinds[R.integers(len(kinds))],R.uniform(-3,3)))
BU=[]
ROW=[Row(0,[0,1],800,775,130,0,1.76),Row(0,[2,3],800,935,190,0,1.76,(YE,)),
 Row(0,[4],800,775,130,1.76,3.36),Row(0,[5,6],800,935,190,1.76,3.36,(YE,)),
 Row(1,[0,1],840,235,170,3.3,4.93),Row(1,[2],840,925,215,3.3,4.93,(YE,)),
 Row(2,[0,1],800,775,140,4.9,6.86),Row(2,[2],800,935,210,4.9,6.86,(YE,)),
 Row(3,[0,1,2],800,790,135,6.84,8.62),Row(3,[3],800,945,205,6.84,8.62,(PK,)),
 Row(4,[0,1],800,165,150,8.62,10.42),Row(4,[2,3],800,940,195,8.62,10.42,(YE,)),
 Row(5,[0,1],800,785,150,10.40,12.98),Row(5,[2],800,945,195,10.40,12.98,(PK,)),
 Row(5,[2],1170,150,140,13.0,14.0,(PK,),mw=760),Row(5,[3],1170,310,170,13.0,14.0),
 Row(6,[0],800,780,165,14.0,16.2,(PK,)),Row(6,[1],800,945,190,14.0,16.2),
 Row(6,[1],760,790,160,16.2,17.46),Row(6,[2],760,950,185,16.2,17.46,(YE,)),
 Row(7,[0],800,200,230,17.9,19.30,(PK,)),Row(7,[1,2],800,935,200,18.8,20.14,(WH,YE)),
 Row(7,[3],1170,200,190,20.16,21.08,(YE,),mw=760),
 Row(8,[0],800,780,165,21.5,23.38,(PK,)),Row(8,[1],800,945,175,21.5,23.38),
 Row(8,[1],720,150,120,23.38,24.60,mw=900),Row(8,[2],720,930,230,23.38,24.60,(YE,)),
 Row(9,[0],800,300,240,25.3,29.75,(PK,)),Row(9,[1,2],800,540,210,25.3,29.75),Row(9,[3],800,785,240,25.3,29.75,(YE,))]
EC=[Echo('адалдық',840,395,120,4.35,4.93,WH,dx=30),Echo('нәзіксің',430,150,105,7.9,8.62,WH,n=2,dy=120),Echo('ұнатамын',1170,470,95,13.25,14.0,WH),
 Echo('махаббат',800,385,120,18.45,19.30,WH,n=1),Echo('жылдар',1170,365,110,20.2,21.08,WH,n=1),
 Echo('махаббат  махаббат',800,105,120,25.75,29.75,PK,dx=-14,a=.6),Echo('жылдар  жылдар',800,985,120,27.1,29.75,YE,dx=14,a=.6)]
for a in((0,1.1,20,330,7),(0,1.1,1290,1580,7),(1.76,3.4,20,230,8),(1.76,3.4,1370,1580,8),(3.4,4.9,560,1000,7),(4.9,6.86,20,300,9),(4.9,6.86,1330,1580,9),(6.86,8.6,20,330,9),(8.65,10.4,20,180,6),(8.65,10.4,1440,1580,6),(10.45,12.95,20,230,9),(10.45,12.95,1390,1580,9),(13.05,14,1000,1580,8),(14.05,16.2,20,230,10),(14.05,16.2,1370,1580,10),(16.25,17.4,20,240,8),(17.45,19.3,20,260,9),(17.45,19.3,1330,1580,9),(19.35,20.15,20,260,8),(19.35,20.15,1380,1580,8),(20.2,21.05,900,1580,8),(21.15,23.35,20,230,10),(21.15,23.35,1370,1580,10)):drift(*a)
drift(23.4,24.6,20,240,9,(3,1,3));drift(23.4,24.6,900,1130,6,(3,1,3));drift(25.7,29.8,10,1590,30)
for t,x,y in((1.3,800,900),(2.6,800,900),(4.3,840,900),(5.85,800,900),(7.85,800,900),(9.6,800,900),(11.5,800,900),(13.2,1170,300),(14.05,800,780),(14.95,800,930),(16.75,760,930),(18.07,800,230),(19.45,800,900),(20.2,1170,220),(21.65,800,780),(22.5,800,930),(23.45,720,900),(25.7,800,300),(27.05,800,780)):burst(t,x,y)
def frame(im,n):
    t=n/FPS;im=im.astype(np.float32);fo=1-ss((t-29.35)/.4)
    for t0,t1,x,y,v,s,k,p in DR:
        if t0<=t<t1:
            a=ss((t-t0)/.25)*ss((t1-t)/.15)*(fo if t>28 else 1);Y=(y-v*t)%1200-60;put(im,SP[k],x+18*math.sin(t*2+p),Y,s*(.9+.14*math.sin(t*5+p))*.82,.25*math.sin(t*1.6+p),a*.95)
    for e in EC:e.draw(im,t,n)
    for t0,x,y,vx,vy,s,k,r in BU:
        u=t-t0
        if 0<=u<.8:put(im,SP[k],x+vx*u*(1-.35*u),y+vy*u+620*u*u,s*.7*back(u/.18),r*u,1-ss((u-.5)/.3))
    for r in ROW:r.draw(im,t,n)
    return im.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    src,o,a=sys.argv[1:4];dec=lambda k,n:subprocess.Popen(['ffmpeg','-v','error','-i',src,'-frames:v',str(n),'-vf',f'fps=30:start_time=0,tpad=stop=-1:stop_mode=clone,trim=start_frame={k},setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    rd=lambda p:np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    if '/' in a:
        p,q=map(int,a.split('/'));A,B=p*N//q,(p+1)*N//q;d=dec(A,B-A)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','medium','-crf','14','-video_track_timescale','30000',o],stdin=subprocess.PIPE)
        for n in range(A,B):e.stdin.write(frame(rd(d),n).tobytes())
        e.stdin.close();e.wait()
    else:
        os.makedirs(o,exist_ok=True)
        for x in a.split(','):n=int(float(x)*FPS+.5);cv2.imwrite(f'{o}/{n:04d}.png',frame(rd(dec(n,1)),n))
