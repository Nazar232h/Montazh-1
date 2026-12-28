# python prep.py video.mp4  (run in a work dir holding dl/rvm.onnx [RobustVideoMatting] and dl/yunet.onnx [OpenCV Zoo])
import sys,cv2,numpy as np,onnxruntime as ort,json,os,time
os.makedirs('fr',exist_ok=True); os.makedirs('al',exist_ok=True)
v=sys.argv[1]
c=cv2.VideoCapture(v)
s=ort.InferenceSession('dl/rvm.onnx',providers=['CPUExecutionProvider'])
d=cv2.FaceDetectorYN.create('dl/yunet.onnx','',(360,640),0.5)
r=[np.zeros((1,1,1,1),np.float32)]*4; F=[];n=0;t=time.time()
def warm(f):
  global r
  x=(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).astype(np.float32)/255).transpose(2,0,1)[None]
  o=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.4],np.float32)})
  r=o[2:]; return o[1][0,0]
while 1:
  ok,f=c.read()
  if not ok: break
  if n==0:
    for _ in range(6): warm(f)
  a=warm(f)
  A=cv2.resize((a*255).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_CUBIC)
  G=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
  cv2.imwrite(f'fr/{n:05d}.jpg',G,[1,96])
  cv2.imwrite(f'al/{n:05d}.png',np.dstack([np.zeros((1920,1080,3),np.uint8),A]),[cv2.IMWRITE_PNG_COMPRESSION,3])
  _,q=d.detect(cv2.resize(f,(360,640)))
  ys=np.where((A>128).sum(1)>25)[0]; top=int(ys[0]) if len(ys) else -1
  F.append(None if q is None else [round(float(z)*3,1) for z in q[np.argmax(q[:,14])][:8]]+[round(float(q[np.argmax(q[:,14])][14]),3),top]); n+=1
json.dump(F,open('face.json','w')); print(n,sum(x is None for x in F),time.time()-t)
