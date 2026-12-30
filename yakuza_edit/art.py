"""Hand-coded vector characters (no photos, no museum art). Colours are BGR; canvases are uint8."""
import cv2, numpy as np, math, functools
W, H = 1440, 1080
K, BONE, R, DR, GOLD, IND = (8,6,8), (222,234,240), (30,16,226), (14,6,96), (70,165,222), (92,46,24)
TAU = math.tau
def rnd(*a): return np.random.default_rng([abs(int(v))+7 for v in a])
def cr(p, closed=True, n=9):                                  # Catmull-Rom spline
    p = np.asarray(p,float); q = np.vstack([p[-1:],p,p[:2]]) if closed else np.vstack([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]])
    t = np.linspace(0,1,n,endpoint=False)[:,None]; o=[]
    for i in range(len(q)-3):
        a,b,c,d = q[i:i+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: o.append(p[-1:])
    return np.vstack(o)
class T:                                                      # local -> canvas
    def __init__(s,x=0,y=0,k=1.,rot=0.,flip=False): s.x,s.y,s.k,s.rot,s.f = x,y,k,rot,-1 if flip else 1
    def __call__(s,p):
        p = np.asarray(p,float).reshape(-1,2); c,n = math.cos(s.rot),math.sin(s.rot); X,Y = p[:,0]*s.k,p[:,1]*s.k
        return np.column_stack([s.x+s.f*(X*c-Y*n),s.y+X*n+Y*c])
def raw(C, q, col): cv2.fillPoly(C,[np.round(np.clip(q,-9e3,9e3)*16).astype(np.int32)],col,16,4)
def fill(C, M, p, col, sm=True): raw(C,M(cr(p) if sm else p),col)
def brush(C, M, p, w, col, n=10):                             # variable width stroke; w = list of widths
    c = M(cr(p,False,n)); w = np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(w)),w)*M.k/2
    d = np.gradient(c,axis=0); d /= np.maximum(np.hypot(d[:,0],d[:,1]),1e-6)[:,None]; nn = np.column_stack([-d[:,1],d[:,0]])*w[:,None]
    raw(C,np.vstack([c+nn,(c-nn)[::-1]]),col)
def disc(C, x, y, r, col): cv2.circle(C,(int(x*16),int(y*16)),max(int(r*16),1),col,-1,16,4)
def ribbon(C, M, x, y, L, t, w, col, dirn=-1, ph=0., amp=34, drop=.15):   # wind-blown cloth
    s = np.linspace(0,1,9); p = np.column_stack([x+dirn*L*s,y+drop*L*s*s+amp*s**.7*np.sin(s*6.5-t*9+ph)]); brush(C,M,p,w,col,6)

