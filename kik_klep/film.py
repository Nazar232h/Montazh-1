"""python film.py video A B out.mp4 | python film.py stills out.jpg t1 t2 ..."""
import sys,subprocess as sp
from engine import *
BEAT0,BT=.26,.57693; END=19.63; TOTAL=20.1
def beat(t): u=((t-BEAT0)%BT)/BT; return math.exp(-u*6) if t>BEAT0 else 0
def bits(c,t,n,seed,dy=-60,col=1,spread=1):                 # drifting dust for depth
    r=np.random.default_rng(seed)
    for _ in range(n):
        x,y,z=r.uniform(-1000,1000),r.uniform(-700,700),r.uniform(-700,500); y=(y+dy*t*spread+800)%1600-800
        c.spr("dot",x,y,r.uniform(.25,.7),z=z,al=r.uniform(.2,.7))
def rows(c,text,col,t,al,sz=230,sp_=260,style="line",v=160,tilt=-8):  # running rows of repeated type
    f=fit(text,620)
    for k in range(-3,4):
        for j in range(-2,3): c.word(text,j*720+((v if k%2 else -v)*t)%720-200,k*sp_,620,col,-9,z=260,rot=(0,0,tilt),style=style,al=al)

# type palette (mixed inside every phrase): Oswald caps, Great Vibes / Bad Script / Lobster handwriting,
# Montserrat Alternates small text, Montserrat Black Italic with underline, Playfair Black Italic
SM=dict(name="MAMedium",sy=1.); SB=dict(name="MAExtraBold",sy=1.); IT=dict(name="MontI",wg=900,sy=1.); PL=dict(name="PlayI",wg=900,sy=1.05); BS=dict(name="BadScript",bold=3); LO=dict(name="Lobster",bold=0)
def bt(t): return beat(t-LEAD)
def s1(c,t):
    c.word("КИК",-480,-300,400,INK,.0,z=40,rot=(0,16,-5),anim="slam",dt=.02,d=.2,sy=1.25)
    c.word("[клэп]",465,-310,410,RED,.86,z=40,rot=(0,-14,5),anim="right",dt=.015,d=.24,**IT)
    c.obj("boombox",0,70,620,rot=(0,0,-3+2*math.sin(t*5)),pulse=.07*bt(t))
    c.word("БАСС",0,360,900,RED,1.17,z=-40,rot=(-5,0,-3),anim="front",dt=.03,d=.22,sy=.72,style="shadow")
    c.word("бәрі",-510,-30,230,INK,1.42,rot=(0,14,-6),anim="left",dt=.02,**SM)
    c.script("Дайын",490,-70,420,INK,1.66,rot=(0,-12,-4),d=.24,bold=3)
    c.obj("cassette",-470,330,330,t0=1.40,z=-60,rot=(0,0,-14+4*math.sin(t*3)))
    return CREAM
def s2(c,t):
    u=t-2.0; bits(c,t,40,3,dy=900)
    c.word("ҰШУҒА",0,-290,1330,CREAM,2.0,z=80,rot=(8,0,-4),anim="up",dt=.035,d=.3,sy=1.3,style="glow")
    c.obj("rocket",450,520-620*u-500*max(0,u-.35)**1.5,900,style="raw",z=-10,rot=(0,0,3))
    c.man("a3",22,-60,1.05,bottom=620,t0=2.0,enter="up",d=.2)
    for (x,z,s,d) in [(-560,-150,.9,.0),(560,-260,1.,.08),(-330,120,.5,.12),(370,150,.55,.03),(640,60,.6,.2)]:
        c.spr("plane",x+180*(u-d),760-2300*(u-d),s,z=z,rot=(0,0,-52),blur=6 if z<-200 else 0)
    return NAVY
def s3(c,t):
    rows(c,"АЙҚАЙ!",INK,t,.55,style="fill",v=900,sp_=250)
    c.obj("megaphone",40,-70,800,t0=2.66,rot=(0,0,-10+3*math.sin(t*60)),pulse=.25*(t-2.72))
    c.word("айқай!",0,350,1160,CREAM,2.72,z=-40,rot=(-6,0,-5),anim="slam",dt=.012,d=.14,style="shadow",**IT)
    return RED
