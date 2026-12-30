import sys,cv2,numpy as np,onnxruntime as ort,subprocess,os,time
i0=int(sys.argv[1]);o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession(sys.argv[3],o,providers=['CPUExecutionProvider']);inp=s.get_inputs()[0];os.makedirs('mk',exist_ok=True)
if i0==0:print(inp.name,inp.shape,flush=True)
p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[2],'-frames:v','772','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);t=time.time()
S=1024 if isinstance(inp.shape[2],int) else 768
P_='';T=lambda *a,**k:(a[6],a[7],a[8] if len(a)>8 else 0);CREAM=PINK=WHITE=0;exec(open(os.path.dirname(os.path.abspath(__file__))+'/layout.py').read());Q=[n for n in range(772) if any(b and a-.1<=n/30<c for a,c,b in TX) and not os.path.exists(f'mk/{n:04d}.png')];print(len(Q),flush=True);Q=set(Q[i0::4])
for n in range(772):
    b=p.stdout.read(1600*1080*3)
    if n not in Q:continue
    im=np.frombuffer(b,np.uint8).reshape(1080,1600,3);h=int(S*1080/1600)//32*32 if S==768 else int(S*1080/1600);x=np.zeros((S,S,3),np.float32) if S==1024 else None;r=cv2.resize(im,(S,h),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
    if S==1024:y0=(S-h)//2;x[y0:y0+h]=r
    else:x=r;y0=0
    m=s.run(None,{inp.name:x.transpose(2,0,1)[None]})[0][0,0][y0:y0+h];cv2.imwrite(f'mk/{n:04d}.png',(cv2.resize(m,(800,540))*255).clip(0,255).astype(np.uint8))
    if n<12:print(n,round(time.time()-t,1),flush=True)