def ronin(C, M, t, col=K, rim=None, hat=True, wind=1.):       # frontal wanderer: straw hat, cloak, red scarf
    def body(c, acc):
        w = lambda s,ph: 26*math.sin(t*5+ph+s*2)*wind
        brush(C,M,[(-150,-560),(40,-430),(290,-300)],[20,24,20,16],c)                       # scabbard
        fill(C,M,[(-105,-770),(-160,-560),(-190,-330+w(1,0)*.4),(-250-w(1,1),-190+w(1,2)),(-120,-230),(0,-200),(140,-240),(330+w(1,3),-215+w(1,0)),(215,-370),(150,-560),(105,-770)],c)   # cloak
        fill(C,M,[(-85,-520),(-135,-250),(-175,-45),(-110,-22),(-25,-40),(-6,-300),(16,-300),(40,-38),(120,-22),(185,-45),(140,-250),(85,-520)],c,False)   # hakama
        for s in (-1,1): fill(C,M,[(s*62,-40),(s*52,0),(s*120,2),(s*132,-14),(s*100,-40)],c)
        fill(C,M,[(-50,-835),(-125,-775),(-185,-600),(-205,-480),(-120,-450),(-85,-560),(0,-540),(85,-560),(120,-450),(205,-480),(185,-600),(125,-775),(50,-835)],c)   # shoulders, sleeves
        fill(C,M,[(-46,-900),(-42,-820),(0,-795),(42,-820),(46,-900)],c)
        if hat: fill(C,M,[(-215,-838),(-120,-905),(0,-1000),(120,-905),(215,-838),(110,-815),(0,-806),(-110,-815)],c,False)
        else: disc(C,*M([(0,-885)])[0],52*M.k,c); brush(C,M,[(0,-935),(25,-985),(60,-960)],[18,26,6],c)
    if rim is not None:
        m2 = T(M.x-7*M.k,M.y-5*M.k,M.k,M.rot,M.f<0); m0=M; M=m2; body(rim,0); M=m0
    body(col,1)
    a = rim or BONE
    if hat:
        for i in range(-4,5): brush(C,M,[(i*3,-985),(i*22,-900),(i*42,-832+abs(i)*-1.5)],[1,2.5,2],a if i%2 else R)
    brush(C,M,[(-44,-800),(-10,-700),(20,-560)],[3,9,5],a); brush(C,M,[(44,-800),(14,-715),(-2,-672)],[3,9,5],a)
    fill(C,M,[(-88,-562),(88,-562),(90,-515),(-90,-515)],R,False); brush(C,M,[(-95,-560),(-158,-585),(-235,-622)],[15,18,17],R); brush(C,M,[(-88,-570),(-104,-545)],[44,44],GOLD)
    for x in (-95,-60,55,95): brush(C,M,[(x*.6,-500),(x,-280),(x*1.25,-60)],[1,3,4],DR)
    ribbon(C,M,40,-805,430*wind,t,[34,46,40,26,8],R,1,0,46,-.05); ribbon(C,M,30,-800,330*wind,t,[24,34,28,16,5],(24,10,160),1,1.7,40,.12)
    brush(C,M,[(-62,-818),(0,-783),(62,-818)],[34,46,34],R)

def katana(C, M, L=600, blade=BONE, edge=(120,128,138), hilt=K, wrap=R, saya=None):       # hilt at origin, blade along +x
    top = cr([(0,-11),(L*.5,-27),(L*.93,-62)],False); bot = cr([(L,-88),(L*.93,-47),(L*.5,-2),(0,13)],False)
    raw(C,M(np.vstack([top,bot])),blade); mid = cr([(0,2),(L*.5,-13),(L*.94,-54)],False)
    s = np.linspace(0,1,len(mid)); mid2 = mid+np.column_stack([s*0,1.6*np.sin(s*40)]); raw(C,M(np.vstack([top,mid2[::-1]])),edge)
    fill(C,M,[(-8,-34),(8,-34),(8,36),(-8,36)],GOLD,False)
    raw(C,M([(-8,-13),(-165,-3),(-165,23),(-8,15)]),hilt)
    for i in range(7): x=-24-i*21; raw(C,M([(x,-8+i*1.4),(x-9,2+i*1.4),(x,12+i*1.4),(x+9,2+i*1.4)]),wrap)

