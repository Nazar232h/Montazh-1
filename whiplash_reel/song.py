"""4:3 cut to the studio song, kinetic lyrics. usage: song.py OUT.mp4 a b | --still T.. | --total   (T = song seconds)"""
import sys,subprocess,math,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import render as R
from render import W,H,FPS,face,NX,NY,ease,out3,xx,yy,warp,plate,cam,crop,blit,screen,RM,GR,EYE,WHT,YEL,PINK
R.G,R.G2=R.Vid('work/plain.mp4'),R.Vid('work/plain.mp4')          # natural colours, no grade
FB,TB=[],[]                                                        # face / text boxes of the current frame, for --check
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
ZK=[(0,1.0),(9.3,1.8),(18.4,1.08),(26.2,1.85),(31.2,1.0)]
def Z(t):                                             # one continuous slow zoom under the whole song, never resets at a cut
    for (a,x),(b,y) in zip(ZK,ZK[1:]):
        if t<=b:u=(t-a)/(b-a);return math.exp(math.log(x)+(math.log(y)-math.log(x))*(.5-.5*math.cos(math.pi*u)))
    return ZK[-1][1]
def fbox(si,A,clip=(0,0,W,H)):
    p=face[si]@A[:,:2].T+A[:,2];a,b=p.min(0),p.max(0);return (max(a[0],clip[0]),max(a[1],clip[1]),min(b[0],clip[2]),min(b[1],clip[3]))
def room(t):
    si=S0+int(t*FPS+.5);A,k=cam(NX[si],NY[si]+35,Z(t));g,_=plate(si,A,k)
    FB.append(fbox(si,A));return g
SEG=[(5.67,7.01,7.45),(12.98,14.74,14.74),(20.22,21.59,22.03)]       # stare: on beat, off beat, last frame of the way back
def smooth5(x):x=min(max(x,0),1);return x*x*x*(x*(6*x-15)+10)
def stare(t,i):
    """He never cuts: the room behind him opens like eyelids onto the girl's eyes, then the lids close back into the room."""
    t0,t1,t2=SEG[i];si=S0+int(t*FPS+.5)
    hard=t2==t1;e0,e1=(t1-.44,t1-.02) if hard else (t1-.20,t1+.30)                # closing window (ends on the cut when a cut follows)
    go=smooth5((t-t0+.42)/.78)*(1 if hard else 1-smooth5((t-t1+.34)/.78))           # where he is: 0 room framing, 1 stare framing
    op=smooth5((t-t0+.32)/.50)*(1-smooth5((t-e0)/(e1-e0)))                          # how far the lids are open
    Ar,kr=cam(NX[si],NY[si]+35,Z(t));Ae,ke=cam(665,480,1.);z=.94*1.035**(t-t0);ke*=z
    Ae=np.float32([[ke,0,Ae[0,2]*z+(1-z)*W/2],[0,ke,Ae[1,2]*z+(1-z)*H]])
    n=np.array([NX[si],NY[si]]);pr=Ar[:,:2]@n+Ar[:,2];pe=Ae[:,:2]@n+Ae[:,2];k=math.exp(math.log(kr)*(1-go)+math.log(ke)*go);p=pr*(1-go)+pe*go
    A=np.float32([[k,0,p[0]-k*n[0]],[0,k,p[1]-k*n[1]]]);FB.append(fbox(si,A))
    g,m=plate(si,A,k)
    if op<=.001:return g
    m=warp(R.M.get(si) if R.M.get(si).ndim==2 else R.M.get(si)[...,0],A,cv2.INTER_LINEAR,cv2.BORDER_CONSTANT).astype(np.float32)/255;m=np.clip((m-.06)/.88,0,1)
    f=cv2.rotate(EYE.get(int((i*1.45+max(t-t0+.4,0)*.6)*30)),cv2.ROTATE_90_COUNTERCLOCKWISE)
    q=1.34*1.13**(t-t0)*(1+.30*(1-op));cy=400;M=np.float32([[q,0,W/2-640*q],[0,q,cy-345*q]])
    b=warp(f,M,border=cv2.BORDER_REFLECT_101).astype(np.float32)/255
    Y1=int(min(H-60,720*q+cy-345*q-25));lo=np.clip((yy-(Y1-100))/90,0,1)[...,None];b[Y1:]=b[Y1-60:Y1].mean(0);b=b*(1-lo)+cv2.GaussianBlur(b,(0,0),45)*lo
    sm=cv2.GaussianBlur(warp(m,np.float32([[1.03,0,-62],[0,1.03,-8]]),border=cv2.BORDER_CONSTANT),(0,0),11);b=b*(1-.55*sm)[...,None]
    # lids: almond opening, both corners run out of the frame as it widens
    hw=W*(.42+.95*op);u=np.clip(np.abs(xx-W/2)/hw,0,1);arc=(1-u*u)**1.15
    up=cy+14*(1-op)-arc*(1150*op**1.55);dn=cy+14*(1-op)+arc*(1500*op**1.7)
    d=np.minimum(yy-up,dn-yy);sl=min(op/.05,1);ap=np.clip(d/7+.5-(1-sl)*.5,0,1)*np.clip((1-u)*9,0,1)                         # soft lid edge
    if op<.999:
        rim=np.exp(-np.clip(-d,0,None)/(16+40*op))*(1-ap)*np.clip((1-u)*3,0,1)*sl                    # shadow the lids throw on the room
        inner=np.exp(-np.clip(d,0,None)/34)*ap                                      # and on the eyes
        g=g*(1-.55*(rim*(1-m))[...,None]);b=b*(1-.6*inner[...,None])
    a=(ap*(1-m))[...,None]
    return (g*(1-a)+b*a).astype(np.float32)