def s4(c,t):
    c.word("БАСЫМЕН",110,-395,940,RED,3.46,z=90,rot=(0,-6,3),anim="drop",dt=.035,sy=1.1)
    c.script("Кел",-470,-190,400,INK,3.08,z=10,rot=(0,10,-8),d=.25,bold=3)
    c.word("әкетіп",500,-150,330,INK,3.88,rot=(0,-16,-5),anim="right",dt=.025,**SB)
    c.script("жатыр",505,-50,380,CREAM,4.28,z=-10,rot=(0,-16,-5),style="shadow",**LO)
    for x in (-500,500): c.obj("bust",x,310,440,t0=4.98,z=40,style="half",flip=x>0)
    c.man("a2",3,0,1.2,bottom=620,t0=3.06,enter="left",d=.2,fps=9)
    c.word("АҒАЙЫН",-60,290,820,CREAM,4.62,z=-30,rot=(0,0,-4),anim="left",dt=.025,style="shadow",sy=.72)
    c.script("ағайын",70,395,780,GOLD,5.0,z=-50,rot=(0,0,-6),d=.25,style="shadow",**LO)
    return YEL
def s5(c,t):
    bits(c,t,45,8)
    c.word("ӨТКІР",0,-330,1250,CREAM,5.42,z=100,rot=(0,0,-4),anim="slam",dt=.02,d=.2,sy=1.05,style="glow",cut=42)
    p=expo((t-5.60)/.16); q=smooth((t-5.80)/.16); c.obj("saber",-1700*(1-p),-330+395*q,1220,rot=(0,0,86+6*q+1.5*math.sin(t*3)*q),z=-20)
    c.word("сөздеріме",0,345,980,RED,5.94,z=-30,rot=(0,0,-3),anim="left",dt=.025,style="shadow",**PL)
    c.word("[өздерің де]",110,452,600,CREAM,6.50,z=-40,rot=(0,0,-3),anim="rise",dt=.025,style="shadow",**SB)
    return "#0B0A0B"
def s6(c,t):
    k=0 if t<7.76 else 1 if t<8.42 else 2
    bg,fg,hi=[(RED,CREAM,INK),(CREAM,INK,RED),(INK,RED,CREAM)][k]
    if k==0:
        c.word("ДА-",-490,-200,360,fg,7.18,z=20,rot=(0,20,-6),anim="slam",dt=.02,d=.16,sy=1.4)
        c.word("дайын",495,-220,400,hi,7.42,z=20,rot=(0,-14,5),anim="right",dt=.02,d=.22,**IT); c.line(495,-150,390,hi,7.56,z=20,rot=(0,-14,5))
    if k==1: c.word("БОЛ",0,-375,620,fg,7.76,z=40,anim="drop",dt=.03,d=.2,sy=.85)
    if k==2: rows(c,"ДАЙЫН",fg,t,.9,style="line",v=420)
    if k==0: c.man("d1",4,0,1.12,"mono",bottom=620,t0=7.14)
    elif k==1: c.obj("clock",0,60,640,rot=(0,0,5*math.sin(t*70)),pulse=.05*bt(t))
    else: tx=tvtex("d1",int(8+(t-8.42)*15)); c.plane(tx,(0,-40,0),(tx.shape[1]/2,tx.shape[0]/2),.88*(back((t-8.42)/.16)*.3+.7),(0,0,-2+2*math.sin(t*9)))
    if k==1: c.script("Дайын",0,385,1020,hi,7.92,z=-40,rot=(0,0,-6),d=.26,bold=5,style="shadow")
    if k==2: c.word("ДАЙЫН",0,372,1100,hi,8.42,z=-40,rot=(-5,0,4),anim="slam",dt=.015,d=.18,sy=.72,style="shadow")
    return bg