def slasher(C, M, t, a, lunge=1., col=K, rim=None, acc=R, blade=BONE):    # side view swordsman, sword at angle a
    k = lunge; hip = np.array([0.,-330+30*(1-k)]); ch = hip+(75*k,-215); sh = ch+(5,18); d = np.array([math.cos(a),math.sin(a)]); hd = sh+d*165+(30,25)
    def body(M,c):
        for i in range(3): brush(C,M,[hip+(-10,-20+i*20),hip+(-150-60*i,-30+26*math.sin(t*9+i)),hip+(-270-50*k,40+40*math.sin(t*9+1+i))],[60,60,14],c)
        brush(C,M,[hip+(40,-60),hip+(-120,30),hip+(-300,60)],[22,22,14],c)                      # scabbard
        fill(C,M,[hip+(-50,-60),(-170*k-60,-230),(-330*k-90,-60),(-300*k-60,-20),(-150*k-30,-28),(-20,-190),hip+(40,0)],c)
        fill(C,M,[hip+(-30,-60),(70,-200),(130*k-20,-60),(170*k,-22),(330*k+60,-26),(300*k+70,-120),(200*k+80,-280),hip+(70,-60)],c)
        fill(C,M,[(-300*k-60,-30),(-345*k-60,0),(-250*k-40,2)],c,False); fill(C,M,[(200*k+20,-34),(205*k+20,2),(330*k+80,2),(300*k+70,-24)],c,False)
        fill(C,M,[hip+(-62,-20),ch+(-88,60),ch+(-62,-30),ch+(20,-48),ch+(70,0),ch+(72,90),hip+(66,-20)],c)   # torso
        n = np.array([-d[1],d[0]]); n = n if n[1]>0 else -n
        fill(C,M,[sh+(-45,-35),sh+(20,-35),hd+(-8,-24),hd+(12,14),(sh+hd)/2+n*95+(-25,45),(sh+hd)/2+n*60+(-75,25),sh+(-40,60)],c)   # sleeves
        disc(C,*M([hd])[0],24*M.k,c); hc = ch+(48,-98); disc(C,*M([hc])[0],50*M.k,c); fill(C,M,[hc+(10,-48),hc+(52,-8),hc+(60,14),hc+(46,40),hc+(20,58),hc+(-40,60),hc+(-45,0)],c)
        brush(C,M,[hc+(-28,-38),hc+(-70,-66),hc+(-125,-50+14*math.sin(t*9)),hc+(-190,-10+26*math.sin(t*9+1))],[24,34,30,4],c)
    if rim is not None: body(T(M.x-6*M.k,M.y-7*M.k,M.k,M.rot,M.f<0),rim)
    m = T(*M([hd])[0],M.k,M.rot+a+.08,M.f<0); katana(C,m,570,blade); body(M,col)
    hc = ch+(48,-98); brush(C,M,[hc+(-48,-14),hc+(0,-24),hc+(50,-14)],[14,14,13],acc); ribbon(C,M,*(hc+(-45,-14)),230,t,[12,18,15,4],acc,-1,.5,26,.1)
    fill(C,M,[hip+(-62,-62),hip+(66,-70),hip+(68,-30),hip+(-64,-22)],acc,False); l = rim or BONE
    brush(C,M,[ch+(38,-36),ch+(28,40),hip+(20,-66)],[3,8,4],l)

