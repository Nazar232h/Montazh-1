"""Toktar edit V3: 21.8 s, about one cut per second, every contact on a kick. Song = 0..10.15 s, then again from 3.327 s to its end
(the hook is the same sample 6.8228 s later, so the joint is inaudible).
usage: render3.py WORKDIR part nparts | render3.py WORKDIR sheet t0 t1 step out.jpg"""
import render2 as V
from render2 import *
LAG=6.8228; DUR=21.8; N=round(DUR*FPS)
P=lambda n:q(5.459+.26145*n+LAG)         # eighth grid, second pass
KT=dict(a1=1.545,a2=1.805,a3=2.990,a4=4.672,a5=5.455,a6=6.238,a7=7.281,a8=8.062,a9=8.846,a10=9.810,b0=10.405,b1=4.672+LAG,b2=5.455+LAG,b3=6.238+LAG,b4=7.281+LAG,b5=8.062+LAG,b6=8.846+LAG,b7=9.626+LAG,big=10.405+LAG,b9=11.455+LAG,b10=12.237+LAG,b11=13.019+LAG)
K={a:q(b) for a,b in KT.items()}
D=dict; END=q(20.45)
C=[
 shot('eye',0,q(1.1),4.92,5.76,[(4.9,.42,.47,.74),(5.8,.42,.47,.60)],D(bg=1,gain=1.5,bl=.03),fx='eye'),
 dict(k='kd',a=q(1.1),b=g8(-11),h=K['a1'],h2=K['a2'],tm=[(q(1.1),.12),(K['a1']-.1,.30),(K['a1'],.41),(K['a1']+.06,.42),(K['a2']-.08,.50),(K['a2'],.567),(K['a2']+.09,.59),(g8(-11),1.22)],
   cam=[(.1,.42,.47,.58),(.41,.44,.475,.44),(.6,.44,.485,.44),(1.22,.52,.53,.66)],gr=D(bg=.42,gain=1.75)),
 hit('over',g8(-11),g8(-8),K['a3'],27.52,27.97,28.33,[(27.5,.45,.35,.98),(27.97,.55,.34,.76),(28.4,.55,.36,.90)],D(bg=.4,gain=1.45),tout='whip',ang=-20,cx=.55),
 dict(k='title',a=g8(-8),b=g8(-2),h=None),
 hit('slip',g8(-2),g8(2),K['a5'],.86,1.263,1.74,[(.8,.5,.40,.95),(1.263,.52,.37,.62),(1.76,.52,.38,.86)],D(bg=.35,gain=1.6),tin='fish',trk=1,ang=-20),
 hit('cage',g8(2),g8(6),K['a6'],9.92,10.18,11.1,[(9.85,.5,.55,.82),(10.18,.52,.555,.62),(11.2,.55,.57,.84)],D(bg=.35,gain=2.4),soft=1),
 hit('n1b',g8(6),g8(9),K['a7'],16.26,16.50,17.0,[(16.2,.5,.40,.95),(16.5,.46,.40,.66),(17.1,.46,.46,.84)],D(bg=.5,gain=1.7),tout='pst'),
 hit('ko3',g8(9),g8(12),K['a8'],39.40,39.70,40.48,[(39.3,.42,.56,.80),(39.7,.45,.545,.60),(40.5,.58,.60,.88)],D(bg=.4,gain=1.5),tin='pst',soft=1),
 hit('corner',g8(12),g8(15),K['a9'],24.95,25.31,25.72,[(24.8,.5,.40,.95),(25.31,.47,.36,.64),(25.8,.5,.38,.88)],D(bg=.45,gain=1.5),tout='liquid'),
 shot('king',g8(15),K['b0'],59.05,59.95,[(59,.45,.34,.95),(60,.45,.31,.70)],D(bg=.35,gain=2.1),tin='liquid',fx='electric'),
 shot('wolfB',K['b0'],P(-4),63.85,64.6,[(63.8,.48,.57,.90),(64.7,.48,.55,.70)],D(bg=.35,gain=1.25,gam=1.35),fx='wolf'),
 hit('ko2',P(-4),P(-1),K['b1'],30.98,31.28,31.7,[(30.9,.46,.36,.95),(31.28,.42,.335,.68),(31.8,.44,.37,.90)],D(bg=.35,gain=1.7),tout='whip',ang=90),
 shot('flag',P(-1),P(2),.45,1.45,[(.2,.5,.52,1.0),(1.9,.5,.5,.80)],D(bg=.55,gain=1.5),tin='whip',ang=90),
 hit('yellow',P(2),P(6),K['b3'],36.33,36.6,37.55,[(36.2,.50,.50,.85),(36.6,.43,.47,.62),(37.6,.48,.54,.92)],D(bg=.35,gain=1.35),soft=1,trk=1),
 hit('over',P(6),P(9),K['b4'],28.42,28.70,28.96,[(28.4,.5,.36,.95),(28.7,.55,.36,.72),(29,.55,.38,.90)],D(bg=.4,gain=1.45),cx=.5),
 shot('maskm',P(9),P(12),11.65,12.3,[(11.6,.5,.5,.74),(12.4,.5,.5,.56)],D(bg=1,gain=1.8,bl=.02),fx='ring'),
 shot('smoke',P(12),K['b7'],79.2,80.6,[(77,.5,.45,.80),(81.5,.5,.42,.50)],D(bg=1,gain=1.6,bl=.06),fx='rays',tout='flash'),
 dict(k='win',a=K['b7'],b=P(22),h=None),
 shot('roar',P(22),K['b10'],40.55,41.6,[(40.4,.5,.33,1.0),(41.9,.5,.29,.66)],D(bg=.3,gain=1.5),tin='whip',ang=0,fx='raysub'),
 shot('belt',K['b10'],K['b11'],32.38,33.1,[(32,.56,.45,.74),(33.4,.58,.45,.56)],D(bg=.55,gain=1.8),fx='pos'),
 shot('photo',K['b11'],END,33.5,33.52,[(33.4,.5,.31,.40),(33.7,.5,.31,.40)],D(bg=1,gain=1.35),fx='final',tout='off',soft=1),
]
for x,y in zip(C,C[1:]): assert abs(x['b']-y['a'])<1e-6,(x['k'],x['b'],y['a'])
CONTACT=sorted({c[h] for c in C for h in('h','h2') if c.get(h)})
B.HITS[:]=CONTACT+[K['big']]
V.TB[:]=[(g8(-8),0),(g8(-6),1),(K['a4'],3)]; V.WB[:]=[(K['b7'],0),(K['big'],1),(P(20),2)]; V.STROBE=(1,)
def wolf(x,t):
    g,c,sat,ov,ca,tint=V.generic(x,t); u=t-x['a']; r=ring(-t*22,1.0+.08*math.exp(-u*10),.5,.46)
    return g*(1+.7*math.exp(-u*10))+.42*r*(1-ss(.10,.35,blur(np.clip(g,0,1),16))),c,sat,ov,ca,tint
