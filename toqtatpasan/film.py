#!/usr/bin/env python3
"""film.py <клип1.mp4> <папка: c/ k/ ph0.jpg…> <выход.mp4> <часть/всего>  или  … <папка> 1.5,3.0,…"""
import sys,os,json,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);P_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,DUR=1440,1080,25,27.6;N=int(DUR*FPS)
B=lambda k:5.69+k*.5875                                                 # k-я доля
cl=lambda x:min(max(x,0.),1.);ss=lambda x:cl(x)**2*(3-2*cl(x));out=lambda x:1-(1-cl(x))**3
WD=json.load(open(P_+'/lyrics_timing.json'));C1,DIR=sys.argv[1:3];OFF=4.352;CH=18.8       # сдвиг клипа 2; расстояние между припевами
exec(open(P_+'/text.py').read())
RED=np.float32([.055,.012,.50]);CRM=np.float32([.90,.95,.97])
FR1={};PH={}
def load1(need):
    c=subprocess.Popen(['ffmpeg','-v','error','-i',C1,'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    for k in range(max(need)+1):
        b=c.stdout.read(720*1008*3)
        if k in need:FR1[k]=np.frombuffer(b,np.uint8).reshape(1008,720,3)
    c.kill()
def ph(i):
    if i not in PH:PH[i]=cv2.imread(f'{DIR}/ph{i}.jpg')
    return PH[i]
def fit(a,w,h,cx,cy,cw,rot=0):                                          # вырезать окно шириной cw с центром cx,cy (в пикселях) -> w×h
    k=w/cw;M=cv2.getRotationMatrix2D((cx,cy),rot,k);M[0,2]+=w/2-cx;M[1,2]+=h/2-cy
    if k<.8:f=1/k;a=cv2.GaussianBlur(a,(0,0),f*.35)
    o=cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
    if k>1.2:o=o+(o-cv2.GaussianBlur(o,(0,0),k*.9))*.55
    return np.clip(o,0,1)
lum=lambda a:a@np.float32([.11,.59,.30])
def grade(a,foot=1):                                                    # плотные тени, кремовый свет, бирюза + красный
    y=lum(a)[...,None];a=np.clip(y+(a-y)*(1.18 if foot else .92),0,1);a=np.clip((a-.035)*(1.42 if foot else 1.08),0,1.25);a=a/(1+.12*a**2);a=a*a*(3-2*np.clip(a,0,1))*.45+a*.55
    y=np.clip(lum(a),0,1)[...,None];return a*(1-.16*(1-y))+np.float32([.035,.022,.012])*(1-y)+(CRM-1)*y*y*.55
def s1(t,w,h,z=1.,dy=0,cx=516):cw=408/z;cw=min(cw,2*(cx-312),2*(720-cx));a=FR1[int(t*24+.5)];return grade(fit(a,w,h,cx,(330 if h<w else 420)+100+dy,cw))
def s2(n,w=W,h=H,cx=504,cy=360,z=1.):
    n=int(round(n));a=cv2.imread(f'{DIR}/c/{n:04d}.jpg');return grade(fit(a,w,h,cx,cy,min(720*w/h,1008)/z))
def mask2(n,z=1.):                                                      # сглаженная по соседним кадрам маска человека
    n=int(round(n));o=0
    for j in(-1,0,1):
        m=(cv2.imread(f'{DIR}/k/{n+j:04d}.png',0)>110).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8));c,l,s,_=cv2.connectedComponentsWithStats(m)
        if c>1:m=(l==1+s[1:,4].argmax()).astype(np.uint8)
        o=o+np.maximum.accumulate(m,0).astype(np.float32)/3
    M=cv2.getRotationMatrix2D((504,360),0,1.5*z);M[0,2]+=W/2-504;M[1,2]+=H/2-360;return ss_((cv2.warpAffine(cv2.GaussianBlur(o,(0,0),1.6),M,(W,H))-.3)/.4)[...,None]
