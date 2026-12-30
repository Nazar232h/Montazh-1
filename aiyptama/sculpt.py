"""python3 sculpt.py <имя...> — лепит объекты через SDF и рендерит их в img/*.png с прозрачностью."""
import sys,torch,numpy as np
from PIL import Image
torch.set_num_threads(1);torch.set_grad_enabled(False)
V=lambda *a:torch.tensor(a,dtype=torch.float32)
ln=lambda v:torch.sqrt((v*v).sum(-1)+1e-12)
def cap(p,a,b,r1,r2):
    a,b=V(*a),V(*b);d=b-a;h=(((p-a)@d)/(d@d)).clamp(0,1);return ln(p-a-h[:,None]*d)-(r1+(r2-r1)*h)
def ell(p,c,r,rz=0,rx=0):
    q=p-V(*c);q=rot(q,-rz,-rx);r=V(*r);k0=ln(q/r);k1=ln(q/(r*r));return k0*(k0-1)/k1
def rot(q,rz=0,rx=0,ry=0):
    if rz:c,s=np.cos(rz),np.sin(rz);q=torch.stack([c*q[:,0]-s*q[:,1],s*q[:,0]+c*q[:,1],q[:,2]],1)
    if rx:c,s=np.cos(rx),np.sin(rx);q=torch.stack([q[:,0],c*q[:,1]-s*q[:,2],s*q[:,1]+c*q[:,2]],1)
    if ry:c,s=np.cos(ry),np.sin(ry);q=torch.stack([c*q[:,0]+s*q[:,2],q[:,1],-s*q[:,0]+c*q[:,2]],1)
    return q
def box(p,c,b,r):
    q=(p-V(*c)).abs()-V(*b);return ln(q.clamp(min=0))+q.max(1)[0].clamp(max=0)-r
def su(*d,k=.08):
    x=d[0]
    for y in d[1:]:h=(k-(x-y).abs()).clamp(min=0)/k;x=torch.minimum(x,y)-h*h*k*.25
    return x
def tube(p,pts,rs,k=.03):return su(*[cap(p,pts[i],pts[i+1],rs[i],rs[i+1]) for i in range(len(pts)-1)],k=k)
def noise(p,f):
    q=p*f;return (torch.sin(q[:,0]+1.7*torch.sin(q[:,1]*1.1))*torch.sin(q[:,1]*1.3+1.3*torch.sin(q[:,2]))+torch.sin(q[:,2]*1.2+q[:,0]*.7))*.5
def folds(p,f):
    q=p*f;return torch.sin(q[:,0]*.8+q[:,1]*1.7+2*torch.sin(q[:,1]*.6+q[:,0]*.9+q[:,2]*.5))
