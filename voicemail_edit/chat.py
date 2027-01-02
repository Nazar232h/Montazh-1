import cv2,numpy as np
from PIL import Image,ImageDraw
from text import font,R,C,G
FPS=30000/1001
# t0,t1, photo, (crop cx,cy,zoom), photo pop, sharpen, lead words, big lines, extra bubble
SEG=[
(11.4,14.05,'ox',(.5,.12,1),11.85,12.5,'меня@11.55 взяли@11.85 в@12.48',[('ОКСФОРД@12.58',R,'big',1000,1335)],None),
(19.75,22.25,'946',(.5,.62,1.0),20.0,20.4,'я@19 только@19 что@19 заезжала@19.86',[('К@20.32 ТЕБЕ@20.46 ДОМОЙ@20.66',R,'big',1000,1315)],'но@21.25 тебя...@21.42'),
(24.7,26.6,'364',(.5,.5,1.0),24.95,25.35,'я@24.74 сейчас@24.94 еду@25.22',[('В@25.45 АЭРОПОРТ@25.52',R,'big',1000,1315)],None),
(27.3,29.55,'1073',(.5,.5,1.0),27.45,27.8,'курс@26 по@26 одному@26 предмету@27.36',[('НАЧИНАЕТСЯ@27.86',R,'big',1000,1300),('СОВСЕМ@28.38 СКОРО@28.72',C,'thin',860,1462)],None),
(36.0,38.5,'129',(.57,.6,1.25),36.15,36.4,'то@35 есть@35',[('НАМ@36.4 С@36.84 ТОБОЙ@37.06',C,'big',1000,1315)],None)]
PW,PH,PX,PY=930,720,60,500
def e(x): x=np.clip(x,0,1); return 1-(1-x)**3
def spring(x): x=max(0,x); return 1-np.exp(-5.2*x)*np.cos(7*x)
def rr(w,h,r):
    m=Image.new('L',(w*2,h*2)); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,fill=255); return np.asarray(m.resize((w,h),Image.LANCZOS),'f')/255
def photo(n,cr):
    i=cv2.imread(f'ph/hi/{n}.jpg'); h,w=i.shape[:2]; W,H=PW+80,PH+70; s=max(W/w,H/h)*cr[2]
    i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); h,w=i.shape[:2]; x=int((w-W)*cr[0]); y=int((h-H)*cr[1]); i=i[y:y+H,x:x+W].astype('f')/255
    L=(i@np.array([.114,.587,.299],'f'))[...,None]; i=L+(i-L)*.72; L2=np.clip(L,0,1)
    i=np.clip(i,0,1)**1.5*.95*(np.array([1.12,.98,.80],'f')*(1-L2)+np.array([.88,.84,.80],'f')*L2)   # same dusk split-tone
    yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j]; return (i*(1-.3*np.clip(xx**2*.5+yy**2*.6,0,1))[...,None]).astype('f')
class Seg:
    def __init__(s,d):
        s.t0,s.t1,n,cr,s.tp,s.ts,lead,big,extra=d; s.ph=photo(n,cr); sm=cv2.resize(s.ph,(36,32),interpolation=cv2.INTER_AREA); s.bl=cv2.GaussianBlur(cv2.resize(sm,(PW+80,PH+70),interpolation=cv2.INTER_CUBIC),(0,0),12)
        s.pm=rr(PW,PH,46); s.lead=s.words(lead,'r',60); s.extra=s.words(extra,'r',60) if extra else None
        s.big=[]
        for ws,col,fk,wd,y in big:
            W=[w.rsplit('@',1) for w in ws.split()]; tx=' '.join(w for w,_ in W); z=200*wd/font(fk,200).getlength(tx); f=font(fk,z); x0=540-wd/2
            for k,(w,t) in enumerate(W):
                x=x0+f.getlength(' '.join(q for q,_ in W[:k])+(' ' if k else '')); p=int(z*.4); im=Image.new('L',(int(f.getlength(w))+2*p,int(z*1.7))); ImageDraw.Draw(im).text((p,int(z*1.15)),w,font=f,fill=255,anchor='ls')
                s.big.append((float(t),np.asarray(im,'f')/255,np.array(col[::-1],'f')/255,x-p,y-int(z*1.15),z))
    def words(s,ws,fk,z):
        W=[w.rsplit('@',1) for w in ws.split()]; f=font(fk,z); out=[]; 
        for k,(w,t) in enumerate(W): out.append((w,float(t),f.getlength(' '.join(q for q,_ in W[:k])+(' ' if k else ''))))
        return f,out,f.getlength(' '.join(w for w,_ in W))
    def bubble(s,spec,t):
        f,W,tot=spec; vis=[(w,a,x) for w,a,x in W if a<=t]
        if not vis: return None
        # width grows smoothly with the newest word
        w_,a_,x_=vis[-1]; prev=vis[-2][2]+f.getlength(vis[-2][0]) if len(vis)>1 else 60; now=x_+f.getlength(w_); cw=prev+(now-prev)*e((t-a_)*FPS/4)
        w=int(cw)+84; h=112; im=Image.new('RGBA',(w,h)); m=Image.fromarray((rr(w,h,46)*255).astype('u1')); im.paste((38,52,64,255),(0,0),m); d=ImageDraw.Draw(im)
        for q,a,x in vis: d.text((42+x,77),q,font=f,fill=(243,240,230,int(255*min(1,.5+(t-a)*FPS*.25))),anchor='ls')
        im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel('A')),np.asarray(m)))); return np.asarray(im,'f')/255
