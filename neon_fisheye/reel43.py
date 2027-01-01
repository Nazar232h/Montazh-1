"""4:3 cut: round fisheye, performer in the middle of it, kinetic lyrics. usage as render.py (needs WORKDIR/mix.wav from sfx.py)"""
import sys,os,math,subprocess as sp,numpy as np,cv2
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
import render as r
from render import blur,samp,grade,back,over,fnoise,starpoly,poly,N1,N2,ICE,YEL,WHT,RED,BLU,BLK,src,WK,HERE,FPS,END,BEATS
W,H=1440,1080; DO=1040; RO=DO/2; DI=1044; RI=DI/2; CX,CY=720,540
yy,xx=np.mgrid[0:DI,0:DI].astype(np.float32); U=(xx-RI+.5)/RI; V=(yy-RI+.5)/RI; RR=np.sqrt(U*U+V*V)
th=math.radians(56); FS=np.tan(np.minimum(RR,1.02)*th)/math.tan(th)/np.maximum(RR,1e-4); BU,BV=U*FS,V*FS
CM=np.clip((.992-RR)*RI/2,0,1); VIG=np.clip(1.06-.5*np.clip(RR,0,1)**5,0,1)
r.W,r.H,r.D,r.R=W,H,DI,RI
# t0, kind, clip, background, height of source frame on screen(px), roll, extras.  kind: d=disc performer, f=full cutaway, c=cutaway on the disc, y=colour card
# One shot per sung phrase, cut exactly where the phrase starts. Each take was picked because the mouth is in view for that
# whole phrase (take b hides it too often). a = neon look; c,d = black-and-white look. 'cc' = a mirrored pair ("fooling myself").
SH=[(0,'d','a','storm',800,0,{}),            # себебі
 (1.29,'d','d','storm',740,7,{}),            # тоқтатпасаң
 (2.29,'d','c','burst',980,0,{}),            # дер кезінде
 (3.71,'d','a','v1610',800,0,{}),            # мен де есімді
 (4.67,'d','d','v50951',740,7,{}),           # білмей кетем
 (6.04,'d','c','v52312',980,0,{}),           # бұл сезімді
 (6.96,'d','a','v50951',800,0,{}),           # еш сезімге
 (8.40,'d','d','v1610',740,7,{}),            # теңеуге
 (9.17,'d','c','v50951',980,0,{}),           # келмейді
 (10.17,'d','a','storm',800,0,{}),           # екен, суретіңнен
 (11.71,'d','c','v1610',830,0,{}),           # көзімді алмай
 (13.12,'d','a','burst',800,0,{}),           # күнде осылай
 (14.04,'d','cc','burst',800,0,{}),          # өзімді алдаймын
 (15.46,'d','a','storm',800,0,{}),           # табайықшы-ау
 (16.50,'d','d','storm',740,7,{}),           # бір амалын
 (17.62,'d','d','v50951',790,7,{}),          # бара жатыр
 (18.72,'d','c','burst',830,0,{})]           # төзім қалмай
# lettering: four faces mixed (WORKDIR/type/): N NauryzRedKeds, M TD Mars, C Christopher, K brush marker. No outlines anywhere.
N,M,C,K='nauryz.ttf','mars.otf','chris.ttf','marker.ttf'
_f={}; _g={}
def font(fn,sz):
    if (fn,sz) not in _f: _f[fn,sz]=ImageFont.truetype(f'{WK}/type/{fn}',sz)
    return _f[fn,sz]
SX={K:.84}; TR={N:-.01,M:-.035,C:0,K:-.02}
def size_for(word,fn,width,hmax):
    f=font(fn,200); b=f.getbbox(word); w=f.getlength(word)*SX.get(fn,1)+TR[fn]*200*len(word); return int(200*min(width/w,hmax/(b[3]-b[1])))
def brush(a,seed):
    """dry-marker look: slanted, condensed, frayed edge, streaks that run with the stroke"""
    h,w=a.shape; rs=seed*37; yy_,xx_=np.mgrid[0:h,0:w].astype(np.float32); cx,cy=w/2,h/2
    n=samp(N2,xx_*2.2+rs,yy_*2.2); mx=cx+(xx_-cx)/SX[K]+(yy_-cy)*.20/SX[K]+(n-.5)*h*.030; my=yy_+(samp(N2,xx_*2+90,yy_*2+rs)-.5)*h*.022
    a=cv2.remap(a,mx,my,cv2.INTER_LINEAR); d=(xx_*.35-yy_)
    st=samp(N2,d*.5+rs*3,(xx_+yy_*.35)*6.5+rs); gr=samp(N1,xx_*1.1+rs*5,yy_*1.1+rs*2); cut_=np.clip((st*.8+gr*.5-.90)*8,0,1); return a*(1-.85*cut_)