# материалы: (альбедо rgb, блеск)
SKIN=((.62,.62,.62),.45);SHIRT=((.5,.5,.5),.1);PANT=((.075,.075,.08),.5);HAIR=((.03,.03,.03),.7);SHOE=((.8,.8,.8),.3)
def man(P):
    pel,che,nek,hed,a1,a2,l1,l2,ht=P[:9]
    def f(p):
        mid=[(pel[i]+che[i])/2 for i in range(3)]
        w=folds(p,8)*.02+folds(p[:,[1,0,2]],13)*.009
        torso=su(ell(p,che,(.27,.31,.2),P[9]),ell(p,mid,(.215,.3,.165),P[9]),cap(p,a1[0],a2[0],.125,.125),cap(p,pel,mid,.18,.17),k=.16)
        sl=lambda a:cap(p,a[0],[a[0][i]*.45+a[1][i]*.55 for i in range(3)],.13,.115)
        shirt=su(torso,sl(a1),sl(a2),k=.08)+w
        def arm(a):
            h=a[2];e=a[1];d=np.array(h)-np.array(e);d=d/np.linalg.norm(d);n=np.cross(d,[0,0,1.]);n/=np.linalg.norm(n)+1e-6
            fs=[cap(p,tuple(np.array(h)+d*.05+n*o),tuple(np.array(h)+d*(.2-abs(o)*.6)+n*o*1.9),.026,.017) for o in(-.045,-.015,.015,.045)]
            th=cap(p,h,tuple(np.array(h)+d*.07+n*.12),.028,.018)
            return su(cap(p,a[0],e,.085,.07),cap(p,e,h,.072,.042),cap(p,h,tuple(np.array(h)+d*.07),.05,.052),*fs,th,k=.035)
        head=su(ell(p,hed,(.128,.165,.145),ht),ell(p,tuple(np.array(hed)+np.array([.03*np.cos(ht)+.085*np.sin(ht),-.085*np.cos(ht)+.03*np.sin(ht),.03])),(.085,.09,.1),ht),k=.07)
        c,s=np.cos(ht),np.sin(ht);L=lambda x,y,z:(hed[0]+c*x-s*y,hed[1]+s*x+c*y,hed[2]+z)
        head=su(head,cap(p,L(.125,.02,.05),L(.165,-.045,.05),.013,.02),k=.03)
        skin=su(head,cap(p,che,nek,.08,.07),cap(p,nek,hed,.07,.07),k=.05);skin=torch.minimum(skin,torch.minimum(arm(a1),arm(a2)))
        hair=ell(p,L(-.035,.055,-.01),(.15,.155,.165),ht)+.012*folds(p,24)-.004
        leg=lambda l:su(cap(p,l[0],l[1],.15,.108),cap(p,l[1],l[2],.108,.095),k=.06)
        pant=su(ell(p,pel,(.2,.17,.17),P[9]),leg(l1),leg(l2),k=.09)+folds(p,11)*.013+folds(p[:,[1,0,2]],17)*.006
        def shoe(l):
            k=np.array(l[2]);d=k-np.array(l[1]);d/=np.linalg.norm(d);t=np.array([-d[1],d[0],0.]);t=t if P[10]>0 else -t
            return su(cap(p,tuple(k+d*.06-t*.03),tuple(k+d*.1+t*.2),.07,.055),cap(p,tuple(k),tuple(k+d*.08),.06,.07),k=.05)
        return [(shirt,SHIRT),(skin,SKIN),(hair,HAIR),(pant,PANT),(torch.minimum(shoe(l1),shoe(l2)),SHOE)]
    return f
fallA=man([(0,-.45,0),(-.5,.05,0),(-.68,.32,0),(-.8,.56,0),[(-.6,.22,.22),(-.28,.62,.3),(-.08,1.12,.28)],[(-.58,.2,-.22),(-1.0,.36,-.3),(-1.28,.78,-.3)],[(.05,-.45,.11),(.68,-.12,.2),(1.02,-.72,.2)],[(.05,-.45,-.11),(.72,-.42,-.18),(1.36,-.12,-.15)],.75,.8,1])
fallB=man([(0,-.1,0),(-.12,.5,0),(-.05,.82,.04),(.06,1.03,.08),[(.1,.68,.12),(.55,.78,.22),(1.02,.98,.25)],[(-.32,.66,.02),(-.7,.36,-.05),(-1.12,.5,-.1)],[(.1,-.12,.05),(.42,-.72,.28),(.12,-1.28,-.05)],[(-.1,-.12,-.02),(-.12,-.86,.1),(-.52,-1.4,-.2)],-.35,.16,1])
def hand(p):
    p=rot(p,0,.5,-.75)
    pm=su(box(p,(0,-.05,0),(.27,.3,.045),.11),ell(p,(.27,-.22,.09),(.2,.3,.16),-.35),ell(p,(-.26,-.2,.07),(.14,.32,.13)),cap(p,(0,-.35,-.02),(.02,-1.25,-.14),.2,.19),k=.14)
    pm=pm+.05*torch.exp(-((p[:,0]-.0)**2*9+(p[:,1]+.02)**2*7))
    F=[pm]
    for x,l,sp,c in((-.32,.72,-.16,.62),(-.11,.92,-.05,.5),(.1,.98,.05,.44),(.31,.86,.17,.4)):
        q=np.array([x,.32,.0]);a=c*.6;r=.098 if l>.8 else .084;pts=[q.copy()]
        for m in(.45,.32,.25):
            q=q+l*m*np.array([np.sin(sp)*np.cos(a),np.cos(sp)*np.cos(a),np.sin(a)]);pts.append(q.copy());a+=c*1.15
        F.append(tube(p,[tuple(z) for z in pts],[r,r*.95,r*.86,r*.66],.05))
    F.append(tube(p,[(.36,-.38,.1),(.62,-.02,.2),(.72,.3,.3),(.72,.52,.42)],[.13,.115,.1,.07],.05))
    d=su(*F,k=.07)+.0015*noise(p,42)
    return [(d,((.36,.35,.34),.55))]
