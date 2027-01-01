"""Fast "mixed media" treatment for the disc: 2-frame bursts on every sung word, camera punches, smears, beat echoes.
Everything is made from the performer and the record. All takes share the song's clock, so jumping between them keeps the lips right."""
import math,cv2,numpy as np
from render import blur,samp,N1,N2,FPS,BEATS,LY
W,H=1440,1080; CX,CY,RI=720,540,522; FC=(720,500)             # FC = where the face sits, zooms aim there
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); RR=np.sqrt((xx-CX)**2+(yy-CY)**2); IN=np.clip((RI*.992-RR)/2,0,1)
RED=np.array([.93,.02,.05],np.float32); g3=lambda l:np.repeat(l[...,None],3,2); lum=lambda f:f@np.array([.30,.50,.20],np.float32)
def zoom(im,z,c=FC,dx=0,dy=0): return cv2.warpAffine(im,np.float32([[z,0,c[0]*(1-z)+dx],[0,z,c[1]*(1-z)+dy]]),(W,H),flags=cv2.INTER_LINEAR)
def radial(im,s,n=7): return sum(zoom(im,1+s*i/n) for i in range(n))/n
def smear(im,n,ax): return cv2.blur(im,(int(n)|1,1) if ax==0 else (1,int(n)|1)) if n>=3 else im
def levels(l,a=.03,b=.72,g=.9): return np.clip((l-a)/(b-a),0,1)**g
# --- looks: full frame (float rgb), matte, seed -> full frame
def neg(f,p,q):
    """negative inside the disc only: the surround stays black, so it never strobes the whole screen"""
    l=levels(lum(f)); m=IN[...,None]; n=.78-.74*np.clip(l*1.15,0,1); return g3(levels(lum(f))*.6)*(1-m)+g3(np.clip(n,0,1))*m
def negr(f,p,q): return neg(radial(f,.30),p,q)
def red(f,p,q): return levels(lum(f),.02,.62,.85)[...,None]*RED*1.05
def redneg(f,p,q):
    l=levels(lum(f)); m=IN[...,None]; return (l*.6)[...,None]*RED*(1-m)+((1-np.clip(l*1.2,0,1))*.86)[...,None]*RED*m
def reds(f,p,q): return red(smear(f,120,q%2)*1.25,p,q)
def xray(f,p,q):
    """scan-film lines: fine edges plus a faint body glow"""
    l=levels(lum(f)); e=np.abs(blur(l,1.1)-blur(l,3.2)); gx=cv2.Sobel(blur(l,1.2),cv2.CV_32F,1,0); gy=cv2.Sobel(blur(l,1.2),cv2.CV_32F,0,1)
    e=np.clip(e*7+np.sqrt(gx*gx+gy*gy)*.45-.05,0,1); e=np.clip(e+blur(e,6)*.6+p*.07,0,1); return g3(e)
def xred(f,p,q): return lum(xray(f,p,q))[...,None]*RED*1.5
def half(f,p,q):
    l=np.clip(levels(blur(lum(f),2.5),.02,.66,.8),0,1); a=.5; s=2*math.pi/11; u,v=(xx*math.cos(a)+yy*math.sin(a))*s,(-xx*math.sin(a)+yy*math.cos(a))*s
    return g3(np.clip((l*2.3-1.05+.5*(np.cos(u)+np.cos(v)))*2.2,0,1)*np.clip(l*6,0,1))
