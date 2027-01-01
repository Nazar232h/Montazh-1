import onnxruntime as ort,numpy as np,cv2,sys,glob
so=ort.SessionOptions(); so.intra_op_num_threads=int(sys.argv[1]); k=sys.argv[2]
s=ort.InferenceSession(f"m/{k}.onnx",so); n=s.get_inputs()[0]
def run(im):
    h,w=im.shape[:2]
    if k=="isnet": W=H=1024; x=(cv2.resize(im,(W,H))[:,:,::-1]/255.-.5)
    else:
        r=512/min(h,w); W,H=[int(round(v*r/32))*32 for v in(w,h)]; x=(cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.-.5)/.5
    y=np.squeeze(s.run(None,{n.name:x.astype(np.float32).transpose(2,0,1)[None]})[0])
    if k=="isnet": y=(y-y.min())/(y.max()-y.min())
    return (cv2.resize(y,(w,h)).clip(0,1)*255).astype(np.uint8)
for a in sys.argv[3:]:
    i,o=a.split("=") ; cv2.imwrite(o,run(cv2.imread(i)))