def s7(c,t):
    bits(c,t,25,11)
    c.script("Көрсетейін",0,-320,1120,CREAM,8.82,z=60,rot=(0,0,-3),d=.55,name="BadScript",bold=5,style="glow")
    sw=smooth((t-9.60)/.12); fx=-math.cos(sw*math.pi); tx,P=cut("camera"); c.plane(tx,(0,170,0),(tx.shape[1]/2,tx.shape[0]/2),(.72*(fx if abs(fx)>.05 else .05),.72*(1+.05*bt(t))),(0,0,-4*fx))
    pass
    c.word("БЫЛАЙ",-480,-50,400,GOLD,9.40,rot=(0,20,0),anim="right",dt=.02,d=.2,sy=1.3)
    c.script("былай",485,-50,420,GOLD,9.62,rot=(0,-14,0),d=.2,bold=3)
    a=back((t-9.44)/.2); b=back((t-9.68)/.2)
    if t>9.44: c.spr("arrow",-480-25*math.sin(t*22),150,(.85*a,.85*a),rot=(0,0,180))
    if t>9.68: c.spr("arrow",490+25*math.sin(t*22),150,(.85*b,.85*b))
    return NAVY
def s8(c,t):
    c.word("мәнді",-370,-400,420,INK,10.16,z=20,rot=(0,8,-4),anim="left",dt=.04,**SM)
    c.word("мәтінім",0,-235,1290,RED,10.72,z=110,rot=(0,0,-4),anim="rise",dt=.03,**PL)
    c.obj("books",-440,330,330,t0=10.35,z=20,rot=(0,0,-5+2*math.sin(t*3)),pulse=.03*bt(t))
    c.man("b1",15,90,.92,bottom=600,t0=9.98,enter="up",d=.2)
    c.spr("plane",900-(t-10)*420,380-(t-10)*60,1.,z=-380,rot=(0,0,12),blur=9)
    return CREAM
def s8b(c,t):
    c.word("ӨМІРІМНІҢ",0,-270,1290,GOLD,11.46,z=90,rot=(0,0,-3),anim="drop",dt=.045,sy=1.2)
    c.script("Білем",-340,-395,540,CREAM,11.16,z=30,rot=(0,6,-6),d=.28,bold=3,style="shadow")
    c.obj("watch",0,-170,690,t0=11.1,rot=(0,0,13*math.sin((t-11.2)*5.446)),pivot=.02)
    c.script("қадірін",0,318,980,CREAM,12.04,z=-40,rot=(-4,0,-5),d=.35,style="shadow",**LO)
    return DRED
def s9(c,t):
    bits(c,t,60,21,dy=-220); fire=smooth((t-13.84)/.15)
    for k,x in enumerate(range(-780,800,195)):
        h=fire*(1.05+.25*math.sin(t*19+k*2.1))
        if fire>.02: c.spr("flame",x,500-190*h,(1.05,h*1.6),z=150,rot=(0,0,6*math.sin(t*11+k)),al=.95)
    if t>13.27:
        u=t-13.27
        for k in range(7): c.spr("streak",-1100+3000*((u*1.3+k*.17)%1),-330+k*62,(1.3,1),z=100,al=.6*(1-fire*.6))
    if t<13.84: k=math.exp(-max(0,t-13.27)*9)*(t>13.27); c.obj("dart",505+16*k*math.sin(t*90),60,380,t0=12.62,z=20,rot=(0,0,6*math.sin(t*3)-8*k),pulse=.12*k); c.man("c2",4,0,1.04,"dark",bottom=590,t0=12.5)
    elif t<14.26:
        c.obj("lighter",-60,190,600,t0=13.82,rot=(0,0,-3)); f=1+.12*math.sin(t*37); c.spr("flame",128,-172,(.6,.78*f),rot=(0,0,5*math.sin(t*23)),z=-5)
    else: c.man("c2",18,0,1.04,"dark",bottom=590,t0=14.26)
    c.word("менің",-385,-420,330,CREAM,12.60,anim="rise",dt=.03,**SM)
    c.script("сөзімде",155,-400,640,CREAM,12.86,z=-10,rot=(0,0,-4),d=.32,bold=4,style="glow",name="BadScript")
    c.word("ОҚ",-520,-170,290,CREAM,13.27,rot=(0,16,-5),anim="left",dt=.02,d=.16,sy=1.3,style="glow")
    c.script("та бар",-515,40,330,CREAM,13.46,rot=(0,12,-8),d=.2,style="shadow",**LO)
    c.word("ОТ",520,-170,290,GOLD,13.86,rot=(0,-16,5),anim="right",dt=.02,d=.16,sy=1.3,style="shadow")
    c.script("та бар",520,40,330,CREAM,13.94,rot=(0,-12,4),d=.2,style="shadow",**LO)
    c.word("оттамадым",0,385,1180,CREAM,14.28,z=-30,rot=(-5,0,-3),anim="slam",dt=.02,d=.18,style="shadow",**IT); c.line(0,470,1130,RED,14.5,z=-30,rot=(-5,0,-3),th=14)
    return "#0C0808"
