"""AH!YAH!MAH lyric edit, yakuza / samurai, 4:3 1440x1080@30.   python3 film.py            -> full render
                                                             python3 film.py p out.png t1 t2 ...  -> contact sheet"""
import cv2, numpy as np, math, os, sys, subprocess, functools
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from art import *; from lyrics import parse
cv2.setNumThreads(1); FPS,DUR,OUT = 30,37.5,'ahyahmah_yakuza_4x3.mp4'
NEON,CYN = (190,60,255),(235,200,40)
LY = parse(); START = [l[0][0][1] for l in LY]
KICK = [.07,.45,.67,1.28,3.26,3.88,4.48,5.27,5.8,6.47,7.08,7.66,8.09,8.39,9.67,10.27,10.88,11.67,12.46,12.89,13.48,14.08,14.49,14.79,16.07,16.68,17.28,18.08,18.61,18.88,19.27,19.88,20.47,20.87,21.28,22.47,23.08,23.68,24.46,24.87,25.27,28.84,29.45,30.06,30.67,31.06,31.65,32.04,32.65,33.25,33.88,34.26,34.84,35.26,35.85,36.46]
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def bg(c): a=np.empty((H,W,3),np.uint8); a[:]=c; return a
def grad(c1,c2):
    u=np.linspace(0,1,H)[:,None,None]; return np.broadcast_to(np.array(c1)*(1-u)+np.array(c2)*u,(H,W,3)).astype(np.uint8).copy()
FT={'a':'fonts/Anton-Regular.ttf','b':'fonts/ProtestRevolution-Regular.ttf','k':'fonts/YujiBoku-Regular.ttf','d':'fonts/DelaGothicOne-Regular.ttf'}
@functools.lru_cache(None)
def font(f,s): return ImageFont.truetype(FT[f],s)
YYm,XXm = np.mgrid[0:H,0:W].astype(np.float32)