def heart(p):
    b=su(ell(p,(.08,-.22,0),(.52,.78,.46),.42),ell(p,(-.26,.18,.08),(.42,.42,.4)),ell(p,(.3,.26,.02),(.36,.34,.34)),k=.22)
    v=(noise(p*V(1,.6,1),7));b=b-.018*torch.exp(-(v*5)**2)+.012*noise(p,15)
    ao=tube(p,[(.0,.3,.0),(-.04,.72,.02),(.12,.98,-.02),(.4,1.0,-.1),(.52,.76,-.2)],[.19,.18,.17,.16,.14],.08)
    br=[cap(p,(.02,.95,0),(-.06,1.3,.02),.075,.065),cap(p,(.18,1.02,-.02),(.18,1.36,0),.07,.06),cap(p,(.34,1.04,-.05),(.44,1.32,-.04),.065,.055)]
    pu=tube(p,[(.22,.3,.25),(.26,.6,.24),(.5,.72,.1),(.82,.78,0)],[.15,.14,.13,.12],.08);vc=tube(p,[(-.42,.3,-.05),(-.42,.8,-.08),(-.44,1.15,-.1)],[.15,.13,.125],.06)
    ves=torch.minimum(torch.minimum(su(ao,*br,k=.06),pu),vc)
    cor=tube(p,[(.1,.42,.42),(.02,.12,.5),(.12,-.2,.5),(.22,-.55,.42)],[.04,.036,.03,.018],.02);co2=tube(p,[(.02,.12,.5),(-.24,-.06,.46),(-.34,-.3,.34)],[.03,.025,.014],.02)
    return [(b,((.72,.03,.05),.9)),(ves+.006*noise(p,18),((.82,.1,.1),.8)),(torch.minimum(cor,co2),((.95,.3,.22),.8))]
def ear(p):
    base=ell(p,(0,.05,-.12),(.55,.9,.14),-.12)
    t=np.linspace(0,1,15);hx=[(.36*np.cos(a)*(1.35 if np.cos(a)<0 else 1.25)+.03,.22+.66*np.sin(a),.08+.05*np.sin(a*.5)) for a in np.linspace(3.55,-1.0,15)]
    helix=tube(p,[(.02,-.02,.0),(-.2,.02,.05)]+hx,[.05,.075]+list(np.interp(t,[0,.4,1],[.09,.11,.085])),.16)
    anti=tube(p,[(.02,.62,.02),(.2,.42,.06),(.27,.12,.09),(.2,-.2,.1),(.02,-.4,.1)],[.06,.09,.1,.1,.09],.14);an2=cap(p,(-.14,.55,.0),(.2,.42,.05),.05,.08)
    lobe=ell(p,(-.02,-.72,.02),(.25,.27,.12),.25);trag=ell(p,(-.3,-.16,.1),(.13,.18,.12),.2);rim=tube(p,[(.36,-.3,.07),(.2,-.58,.05),(.02,-.72,.04)],[.09,.1,.12],.08)
    d=su(base,helix,anti,an2,lobe,trag,rim,k=.09);hole=ell(p,(-.08,-.1,.1),(.2,.24,.22));h=(.12-(d+hole).abs()).clamp(min=0)/.12;d=torch.maximum(d,-hole)+h*h*.03
    return [(d+.001*noise(p,30),((.84,.82,.8),.4))]
def mirror(p):
    q=p*V(1,.74,1);a=torch.atan2(q[:,1],q[:,0]);r=ln(q[:,:2]);
    fr=torch.sqrt((r-.8)**2+(p[:,2])**2)-.075-.028*torch.sin(a*22).abs();f2=torch.sqrt((r-.685)**2+(p[:,2]-.02)**2)-.028-.01*torch.sin(a*60)
    f3=torch.sqrt((r-.93)**2+p[:,2]**2)-.05*(.35+torch.cos(a*8).clamp(min=0)**2*1.5)
    orn=[]
    for s in(1,-1):
        orn+= [ell(p,(0,s*1.36,.02),(.1,.16,.08)),tube(p,[(0,s*1.2,.02),(.16,s*1.32,.03),(.3,s*1.24,.02),(.24,s*1.13,.02)],[.05,.05,.045,.05]),tube(p,[(0,s*1.2,.02),(-.16,s*1.32,.03),(-.3,s*1.24,.02),(-.24,s*1.13,.02)],[.05,.05,.045,.05])]
    return [(su(fr*.8,f2*.8,f3*.7,*orn,k=.03),((.86,.55,.2),1.)),(torch.maximum(r-.7,p[:,2].abs()-.012)*.8,((.045,.05,.06),1.))]
