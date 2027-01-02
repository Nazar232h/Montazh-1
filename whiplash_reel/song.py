"""4:3 cut to the studio song, kinetic lyrics. usage: song.py OUT.mp4 a b | --still T.. | --total   (T = song seconds)"""
import sys,subprocess,math,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import render as R
from render import W,H,FPS,face,NX,NY,ease,out3,xx,yy,warp,plate,cam,crop,blit,screen,RM,GR,EYE,WHT,YEL,PINK
OFF=5.539; DUR=31.0; TOTAL=int(DUR*FPS); S0=round(OFF*FPS)           # the clip is a sing-along to this exact recording
B=[.21,.7,1.16,1.63,2.04,2.48,2.93,3.37,3.81,4.25,4.71,5.2,5.67,6.13,6.57,7.01,7.48,7.94,8.41,8.85,9.29,9.75,10.22,10.68,11.05,11.63,12.07,12.54,12.98,13.42,13.86,14.3,14.74,15.26,15.72,16.14,16.58,17.04,17.51,17.93,18.39,18.83,19.32,19.74,20.22,20.69,21.15,21.59,22.04,22.52,22.96,23.41,23.85,24.33,24.8,25.24,25.7,26.17,26.61,27.07,27.54,27.98,28.42,28.86,29.3]
GRN=(200,255,170);BLU=(36,92,235)
def beat(t):
    k=[b for b in B if b<=t+1e-3];return (len(k)-1,t-k[-1]) if k else (-1,9)
def kick(t):return math.exp(-beat(t)[1]/.13)
# ---------- type ----------
FN={"light":"MontserratAlternates-Light","bold":"MontserratAlternates-Bold","med":"MontserratAlternates-Medium","ital":"MontserratAlternates-SemiBoldItalic","vibes":"GreatVibes-Regular","cond":"Oswald","comic":"PlaypenSans","mono":"BadScript-Regular"}
@lru_cache(64)
def font(n,s):
    f=ImageFont.truetype(f"fonts/{FN[n]}.ttf",s)
    if n in("cond","comic"):f.set_variation_by_axes([700 if n=="cond" else 800])
    return f
TR={"light":-.055,"bold":-.05,"med":-.045,"ital":-.04,"cond":-.02,"comic":-.01}
@lru_cache(128)
def spr(txt,n,s,sx=1.0,arc=0):
    f=font(n,s);p=s;xs=[];x=0
    for i,c in enumerate(txt):
        xs.append(x);x+=(f.getlength(txt[i:i+2])-f.getlength(txt[i+1:i+2]) if i+1<len(txt) else f.getlength(c))+TR.get(n,0)*s
    im=Image.new("L",(int(x)+2*p,int(s*1.5)+2*p+arc))
    if n in("vibes","mono"):ImageDraw.Draw(im).text((p,p),txt,font=f,fill=255)          # keep joins intact
    elif not arc:
        d=ImageDraw.Draw(im)
        for c,q in zip(txt,xs):d.text((p+q,p),c,font=f,fill=255)
    else:                                                                              # letters riding a smile curve
        for c,q in zip(txt,xs):
            w=f.getlength(c);u=(q+w/2)/x*2-1;g=Image.new("L",(int(w)+80,int(s*1.5)+80));ImageDraw.Draw(g).text((40,40),c,font=f,fill=255)
            g=g.rotate(u*math.degrees(math.atan(4*arc/x)),Image.BICUBIC);im.paste(255,(int(p+q-40),int(p-40+arc*(1-u*u))),g)
    x0,y0,x1,y1=im.getbbox();im=im.crop((x0-20,y0-20,x1+20,y1+20))
    if sx!=1:im=im.resize((int(im.width*sx),im.height),Image.LANCZOS)
    return np.asarray(im,np.float32)/255
def wipe(w,u):                                        # letters fade in left -> right
    return np.clip(u*1.45-np.linspace(0,1,w)*1.0,0,.45)/.45
