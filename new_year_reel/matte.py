import cv2,onnxruntime as o,numpy as np,sys
J=[(1,4.0,6.0),(1,9.3,12.4),(2,0,1.7),(2,4.6,8.0),(2,10,12),(2,12.6,17.2),(3,8.1,11.7),(3,11.4,15.4),(4,1.9,5.1),(4,5.9,9.7),(4,9.4,13.4),(5,2.9,4.9),(5,6.9,8.9),(5,12.2,15.8),(5,15.5,19.5)]
G={0:[0,4,13],1:[1,5,8,12],2:[2,3,9,11],3:[6,7,10,14]}
so=o.SessionOptions();so.intra_op_num_threads=1;so.add_session_config_entry("session.intra_op.allow_spinning","0")
s=o.InferenceSession('models/rvm.onnx',so)
for j in G[int(sys.argv[1])]:
    k,a,b=J[j];c=cv2.VideoCapture(f'c{k}.mp4');fps=30000/1001
    i0=max(0,int(a*fps)-8);n=0
    while n<i0:c.grab();n+=1
    r=[np.zeros((1,1,1,1),np.float32)]*4
    while n<=b*fps:
        ok,f=c.read()
        if not ok:break
        if k==2:f=cv2.rotate(f,cv2.ROTATE_180)
        x=((f[:,:,::-1]/255.)**.6).transpose(2,0,1)[None].astype(np.float32)
        z=s.run(['pha','r1o','r2o','r3o','r4o'],dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)));r=z[1:]
        if n>=int(a*fps):
            cv2.imwrite(f'm/{k}_{n:04d}.jpg',f,[1,96]);cv2.imwrite(f'm/{k}_{n:04d}a.png',(z[0][0,0]*255).astype(np.uint8))
        n+=1
    print('done',j,flush=True)