def paste(img,rgb,m,x,y,sc=1.,ox=0.,oy=0.):
    """rgb HxWx3 BGR or colour; m mask; scaled around (ox,oy) fraction"""
    h,w=m.shape; X=x+w*ox*(1-sc); Y=y+h*oy*(1-sc); W2,H2=int(w*sc)+3,int(h*sc)+3; x0,y0=int(np.floor(X)),int(np.floor(Y)); M=np.float32([[sc,0,X-x0],[0,sc,Y-y0]])
    mm=cv2.warpAffine(m.astype('f'),M,(W2,H2)); c=cv2.warpAffine(rgb,M,(W2,H2),borderMode=cv2.BORDER_REPLICATE) if getattr(rgb,'ndim',0)==3 else None
    a0,b0,a1,b1=max(0,x0),max(0,y0),min(1080,x0+W2),min(1920,y0+H2)
    if a1<=a0 or b1<=b0: return
    sl=(slice(b0-y0,b1-y0),slice(a0-x0,a1-x0)); k=mm[sl][...,None]; r=img[b0:b1,a0:a1]; r*=1-k; r+=k*(c[sl] if c is not None else rgb)
HDR=None
def header(img,t,al):
    im=Image.new('RGBA',(1080,170)); d=ImageDraw.Draw(im); cy=85
    d.line([(74,cy-22),(52,cy),(74,cy+22)],fill=(226,52,34,255),width=7,joint='curve')
    av=Image.new('RGBA',(208,208)); q=ImageDraw.Draw(av); q.ellipse((0,0,207,207),fill=(122,36,28,255)); q.text((104,106),'О',font=font('b',100),fill=(243,240,230,255),anchor='mm'); im.alpha_composite(av.resize((104,104),Image.LANCZOS),(112,cy-52))
    d.text((244,cy-8),'Она',font=font('b',46),fill=(243,240,230,255),anchor='ls'); d.text((244,cy+38),'записывает голосовое'+'.'*(1+int(t*3)%3),font=font('r',32),fill=(150,178,190,255),anchor='ls')
    a=np.asarray(im,'f')/255; paste(img,a[...,2::-1].copy(),a[...,3]*al,0,150)
S=None
def active(t):
    global S
    for k,d in enumerate(SEG):
        if d[0]<=t<d[1]:
            if S is None: S={}
            if k not in S: S[k]=Seg(d)
            return S[k]
def draw(img,t,s):
    f=(t-s.t0)*FPS; g=(s.t1-t)*FPS; k=float(e(min(1,(f+1)/5))*min(1,g/3))
    sm=cv2.resize(img,(135,240),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(sm,(0,0),5),(1080,1920),interpolation=cv2.INTER_CUBIC)*.55
    img=img*(1-k)+b*k; header(img,t,k)
    p=(t-s.tp); u=float(e(p*FPS/5)) if p>=0 else 0.; slide=(1-k)*60
    lb=s.bubble(s.lead,t)
    if lb is not None:
        y=1150+(PY-136-1150)*u; paste(img,lb[...,2::-1].copy(),lb[...,3]*k,PX,y+slide)
    if p>=0:
        z=.55+.45*spring(p*1.6); sh=min(1,max(0,(t-s.ts)*FPS/5)); q=(t-s.tp)/(s.t1-s.tp); zz=1+.05*q; H,W=s.ph.shape[:2]
        M=np.float32([[zz,0,PW/2-W/2*zz],[0,zz,PH/2-H/2*zz]]); src=s.bl*(1-sh)+s.ph*sh if sh<1 else s.ph; c=cv2.warpAffine(src,M,(PW,PH),flags=cv2.INTER_LINEAR)
        if sh<1:
            o=c.copy(); cv2.circle(o,(PW//2,PH//2),58,(.05,.04,.03),-1,cv2.LINE_AA); c=c*(1-.55*(1-sh))+o*.55*(1-sh); o=c.copy(); pr=min(1,p/(s.ts-s.tp)); cv2.ellipse(o,(PW//2,PH//2),(42,42),-90+t*200%360,0,40+300*pr,(.92,.94,.95),6,cv2.LINE_AA); c=c*sh+o*(1-sh)
        paste(img,c,s.pm*min(1,p*FPS/3+.3)*k,PX,PY+slide,z,0,1)
    if s.extra:
        x=s.bubble(s.extra,t)
        if x is not None: z=.6+.4*spring((t-s.extra[1][0][1])*2); paste(img,x[...,2::-1].copy(),x[...,3]*k,PX,1385,z,0,1)
    for t0,m,col,x,y,z in s.big:
        if t<t0: continue
        n=(t-t0)*FPS; a=min(1,.55+.25*n)*k; sc=1+.06*max(0,1-n/4)
        paste(img,np.zeros(3,'f'),cv2.GaussianBlur(m,(0,0),z*.07)*a*.65,x+z*.03,y+z*.04,sc,.5,.5); paste(img,col,m*a,x,y,sc,.5,.5)
    return img
