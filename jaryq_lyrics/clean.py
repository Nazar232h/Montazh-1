"""Remove the burnt-in captions from the reference clip: clean.py in.mp4 out.mkv"""
import subprocess, sys
import cv2, numpy as np
src, dst = sys.argv[1:3]
W, H, FPS = 960, 720, 30
raw = subprocess.run(['ffmpeg','-v','error','-i',src,'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,check=True).stdout
fr = np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).copy()
Y0,Y1,X0,X1 = 340,385,320,640
# (active from, active to, fully visible from, to) for each old caption
LINES = [(0.2,3.75,1.0,2.9),(3.75,7.85,4.7,6.7),(7.85,11.85,9.0,11.0),(11.85,99,13.0,14.8)]
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
for a,b,h0,h1 in LINES:
    acc = np.mean([cv2.morphologyEx(cv2.cvtColor(f[Y0:Y1,X0:X1],cv2.COLOR_BGR2GRAY),cv2.MORPH_TOPHAT,k).astype(float)
                   for f in fr[int(h0*FPS):int(h1*FPS)]],axis=0)
    m = cv2.dilate((acc>14).astype(np.uint8)*255,np.ones((5,5),np.uint8))
    for i in range(int(a*FPS),min(len(fr),int(b*FPS))):
        fr[i,Y0:Y1,X0:X1] = cv2.inpaint(fr[i,Y0:Y1,X0:X1],m,3,cv2.INPAINT_TELEA)
p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','10',dst],stdin=subprocess.PIPE)
p.stdin.write(fr.tobytes()); p.stdin.close(); sys.exit(p.wait())