def glyphs(word,fn,size,col):
    key=(word,fn,size,col)
    if key not in _g:
        f=font(fn,size); b=f.getbbox(word); pad=int(size*.75); x=0; o=[]; sx=SX.get(fn,1); h=b[3]+2*pad
        for i,ch in enumerate(word):
            ln=f.getlength(ch); w=int(ln)+2*pad; im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((pad,pad),ch,font=f,fill=255); a=np.asarray(im,np.float32)/255
            if fn==K: a=brush(a,i+len(word)*7+ord(ch)%50)
            a=a[...,None]; o.append((np.concatenate([np.array(col,np.float32)/255*a,a],2),x+ln*sx/2,ch)); x+=ln*sx+TR[fn]*size
        _g[key]=(o,x-TR[fn]*size,pad+(b[1]+b[3])/2)
    return _g[key]
r.glyphs=glyphs; r.WOBBLE=0; r.EDGE=1
# start, end, [(onset, word, face, max width, max height, colour, x, y, in front?, animation)]
TOP,BOT=200,925     # first word of a phrase above the head, the next one below the chin: lips stay clear
LYR=[(.38,1.29,[(.38,'Себебі',C,760,250,WHT,720,BOT,1,'pop')]),
 (1.29,2.29,[(1.29,'ТОҚТАТПАСАҢ',N,1330,230,YEL,720,BOT,1,'fly')]),
 (2.29,3.71,[(2.29,'ДЕР',K,420,210,WHT,720,TOP,1,'pop'),(2.54,'Кезінде',C,1120,330,YEL,720,BOT,1,'fly')]),
 (3.71,4.67,[(3.71,'МЕН',K,330,150,WHT,590,TOP,1,'pop'),(3.92,'ДЕ',K,230,150,WHT,850,TOP,1,'pop'),(4.04,'ЕСІМДІ',N,1060,230,YEL,720,BOT,1,'fly')]),
 (4.67,6.04,[(4.67,'БІЛМЕЙ',K,1060,270,YEL,720,TOP,1,'fly'),(5.29,'КЕТЕМ',M,960,210,WHT,720,BOT,1,'pop')]),
 (6.04,6.96,[(6.04,'Бұл',C,430,230,WHT,720,TOP,1,'pop'),(6.25,'СЕЗІМДІ',N,1180,240,YEL,720,BOT,1,'fly')]),
 (6.96,8.40,[(6.96,'ЕШ',K,330,210,WHT,720,TOP,1,'pop'),(7.25,'Сезімге',C,1160,340,YEL,720,BOT,1,'fly')]),
 (8.40,9.17,[(8.44,'ТЕҢЕУГЕ',N,1180,240,WHT,720,BOT,1,'fly')]),
 (9.17,10.17,[(9.17,'КЕЛМЕЙДІ',K,1180,250,YEL,720,BOT,1,'fly')]),
 (10.17,11.71,[(10.17,'ЕКЕН',M,900,230,WHT,720,TOP,1,'pop'),(10.71,'СУРЕТІҢНЕН',N,1260,230,YEL,720,BOT,1,'fly')]),
 (11.71,13.12,[(11.71,'Көзімді',C,1150,340,WHT,720,TOP,1,'fly'),(12.50,'АЛМАЙ',M,980,210,YEL,720,BOT,1,'pop')]),
 (13.12,14.04,[(13.12,'КҮНДЕ',K,960,270,YEL,720,TOP,1,'fly'),(13.50,'осылай',C,900,260,WHT,720,BOT,1,'pop')]),
 (14.04,15.46,[(14.04,'ӨЗІМДІ',N,1060,240,WHT,720,TOP,1,'fly'),(14.88,'АЛДАЙМЫН',M,1340,210,YEL,720,BOT,1,'fly')]),
 (15.46,16.50,[(15.50,'Табайықшы',C,1260,360,YEL,720,TOP,1,'fly'),(16.33,'АУ',K,420,230,WHT,720,BOT,1,'pop')]),
 (16.50,17.62,[(16.50,'БІР',K,420,210,WHT,720,TOP,1,'pop'),(16.88,'АМАЛЫН',M,1240,220,YEL,720,BOT,1,'fly')]),
 (17.62,18.72,[(17.62,'БАРА',M,1000,250,WHT,720,TOP,1,'fly'),(18.12,'жатыр',C,1000,330,YEL,720,BOT,1,'fly')]),
 (18.72,20.5,[(18.75,'ТӨЗІМ',N,960,250,YEL,720,TOP,1,'fly'),(19.38,'ҚАЛМАЙ',K,1080,270,WHT,720,BOT,1,'fall')])]
