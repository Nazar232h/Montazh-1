"""Extract source frame ranges, person masks and pose keypoints. usage: prep.py WORKDIR [part nparts]"""
import sys,os,glob,subprocess,json
import numpy as np,cv2
W=sys.argv[1]
R={ # key: (video, start, dur)
 'wolfA':('ig3',57.0,1.7),'stance':('ig1',2.5,.7),'over':('ig4',27.3,1.7),'king':('ig2',59.0,1.2),
 'ko2':('ig4',30.8,1.1),'wolfB':('ig3',63.6,1.9),'back':('ig2',64.0,.7),'slip':('ig1',.8,1.0),
 'cage':('ig4',9.7,2.1),'ko3':('ig4',39.1,1.5),'corner':('ig1',24.7,2.0),'win':('ig4',45.8,2.2),
 'yellow':('ig4',35.8,1.9),'wolfC':('ig3',77.6,1.1),'raise':('ig1',27.7,.8),'arms':('ig1',30.5,.9),
 # v2
 'eye':('n6',4.88,.96),'wrapg':('n6',2.6,.62),'hood':('n6',13.2,.74),'stare':('n6',24.88,1.3),'sil':('n6',20.6,1.2),
 'hook6':('n6',26.6,.6),'side6':('n6',27.24,.5),'face6':('n6',30.84,.24),'pads':('n6',19.0,.4),'belt':('n6',32.04,1.36),'photo':('n6',33.48,.2),
 'flag':('n5',.2,1.7),'smoke':('n3',77.5,4.0),'hall':('n3',30.0,1.0),'maskm':('n2',11.6,.8),'kd':('n1',0.0,1.3),'n1b':('n1',16.2,1.2),'roar':('n4',40.4,1.5)}
if __name__=='__main__':
    if len(sys.argv)<3:
        for k,(v,s,d) in R.items():
            if os.path.exists(f'{W}/fr/{k}/0001.jpg'): continue
            o=f'{W}/fr/{k}'; os.makedirs(o,exist_ok=True)
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s),'-t',str(d),'-i',f'{W}/dl/{v}.mp4','-fps_mode','passthrough','-q:v','2',f'{o}/%04d.jpg'],check=True)
        sys.exit()
    p,n=int(sys.argv[2]),int(sys.argv[3])
    import torch
    from ultralytics import YOLO
    seg=YOLO(f'{W}/models/yolo11m-seg.pt'); pose=YOLO(f'{W}/models/yolo11m-pose.pt')
    torch.set_num_threads(1); torch.set_num_threads=lambda n:None   # ultralytics resets this
    fs=sorted(f for f in glob.glob(f'{W}/fr/*/????.jpg') if R[f.split('/')[-2]][0] in('ig4','n3','n5','n6') or int(f[-8:-4])%2)[p::n]
    NOM={'maskm','eye','wrapg','hood','sil','pads','photo','smoke','hall','side6'}
    fs=[f for f in fs if f.split('/')[-2] not in NOM]
    for f in fs:
        o=f[:-4]+'_m.png'
        if os.path.exists(o): continue
        im=cv2.imread(f); h,w=im.shape[:2]; m=np.zeros((h,w),np.float32)
        r=seg(im,classes=[0],conf=.3,imgsz=736,retina_masks=True,verbose=False)[0]
        if r.masks is not None:
            ms=r.masks.data.numpy(); a=ms.reshape(len(ms),-1).sum(1)
            for x,ar in zip(ms,a):
                if ar>.3*a.max(): m=np.maximum(m,x)
        cv2.imwrite(o,(m*255).astype(np.uint8))
        r=pose(im,conf=.4,imgsz=640,verbose=False)[0]; ks=[]
        if len(r.boxes):
            b=r.boxes.xywh.numpy(); ar=b[:,2]*b[:,3]
            ks=[r.keypoints.data[i].numpy().round(1).tolist() for i in range(len(b)) if ar[i]>.3*ar.max()]
        json.dump(ks,open(f[:-4]+'.json','w'))
