import sys,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=2;s=ort.InferenceSession('isg.onnx',o,providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name
f=lambda t:int(t*25)+1
R=dict(ear=range(f(9.9),f(12.3),2),sit=range(f(6.9),f(9.4),3),front=range(f(43.2),f(44.6),2),prof=range(f(21.2),f(22.7),3))
J=[(k,i,n) for k,r in R.items() for i,n in enumerate(r)][int(sys.argv[1])::2]
for k,i,n in J:
    im=cv2.imread(f'hi4/{n:04d}.jpg');h,w=im.shape[:2];b=np.clip((im/255.)**.62,0,1)  # осветляем тени, иначе тёмные волосы сливаются с фоном
    x=cv2.resize(b,(1024,1024))[...,::-1]-.5;m=s.run(None,{nm:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    cv2.imwrite(f'cut4/{k}_{i:02d}.png',np.dstack([im,(cv2.resize(m,(w,h))*255).astype(np.uint8)]))
