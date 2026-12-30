import cv2,glob,json,numpy as np,os
from concurrent.futures import ProcessPoolExecutor
def f(k):
    d=cv2.FaceDetectorYN.create('models/yunet.onnx','',(640,480),.5);r={}
    for p in sorted(glob.glob(f'm/{k}_????.jpg')):
        a=cv2.imread(p)
        if a is None:continue
        g=(255*(cv2.resize(a,(640,480))/255.)**.6).astype(np.uint8);_,z=d.detect(g)
        if z is not None:
            q=z[z[:,-1].argmax()];r[p[4:8]]=[float(v)*2 for v in q[:14]]+[float(q[14])]
    return k,r,len(glob.glob(f'm/{k}_????.jpg'))
if __name__=='__main__':
    cv2.setNumThreads(1);o={}
    with ProcessPoolExecutor(2) as e:
        for k,r,n in e.map(f,range(1,6)):o[k]=r;print(k,len(r),n)
    json.dump(o,open('track.json','w'))
