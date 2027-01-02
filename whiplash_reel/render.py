"""4:3 clip renderer. usage: render.py OUT.mp4 [startframe endframe] | render.py --still T1 T2 ...  (T = output seconds)"""
import cv2,numpy as np,json,math,subprocess,sys,os
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
H0=os.path.dirname(os.path.abspath(__file__)); os.chdir(H0)
FPS=30000/1001; W,H=1440,1080                         # 4:3, full frame
CUT_A,CUT_B=2.32,3.78; END=38.36; CARD=.5
NA=int(CUT_A*FPS); SB=int(CUT_B*FPS); NB=int(END*FPS)-SB; NC=int(CARD*FPS); TOTAL=NA+NB+NC
YEL=(250,246,172);PINK=(250,208,232);WHT=(255,255,255);RED=(222,40,44)
face=np.load("work/face.npy")
def smooth(a,s):
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum();return np.convolve(np.pad(a,3*s,mode="edge"),k,"valid")
NX,NY=smooth(face[:,1,0],22),smooth(face[:,1,1],22)
class Vid:
    def __init__(s,p):s.c=cv2.VideoCapture(p);s.i=0;s.f=None;s.last=-1
    def get(s,i):
        if i==s.last:return s.f
        if i<s.i or i>s.i+40:s.c.set(cv2.CAP_PROP_POS_FRAMES,i);s.i=i
        while s.i<=i:
            ok,f=s.c.read();s.i+=1
            if ok:s.f=f
        s.last=i;return s.f
EYE=Vid("work/eyes.mp4");G,M,G2=Vid("work/graded.mp4"),Vid("work/matte.mp4"),Vid("work/graded.mp4")
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
ease=lambda x:(lambda t:t*t*(3-2*t))(min(max(x,0),1)); out3=lambda x:1-(1-min(max(x,0),1))**3
BEATS=[4.66,5.22,5.8,6.47,7.19,7.91,8.63,9.4,10.1,10.77,11.51,12.26,13.02,13.72,14.41,15.16,15.9,16.69,17.41,18.06,18.71,19.36,20.08,20.75,21.45,22.12,22.82,23.56,24.31,25.03,25.75,26.47,27.14,27.84,28.53,29.25,30.09,30.78,31.53,32.25,32.92,33.64,34.41,35.17,35.89,36.61,37.26]
def pulse(t,d=.28):
    p=[b for b in BEATS if b<=t];return math.exp(-(t-p[-1])/d) if p else 0
# ---------- type ----------
F={"mont":("Montserrat",[900]),"script":("Pacifico-Regular",None),"sub":("Inter-Italic",[28,600])}
@lru_cache(256)
def spr(txt,font,size,col,track=0,skew=0.,pad=40):
    n,ax=F[font];f=ImageFont.truetype(f"fonts/{n}.ttf",size)
    if ax:f.set_variation_by_axes(ax)
    w=int(sum(f.getlength(c)+track for c in txt))+2*pad if track else int(f.getlength(txt))+2*pad
    im=Image.new("L",(w+int(size*.3),int(size*1.5)+2*pad));d=ImageDraw.Draw(im)
    if track:
        x=pad
        for i,c in enumerate(txt):
            d.text((x,pad),c,font=f,fill=255); x+=(f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2]) if i+1<len(txt) else 0)+track
    else:d.text((pad,pad),txt,font=f,fill=255)
    if skew:im=im.transform(im.size,Image.AFFINE,(1,skew,-skew*(size+pad),0,1,0),Image.BICUBIC)
    x0,y0,x1,y1=im.getbbox();im=im.crop((x0-20,y0-20,x1+20,y1+20))
    return np.asarray(im,np.float32)/255,np.array(col[::-1],np.float32)/255
