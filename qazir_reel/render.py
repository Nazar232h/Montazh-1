"""Warm 9:16 kinetic-typography reel.
usage: render.py WORKDIR [still]   (WORKDIR: a.mp4 b.mp4 c.mov ref1.mp4 fonts/ m/rvm.onnx)"""
import sys, os, subprocess, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
WD = sys.argv[1]; STILL = len(sys.argv) > 2
W, H, FPS, END = 1080, 1920, 30, 26.7
WHITE=(255,250,240); PAPER=(252,251,249); RUST=(176,72,30); AMBER=(240,160,84); DARK=(66,30,18); TEAL=(74,110,102)
# ---------- shots: start, source, source-in, zoom0, zoom1, focus(x,y), layout
SHOTS=[(0,'c',.25,1,1.06,(.5,.4),'full'),(.77,'a',1.2,1,1.05,(.55,.45),'full'),(1.97,'b',3.6,1,1.06,(.4,.4),'panel'),
(2.97,'c',1.2,1.0,1.07,(.6,.4),'full'),(4.03,'a',3.7,1,1.06,(.5,.4),'panel'),(5.0,'c',6.5,1,1.05,(.5,.4),'full'),
(5.7,'b',5.0,1.08,1.14,(.4,.4),'panel'),(6.3,'a',10.6,1.12,1.16,(.5,.42),'full'),(6.77,'c',3.3,1,1.04,(.5,.4),'full'),
(7.13,'a',14.7,1,1.04,(.5,.4),'panel'),(7.85,'c',4.35,1,1.05,(.5,.4),'full'),(8.53,'b',16.0,1.05,1.1,(.4,.4),'full'),
(8.95,'a',9.1,1.12,1.06,(.5,.42),'panel'),(9.57,'b',11.4,1,1.06,(.4,.4),'full'),(10.5,'b',.1,1,1.05,(.5,.55),'panel'),
(12.13,'c',1.95,1,1.06,(.6,.4),'full'),(13.37,'b',6.4,1,1.06,(.4,.4),'panel'),
(15.0,'a',1.9,1.1,1.0,(.55,.45),'full'),(17.0,'b',17.0,1,1.07,(.4,.4),'full'),
(19.0,'a',4.9,1,1.06,(.5,.4),'panel'),(21.2,'b',12.5,1,1.08,(.4,.4),'full'),
(22.93,'a',11.4,1,1.07,(.5,.5),'panel'),(25.4,'c',5.9,1,1.04,(.5,.4),'full')]
# ---------- text: str, font, size, color, x, y(center), anchor, on, off, behind person
T=[("қалай","mi",64,WHITE,110,1445,'l',.0,.72,0),("қашан?","mb",176,WHITE,90,1550,'l',.08,.72,0),
("ҚАЗІР","cb",400,RUST,540,470,'c',1.2,1.97,1),
("дәл","ci",210,DARK,110,420,'l',1.97,2.9,0),("қазір","mb",210,RUST,330,1500,'l',2.25,2.9,0),
("қазір","mi",66,AMBER,110,1290,'l',2.97,3.95,0),("БАҚЫТТЫ","cb",185,WHITE,75,1400,'l',3.2,3.95,0),("БОЛ","cb",230,WHITE,500,1555,'l',3.5,3.95,0),
("қазір","mi",90,TEAL,110,250,'l',4.03,4.95,0),("ӨМІР","cb",300,DARK,100,410,'l',4.2,4.95,0),("СҮР","cb",300,RUST,470,1510,'l',4.5,4.95,0),
("қазір","mi",66,AMBER,540,1120,'c',5.0,5.67,0),("КҮЛ","cb",380,WHITE,540,1300,'c',5.15,5.67,0),
("Жыла","gv",380,RUST,540,370,'c',5.72,6.28,0),("ҚУАН","mb",230,AMBER,540,1290,'c',6.3,6.75,0),
("СҮЙ","cb",380,WHITE,540,1330,'c',6.77,7.12,0),("ҚҰШАҚТА","cb",250,DARK,540,1510,'c',7.13,7.83,0),
("қателес","mi",185,WHITE,540,1300,'c',7.85,8.5,0),("ҚҰЛА","mb",230,AMBER,480,1330,'c',8.53,8.93,0),
("қайта","ci",210,DARK,400,410,'c',8.95,9.53,0),("ТҰР","cb",380,RUST,640,1530,'c',9.15,9.53,0),
("Арманда","gv",250,WHITE,470,1290,'c',9.57,10.45,0),
("бірақ","ci",190,DARK,110,400,'l',10.52,12.1,0),("дәл","mi",110,TEAL,620,420,'l',11.05,12.1,0),("ҚАЗІР","cb",380,RUST,540,1530,'c',11.3,12.1,0),
("Бірге","gv",250,WHITE,110,1180,'l',12.2,13.33,0),("күліп","mb",150,AMBER,330,1350,'l',12.5,13.33,0),
("Бірге","gv",330,DARK,110,390,'l',13.4,14.93,0),("жыла","mb",200,RUST,430,1500,'l',13.85,14.93,0),
("Бірге","gv",250,WHITE,120,1180,'l',15.0,16.95,0),("тұрып","mb",150,AMBER,330,1350,'l',15.5,16.95,0),
("Бірге","gv",250,WHITE,80,1200,'l',17.05,18.9,0),("құла","mb",150,AMBER,320,1370,'l',17.6,18.9,0),
("Бірге","gv",330,DARK,110,390,'l',19.05,21.15,0),("ұшам","mb",200,RUST,390,1500,'l',19.6,21.15,0),
("бірге","ci",170,AMBER,110,1160,'l',21.25,22.88,0),("ҰШАМ","cb",330,WHITE,540,1350,'c',21.6,22.88,0),
("керегі","ci",170,DARK,110,410,'l',23.2,25.35,0),("БІР АДАМ","cb",255,RUST,540,1510,'c',23.75,25.35,0),
("бір","mi",120,AMBER,300,1110,'c',25.45,26.55,0),("Адам","gv",340,WHITE,540,1330,'c',25.55,26.55,0)]

