"""python3 matte.py <модель modnet.onnx> <папка кадров> <выход> <номера a-b шаг> [шаг/остаток] — маски людей"""
import sys,os,cv2,numpy as np,onnxruntime as ort
m,D,O,a,st=sys.argv[1:6];os.makedirs(O,exist_ok=True);o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession(m,o,providers=['CPUExecutionProvider']);n=S.get_inputs()[0].name
s,e=map(int,a.split('-'));F=list(range(s,e,int(st)))
if len(sys.argv)>6:k,r=map(int,sys.argv[6].split('/'));F=F[r::k]
for f in F:
    im=cv2.imread(f'{D}/{f:05d}.jpg')[:,:,::-1].astype(np.float32)/255;x=cv2.resize(im,(896,512),interpolation=cv2.INTER_AREA);x=np.clip(x,0,1)**.55
    y=S.run(None,{n:((x-.5)/.5).transpose(2,0,1)[None].astype(np.float32)})[0][0,0];cv2.imwrite(f'{O}/{f:05d}.png',(y*255).astype(np.uint8))