def grid(t,P,t0):
    si=S0+int(t*FPS+.5);o=np.zeros((H,W,3),np.float32);q=1.045**(t-t0)
    for x,y,w,h,c,z,d in P:
        o[y:y+h,x:x+w]=np.clip(crop(si,c[0],c[1],z*q,w,h,d)/1.02,0,1);kk=max(w/1280*z*q,h/960,w/1280)
        cx=min(max(c[0],w/2/kk),1280-w/2/kk);cy=min(max(c[1],h/2/kk),960-h/2/kk);FB.append(fbox(max(si+d,0),np.float32([[kk,0,x+w/2-cx*kk],[0,kk,y+h/2-cy*kk]]),(x,y,x+w,y+h)))
    return o
G=6;h3=(H-2*G)//3;w2=(W-G)//2;w3=(W-2*G)//3
def cuts(t):                                          # instrumental gap: one layout per beat
    si=S0+int(t*FPS+.5);f=face[si];e=f[[33,263]].mean(0);mo=f[[13,14]].mean(0);N=(NX[si],NY[si]);n=beat(t)[0]-beat(9.29)[0]
    if n==0:P=[(0,0,W,h3,e,6.4,0),(0,h3+G,W,h3,(mo[0],mo[1]-6),5.6,0),(0,2*(h3+G),W,h3,(N[0],830),2.4,0)]
    elif n==1:P=[(0,0,w2,H,(e[0]-5,e[1]+40),8,0),(w2+G,0,w2,H,(N[0],N[1]+40),3,0)]
    elif n==2:P=[(0,0,W,H,(e[0],e[1]+30),3.6,0)]
    else:P=[(0,0,w2,H,(N[0],N[1]+40),3,0),(w2+G,0,w2,H,(e[0]+5,e[1]+40),8,0)]
    return grid(t,P,9.29)
def shot(t):
    for i,(a,b,c) in enumerate(SEG):
        if a-.42<=t<c:return stare(t,i)
    if t<5.67:
        return room(t)
    if t<9.29:return room(t)
    if t<11.05:return cuts(t)
    if t<12.98:return room(t)
    if t<16.42:
        si=S0+int(t*FPS+.5);o=grid(t,[(i*(w3+G),0,w3,H,(NX[si],NY[si]+25),6.3,-6*(2-i)) for i in range(3)],14.74)
        for i,b in enumerate((14.75,15.26,15.74)):o[:,i*(w3+G):i*(w3+G)+w3]*=.22+.78*ease((t-b)/.10)
        return o
    if t<20.22:return room(t)
    if t<23.85:return room(t)
    if t<25.7:
        si=S0+int(t*FPS+.5);e=face[si,[33,263]].mean(0);o=grid(t,[(0,0,w2,H,(e[0]-5,e[1]+62),4.7,0),(w2+G,0,w2,H,(NX[si],NY[si]+40),3,0)],23.85);o[:,w2:]*=.3+.7*ease((t-24.33)/.1);return o
    return room(t)
BASE=984
@lru_cache(128)
def drop(txt,n,s):                                    # ink top relative to the baseline
    f=font(n,s);return f.getbbox(txt)[1]-f.getmetrics()[0]
