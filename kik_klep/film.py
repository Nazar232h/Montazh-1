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
def s1(c,t):
    c.word("КИК",-480,-300,400,INK,.0,z=40,rot=(0,16,-5),anim="slam",dt=.02,d=.2,sy=1.25)
    c.word("[клэп]",465,-310,410,RED,.86,z=40,rot=(0,-14,5),anim="right",dt=.015,d=.24,**IT)
    c.man("a1",6,0,1.2,bottom=620,fps=9)
    c.word("БАСС",0,360,900,RED,1.17,z=-40,rot=(-5,0,-3),anim="front",dt=.03,d=.22,sy=.72,style="shadow")
    c.word("бәрі",-510,-30,230,INK,1.42,rot=(0,14,-6),anim="left",dt=.02,**SM)
    c.script("Дайын",490,-70,420,INK,1.66,rot=(0,-12,-4),d=.24,bold=3)
    c.spr("plane",-900+t*120,470-t*60,1.,z=-350,rot=(0,0,-8),blur=9)
    return CREAM
def s2(c,t):
    u=t-2.0; bits(c,t,40,3,dy=900)
    c.word("ҰШУҒА",0,-290,1330,CREAM,2.0,z=80,rot=(8,0,-4),anim="up",dt=.035,d=.3,sy=1.3,style="glow")
    c.man("a3",22,0,1.05,bottom=620,t0=2.0,enter="up",d=.34)
    for (x,z,s,d) in [(-560,-150,.9,.0),(560,-260,1.,.08),(-330,120,.5,.12),(370,150,.55,.03),(640,60,.6,.2)]:
        c.spr("plane",x+180*(u-d),760-2300*(u-d),s,z=z,rot=(0,0,-52),blur=6 if z<-200 else 0)
    return NAVY
def s3(c,t):
    rows(c,"АЙҚАЙ!",INK,t,.55,style="fill",v=900,sp_=250)
    c.man("c2",18,0,1.62+.4*(t-2.72),"mono",bottom=740,t0=2.72)
    c.word("айқай!",0,350,1160,CREAM,2.72,z=-40,rot=(-6,0,-5),anim="slam",dt=.012,d=.14,style="shadow",**IT)
    return RED
def s4(c,t):
    c.word("БАСЫМЕН",110,-395,940,RED,3.46,z=90,rot=(0,-6,3),anim="drop",dt=.035,sy=1.1)
    c.script("Кел",-470,-190,400,INK,3.08,z=10,rot=(0,10,-8),d=.25,bold=3)
    c.word("әкетіп",500,-150,330,INK,3.88,rot=(0,-16,-5),anim="right",dt=.025,**SB)
    c.script("жатыр",505,-50,380,CREAM,4.28,z=-10,rot=(0,-16,-5),style="shadow",**LO)
    if t>=5.0:
        for x,sg in ((-500,"left"),(500,"right")): c.man("a2",16,x,.68,"half",z=40,bottom=610,t0=5.0,enter=sg,d=.25)
    c.man("a2",3,0,1.2,bottom=620,t0=3.08,enter="left",d=.3,fps=9)
    c.word("АҒАЙЫН",-60,290,820,CREAM,4.62,z=-30,rot=(0,0,-4),anim="left",dt=.025,style="shadow",sy=.72)
    c.script("ағайын",70,395,780,GOLD,5.0,z=-50,rot=(0,0,-6),d=.25,style="shadow",**LO)
    return YEL
def s5(c,t):
    bits(c,t,45,8)
    c.word("ӨТКІР",0,-330,1250,CREAM,5.42,z=100,rot=(0,0,-4),anim="slam",dt=.02,d=.2,sy=1.05,style="glow",cut=42)
    c.man("b1",28,0,1.02,"dark",bottom=575,t0=5.42,fps=14)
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
    c.man("d1",4+9*k,0,[1.12,1.05,1.22][k],["mono","mono","color"][k],bottom=[620,610,620][k],t0=[7.16,7.76,8.42][k])
    if k==1: c.script("Дайын",0,385,1020,hi,7.92,z=-40,rot=(0,0,-6),d=.26,bold=5,style="shadow")
    if k==2: c.word("ДАЙЫН",0,372,1100,hi,8.42,z=-40,rot=(-5,0,4),anim="slam",dt=.015,d=.18,sy=.72,style="shadow")
    return bg