def font(k,s):
    f,ax={'mb':('mont',[800]),'mi':('monti',[500]),'cb':('corm',[700]),'ci':('cormi',[600]),'gv':('gv',None)}[k]
    f=ImageFont.truetype(f'{WD}/fonts/{f}.ttf',s)
    if ax: f.set_variation_by_axes(ax)
    return f
_sp={}
def sprite(i):
    """glyph mask + soft shadow, padded"""
    if i in _sp: return _sp[i]
    s,k,z=T[i][:3]; f=font(k,z)
    while f.getbbox(s)[2]>1010: z-=6; f=font(k,z)
    b=f.getbbox(s); P=70
    im=Image.new('L',(b[2]-b[0]+2*P,b[3]-b[1]+2*P)); ImageDraw.Draw(im).text((P-b[0],P-b[1]),s,255,font=f)
    sh=np.asarray(im.filter(ImageFilter.GaussianBlur(20)),np.float32)/255
    _sp[i]=(np.asarray(im,np.float32)/255,np.clip(sh*.55,0,.5)); return _sp[i]
def paste(img,m,col,cx,cy):
    h,w=m.shape; x=int(round(cx-w/2)); y=int(round(cy-h/2))
    X0,Y0,X1,Y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if X1<=X0 or Y1<=Y0: return
    a=m[Y0-y:Y1-y,X0-x:X1-x,None]; r=img[Y0:Y1,X0:X1]; r[:]=r*(1-a)+np.array(col,np.float32)/255*a
