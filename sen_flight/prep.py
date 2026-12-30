"""Персонажи из кадров: ч/б с алым (w) и огненный (e) варианты. prep.py <папка cut> <0..3>"""
import cv2,numpy as np,sys,os
C=sys.argv[1]+'/';O=os.path.dirname(os.path.abspath(__file__))+'/sprites/'
def clean(i,cut=(),box=None):
    a=np.clip((i[...,3].astype(np.float32)/255-.45)/.4,0,1)
    for p in cut:cv2.fillPoly(a,[np.int32(p)],0)
    if box:m=np.zeros_like(a);m[box[1]:box[3],box[0]:box[2]]=1;a=a*m
    n,l,s,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));a=a*cv2.dilate((l==1+np.argmax(s[1:,4])).astype(np.uint8),np.ones((5,5)))
    return np.dstack([i[...,:3].astype(np.float32),a])
def dome(i,k,spike=0):
    """дорисовать обрезанную кадром макушку: отражаем волосы вверх под купол"""
    a=i[...,3];y=int(np.where(a.max(1)>.9)[0][0])+5;xs=np.where(a[y]>.8)[0];x0,x1=xs[0],xs[-1];h=int((x1-x0)*k);i=i[y:]
    p=np.zeros((h,)+i.shape[1:],np.float32);yy,xx=np.mgrid[0:h,0:i.shape[1]].astype(np.float32);u=(xx-(x0+x1)/2)/((x1-x0)/2);v=(h-yy)/h
    e=np.sqrt(np.clip(1-np.abs(u)**2,0,1));f=cv2.flip(i[1:h+1],0)
    if spike:e=e*(1-spike*np.abs((u*7+.3*v)%2-1))
    else:                                              # пряди сходятся к макушке
        t=np.sqrt(np.clip(1-v*v,.02,1));sx=(x0+x1)/2+u/t*(x1-x0)/2;f=cv2.remap(cv2.blur(i[2:9],(3,7))[3:4],sx.astype(np.float32),np.zeros_like(sx,np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=np.clip((e-v)*h/2+.5,0,1)*(np.abs(u)<1);p[...,:3]=f[...,:3]*np.clip((e-v)*h/7,.12,1)[...,None]*(1-.25*v[...,None]);p[...,3]=m
    return np.vstack([p,i])
def crop(i,h=70):
    a=i[...,3];ys,xs=np.where(a>.1);i=i[ys.min():ys.max()+1,xs.min():xs.max()+1].copy();n=len(i);i[...,3]*=np.clip((n-np.arange(n))/h,0,1)[:,None];return i
def ink(i,g=.8,boy=True):
    c=i[...,:3]/255;a=i[...,3];hsv=cv2.cvtColor(c.astype(np.float32),cv2.COLOR_BGR2HSV);H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    red=np.clip((S-.62)/.12,0,1)*np.clip((V-.22)/.1,0,1)*(((H<13)|(H>345)))*boy;red=cv2.GaussianBlur(cv2.morphologyEx(red.astype(np.float32),cv2.MORPH_OPEN,np.ones((5,5))),(0,0),1)[...,None]
    y=c@np.float32([.13,.5,.37]);lo,hi=np.percentile(y[a>.6],[1,97]);y=np.clip((y-lo)/(hi-lo),0,1)**g;y=np.clip(y+.7*(y-cv2.GaussianBlur(y,(0,0),2)),0,1)
    Y,X=np.mgrid[0:len(y),0:y.shape[1]].astype(np.float32);f=cv2.GaussianBlur(y,(0,0),16)*40;l=.5+.5*np.sin((X*.52+Y*.85+f)*2*np.pi/7);d=1-y;k=np.clip((d*1.15-l)*3+.2,0,1)*np.clip((d-.28)*4,0,1);y=y*(1-.42*k)
    b=np.dstack([y*.97,y*.985,y]);r=np.float32([.10,.0,.70])*(.35+1.0*V[...,None]);return np.dstack([(b*(1-red)+np.clip(r,0,1)*red)*255,a*255])
def fire(i):
    c=i[...,:3]/255;a=i[...,3];y=(c@np.float32([.13,.5,.37]))[...,None];lo,hi=np.percentile(y[a>.6],[1,98]);q=np.clip((y-lo)/(hi-lo),0,1)**.85
    c=.45*np.clip((c-lo)/(hi-lo),0,1)+.55*q;c=c*np.float32([.34,.60,1.04])+np.float32([.02,.03,.09])*(1-q);g=cv2.GaussianBlur(a,(0,0),16);M=np.float32([[1,0,-14],[0,1,-10]]);g=cv2.warpAffine(g,M,a.shape[::-1]);rim=np.clip(1-g*1.15,0,1)[...,None]*a[...,None]
    c=c+rim*np.float32([.10,.42,.95])*.9*(.35+.65*q);return np.dstack([c.clip(0,1)*255,a*255])
def save(n,i,s,m):
    i=crop(i)
    for k,f in(('w',lambda q:ink(q,.8,n[:2] in('sh','bl'))),('e',fire)):
        if k in m:o=cv2.resize(f(i),None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);cv2.imwrite(f'{O}{n}_{k}.webp',o.clip(0,255).astype(np.uint8),[64,93])
L=lambda k:cv2.imread(C+k+'.png',-1);j=int(sys.argv[2])
if j==0:
    save('shock',clean(L('shock_03')),1.55,'w')
    save('close',dome(clean(L('close_07'),[[(1075,0),(1600,0),(1600,1080),(1420,1080),(1330,760),(1250,560),(1130,400),(1085,300)]]),.27),1,'we')
    save('sitboy',clean(L('couple_13'),box=(0,0,800,1080)),1.25,'e');save('sitgirl',clean(L('couple_13'),box=(830,0,1330,1080)),1.35,'we')
if j==1:
    for k in range(6,14):
        i=dome(clean(L(f'smile_{k:02d}')),.30);save(f'smile{k-6}',i,1,'we')
if j>1:
    F=list(range(6,28,3))
    for k in F[j-2::2]:save(f'blank{F.index(k)}',dome(clean(L(f'blank_{k:02d}'),[[(0,0),(530,0),(500,120),(470,300),(410,330),(0,330)]]),.13,.28),1,'we')
