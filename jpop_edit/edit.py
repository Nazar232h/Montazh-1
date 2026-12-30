"""AH!YAH!MAH edit, 4:3, 1440x1080@30.  python3 edit.py [preview t1 t2 ...]
Museum statues, masks and prints as cut-out puppets, cut to a 75 BPM grid (bar = 3.2 s)."""
import cv2, numpy as np, math, os, sys, subprocess, functools
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, FPS, DUR = 1440, 1080, 30, 37.5
T0, S = .06, .2                      # first downbeat, sixteenth note
HITS = [0, 3, 6, 10, 13]             # the kick pattern inside a bar
K, WH, R = (0,0,0), (245,245,245), (32,18,232)     # BGR
PK, CY, YE, VI = (170,60,255), (245,215,20), (0,232,255), (200,30,90)
TAU = math.tau

# ---------- faces: centre x, eye y, mouth y, left eye x, right eye x, jaw half-width (fractions)
F = {'1972.70':(.48,.385,.655,.28,.67,.27),'1955.557':(.50,.47,.745,.29,.72,.21),'1972.69':(.49,.46,.795,.20,.75,.20),
 '1949.158':(.50,.50,.81,.29,.70,.19),'1950.581':(.50,.515,.83,.36,.69,.17),'1977.33':(.5,.43,.70,.28,.72,.22),
 '1923.97':(.50,.54,.835,.32,.68,.16),'1985.190':(.47,.445,.645,.30,.62,.13),'1942.1087':(.50,.55,.79,.34,.68,.15),
 '1997.146':(.48,.585,.80,.27,.68,.17),'1963.504':(.50,.485,.71,.30,.72,.17),'1984.220':(.47,.675,.87,.29,.66,.15),
 '1989.74':(.50,.545,.80,.31,.69,.14),'1938.426':(.46,.305,.49,.31,.63,.14),'1927.209':(.53,.365,.555,.36,.72,.14),
 '1926.53':(.51,.62,.875,.37,.68,.12),'1952.513':(.50,.695,.93,.34,.68,.13),'1914.663':(.505,.575,.825,.39,.62,.09),
 '1961.417':(.49,.585,.82,.33,.65,.15)}
JP = ['1972.70','1955.557','1950.581','1949.158','1972.69','1977.33']
ALL = ['1972.70','1989.74','1955.557','1914.663','1923.97','1927.209','1949.158','1952.513','1950.581','1926.53','1985.190','1961.417']

def ease(x): x = min(max(x,0),1); return 1-(1-x)**3
def back(x): x = min(max(x,0),1)-1; return 1+2.7*x**3+1.7*x**2
def rnd(*a): return np.random.default_rng([abs(int(v))+7 for v in a])

# ---------- sprites (premultiplied float BGRA, with mip levels)
def mips(a):
    a = a.astype(np.float32); a[:,:,:3] *= a[:,:,3:]/255; L=[a]
    while min(L[-1].shape[:2])>24: L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return L
def grade(a, style):
    c = a[:,:,:3].astype(np.float32); al = a[:,:,3]>128
    g = cv2.cvtColor(a[:,:,:3],cv2.COLOR_BGR2GRAY).astype(np.float32)
    lo,hi = np.percentile(g[al],(3,97)) if al.any() else (0,255)
    k = 255/max(hi-lo,20)
    if style=='raw':
        c = (c-lo)*k; m = c.mean(2,keepdims=True); return np.clip(m+(c-m)*1.35,0,255)
    n = np.clip((g-lo)*k/255,0,1); n = n+(n-cv2.GaussianBlur(n,(0,0),a.shape[0]/90))*1.3
    if style=='bw': n = np.clip((n-.5)*1.7+.5,0,1); return np.repeat(n[...,None]*250,3,2)
    if style=='ink': n = np.clip((n-.46)*7+.5,0,1); return np.repeat(n[...,None]*250,3,2)
    d,l = (np.array(x,np.float32) for x in style)            # duotone
    n = np.clip((n-.46)*3.2+.5,0,1)[...,None]; return d*(1-n)+l*n
@functools.lru_cache(None)
def spr(name, style='raw', outline=0, ocol=WH, size=1400):
    a = cv2.imread(f'cut/{name}.png',-1); k = size/max(a.shape[:2])
    if k<1: a = cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    a = np.dstack([grade(a,style),a[:,:,3]])
    if outline:                                               # sticker border, thickness in % of size
        p = int(outline*max(a.shape[:2])/100)+2; a = cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT)
        m = cv2.GaussianBlur(cv2.dilate(a[:,:,3],cv2.getStructuringElement(2,(2*p-3,2*p-3))),(0,0),1.5)[...,None]/255
        t = a[:,:,3:]/255; o = np.clip(m*1.6-.3,0,1)
        a = np.dstack([(a[:,:,:3]*t+np.array(ocol)*o*(1-t))/np.maximum(t+o*(1-t),1e-3),(t+o*(1-t))*255])
    return mips(a)
def blit(C, L, M, alpha=1., add=False):
    """M maps full-res sprite px -> canvas"""
    s = math.sqrt(abs(M[0,0]*M[1,1]-M[0,1]*M[1,0])); i = 0
    while s<.6 and i<len(L)-1: s*=2; i+=1
    h0,w0 = L[0].shape[:2]; h,w = L[i].shape[:2]
    q = M@np.array([[0,w0,w0,0],[0,0,h0,h0],[1,1,1,1]],float)
    x0,y0 = np.maximum(np.floor(q.min(1)).astype(int)-1,0); x1,y1 = np.minimum(np.ceil(q.max(1)).astype(int)+2,(C.shape[1],C.shape[0]))
    if x1<=x0 or y1<=y0: return
    N = M.copy(); N[:,0]*=w0/w; N[:,1]*=h0/h; N[0,2]-=x0; N[1,2]-=y0
    p = cv2.warpAffine(L[i],N,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR)
    if alpha<1: p = p*alpha
    r = C[y0:y1,x0:x1]
    if add: r += p[:,:,:3]
    else: r *= 1-p[:,:,3:]/255; r += p[:,:,:3]