ss_=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
def photo(i,cx,cy,cw,w=W,h=H,rot=0):return grade(fit(ph(i),w,h,cx,cy,cw,rot),0)
full=lambda c=RED:np.full((H,W,3),1,np.float32)*c
def halves(l,r):o=full();o[:,:720]=l;o[:,720:]=r;return o
def frame(a,mx=70,my=62):o=full();o[my:H-my,mx:W-mx]=a;return o
FW,FH=W-140,H-124
def polar(i,cx,cy,cw,rot,sx=0):                                         # фото-карточка с белым полем на красном
    a=np.ones((840,760,3),np.float32)*CRM;a[34:744,34:726]=photo(i,cx,cy,cw,692,710);M=cv2.getRotationMatrix2D((380,420),rot,1);M[0,2]+=W/2-380+sx;M[1,2]+=440-420
    o=full();sh=cv2.GaussianBlur(cv2.warpAffine(np.ones((840,760),np.float32),M,(W,H)),(0,0),22);o*=1-.55*np.roll(sh,18,0)[...,None];m=cv2.warpAffine(np.ones((840,760),np.float32),M,(W,H),flags=cv2.INTER_LINEAR)[...,None];return o*(1-m)+cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC)*m
def slats(a,b,u,seed=0):                                                # полосы-жалюзи: куски нового кадра врезаются в старый
    r=np.random.default_rng(seed);x=np.r_[0,np.sort(r.choice(np.arange(3,29),6,replace=False))*45,W];o=a.copy();q=r.permutation(7)
    for j in range(7):
        e=u*1.5-q[j]/7*.8
        if e>.12:o[:,x[j]:x[j+1]]=b[:,x[j]:x[j+1]]
        elif e>0:o[:,x[j]:x[j+1]]=CRM
    return o