TS=.64      # overall text scale
r.LY=[(a,b,[(t,w,fn,size_for(w,fn,wd*TS,hm*TS),col,x,y,fr,an) for t,w,fn,wd,hm,col,x,y,fr,an in ws]) for a,b,ws in LYR]
def shot(t):
    k=max(i for i,s in enumerate(SH) if s[0]<=t+1e-4); return k,SH[k],(SH[k+1][0] if k+1<len(SH) else END)
def spin(t): return 0.,0.
# wide lens (170 deg) standing in a dark box room: real ray directions, so every straight line bends the way a fisheye bends it
_a=np.minimum(RR,1.)*math.radians(85); _n=np.maximum(RR,1e-4); RX,RY,RZ=np.sin(_a)*U/_n,np.sin(_a)*V/_n,np.cos(_a)
def room(t,beat):
    X,Yt,Yb,Zb=1.75,1.05,1.25,4.2; e=1e-4; tx=X/np.maximum(np.abs(RX),e); ty=np.where(RY<0,Yt/np.maximum(-RY,e),Yb/np.maximum(RY,e)); tz=Zb/np.maximum(RZ,e); d=np.minimum(np.minimum(tx,ty),tz)
    px,py,pz=RX*d,RY*d,RZ*d+t*1.1; w=.0042*d+.006; ln=lambda q,st:np.clip(1.6-np.abs((q/st+.5)%1-.5)*st/w,0,1)
    side,flat,back_=(d==tx),(d==ty),(d==tz); g=np.where(side,np.maximum(ln(py-.1,.46),ln(pz,.58)),np.where(flat,np.maximum(ln(px,.5),ln(pz,.58)),np.maximum(ln(px,.5),ln(py-.1,.46))))
    return g*np.clip(1.15-d*.20,.22,1)*(.55+.45*beat)
def vframe(i,t,rate=1.): return cv2.imread(f'{WK}/bf/{i}_{min(64,1+int(t*FPS*rate)):03d}.jpg')[...,::-1].astype(np.float32)/255
def look(im):
    """same ice-neon look for stock footage"""
    l=im@np.array([.40,.42,.18],np.float32); s=l[::8,::8]; lo,hi=np.percentile(s,2),np.percentile(s,99.2); l=np.clip((l-lo)/max(.25,hi-lo),0,1)
    l=np.clip(l+.5*(l-blur(l,30,8)),0,1)**1.25; hot=np.clip(l-.62,0,1)*1.6; g=grade(l*.93)
    return 1-(1-g)*(1-np.clip((blur(hot,14,4)*.5+blur(hot,60,8)*.6)[...,None]*ICE,0,1))
def mono(x): return np.repeat(x.mean(2,keepdims=True),3,2)
PY=-.10       # height of the head centre in the circle (0 = middle)
def person(c,t,h,roll,dx,flip,ph,zoom):
    """plain (undistorted) placement; frame edges melt away so the small bust never shows a hard crop"""
    f,p,(hx,hy)=src(c,t); k=960/(h*.90*zoom); a=math.radians(ph); q=1+.34*np.clip(RR,0,1.1)**2; x,y=U*q*RI,V*q*RI; x,y=x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
    x=(x-dx*RI)*(-1 if flip else 1); y=y-PY*RI; b=math.radians(roll); mx=hx+k*(x*math.cos(b)-y*math.sin(b)); my=hy+30+k*(x*math.sin(b)+y*math.cos(b))
    f=cv2.GaussianBlur(f,(0,0),.55*k/1.6); f=cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
    p=cv2.remap(p,mx,np.minimum(my,944),cv2.INTER_LINEAR).astype(np.float32)/255; p=np.clip((p-.12)/.8,0,1)
    sm=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1)); fd=sm((1500-my)/420)*sm((mx-4)/110)*sm((1276-mx)/110); p=p*fd
    if c in 'cd': l=f@np.array([.22,.70,.08],np.float32); l=np.clip((l-.035)/(.56 if c=='c' else .52),0,1)**.95   # red light: green channel keeps the hoodie black, face bright
    else: l=f@np.array([.42,.43,.15],np.float32); l=np.clip((l-.04)/.60,0,1)**.95
    l=np.clip(l+.5*(l-blur(l,14,2)),0,1); l=l*np.clip(1-(my-925)/330,.12,1); return np.clip(l+.6*(l-blur(l,1.6)),0,1),p,fd
