import cv2,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
d=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="models/face.task"),running_mode=vision.RunningMode.VIDEO))
c=cv2.VideoCapture("src.mp4");L=[];i=0
while 1:
    ok,f=c.read()
    if not ok:break
    g=(255*(f/255.)**.6).astype(np.uint8)[:,:,::-1].copy()
    r=d.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=g),int(i*1001/30));i+=1
    L.append([[p.x*1280,p.y*960] for p in r.face_landmarks[0]] if r.face_landmarks else np.full((478,2),np.nan))
a=np.array(L,np.float32);np.save("work/face.npy",a);print(a.shape,"missing",np.isnan(a[:,0,0]).sum())