def s10(c,t):
    c.script("Кушаю",-420,-355,530,INK,14.90,z=20,rot=(0,8,-7),d=.28,bold=3)
    c.word("БЕШ",480,-290,400,RED,15.27,z=20,rot=(0,-14,5),anim="slam",dt=.03,d=.2,sy=1.45)
    c.word("[строго]",-490,-195,400,RED,15.45,rot=(0,12,-6),anim="slam",dt=.0,d=.16,**IT)
    u=back((t-14.86)/.3,1.2)
    sp=.04*bt(t)+.10*math.exp(-max(0,t-15.27)*7)*(t>15.27)
    c.spr("plate",0,262+800*(1-u)+6*math.sin(t*9),1.02*(1+sp),z=0,rot=(0,0,3*math.sin(t*4)))
    c.script("с қазымен",-465,-75,400,INK,15.70,z=-20,rot=(0,8,-7),d=.28,**LO)
    c.word("қолыммен",480,-60,400,INK,16.25,z=-20,rot=(0,-12,6),anim="right",dt=.012,d=.16,**SB); c.line(480,0,390,INK,16.36,z=-20,rot=(0,-12,6))
    return YEL
def s11(c,t):
    u=expo((t-16.6)/.25); c.spr("sun",0,-110,(1.6*u+.01,1.6*u+.01),z=260,rot=(0,0,t*14))
    c.obj("horse",490,40,430,t0=16.62,z=20,rot=(0,0,3*math.sin(t*6)),flip=False,pulse=.05*bt(t)); c.obj("eagle",-500,70,380,t0=16.68,z=20,rot=(0,0,-4),flip=True)
    c.man("a3",10,0,1.25,"color",bottom=640,t0=16.5,enter="up",d=.18)
    c.script("Мен",-445,-295,440,CREAM,16.58,rot=(0,10,-7),d=.16,bold=4,style="shadow")
    c.word("ҚАЗАҚПЫН",0,355,1190,GOLD,16.66,z=-40,rot=(-6,0,-3),anim="front",dt=.014,d=.18,sy=.95,style="shadow")
    return SKY
def s12(c,t):
    bits(c,t,40,31); u=clamp((t-17.24)/2.35)
    if t>18.5: rows(c,"АЛАМЫН",INK,t,.35*smooth((t-18.5)/.2),style="line",v=300)
    c.word("КЕРЕГІМДІ",0,-345,1340,CREAM,17.25,z=120,rot=(0,0,-4),anim="rise",dt=.035,sy=1.25)
    if t<17.74:
        g=expo((t-17.28)/.25); c.obj("chest",-90,190,600,t0=17.16,rot=(0,0,-2+1.5*math.sin(t*50)*(t>17.45)),pulse=.04*bt(t)); c.obj("gauntlet",900-610*g,-620+620*g,620,rot=(0,0,8*(1-g)),z=-30)
    else:
        u=clamp((t-17.74)/1.9); i=38+17*u**1.5; g=smooth((i-42.5)/4.5); c.man("a3",int(i),0,1.2+.38*g,"mono",bottom=620+30*g,fps=0)   # lunge hides the cropped hair
    c.script("Аламын",0,345,1180,CREAM,17.80,z=-40,rot=(-4,0,-5),d=.45,bold=6,style="shadow"); c.line(60,455,900,GOLD,18.42,z=-40,rot=(-4,0,-5),th=12,d=.3)
    return "#C22A0C"
