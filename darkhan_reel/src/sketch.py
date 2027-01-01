# фото -> карандашный рисунок (3 варианта для "живой" линии)
import cv2,numpy as np
from scipy.ndimage import gaussian_filter as G
INK=np.array([78,72,80.])
def streak(h,w,ang,L,seed):
    r=np.random.RandomState(seed); d=int(np.hypot(h,w))+40
    n=r.rand(d,d).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.9)
    k=np.ones((1,L),np.float32)/L; n=cv2.filter2D(n,-1,k)
    M=cv2.getRotationMatrix2D((d/2,d/2),ang,1); n=cv2.warpAffine(n,M,(d,d),borderMode=cv2.BORDER_REFLECT)
    y,x=(d-h)//2,(d-w)//2; n=n[y:y+h,x:x+w]; return np.clip((n-n.mean())/n.std()*.29+.5,0,1)
def sk(im,mask,seed,full=False,gain=1.):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    g=cv2.createCLAHE(2.2,(6,6)).apply(g).astype(np.float32)/255
    h,w=g.shape; g=cv2.bilateralFilter(g,9,.12,7)
    t=np.clip((1-g-.22)*1.25*gain,0,1)
    s1=streak(h,w,38,46,seed); s2=streak(h,w,62,34,seed+9)
    a=np.clip((t-s1*.95)*5+.15,0,1)*np.clip(t*1.5,0,1)
    a=np.maximum(a,np.clip((t-.45-s2*.6)*5,0,1)*.9)
    d=G(g,1.3)-G(g,2.9)*1.0; e=np.clip(-d*26-.18,0,1); 
    a=np.maximum(a*.86,e)
    m=mask.astype(np.float32)/255
    if not full:
        o=np.abs(cv2.Sobel(G(m,1.5),cv2.CV_32F,1,0))+np.abs(cv2.Sobel(G(m,1.5),cv2.CV_32F,0,1))
        a=np.maximum(a,np.clip(o*1.3-.1,0,1)*.8)
    # RGBA premul: бумага внутри, штрих сверху
    P=np.array([251,249,251.]); rgb=P*(1-a[...,None])+INK*a[...,None]
    return np.dstack([rgb*m[...,None],m*255]).clip(0,255).astype(np.uint8)
def big(m):
    b=(m>90).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b)
    k=1+np.argmax(s[1:,4]); return (m*cv2.dilate((l==k).astype(np.uint8),np.ones((5,5)))).astype(np.uint8)
if __name__=="__main__":
    T={"stage":1000,"mag":1000,"beanie":1150,"cap":1000,"yurt":1000,"bar":1150}
    for n,W in T.items():
        im=cv2.imread(f"p/{n}.jpg"); m=cv2.imread(f"p/{n}.m.png",0)
        if n=="stage": m=np.maximum(m,cv2.imread("p/stage.i.png",0))
        if n=="mag": im=im[:535*1]; m=m[:535]; 
        if n=="beanie": im=im[16:1262,:815]; m=m[16:1262,:815]; W=int(W*.815)
        m=big(m); f=W/im.shape[1]
        sz=(W,int(im.shape[0]*f)); im=cv2.resize(im,sz,interpolation=cv2.INTER_CUBIC); m=cv2.resize(m,sz)
        full=n in("yurt","bar")
        if n!="mag": pass
        for v in range(3):
            np.save(f"c/{n}{v}.npy",sk(im,np.full_like(m,255) if full else m,v*31+5,full, .8 if n in("cap","bar") else 1))
    im=cv2.imread("p/paint.jpg"); q=np.float32([[180,398],[588,390],[638,912],[210,968]])
    H=cv2.getPerspectiveTransform(q,np.float32([[0,0],[640,0],[640,850],[0,850]])); im=cv2.warpPerspective(im,H,(640,850),flags=cv2.INTER_CUBIC)
    np.save("c/paint0.npy",np.dstack([im[:,:,::-1],np.full(im.shape[:2],255,np.uint8)]))
    L=[cv2.resize(np.load(f"c/{n}0.npy"),(400,560)) for n in [*T,"paint"]]
    o=np.hstack(L).astype(float); o=o[...,:3]+(1-o[...,3:]/255)*np.array([190,200,255]); cv2.imwrite("out/s.jpg",o[...,::-1])
