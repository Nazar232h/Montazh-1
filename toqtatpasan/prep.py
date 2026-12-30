"""prep.py клип2.mp4 папка_кадров папка_масок modnet.onnx часть/всего [номера] — убирает вшитые синие субтитры и строит маску человека"""
import sys,os,subprocess,numpy as np,cv2,onnxruntime as ort
cv2.setNumThreads(1);p,oc,ok,mo,pt=sys.argv[1:6];i0,q=map(int,pt.split('/'));o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession(mo,o,providers=['CPUExecutionProvider']);nm=s.get_inputs()[0].name
sel=set(map(int,sys.argv[6].split(','))) if len(sys.argv)>6 else None
d=subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);n=-1
while True:
    b=d.stdout.read(1008*720*3)
    if len(b)<1008*720*3:break
    n+=1
    if (sel is None and n%q!=i0) or (sel is not None and n not in sel):continue
    im=np.frombuffer(b,np.uint8).reshape(720,1008,3).copy();y0,y1,x0,x1=325,392,380,628;r=im[y0:y1,x0:x1].astype(int);B,G,R=r[...,0],r[...,1],r[...,2]
    m=((B>125)&(B-R>62)&(B-G>32)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    if m.sum()>150:
        m=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));M=np.zeros((720,1008),np.uint8);M[y0:y1,x0:x1]=m*255;c=cv2.inpaint(im,M,5,cv2.INPAINT_TELEA);g=np.random.default_rng(n).normal(0,2.2,(720,1008,1));a=cv2.GaussianBlur(M,(0,0),1.5)[...,None]/255.;im=(im*(1-a)+(c+g)*a).clip(0,255).astype(np.uint8)
    cv2.imwrite(f'{oc}/{n:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,95])
    x=cv2.resize(im,(704,512),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/127.5-1;a=s.run(None,{nm:x.transpose(2,0,1)[None]})[0][0,0];cv2.imwrite(f'{ok}/{n:04d}.png',(cv2.resize(a,(1008,720))*255).clip(0,255).astype(np.uint8))
