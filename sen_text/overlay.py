#!/usr/bin/env python3
"""Типографика поверх готового эдита; сами кадры не меняются.
overlay.py <видео> <маски> <выход.mp4> <часть/всего>   или   overlay.py <видео> <маски> <папка> 1.5,3.0,..."""
import sys,os,math,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);P_=os.path.dirname(os.path.abspath(__file__));W,H,FPS,N=1600,1080,30,897
cl=lambda x:min(max(x,0.),1.);ss=lambda x:cl(x)**2*(3-2*cl(x));out=lambda x:1-(1-cl(x))**3
hx=lambda s:np.float32([int(s[i:i+2],16) for i in(4,2,0)]);CREAM,PINK,WHITE='fbf6ae','f9cdea','ffffff'
FONT=dict(bold=('Montserrat',800,-.045),light=('Montserrat',500,-.05),chunk=('Rubik',900,-.035),cond=('FiraSansExtraCondensed-ExtraBoldItalic',None,-.02),script=('GreatVibes-Regular',None,0))
_f={}
def F(k,s):
    if (k,s) not in _f:
        n,w,_=FONT[k];f=ImageFont.truetype(f'{P_}/fonts/{n}.ttf',s,layout_engine=ImageFont.Layout.BASIC)
        if w:f.set_variation_by_axes([w])
        _f[k,s]=f
    return _f[k,s]
class T:
    """слово: шрифт, кегль, цвет, x и базовая линия y, время появления и ухода; behind — за персонажем"""
    def __init__(s,tx,k,sz,col,x,y,t0,t1,behind=0,al='l',sh=.42,dur=.24):
        f=F(k,sz);tr=FONT[k][2]*sz;xs=[f.getlength(tx[:i])+tr*i for i in range(len(tx))];w=f.getlength(tx)+tr*(len(tx)-1);g=60;w0,h0=int(w)+2*g+int(sz*.3),int(sz*1.7)+2*g;i=Image.new('L',(w0,h0));d=ImageDraw.Draw(i);b=g+int(sz*1.1)
        if k=='script':d.text((g,b),tx,font=f,fill=255,anchor='ls',stroke_width=max(2,sz//75),stroke_fill=255)
        else:
            for ch,q in zip(tx,xs):
                j=Image.new('L',(w0,h0));ImageDraw.Draw(j).text((g+q,b),ch,font=f,fill=255,anchor='ls');i=Image.fromarray(np.maximum(np.asarray(i),np.asarray(j)))
        a=np.asarray(i,np.float32)/255;q=np.clip(cv2.GaussianBlur(a,(0,0),16)*.8+cv2.GaussianBlur(a,(0,0),5)*.25,0,1)*sh*(1-a);s.sp=np.dstack([a[...,None]*hx(col)+q[...,None]*np.float32([30,14,18]),a+q]).astype(np.float32)
        s.x=x-{'l':0,'c':w/2,'r':w}[al]-g+w0/2;s.y=y-b+h0/2;s.t0,s.t1,s.behind,s.wipe,s.w,s.g,s.dur,s.big=t0-.08,t1,behind,k=='script',w,g,dur,sz>150
        s.name=tx
    def draw(s,im,t,m):
        if not s.t0<=t<s.t1:return
        u=(t-s.t0)/s.dur;a=ss((s.t1-t)/.16)
        sp=s.sp
        if s.wipe:                                                      # каллиграфия «пишется» слева направо
            u=(t-s.t0)/(s.dur*1.7);X=np.arange(sp.shape[1],dtype=np.float32);e=s.g+(s.w+220)*ss(u);sp=sp*np.clip((e-X)/150,0,1)[None,:,None]
        else:a*=ss(u)
        k=(.965+.035*out(u*.8))*(1+.010*(t-s.t0));h,w=sp.shape[:2];y=s.y+(1-out(u))*10;M=np.float32([[k,0,s.x-k*w/2],[0,k,y-k*h/2]]);x0,y0=max(int(M[0,2])-1,0),max(int(M[1,2])-1,0);x1,y1=min(int(M[0,2]+k*w)+2,W),min(int(M[1,2]+k*h)+2,H)
        if x1<=x0 or y1<=y0:return
        M[:,2]-=(x0,y0);q=cv2.warpAffine(sp,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)*a
        if s.behind and m is not None:q=q*(1-m[y0:y1,x0:x1,None])
        r=im[y0:y1,x0:x1];r*=1-q[...,3:];r+=q[...,:3]
exec(open(P_+'/layout.py').read())
def mask(d,n):
    p=f'{d}/{n:04d}.png';m=cv2.imread(p,0)
    if m is None:return None
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;return np.clip((m-.35)/.4,0,1)
def frame(im,n,md):
    t=n/FPS;L=[w for w in TX if w.t0<=t<w.t1];im=im.astype(np.float32);m=mask(md,n) if any(w.behind for w in L) else None
    for w in sorted(L,key=lambda w:-w.behind):w.draw(im,t,m)
    return (im+.5).clip(0,255).astype(np.uint8) if L else im.astype(np.uint8)
if __name__=='__main__':
    src,md,o,a=sys.argv[1:5];FL='flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic'
    dec=lambda k,n:subprocess.Popen(['ffmpeg','-v','error','-i',src,'-frames:v',str(n),'-vf',f'fps=30:start_time=0,tpad=stop=-1:stop_mode=clone,trim=start_frame={k},setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc:{FL},format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    rd=lambda p:np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    if '/' in a:
        p,q=map(int,a.split('/'));A,B=p*N//q,(p+1)*N//q;d=dec(A,B-A)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf',f'scale=out_color_matrix=bt709:out_range=tv:{FL},format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','medium','-crf','14','-video_track_timescale','30000',o],stdin=subprocess.PIPE)
        for n in range(A,B):e.stdin.write(frame(rd(d),n,md).tobytes())
        e.stdin.close();e.wait()
    else:
        os.makedirs(o,exist_ok=True)
        for x in a.split(','):n=int(float(x)*FPS+.5);cv2.imwrite(f'{o}/{n:04d}.png',frame(rd(dec(n,1)),n,md))