def scan(f,p,q):
    """horizontal slices torn sideways, x-ray film style"""
    rs=np.random.RandomState(q); row=np.repeat(rs.normal(0,1,H//18+1),18)[:H]*rs.choice([0,1],H//18+1,p=[.45,.55]).repeat(18)[:H]
    g=cv2.remap(f,xx+(row*46).astype(np.float32)[:,None],yy,cv2.INTER_LINEAR); l=levels(lum(np.maximum(g,smear(g,90,0)*.9)),.03,.7); return g3(l*(.78+.22*np.cos(yy*math.pi/3)))
def sil(f,p,q):
    """white cut-out of the performer on the dimmed picture"""
    d=f*.45*(1-p[...,None]); return np.clip(d+g3(p)+(blur(p,10,2)*.5+blur(p,42,8)*.5)[...,None]*(1-p[...,None]),0,1)
def silr(f,p,q): return np.clip(red(f,p,q)*.8*(1-p[...,None])+g3(p*.97),0,1)
def plain(f,p,q): return f
def smr(f,p,q): return np.clip(radial(f,.35)*1.25,0,1)
# per word: (look, other take?) every 2 frames, then back to the clean picture so the lips can be read
PAT=[[(negr,0),(reds,1),(xray,0)],[(reds,0),(neg,1),(half,0),(red,0)],[(sil,0),(sil,0),(silr,0),(xray,1)],[(scan,1),(redneg,0),(half,1)],[(xray,1),(xred,1),(negr,0),(red,0)],[(half,1),(reds,1),(scan,0),(sil,0)],[(smr,1),(xred,0),(redneg,1),(xray,0)]]
WORDS=[w[0] for _,_,ws in LY for w in ws]; WF=[round(t*FPS) for t in WORDS]
ALT={'a':'cdb','b':'acd','c':'adb','d':'acb'}; POSE={'a':(800,0),'b':(700,15),'c':(880,0),'d':(740,7)}
CZ=[1.,1.07,1.02,1.10,1.04,1.08]
def word(fi):
    j=max([i for i,f in enumerate(WF) if f<=fi],default=-1); return j,(fi-WF[j] if j>=0 else 99)
def plan(fi):
    """-> look, take offset, seed, word index, frames since the word"""
    j,a=word(fi)
    if j<0: return plain,0,0,j,a
    nx=WF[j+1] if j+1<len(WF) else 603; pat=PAT[j%len(PAT)]; n=min(len(pat),max(1,(nx-WF[j]-5)//2))
    if a//2<n: k,o=pat[a//2]; return k,o,j*31+a//2,j,a
    # long held word: one short accent on a beat, well away from the next word
    for b in BEATS:
        bf=round(b*FPS)
        if bf>WF[j]+2*n+6 and bf+10<nx and bf<=fi<bf+4: return ((xray,half)[j%2],0,j*31+9,j,a) if fi<bf+2 else ((xred,red)[j%2],0,j*31+10,j,a)
    return plain,0,0,j,a
def camera(fi,j,a,beat):
    t=fi/FPS; z1=CZ[j%6] if j>=0 else 1.; z0=CZ[(j-1)%6] if j>0 else 1.; e=1-math.exp(-a*.55) if j>=0 else 1
    z=z0+(z1-z0)*e+.0012*min(a,45)+.035*beat; kick=math.exp(-a*.42) if j>=0 else 0
    s=(1 if j%2 else -1); return z+.09*kick,s*26*kick*math.cos(a*1.9),14*kick*math.sin(a*2.3)
LENS=np.clip((RI*.990-RR)/2.2,0,1)[...,None]; EDGE_=(np.exp(-((RR/RI-.972)/.012)**2)*.20)[...,None]
def treat(f,p,fi,cuts,beat):
    """the circle itself never moves: everything happens behind the lens"""
    f=np.clip(treat_(f,p,fi,cuts,beat),0,1); w=np.clip((RR/RI-.62)/.38,0,1)[...,None]; f=f*(1-w)+w*np.stack([zoom(f[...,0],1.010,(CX,CY)),f[...,1],zoom(f[...,2],.990,(CX,CY))],2)   # colour fringes near the rim
    return (f*(1-.45*w**3)+EDGE_*(.4+f))*LENS
def treat_(f,p,fi,cuts,beat):
    look,_,q,j,a=plan(fi); f=look(f,p,q); z,dx,dy=camera(fi,j,a,beat)
    if look is plain and beat>.12:                              # beat echo: a faint red/white ghost swelling out of the picture
        gh=zoom(f,1.05+.16*(1-beat)); l=levels(lum(gh),.25,.9); f=1-(1-np.clip(f,0,1))*(1-(l*beat*.42)[...,None]*(RED if int(fi/FPS/.4405)%2 else np.ones(3,np.float32)))
    near=min(((fi-c,i) for i,c in enumerate(cuts)),key=lambda v:abs(v[0]+.5)); d,i=near; ax=i%2; sg=1 if i%4<2 else -1
    if -3<=d<=2:                                                # whip into the next phrase
        e={-3:.18,-2:.45,-1:1.,0:1.,1:.45,2:.16}[d]; off=sg*(1 if d<0 else -1)*190*e*e; f=zoom(f,z*(1+.05*e),FC,dx+(off if ax==0 else 0),dy+(off if ax else 0)); return np.clip(smear(f,260*e,ax)*(1+.25*e),0,1)
    return zoom(f,z,FC,dx,dy)
