import sys,numpy as np,onnxruntime as o,subprocess as sp,time
n=sys.argv[1]; W,H=1280,960
so=o.SessionOptions(); so.intra_op_num_threads=2
s=o.InferenceSession('models/rvm.onnx',so,providers=['CPUExecutionProvider'])
r=sp.Popen(['ffmpeg','-v','error','-i',f'src/{n}.mp4','-vf','fps=30000/1001','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30000/1001','-i','-','-c:v','ffv1',f'src/{n}_pha.mkv'],stdin=sp.PIPE)
rec=[np.zeros((1,1,1,1),np.float32)]*4; ds=np.array([0.375],np.float32); i=0;t=time.time()
while True:
    b=r.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    x=(np.frombuffer(b,np.uint8).reshape(1,H,W,3).transpose(0,3,1,2)/255).astype(np.float32)
    f,p,*rec=s.run(None,{'src':x,**{f'r{k+1}i':rec[k] for k in range(4)},'downsample_ratio':ds})
    w.stdin.write((p[0,0]*255).clip(0,255).astype(np.uint8).tobytes()); i+=1
    if i%100==0: print(n,i,round(time.time()-t),flush=True)
w.stdin.close(); w.wait(); print(n,'done',i,flush=True)