def walker(C, M, t, i=0, col=K, rim=None, shirt=BONE, tie=R, weapon=0):   # suited man walking at camera
    ph = t*TAU/1.6+i*math.pi; s = math.sin(ph); up = abs(math.cos(ph))*10; M = T(M.x+s*8*M.k,M.y-up*M.k,M.k,M.rot+.012*s,M.f<0)
    def body(M,c):
        for sd in (-1,1):
            l = 34*max(0,s*sd); fill(C,M,[(sd*14,-520),(sd*96,-520),(sd*88,-260),(sd*76,-40-l),(sd*92,-6-l),(sd*70,6-l),(sd*30,4-l),(sd*22,-40-l),(sd*18,-260)],c,False)
            sw = 26*s*sd; brush(C,M,[(sd*128,-800),(sd*178,-640),(sd*(172),-500+sw*.3),(sd*150,-400+sw)],[78,72,60,46],c); disc(C,*M([(sd*150,-372+sw)])[0],24*M.k,c)
        w = 20*math.sin(ph*2+1)
        fill(C,M,[(-55,-872),(-150,-835),(-165,-780),(-118,-600),(-140+w*.4,-430),(-165+w,-250),(-30,-300),(30,-300),(165+w,-250),(140+w*.4,-430),(118,-600),(165,-780),(150,-835),(55,-872)],c)
        fill(C,M,[(-36,-930),(-44,-850),(44,-850),(36,-930)],c,False); fill(C,M,[(-54,-985),(-50,-930),(-26,-890),(0,-880),(26,-890),(50,-930),(54,-985),(40,-1035),(0,-1052),(-40,-1035)],c)
    if weapon==1:
        m=T(*M([(150,-372-26*s)])[0],M.k*.9,1.15 if M.f>0 else 1.15,M.f<0); katana(C,m,470)
    if weapon==2:
        m=T(*M([(-120,-690)])[0],M.k*.95,-2.25,M.f<0); katana(C,m,470)
    if rim is not None: body(T(M.x-6*M.k,M.y-5*M.k,M.k,M.rot,M.f<0),rim)
    body(M,col)
    fill(C,M,[(-34,-868),(0,-700),(34,-868),(0,-850)],shirt,False); fill(C,M,[(-11,-846),(11,-846),(15,-745),(0,-712),(-15,-745)],tie,False)
    skin = tuple(int(v*.82) for v in shirt); fill(C,M,[(-30,-915),(-33,-862),(0,-835),(33,-862),(30,-915)],tuple(int(v*.7) for v in skin),False)
    for s_ in (-1,1): fill(C,M,[(s_*50,-985),(s_*66,-990),(s_*64,-955),(s_*50,-940)],skin)
    fill(C,M,[(-54,-985),(-51,-930),(-26,-889),(0,-879),(26,-889),(51,-930),(54,-985),(47,-1012),(12,-1022),(-30,-1016),(-48,-1006)],skin)
    fill(C,M,[(54,-985),(51,-930),(26,-889),(0,-879),(14,-930),(20,-1000),(47,-1012)],tuple(int(v*.72) for v in skin))
    fill(C,M,[(-50,-985),(-6,-982),(-10,-950),(-44,-950)],K,False); fill(C,M,[(6,-982),(50,-985),(44,-950),(10,-950)],K,False); brush(C,M,[(-8,-976),(8,-976)],[6,6],K)
    brush(C,M,[(-40,-976),(-24,-958)],[4,4],R); brush(C,M,[(16,-976),(32,-958)],[4,4],R); brush(C,M,[(-12,-912),(12,-914)],[3,4],K)

