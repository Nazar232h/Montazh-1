import cv2,numpy as np,onnxruntime as ort,subprocess
o=ort.SessionOptions();o.intra_op_num_threads=2
s=ort.InferenceSession("models/rvm.onnx",o,providers=["CPUExecutionProvider"])
c=cv2.VideoCapture("src.mp4");r=[np.zeros((1,1,1,1),np.float32)]*4
p=subprocess.Popen("ffmpeg -v error -y -f rawvideo -pix_fmt gray -s 1280x960 -r 30000/1001 -i - -c:v libx264 -crf 8 -preset veryfast -threads 1 work/matte.mp4".split(),stdin=subprocess.PIPE)
n=0
while 1:
    ok,f=c.read()
    if not ok:break
    g=np.clip((f.astype(np.float32)/255)**.6,0,1)  # lift shadows for the net
    x=g[:,:,::-1].transpose(2,0,1)[None].copy()
    fg,a,*r=s.run(None,{"src":x,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([.35],np.float32)})
    p.stdin.write((a[0,0]*255).astype(np.uint8).tobytes());n+=1
    if n%100==0:print(n,flush=True)
p.stdin.close();p.wait();print("done",n)