def word(c,t,t0,t1,txt,n,s,col,x,y,a="l",sx=1.,arc=0,din=.30,mode="wipe",mask=None,sh=.42):
    if not t0<=t<t1:return
    m=spr(txt,n,s,sx,arc);w=m.shape[1]-40;u=min((t-t0)/din,1);v=max(0,1-(t1-t)/.22)
    op=np.ones(m.shape[1],np.float32);dy=0
    if mode=="wipe":op=wipe(m.shape[1],u)
    elif mode=="up":                                   # rises out of an invisible slot
        k=int((1-out3(u))*m.shape[0]);mm=np.zeros_like(m);mm[k:]=m[:m.shape[0]-k] if k else m;m=mm
    elif mode=="pop":
        z=.55+.45*out3(u)+.05*math.sin(min(u,1)*math.pi);m=cv2.resize(m,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);op=np.full(m.shape[1],min(1,u*3),np.float32);dy=(spr(txt,n,s,sx,arc).shape[0]-m.shape[0])/2
    if v>0:op=op*(1-wipe(m.shape[1],v))
    w2=m.shape[1]-40;X=x-w2 if a=="r" else x-w2/2 if a=="c" else x+(w-w2)/2
    blit(c,m*op[None,:],np.array(col[::-1],np.float32)/255,X,y+dy,1.,sh,mask)
def box(c,t,t0,t1,x,y,w,h):
    if not t0<=t<t1:return
    e=out3((t-t0)/.25);v=ease((t1-t)/.2);X=int(x+w*e);R_=c[y:y+h,x:X];R_[:]=R_*(1-.86*v)+np.array(BLU[::-1],np.float32)/255*.86*v
def ring(c,t,t0,t1,cx,cy,rx,ry):                      # marker ellipse drawn by hand, 1.25 turns
    if not t0<=t<t1:return
    q=ease((t-t0)/.42)*1.25;s=ease(1-(t1-t)/.25)*1.25;n=int(140*max(q-s,0))
    if n<2:return
    a=np.linspace(s,q,n)*2*math.pi+3.5;g=1+.05*np.sin(a*.5+1)+.035*(a-3.5)/6
    P=np.stack([cx+rx*g*np.cos(a),cy+ry*g*np.sin(a)],1);j=np.zeros((H,W),np.float32)
    for i in range(n-1):cv2.line(j,tuple(int(v*8) for v in P[i]),tuple(int(v*8) for v in P[i+1]),1,int(6+4*math.sin(i/n*math.pi)),cv2.LINE_AA,3)
    c[:]=c*(1-j[...,None])+j[...,None]*np.array(BLU[::-1],np.float32)/255
# ---------- pictures ----------
def room(t,z,dy=0,behind=None):
    si=S0+int(t*FPS);z=z*(1+.014*kick(t));A,k=cam(NX[si],NY[si]+dy,z);g,m=plate(si,A,k);m3=m[...,None]
    X=(xx-A[0,2])/k;Y=(yy-A[1,2])/k;v=np.clip(1.14-.6*(((X-665)/820)**2+((Y-480)/720)**2),.45,1.06)[...,None]
    bg=g*.86*v
    if behind:behind(bg)
    return bg*(1-m3)+g*1.05*m3
def eyes(t,t0,i,col):                                 # one short hit: the stare punches in on every beat
    si=S0+int(t*FPS);f=cv2.rotate(EYE.get(int((i*1.45+(t-t0)*.6)*30)),cv2.ROTATE_90_COUNTERCLOCKWISE)
    n=beat(t)[0]-beat(t0)[0];k=(1.34,1.52,1.72,1.5)[n%4]*(1+.05*kick(t));e=ease((t-t0)/.10)
    M=np.float32([[k,0,W/2-(640+(0,0,-16,0)[n%4])*k],[0,k,400-345*k]])
    b=warp(f,M,border=cv2.BORDER_REFLECT_101).astype(np.float32)/255;y=b@np.array([.2,.5,.3],np.float32)
    Y1=int(min(H-60,720*k+400-345*k-25));lo=np.clip((yy-(Y1-100))/90,0,1);y[Y1:]=y[Y1-60:Y1].mean(0);y=y*(1-lo)+cv2.GaussianBlur(y,(0,0),45)*lo
    y=np.clip((cv2.GaussianBlur(y,(0,0),1.1)-.13)/.55,0,1)
    A,kk=cam(665,480,1.);g,m=plate(si,A,kk);z=.94*(1+.02*kick(t));P=np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H]])
    g=warp(g,P);m=warp(m,P,border=cv2.BORDER_CONSTANT);sm=cv2.GaussianBlur(warp(m,np.float32([[1.03,0,-62],[0,1.03,-8]]),border=cv2.BORDER_CONSTANT),(0,0),11)
    vg=np.clip(1.15-.75*(((xx-720)/1010)**2+((yy-490)/800)**2),.3,1)
    L=((y*.92+.05)*vg*(1-.72*sm)*e);q=(np.clip(L,0,1)**.92)[...,None]
    duo=lambda q:np.array([.035,.05,.075],np.float32)*(1-q)+np.array([.66,.87,.99],np.float32)*q
    o=duo(q);m=m[...,None]
    me=g*1.06 if col else duo(np.clip((g@np.array([.1,.55,.35],np.float32)-.05)*1.28,0,1)[...,None])
    o=o*(1-m)+me*m;r=np.random.default_rng(int(t*12))
    for _ in range(4):cv2.circle(o,(int(r.uniform(0,W)),int(r.uniform(0,H))),int(r.uniform(1,4)),(.06,.07,.09),-1,cv2.LINE_AA)
    return o.astype(np.float32)