def boss(C, M, t, talk=0., suit=(22,18,22), skin=BONE, sh=K, lens=R, shirt=R):            # bust: slick hair, shades, cigarette, half in shadow
    b = 5*math.sin(t*2.2)
    fill(C,M,[(-150,-250+b),(-400,-150+b),(-560,-20+b),(-640,420),(640,420),(560,-20+b),(400,-150+b),(150,-250+b)],suit)
    fill(C,M,[(-150,-270+b),(-60,150),(0,420),(60,150),(150,-270+b),(0,-190+b)],shirt,False)
    fill(C,M,[(-112,-420),(-120,-250+b),(-40,-60),(0,40),(40,-60),(120,-250+b),(112,-420)],skin,False)          # neck and open chest
    fill(C,M,[(8,-420),(30,-200),(0,40),(40,-60),(120,-250+b),(112,-420)],sh,False)
    for s in (-1,1):                                                                              # collar and lapels
        fill(C,M,[(s*118,-292+b),(s*195,-215+b),(s*92,10),(s*34,-55)],shirt,False); brush(C,M,[(s*118,-292+b),(s*36,-55)],[5,5],K)
        fill(C,M,[(s*165,-262+b),(s*330,-120),(s*262,-40),(s*300,0),(s*70,420),(s*0,420),(s*80,120)],(40,34,40),False); brush(C,M,[(s*330,-120),(s*262,-40),(s*300,0),(s*70,420)],[4,5,5,4],BONE if s<0 else (90,80,90),2)
    for i in range(-9,10): brush(C,M,[(i*62+ (40 if i>0 else -40),20+abs(i)*2),(i*66+(40 if i>0 else -40),420)],[2,2],(52,44,50)) if abs(i)>5 else None
    for s in (-1,1): fill(C,M,[(s*176,-640),(s*212,-668),(s*214,-600),(s*182,-545),(s*165,-560)],skin if s<0 else sh)
    face = [(-172,-720),(-178,-600),(-160,-500),(-112,-410),(-46,-366),(0,-360),(46,-366),(112,-410),(160,-500),(178,-600),(172,-720),(90,-800),(-90,-800)]
    fill(C,M,face,skin)
    fill(C,M,[(20,-800),(34,-640),(62,-560),(28,-540),(44,-500),(24,-440),(36,-366),(112,-410),(160,-500),(178,-600),(172,-720),(90,-800)],sh)     # shadow side
    fill(C,M,[(-182,-640),(-196,-760),(-150,-868),(-40,-915),(80,-905),(168,-840),(196,-740),(182,-640),(160,-735),(110,-782),(20,-800),(-70,-785),(-140,-748),(-164,-690)],sh)   # hair
    for i in range(7): brush(C,M,[(-150+i*44,-778-8*math.sin(i)),(-120+i*42,-840),(-60+i*36,-896)],[2,5,2],(105,95,105))
    for s in (-1,1):                                                                              # shades
        fill(C,M,[(s*16,-664),(s*158,-676),(s*150,-606),(s*120,-578),(s*56,-576),(s*24,-606)],K,False); fill(C,M,[(s*28,-654),(s*146,-664),(s*139,-611),(s*114,-590),(s*60,-588),(s*34,-611)],lens,False)
        g = ((t*.55)%1.4)*320-200; q=[(max(min(g+s*88-20+v,s*88+52),s*88-52),y) for v,y in ((0,-656),(26,-656),(6,-592),(-20,-592))]; fill(C,M,q,(225,225,255),False)
    brush(C,M,[(-22,-650),(22,-650)],[13,13],K); brush(C,M,[(-150,-664),(-184,-640)],[12,10],K)
    brush(C,M,[(-4,-600),(-24,-520),(-6,-508)],[3,6,4],sh); brush(C,M,[(-108,-700),(-60,-716),(-20,-694)],[9,15,10],sh)
    d = 16*talk; fill(C,M,[(-62,-446),(-20,-456),(30,-450),(30,-440+d),(-20,-436+d*1.3),(-58,-440+d*.6)],sh); brush(C,M,[(-28,-412+d),(12,-412+d)],[3,4],sh)
    brush(C,M,[(-150,-560),(-118,-505),(-96,-455)],[3,7,2],R)                                      # scar
    cx,cy = -56,-442; brush(C,M,[(cx,cy),(cx-105,cy+26)],[13,13],(245,248,250)); q = M([(cx-108,cy+27)])[0]; disc(C,*q,8*M.k,(40,120,255))
    s = np.linspace(0,1,12); p = np.column_stack([cx-108-70*s+40*np.sin(s*7-t*3)*s,cy+20-520*s]); o = C.copy(); brush(o,M,p,[5,12,20,34,44],(215,215,220)); cv2.addWeighted(o,.42,C,.58,0,C)

def sakura(C, x, y, r, rot, col, core=GOLD, line=None):
    for i in range(5):
        a = rot+TAU*i/5; m = T(x,y,r,a); p = [(0,0),(.32,-.45),(.36,-.82),(.12,-1.),(0,-.86),(-.12,-1.),(-.36,-.82),(-.32,-.45)]; fill(C,m,p,col)
        if line: cv2.polylines(C,[np.round(m(cr(p))*16).astype(np.int32)],True,line,max(1,int(r*.05)),16,4)
        brush(C,m,[(0,-.2),(0,-.5)],[.03,.05],core)
    disc(C,x,y,r*.16,core)
