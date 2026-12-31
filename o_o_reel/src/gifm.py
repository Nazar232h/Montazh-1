import cv2,numpy as np,onnxruntime as ort,glob
s=ort.InferenceSession('dl/rvm.onnx');r=[np.zeros((1,1,1,1),np.float32)]*4;o=[]
fs=sorted(glob.glob('sv/g*.png'))
for f in [fs[0]]*4+fs:
    im=cv2.resize(cv2.imread(f),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);x=im[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
    q=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.5],np.float32)});r=q[2:];o.append(np.dstack([im,(np.clip((q[1][0,0]-.3)/.5,0,1)*255).astype(np.uint8)]))
np.save('sv/gif.npy',np.array(o[4:]))
im=cv2.imread('sv/pair.jpg');im=cv2.resize(im,(1004,565));x=im[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255;r=[np.zeros((1,1,1,1),np.float32)]*4
for _ in range(5): q=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.5],np.float32)});r=q[2:]
cv2.imwrite('sv/cut_pair.png',np.dstack([im,(q[1][0,0]*255).astype(np.uint8)]))
p=cv2.imread('sv/pola.jpg');M=cv2.getPerspectiveTransform(np.float32([[131,66],[606,128],[583,628],[91,576]]),np.float32([[0,0],[500,0],[500,520],[0,520]]));cv2.imwrite('sv/polaflat.png',cv2.warpPerspective(p,M,(500,520)))