def texts(img,t,behind,light):
    for i,(s,k,z,c,x,y,an,on,off,bh) in enumerate(T):
        if bool(bh)!=behind or not on-.02<=t<off: continue
        m,sh=sprite(i); p=min(1,(t-on+1/FPS)/.22); e=1-(1-p)**3; al=e*min(1,(off-t)/.1)
        sc=(1.12-.12*e)+.02*(t-on)
        if p<1:
            g=(1-e)*16+.1; m=cv2.GaussianBlur(m,(0,0),g)
        if abs(sc-1)>1e-3:
            sz=(int(m.shape[1]*sc),int(m.shape[0]*sc)); m=cv2.resize(m,sz); sh=cv2.resize(sh,sz)
        cx=x if an=='c' else x-70+_sp[i][0].shape[1]/2; cy=y+(1-e)*36
        if not (light or behind): paste(img,sh*al,(30,14,8),cx,cy+6)
        paste(img,m*al,c,cx,cy)

# ---------- grade: warm amber skin, cream highlights, teal blues, lifted exposure
PRE={'a':((1.02,1,.97),.86),'b':((1.03,1,1.0),.80),'c':((1.0,1,.98),.95)}
def lut(src,n=33):
    g=np.linspace(0,1,n,dtype=np.float32); r,gg,b=np.meshgrid(g,g,g,indexing='ij'); x=np.stack([r,gg,b],-1)
    wb,ga=PRE[src]; x=np.clip(x*np.array(wb,np.float32),0,1)**ga
    L=(x@np.array([.3,.59,.11],np.float32))[...,None]
    blue=np.clip((x[...,2]-x[...,0])*3,0,1)[...,None]           # blues -> muted teal
    x=x*(1-blue*.65)+(L*np.array([.97,.985,.96],np.float32))*blue*.65
    x=x*np.array([1.085,.985,.865],np.float32)
    w=np.clip((x[...,0]-x[...,2])*2.2,0,1)[...,None]; x=L+(x-L)*(1+.12*w)
    x=x+((1-L)**3)*np.array([.040,.016,.006],np.float32)          # brown shadows
    hi=np.clip((L-.6)/.4,0,1); x=x*(1-.45*hi)+L*np.array([1.04,.955,.86],np.float32)*.45*hi
    x=np.clip(x,0,1.1); x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2)/np.tanh(1.5),x)
    return np.clip(x+.045*np.sin(2*np.pi*(x-.5))*.6,0,1).astype(np.float32)
def write_cube(src):
    l=lut(src); p=f'{WD}/{src}.cube'
    with open(p,'w') as f:
        f.write('LUT_3D_SIZE 33\n'); np.savetxt(f,l.transpose(2,1,0,3).reshape(-1,3),'%.5f')