def koi(C, M, t, a=R, b=BONE, line=K):                         # fish bending along a moving spine, facing up
    s = np.linspace(0,1,40); x = 60*np.sin(s*4.4-t*4)*(.25+s); y = -330+660*s; w = 118*np.sin(np.clip(s*1.06+.10,0,1)*math.pi)**.75*(1-.35*s)*np.sqrt(np.clip(1-(1-np.clip(s/.13,0,1))**2,.09,1))+6
    c = np.column_stack([x,y]); d = np.gradient(c,axis=0); d/=np.hypot(d[:,0],d[:,1])[:,None]; n = np.column_stack([-d[:,1],d[:,0]]); at = lambda i,o: c[i]+n[i]*o
    fl = 24*math.sin(t*4)
    for sd in (-1,1):
        for (i,L,q) in ((11,165,95),(22,95,70)): fill(C,M,[at(i,sd*w[i]*.8),at(i,sd*(w[i]+L))+(0,q+fl*sd),at(i,sd*(w[i]+L*.6))+(0,q+55),at(i+4,sd*w[i+4]*.7)],line); fill(C,M,[at(i,sd*w[i]*.8),at(i,sd*(w[i]+L-14))+(0,q+fl*sd),at(i,sd*(w[i]+L*.6))+(0,q+40),at(i+3,sd*w[i+3]*.7)],a if i==11 else b)
        e = c[-1]; fill(C,M,[e+(0,-20),e+(sd*60,60),e+(sd*115-x[-1]*.4,185),e+(sd*30,130),e+(0,50)],line); fill(C,M,[e+(0,-8),e+(sd*52,64),e+(sd*98-x[-1]*.4,168),e+(sd*28,112),e+(0,40)],a)
    raw(C,M(np.vstack([c+n*(w+9)[:,None],(c-n*(w+9)[:,None])[::-1]])),line); raw(C,M(np.vstack([c+n*w[:,None],(c-n*w[:,None])[::-1]])),b)
    for i0,i1,o in ((8,15,.25),(17,25,-.25),(27,34,.1)):
        ii = np.arange(i0,i1); z = np.sin(np.linspace(0,math.pi,len(ii)))[:,None]; raw(C,M(np.vstack([c[ii]+n[ii]*w[ii,None]*(o+.62*z),(c[ii]+n[ii]*w[ii,None]*(o-.62*z))[::-1]])),a)
    for i in range(10,36,2):                                   # scales
        for j in np.linspace(-.75,.75,6):
            q = M([at(i,(j+(.13 if i%4 else 0))*w[i])])[0]; g = math.degrees(M.rot); cv2.ellipse(C,(int(q[0]),int(q[1])),(max(int(w[i]*.17*M.k),1),max(int(15*M.k),1)),g,0,180,line,max(1,int(2.4*M.k)),16)
    for sd in (-1,1): q=M([at(5,sd*w[5]*.62)])[0]; disc(C,*q,13*M.k,line); disc(C,*q,6*M.k,GOLD); brush(C,M,[at(1,sd*w[1]*.6),at(0,sd*60)+(0,-10),at(0,sd*85)+(0,40)],[6,5,2],line)
def seigaiha(C, r, col, bg, line, dy=0.):
    for j,y in enumerate(np.arange(-r,H+3*r,r*.5)):
        for x in np.arange(-r+(j%2)*r,W+2*r,2*r):
            for q,c in ((1.,line),(.93,bg),(.70,line),(.63,col),(.40,line),(.33,bg)): disc(C,x,y+dy,r*q,c)
