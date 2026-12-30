import sys,numpy as np,onnxruntime as ort
from PIL import Image
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('u2h.onnx',o)
for f in list(range(885,1000,2))[int(sys.argv[1])::4]:
    c=Image.open(f'src/cof/{f:04d}.jpg').convert('RGB').crop((0,350,720,1070))
    a=np.asarray(c.resize((320,320),Image.LANCZOS)).astype(np.float32);a/=a.max();a=(a-[.485,.456,.406])/[.229,.224,.225]
    m=s.run(None,{s.get_inputs()[0].name:a.transpose(2,0,1)[None].astype(np.float32)})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    m=np.asarray(Image.fromarray((np.clip((m-.35)/.45,0,1)*255).astype('uint8')).resize((720,720),Image.BICUBIC))
    p=f'src/cut/cof{f:04d}.png';A=np.array(Image.open(p));A[345:,535:,3]=m[345:,535:];Image.fromarray(A).save(p,compress_level=1)