def blit(img,a,col,x,y,op=1.,shadow=0.,mask=None):
    """x,y = top-left of ink"""
    x=int(round(x-20));y=int(round(y-20));h,w=a.shape;X0,Y0=max(x,0),max(y,0);X1,Y1=min(x+w,img.shape[1]),min(y+h,img.shape[0])
    if X1<=X0 or Y1<=Y0 or op<=0:return
    A=a[Y0-y:Y1-y,X0-x:X1-x]*op
    if mask is not None:A=A*mask[Y0:Y1,X0:X1]
    R=img[Y0:Y1,X0:X1]
    if shadow:
        s=cv2.GaussianBlur(A,(0,0),9)*shadow;R*=(1-s)[...,None]
    A=A[...,None];R[:]=R*(1-A)+col*A
def word(img,t,t0,t1,txt,font,size,col,x,y,anchor="l",track=0,skew=0.,mask=None,shadow=.35,dy=18):
    if not t0<=t<t1:return
    a,c=spr(txt,font,size,col,track,skew);e=out3((t-t0)/.22);o=min(e,(t1-t)/.16)
    w=a.shape[1]-40
    x=x-w if anchor=="r" else x-w/2 if anchor=="c" else x
    if e<.9:a=cv2.GaussianBlur(a,(0,0),max(.3,(1-e)*9))
    blit(img,a,c,x,y+(1-e)*dy,o,shadow,mask)
# ---------- camera ----------
def cam(cx,cy,z):
    k=W/1280*z;cx=min(max(cx,640/z),1280-640/z);cy=min(max(cy,480/z),960-480/z)
    return np.float32([[k,0,W/2-cx*k],[0,k,H/2-cy*k]]),k
def warp(img,A,inter=cv2.INTER_CUBIC,border=cv2.BORDER_REPLICATE,size=(W,H)):return cv2.warpAffine(img,A,size,flags=inter,borderMode=border)
def sharp(x,a=.55,s=2.2):return np.clip(x+a*(x-cv2.GaussianBlur(x,(0,0),s)),0,1)
def plate(si,A,k):
    g=warp(G.get(si),A).astype(np.float32)/255;m=warp(M.get(si),A,cv2.INTER_LINEAR)
    if m.ndim==3:m=m[...,0]
    m=np.clip((m.astype(np.float32)/255-.06)/.88,0,1)
    return sharp(g,.35+.25*min(k-1,1.5),1.2*k),m
screen=lambda a,b:1-(1-np.clip(a,0,1))*(1-np.clip(b,0,1))
def room(si,t,cx,cy,z):
    A,k=cam(cx,cy,z);g,m=plate(si,A,k);m3=m[...,None]
    X=(xx-A[0,2])/k;Y=(yy-A[1,2])/k
    v=np.clip(1.14-.6*(((X-665)/820)**2+((Y-480)/720)**2),.45,1.06)[...,None]
    return g*.84*v*(1-m3)+g*1.05*m3
def note(c,x,y,e):                              # hand-drawn eighth-note pair
    q=4;a=np.zeros((180*q,180*q),np.float32);P=lambda *v:tuple(int(k*q) for k in v)
    for X,Y in((38,140),(120,122)):cv2.ellipse(a,P(X,Y),P(24,17),-22,0,360,1,-1,cv2.LINE_AA)
    cv2.line(a,P(58,134),P(58,40),1,7*q,cv2.LINE_AA);cv2.line(a,P(140,116),P(140,22),1,7*q,cv2.LINE_AA);cv2.line(a,P(58,46),P(140,28),1,18*q,cv2.LINE_AA)
    blit(c,cv2.resize(a,(180,180),interpolation=cv2.INTER_AREA),np.array(YEL[::-1],np.float32)/255,x-20,y,e,.35)
# ---------- scenes: return (window image, text-callback on full canvas) ----------
def scA(si,t):                                  # spoken intro
    o=room(si,t,NX[si]+10,480,1.0+.02*t)
    def T(c):
        word(c,t,.98,2.4,"алғашқы","mont",92,YEL,90,150,shadow=.2)
        if t>1.34:note(c,100,262,out3((t-1.34)/.22)*min(1,(2.4-t)/.16))
        word(c,t,1.82,2.4,"достым","script",98,WHT,1345,152,"r",shadow=.2)
    return o,T