def tattoo_back(C, M, t, skin=BONE, sh=K):                    # man seen from behind, living irezumi
    b = 1+.012*math.sin(t*2.6); m = T(M.x,M.y,M.k*b,M.rot,M.f<0)
    back = [(-120,-560),(-190,-500),(-380,-440),(-500,-340),(-560,-120),(-590,240),(-400,330),(-372,120),(-345,-40),(-330,150),(-285,430),(-270,700),(270,700),(285,430),(330,150),(345,-40),(372,120),(400,330),(590,240),(560,-120),(500,-340),(380,-440),(190,-500),(120,-560)]
    fill(C,m,back,sh); q = [(x*.985,y+6) for x,y in back]; fill(C,m,q,skin)
    fill(C,m,[(-108,-720),(-118,-540),(0,-480),(118,-540),(108,-720)],skin,False)
    A = np.zeros((H,W),np.uint8); raw(A,m(cr([(-150,-470),(-360,-405),(-455,-300),(-510,-110),(-525,60),(-405,90),(-352,-60),(-318,150),(-272,430),(-262,700),(262,700),(272,430),(318,150),(352,-60),(405,90),(525,60),(510,-110),(455,-300),(360,-405),(150,-470),(0,-420)])),255)
    X = np.empty_like(C); X[:] = IND; seigaiha(X,74*M.k,(150,96,60),IND,BONE,(t*30)%(74*M.k))
    disc(X,*m([(150,-190)])[0],215*m.k,K); disc(X,*m([(150,-190)])[0],205*m.k,R)
    mk = T(*m([(-20,90)])[0],m.k*1.18,.42+.06*math.sin(t*2),M.f<0); koi(X,mk,t)
    for i,(x,y,r) in enumerate(((-370,-230,98),(330,130,92),(395,-190,70),(-235,330,86),(200,440,96),(-430,-40,64),(-150,-330,66),(20,520,74))): p=m([(x,y)])[0]; sakura(X,*p,r*m.k,t*.35+i,(150,120,240) if i%2 else BONE,GOLD,K)
    a = cv2.GaussianBlur(A,(0,0),1.2)[...,None]/255.; C[:] = (C*(1-a)+X*a).astype(np.uint8)
    for s in (-1,1): brush(C,m,[(s*70,-300),(s*150,-170),(s*175,20),(s*120,150)],[2,9,8,2],K)
    brush(C,m,[(0,-470),(6,-150),(0,250),(0,640)],[2,4,4,2],K)
    fill(C,m,[(-128,-690),(-150,-820),(-120,-930),(0,-985),(120,-930),(150,-820),(128,-690),(90,-640),(0,-622),(-90,-640)],sh)     # hair
    for i in range(-5,6): brush(C,m,[(i*8,-965),(i*24,-830),(i*18,-660)],[2,4,2],(95,88,95))
    for s in (-1,1): fill(C,m,[(s*140,-830),(s*178,-835),(s*172,-760),(s*138,-735)],skin)
    ribbon(C,m,-130,-872,260,t,[26,36,30,8],R,-1,0,34,.25); brush(C,m,[(-148,-872),(0,-850),(148,-872)],[34,38,34],R)

# ---------- scenery
def petals(C, t, seed=1, n=46, col=(170,150,250), sp=1., k=1.):
    g = rnd(seed)
    for i in range(n):
        x0,y0,r,v,p = g.uniform(0,1),g.uniform(0,1),g.uniform(6,20)*k,g.uniform(.5,1.3)*sp,g.uniform(0,TAU)
        x = (x0*W+260*t*v)%(W+80)-40; y = (y0*H+170*t*v+22*math.sin(t*3+p))%(H+80)-40; m = T(x,y,r,p+t*3*v); s = .35+.65*abs(math.sin(t*4*v+p))
        fill(C,m,[(0,-1),(.7*s,-.3),(.5*s,.6),(0,.95),(-.5*s,.6),(-.7*s,-.3)],col)
def rain(C, t, col=(150,150,165), n=130, seed=3):
    g = rnd(seed,int(t*30)); o = C.copy()
    for x,y,L in zip(g.uniform(-100,W+200,n),g.uniform(-100,H,n),g.uniform(50,190,n)): cv2.line(o,(int(x),int(y)),(int(x-L*.22),int(y+L)),col,2,16)
    cv2.addWeighted(o,.6,C,.4,0,C)
