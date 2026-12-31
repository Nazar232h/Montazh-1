import cv2,numpy as np,onnxruntime as ort,glob
s=ort.InferenceSession('dl/rvm.onnx');o=[]
def rvm(f,ds):
    r=[np.zeros((1,1,1,1),np.float32)]*4;x=f[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
    for _ in range(5): q=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([ds],np.float32)});r=q[2:]
    return q[1][0,0]
# hand-placed grabcut polygons (fractions): sure-ish region per character
P={'pair_gwen':('pair',[(.33,.28),(.38,.22),(.53,.2),(.57,.24),(.62,.5),(.64,.62),(.75,.75),(.72,1),(.52,1),(.55,.77),(.47,.74),(.37,.62),(.35,.4)]),
'pair_miles':('pair',[(.52,.06),(.55,0),(.91,0),(.92,.2),(.86,.36),(1,.55),(1,1),(.7,1),(.7,.8),(.78,.66),(.72,.67),(.62,.6),(.59,.35),(.55,.2)]),
'mask_miles':('mask',[(.21,.3),(.27,.05),(.36,.02),(.45,.08),(.49,.25),(.44,.55),(.38,.72),(.55,.83),(.57,.93),(.48,1),(0,1),(0,.88),(.2,.82),(.25,.68)]),
'mask_gwen':('mask',[(.59,.88),(.62,.45),(.64,.18),(.75,.04),(.86,.08),(.91,.2),(.93,.9),(1,.93),(1,1),(.48,1),(.5,.95)]),
'hug':('hug',[(.15,0),(.2,0),(.29,.34),(.34,.2),(.4,.13),(.47,.24),(.47,.45),(.53,.42),(.5,.3),(.55,.2),(.62,.22),(.64,.5),(.66,.3),(.63,0),(.7,0),(.73,.4),(.81,1),(.3,1),(.27,.6),(.26,.4)])}
for n,(f,p) in P.items():
    im=cv2.imread(f'sv/{f}.jpg');h,w=im.shape[:2];pl=np.int32([[x*w,y*h] for x,y in p]);m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[pl],1)
    d=int(w*.028);k=cv2.getStructuringElement(2,(2*d+1,2*d+1));big=cv2.dilate(m,k);pad=cv2.copyMakeBorder(m,d,d,d,d,cv2.BORDER_REPLICATE);sm=cv2.erode(pad,k)[d:-d,d:-d]
    g=np.where(big==0,0,np.where(sm>0,1,np.where(m>0,3,2))).astype(np.uint8);cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    a=((g==1)|(g==3)).astype(np.uint8);c,l,st,_=cv2.connectedComponentsWithStats(a);a=(l==1+st[1:,4].argmax()).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9)));a=cv2.medianBlur(a*255,9);cv2.imwrite(f'sv/cut_{n}.png',np.dstack([im,a]));o.append((im,a/255.))
gif=sorted(glob.glob('sv/g*.png'))
for q in (0,len(gif)//2): im=cv2.imread(gif[q]);im=cv2.resize(im,None,fx=2,fy=2);o.append((im,rvm(im,.5)))
for f in ('pair','hug','mask'): im=cv2.imread(f'sv/{f}.jpg');im=cv2.resize(im,(960,int(im.shape[0]*960/im.shape[1])));o.append((im,rvm(im,.5)))
t=[]
for im,a in o:
    v=(im*a[...,None]+np.array([60,220,60])*(1-a[...,None])).astype(np.uint8);v=cv2.resize(v,(600,int(600*v.shape[0]/v.shape[1])));c=np.zeros((350,600,3),np.uint8);c[:v.shape[0]]=v[:350];t.append(c)
while len(t)%3:t.append(t[0]*0)
cv2.imwrite('look/cut2.jpg',np.vstack([np.hstack(t[q:q+3]) for q in range(0,len(t),3)]))