# ---------- type
@functools.lru_cache(4000)
def mask(txt, f, px, sy, x0, w, var, rough):                 # one syllable, torn edge
    F=font(f,px); a,d=F.getmetrics(); im=Image.new('L',(w,a+d+40),0); ImageDraw.Draw(im).text((x0,20),txt,font=F,fill=255); m=np.asarray(im,np.float32)
    m=cv2.resize(m,(w,int(m.shape[0]*sy)))
    if rough:
        h=m.shape[0]; g=rnd(var,len(txt),px); n=[cv2.resize(g.standard_normal((h//9+2,w//9+2)).astype(np.float32),(w,h),interpolation=2)*rough for _ in (0,1)]
        X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); m=cv2.remap(m,X+n[0],Y+n[1],1)
    return m
def comp(C, m, x, y, col, a=1.):
    h,w=m.shape; x,y=int(x),int(y); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    q=(m[y0-y:y1-y,x0-x:x1-x]*(a/255))[...,None]; r=C[y0:y1,x0:x1]; r[:]=(r*(1-q)+np.array(col,np.float32)*q).astype(np.uint8)
@functools.lru_cache(None)
def layout(word, f, mw, mh, sy):
    txt=''.join(word); px=400; F=font(f,px); b=F.getbbox(txt); px=int(min(400*mw/(b[2]-b[0]),400*mh/((b[3]-b[1])*sy),760)); F=font(f,px); b=F.getbbox(txt)
    xs=[F.getlength(txt[:sum(map(len,word[:i]))]) for i in range(len(word)+1)]; return px,xs,b
def bigword(C, w, t, cx, cy, mw, mh, f='a', col=BONE, acc=R, out=K, sy=1.25, rot=0., shake=1., dissolve=0.):
    syl=tuple(s for s,_ in w); px,xs,b=layout(syl,f,mw,mh,sy); p=60; tw=b[2]-b[0]; wd=int(tw)+2*p+20; var=int(t*12)%3; R_=2.2 if f=='a' else 1.2
    x=cx-tw/2-p-b[0]; hbox=mask('A',f,px,sy,p,200,0,0).shape[0]; mid=(20+(b[1]+b[3])/2)*sy; y=cy-mid
    cur=max([i for i,(_,s) in enumerate(w) if s<=t+1e-3]+[-1]); solid=np.zeros((hbox,wd),np.float32); ghost=solid.copy(); hot=solid.copy()
    for i,(s,st) in enumerate(w):
        m=mask(s,f,px,sy,int(p+xs[i]),wd,var+i,R_)
        if i<=cur:
            q=1+.32*math.exp(-(t-st)*22)
            if q>1.01: c=(p+(xs[i]+xs[i+1])/2,mid); m=cv2.warpAffine(m,np.array([[q,0,c[0]*(1-q)],[0,q,c[1]*(1-q)]]),(wd,hbox))
            solid=np.maximum(solid,m)
            if i==cur and t-st<.11: hot=np.maximum(hot,m)
        else: ghost=np.maximum(ghost,m)
    if dissolve>0:
        g=rnd(int(t*8)); n=cv2.resize(g.random((hbox//14+2,wd//14+2)).astype(np.float32),(wd,hbox),interpolation=2); solid=solid*np.clip((n-dissolve*1.15)*14+1,0,1)
    if rot:
        M=cv2.getRotationMatrix2D((wd/2,mid),math.degrees(rot),1); solid,ghost,hot=[cv2.warpAffine(m,M,(wd,hbox)) for m in (solid,ghost,hot)]
    e=cv2.getStructuringElement(2,(19,19)); full=np.maximum(solid,ghost)
    comp(C,cv2.dilate(solid,e),x+5,y+7,out); 
    if dissolve==0: gl=cv2.morphologyEx(ghost,cv2.MORPH_GRADIENT,np.ones((5,5))); comp(C,gl,x,y,col,.55)
    comp(C,solid,x,y,col); comp(C,hot,x,y,acc)
def karaoke(C, line, t):                                      # whole phrase on a film strip at the bottom
    s=' '.join(''.join(p for p,_ in w) for w in line); px=52; F=font('a',px); L=F.getlength(s)
    if L>1290: px=int(px*1290/L); F=font('a',px); L=F.getlength(s)
    C[H-92:H]=K; im=Image.new('L',(W,80),0); d=ImageDraw.Draw(im); x=(W-L)/2; done=x; d.text((x,40),s,font=F,fill=95,anchor='lm'); sung=''
    k=0
    for wi,w in enumerate(line):
        for p,st in w:
            if st<=t: sung+=p
            else: k=1; break
        if k: break
        sung+=' '
    d.text((x,40),sung,font=F,fill=255,anchor='lm'); comp(C,np.asarray(im,np.float32),0,H-88,BONE); e=x+F.getlength(sung.rstrip()); cv2.line(C,(int(x),H-14),(int(max(e,x+1)),H-14),R,5)
@functools.lru_cache(None)
def kj(s, px, f='k', vert=True):
    F=font(f,px); n=len(s); w,h=(px+40,int(px*1.04)*n+40) if vert else (px*n+40,px+60); im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    for i,c in enumerate(s): d.text((w/2,20+px*(.52+1.04*i)) if vert else (20+px*(.5+i),h/2),c,font=F,fill=255,anchor='mm')
    return np.asarray(im,np.float32)
def kanji(C, s, x, y, px, col, f='k', a=1.): m=kj(s,px,f); comp(C,m,x-m.shape[1]/2,y,col,a)
def hanko(C, s, x, y, px=70): 
    m=kj(s,px,'k'); h,w=m.shape; cv2.rectangle(C,(int(x-w/2),int(y)),(int(x+w/2),int(y+h)),R,-1); cv2.rectangle(C,(int(x-w/2)+6,int(y)+6),(int(x+w/2)-6,int(y+h)-6),BONE,2); comp(C,m,x-w/2,y,BONE)
def slash(C, u, y0, y1, seam=R, gap=70, wid=16):                # the frame is cut in two and slides apart
    if u<=0 or u>=1: return C
    g=ease(u/.35)*(1-ease((u-.55)/.45)); k=(y1-y0)/W; o=np.empty_like(C); d=int(gap*g); up=cv2.warpAffine(C,np.float64([[1,0,-d],[0,1,-d*k-d*.35]]),(W,H),borderMode=2); dn=cv2.warpAffine(C,np.float64([[1,0,d],[0,1,d*k+d*.35]]),(W,H),borderMode=2)
    m=(YYm<y0+k*XXm)[...,None]; o=np.where(m,up,dn).astype(np.uint8); w=wid*g+34*max(0,1-u/.12); raw(o,np.array([(-20,y0),(W/2,(y0+y1)/2-w),(W+20,y1),(W/2,(y0+y1)/2+w)],float),BONE if u<.1 else seam); return o

# ---------- scenes: return canvas and text style
def st(cy=770,mw=1240,mh=330,**k): return dict(cy=cy,mw=mw,mh=mh,**k)
def crescent(C, x, y, r, a0, a1, col, w=.34):
    if abs(a1-a0)<.02: return
    a=np.linspace(a0,a1,40); q=np.sin(np.linspace(0,1,40)*math.pi)**.7*w; raw(C,np.vstack([np.column_stack([x+r*np.cos(a),y+r*np.sin(a)]),np.column_stack([x+r*(1-q)*np.cos(a),y+r*(1-q)*np.sin(a)])[::-1]]),col)
def hills(C,col,y,amp,seed): g=rnd(seed); p=g.uniform(0,6,3); x=np.arange(0,W+20,20); raw(C,np.vstack([np.column_stack([x,y-amp*(np.sin(x/260+p[0])+.6*np.sin(x/120+p[1])+.3*np.sin(x/57+p[2]))]),[(W,H),(0,H)]]),col)
def s_moon(t,u,n,T0):
    if t>=2.98:
        C=bg(BONE); a=-2.5+3.0*ease((t-2.98)/.14); crescent(C,760,560,640,-2.5,a,R); slasher(C,T(560,990,1.12),t,a,.9); return C,st(740,1150,400,col=R,out=K,acc=K)
    if t>=2.38: C=bg(R); disc(C,W/2,430,390,K); ronin(C,T(W/2,1010,.98),t,K,BONE); return C,st(760,1200,430,col=BONE,out=K,acc=K)
    C=grad(K,(10,6,40)); disc(C,W/2,1150-720*ease(t/1.5),330+20*u,R); hills(C,(12,8,34),760,40,1); torii(C,250,860,.62,(14,8,44)); pagoda(C,1220,880,.52,(14,8,44)); hills(C,K,900,26,3)
    ronin(C,T(W/2,930+8*t,.60+.05*t),t); petals(C,t,4,30,(60,40,230)); return C,st(790,1200,300,col=BONE)
def s_boss(t,u,n,T0):
    z=[1.0,1.22,1.5,1.1][n%4]+.05*u; c=[(K,DR),(R,K),(K,R),(BONE,R)][n%4]; C=bg(c[0]); disc(C,W/2,430,430,c[1])
    if n%4==0: kanji(C,'極道',150,120,190,R); kanji(C,'仁義',W-150,120,190,R)
    boss(C,T(W/2,900+(z-1)*330,z,.02*math.sin(t*2),n%2==1),t,.6*abs(math.sin(t*13)),lens=CYN if n%4==3 else R); return C,st(815,1260,300)
def s_draw(t,u,n,T0):
    C=grad(K,(26,10,14)); p=ease((t-T0)/1.0)*.8; k=1.75; L=640; M=T(260,690,k,-.17); o=np.array([(0,-26),(L*.5,-44),(L*.95,-82),(L+16,-104),(L*.96,-26),(L*.5,18),(0,28)],float)
    disc(C,1010,360,300,DR); for_=T(M.x-p*L*k*.38,M.y+p*L*k*.38*.17,k,-.17); M2=T(M.x+p*L*k*.42,M.y-p*L*k*.42*.17,k,-.17)
    katana(C,for_,L); fill(C,M2,o,(20,16,22)); fill(C,M2,[(0,-28),(40,-30),(40,28),(0,30)],GOLD,False); brush(C,M2,[(50,-16),(L*.5,-32),(L*.95,-70)],[3,5,2],(110,90,110)); brush(C,M2,[(120,-34),(140,10),(125,60),(150,120)],[12,14,12,3],R)
    g=(t-T0)*1.3%1; q=for_([(20+g*L*.8,-14-g*g*40)])[0]
    for a in (0,math.pi/2): brush(C,T(*q,1,a+.3),[(-120,0),(0,0),(120,0)],[1,12,1],(255,255,255))
    hanko(C,'武士道',1310,640,84); return C,st(400,1180,300) if False else st(300,1180,330)
def s_crew(t,u,n,T0):
    c=[(R,K,None),(K,K,R),(BONE,K,None)][n%3]; C=bg(c[0]); z=.80+.28*u
    if n%3==1: disc(C,W/2,420,400,DR)
    else: kanji(C,'組',W/2,30,560,DR if n%3==0 else R,a=.55 if n%3==0 else .9)
    for i,(x,d) in enumerate(((-560,.78),(560,.78),(-300,.9),(300,.9),(0,1.04))): walker(C,T(W/2+x*z*1.1,980+190*(z-.8)*3*d,d*z*.98),t,i,c[1],c[2],BONE,R,[2,1,0,2,1][i])
    return C,st(800,1240,300,col=BONE if n%3!=2 else BONE)
def s_slash(t,u,n,T0):
    ks=[q for w in LY[START.index(T0)] for _,q in w if q<=t+.02]; lt=max(t-ks[-1],0); n=n+len(ks)-1; c=[(R,K,BONE,BONE),(K,R,None,R),(BONE,K,None,R)][n%3]; C=bg(c[0]); fl=n%2==1
    e=ease(lt/.16); a=-2.5+3.0*e; x=560 if not fl else W-560; g=rnd(n)
    for _ in range(26): y=g.uniform(0,H); q=g.uniform(100,700); xx=(g.uniform(0,W)+(2600*t if not fl else -2600*t))%(W+700)-350; raw(C,np.array([(xx-q,y),(xx,y-g.uniform(1,5)),(xx+q,y)]),c[3] if c[0]!=R else DR)
    m=T(x+(1-e)*-160*(1 if not fl else -1),1000,1.12,0,fl); 
    P=C.copy(); crescent(P,560+90,560,660,-2.5,a,c[3]); C=P[:,::-1].copy() if fl else P; slasher(C,m,t,a,.5+.6*e,c[1],None,R if c[1]!=R else BONE); C=slash(C,(lt-.05)/.32,820 if not fl else 300,300 if not fl else 820,R if c[0]!=R else BONE,46)
    return C,st(815,1240,310,col=BONE if c[0]!=BONE else R)
def sign(C,s,x,y,px,col):
    m=kj(s,px,'d'); h,w=m.shape; q=C.copy(); cv2.rectangle(q,(int(x-w/2),int(y)),(int(x+w/2),int(y+h)),(18,10,18),-1); C[:]=q; cv2.rectangle(C,(int(x-w/2),int(y)),(int(x+w/2),int(y+h)),col,5,16); comp(C,m,x-w/2,y,tuple(int(.55*v+110) for v in col))
def s_alley(t,u,n,T0):
    C=grad((40,8,30),(80,20,70)); z=1+.14*u; X=lambda x:W/2+(x-W/2)*z; Y=lambda y:560+(y-560)*z
    for s in (0,1):
        f=(lambda p:np.array([(X(x if s==0 else W-x),Y(y)) for x,y in p]))
        for i,(a,b,h0,h1,c) in enumerate(((430,560,150,330,(46,14,40)),(230,430,-60,120,(32,10,30)),(-40,230,-400,-120,(20,8,22)))):
            raw(C,f([(a,h0),(b,h1),(b,760+(2-i)*-30+i*40),(a,820+i*110),(a,H)]),c)
            g=rnd(i,s)
            for wy in range(5):
                if g.random()<.7: yy=h1+90+wy*95; raw(C,f([(b-30,yy),(b-85,yy-6),(b-85,yy+44),(b-30,yy+46)]),[(60,150,230),(150,60,190),(40,24,50)][int(g.integers(3))])
    fk=lambda i:1 if (int(t*15)+i*3)%17 else .3
    for i,(s,x,y,px,c) in enumerate((('居酒屋',340,60,96,NEON),('任侠',1090,40,120,R),('侍',520,250,90,CYN),('刀',935,300,80,GOLD),('夜',150,250,150,CYN),('龍',1300,300,150,NEON))): sign(C,s,X(x),Y(y),int(px*z),tuple(int(v*fk(i)) for v in c))
    hz=int(Y(770)); fl=cv2.GaussianBlur(cv2.resize(C[max(hz-(H-hz)*2,0):hz][::-1],(W,H-hz)),(0,0),7); C[hz:]=(fl*.55).astype(np.uint8)
    if n%2==0: walker(C,T(W/2,1010,.98+.05*u),t,0,K,NEON,BONE,R,1)
    else: [walker(C,T(W/2+x,1000+abs(x)*-.1,.86+.05*u),t,i,K,CYN,BONE,R,w) for i,(x,w) in enumerate(((-270,2),(270,1),(0,0)))]
    rain(C,t,(210,180,200)); return C,st(800,1240,290,acc=NEON)
def s_bamboo(t,u,n,T0):
    cut=0 if t<12.18 else ease((t-12.18)/.3)*(1+.7*max(0,t-12.6)); C=grad((196,226,214),(120,176,150)); disc(C,W/2,400,300,R)
    bamboo(C,t,(110,150,112),(80,120,84),7,cut or None,12); bamboo(C,t,(44,78,46),K,2,cut or None,8); a=2.6 if t<12.18 else 2.6-3.3*ease((t-12.18)/.13)
    if t>=12.18 and t<12.5: crescent(C,820,560,640,2.6,a,BONE,.3)
    slasher(C,T(640,1010,1.02),t,a,.9 if cut else .3); 
    return C,st(790,1220,320,cuts=[12.18,12.68])
def s_back(t,u,n,T0):
    z=[.95,1.35,1.0,1.7][n%4]+.10*u; C=bg([R,K,GOLD,K][n%4]); 
    if n%4 in (0,2): kanji(C,'鯉',150,90,230,K); kanji(C,'魂',W-150,90,230,K)
    tattoo_back(C,T(W/2+[0,120,0,-60][n%4],[640,560,640,420][n%4],z,.03*math.sin(t*1.7)),t); return C,st(830,1240,280)
def s_tree(t,u,n,T0):
    C=grad((90,70,225),(150,190,250)); disc(C,900,420,250,BONE); hills(C,(110,80,200),760,40,5); pagoda(C,1190,860,.62,(60,30,110)); torii(C,840,900,.55,(40,20,190)); hills(C,(50,24,70),930,20,2)
    tree(C,330,1050,1.2,t); ronin(C,T(900,1010,.66),t); grass(C,t,K); petals(C,t*1.4,3,70,(190,165,255),1.4); return C,st(790 if t<15.28 else 470,1260,330 if t<15.28 else 420,rep=t>=15.28)
def s_duel(t,u,n,T0):
    d=t-T0; C=grad((16,10,60),(40,90,220)); disc(C,W/2,470,330,(120,215,250)); hills(C,(24,30,110),800,34,6); go=ease((u-.42)/.10); fin=u>.55
    x0=330+(780)*go; x1=W-330-(780)*go; a=-1.2+1.6*go
    if 0<go<1: raw(C,np.array([(0,560),(W/2,548),(W,560),(W/2,572)],float),BONE)
    slasher(C,T(x0,1000,.86),t,a if not fin else .5,.3+.8*go,K,None,R); slasher(C,T(x1,1000,.86,0,True),t,a if not fin else .5,.3+.8*go,(20,10,74),None,BONE); grass(C,t,K,H-60,150,170); petals(C,t,9,30,(120,190,250),1.6)
    C=slash(C,(u-.46)/.16,560,560,R,40); return C,st(300,1240,300)
def s_koi(t,u,n,T0):
    C=bg(IND); seigaiha(C,96,(120,70,40),IND,(150,110,80),t*40%96); 
    for i in range(2):
        a=t*1.5+i*math.pi; koi(C,T(W/2+330*math.cos(a),470+230*math.sin(a),.95,a+math.pi),t+i*2,R if i==0 else K,BONE if i==0 else GOLD)
    g=rnd(4)
    for i in range(9): x,y=g.uniform(60,W-60),g.uniform(40,H-160); sakura(C,x+20*math.sin(t+i),y,g.uniform(26,60),t*.4+i,(160,130,245) if i%2 else BONE,GOLD,K)
    return C,st(800,1240,310)
def s_rain(t,u,n,T0):
    C=grad((44,30,24),(110,80,66)); disc(C,W/2,400,300,(150,130,120)); hills(C,(56,40,34),780,44,8); hills(C,(30,20,18),900,24,9); ronin(C,T(W/2,1010,.88+.10*u),t,K,None,True,1.6); grass(C,t*1.6,K); rain(C,t,(215,205,200),170)
    if 24.18<=t<24.40: C=C[:,:,:]; C[:]=(np.repeat(C.mean(2,keepdims=True),3,2)*np.array([.12,.06,1.35])).clip(0,255)
    return C,st(800,1240,310)
def s_quiet(t,u,n,T0):
    C=grad((8,6,20),(20,12,70)); disc(C,W/2,440,360+14*math.sin(t),R); hills(C,K,930,14,4); tree(C,1240,1060,.95,t); ronin(C,T(560,990,.80+.05*u),t,K,None,n%2==0 or True,.6); grass(C,t,K); petals(C,t*.8,5,60,(150,120,245)); kanji(C,'桜',130,70,190,BONE,a=.9); return C,st(800,1240,300,acc=R)
def s_uo(t,u,n,T0):
    i=START.index(T0)-17; f=[s_boss,s_slash,s_crew,s_back,s_alley,s_slash][i%6]; C,_=f(t,u,[2,0,0,1,0,2][i],T0); d=t-T0; return C,st(500,300,1000,sy=1.5+1.2*math.sin(min(d/.5,1)*math.pi),col=BONE,noline=True,uo=True)
def s_end(t,u,n,T0):
    C=grad(K,(8,6,30)); d=t-T0; disc(C,W/2,450,370,R); hills(C,K,950,12,4); ronin(C,T(W/2,1010,.86),t); grass(C,t,K); petals(C,t,6,50,(150,120,245)); 
    q=ease(d/.25); kanji(C,'仁義',190,150,int(210),BONE,a=q); 
    if d>.45: kanji(C,'武士',W-190,150,210,BONE,a=ease((d-.45)/.2))
    return C,None
SC = [(0,s_moon),(1,s_boss),(2,s_draw),(3,s_crew),(4,s_slash),(5,s_alley),(6,s_bamboo),(7,s_back),(8,s_tree),(9,s_duel),(10,s_boss),(11,s_crew),(12,s_koi),(13,s_rain),(14,s_alley),(15,s_duel),(16,s_quiet)]+[(i,s_uo) for i in range(17,23)]
SEG = [(START[i],f) for i,f in SC]+[(35.65,s_end)]; CUTS=[2.98,12.18,12.68,21.3]

def frame(i):
    t=i/FPS+1e-4; k=max(j for j,(s,_) in enumerate(SEG) if s<=t+.02); T0,f=SEG[k]; T1=SEG[k+1][0] if k+1<len(SEG) else DUR; g=rnd(i)
    n=sum(1 for q in KICK if T0+.12<q<=t); C,s=f(t,(t-T0)/(T1-T0),n,T0); C=np.ascontiguousarray(C)
    if s:
        L=LY[k]; cur=[w for w in L if w[0][1]<=t+.02][-1]; cur=cur if cur else L[0]; a={q:s[q] for q in ('col','acc','out','sy') if q in s}; dis=max(0,(t-30.0)/1.5) if k==16 else 0
        fnt='b' if f in (s_rain,s_quiet,s_tree) else 'a'
        if s.get('rep'):
            for j in (0,2,1): bigword(C,cur,t,W/2,s['cy']+(j-1)*300,s['mw'],290,fnt,BONE if j==1 else R,sy=1.1)
        elif s.get('uo'):
            for x,c in ((205,'U'),(W-205,'O')): bigword(C,[(c,T0)],t+.02,x,s['cy'],s['mw'],s['mh'],'a',**a)
        else: bigword(C,cur,t+.02,W/2,s['cy'],s['mw'],s['mh'],fnt,dissolve=dis,rot=0 if f is s_uo else .035*(1 if n%2 else -1),**a)
    for c in CUTS:
        if 0<=t-c<.36: C=slash(C,(t-c)/.36+.01,900,200) if c!=12.68 else slash(C,(t-c)/.36+.01,250,840)
    dk=min([t-q for q in KICK if q<=t]+[9]); p=math.exp(-dk*13); cutp=math.exp(-(t-T0)*16); calm=f in (s_quiet,s_end)
    M=cv2.getRotationMatrix2D((W/2,H/2),math.degrees(.007*math.sin(t*2.1)+(0 if calm else .016*p*(1 if n%2 else -1))),1.025+(.02 if calm else .075)*p+.08*cutp); M[:,2]+=(8*math.sin(t*3.3)+g.normal()*(3 if calm else 16)*p,6*math.cos(t*2.7)+g.normal()*(3 if calm else 16)*p)
    C=cv2.warpAffine(C,M,(W,H),borderMode=2).astype(np.float32)
    if not calm and (T1-t<.055 or (0<=t-T0<.04 and k)):          # diagonal whip between scenes, as in the reference
        q=95; ker=np.zeros((q,q),np.float32); cv2.line(ker,(int(q*.28),0),(int(q*.72),q-1),1,2); C=cv2.filter2D(C,-1,ker/ker.sum())
    sp=int(2+(4 if calm else 12)*p); C[:,:,2]=np.roll(C[:,:,2],sp,1); C[:,:,0]=np.roll(C[:,:,0],-sp,1)
    if not calm and g.random()<.06:
        for _ in range(3): y=int(g.integers(0,H-90)); hh=int(g.integers(10,70)); C[y:y+hh]=np.roll(C[y:y+hh],int(g.integers(-130,130)),1)
    B=C[:H-92].copy() if False else C
    C=cv2.remap(B,MX,MY,1); q=cv2.resize(C,(360,270),interpolation=3); q=np.maximum(q-90,0); C+=cv2.resize(cv2.GaussianBlur(q,(0,0),8),(W,H))*(.40 if f is s_alley else .16)
    if s and not s.get('noline'): C=np.clip(C,0,255).astype(np.uint8); karaoke(C,LY[k],t+.02); C=C.astype(np.float32)
    C=(C-128)*1.05+128; C*=VIG; C*=LINES; C+=cv2.resize(g.standard_normal((H//2,W//2)).astype(np.float32),(W,H))[...,None]*7
    if t>36.6: C*=max(0,1-(t-36.6)/.75)
    return np.clip(C,0,255).astype(np.uint8)
nx,ny=(XXm/W-.5)*2,(YYm/H-.5)*2; r2=nx*nx+ny*ny; q_=(1+.02*r2)/1.04; MX,MY=((nx*q_/2+.5)*W).astype(np.float32),((ny*q_/2+.5)*H).astype(np.float32)
VIG=(1-.09*r2**1.3)[...,None]; LINES=np.where((np.arange(H)//2)%2,.95,1.).astype(np.float32)[:,None,None]
ENC=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-b:v','9M','-maxrate','16M','-bufsize','18M','-pix_fmt','yuv420p','-threads','1']
def part(a):
    k,i0,i1=a; p=subprocess.Popen(ENC+[f'p{k:02d}.part.mp4'],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); return k
if __name__=='__main__':
    if len(sys.argv)>1:
        ts=[float(x) for x in sys.argv[3:]]
        with Pool(4) as P: im=P.map(frame,[int(t*FPS+.5) for t in ts],1)
        im=[cv2.putText(cv2.resize(a,(480,360),interpolation=3),f'{t}',(6,24),0,.7,(0,255,0),2) for a,t in zip(im,ts)]
        while len(im)%4: im.append(im[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]))
    else:
        N=int(DUR*FPS); n=16; e=np.linspace(0,N,n+1).astype(int)
        with Pool(4) as P:
            for k in P.imap_unordered(part,[(k,e[k],e[k+1]) for k in range(n)],1): print('part',k,flush=True)
        open('list.part.mp4','w').write(''.join(f"file 'p{k:02d}.part.mp4'\n" for k in range(n)))
        subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.part.mp4','-i','audio.wav','-map','0:v','-map','1:a','-c:v','copy','-af','afade=t=out:st=36.6:d=0.8','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart',OUT])
        for k in range(n): os.remove(f'p{k:02d}.part.mp4')
        os.remove('list.part.mp4')
