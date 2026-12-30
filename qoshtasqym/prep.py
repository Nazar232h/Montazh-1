"""Заготовки: гравюра из кадров, ромашки, облака, лепестки"""
import cv2,numpy as np,glob,os,subprocess,sys
D='/home/user/Montazh-1/qoshtasqym/';O=D+'sprites/'
def engrave(im,a,sc,gam=.62,dens=1.,tone=.55):
    """портрет -> чёрно-белая гравюра: тон + штриховка, изогнутая по форме"""
    h,w=im.shape[:2];W,H=int(w*sc),int(h*sc);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);g=cv2.fastNlMeansDenoising(g,None,5,5,15)
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;g=np.clip(g,0,1)**gam
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;a=np.clip((a-.35)/.5,0,1)
    lo,hi=np.percentile(g[a>.6],[2,99.6]);g=np.clip((g-lo)/(hi-lo),0,1)
    loc=cv2.GaussianBlur(g,(0,0),W/26);g=np.clip(g+.30*(g-loc),0,1);sh=np.clip(g+1.3*(g-cv2.GaussianBlur(g,(0,0),2.2)),0,1)
    y,x=np.mgrid[0:H,0:W].astype(np.float32);form=cv2.GaussianBlur(g,(0,0),W/70)*46
    def hatch(ang,p):u=x*np.sin(ang)+y*np.cos(ang)+form;return .5+.5*np.sin(u*2*np.pi/p)
    d=1-sh;l1=hatch(.55,6.2);l2=hatch(-.75,6.2);ink=np.clip((d*1.25*dens-l1)*3.2+.25,0,1)*np.clip((d-.16)*5,0,1);ink2=np.clip(((d-.42)*1.7-l2)*3+.2,0,1)
    v=1-np.maximum(ink,ink2)*.92;v=v*(1-tone)+tone*(sh**1.05);v=np.clip(v*1.06+.02,0,1);v*=1-.65*np.exp(-((a-.5)/.25)**2)*(a<.95)
    return (np.dstack([v*.965,v*.985,v,a])*255).clip(0,255).astype(np.uint8)
def big(a):
    n,l,s,_=cv2.connectedComponentsWithStats((a>120).astype(np.uint8));return a*cv2.dilate(np.isin(l,1+np.where(s[1:,4]>.03*s[1:,4].max())[0]).astype(np.uint8),np.ones((9,9)))
J=[('ear',range(9,30),1.62),('sit',range(5,21),1.45),('front',range(12,13),1.75)]
if len(sys.argv)>1:
    k,r,s=J[int(sys.argv[1])]
    for i in r:
        im=cv2.imread(f'cut4/{k}_{i:02d}.png',-1);cv2.imwrite(O+f'{k}{i-r[0]:02d}.webp',engrave(im[...,:3],big(im[...,3]),s,.72 if k!='front' else .6),[64,95])
    sys.exit()