def grid(t,P):
    si=S0+int(t*FPS);o=np.zeros((H,W,3),np.float32);u=beat(t)[1];q=1+.05*out3(u/.45)
    for x,y,w,h,c,z,d in P:o[y:y+h,x:x+w]=crop(si,c[0],c[1],z*q,w,h,d)
    return o
G=6;h3=(H-2*G)//3;w2=(W-G)//2;w3=(W-2*G)//3
def cuts(t):                                          # instrumental gap: one layout per beat
    si=S0+int(t*FPS);f=face[si];e=f[[33,263]].mean(0);mo=f[[13,14]].mean(0);N=(NX[si],NY[si]);n=beat(t)[0]-beat(9.29)[0]
    if n==0:P=[(0,0,W,h3,e,6.4,0),(0,h3+G,W,h3,(mo[0],mo[1]-6),5.6,0),(0,2*(h3+G),W,h3,(N[0],830),2.4,0)]
    elif n==1:P=[(0,0,w2,H,(e[0]-5,e[1]+40),8,0),(w2+G,0,w2,H,(N[0],N[1]+40),3,0)]
    elif n==2:P=[(0,0,W,H,(e[0],e[1]+30),3.6,0)]
    else:P=[(0,0,w2,H,(N[0],N[1]+40),3,0),(w2+G,0,w2,H,(e[0]+5,e[1]+40),8,0)]
    return grid(t,P)
def shot(t):
    if t<5.67:
        def band(bg):
            for i in range(-5,6):                     # the held "a" spreads out behind him
                if i==0:continue
                word(bg,t,1.18+.06*abs(i),3.3,"а","comic",330,YEL,720+i*205,150+14*math.sin(t*5+i),"c",mode="pop",sh=.25)
        return room(t,2.05-.75*ease(t/5.67),20,band)
    if t<7.01:return eyes(t,5.67,0,False)
    if t<9.29:return room(t,1.75-.15*(t-7.01)/2.28,45)
    if t<11.05:return cuts(t)
    if t<12.98:return room(t,1.38+.08*(t-11.05),60)
    if t<14.74:return eyes(t,12.98,1,True)
    if t<16.42:
        si=S0+int(t*FPS);o=grid(t,[(i*(w3+G),0,w3,H,(NX[si],NY[si]+25),6.3,-6*(2-i)) for i in range(3)])
        for i,b in enumerate((14.75,15.26,15.74)):o[:,i*(w3+G):i*(w3+G)+w3]*=.22+.78*ease((t-b)/.10)
        return o
    if t<20.22:return room(t,1.06+.20*ease((t-16.42)/3.8),40)
    if t<21.59:return eyes(t,20.22,2,True)
    if t<23.85:return room(t,1.8-.18*(t-21.59)/2.26,45)
    if t<25.7:
        si=S0+int(t*FPS);e=face[si,[33,263]].mean(0);o=grid(t,[(0,0,w2,H,(e[0]-5,e[1]+40),7,0),(w2+G,0,w2,H,(NX[si],NY[si]+40),3,0)]);o[:,w2:]*=.3+.7*ease((t-24.33)/.1);return o
    return room(t,1.95-.95*ease((t-25.7)/5.3),50*(1-ease((t-25.7)/5.3)))
