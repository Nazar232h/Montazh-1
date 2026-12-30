#!/usr/bin/env python3
"""Ночной тизер: film.py <клип.mp4> <выход.mp4> <часть/всего>  или  film.py <клип.mp4> <папка> 1.5,3.0,..."""
import sys,os,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);P_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,DUR=1440,1080,25,35.6;N=int(DUR*FPS)
A0=4.9;BT=lambda k:14.57-A0+k*.48435                                    # начало звука в клипе; k-я доля бита
cl=lambda x:min(max(x,0.),1.);ss=lambda x:cl(x)**2*(3-2*cl(x));out=lambda x:1-(1-cl(x))**3
exec(open(P_+'/text.py').read())
# ---------- кадры клипа ----------
FR={}
def load(p,need):
    c=subprocess.Popen(['ffmpeg','-v','error','-i',p,'-vf','fps=25:start_time=0,format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE);k=0
    while True:
        b=c.stdout.read(1080*720*3)
        if len(b)<1080*720*3:break
        if k in need:FR[k]=np.frombuffer(b,np.uint8).reshape(720,1080,3)
        k+=1
def src(s):                                                             # дробное время — смешение соседних кадров (замедление)
    q=s*25;k=int(q);f=q-k;a=FR[k].astype(np.float32)
    if f>.02 and k+1 in FR:a=a*(1-f)+FR[k+1]*f
    return a/255
def cam(a,z=1.,cx=.5,cy=.5,fl=0,rot=0,dx=0,dy=0,rf=0):
    if fl:a=a[:,::-1]
    k=max(W/1080,H/720)*z;dx=dx*.80;M=cv2.getRotationMatrix2D((1080*cx,720*cy),rot,k);M[0,2]+=W/2-1080*cx+dx;M[1,2]+=H/2-720*cy+dy;o=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT if rf else cv2.BORDER_CONSTANT);e=M[0,2]
    if e>1 and not rf:o=o*ss_((np.arange(W,dtype=np.float32)-e)/260)[None,:,None]      # край сдвинутого кадра уходит в темноту
    return o
# ---------- цвет ----------
ss_=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
lum=lambda a:a@np.float32([.11,.59,.30])
sc=lambda y,a,b:np.clip((y-a)/(b-a),0,1)
def ramp(y,*st):                                                        # y 0..1 -> цвет BGR по опорным точкам
    xs=[s[0] for s in st];return np.dstack([np.interp(y,xs,[s[1][c]/255 for s in st]).astype(np.float32) for c in(2,1,0)])
def grade(a,m):
    y=lum(a)
    if m=='night':                                                      # холодная ночь, кожа чуть живая
        q=sc(y,.035,.80)**.92;d=ramp(q,(0,(6,8,12)),(.3,(38,58,76)),(.65,(140,168,180)),(1,(244,243,232)));return d*.72+np.clip((a-.03)*1.22,0,1)*.28
    if m=='blue':q=sc(y,.05,.80);return ramp(q,(0,(3,5,10)),(.3,(8,46,92)),(.6,(56,142,204)),(.85,(170,220,240)),(1,(250,250,244)))
    if m=='teal':q=sc(y,.03,.72);return ramp(q,(0,(5,10,16)),(.4,(12,50,64)),(.75,(50,116,128)),(1,(168,206,204)))
    if m=='blow':                                                       # засветка: светлое выгорает в крем
        q=sc(y,.08,.58);d=ramp(q,(0,(8,9,12)),(.4,(92,100,106)),(.8,(238,236,224)),(1,(250,248,238)));return d+cv2.GaussianBlur(d,(0,0),30)*.35
    if m=='neg':q=1-sc(y,.03,.62);return ramp(q,(0,(16,16,20)),(.45,(116,116,112)),(.8,(212,210,196)),(1,(240,238,224)))
    if m=='bw':q=sc(y,.05,.66);return ramp(q,(0,(7,8,10)),(.5,(128,130,132)),(1,(246,245,238)))
def streak(a,ang,n=260,g=1.3,th=.45):                                   # световые шлейфы от ярких мест
    s=cv2.resize(np.clip(a-th,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA);k=np.zeros((n//4|1,)*2,np.float32);c=k.shape[0]//2;dx,dy=math.cos(ang)*c,math.sin(ang)*c;cv2.line(k,(int(c-dx),int(c-dy)),(int(c+dx),int(c+dy)),1,1);k/=k.sum()
    return 1-(1-np.clip(a,0,1))*(1-np.clip(cv2.resize(cv2.filter2D(s,-1,k,borderType=cv2.BORDER_REFLECT),(W,H))*g*2.2,0,1))
def bloom(a,g=.3):s=cv2.resize(np.clip(a-.55,0,1),(W//8,H//8),interpolation=cv2.INTER_AREA);return a+cv2.resize(cv2.GaussianBlur(s,(0,0),9),(W,H))*g*2
def pair(a,b,gap=0):                                                    # два профиля лицом к лицу
    o=np.zeros_like(a);h=W//2;o[:,:h]=a[:,W//4:W//4+h];o[:,h:]=b[:,W//4:W//4+h];x=np.abs(np.arange(W)-h)/h;return o*np.clip((x-.02)/.16,0,1)[None,:,None].astype(np.float32)
# ---------- графика ----------
def bolt(seed,x0=None,lit=1.):
    r=np.random.default_rng(seed);im=np.zeros((H//2,W//2),np.float32)
    def go(x,y,a,w,L):
        while y<H/2+20 and L>0 and -20<x<W/2+20:
            a+=r.normal(0,.30);a=a*.86+np.pi/2*.14;l=r.uniform(8,26);X,Y=x+math.cos(a)*l,y+math.sin(a)*l;cv2.line(im,(int(x),int(y)),(int(X),int(Y)),1,w,cv2.LINE_AA);x,y=X,Y;L-=1
            if r.random()<.11 and w>=1:go(x,y,a+r.choice([-1,1])*r.uniform(.4,1),max(w-1,1),int(L*.45))
    sx=(r.uniform(.25,.75) if x0 is None else x0)*W/2;go(sx,-5,np.pi/2+r.normal(0,.25),3,60);b=cv2.GaussianBlur(im,(0,0),5)*1.4+cv2.GaussianBlur(im,(0,0),45)*2.6;yy,xx=np.mgrid[0:H//2,0:W//2];h=np.exp(-(((xx-sx)/330)**2+((yy+20)/230)**2)).astype(np.float32)*.8;v=np.clip(im+b+h,0,1)*lit;return cv2.resize(v,(W,H))[...,None]*np.float32([.97,.98,1.])
def bars(seed,k=1.,n=9):                                                # неоновые трубки в перспективе
    r=np.random.default_rng(seed);im=np.zeros((H,W),np.float32);c=np.array([W/2+r.uniform(-120,120),H*.44])
    for i in range(n):
        a=2*np.pi*(i+r.uniform(-.25,.25))/n;d0,d1=r.uniform(70,240),r.uniform(620,1300);p=c+np.array([math.cos(a),math.sin(a)*.62])*d0;q=c+np.array([math.cos(a),math.sin(a)*.62])*d1
        if r.random()<k:cv2.line(im,tuple(int(v) for v in p),tuple(int(v) for v in q),1,int(r.integers(3,8)),cv2.LINE_AA)
        a2=a+2*np.pi/n
        if r.random()<k*.6:q2=c+np.array([math.cos(a2),math.sin(a2)*.62])*d1*r.uniform(.6,1);cv2.line(im,tuple(int(v) for v in q),tuple(int(v) for v in q2),.9,3,cv2.LINE_AA)
    s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);g=cv2.resize(cv2.GaussianBlur(s,(0,0),5)*1.1+cv2.GaussianBlur(s,(0,0),26)*1.2,(W,H));return im[...,None]*np.float32([1,.99,.97])+g[...,None]*np.float32([.95,.62,.36])
white=lambda v=1.:np.full((H,W,3),v,np.float32)*np.float32([.93,.97,.98])
black=lambda:np.zeros((H,W,3),np.float32)
# ---------- монтаж: (от, до, функция(u секунд от начала плана, n кадр)) ----------
S=lambda s,sp=1.,m='night',z0=1.,z1=None,**k:(lambda u,n,d:grade(cam(src(s+u*sp),z0+((z1 or z0)-z0)*u/d,**k),m))
G=lambda f:(lambda u,n,d:f(n))
def flick(f,pat):return lambda u,n,d:f(u,n,d)*pat[int(u*FPS+.01)%len(pat)]
def stk(f,ang,g=1.3,th=.4,n=320):return lambda u,n_,d:streak(f(u,n_,d),ang,n,g,th)
def two(s,m='blue',sp=1.,**k):return lambda u,n,d:(lambda a:pair(a,a[:,::-1]))(grade(cam(src(s+u*sp),**k),m))
exec(open(P_+'/cut.py').read())
CUT.sort(key=lambda c:c[0]);NEED=set()
class _R(dict):
    def __missing__(s,k):NEED.add(k);return np.zeros((720,1080,3),np.uint8)
def plan(ns):                                                           # какие исходные кадры понадобятся
    global FR,cam,grade,streak,pair,bars,bolt;keep=(FR,cam,grade,streak,pair,bars,bolt);FR=_R();z=np.zeros((1,1,3),np.float32)
    cam=lambda *a,**k:z;grade=lambda a,m:z;streak=lambda *a,**k:z;pair=lambda a,b:z;bars=bolt=lambda *a,**k:z
    for n in ns:
        c=at(n/FPS)
        if c:c[2](n/FPS-c[0],n,c[1]-c[0])
        for k in list(NEED):NEED.add(k+1)
    FR,cam,grade,streak,pair,bars,bolt=keep
def at(t):
    r=None
    for c in CUT:
        if c[0]-1e-4<=t<c[1]-1e-4:r=c
    return r
VIG=None
def frame(n):
    global VIG
    t=n/FPS;c=at(t);im=c[2](t-c[0],n,c[1]-c[0]) if c else black()
    if VIG is None:y,x=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.42*np.clip(((x/W-.5)**2*1.5+(y/H-.5)**2*1.5)*1.5,0,1)**1.2)[...,None]
    im=bloom(np.clip(im,0,1.2))*VIG
    for a,g in FLASH:                                                   # вспышка на удар
        if a<=t<a+.32:im=im+(1-im)*g*(1-(t-a)/.32)**2.2
    r=np.random.default_rng(n);gr=cv2.resize(r.standard_normal((H//2,W//2)).astype(np.float32),(W,H))*.024;im=np.clip(im,0,1);im=im+gr[...,None]*(1.15-im*.7)
    im=np.clip(im*.985+.012*np.float32([1.05,.95,.9]),0,1)*255
    im=texts(im,t);f=min(1,t/.1,(DUR-t)/.9);return (im*max(f,0)+.5).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    p,o,a=sys.argv[1:4]
    if '/' in a:
        i,q=map(int,a.split('/'));ns=range(i*N//q,(i+1)*N//q);plan(ns);load(p,NEED)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','medium','-crf','18','-maxrate','16M','-bufsize','24M','-video_track_timescale','25000',o],stdin=subprocess.PIPE)
        for n in ns:e.stdin.write(frame(n).tobytes())
        e.stdin.close();e.wait()
    else:
        ns=[int(float(x)*FPS+.5) for x in a.split(',')];plan(ns);load(p,NEED);os.makedirs(o,exist_ok=True)
        for n in ns:cv2.imwrite(f'{o}/{n:04d}.png',frame(n))
