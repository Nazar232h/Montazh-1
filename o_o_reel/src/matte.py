import sys,cv2,numpy as np,onnxruntime as ort,subprocess
n=int(sys.argv[1]); lag={1:3.471,2:3.947,3:1.474,4:6.653}[n]
# extract song-time 0..21.2 at 24fps, 1280x960; matte
so=ort.SessionOptions(); so.intra_op_num_threads=1
s=ort.InferenceSession('dl/rvm.onnx',so)
W,H=1280,960; N=504
p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(lag),'-i',f'c{n}.mp4','-vf','fps=24','-frames:v',str(N),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4; F=np.lib.format.open_memmap(f'clips/f{n}.npy','w+',np.uint8,(N,H,W,3)); A=np.lib.format.open_memmap(f'clips/a{n}.npy','w+',np.uint8,(N,H//2,W//2))
last=None
for i in range(N):
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: F[i]=F[i-1];A[i]=A[i-1];continue
    f=np.frombuffer(b,np.uint8).reshape(H,W,3); F[i]=f
    x=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
    o=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.5],np.float32)})
    A[i]=(o[1][0,0]*255).astype(np.uint8); r=o[2:]
sh=np.hstack([np.vstack([cv2.resize(F[i],(320,240)),cv2.cvtColor(cv2.resize(A[i],(320,240)),8)]) for i in (24,150,250,350,450,500)]); cv2.imwrite(f'look/m{n}.jpg',sh); print(n,'ok')
