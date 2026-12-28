import cv2,numpy as np,mediapipe as mp,json
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
S=V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=P.BaseOptions(model_asset_path='models/seg.tflite'),running_mode=V.RunningMode.VIDEO,output_confidence_masks=True))
F=V.FaceDetector.create_from_options(V.FaceDetectorOptions(base_options=P.BaseOptions(model_asset_path='models/face.tflite'),min_detection_confidence=.3))
c=cv2.VideoCapture('src/lip.mp4');i=0;faces=[];M=[]
while 1:
    ok,f=c.read()
    if not ok:break
    im=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
    r=S.segment_for_video(im,i*33); m=1-np.squeeze(r.confidence_masks[0].numpy_view())
    M.append((np.clip(cv2.resize(m,(360,640)),0,1)*255).astype(np.uint8))
    d=F.detect(im).detections
    faces.append(None if not d else [int(v) for v in (d[0].bounding_box.origin_x,d[0].bounding_box.origin_y,d[0].bounding_box.width,d[0].bounding_box.height)])
    i+=1
np.save('mask.npy',np.array(M));json.dump(faces,open('faces.json','w'));print(i,f.shape if f is not None else '',sum(x is None for x in faces))
for k in range(0,i,15): print(k,faces[k],end=' ')