def disc(t,k,s,a,dur,beat):
    _,kind,c,bg,h,roll,ex=s; w,ph=spin(t); w0,p0=spin(max(0,t-1/FPS)) if a>1/FPS else (w,ph); om=(w+ph)-(w0+p0); ang=w+ph
    R_=math.radians(ang); ca,sa=math.cos(R_),math.sin(R_); zoom=1+.04*a/dur
    full=np.zeros((H,W,3),np.float32); ix,iy=CX-DI//2,CY-DI//2
    # picture on the disc, turning with it
    pu,pv=BU*ca+BV*sa,-BU*sa+BV*ca; r.PU,r.PV=pu,pv; gl=0
    if kind=='c' or str(bg).startswith('v'):
        i=c if kind=='c' else int(bg[1:]); m=vframe(i,a+(0 if kind=='c' else .4)); z=(560 if kind=='c' else 640)/zoom
        m=cv2.remap(m,720+pu*z*.95,540+pv*z*.95,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); B=look(m)*(1 if kind=='c' else .60)
    else:
        bl,gl=r.backdrop(bg,t,s[0],k); B=grade(np.clip(bl,0,1)*.9)+gl[...,None]*np.array([.62,.90,1.],np.float32)+(blur(gl,26,8)*.55)[...,None]*ICE
    st=math.floor(t*12)
    if 'star' in ex:
        col,ux,uy,q=ex['star']; im=np.ascontiguousarray(B,np.float32).copy(); g=back(a/.16+.3) if SH[k-1][6].get('star')!=ex['star'] else 1
        poly(im,starpoly(RI+ux*RI,RI+uy*RI,q*RI*g,R_,8,int(q*100),.48),tuple(float(z)/255 for z in col)); B=im
    if 'card' in ex:
        im=np.ascontiguousarray(B,np.float32).copy(); g=back(a/.16+.3); q=np.random.RandomState(st).uniform(-5,5,(4,2)); ww,hh=.40*RI*g,.62*RI*g
        poly(im,np.array([[RI-ww,RI-hh],[RI+ww,RI-hh],[RI+ww*.96,RI+hh],[RI-ww*1.03,RI+hh]])+q,tuple(float(z)/255 for z in ex['card'])); B=im
    sub=full[iy:iy+DI,ix:ix+DI]; m=CM[...,None]; sub[:]=sub*(1-m)+np.clip(B,0,1)*VIG[...,None]*m
    g=room(t,beat); sub[:]=1-(1-np.clip(sub,0,1))*(1-np.clip((g*.50+blur(g,7,2)*.55)*CM,0,1)[...,None]*np.array([.55,.82,1.],np.float32))
    bw=kind=='d' and c[0] in 'cd'
    if bw: full=mono(full); sub=full[iy:iy+DI,ix:ix+DI]; sub[:]=sub*(1-.45*CM[...,None]); full=full*.9; sub=full[iy:iy+DI,ix:ix+DI]
    tint=np.ones(3,np.float32) if bw else ICE
    TB=r.text(t,0)
    if TB is not None: full=over(full,TB); sub=full[iy:iy+DI,ix:ix+DI]
    if kind=='d':
        sway=3*math.sin(t*2.1)
        if len(c)>1:
            RL={'b':15,'d':7}; pl_=[(c[1],.40,True,1.),(c[0],-.40,False,1.)] if len(c)==2 else [(c[0],-.52,False,.80),(c[2],.52,True,.80),(c[1],0,False,1.05)]
            l=p=None
            for cc,dx,fl_,sc in pl_:       # back to front
                l1,p1,f1=person(cc,t,h*sc,RL.get(cc,0),dx,fl_,ph+sway,zoom)
                if l is None: l,p,fd=l1,p1,f1
                else: l=l*(1-p1)+l1*p1; edge=blur(p1,9)*(1-p1); l=l*(1-.7*edge); fd=np.maximum(fd*(p>.02),f1*(p1>.02)); fd=np.where(np.maximum(p,p1)>.02,fd,np.maximum(f1,0)); p=p1+p*(1-p1)
        else: l,p,fd=person(c,t,h,roll,0,False,ph+sway,zoom)
        sil=ex.get('sil',0); nz=samp(N2,xx*1.3+40*math.sin(t*3),yy*1.3+t*520); n3=samp(N1,xx*2.6+300,yy*1.8+t*760)
        rim=p*np.clip(1-blur(p,7),0,1)*2.4*(.55+.9*nz); hd=DI//2; sm=cv2.resize(p,(hd,hd),interpolation=cv2.INTER_AREA); nh,nk=cv2.resize(nz,(hd,hd)),cv2.resize(n3,(hd,hd)); gy,gx=np.mgrid[0:hd,0:hd].astype(np.float32); fl=np.zeros_like(sm)
        for q in range(1,8):
            z=q*(6.5+(4 if sil else 0)); fl=np.maximum(fl,cv2.remap(sm,gx+(nh-.5)*z*2.4,gy+z*(.35+1.1*nk),cv2.INTER_LINEAR)*(1-q/8.5))
        fd=fd**3; rim=rim*fd; fl=cv2.resize(fl,(DI,DI))*(1-p)*fd*np.clip((n3*.6+nz*.6-.38)*2.6,0,1)
        # drifting fog hides where the bust ends
        fog=np.clip((V-.50)*1.7,0,1)*np.clip((samp(N1,xx*.9+t*120,yy*1.5+60)*1.3+samp(N2,xx*.7-t*90,yy+400)*.6-.62),0,1)
        pl=np.clip(.40+.62*l+rim*.6,0,1.1) if sil else np.clip(l*.96+rim*.9,0,1.15)
        LAST['p']=p*CM; pm=(p*CM)[...,None]; gp=np.repeat(np.clip(l*.94+rim*.30,0,1)[...,None],3,2) if bw else grade(pl); sub[:]=sub*(1-pm)+gp*pm
        hot=(rim*.55+fl*(1 if sil else .85)+p*np.clip(l-.8,0,1)*.7+(p*.2 if sil else 0))*CM
        bloom=(blur(hot,5)*.6+blur(hot,18,4)*.75+blur(hot,60,8)*(.9+.5*beat))[...,None]*tint
        light=((fl+fog*.50)*CM)[...,None]*(tint if bw else np.array([.66,.90,1.],np.float32))*.95+bloom*CM[...,None]; light=light*(.50 if bw else 1); sub[:]=1-(1-np.clip(sub,0,1))*(1-np.clip(light,0,1))
    
    return full
