"""White-background dish photo -> transparent cut-out."""
import cv2,numpy as np,sys
im=cv2.imread(sys.argv[1]); h,w=im.shape[:2]; k=w/1179
im[:,:int(20*k)]=255; im[:,int(1160*k):]=255
m=np.zeros((h+2,w+2),np.uint8)
for p in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]: cv2.floodFill(im.copy(),m,p,0,(9,)*3,(9,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE)
a=255-m[1:-1,1:-1]; e=lambda n:cv2.getStructuringElement(2,(n,n)); a=cv2.morphologyEx(cv2.morphologyEx(a,cv2.MORPH_OPEN,e(7)),cv2.MORPH_CLOSE,e(25))
n,l,s,_=cv2.connectedComponentsWithStats(a); a=(l==1+s[1:,4].argmax()).astype(np.uint8)*255
a=cv2.GaussianBlur(cv2.erode(a,e(5)),(0,0),1.3); ys,xs=np.nonzero(a>10); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
cv2.imwrite(sys.argv[2],np.dstack([im,a])[y0:y1,x0:x1]); print(im.shape,(x0,y0,x1,y1))