def whip(f,u,d=.36):                                                    # быстрый пролёт камеры
    a=f;e=(1-out(u/d))
    if e<.02:return a
    n=int(420*e)|1;s=cv2.warpAffine(a,np.float32([[1,0,1150*e**1.5],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT);return cv2.blur(s,(n,1))
Z=lambda u,d,a,b:a+(b-a)*u/d
# ---------- монтаж: (от, до, кадр(t,u,d), вспышка на входе) ----------
f2=lambda t,ch=0:(t+ch*CH-OFF)*24
C=[(0,1.62,lambda t,u,d:halves(RED,s1(t,720,H,Z(u,d,1,1.06))),0),
 (1.62,3.35,lambda t,u,d:frame(photo(2,700,Z(u,d,1130,1110),Z(u,d,1400,1240),FW,FH)),0),
 (3.35,4.6,lambda t,u,d:whip(photo(1,815,1120,Z(u,d,1240,1110)),u),0),
 (4.6,B(0),lambda t,u,d:s1(t,W,H,Z(u,d,1,1.09)),1),
 (B(0),B(2),lambda t,u,d:np.hstack([s1(t+CH,480,H,1.5,-8)*np.float32([.35,.30,1.15]),s1(t,480,H,1.62,-8),s1(t+CH,480,H,1.5,-8)[:,::-1]*np.float32([.35,.30,1.15])]),1),
 (B(2),B(4),lambda t,u,d:halves(photo(9,770,Z(u,d,1120,1070),Z(u,d,900,820),720,H),RED),0),
 (B(4),B(6),lambda t,u,d:frame(photo(3,655,Z(u,d,900,870),Z(u,d,1370,1230),FW,FH)),1),
 (B(6),B(8),lambda t,u,d:whip(photo(7,690,Z(u,d,1010,990),Z(u,d,1380,1250),rot=Z(u,d,-2.5,1)),u),0),
 (B(8),B(10),lambda t,u,d:s2(f2(t),z=Z(u,d,1.03,1.08)),1),
 (B(10),B(12),lambda t,u,d:halves(s2(f2(t),720,H,Z(u,d,700,590),360,1.),RED),0),
 (B(12),B(14),lambda t,u,d:s2(f2(t),z=1.04),1),
 (B(14),B(16),lambda t,u,d:halves(RED,s1(t,720,H,Z(u,d,1.12,1.04))),0),
 *[(B(16+j*.5),B(16.5+j*.5),(lambda a:lambda t,u,d:polar(*a[:5],rot=a[5]*0+a[4]) if 0 else polar(a[0],a[1],a[2],a[3]*(1-.03*u/d),a[4]+u*2))(a),0) for j,a in enumerate(((0,560,560,560,-5,0),(5,540,830,760,4,0),(3,655,640,760,-3,0),(9,760,980,900,5,0)))],
 (B(18),B(20),lambda t,u,d:s2(f2(t),z=Z(u,d,1.03,1.07)),1),
 (B(20),B(22),lambda t,u,d:s2(f2(t,1),z=1.03),0),
 (B(22),B(24),lambda t,u,d:(lambda a:halves(a,a[:,::-1]))(s1(t,720,H,Z(u,d,1.05,1.14))),1),
 (B(24),B(26),lambda t,u,d:s2(f2(t,1),z=Z(u,d,1.03,1.06)),0),
 (B(26),B(28),lambda t,u,d:halves(s1(t,720,H,Z(u,d,1.03,1.10)),RED),1),
 (B(28),B(30),lambda t,u,d:whip(s2(696+u*24,z=Z(u,d,1.03,1.10)),u),0),
 (B(30),B(32),lambda t,u,d:s2(f2(t),z=Z(u,d,1.03,1.07)),1),
 (B(32),99,lambda t,u,d:None,0)]
def last(t,u):                                                          # финал: вертикальный кадр на красном
    o=full();w,h=560,840;e=.94+.06*out(u/.5);a=s1(min(t,26.7),w,h,1+.03*u);k=int(w*e)//2*2;a=cv2.resize(a,(k,int(h*e)//2*2));y=60;o[y:y+a.shape[0],W//2-k//2:W//2+k//2]=a;return o
C[-1]=(B(32),99,lambda t,u,d:last(t,u),0)
SL={1.62:1,round(B(2),3):2,round(B(10),3):5,round(B(14),3):6,round(B(20),3):8,round(B(24),3):9,round(B(32),3):11}     # где переход полосами
RG=np.random.default_rng(3);GR=[cv2.GaussianBlur(RG.standard_normal((H+60,W+60)).astype(np.float32),(0,0),.8) for _ in range(5)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.16*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2.2,0,1)**1.3)[...,None]
for w in TX:                                                            # слово не появляется раньше своего плана
    if w.tx!='суретіңнен':w.t0=max(w.t0,max(c[0] for c in C if c[0]<min(w.t1,DUR)-.1)+.02)
def shot(t):return next(i for i,c in enumerate(C) if c[0]<=t+1e-6<c[1])
def render(n):
    t=n/FPS;i=shot(t);a,b,f,fl=C[i];d=min(b,DUR)-a;im=f(t,t-a,d);u=t-a
    if round(a,3) in SL and u<.24:p=C[i-1];im=slats(p[2](a-.04,a-p[0]-.04,p[1]-p[0]),im,(u+.04)/.26,SL[round(a,3)])
    im=im*VG
    if any(w.back and w.t0<=t<w.t1 for w in TX):k0=im.copy();texts(im,t,True);m=mask2(f2(t),1.04);im=im*(1-m)+k0*m
    if fl and u<.075:im=im*.30+CRM*.70*(1 if u<.035 else .75)+im*(.0 if u<.035 else .18)
    im=texts(np.ascontiguousarray(im,np.float32),t,False)
    q=RG.integers(0,60,2);y=np.clip(lum(im),0,1)[...,None];im=im+GR[n%5][q[0]:q[0]+H,q[1]:q[1]+W,None]*.017*(1.2-y)
    im*=1-ss((t-(DUR-.5))/.4);return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    o,q=sys.argv[3:5];one=',' in q or '/' not in q
    if one:L=[int(float(x)*FPS+.5) for x in q.split(',')]
    else:i,k=map(int,q.split('/'));L=list(range(N*i//k,N*(i+1)//k))
    need=set()
    for n in L:
        for t in(n/FPS,n/FPS-.3,26.7):
            for j in range(-2,10):need|={max(0,int(t*24+.5)+j),max(0,int((t+CH)*24+.5)+j)}
    load1({k for k in need if k<1180})
    if one:
        for n in L:cv2.imwrite(f'{o}/{n/FPS:06.2f}.jpg',render(n),[1,92])
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709',o],stdin=subprocess.PIPE)
        for n in L:p.stdin.write(render(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
