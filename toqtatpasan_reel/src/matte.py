import sys,cv2,numpy as np,onnxruntime as ort,subprocess,json
S,i=sys.argv[1],sys.argv[2]
cv2.setNumThreads(1)
o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1
s=ort.InferenceSession(S+'/models/rvm.onnx',o,providers=['CPUExecutionProvider'])
W,H=960,720
rd=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',f'{S}/src/v{i}.mp4','-vf',f'fps=30,scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30','-i','-','-threads','1','-c:v','libx264','-preset','veryfast','-crf','8','-g','30','-pix_fmt','yuv420p',f'{S}/mat/m{i}.mp4'],stdin=subprocess.PIPE)
try: fd=cv2.FaceDetectorYN.create(S+'/models/yunet.onnx','',(480,360),0.5)
except Exception as e: fd=None;print(e)
r=[np.zeros((1,1,1,1),np.float32)]*4;ds=np.array([0.4],np.float32);F=[];n=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3)
    x=im.transpose(2,0,1)[None].astype(np.float32)/255
    f,p,*r=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':ds})
    wr.stdin.write((p[0,0]*255).astype(np.uint8).tobytes())
    q=None
    if fd is not None:
        k=fd.detect(cv2.resize(im[:,:,::-1],(480,360),interpolation=cv2.INTER_AREA))[1]
        if k is not None: q=[round(float(v)*1280/480,1) for v in max(k,key=lambda z:z[2]*z[3])[:14]]
    F.append(q);n+=1
    if n%60==0:print(i,n,flush=True)
wr.stdin.close();wr.wait();json.dump(F,open(f'{S}/mat/f{i}.json','w'));print('done',i,n,sum(a is None for a in F))