def lyrics(c,t):
    w=lambda *a,**k:word(c,t,*a,**k)
    w(.19,2.95,"ай-","light",130,WHT,400,712);w(.67,2.95,"ай-","bold",190,YEL,585,675);w(1.17,2.95,"а","vibes",330,PINK,830,720,din=.5)
    w(3.76,5.6,"маған","light",112,WHT,392,655);w(4.32,5.6,"жымия","vibes",270,PINK,440,752,din=.6)
    w(7.42,9.24,"өкпелейсің","cond",215,YEL,720,690,"c",sx=.92,din=.55);w(8.40,9.24,"сен","vibes",230,WHT,985,888,din=.3)
    w(11.05,12.93,"ҚАБАҚ","comic",170,WHT,720,735,"c",mode="pop",din=.25);ring(c,t,11.12,12.93,720,805,395,120);w(11.60,12.93,"бұртия","ital",92,WHT,720,925,"c",arc=34,din=.5)
    for i,(b,s,f,z,k,y) in enumerate([(14.75,"ай","light",200,WHT,790),(15.26,"ай","bold",230,YEL,770),(15.74,"а","vibes",400,PINK,745)]):w(b,16.42,s,f,z,k,i*(w3+G)+w3/2,y,"c",din=.18)
    w(16.58,18.15,"(ай-ай-а)","med",185,GRN,720,770,"c",mode="up",din=.35)
    w(18.26,20.17,"сені","vibes",290,PINK,395,660,din=.35);bw=spr("қызғана","bold",128).shape;box(c,t,18.78,20.19,640,838,bw[1]-40+56,bw[0]-40+50);w(18.82,20.17,"қызғана","bold",128,WHT,668,863,din=.45,sh=0)
    w(20.24,21.55,"(сені","med",92,WHT,690,860,"r");w(20.52,21.55,"қызғана)","med",92,YEL,716,860)
    w(21.95,23.8,"өзгеге","cond",250,YEL,395,660,sx=.95,din=.45);w(22.70,23.8,"қалай","mono",210,WHT,705,800,din=.5)
    w(24.10,25.66,"(өзгеге","med",140,GRN,w2/2,835,"c",mode="up",sh=.75);w(24.52,25.66,"қалай)","med",140,GRN,w2+G+w2/2,835,"c",mode="up",sh=.75)
    w(25.93,28.6,"аламын","vibes",270,PINK,330,650,din=.45);w(26.34,28.6,"қия?","comic",250,YEL,735,775,mode="pop",din=.28)
FL=[(0,.5),(5.67,.45),(7.01,.3),(9.29,.35),(11.05,.25),(12.98,.45),(16.42,.25),(20.22,.45),(21.59,.3),(23.85,.25),(25.7,.55)]
def frame(n):
    t=n/FPS;o=shot(t)
    hl=np.clip(cv2.resize(o,(360,270),interpolation=cv2.INTER_AREA)-.72,0,1);hl=cv2.resize(cv2.GaussianBlur(hl,(0,0),11),(W,H))
    o=screen(o,hl*np.array([.25,.7,1.3],np.float32))
    o=o+sum(a*math.exp(-(t-b)/.07) for b,a in FL if 0<=t-b<.5)*np.array([.45,.8,1.],np.float32)
    o=np.clip(o+(GR[n%6]*.021)[...,None],0,1).astype(np.float32)
    lyrics(o,t)
    j=np.random.default_rng(n//2).normal(0,.7,2);o=cv2.warpAffine(o,np.float32([[1,0,j[0]],[0,1,j[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)*RM
    o*=ease((DUR-.05-t)/1.0)
    return (np.clip(o,0,1)*255+np.random.default_rng(n).random((H,W,1))*.999).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="--still":
        for i in sys.argv[2:]:cv2.imwrite(f"work/k_{float(i):05.2f}.jpg",cv2.resize(frame(int(float(i)*FPS)),(720,540),interpolation=cv2.INTER_AREA))
    elif sys.argv[1]=="--total":print(TOTAL)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30000/1001 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 12 -preset veryfast -threads 1 {sys.argv[1]}".split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
