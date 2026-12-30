import sys,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=2
s=ort.InferenceSession('isnet.onnx',o,providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name;print(s.get_inputs()[0].shape)
R=dict(shock=range(14,33,2),hit=range(56,107,2),blank=range(158,216,2),prof=range(226,262,3),close=range(320,334,1),smile=range(372,386,1),pink=range(455,469,1),eyes=range(479,487,1),shoot=range(500,516,1),couple=range(537,551,1),back=range(40,50,2))
J=[(k,i,f) for k,r in R.items() for i,f in enumerate(r)][int(sys.argv[1])::2]
for k,i,f in J:
    im=cv2.imread(f'hi/{f:04d}.jpg');h,w=im.shape[:2]
    S=1024;q=S/max(h,w);nh,nw=int(h*q),int(w*q);x=np.zeros((S,S,3),np.float32);a,b=(S-nh)//2,(S-nw)//2
    x[a:a+nh,b:b+nw]=cv2.resize(im,(nw,nh),interpolation=cv2.INTER_AREA)[...,::-1]/255.
    m=s.run(None,{nm:x.transpose(2,0,1)[None]})[0][0,0][a:a+nh,b:b+nw]
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
    bar=im.max(2).mean(1)<9;m[bar]=0
    cv2.imwrite(f'cut/{k}_{i:02d}.png',np.dstack([im,(m*255).astype(np.uint8)]))