def row(c,t,t1,it,cx=W/2,gap=24):
    ws=[spr(x[1],x[2],x[3]).shape[1]-40 for x in it];x0=cx-(sum(ws)+gap*(len(it)-1))/2
    for (b,tx,n,s,col,mode),w in zip(it,ws):
        y=BASE+drop(tx,n,s)
        if mode=="ring":ring(c,t,b+.06,t1,x0+w/2,BASE-38,w/2+52,74)
        if mode=="box":box(c,t,b-.04,t1+.02,int(x0-22),BASE-84,int(w+44),118)
        if b<=t<t1:
            TB.append((x0,y,x0+w,y+spr(tx,n,s).shape[0]-40))
            if mode=="ring":TB.append((x0-70,BASE-118,x0+w+70,BASE+42))
        word(c,t,b,t1,tx,n,s,col,x0,y,mode={"ring":"pop","box":"wipe"}.get(mode,mode),din=.45 if n=="vibes" else .32,sh=0 if mode=="box" else .5)
        x0+=w+gap
def lyrics(c,t):
    row(c,t,2.95,[(.19,"ай-","light",92,WHT,"wipe"),(.67,"ай-","bold",112,YEL,"wipe"),(1.17,"а","vibes",190,PINK,"wipe")],gap=8)
    row(c,t,5.6,[(3.76,"маған","light",88,WHT,"wipe"),(4.32,"жымия","vibes",165,PINK,"wipe")])
    row(c,t,9.24,[(7.42,"өкпелейсің","cond",118,YEL,"wipe"),(8.40,"сен","vibes",165,WHT,"wipe")])
    row(c,t,12.93,[(11.05,"ҚАБАҚ","comic",92,WHT,"ring"),(11.60,"бұртия","ital",84,WHT,"wipe")],gap=84)
    for i,a in enumerate([(14.75,"ай","light",110,WHT,"wipe"),(15.26,"ай","bold",120,YEL,"wipe"),(15.74,"а","vibes",210,PINK,"wipe")]):row(c,t,16.42,[a],i*(w3+G)+w3/2)
    row(c,t,18.15,[(16.58,"(ай-ай-а)","med",100,GRN,"up")])
    row(c,t,20.17,[(18.26,"сені","vibes",170,PINK,"wipe"),(18.82,"қызғана","bold",88,WHT,"box")],gap=46)
    row(c,t,21.55,[(20.24,"(сені","med",84,WHT,"wipe"),(20.52,"қызғана)","med",84,YEL,"wipe")])
    row(c,t,23.8,[(21.95,"өзгеге","cond",122,YEL,"wipe"),(22.70,"қалай","mono",118,WHT,"wipe")])
    row(c,t,25.66,[(24.10,"(өзгеге","med",92,GRN,"up")],w2/2);row(c,t,25.66,[(24.52,"қалай)","med",92,GRN,"up")],w2+G+w2/2)
    row(c,t,28.6,[(25.93,"аламын","vibes",168,PINK,"wipe"),(26.34,"қия?","comic",118,YEL,"pop")],gap=34)
FL=[(0,.5),(9.29,.35),(11.05,.25),(16.42,.25),(23.85,.25),(25.7,.55)]
def frame(n):
    FB.clear();TB.clear();t=n/FPS;o=shot(t)
    o=o+sum(a*math.exp(-(t-b)/.07) for b,a in FL if 0<=t-b<.5)*np.float32(.55)
    o=np.clip(o+(GR[n%6]*.008)[...,None],0,1).astype(np.float32)
    lyrics(o,t)
    o=o*RM
    o*=ease((DUR-.05-t)/1.0)
    return (np.clip(o,0,1)*255+np.random.default_rng(n).random((H,W,1))*.999).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="--still":
        for i in sys.argv[2:]:cv2.imwrite(f"work/k_{float(i):05.2f}.jpg",cv2.resize(frame(int(float(i)*FPS)),(720,540),interpolation=cv2.INTER_AREA))
    elif sys.argv[1]=="--check":                       # smallest gap between any text and any face, px
        k=int(sys.argv[2]);bad=[];mn=1e9
        for n in range(k,TOTAL,20):
            frame(n)
            for a in TB:
                mn=min(mn,1080-a[3]) if a[3]>1040 else mn
                for f in FB:
                    if f[2]>f[0] and f[3]>f[1]:
                        d=max(a[0]-f[2],f[0]-a[2],a[1]-f[3],f[1]-a[3]);mn=min(mn,d)
                        if d<25:bad.append((round(n/FPS,2),round(float(d))))
        print("min gap",round(float(mn)),"bad",bad[:12])
    elif sys.argv[1]=="--total":print(TOTAL)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30000/1001 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 12 -preset veryfast -threads 1 {sys.argv[1]}".split(),stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