def torii(C, x, y, k, col, line=None):
    m = T(x,y,k); f = lambda p,c=col: fill(C,m,p,c,False)
    for s in (-1,1): f([(s*250,0),(s*200,-640),(s*245,-640),(s*305,0)])
    f([(-330,-500),(330,-500),(330,-450),(-330,-450)]); fill(C,m,[(-440,-720),(-200,-690),(0,-684),(200,-690),(440,-720),(415,-645),(200,-632),(0,-628),(-200,-632),(-415,-645)],col); f([(-28,-640),(28,-640),(28,-490),(-28,-490)])
def pagoda(C, x, y, k, col):
    m = T(x,y,k)
    for i in range(5):
        w,z = 190-28*i,-i*125; fill(C,m,[(-w*.62,z),(w*.62,z),(w*.6,z-95),(-w*.6,z-95)],col,False); fill(C,m,[(-w*1.25,z-78),(-w*.7,z-98),(0,z-150),(w*.7,z-98),(w*1.25,z-78),(0,z-88)],col)
    brush(C,m,[(0,-600),(0,-860)],[14,3],col)
def grass(C, t, col, y=H-40, n=150, h=130):
    g = rnd(5)
    for x,q in zip(g.uniform(-20,W+20,n),g.uniform(.4,1,n)): brush(C,T(),[(x,H+10),(x+14*math.sin(t*3+x*.01),y-h*q*.5),(x+60*q+28*math.sin(t*3+x*.01),y-h*q)],[9,6,1],col,4)
def tree(C, x, y, k, t, bark=K, flower=(165,140,248)):
    m = T(x,y,k); brush(C,m,[(0,40),(30,-200),(-30,-420),(60,-640)],[120,86,64,30],bark)
    br = [[(10,-300),(-170,-450),(-380,-520)],[(-20,-430),(150,-560),(380,-600)],[(30,-560),(-90,-720),(-240,-790)],[(50,-620),(150,-770),(260,-850)]]
    for b in br: brush(C,m,b,[46,28,8],bark)
    g = rnd(8)
    for b in br:
        e = np.array(cr(b,False))[8:]
        for _ in range(16): p = e[g.integers(len(e))]+g.normal(0,75,2); q=m([p])[0]; sakura(C,q[0]+5*math.sin(t*2+p[0]),q[1],g.uniform(22,46)*k,g.uniform(0,6),flower if g.random()<.65 else BONE,(60,40,190))
def bamboo(C, t, col, line, seed=2, cut=None, n=9):
    g = rnd(seed)
    for i in range(n):
        x = (i+.5)*W/n+g.uniform(-40,40); w = g.uniform(30,62); 
        for part in ((0,1) if cut is not None else (0,)):
            if cut is not None:
                yc = H*.5+(x-W/2)*.35; y0,y1 = ((-60,yc) if part==0 else (yc,H+60)); ox,oy = ((60*cut,-120*cut) if part==0 else (0,0)); sl = w*.35
                raw(C,np.array([(x-w/2+ox,y0+oy),(x+w/2+ox,y0+oy),(x+w/2+ox,y1+oy+(sl if part==0 else sl)),(x-w/2+ox,y1+oy-sl)],float),col)
            else: y0,y1,ox,oy = -60,H+60,6*math.sin(t*2+i),0; raw(C,np.array([(x-w/2+ox,y0),(x+w/2+ox,y0),(x+w/2,y1),(x-w/2,y1)],float),col)
            for y in np.arange(-40+g.uniform(0,60) if False else -40+(i*37)%90,H,190):
                if y0<y<y1: cv2.line(C,(int(x-w/2+ox),int(y+oy)),(int(x+w/2+ox),int(y+oy)),line,6,16)