def mat(L, x, y, h, rot=0, flip=False, ax=.5, ay=.5, sx=1, sy=1, shear=0):
    h0,w0 = L[0].shape[:2]; k = h/h0; c,s = math.cos(rot),math.sin(rot)
    A = np.array([[c,-s],[s,c]])@np.array([[1,shear],[0,1]])@np.diag([k*sx*(-1 if flip else 1),k*sy])
    t = np.array([x,y])-A@np.array([ax*w0,ay*h0]); return np.column_stack([A,t])
def put(C, L, x, y, h, rot=0, flip=False, ax=.5, ay=.5, sx=1, sy=1, shear=0, alpha=1., add=False):
    blit(C,L,mat(L,x,y,h,rot,flip,ax,ay,sx,sy,shear),alpha,add)

# ---------- puppet: a face whose jaw drops, optional manga eyes
@functools.lru_cache(None)
def jawparts(name, style, outline, ocol):
    L = spr(name,style,outline,ocol)[0]; h,w = L.shape[:2]; cx,ey,my,_,_,jw = F[name]
    p = (int(outline*1400/100)+2)/max(h,w) if outline else 0
    X = lambda f: int((p*max(h,w))+f*(w-2*p*max(h,w))); Y = lambda f: int((p*max(h,w))+f*(h-2*p*max(h,w)))
    x0,x1,y = X(cx-jw),X(cx+jw),Y(my); m = np.zeros((h,w),np.float32); cv2.rectangle(m,(x0,y),(x1,h),1,-1)
    m = cv2.GaussianBlur(m,(0,0),1.5)[...,None]; jaw = L*m
    def ml(a):
        O=[a]
        while min(O[-1].shape[:2])>24: O.append(cv2.resize(O[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return O
    hole = np.zeros_like(L); cv2.rectangle(hole,(x0+3,y-3),(x1-3,h),(18,8,60,255),-1); hole*= (L[:,:,3:]>200)
    tw = (x1-x0)/7                                            # teeth
    for i in range(7): cv2.rectangle(hole,(int(x0+6+i*tw),y-2),(int(x0+i*tw+tw-4),int(y+tw*.75)),(225,235,240,255),-1)
    return ml(jaw), ml(hole), (h,w)
def face(C, name, x, y, h, op=0., style='raw', outline=0, ocol=WH, rot=0, flip=False, eyes=None, blink=0, alpha=1., sx=1, sy=1):
    L = spr(name,style,outline,ocol); M = mat(L,x,y,h,rot,flip,sx=sx,sy=sy); blit(C,L,M,alpha)
    h0,w0 = L[0].shape[:2]
    if op>.03:
        jaw,hole,_ = jawparts(name,style,outline,ocol); d = op*.15*h0
        blit(C,hole,M,alpha); J = M.copy(); J[:,2]+=M[:,1]*d
        # the gap below the head outline
        blit(C,jaw,J,alpha)
    if eyes is not None:
        cx,ey,_,el,er,_ = F[name]; p = (int(outline*14)+2) if outline else 0
        for k,ex in enumerate((el,er)):
            q = M@np.array([p+ex*(w0-2*p),p+ey*(h0-2*p),1]); r = abs(er-el)*w0*.30*math.hypot(M[0,0],M[1,0])
            manga_eye(C,q[0],q[1],r,eyes,blink,flip=(k==0))
def manga_eye(C, x, y, r, col, blink=0, flip=False, look=(0,0)):
    n = 260; L = _eye(col,round(min(max(blink,0),1)*5)); put(C,L,x,y,r*2.7,flip=flip)
@functools.lru_cache(None)
def _eye(col, b):
    s = 520; im = np.zeros((s,s,4),np.float32); c = s//2; o = 1-b/5
    if o<.15:
        cv2.ellipse(im,(c,c),(190,60),0,0,180,(0,0,0,255),26,16)
        for a in (30,60,90,120,150): cv2.line(im,(int(c+190*math.cos(math.radians(a))),int(c+60*math.sin(math.radians(a)))),(int(c+240*math.cos(math.radians(a))),int(c+120*math.sin(math.radians(a)))),(0,0,0,255),14,16)
        return mips(im)
    ry = int(200*o); m = np.zeros((s,s),np.uint8); cv2.ellipse(m,(c,c),(185,ry),0,0,360,255,-1,16)
    ins = np.zeros((s,s,3),np.float32)+250
    cv2.ellipse(ins,(c,c+10),(128,170),0,0,360,(10,5,10),-1,16); cv2.ellipse(ins,(c,c+18),(112,150),0,0,360,col,-1,16)
    cv2.ellipse(ins,(c,c),(62,84),0,0,360,(10,5,10),-1,16)
    for i in range(12):
        a = math.pi*i/11; cv2.line(ins,(int(c+70*math.cos(a)),int(c+20+92*math.sin(a))),(int(c+104*math.cos(a)),int(c+20+140*math.sin(a))),(250,250,250),4,16)
    cv2.ellipse(ins,(c-52,c-78),(44,54),-20,0,360,(255,255,255),-1,16); cv2.circle(ins,(c+56,c+76),24,(255,255,255),-1,16)
    st = star_pts(c+44,c-46,34,11,4); cv2.fillPoly(ins,[st],(255,255,255),16)
    im[:,:,:3]=ins; im[:,:,3]=m
    cv2.ellipse(im,(c,c),(190,ry),0,185,355,(0,0,0,255),44,16); cv2.ellipse(im,(c,c),(186,ry),0,20,160,(0,0,0,255),10,16)
    for a in (200,218,236):
        a=math.radians(a); cv2.line(im,(int(c+190*math.cos(a)),int(c+ry*math.sin(a))),(int(c+252*math.cos(a)),int(c+ry*1.25*math.sin(a))),(0,0,0,255),18,16)
    return mips(im)
def star_pts(x,y,r,r2,n=5,rot=0.):
    return np.array([[x+(r if i%2==0 else r2)*math.sin(rot+math.pi*i/n),y-(r if i%2==0 else r2)*math.cos(rot+math.pi*i/n)] for i in range(2*n)]).round().astype(np.int32)

# ---------- type
FONT = {'d':'fonts/DelaGothicOne-Regular.ttf','a':'fonts/Anton-Regular.ttf','r':'fonts/ReggaeOne-Regular.ttf'}
@functools.lru_cache(None)
def text(s, font='d', col=WH, stroke=0, scol=K, var=0, size=360, rough=7):
    f = ImageFont.truetype(FONT[font],size); p = stroke+24; b = f.getbbox(s,stroke_width=stroke)
    w,h = b[2]-b[0]+2*p,b[3]-b[1]+2*p
    amp = 3 if font=='a' else 1.5
    def layer(sw):
        im = Image.new('L',(w,h),0); ImageDraw.Draw(im).text((p-b[0],p-b[1]),s,font=f,fill=255,stroke_width=sw); a = np.asarray(im,np.float32)
        if rough:                                             # torn / photocopied edge
            n = cv2.resize(rnd(var,len(s)).standard_normal((h//rough+2,w//rough+2)).astype(np.float32),(w,h),interpolation=2)
            n2 = cv2.resize(rnd(var,9).standard_normal((h//rough+2,w//rough+2)).astype(np.float32),(w,h),interpolation=2)
            X,Y = np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); a = cv2.remap(a,X+n*amp,Y+n2*amp,1)
        return a[...,None]/255
    t = layer(0); o = layer(stroke) if stroke else t; al = t+o*(1-t)
    return mips(np.dstack([(np.array(col)*t+np.array(scol)*o*(1-t))/np.maximum(al,1e-3),al*255]))
def say(C, s, x, y, h, t=0, **k):
    pk = {q:k.pop(q) for q in ('rot','flip','ax','ay','sx','sy','shear','alpha') if q in k}
    put(C,text(s,var=int(t*12)%3,**k),x,y,h,**pk)
@functools.lru_cache(None)
def ringtext(s, col=WH, n=1500, size=86):
    im = Image.new('L',(n,n),0); f = ImageFont.truetype(FONT['d'],size); r = n/2-size*.75
    for i,ch in enumerate(s):
        g = Image.new('L',(size*2,size*2),0); ImageDraw.Draw(g).text((size,size),ch,font=f,fill=255,anchor='mm')
        a = 360*i/len(s); g = g.rotate(-a,resample=Image.BICUBIC); x,y = n/2+r*math.sin(math.radians(a)),n/2-r*math.cos(math.radians(a))
        im.paste(255,(int(x-size),int(y-size)),g)
    a = np.asarray(im,np.float32); return mips(np.dstack([np.full((n,n,3),col,np.float32),a]))

# ---------- backgrounds
def bg(c): return np.full((H,W,3),c,np.float32)
YY,XX = np.mgrid[0:H,0:W].astype(np.float32)
def sun(C, x, y, r, col=R): cv2.circle(C,(int(x),int(y)),max(int(r),1),col,-1,16)
def rays(C, x, y, c, n=16, ph=0.):
    a = np.arctan2(YY-y,XX-x)*n/TAU+ph; m = np.clip((np.abs(a%1-.5)-.25)*60+.5,0,1)[...,None]; C += (np.array(c,np.float32)-C)*m
def dots(C, c, cell=36, ph=0., fx=0, fy=1, base=.1, gain=.75):
    u = (XX+YY)/cell/1.414; v = (XX-YY)/cell/1.414+ph; d = np.hypot(u%1-.5,v%1-.5)
    r = (base+gain*np.clip(fx*XX/W+fy*YY/H+(1 if fx<0 or fy<0 else 0),0,1))*.62; C += (np.array(c,np.float32)-C)*np.clip((r-d)*cell/1.5+.5,0,1)[...,None]
def speed(C, x, y, seed, c=K, r=430, n=110):
    g = rnd(seed)
    for a,w,q in zip(g.uniform(0,TAU,n),g.uniform(.004,.022,n),g.uniform(.8,1.5,n)):
        cv2.fillPoly(C,[np.array([[x+q*r*math.cos(a),y+q*r*math.sin(a)],[x+1500*math.cos(a-w),y+1500*math.sin(a-w)],[x+1500*math.cos(a+w),y+1500*math.sin(a+w)]]).astype(np.int32)],c,16)
def stars(C, seed, t, n=9, cols=(WH,), r=60):
    g = rnd(seed)
    for i in range(n):
        x,y,q,p = g.uniform(0,W),g.uniform(0,H),g.uniform(.3,1)*r,g.uniform(0,TAU); q*= .75+.35*math.sin(t*9+p)
        kind = i%3; c = cols[i%len(cols)]
        if kind==0: P=[star_pts(x,y,q*1.3,q*.28,4)]
        elif kind==1: P=[star_pts(x,y,q,q*.5,5,t*2+p)]
        else:
            u = np.linspace(0,TAU,30); P=[np.column_stack([x+q*.055*16*np.sin(u)**3,y-q*.055*(13*np.cos(u)-5*np.cos(2*u)-2*np.cos(3*u)-np.cos(4*u))]).astype(np.int32)]
        cv2.polylines(C,P,True,K,14,16); cv2.fillPoly(C,P,c,16)

# ---------- prints (rectangular crops)
@functools.lru_cache(None)
def crop(name, cx, cy, w, ar, style='raw', px=900):
    a = cv2.imread(f'raw/{name}.jpg'); h0,w0 = a.shape[:2]; ww=w*w0; hh=ww/ar
    x = min(max(cx*w0-ww/2,0),max(w0-ww,0)); y = min(max(cy*h0-hh/2,0),max(h0-hh,0)); a = a[int(y):int(y+hh),int(x):int(x+ww)]
    a = cv2.resize(a,(px,int(px/ar)),interpolation=cv2.INTER_AREA); return mips(np.dstack([grade(np.dstack([a,np.full(a.shape[:2],255,np.uint8)]),style),np.full(a.shape[:2],255,np.float32)]))
@functools.lru_cache(None)
def eyestrip(name, style='bw', px=1500, ar=4.2):
    a = cv2.imread(f'cut/{name}.png',-1); h,w = a.shape[:2]; cx,ey,_,el,er,_ = F[name]; ww = (er-el)*w*2.0; hh = ww/ar; mx=(el+er)/2*w
    a = cv2.copyMakeBorder(a,600,600,900,900,cv2.BORDER_CONSTANT); x,y = mx+900-ww/2,ey*h+600-hh/2; a = a[int(y):int(y+hh),int(x):int(x+ww)]
    a = cv2.resize(a,(px,int(px/ar)),interpolation=3); g = grade(a,style)*(a[:,:,3:]/255.); return mips(np.dstack([g,np.full(a.shape[:2],255,np.float32)]))
KABUKI = [('1985.333',.55,.50,.78),('1930.205',.62,.30,.72),('1930.219',.62,.42,.80),('1930.206',.50,.30,.72),('1985.361',.55,.42,.85),('1974.78',.52,.33,.75),('1930.218',.60,.33,.62),('1985.332',.68,.40,.70)]

# ================= shots.  f(t in shot, u 0..1, st = steps since bar start, hit index, op = voice level)
def s_eyes(t,u,st,hi,op,b):                                   # intro: slit of eyes between red bands
    C = bg(K); n = ['1955.557','1972.70','1989.74','1914.663','1923.97'][hi%5]
    L = eyestrip(n,((0,0,0),R),ar=3.4); q = ease(t/.16); hh = 430*q
    P = bg(K); put(P,L,W/2+40*math.sin(t*3),H/2,470,sx=1.02+.08*u,sy=1.02+.08*u); y0,y1 = int(H/2-hh/2),int(H/2+hh/2); C[y0:y1]=P[y0:y1]
    cv2.ellipse(C,(W//2,-690),(1500,int(880+30*op)),0,0,360,R,-1,16); cv2.ellipse(C,(W//2,H+690),(1500,int(880+30*op)),0,0,360,R,-1,16)
    say(C,'目手神面夢'[hi%5],330+hi*195,H-100,120,t,col=K); say(C,'アーヤーマー',W/2,90,96,t,col=K,sx=1.2)
    return C
def s_sun(t,u,st,hi,op,b):                                    # black mask over a red sun, then white flash
    C = bg(K); sun(C,W/2,H/2,430*back(t/.25)); face(C,'1955.557',W/2,H/2+30,800,0,style=((0,0,0),(18,8,120)))
    say(C,'眼',170,H/2,300,t,col=R); say(C,'覚',W-170,H/2,300,t,col=R); return C
def s_flash(t,u,st,hi,op,b):
    C = bg(WH); speed(C,W/2,H/2,int(t*15)); face(C,'1972.70',W/2,H/2,900+200*u,1.,style='ink',eyes=R)
    return C
def s_ring(t,u,st,hi,op,b):                                   # hands orbiting a singing mask
    inv = hi in (2,); C = bg(R if inv else K); T = b*3.2+st*S; cx = W/2
    n = JP[(hi+b)%5]; put(C,ringtext('アー・ヤー・マー・目・手・神・面・'*2,K if inv else WH),cx,H/2,1330,rot=-T*.7)
    k = 10
    for i in range(k):
        a = TAU*i/k+T*1.1+(back(t/.2)-1)*.5; r = 520+45*math.sin(T*8+i*TAU/2)
        put(C,spr('1930.739','bw' if i%2 or inv else ((0,0,40),R),0,size=700),cx+r*math.cos(a),H/2+r*math.sin(a),430,rot=a+math.pi/2,ay=.35)
    for e in (3,2,1): put(C,spr(n,((0,0,0),R) if not inv else ((0,0,0),(90,90,90))),cx-e*46*(1-u)*(1 if hi%2 else -1),H/2,760,alpha=.35)
    face(C,n,cx,H/2,780*(.9+.1*back(t/.15)),op,'bw',1.2,WH,rot=.07*math.sin(T*TAU/1.6))
    return C
def s_slots(t,u,st,hi,op,b):                                  # one face made of three civilisations
    C = bg(WH if hi%2==0 else K); fg = K if hi%2==0 else WH
    if hi%2==0: dots(C,(200,200,200),30,t*2)
    ns = ['1955.557','1989.74','1914.663','1972.70','1923.97','1927.209','1950.581','1985.190']; yb = [0,390,640,H]
    for k in range(3):
        sp = t-k*.045; roll = max(0,1-sp/.15); P = bg(C[0,0] if hi%2 else WH)
        if hi%2==0: P[:] = C
        i = (hi*3+b*2+k*2+(int(sp*30) if roll>0 else 9))%len(ns); n = ns[i]; cx,ey,my,el,er,_ = F[n]
        L = spr(n,'raw' if k==1 else 'bw'); h0,w0 = L[0].shape[:2]; sc = 330/((er-el)*w0); hh = h0*sc
        # align eyes at y=505 and squeeze so mouths meet at y=760
        sy = 255/((my-ey)*hh); mx = (el+er)/2 if k<2 else cx
        dx = roll*900*(1 if k%2 else -1)+14*math.sin(t*22+k*2)*op
        put(P,L,W/2+dx,515+(op*60 if k==2 else 0),hh,ax=mx,ay=ey,sy=sy); C[yb[k]:yb[k+1]] = P[yb[k]:yb[k+1]]
    for y in yb[1:3]: cv2.line(C,(0,y),(W,y),R,10)
    for s,x in (('顔',150),('変',W-150)): say(C,s,x,H/2,260,t,col=R if hi%2 else K)
    return C
def s_reach(t,u,st,hi,op,b):                                  # hands from every edge reach the Eye of Horus
    C = bg(R); T = st*S; dots(C,(10,4,120),40,T*1.2); g = back(t/.22); hs=['1930.739','2004.30.b','1965.24.b']
    sun(C,W/2,H/2,300+40*op,K); cv2.circle(C,(W//2,H//2),int(335+40*op),K,10,16)
    put(C,spr('1916.655',((40,0,0),WH) if hi%2 else 'raw',1.5),W/2,H/2,230+60*op,rot=.1*math.sin(T*8),sy=1 if (t%.6)>.07 else .15)
    for i in range(12):
        a = TAU*i/12+.13; r = 960-(420+50*math.sin(T*10+i))*g; x,y = W/2+r*1.12*math.cos(a),H/2+r*math.sin(a)
        n = hs[0 if i%2 else 0]; put(C,spr(n,'ink' if (i+hi)%2 else 'bw',1.2,K,900),x,y,760,rot=a-math.pi/2,ay=.22,flip=i%2==0)
    return C
def s_pop(t,u,st,hi,op,b):                                    # Warhol grid of kabuki actors and beauties
    C = bg(K); pal=[((90,0,60),YE),((0,0,0),PK),(VI,CY),((0,0,160),WH),((80,20,0),(120,255,170)),((0,0,0),YE)]
    cols,rows = [(3,2),(2,1),(3,2),(1,1),(4,2)][hi%5]; w,h = W/cols,H/rows; k=0
    for r in range(rows):
        for c in range(cols):
            d = t-.025*((r+c)%3); q = back(d/.16) if d>0 else 0; n = KABUKI[(k*3+hi+b)%8]
            if q>0:
                L = crop(*n,round(w/h,3),pal[(k+hi+int(st/2))%6]); z = q*(1.0+.05*math.sin(st*1.57)); P = C[int(r*h):int(r*h+h),int(c*w):int(c*w+w)]
                X = P.copy(); put(X,L,w/2,h/2,h*1.06*z,flip=(k+hi)%2==1); P[:] = X
            k+=1
    for c in range(1,cols): cv2.line(C,(int(c*w),0),(int(c*w),H),K,14)
    for r in range(1,rows): cv2.line(C,(0,int(r*h)),(W,int(r*h)),K,14)
    return C
def s_stage(t,u,st,hi,op,b):                                  # guardian kings as an idol group
    T = st*S; C = bg((60,0,40)); cols=[PK,CY,YE,VI,PK]; C += (np.array(cols[hi],np.float32)-C)*(1-YY/H)[...,None]*.75
    for i in range(6):
        a = math.pi/2+.55*math.sin(T*2.5+i*1.3); x = (i+.5)*W/6; Z=C.copy()
        cv2.fillPoly(Z,[np.array([[x,-40],[x+1400*math.cos(a-.09),1400*math.sin(a-.09)],[x+1400*math.cos(a+.09),1400*math.sin(a+.09)]]).astype(np.int32)],[WH,YE,CY][i%3],16); C+= (Z-C)*.28
    fl = int(H*.80); C[fl:] = (30,10,30);
    for i in range(-9,10): cv2.line(C,(W//2+i*70,fl),(W//2+i*330,H),PK,4,16)
    for i in range(5): y=fl+int(280*(((i+T*1.5)%5)/5)**2); cv2.line(C,(0,y),(W,y),PK,4,16)
    stars(C,b*10+hi,T,14,(WH,YE,PK),42)
    say(C,'神アイドル',W/2,170,215,t,col=YE,stroke=22,scol=(120,0,150),sx=1.05+.03*op)
    grp = [('1972.158.1',.12),('1981.1.a',.31),('1972.158.2',.69),('1975.101',.88)]; beat = st/4*TAU/2
    for j,(n,x) in enumerate(grp):
        jump = abs(math.sin(beat+j*.0))*60; f = (int(st//4)+j)%2==1
        put(C,spr(n,'raw',1.1),x*W,H*.93-jump,690,ay=1,flip=f,rot=.10*math.sin(beat*2+j),sy=.95+.07*abs(math.sin(beat)))
    n = ['1973.85.a','1972.158.1','1973.85.a','1972.158.2','1973.85.a'][hi]; jump=abs(math.sin(beat))*50
    put(C,spr(n,'raw',1.3),W/2,H*1.0-jump,760*(.94+.06*back(t/.15)),ay=1,flip=int(st//2)%2==1,rot=-.08*math.sin(beat*2),sy=.95+.07*abs(math.sin(beat)))
    return C
def s_stick(t,u,st,hi,op,b):                                  # sticker explosion with manga eyes
    pals=[(YE,(0,150,255)),(PK,(120,20,220)),(CY,(230,120,0)),(WH,PK),(YE,PK)]; a,d = pals[(hi+b)%5]; T=st*S; C = bg(a); dots(C,d,44,T*1.5)
    stars(C,b*7+hi,T,16,(WH,PK,CY,YE),70)
    n = ['1989.74','1955.557','1938.426','1923.97','1949.158','1914.663','1927.209','1950.581'][(hi+b*5)%8]; g = rnd(b,hi,3)
    side = ['1972.158.2','1930.205','1930.218','1977.206','1977.68','1921.1018.b','1962.39','1975.101','1916.2011','1930.206']
    for i in range(6):
        q = back((t-.03*i)/.18)
        if t<.03*i: continue
        an = TAU*i/6+hi; x,y = W/2+590*math.cos(an),H/2+400*math.sin(an)
        put(C,spr(side[(i+hi*3+b)%10],'raw',1.6),x,y,400*q,rot=.25*math.sin(an*3)+.08*math.sin(T*10+i))
    put(C,ringtext('★ヤー!'*9,K),W/2,H/2,1080*back(t/.2),rot=T*1.5)
    face(C,n,W/2,H/2+20,830*(.85+.15*back(t/.18)),op,'raw',1.8,WH,rot=.09*math.sin(T*TAU/.8),eyes=[PK,CY,(60,200,60),VI][(hi+b)%4],blink=1 if .30<(T%1.6)<.40 else 0); return C
@functools.lru_cache(None)
def wavespr():
    a = cv2.imread('raw/wave.jpg'); h,w = a.shape[:2]; a = a[int(h*.03):int(h*.97),int(w*.03):int(w*.97)]; a = cv2.resize(a,(2000,int(2000*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA)
    return mips(np.dstack([grade(np.dstack([a,np.full(a.shape[:2],255,np.uint8)]),'raw'),np.full(a.shape[:2],255,np.float32)]))
def s_wave(t,u,st,hi,op,b):                                   # surfing the Great Wave
    T = st*S; C = bg((40,20,20)); L = wavespr(); z = 1190+60*hi+80*u
    put(C,L,W/2-60+110*math.cos(T*2),H/2+34*math.sin(T*4),z,rot=.05*math.sin(T*2.6))
    n = ['1972.158.2','1972.158.1','1973.85.a','1972.158.2','1972.158.1'][hi]; x = 520+T*170; y = 860+70*math.sin(T*4+1); r = .22*math.sin(T*4)-.12
    c,s = math.cos(r),math.sin(r); brd = np.array([[-300,0],[-210,-24],[230,-24],[330,-50],[250,26],[-210,26]],float)@np.array([[c,s],[-s,c]])+[x,y]
    cv2.polylines(C,[brd.astype(np.int32)],True,WH,22,16); cv2.fillPoly(C,[brd.astype(np.int32)],PK if hi%2 else R,16)
    put(C,spr(n,'raw',1.2),x,y-10,640,rot=r,ay=.985)
    g = rnd(int(T*12))
    for _ in range(40): cv2.circle(C,(int(x-330*g.random()-60),int(y+60*g.standard_normal())),int(g.uniform(3,17)),WH,-1,16)
    say(C,'波乗リ',W-340,H*.30,210,t,col=R,stroke=20,scol=WH,sx=.8) if hi>1 else None
    return C
def s_strips(t,u,st,hi,op,b):                                 # sliding rows of eyes
    C = bg(K); T=st*S; ns=['1972.70','1914.663','1955.557','1989.74','1923.97','1961.417','1949.158','1927.209','1985.190','1950.581']; col=[((0,0,0),WH),((0,0,40),R),((60,0,0),CY),((0,0,0),YE),((60,0,60),PK)]
    for r in range(4):
        d = 1 if r%2 else -1; h=H/4-10; w=h*3.0; x0=(d*T*520+r*300)%w
        for i in range(-1,4):
            L = eyestrip(ns[(r*3+(i+1)+hi)%10],'bw' if b<4 else col[(r+hi)%5],ar=3.0,px=900)
            P = C[int(r*H/4)+5:int(r*H/4+h)+5]; put(P,L,x0+(i-.0)*w,h/2,h,sx=.985)
    return C
def s_break(t,u,st,hi,op,b):                                  # the quiet bar: a breathing golden Buddha, ring of small hands
    C = bg((8,4,6)); T = st*S; q = T/3.2; z = 780+900*q**2.2; cx=W/2; cy = H/2+ (0.055)*z*q
    for i in range(24):
        a = TAU*i/24+T*.35; r = (430+260*q)+18*math.sin(T*3+i); put(C,spr('1930.739','bw',size=700),cx+r*math.cos(a),H/2+r*math.sin(a),260,rot=a+math.pi/2,ay=.3,alpha=min(T*1.5,1)*.8)
    sun(C,cx,H/2,(300+190*q),(20,10,130+60*op)); face(C,'1985.190',cx,cy,z,0,'raw',alpha=min(1,T*3))
    if T>2.35:
        e = ease((T-2.35)/.4); L=spr('1985.190','raw'); M=mat(L,cx,cy,z); h0,w0=L[0].shape[:2]
        for ex in (.30,.62):
            p = M@np.array([ex*w0,.445*h0,1]); manga_eye(C,p[0],p[1],175*e+.1,R,1-e)
    say(C,'夢',150,H-150,150*min(1,T*2)+1,t,col=R); say(C,'静',W-150,150,150*min(1,T*2)+1,t,col=WH); return C
def s_uo(t,u,st,hi,op,b):                                     # UO chant: giant stretched letters and mouths
    c=[(K,WH,R),(R,WH,K),(WH,K,R),(K,YE,PK),(PK,WH,K)][(hi+b)%5]; C=bg(c[0]); T=st*S; n=[JP[0],'1989.74',JP[1],'1914.663',JP[3]][hi]
    if c[0]==R: dots(C,(10,4,120),44,T*1.5)
    elif hi%2==0: rays(C,W/2,H/2,tuple(int(v*.82+c[2][i]*.18) for i,v in enumerate(c[0])),18,T*.6)
    s = 1.0+.55*math.sin(min(u,1)*math.pi)
    say(C,'U',190,H/2,620,t,font='a',col=c[1],sy=s,sx=.95); say(C,'O',W-190,H/2,620,t,font='a',col=c[1],sy=s,sx=.95)
    m = max(op,.95*math.sin(min(t/.4,1)*math.pi)); face(C,n,W/2,H/2-30,900*(.92+.08*back(t/.15)),m,'bw' if b%2 else 'raw',1.3,c[2] if hi%2 else WH,sy=1+.05*m,rot=.04*math.sin(T*8)); return C
def s_tunnel(t,u,st,hi,op,b):                                 # endless zoom through rings of faces and hands
    T = st*S; cs=[K,R,WH,PK,YE,CY]; C=bg(K); zz = T*1.6
    for j in range(8):
        d = j+1-(zz%1); idx = int(zz)+j; r = 1250*.62**d*1.0
        if d<=0: continue
        sun(C,W/2,H/2,r*1.02,cs[idx%6]); k=9; hand = idx%2
        for i in range(k):
            a=TAU*i/k+T*(1 if hand else -1)*.9+idx; x,y=W/2+r*.80*math.cos(a),H/2+r*.80*math.sin(a); dark = cs[idx%6] in (K,R)
            if hand: put(C,spr('1930.739','bw',2,WH if dark else K,700),x,y,r*.62,rot=a+math.pi/2)
            else: put(C,spr(ALL[(idx+i)%12],'bw' if dark else 'raw',1.6,WH if dark else K,700),x,y,r*.40,rot=a+math.pi/2)
    face(C,ALL[(hi*2+b)%12] if ALL[(hi*2+b)%12] in F else JP[0],W/2,H/2,300+120*op,op,'raw',2,WH); return C
def s_kannon(t,u,st,hi,op,b):                                 # finale: thousand-armed figure, an eye in each palm
    T = st*S; C = bg(R); dots(C,K,46,T,0,1); sun(C,W/2,H/2+20,430*back(T/.3),K)
    for ring,(n,r,h) in enumerate(((22,430,560),(16,330,470))):
        for i in range(n):
            q = back((T-.02*i-.12*ring)/.35)
            if T<.02*i+.12*ring: continue
            f = (i/(n-1)-.5); a = -math.pi/2+f*TAU*.86+.03*math.sin(T*5+i); x,y = W/2+r*q*math.cos(a),H/2+60+r*q*math.sin(a)
            L = spr('1930.739','raw' if ring else 'bw',1.2,K,900); M = mat(L,x,y,h,rot=a+math.pi/2,flip=f<0,ay=.42); blit(C,L,M)
            p = M@np.array([.52*L[0].shape[1],.225*L[0].shape[0],1]); manga_eye(C,p[0],p[1],17*q,R if ring else PK,1 if (T*1.3+i*.37)%1.7<.12 else 0)
    face(C,'1972.70' if hi==1 else '1950.581' if hi==0 else '1985.190',W/2,H/2+90,640*(.9+.1*back(t/.15)),op,'raw',1.4,WH)
    if T>.6: say(C,'アーヤーマー',W/2,H-165,190*back((T-.6)/.2),t,col=WH,stroke=26,scol=K)
    return C

# ---------- timeline: (bar, first step, shot).  Shots re-trigger on every hit of the kick pattern.
TL = [(0,0,s_eyes),(0,12,s_sun),(0,14.7,s_flash),
 (1,0,s_ring),(1,10,s_strips),(1,13,s_ring),
 (2,0,s_slots),(2,13,s_reach),
 (3,0,s_reach),(3,6,s_ring),(3,10,s_reach),(3,13,s_strips),
 (4,0,s_pop),(4,10,s_stick),(4,13,s_pop),
 (5,0,s_stage),(5,13,s_stick),
 (6,0,s_stick),(6,10,s_pop),(6,13,s_strips),
 (7,0,s_wave),(7,13,s_slots),
 (8,0,s_break),
 (9,0,s_uo),(9,10,s_ring),(9,13,s_uo),
 (10,0,s_tunnel),(10,10,s_uo),(10,13,s_tunnel),
 (11,0,s_kannon)]
WORDS = {(1,0):'手',(1,3):'鬼',(1,6):'声',(1,13):'神',(3,6):'舞',(4,0):'YO!',(4,6):'ポップ',(4,13):'粋',(5,3):'踊レ',(6,0):'可愛イ',(6,6):'最高',(9,10):'叫ベ',(10,6):'渦'}
KICK = [T0+3.2*b+.2*h for b in range(12) if b!=8 for h in HITS]
ENV = None
def env():
    global ENV
    if ENV is None:
        import wave
        w = wave.open('audio.wav'); a = np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).mean(1); sr=w.getframerate()
        X = np.fft.rfft(a); f = np.fft.rfftfreq(len(a),1/sr); X[(f<350)|(f>3200)]=0; a = np.fft.irfft(X,len(a))      # vocal band
        n = sr//FPS; e = np.sqrt(np.array([np.mean(a[i*n:(i+1)*n]**2) if (i+1)*n<=len(a) else 0 for i in range(int(DUR*FPS)+2)]))
        lo,hi = np.percentile(e,(25,92)); ENV = np.clip((e-lo)/(hi-lo),0,1)
    return ENV

def frame(i):
    t = i/FPS+1e-4; g = rnd(i); tt = max(t-T0,0); b = min(int(tt/3.2),11); st = (tt-b*3.2)/S
    hi = max(k for k,h in enumerate(HITS) if h<=st); cur = [x for x in TL if x[0]==b and x[1]<=st][-1]
    s0 = max(HITS[hi],cur[1]); nx = [h for h in HITS+[16] if h>s0][0]; lt = (st-s0)*S; u = (st-s0)/(nx-s0); op = float(env()[i])
    C = cur[2](lt,u,st,hi,op,b)
    w = WORDS.get((b,HITS[hi]))
    if w and lt<.34 and cur[2] not in (s_stage,):
        say(C,w,(230 if (b+hi)%2 else W-230) if len(w)<2 else (330 if (b+hi)%2 else W-330),H*(.80 if hi%3 else .22),(330 if len(w)<3 else 240)*back(lt/.1),t,col=WH if b<4 else YE,stroke=30,scol=R if b<4 else K,rot=-.06)
    # ---- camera: punch-in on kicks, handheld sway, whip shear
    dk = min([t-k for k in KICK if k<=t]+[9]); p = math.exp(-dk*13); sway = .006 if b==8 else .012
    z = 1.03+.10*p; r = sway*math.sin(t*2.1)+.02*p*(1 if hi%2 else -1); x,y = 10*math.sin(t*3.3),7*math.cos(t*2.7)
    if p>.1: x += g.normal()*20*p; y += g.normal()*20*p
    M = cv2.getRotationMatrix2D((W/2,H/2),math.degrees(r),z); M[:,2]+=(x,y)
    C = cv2.warpAffine(C.astype(np.float32),M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    nxt = min([k-t for k in KICK if k>t]+[9])                 # diagonal smear on the frame before some kicks
    big = (b*5+hi)%2==0
    if (nxt<.07 and big and b!=8) or (dk<.034 and big and b!=11):
        n=95; ker=np.zeros((n,n),np.float32); cv2.line(ker,(int(n*.28),0),(int(n*.72),n-1),1,2); C=cv2.filter2D(C,-1,ker/ker.sum())
    sp = int(3+15*p); C[:,:,2]=np.roll(C[:,:,2],sp,1); C[:,:,0]=np.roll(C[:,:,0],-sp,1)
    if g.random()<(.10 if b!=8 else .03) and 0<b:            # torn slices
        for _ in range(4): y=int(g.integers(0,H-80)); hh=int(g.integers(10,80)); C[y:y+hh]=np.roll(C[y:y+hh],int(g.integers(-160,160)),1)
    if (b,hi) in ((3,0),(6,3),(7,4),(9,3)) and lt<.10:       # static bar rolling through
        y=int(lt/.10*H*1.3-H*.3); y0,y1=max(y,0),min(y+330,H)
        if y1>y0: C[y0:y1]=np.repeat(cv2.resize(np.where(g.random(((y1-y0+3)//4,W//14+1))<.10,40,240).astype(np.float32),(W,y1-y0),interpolation=0)[...,None],3,2)
    C = cv2.remap(C,MX,MY,1); glow = cv2.resize(cv2.GaussianBlur(cv2.resize(C,(360,270),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); C = C+glow*.13
    C *= VIG; C *= LINES; C += cv2.resize(g.standard_normal((H//2,W//2)).astype(np.float32),(W,H))[...,None]*8
    if t>36.7: C *= max(0,1-(t-36.7)/.65)
    return np.clip(C,0,255).astype(np.uint8)
nx,ny = (XX/W-.5)*2,(YY/H-.5)*2; r2 = nx*nx+ny*ny; k = (1+.045*r2)/1.05       # slight CRT bulge
MX,MY = ((nx*k/2+.5)*W).astype(np.float32),((ny*k/2+.5)*H).astype(np.float32)
VIG = (1-.16*r2**1.3)[...,None]; LINES = np.where((np.arange(H)//2)%2,.93,1.).astype(np.float32)[:,None,None]

ENC = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-b:v','10M','-maxrate','18M','-bufsize','20M','-pix_fmt','yuv420p','-threads','1']
def part(a):
    k,i0,i1 = a; p = subprocess.Popen(ENC+[f'p{k:02d}.part.mp4'],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); return k
if __name__=='__main__':
    if len(sys.argv)>1:
        ts=[float(x) for x in sys.argv[3:]]
        with Pool(4) as P: im=P.map(frame,[int(t*FPS) for t in ts])
        im=[cv2.putText(cv2.resize(a,(480,360),interpolation=3),f'{t}',(6,24),0,.7,(0,255,0),2) for a,t in zip(im,ts)]
        while len(im)%4: im.append(im[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]))
    else:
        N=int(DUR*FPS); n=12; e=np.linspace(0,N,n+1).astype(int)
        with Pool(4) as P:
            for k in P.imap_unordered(part,[(k,e[k],e[k+1]) for k in range(n)],1): print('part',k,flush=True)
        open('list.part.mp4','w').write(''.join(f"file 'p{k:02d}.part.mp4'\n" for k in range(n)))
        subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.part.mp4','-i','audio.wav','-map','0:v','-map','1:a','-c:v','copy','-af','afade=t=out:st=36.7:d=0.7','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart','ahyahmah_jpop_4x3.mp4'])
        for k in range(n): os.remove(f'p{k:02d}.part.mp4')
        os.remove('list.part.mp4')
