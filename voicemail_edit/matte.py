import sys,cv2,numpy as np,onnxruntime as o
from shots import *
so=o.SessionOptions(); so.intra_op_num_threads=1
s=o.InferenceSession('m/rvm.onnx',so)
for i in map(int,sys.argv[1:]):
    fa,fb,c,t0=rng(i); cap=cv2.VideoCapture(f'src/{c}.mp4'); w=min(8,t0); cap.set(1,t0-w)
    r=[np.zeros((1,1,1,1),'f')]*4; A=np.lib.format.open_memmap(f'matte/{i}.npy','w+','u1',(fb-fa,1280,720))
    for k in range(-w,fb-fa):
        ok,f=cap.read(); assert ok,(i,k)
        x=f[:,:,::-1].transpose(2,0,1)[None].astype('f')/255
        _,a,*r=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.35],'f')})
        if k>=0: A[k]=(a[0,0]*255).astype('u1')
    A.flush(); print('shot',i,fb-fa,flush=True)
