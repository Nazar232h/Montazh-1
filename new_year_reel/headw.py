import cv2,json,numpy as np
from concurrent.futures import ThreadPoolExecutor
import edit as E
def f(a):
    k,n=a;m=cv2.imread(f'm/{k}_{n:04d}a.png',0);e,mo,bw,no,ev=E.face(k,n);u=e-mo;fh=np.hypot(*u);u/=fh;r=np.array([-u[1],u[0]]);r=r if r@ev>0 else -r;fw=max(bw,fh*1.75);o=[]
    for s in(-1,1):
        q=[]
        for hgt in(.25,.4,.55):
            c=e+u*fh*hgt;d=0
            for d in np.arange(.15,1.15,.02):
                p=c+s*r*d*fw;x,y=int(p[0]),int(p[1])
                if not(0<=x<1280 and 0<=y<960) or m[y,x]<128:break
            q.append(d)
        o.append(float(np.median(q)))
    return k,n,o
if __name__=='__main__':
    import glob
    L=[(int(p[2]),int(p[4:8])) for p in glob.glob('m/*a.png')];o={}
    for k,n,v in ThreadPoolExecutor(3).map(f,L):o.setdefault(k,{})[n]=v
    out={}
    for k,d in o.items():
        for n in d:
            w=np.array([d[i] for i in range(n-9,n+10) if i in d]);v=np.median(w,0);out[f'{k}_{n}']=[float(x) for x in v]
    # second pass: smooth the medians
    json.dump({q:list(np.mean([out[f"{q.split('_')[0]}_{i}"] for i in range(int(q.split('_')[1])-4,int(q.split('_')[1])+5) if f"{q.split('_')[0]}_{i}" in out],0)) for q in out},open('headw.json','w'))
    a=np.array(list(out.values()));print(np.percentile(a.sum(1),[2,25,50,75,98]).round(2))
