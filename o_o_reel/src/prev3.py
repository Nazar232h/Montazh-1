import sys;from v3 import *;import time
from multiprocessing import Pool
T=[float(x) for x in sys.argv[2:]]
def g(t):
    z=time.time();c=render(int(t*24)).astype(np.float32);a=c[...,3:]/255;o=c[...,:3]*a+np.float32([232,248,240])*(1-a);return cv2.resize(o,(640,480),interpolation=cv2.INTER_AREA),time.time()-z
if __name__=='__main__':
    with Pool(4) as p:r=p.map(g,T,1)
    print([round(x[1],2) for x in r]);r=[x[0] for x in r]
    while len(r)%3:r.append(r[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[q:q+3]) for q in range(0,len(r),3)]))
