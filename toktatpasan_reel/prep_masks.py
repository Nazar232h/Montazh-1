import sys,os,cv2,numpy as np
from scipy.ndimage import median_filter,gaussian_filter1d
d=os.environ.get('WORK','work')+'/m/'; n=sys.argv[1]; c=cv2.VideoCapture(d+f'a{n}.avi'); A=[]
while True:
    ok,f=c.read()
    if not ok: break
    A.append(f[...,0])
A=np.array(A); np.save(d+f'a{n}.npy',A); hs=[]
for a in A:
    m=a>128; r=np.where(m.sum(1)>25)[0]
    if len(r)==0: hs.append(hs[-1] if hs else (640,400)); continue
    y=r[0]; xs=np.where(m[y:y+170])[1]; hs.append((np.median(xs)*4/3,(y+130)*4/3))
h=np.array(hs,float); h=gaussian_filter1d(median_filter(h,(21,1)),14,axis=0); np.save(d+f'h{n}.npy',h); print(n,A.shape,h[::90].round().tolist())