def s7(c,t):
    bits(c,t,25,11)
    c.script("Көрсетейін",0,-320,1120,CREAM,8.82,z=60,rot=(0,0,-3),d=.55,name="BadScript",bold=5,style="glow")
    if t<9.64: c.man("a2",9,0,1.15,bottom=690,t0=8.84,fps=9)
    else: c.man("a2",31,0,1.15,bottom=690,t0=9.64)
    c.word("БЫЛАЙ",-480,-50,400,GOLD,9.40,rot=(0,20,0),anim="right",dt=.02,d=.2,sy=1.3)
    c.script("былай",485,-50,420,GOLD,9.62,rot=(0,-14,0),d=.2,bold=3)
    a=back((t-9.44)/.2); b=back((t-9.68)/.2)
    if t>9.44: c.spr("arrow",-480-25*math.sin(t*22),150,(.85*a,.85*a),rot=(0,0,180))
    if t>9.68: c.spr("arrow",490+25*math.sin(t*22),150,(.85*b,.85*b))
    return NAVY
def s8(c,t):
    c.word("мәнді",-370,-400,420,INK,10.16,z=20,rot=(0,8,-4),anim="left",dt=.04,**SM)
    c.word("мәтінім",0,-235,1290,RED,10.72,z=110,rot=(0,0,-4),anim="rise",dt=.03,**PL)
    c.man("b1",15,90,.92,bottom=600,t0=10.0,enter="up")
    c.spr("plane",900-(t-10)*420,380-(t-10)*60,1.,z=-380,rot=(0,0,12),blur=9)
    return CREAM
def s8b(c,t):
    c.word("ӨМІРІМНІҢ",0,-270,1290,GOLD,11.46,z=90,rot=(0,0,-3),anim="drop",dt=.045,sy=1.2)
    c.script("Білем",-340,-395,540,CREAM,11.16,z=30,rot=(0,6,-6),d=.28,bold=3,style="shadow")
    c.man("b1",8,0,.98,bottom=565,t0=11.2,enter="up",d=.25,fps=9)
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
    c.man("c2",8,0,1.04,"dark",bottom=590,t0=12.58)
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
    c.man("a1",27,0,1.25,bottom=620,t0=14.86)
    u=back((t-15.27)/.3,1.2)
    if t>15.27: c.spr("plate",0,462+800*(1-u)+6*math.sin(t*9),.84,z=-40,rot=(0,0,2*math.sin(t*5)))
    c.script("с қазымен",-450,40,410,INK,15.70,z=-20,rot=(0,8,-7),d=.28,**LO)
    c.word("қолыммен",470,20,420,INK,16.25,z=-20,rot=(0,-12,6),anim="right",dt=.012,d=.16,**SB); c.line(470,80,400,INK,16.36,z=-20,rot=(0,-12,6))
    return YEL
def s11(c,t):
    u=expo((t-16.6)/.25); c.spr("sun",0,-110,(1.6*u+.01,1.6*u+.01),z=260,rot=(0,0,t*14))
    c.man("a3",10,0,1.25,"color",bottom=640,t0=16.5,enter="up",d=.2)
    c.script("Мен",-445,-295,440,CREAM,16.58,rot=(0,10,-7),d=.16,bold=4,style="shadow")
    c.word("ҚАЗАҚПЫН",0,355,1190,GOLD,16.66,z=-40,rot=(-6,0,-3),anim="front",dt=.014,d=.18,sy=.95,style="shadow")
    return SKY
def s12(c,t):
    bits(c,t,40,31); u=clamp((t-17.24)/2.35)
    if t>18.5: rows(c,"АЛАМЫН",INK,t,.35*smooth((t-18.5)/.2),style="line",v=300)
    c.word("КЕРЕГІМДІ",0,-345,1340,CREAM,17.25,z=120,rot=(0,0,-4),anim="rise",dt=.035,sy=1.25)
    i=36+19*u**1.5; g=smooth((i-42.5)/4.5); c.man("a3",int(i),0,1.2+.38*g,"mono",bottom=620+30*g,fps=0)   # lunge hides the cropped hair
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
    return finish(cv,i,flash=.5*math.exp(-(t-t0)*22) if k in(2,8,11) else 0)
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