def balloon(p):
    d=ell(p,(0,.12,0),(.8,.98,.8));y=p[:,1];d=su(d,cap(p,(0,-.8,0),(0,-.92,0),.09,.05),k=.18);kn=cap(p,(0,-.93,0),(0,-1.0,0),.03,.085)
    return [(su(d,kn,k=.03),((.8,.02,.05),1.6))]
OBJ={'fallA':(fallA,1.62,(0,.15),'bw'),'fallB':(fallB,1.68,(-.05,-.18),'bw'),'hand':(hand,1.42,(.1,.12),'bw'),'heart':(heart,1.5,(.1,.12),'c'),'ear':(ear,1.12,(0,0),'bw'),'mirror':(mirror,1.62,(0,0),'c'),'balloon':(balloon,1.2,(0,0),'c')}
def render(name,N=900):
    f,ext,(cx,cy),mode=OBJ[name];n=N;g=(torch.arange(n)+.5)/n*2-1;Y,X=torch.meshgrid(-g,g,indexing='ij')
    O=torch.stack([X.flatten()*ext+cx,Y.flatten()*ext+cy,torch.full((n*n,),1.6)],1);D=V(0,0,-1)
    dist=lambda p:torch.stack([d for d,_ in f(p)]).min(0)[0]
    t=torch.zeros(n*n);act=torch.arange(n*n);hit=torch.zeros(n*n,dtype=torch.bool);mind=torch.full((n*n,),9.)
    for i in range(110):
        d=dist(O[act]+t[act,None]*D);mind[act]=torch.minimum(mind[act],d);h=d<.0012;hit[act[h]]=True;t[act]+=d*.75;act=act[(~h)&(t[act]<3.2)]
        if len(act)==0:break
    I=hit.nonzero()[:,0];p=O[I]+t[I,None]*D;e=.002
    G=torch.stack([dist(p+V(*[e if j==k else 0 for j in range(3)]))-dist(p-V(*[e if j==k else 0 for j in range(3)])) for k in range(3)],1);N_=G/ln(G)[:,None]
    fs=f(p);idx=torch.stack([d for d,_ in fs]).min(0)[1];alb=torch.tensor([m[0] for _,m in fs])[idx];gl=torch.tensor([m[1] for _,m in fs])[idx]
    ao=torch.ones(len(p))
    for h,w in((.03,5),(.09,2.6),(.2,1.1)):ao-=((h-dist(p+N_*h)).clamp(min=0))*w
    ao=ao.clamp(.08,1)
    def sh(L):
        s=torch.ones(len(p));tt=.03
        for _ in range(16):d=dist(p+N_*.01+L*tt);s=torch.minimum(s,(9*d/tt).clamp(0,1));tt+=.07
        return s
    col=torch.zeros(len(p),3)
    for L,c,shd in((V(-.55,.75,.55),(1.5,1.47,1.4),1),(V(.95,.15,-.12),(1.25,1.3,1.4),0),(V(-.9,-.35,-.1),(.5,.52,.6),0),(V(.1,.1,1),(.16,.16,.17),0)):
        L=L/ln(L);s=sh(L) if shd else 1.;df=(N_@L).clamp(min=0)*s;H=L+V(0,0,1);H=H/ln(H);sp=(N_@H).clamp(min=0)**(46)*gl*.75*s;col+=(alb*df[:,None]+sp[:,None])*V(*c)
    fr=(1-N_[:,2].clamp(0,1))**3;col+=fr[:,None]*(.35*gl)[:,None]*.8;col*=ao[:,None]
    if mode=='bw':y=(col@V(.3,.59,.11));y=y/(y+.62)*1.4;y=y.clamp(0,1);y=y*.25+.75*y*y*(3-2*y);y=y**1.25;y+=torch.randn(len(y))*.028;col=y[:,None]*V(1.,.985,.96)
    else:col=col/(col+.8)*1.7;col+=torch.randn(len(col),1)*.02
    out=np.zeros((n*n,4),'f4');out[I.numpy(),:3]=col.clamp(0,1).numpy();px=2*ext/n;out[:,3]=np.where(hit.numpy(),1,(1-(mind/px)).clamp(0,1).numpy()*.6)
    im=Image.fromarray((out.reshape(n,n,4)*255).astype('u1'),'RGBA');im.save(f'img/{name}.png');print(name)
import os
for a in sys.argv[1:]:render(a,int(os.environ.get("N",900)))
