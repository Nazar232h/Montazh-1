import sys,cv2,numpy as np,onnxruntime as ort,time
# n, path-prefix : store 24fps-free, every source frame
import glob
n,pref,t0,t1=int(sys.argv[1]),sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
o=ort.SessionOptions(); o.intra_op_num_threads=1
s=ort.InferenceSession('models/rvm.onnx',o)
c=cv2.VideoCapture(glob.glob('/root/.claude/uploads/*/'+pref+'*')[0])
r=[np.zeros((1,1,1,1),np.float32)]*4; out=[]; i=0; T=time.time(); fps=c.get(5)
while True:
    ok,f=c.read()
    if not ok or i/fps>t1: break
    if i/fps>=t0:
        x=cv2.cvtColor(cv2.resize(f,(960,720),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).transpose(2,0,1)[None].astype(np.float32)/255
        _,p,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)))
        out.append((p[0,0]*255).astype(np.uint8))
    else: out.append(np.zeros((720,960),np.uint8))
    i+=1
v=cv2.VideoWriter(f'm/a{n}.avi',cv2.VideoWriter_fourcc(*'FFV1'),30,(960,720),False)
for a in out: v.write(a)
v.release(); print(n,len(out),time.time()-T)