def cut(t,k,s,a,dur):
    im=vframe(s[2],a,1.0); e=max(0,1-a/.15)**2; z=1.04+.10*a/dur+.25*e; sx=(1 if k%2 else -1)*420*e
    u,v=np.meshgrid((np.arange(W,dtype=np.float32)-720)/900,(np.arange(H,dtype=np.float32)-540)/900); q=(.90+.13*(u*u+v*v))/z
    im=cv2.remap(im,720+u*q*900+sx,540+v*q*900,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if e>.04: im=cv2.blur(im,(int(150*e)+1,1))
    im=look(im)*{28893:.62,52304:.68,52299:.72}.get(s[2],.9); d=np.sqrt(u*u+v*v); im=im*np.clip(1.12-.55*d**3,0,1)[...,None]
    if s[2]==4422:
        f=(1,.5,1,.8,.55,.35,.25,.2,.12,.08,.05)[min(10,int(a*30))]; m=cv2.resize(r.bolt(11,RI-170,0,RI-60,DI*.66),(W,H))+cv2.resize(r.bolt(5,RI+190,0,RI+250,DI*.60),(W,H))*(a>.06); im=im*(.8+.7*f)+f*(m+1.3*blur(m,20,4)+.5*blur(m,70,8))[...,None]*np.array([.75,.93,1.])
    if a<.07: im=im+.28*(1-a/.07)*ICE
    TB=r.text(t,0)
    return over(im,TB) if TB is not None else im
def tiles(t,t0):
    L=np.zeros((H,W,4),np.float32); Z=170
    for j,(gx,gy,kk) in enumerate([(0,0,1),(0,1,0),(7,0,0),(7,1,2),(1,0,0),(0,3,4),(7,3,0),(6,0,5),(0,2,2),(7,2,0)]):
        if t<t0+j*.03: continue
        x0,y0=40+gx*Z,115+gy*Z
        if kk:
            c='ab'[kk%2]; f,p,(hx,hy)=src(c,kk*3.1+1.4); h=250; X=int(min(max(hx,h),1280-h)); Y=int(min(max(hy+110,h),960-h))
            l=cv2.resize(f[Y-h:Y+h,X-h:X+h],(Z,Z),interpolation=cv2.INTER_AREA).astype(np.float32)/255@np.array([.42,.43,.15],np.float32); m=cv2.resize(p[Y-h:Y+h,X-h:X+h],(Z,Z)).astype(np.float32)[...,None]/255
            im=grade(np.clip(l*1.5,0,1)**.8)*m+np.array((RED,YEL,BLU)[kk%3],np.float32)/255*(1-m)
        else: im=np.ones((Z,Z,3),np.float32)*np.array(RED,np.float32)/255
        L[y0:y0+Z,x0:x0+Z,:3]=im; L[y0:y0+Z,x0:x0+Z,3]=1; q=np.random.RandomState(j+int(t*8)*50).uniform(-3,3,(4,2))
        cv2.polylines(L,[np.round((np.array([[x0,y0],[x0+Z,y0],[x0+Z,y0+Z],[x0,y0+Z]])+q)*16).astype(np.int32)],True,(1,1,1,1),4,cv2.LINE_AA,4)
    return L
import dyn; LAST={}
CUTS=[round(s[0]*FPS) for s in SH[1:]]
def frame(fi):
    t=fi/FPS; k,s,t1=shot(t); a=t-s[0]; beat=max([math.exp(-(t-b)*9) for b in BEATS if b<=t]+[0])
    LAST.clear(); alt=dyn.plan(fi)[1]
    if alt and .95<t<19.6:
        q=dyn.ALT[s[2][0]][dyn.word(fi)[0]%3]; s=(s[0],'d',q,s[3],*dyn.POSE[q],{})
    if s[1]=='f': full=cut(t,k,s,a,t1-s[0])
    elif s[1]=='y': full=np.ones((H,W,3),np.float32)*np.array(YEL,np.float32)/255
    else: full=disc(t,k,s,a,t1-s[0],beat)
    gw=blur(cv2.resize(full,(W//8,H//8),interpolation=cv2.INTER_AREA),9); full=full+.10*cv2.resize(gw,(W,H))*(s[1]!='y')
    if s[6].get('collage'): full=over(full,tiles(t,11.06))
    pm=np.zeros((H,W),np.float32); pm[CY-DI//2:CY-DI//2+DI,CX-DI//2:CX-DI//2+DI]=LAST['p']; full=dyn.treat(np.clip(full,0,1),pm,fi,CUTS,beat if t>.3 else 0).astype(np.float32)
    if t>19.84:
        Y,X=np.ogrid[0:H,0:W]; full=full*np.clip((RO*1.3*max(0,1-(t-19.84)/.23)**1.4-np.sqrt((X-CX)**2+(Y-CY)**2))/4,0,1)[...,None].astype(np.float32)
    TF=r.text(t,1)
    if TF is not None:
        if dyn.plan(fi)[0] in (dyn.neg,dyn.negr,dyn.redneg,dyn.sil,dyn.silr): full=full*(1-.75*np.clip(blur(TF[...,3],22,4)*1.5,0,1))[...,None]   # soft dimming keeps words legible over white looks
        full=over(full,TF)
    g=np.random.RandomState(fi).normal(0,1,(H//2,W//2)).astype(np.float32); g=cv2.resize(g,(W,H)); lum=full.mean(2)
    full=full+(g*(.005+.026*np.clip(lum*3,0,1)*(1-.6*np.clip(lum,0,1))))[...,None]
    return (np.clip(full,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[2]=='--still':
        ts=[float(x) for x in sys.argv[3].split(',')]
        with Pool(4) as p: ims=p.map(frame,[int(round(x*FPS)) for x in ts],1)
        ims=[cv2.resize(i,(480,360),interpolation=cv2.INTER_AREA) if len(ims)>2 else i for i in ims]; n=min(5,len(ims))
        while len(ims)%n: ims.append(ims[0]*0)
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)])[...,::-1],[1,92]); sys.exit()
    N=int(END*FPS); w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{WK}/mix.wav','-map','0:v','-map','1:a','-t',str(END),
      '-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',sys.argv[2]],stdin=sp.PIPE)
    with Pool(4) as p:
        for i,f in enumerate(p.imap(frame,range(N),4)): w.stdin.write(f.tobytes())
    w.stdin.close(); sys.exit(w.wait())