def shot(i):
    import onnxruntime as ort
    o=ort.SessionOptions(); o.intra_op_num_threads=1; net=ort.InferenceSession(f'{WD}/m/rvm.onnx',o,providers=['CPUExecutionProvider'])
    t0,s,si,z0,z1,(fx,fy),lay=SHOTS[i]; t1=SHOTS[i+1][0] if i+1<len(SHOTS) else END
    f0,f1=round(t0*FPS),round(t1*FPS); n=f1-f0; src=WD+'/'+{'a':'a.mp4','b':'b.mp4','c':'c.mov'}[s]
    dec=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(si),'-i',src,'-vf',
      f"fps=30,scale={W}:{H}:flags=lanczos,format=gbrp,lut3d={WD}/{s}.cube:interp=tetrahedral,unsharp=5:5:{.5 if s!='c' else .25},format=rgb24",
      '-frames:v',str(n),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    if not STILL:
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
         '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','1','-crf','12','-preset','veryfast',f'{WD}/out/s{i:02d}.mp4'],stdin=subprocess.PIPE)
    rec=[np.zeros((1,1,1,1),np.float32)]*4; yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    need=i!=14; last=None; pick={int(n*.8)}
    for k in range(n):
        b=dec.stdout.read(W*H*3)
        fr=np.frombuffer(b,np.uint8).reshape(H,W,3) if len(b)==W*H*3 else last
        if fr is None: raise SystemExit(f'shot {i}: no frames')
        last=fr; t=(f0+k)/FPS; u=k/max(1,n-1)
        z=z0+(z1-z0)*u+.07*np.exp(-k/2.2)*(k<12 and i>0)
        M=np.float32([[z,0,(1-z)*fx*W],[0,z,(1-z)*fy*H]])
        if need:
            sm=cv2.resize(fr,(360,640),interpolation=cv2.INTER_AREA)
            _,a,*rec=net.run(None,{'src':sm.transpose(2,0,1)[None].astype(np.float32)/255,**{f'r{j+1}i':rec[j] for j in range(4)},'downsample_ratio':np.array([.6],np.float32)})
            A=cv2.warpAffine(cv2.resize(a[0,0],(W,H),interpolation=cv2.INTER_CUBIC),M,(W,H),borderMode=cv2.BORDER_REPLICATE).clip(0,1)[...,None]
        if STILL and k not in pick: continue
        f=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
        if s=='b' and need: lu=f.mean(2,keepdims=True); f=f+A*np.clip((lu-.18)/.25,0,1)*f*(1-f)*.45                       # relight backlit subject
        if lay=='full':
            sub=f.copy(); texts(f,t,True,False); f=f*(1-A)+sub*A
            d=np.clip((yy-.72)/.28,0,1)**1.5*.45; f=f*(1-d)+np.array([.10,.045,.025],np.float32)*d
            texts(f,t,False,False)
        else:
            c=np.empty_like(f); c[:]=np.array(PAPER,np.float32)/255
            y0,bh=555,810; cy=.53 if i==14 else {'a':.47,'b':.36,'c':.36}[s]
            q=int(cy*H-bh/2); f=f**(.68 if i==14 else 1)
            op=1-(1-min(1,(k+2)/8))**3; hh=int(bh*op/2); m=bh//2
            c[y0+m-hh:y0+m+hh]=f[q+m-hh:q+m+hh]; f=c; texts(f,t,False,True)
        o8=(f.clip(0,1)*255+.5).astype(np.uint8)
        if STILL: cv2.imwrite(f'{WD}/out/st{i:02d}.jpg',cv2.resize(o8,(360,640),interpolation=cv2.INTER_AREA)[...,::-1])
        else: enc.stdin.write(o8.tobytes())
    dec.stdout.close(); dec.wait()
    if not STILL:
        enc.stdin.close(); assert enc.wait()==0
if __name__=='__main__':
    os.makedirs(f'{WD}/out',exist_ok=True)
    for s in 'abc': write_cube(s)
    only=os.environ.get('ONLY'); order=sorted(map(int,only.split(',')) if only else range(len(SHOTS)),key=lambda i:-((SHOTS[i+1][0] if i+1<len(SHOTS) else END)-SHOTS[i][0]))
    with Pool(4) as p: p.map(shot,order,chunksize=1)
    if STILL:
        ims=[cv2.imread(f'{WD}/out/st{i:02d}.jpg') for i in range(len(SHOTS))]; ims+=[ims[0]*0]*(24-len(ims))
        cv2.imwrite(f'{WD}/out/sheet.jpg',np.vstack([np.hstack(ims[r*8:r*8+8]) for r in range(3)]))
    else:
        open(f'{WD}/out/l.txt','w').writelines(f"file 's{i:02d}.mp4'\n" for i in range(len(SHOTS)))
        subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-i',f'{WD}/out/l.txt','-i',f'{WD}/ref1.mp4','-map','0:v','-map','1:a',
         '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-c:a','aac','-b:a','192k','-af','afade=t=out:st=26.2:d=0.45','-t',str(END),'-movflags','+faststart',f'{WD}/out/final.mp4'])