def endcard(t):
    u=t-END; ov=Ov(); a=ss(.05,.3,u)*(1-ss(DUR-END-.32,DUR-END-.05,u)); g=np.zeros((H,W),f32); s=1+.05*u
    T=np.array([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]])
    ov.text(W/2,H*.5,scr('BY NAZAR',min(1,u/.38),9,t),92,'InterDisplay-SemiBold.otf',a=a,ls=.26)
    ov.line((W/2-150*ss(.15,.6,u),H*.565),(W/2+150*ss(.15,.6,u),H*.565),a=.55*a)
    ov.text(W/2,H*.60,'ЕРКЕБҰЛАН ТОҚТАР',24,'Inter-SemiBold.otf',a=.8*ss(.25,.5,u)*a,ls=.32)
    g=.24*ring(t*18,.98+.04*u,.5,.52)*a
    return finish2(g,t,None,0,cv2.warpAffine(ov.arr(),T,(W,H)))
def render(n):
    t=n/FPS
    if t>=END-1e-6: return endcard(t)
    x=[c for c in C if c['a']<=t+1e-6][-1]
    g,c,sat,ov,ca,tint=dict(title=V.title,win=V.winner,wolfB=wolf).get(x['k'],V.generic)(x,t)
    return finish2(np.asarray(g,f32),t,c,sat,ov.arr(),ca,tint)
if __name__=='__main__':
    if sys.argv[2]=='sheet':
        t0,t1,st=map(float,sys.argv[3:6]); im=[]
        for t in np.arange(t0,t1,st):
            n=int(round(t*FPS)); f=cv2.resize((render(n)*255).astype(np.uint8),(360,270),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{n/FPS:.2f}',(4,16),0,.5,(0,255,255),1); im.append(f)
        while len(im)%6: im.append(np.zeros_like(im[0]))
        cv2.imwrite(sys.argv[6],np.vstack([np.hstack(im[i:i+6]) for i in range(0,len(im),6)]))
    else:
        p,qn=int(sys.argv[2]),int(sys.argv[3]); os.makedirs(f'{WD}/out3',exist_ok=True)
        for n in range(N*p//qn,N*(p+1)//qn): cv2.imwrite(f'{WD}/out3/{n:05d}.jpg',(render(n)*255+.5).astype(np.uint8),[1,97])
