
import json,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
T=json.load(open('track.json'));o={}
def f(a):
    k,n=a;v=T[k][n];i=cv2.imread(f'm/{k}_{n}.jpg',cv2.IMREAD_REDUCED_COLOR_2);x,y,w,h=[q/2 for q in v[:4]]
    c=i[int(max(0,y+h*.25)):int(y+h*.85),int(max(0,x+w*.2)):int(x+w*.8)]
    return k,n,float(np.percentile(c.max(2),60)/255) if c.size else .4
for k in T:o[k]={}
for k,n,l in ThreadPoolExecutor(2).map(f,[(k,n) for k in T for n in T[k]]):o[k][n]=l
json.dump(o,open('lum.json','w'));print({k:(round(min(v.values()),2),round(max(v.values()),2)) for k,v in o.items() if v})