# scene, start, exit transition vector (dx,dy,dz,droll), sway roll
SC=[(s1,0,(0,0,700,-14)),(s2,2.0,(0,0,800,0)),(s3,2.72,(0,0,0,0)),(s4,3.08,(1700,0,0,0)),(s5,5.40,(-1700,0,0,0)),(s6,7.16,(0,0,700,16)),
    (s7,8.82,(1700,0,0,0)),(s8,10.02,(-1700,0,0,0)),(s8b,11.18,(0,0,800,-12)),(s9,12.58,(0,0,700,0)),(s10,14.86,(1700,0,0,0)),(s11,16.60,(0,0,350,6)),(s12,17.20,(0,0,0,0))]
TR=.11
LEAD=.13   # picture runs ahead of the sound so text is complete when the word is sung
def camera(k,t):
    t0=SC[k][1]; t1=SC[k+1][1] if k+1<len(SC) else END; u=(t-t0)/(t1-t0)
    x=14*math.sin(t*1.7+k); y=8*math.sin(t*2.3+k); z=5+60*u+32*beat(t-LEAD); r=1.1*math.sin(t*1.3+k*2)   # slow push-in + beat punch
    hv=(t1-t)/TR; tv=(t-t0)/(TR+.04)
    if hv<1: q=(1-hv)**2.2; d=SC[k][2]; x+=d[0]*q*.8; z+=d[2]*q; r+=d[3]*q
    if k and tv<1:
        q=(1-tv)**3; d=SC[k-1][2]; x-=d[0]*q*.8; z-=d[2]*q*.45; r-=d[3]*q*.7
    if SC[k][0] is s7: r+=-9*back((t-9.40)/.25)*(t>9.40)+18*back((t-9.64)/.25)*(t>9.64)
    if SC[k][0] is s3 or (SC[k][0] is s9 and t>14.34): a=26*(1 if k==2 else math.exp(-(t-14.34)*5)); x+=a*math.sin(t*83); y+=a*math.cos(t*71)
    if k==len(SC)-1: z+=500*smooth((t-19.28)/.47)**2
    return x,y,z,r
def sub(t):
    k=max(i for i,s in enumerate(SC) if s[1]<=t+1e-6); c=Ctx(t,camera(k,t)); bg=SC[k][0](c,t); return draw(c,bg)
def frame(i):
    t=i/FPS
    if t>=END: return np.zeros((H,W,3),np.uint8)
    t+=LEAD
    k=max(j for j,s in enumerate(SC) if s[1]<=t+1e-6); t0=SC[k][1]; t1=SC[k+1][1] if k+1<len(SC) else 99
    n=12 if (t1-t<TR or (k and t-t0<TR+.05)) else 2; hi=min(t1-1e-3,t+.55/FPS)
    cv=sum(sub(t+(hi-t)*j/n) for j in range(n))/n
    return finish(cv,i,flash=max([.5*math.exp(-(t-t0)*22) if k in(2,8,11) else 0]+[.55*math.exp(-(t-f)*22) for f in(8.42,14.26,17.74) if t>=f]))
if __name__=="__main__":
    if sys.argv[1]=="stills":
        T=[float(x) for x in sys.argv[3:]]; f=[cv2.resize(frame(round(x*FPS)),(480,360),interpolation=cv2.INTER_AREA) for x in T]
        for im,x in zip(f,T): cv2.putText(im,f"{x:.2f}",(5,16),0,.5,(0,255,0),1)
        while len(f)%4: f.append(f[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(f[j:j+4]) for j in range(0,len(f),4)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","1","-crf","17","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",sys.argv[4]],stdin=sp.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait()
