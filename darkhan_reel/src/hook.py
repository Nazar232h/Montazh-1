import sys; sys.argv=[sys.argv[0],*sys.argv[1:]]; sys.path.insert(0,"w")
from film import *
ND=72; RED=(255,74,58)
FL=[(1.60,s_cake,7.62),(1.76,s_stage,12.0),(1.92,s_mind,16.9),(2.08,s_boom,13.66)]
def shot(c,T,bo):
    def bg(c):
        k=eo(.48,.66,T); 
        if T>=.48:
            z=760*(1.25-.25*k)
            for s,x in(("3",265),("7",815)): txt(c,s,x,760+ (z-760)*.3,z,"X",(255,246,214),k,(1-k)*30)
            line(c,[(30,640),(420,500),(700,470),(1060,350)],RED,26,7,bo,1,prog=ss(1.12,1.36,T))
            line(c,[(40,380),(400,470),(720,560),(1050,690)],RED,26,7,bo+1,1,prog=ss(1.28,1.5,T))
    def fr(c):
        y=1230
        txt(c,"Darkhan Juzz думал,",540,y+3,74,"L",(0,0,0),.6,12); txt(c,"Darkhan Juzz думал,",540,y,74,"L")       # видно с первого кадра
        word(c,T,.16,"что умрёт",540,y+142,186,"B",col=(255,255,255)); word(c,T,.48,"в 37",540,y+250,112,"B",col=YEL)
    p=(1-eo(0,.22,T))*.10+(1-eo(.48,.68,T))*.05*(T>=.48)
    live(c,T,"C",1+T*30,1.52+.055*T+p,.345,bg,fr)
def frame(i):
    T=i/FPS; s=skia.Surface(W,H); c=s.getCanvas(); bo=i//3
    f=next((q for q in FL[::-1] if T>=q[0]),None)
    if f and T<2.24:
        u=T-f[0]; c.save();c.translate(540,960);z=1.045-.25*u;c.scale(z,z);c.translate(-540,-960);f[1](c,f[2]+u,bo);c.restore()
    elif T>=2.24: c.clear(skia.Color(0,0,0))
    else: shot(c,T,bo)
    a=s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32); g=np.random.RandomState(i%9).randn(H//2,W//2).astype(np.float32)
    return (a+cv2.resize(g,(W,H))[...,None]*3.2).clip(0,255).astype(np.uint8)
if sys.argv[1]=="still":
    L=[cv2.resize(frame(int(k)),(360,640),interpolation=cv2.INTER_AREA) for k in sys.argv[2:]]; cv2.imwrite("out/hook.jpg",np.vstack([np.hstack(L[:6]),np.hstack(L[6:12])])[:,:,::-1])
else:
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p out/hook.mp4".split(),stdin=subprocess.PIPE)
    for i in range(ND): p.stdin.write(frame(i).tobytes())
    p.stdin.close();p.wait()