rng=np.random.default_rng(1)
# ромашки
def daisy(sz,seed):
    r=np.random.default_rng(seed);S=sz*2;im=np.zeros((S,S,4),np.float32);yy,xx=np.mgrid[0:S,0:S].astype(np.float32);c=S/2
    for ring,n in((1.0,13),(.86,11)):
        for k in range(n):
            th=2*np.pi*k/n+ring*2+r.normal(0,.06);L=S*.46*ring*r.uniform(.92,1.04);w=S*.066*r.uniform(.9,1.15);dx,dy=xx-c,yy-c
            u=(dx*np.cos(th)+dy*np.sin(th))/L;v=(-dx*np.sin(th)+dy*np.cos(th))/w;v=v+.25*np.sin(u*3+k)
            prof=np.sqrt(np.clip(u*(1.02-u)*4,0,1))**.75;m=np.clip((prof-np.abs(v))*w*.6+.5,0,1)*(u>.08)*(u<1.02)
            sh=.97-.34*np.clip(1-u*2.6,0,1)-.20*np.abs(v)**3-.17*(np.sin(v*9+u*1.5)>.72)*(u<.8);e=np.clip((prof-np.abs(v))*w*.35-.3,0,1);sh=sh*(.18+.82*e)
            im[...,:3]=im[...,:3]*(1-m[...,None])+(sh*m)[...,None]*np.float32([246,250,252]);im[...,3]=np.maximum(im[...,3],m)
    q=np.hypot(xx-c,yy-c)/(S*.115);m=np.clip((1-q)*S*.05+.5,0,1);z=np.clip(1.05-.6*q**2,0,1)+.0;st=rng.random((S//5+1,S//5+1)).astype(np.float32);st=cv2.resize(st,(S,S),interpolation=cv2.INTER_CUBIC)
    col=(z*(.55+.6*st))[...,None]*np.float32([48,18,190]);im[...,:3]=im[...,:3]*(1-m[...,None])+col*m[...,None];im[...,3]=np.maximum(im[...,3],m)
    return cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA)
def save(n,i):
    a=i[...,3:];i=i.copy();i[...,:3]=np.where(a>.003,i[...,:3]/np.maximum(a,.003),0);i[...,3]*=255;cv2.imwrite(O+n+'.webp',i.clip(0,255).astype(np.uint8),[64,95])
for k in range(3):save(f'daisy{k}',daisy(420,k))
# лист и стебель — бордовые
S=600;yy,xx=np.mgrid[0:S//2,0:S].astype(np.float32);u=xx/S;v=(yy-S/4)/(S*.15);pr=np.clip(np.sin(np.pi*np.clip(u,0,1)**.8),0,1);m=np.clip((pr-abs(v))*40,0,1);sh=.55+.4*(v<0)-.35*(np.abs(v)<.05)-.25*(np.sin((u*16-abs(v)*3)*2*np.pi*.6)>.8)
lf=np.dstack([(sh*m)[...,None]*np.float32([38,14,150]),m]);save('leaf',cv2.resize(lf,(300,150),interpolation=cv2.INTER_AREA))
# лепесток/перо
w=np.zeros((120,300,4),np.float32);yy,xx=np.mgrid[0:120,0:300].astype(np.float32);u=xx/300;v=(yy-60-10*np.sin(u*4))/34;pr=np.sqrt(np.clip(4*u*(1-u),0,1));m=np.clip((pr-abs(v))*14,0,1);sh=.98-.25*abs(v)-.3*(abs(v)<.05)-.12*(np.sin(u*90+v*8)>.6)
save('petal',np.dstack([(sh*m)[...,None]*np.float32([250,252,252]),m]))
# облака: клубы с мягкой светотенью
def cloud(W,H,seed,n=150):
    r=np.random.default_rng(seed);im=np.zeros((H,W,4),np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);P=[]
    for i in range(n):
        x=r.normal(.5,.17);y=r.uniform(0,1);top=.80-.55*np.exp(-((x-.45)/.17)**2)-.16*np.exp(-((x-.68)/.1)**2);yc=top+(1-top)*.72*y;P.append((yc,x,r.uniform(.05,.115)*(1-.25*y)))
    P.sort()
    for yc,x,rad in P:
        R=rad*W;cx,cy=x*W,yc*H*.86;x0,x1,y0,y1=[int(q) for q in(max(cx-R*1.3,0),min(cx+R*1.3,W),max(cy-R*1.3,0),min(cy+R*1.3,H))]
        if x1-x0<4 or y1-y0<4:continue
        X,Y=(xx[y0:y1,x0:x1]-cx)/R,(yy[y0:y1,x0:x1]-cy)/R;an=np.arctan2(Y,X);b=1+.055*np.sin(an*7+x*50)+.035*np.sin(an*15+yc*70);q=np.hypot(X,Y)/b
        m=np.clip((1-q)*R*.13,0,1);nz=np.sqrt(np.clip(1-q*q,0,1));l=np.clip(.44+.40*(-.55*X-.72*Y)+.22*nz,0,1);l=l*(1-.25*np.clip(yc-.3,0,1));T=im[y0:y1,x0:x1]
        T[...,:3]=T[...,:3]*(1-m[...,None])+(l*m)[...,None]*255;T[...,3]=np.maximum(T[...,3],m)
    f=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),3);f/=f.std();f2=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),11);f2/=f2.std()
    mx=(xx+f2*9+f*2.2).astype(np.float32);my=(yy+np.roll(f2,40,1)*9+np.roll(f,17,0)*2.2).astype(np.float32);im=cv2.remap(im,mx,my,cv2.INTER_LINEAR);im=.65*im+.35*cv2.GaussianBlur(im,(0,0),5)
    fade=np.clip((H*.97-yy)/(H*.22),0,1)[...,None];return im*fade
for k in range(4):save(f'cloud{k}',cloud(900,560,20+k))
print('ok')