def scA2(si,t):                                 # breath before the drop
    u=(t-CUT_B)/(4.62-CUT_B);ec=face[si,[33,263]].mean(0);z=1.5+3.0*ease(u)
    o=room(si,t,NX[si]*(1-u)+ec[0]*u,NY[si]*(1-u)+(ec[1]+6)*u,z);return o*(1-.35*u),None
def scB(si,t):                                  # one long pull-back
    u=(t-4.66)/(13.0-4.66);return room(si,t,NX[si],NY[si]+30*(1-u),2.25*(1.0/2.25)**ease(u*.97+.03)),None
def scC(si,t):                                  # giant eyes (user clip, turned upright) projected on the wall
    u=t-13.02;f=cv2.rotate(EYE.get(int(u*.4*30)),cv2.ROTATE_90_COUNTERCLOCKWISE);k=1.36+.006*u   # 1280x720
    B=np.float32([[k,0,W/2-640*k],[0,k,-60]])
    b=warp(f,B,border=cv2.BORDER_REFLECT_101).astype(np.float32)/255;y=b@np.array([.2,.5,.3],np.float32)
    lo=np.clip((yy-800)/110,0,1);y[905:]=y[840:905].mean(0);y=y*(1-lo)+cv2.GaussianBlur(y,(0,0),45)*lo      # clip ends here: melt into plain skin
    y=cv2.GaussianBlur(y,(0,0),1.2);y=np.clip((y-.13)/.55,0,1)
    op=ease(u/.5)
    A,kk=cam(665,480,1.0);g,m=plate(si,A,kk);z=.94;P=np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H]])
    g=warp(g,P);m=warp(m,P,border=cv2.BORDER_CONSTANT);sm=cv2.GaussianBlur(warp(m,np.float32([[1.03,0,-62],[0,1.03,-8]]),border=cv2.BORDER_CONSTANT),(0,0),11)
    vg=np.clip(1.15-.75*(((xx-720)/1010)**2+((yy-490)/800)**2),.3,1)
    bgL=(y*.92+.05)*vg*(1-.72*sm)*op
    pL=np.clip((g@np.array([.1,.55,.35],np.float32)-.05)*1.28,0,1)
    L1=(bgL*(1-m)+pL*m)[...,None]
    duo=lambda q:np.clip(np.array([.035,.05,.075])*(1-q)+np.array([.66,.87,.99])*q,0,1).astype(np.float32)
    o=duo(np.clip(L1,0,1)**.92)
    col=ease((t-16.69)/.25)                     # colour floods back into him on the beat
    if col>0:o=o*(1-m[...,None]*col)+g*1.06*m[...,None]*col
    r=np.random.default_rng(int(t*12))
    for _ in range(5):cv2.circle(o,(int(r.uniform(0,W)),int(r.uniform(0,H))),int(r.uniform(1,4)),(.06,.07,.09),-1,cv2.LINE_AA)
    if r.random()<.35:
        X=int(r.uniform(0,W-3));o[:,X:X+2]=np.clip(o[:,X:X+2]+.18,0,1)
    o*=.96+.05*r.random()
    return o.astype(np.float32),None
def crop(si,cx,cy,z,w,h,dt=0):
    f=G.get(si) if dt==0 else G2.get(max(si+dt,SB+30));k=w/(1280/z)
    k=max(k,h/960,w/1280);cx=min(max(cx,w/2/k),1280-w/2/k);cy=min(max(cy,h/2/k),960-h/2/k)
    g=warp(f,np.float32([[k,0,w/2-cx*k],[0,k,h/2-cy*k]]),size=(w,h)).astype(np.float32)/255
    return np.clip(sharp(g,.6,1.1*k)*1.02,0,1)
