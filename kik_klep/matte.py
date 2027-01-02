# usage: matte.py SRC OUTDIR W H T0 DUR FPS
import sys,subprocess as sp,numpy as np,onnxruntime as ort,cv2,os,time
src,out,W,H,t0,d,fps=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6],sys.argv[7]
os.makedirs(out,exist_ok=True)
o=ort.SessionOptions();o.intra_op_num_threads=int(os.environ.get("TH","1"))
s=ort.InferenceSession("models/rvm.onnx",o,providers=["CPUExecutionProvider"])
p=sp.Popen(["ffmpeg","-v","error","-ss",t0,"-t",d,"-i",src,"-vf",f"fps={fps},scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4; ds=np.array([512/W],np.float32); i=0; T=time.time()
while True:
  b=p.stdout.read(W*H*3)
  if len(b)<W*H*3: break
  f=np.frombuffer(b,np.uint8).reshape(H,W,3)
  x=(f.astype(np.float32)/255).transpose(2,0,1)[None]
  n=6 if i==0 else 1   # warm up the recurrent state on the first frame
  for _ in range(n): fg,a,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=ds))
  a=a[0,0]; fg=fg[0].transpose(1,2,0)
  rgba=np.dstack([(fg[...,::-1]*255).clip(0,255),a*255]).round().astype(np.uint8)
  cv2.imwrite(f"{out}/{i:04d}.webp",rgba,[cv2.IMWRITE_WEBP_QUALITY,95]); i+=1
print(out,i,"frames",round(time.time()-T,1),"s")
