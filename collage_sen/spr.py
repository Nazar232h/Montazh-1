import cv2,numpy as np,json,soundfile as sf
D='/home/user/Montazh-1/collage_sen/'
def load(k):return cv2.imread(f'cut/{k}.png',-1)
def clean(i,cut=[],keep=1,box=None):
    a=i[...,3].astype(np.float32)/255;a=np.clip((a-.45)/.4,0,1)
    for p in cut:cv2.fillPoly(a,[np.int32(p)],0)
    if box:
        m=np.zeros_like(a);x0,y0,x1,y1=box;m[y0:y1,x0:x1]=1;a*=m
    n,l,s,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));o=np.argsort(-s[1:,4])[:keep]+1
    m=cv2.dilate(np.isin(l,o).astype(np.uint8),np.ones((5,5)));a*=m
    i=i.copy();i[...,3]=(a*255).astype(np.uint8);ys,xs=np.where(a>.1);return i[ys.min():ys.max()+1,xs.min():xs.max()+1]
def lift(i,g=1.12,b=6):
    c=i[...,:3].astype(np.float32);h=cv2.cvtColor(c/255,cv2.COLOR_BGR2HSV);h[...,1]=np.clip(h[...,1]*1.1,0,1);h[...,2]=np.clip(h[...,2]*g+b/255,0,1)
    i=i.copy();i[...,:3]=(cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255).clip(0,255);return i
S={}
S['shock']=lift(clean(load('shock_03')),1.35)
S['hit']=lift(clean(load('hit_13')),1.35);S['fall']=lift(clean(load('hit_21'),[[(1255,0),(1450,0),(1450,300),(1318,300),(1306,200),(1285,110)]]),1.3)
cut=[[(0,0),(530,0),(500,120),(470,300),(410,330),(0,330)]]
for k in('10','16','22'):S['blank'+k]=lift(clean(load('blank_'+k),cut),1.2)
for k in('08','10','13'):S['smile'+k]=clean(load('smile_'+k))
S['pink']=clean(load('pink_08'),[[(0,0),(260,0),(180,330),(0,460)]]);S['shoot']=clean(load('shoot_15'))
S['boy']=lift(clean(load('couple_13'),box=(0,0,800,1080)),1.2);S['girl']=lift(clean(load('couple_13'),box=(830,0,1330,1080)),1.15)
b=load('hit_09');g=b[...,:3].astype(int);  # мяч: круг подбираем по цвету
o=((g[...,2]>g[...,0]*1.9)&(g[...,2]>60)&(np.arange(1080)[:,None]<700)).astype(np.uint8);o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((41,41)));cs,_=cv2.findContours(o,0,1);(x,y),r=cv2.minEnclosingCircle(max(cs,key=cv2.contourArea));print('ball',x,y,r)
m=np.zeros((1080,1600),np.uint8);cv2.circle(m,(int(x),int(y)),int(r)-3,255,-1,cv2.LINE_AA);b[...,3]=m;S['ball']=lift(b[int(y-r):int(y+r),int(x-r):int(x+r)],1.3)
S['photo']=np.dstack([cv2.imread('hi/0329.jpg')[60:1010,30:1130],np.full((950,1100),255,np.uint8)])
for k,i in S.items():print(k,i.shape);cv2.imwrite(D+f'sprites/{k}.png',i)
T=[]
for i in S.values():
    q=260/max(i.shape[:2]);t=cv2.resize(i,None,fx=q,fy=q,interpolation=cv2.INTER_AREA).astype(float);c=np.zeros((260,260,3))+(90,220,90);h,w=t.shape[:2];c[:h,:w]=t[...,:3]*t[...,3:]/255+c[:h,:w]*(1-t[...,3:]/255);T.append(c)
while len(T)%8:T.append(T[0]*0)
cv2.imwrite('sp.jpg',np.vstack([np.hstack(T[r:r+8]) for r in range(0,len(T),8)]))
x,sr=sf.read('drums.wav');x=x.mean(1);n=sr//30;e=np.array([np.sqrt((x[i*n:i*n+n]**2).mean()) for i in range(len(x)//n)]);d=np.maximum(np.diff(e,prepend=0),0);d/=np.percentile(d,98);p=np.zeros(len(d));v=0
for i,q in enumerate(d.clip(0,1)):v=max(v*.80,q if q>.45 else 0);p[i]=v
json.dump([round(float(q),3) for q in p],open(D+'pulse.json','w'))
