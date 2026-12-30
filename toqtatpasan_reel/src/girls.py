import cv2,os,numpy as np,onnxruntime as ort
S=os.environ['SC'];s=ort.InferenceSession(S+'/models/rvm.onnx',providers=['CPUExecutionProvider'])
for i,n in enumerate('sea street window sunset hair snow metro white1 white3 white4'.split(),11):
    im=cv2.resize(cv2.imread(f'{S}/gen/{n}_1.png'),(1024,1024),interpolation=cv2.INTER_CUBIC);x=(im[:,:,::-1].transpose(2,0,1)[None]/255).astype(np.float32);r=[np.zeros((1,1,1,1),np.float32)]*4
    for _ in range(4):f,p,*r=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)})
    cv2.imwrite(f'{S}/ph/c{i}.jpg',im,[1,95]);cv2.imwrite(f'{S}/ph/a{i}.png',(p[0,0]*255).astype(np.uint8));print(i,n,round(float(p.mean()),2))