BT=[25.03,26.47,27.84,29.25]
def scE(si,t):                                  # whiplash split-screen on every beat
    f=face[si];eye=f[[33,263]].mean(0);mo=f[[13,14]].mean(0);n=sum(b<=t+1e-3 for b in BT)-1
    bt=BT[n];u=t-bt;q=1+.06*out3(u/1.4);g=6
    o=np.zeros((H,W,3),np.float32);h3=(H-2*g)//3;w2=(W-g)//2;w3=(W-2*g)//3
    if n==0:P=[(0,0,W,h3,eye,6.4),(0,h3+g,W,h3,(mo[0],mo[1]-6),5.6),(0,2*(h3+g),W,h3,(NX[si],830),2.4)]
    elif n==1:P=[(0,0,w2,H,(eye[0]-5,eye[1]+40),8),(w2+g,0,w2,H,(NX[si],NY[si]+40),3)]
    elif n==2:P=[(0,0,W,H,(eye[0],eye[1]+30),3.6)]
    else:P=[(i*(w3+g),0,w3,H,(NX[si],NY[si]+20),6.5) for i in range(3)]
    for i,(x,y,w,h,c,z) in enumerate(P):
        o[y:y+h,x:x+w]=crop(si,c[0],c[1],z*q,w,h,-8*i if n==3 else 0)
    return o,None
def scF(si,t):                                  # back to the room, last slow pull-back
    u=(t-30.78)/(38.3-30.78);z=1.55-.55*ease(u*1.15)
    return room(si,t,NX[si],NY[si]+40,z),None
LYR=json.load(open("lyrics.json"))              # [[start,end,"text"],...] in source seconds -> yellow italic subs
rm=np.zeros((H*2,W*2),np.uint8);cv2.rectangle(rm,(56,0),(W*2-57,H*2-1),255,-1);cv2.rectangle(rm,(0,56),(W*2-1,H*2-57),255,-1)
for a in(56,W*2-57):
    for b in(56,H*2-57):cv2.circle(rm,(a,b),56,255,-1)
RM=cv2.GaussianBlur(cv2.resize(rm,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),1.2)[...,None]
GR=[np.random.default_rng(i).normal(0,1,(H,W)).astype(np.float32) for i in range(6)];GR=[cv2.GaussianBlur(g,(0,0),.8)*1.6 for g in GR]
def finish(o,t,n):
    hl=np.clip(cv2.resize(o,(360,270),interpolation=cv2.INTER_AREA)-.72,0,1);hl=cv2.resize(cv2.GaussianBlur(hl,(0,0),11),(W,H))
    o=screen(o,hl*np.array([.25,.7,1.3],np.float32))                     # warm halation
    fl=max([math.exp(-(t-b)/.10)*a for b,a in[(CUT_B,.35),(4.66,.85),(13.02,.5),(25.03,.35),(30.78,.6)] if t>=b] or [0])
    o=o+fl*np.array([.45,.8,1.],np.float32)
    lum=o.mean(2);o=o+(GR[n%6]*.021*(1-.5*np.clip(lum,0,1)))[...,None]
    return np.clip(o,0,1)*RM
def src(n):return (n if n<NA else SB+n-NA)
def frame(n):
    c=np.zeros((H,W,3),np.float32)
    if n>=NA+NB:
        return (c*255).astype(np.uint8)
    si=src(n);t=si/FPS
    S=scA if n<NA else scA2 if t<4.66 else scB if t<13.02 else scC if t<25.03 else scE if t<30.78 else scF
    o,T=S(si,t);o=finish(o,t,n)
    r=np.random.default_rng(n//2);jx,jy=r.normal(0,.7,2)
    o=cv2.warpAffine(o,np.float32([[1,0,jx],[0,1,jy]]),(W,H))
    c[:]=o
    if T:T(c)
    for a,b,s in LYR:word(c,t,a,b,s,"sub",52,(252,232,70),W/2,H-130,"c")
    if t>37.9:c*=max(0,1-(t-37.9)/.42)
    return (np.clip(c,0,1)*255+np.random.default_rng(n).random((H,W,1))*.999).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="--still":
        for i in sys.argv[2:]:cv2.imwrite(f"work/s_{float(i):05.2f}.jpg",cv2.resize(frame(min(int(float(i)*FPS),TOTAL-1)),(720,540),interpolation=cv2.INTER_AREA))
    elif sys.argv[1]=="--total":print(TOTAL)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30000/1001 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 12 -preset veryfast -threads 1 {sys.argv[1]}".split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
