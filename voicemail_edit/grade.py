import numpy as np,cv2
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
H,W=1280,720
yy,xx=np.mgrid[0:H,0:W].astype('f'); 
def gain(f,a):
    g=f.mean(2); m=a<20
    med=np.median(g[m]) if m.sum()>5000 else 160
    return float(np.clip((165/max(med,1))**.75,.85,1.6))
def grade(f,a,g):
    """f BGR uint8 D-Log-M-ish, a uint8 matte -> BGR float 0..1"""
    x=f.astype('f')/255; A=a.astype('f')/255
    al=cv2.GaussianBlur(cv2.erode(A,np.ones((5,5),'u1')),(0,0),1.3)[...,None]
    x=np.clip(x*g,0,1.2)
    x=np.clip((x-np.array([.135,.115,.105],'f'))/np.array([.70,.66,.64],'f'),0,1.3)   # lift out + cast
    L=(x@np.array([.114,.587,.299],'f'))[...,None]
    # subject: warm, contrasty
    s=x*np.array([.90,.975,1.03],'f'); Ls=(s@np.array([.114,.587,.299],'f'))[...,None]
    skin=sm(x[...,2:3]-x[...,0:1],-.10,.12)*sm(L,.10,.3)
    s=Ls+(s-Ls)*(1.0-.27*skin); s=np.clip(s,0,1.3)**1.12*.93+.02*(1-skin)*sm(L,0,.08)
    s*=1+skin*np.array([.02,.10,.16],'f')
    d=s[...,2:3]-s[...,1:2]; lim=.10+.22*Ls; ex=np.clip(d-lim,0,1)*skin*.6   # calm red spots
    s[...,2:3]-=ex*.55; s[...,1:2]+=ex*.45; s[...,0:1]+=ex*.25
    # background: dusk teal / navy, darkened, snow rolled down
    b=np.clip(L,0,1.2)**1.9; 
    tint=np.array([.60,.49,.30],'f')*(1-sm(L,.35,1.0))+np.array([.62,.55,.42],'f')*sm(L,.35,1.0)
    c=(x-L)*.55; warm=sm(x[...,2:3]-x[...,0:1],-.06,.10)
    b=b*tint+c*b*.9+warm*b*np.array([-.10,.02,.22],'f')
    o=b*(1-al)+s*al
    o=np.clip(o,0,None); o=o/(1+.10*o)*1.08
    o+=np.array([.016,.012,.006],'f')*(1-np.clip(o*6,0,1))  # faint cold black
    return np.clip(o,0,1).astype('f')
