"""Персонажи: CC0-модель MakeHuman (из аддона MPFB) + своя одежда, шапки, скиннинг и IK."""
import numpy as np, gzip, json, os, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
D=os.environ.get('MPFB_DATA','mpfb/data')+'/'
nrm=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def _load():
    V=[];F=[];G=[];g=None;names={}
    for l in open(D+'3dobjs/base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ':F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]);G.append(g)
    return np.array(V),F,np.array(G)
V0,F0,G0=_load()
RIG=json.load(open(D+'rigs/standard/rig.default.json'));WT=json.load(open(D+'rigs/standard/weights.default.json'))['weights']
VG=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'))
def _rng(n): return np.concatenate([np.arange(a,b+1) for a,b in VG[n]])
ORDER=[]
def _o(b):
    if b in ORDER:return
    p=RIG[b]['parent']
    if p:_o(p)
    ORDER.append(b)
for b in RIG:_o(b)
BI={b:i for i,b in enumerate(ORDER)}
_r,_c,_d=[],[],[]
for b,l in WT.items():
    for v,w in l:_r.append(v);_c.append(BI[b]);_d.append(w)
W=csr_matrix((_d,(_r,_c)),shape=(len(V0),len(ORDER)));_s=np.asarray(W.sum(1)).ravel();W=csr_matrix(W.multiply(1/np.maximum(_s,1e-9)[:,None]))
_T={}
def target(n):
    if n not in _T:
        a=np.loadtxt(gzip.open(D+'targets/'+n+'.target.gz','rt'),comments='#').reshape(-1,4);t=np.zeros_like(V0);t[a[:,0].astype(int)]=a[:,1:];_T[n]=t
    return _T[n]
up=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1)*.1
GF={g:[f for f,k in zip(F0,G0) if k==g] for g in ('body','helper-tights','helper-hair','helper-l-eye','helper-r-eye','helper-upper-teeth','helper-lower-teeth')}
def sub(V,faces):
    ids=np.unique(np.concatenate(faces));m=-np.ones(len(V),int);m[ids]=np.arange(len(ids));return ids,[[int(m[i]) for i in f] for f in faces]
def normals(v,f):
    n=np.zeros_like(v);q=np.array([x if len(x)==4 else list(x)+[x[-1]] for x in f]);c=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]])
    for k in range(4):np.add.at(n,q[:,k],c)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def smooth(v,f,it,keep=None):
    a=[];b=[]
    for x in f:
        for i in range(len(x)):a+= [x[i],x[i-1]];b+=[x[i-1],x[i]]
    A=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(v),)*2);A.data[:]=1;A=csr_matrix(A.multiply(1/np.asarray(A.sum(1))))
    for _ in range(it):
        n=A@v
        if keep is not None:n[keep]=v[keep]
        v=n
    return v
def mkmesh(name,v,f,mats,mi=None,uv=None,lvl=0,smoothf=True):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(x) for x in v],[],f);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    for x in (mats if isinstance(mats,list) else [mats]):m.materials.append(x)
    if mi is not None:m.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    m.polygons.foreach_set('use_smooth',[smoothf]*len(m.polygons))
    if uv is not None:
        l=m.uv_layers.new();li=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',li);l.data.foreach_set('uv',np.asarray(uv,np.float32)[li].ravel())
    if lvl:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=lvl
    return o
def frame(a,b):
    a=nrm(a);b=nrm(np.asarray(b)-a*np.dot(a,b));return np.stack([a,b,np.cross(a,b)],1)
class Char:
    def __init__(s,M,sex='male',mix=(('asian',1.),),extra=(),hat=True,glasses=None,hair='short',tache=False,lvl=1,seed=0,hatmat='hat',smooth_j=6):
        s.M=M;s.parts=[];rg=np.random.default_rng(seed);t=sum(w*target(f'macrodetails/{r}-{sex}-young') for r,w in mix)+target(f'macrodetails/universal-{sex}-young-averagemuscle-averageweight')
        for n,w in extra:t=t+w*target(n)
        s.base=V0+t;v=up(s.base);s.z0=v[_rng('body'),2].min();v[:,2]-=s.z0;s.rest=v
        H=np.zeros((len(ORDER),3))
        for b in ORDER:
            h=RIG[b]['head']
            if h['strategy']=='CUBE':p=v[_rng(h['cube_name'])].mean(0)
            elif h['strategy']=='VERTEX':p=v[h['vertex_index']]
            else:p=v[h['vertex_indices']].mean(0)
            H[BI[b]]=p
        s.H=H;h=lambda b:H[BI[b]];s.h=h;s.arm={}
        for S in 'LR':
            d1=h('lowerarm01.'+S)-h('upperarm01.'+S);d2=h('wrist.'+S)-h('lowerarm01.'+S);f=nrm(h('finger3-1.'+S)-h('wrist.'+S));n=np.cross(f,h('finger2-1.'+S)-h('finger5-1.'+S));x=1 if S=='L' else -1
            if np.dot(n,[-x,0,-1])<0:n=-n
            s.arm[S]=(np.linalg.norm(d1),np.linalg.norm(d2),frame(d1,np.cross(d1,d2)),frame(d2,np.cross(d1,d2)),frame(f,n),nrm(n),nrm(d2))
        # --- кожа
        fing=[i for b,i in BI.items() if b.startswith(('wrist','metacarpal','finger'))];hw=np.asarray(W[:,fing].sum(1)).ravel();zn=h('neck01')[2]-.02
        vis=[x for x in GF['body'] if min(hw[i] for i in x)>.30 or (min(v[i][2] for i in x)>zn and max(abs(v[i][0]) for i in x)<.12)]
        ids,f=sub(v,vis);lip=sum(np.linalg.norm(target('mouth/mouth-'+k),axis=1) for k in('upperlip-volume-incr','lowerlip-volume-incr'))[ids];lip=lip>.25*lip.max()
        mi=[1 if sum(lip[i] for i in x)>=3 else 0 for x in f];s.add(ids,f,[M['skin'],M['lip']],mi,lvl)
        bv=v[ids];s.bvh=BVHTree.FromPolygons([tuple(x) for x in bv],f);hd=h('head');ey=(h('eye.L')+h('eye.R'))/2;s.eye=ey
        for S in 'lr':
            i2,f2=sub(v,GF[f'helper-{S}-eye']);e=v[i2];c=e.mean(0);fr=e[:,1].min();mi=[1 if (np.mean([e[i] for i in x],0)[1]-fr)<.0022 else 0 for x in f2];s.add(i2,f2,[M['eye'],M['iris']],mi,1)
        for k in('upper','lower'):i2,f2=sub(v,GF[f'helper-{k}-teeth']);s.add(i2,f2,M['teeth'],None,0)
        # --- одежда
        sk=h('spine05')*0+h('pelvis.L');hip=h('upperleg01.L')[2];wr=h('wrist.L');sh=h('upperarm01.L');el=h('lowerarm01.L')
        tf=GF['helper-tights'];i3,f3=sub(v,tf);tv=v[i3]
        armw=np.asarray(W[i3][:,[BI[b] for b in ORDER if b[:-2] in('wrist','metacarpal1','metacarpal2','metacarpal3','metacarpal4') or b.startswith('finger')]].sum(1)).ravel()
        n=normals(tv,f3);c=np.array([tv[x].mean(0) for x in f3]);ctr=np.abs(c[:,0])<sh[0]*1.0
        jf=[x for x,cc in zip(f3,c) if (cc[2]>hip-.09) and max(armw[i] for i in x)<.6 and not(cc[2]>h('neck01')[2]+.045)]
        a,jf=sub(tv,jf);jv=tv[a];jn=n[a];jv=smooth(jv+jn*.016,jf,smooth_j);jn=normals(jv,jf);jn*=np.sign((jn*n[a]).sum())
        lowz=np.clip((h('spine03')[2]-jv[:,2])/.3,0,1);tor=np.abs(jv[:,0])<sh[0]*1.15;wob=.0035*(np.sin(jv[:,2]*95+jv[:,0]*40+seed)+np.sin(jv[:,2]*57-jv[:,1]*70));jv=jv+jn*(.012+wob+.022*lowz*tor)[:,None]
        s.jid=i3[a];s.add(s.jid,jf,M['cloth'],None,lvl,jv)
        pf=[x for x,cc in zip(f3,c) if cc[2]<hip+.06];a,pf=sub(tv,pf);s.add(i3[a],pf,M['cloth'],None,lvl,smooth(tv[a]+n[a]*.02,pf,4))
        nf=[x for x in GF['body'] if h('neck01')[2]-.07<np.mean([v[i][2] for i in x])<h('neck01')[2]+.055 and np.mean([abs(v[i][0]) for i in x])<.13];a,nf=sub(v,nf);nn=normals(v[a],nf);nn*=np.sign((nn*(v[a]-v[a].mean(0))).sum());q=v[a]+nn*.008;zc=h('neck01')[2]+.03+(q[:,1]-h('neck01')[1])*.25;q[:,2]=np.minimum(q[:,2],zc);s.add(a,nf,M['cloth2'],None,0,q)
        ff=[x for x in f3 if max(tv[i][2] for i in x)<.12];
        bf=[x for x in GF['body'] if max(v[i][2] for i in x)<h('foot.L')[2]+.02];a,bf=sub(v,bf);nn=normals(v[a],bf);nn*=np.sign((nn*(v[a]-v[a].mean(0))).sum());s.add(a,bf,M['cloth2'],None,0,smooth(v[a]+nn*.012,bf,5))
        # вышитая кайма по борту
        jb=BVHTree.FromPolygons([tuple(x) for x in jv],jf);kt=cKDTree(jv);zt=h('neck01')[2]-.015;zb=hip-.07;N=40
        for sg in(-1,1):
            P=[];U=[]
            for i in range(N+1):
                q=i/N;z=zt+(zb-zt)*q;xc=.052*(1-min(1,q*2.4))+.006
                for k in(0,1):
                    x=sg*(xc+k*.036);r=jb.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));y=r[0].y if r[0] else (P[-2][1] if len(P)>1 else -.1);P.append([x,y-.005,z]);U.append([k,q*(zt-zb)/.036/4])
            P=np.array(P)
            f=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(N)];s.add(s.jid[kt.query(P)[1]],f,M['trim'],None,0,P,U)
        # --- голова: всё жёстко к кости head
        hb=bv[bv[:,2]>ey[2]+.02];hb=hb[np.abs(hb[:,0])<.12];top=hb[:,2].max();s.top=top
        if hat:s.hat(M[hatmat],M['dark'],bv,top)
        if glasses:s.glasses(glasses)
        for sg in(-1,1):
            P=[]
            for i in range(9):
                q=i/8;x=sg*(.014+.036*q);z=ey[2]+.0235+.0035*np.sin(q*2.6);w=(.0032 if sex=='male' else .0020)*(1-q)**.5+.0009
                for k in(-1,1):
                    r=s.bvh.ray_cast(Vector((x,-1,z+k*w)),Vector((0,1,0)));P.append([x,(r[0].y if r[0] else -.1)-.0016,z+k*w])
            s.rigid(P,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(8)],M['hair'])
        if tache:
            lz=v[ids][lip][:,2].max()
            for sg in(-1,1):
                P=[]
                for i in range(9):
                    q=i/8;x=sg*(.0015+.027*q);z=lz+.0055-.009*q**2
                    for k in(-1,1):
                        r=s.bvh.ray_cast(Vector((x,-1,z+k*.0048*(1-q*.75))),Vector((0,1,0)));P.append([x,r[0].y-.003,z+k*.0048*(1-q*.75)])
                s.rigid(P,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(8)],M['hair'])
        if hair in('long','bob'):
            # полотно волос вокруг затылка: от виска до виска
            n=40;m=14;zt=ey[2]+.055;zb=h('neck01')[2]-(.13 if hair=='long' else .0);P=[]
            for j in range(m+1):
                q=j/m
                for i in range(n+1):
                    t=(-1+2*i/n)*(1.95 if hair=='long' else 1.72);r=1+.10*np.sin(q*2.6)+.05*q+.018*np.sin(i*2.9+seed)*(.3+q);z=zt+(zb-zt)*q-.012*np.sin(i*4.1)*q;P.append([.083*r*np.sin(t),hd[1]-.005+.018*q*0+(.097 if np.cos(t)>0 else .075)*r*np.cos(t)+.012*q,z])
            s.rigid(P,[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(m) for i in range(n)],M['hair2'] if seed%2 and hair=='long' else M['hair'],None,1)
        if 1:
            a,f=sub(v,[x for x in GF['body'] if (lambda c:c[2]>ey[2]-.045 and c[1]>hd[1]-.005+max(0,(ey[2]+.01-c[2]))*.5 and abs(c[0])<.12 and not(abs(c[0])>.072 and c[2]<ey[2]+.02))(np.mean([v[i] for i in x],0))]);nn=normals(v[a],f);nn*=np.sign((nn*(v[a]-hd)).sum());s.add(a,f,M['hair'],None,1,v[a]+nn*(.007+.003*rg.random(len(a)))[:,None])
    def add(s,ids,f,mat,mi,lvl,rest=None,uv=None):
        o=mkmesh('p',s.rest[ids] if rest is None else rest,f,mat,mi,uv,lvl);s.parts.append([o,ids,None if rest is None else np.asarray(rest)-s.rest[ids]])
    def rigid(s,P,f,mat,uv=None,lvl=0,mi=None):
        o=mkmesh('r',P,f,mat,mi,uv,lvl);s.parts.append([o,None,np.asarray(P,float)])
    def hat(s,mat,dark,bv,top):
        ez=s.eye[2];zb=ez+.047;N=48;R=11;ring=bv[(np.abs(bv[:,2]-zb)<.012)&(np.abs(bv[:,0])<.1)];cy=(ring[:,1].min()+ring[:,1].max())/2;rx=np.abs(ring[:,0]).max()+.006;ry=(ring[:,1].max()-ring[:,1].min())/2+.007
        P=[];U=[];prof=[(1,0,0),(1.015,.02,.15),(1.01,.042,.33),(1.0,.05,.40),(.97,.058,.46),(.88,.075,.56),(.74,.09,.66),(.56,.101,.76),(.36,.108,.86),(.16,.111,.95),(.02,.112,1)];k=(top-zb+.012)/.112
        for r,z,u in prof:
            for i in range(N+1):
                t=2*np.pi*i/N;P.append([rx*r*np.sin(t),cy+ry*r*np.cos(t),zb+z*k+.014*np.cos(t)*-1*(1-u)]);U.append([i/N,u])
        m=N+1;s.rigid(P,[[a*m+i,a*m+i+1,(a+1)*m+i+1,(a+1)*m+i] for a in range(R-1) for i in range(N)],mat,U,1)
    def glasses(s,kind):
        e=s.h('eye.L');y=s.bvh.ray_cast(Vector((0,-1,e[2])),Vector((0,1,0)))[0].y;P=[];F=[];n=28;w,h=(.0265,.0255) if kind=='round' else (.033,.0165);mi=[]
        for sg in(-1,1):
            for (a,b,m,d) in((0,1,0,0),(1,1.13,1,.001)):
                o=len(P)
                for r in(a,b):
                    for i in range(n):
                        t=2*np.pi*i/n;c,q=np.cos(t),np.sin(t);p=1 if kind=='round' else .62;c=np.sign(c)*abs(c)**p;q=np.sign(q)*abs(q)**p;x=e[0]*1.06+w*r*c;P.append([sg*x,y-.002+5.5*max(0,x-.018)**2-d-(.003*(1-r*r) if m==0 else 0),e[2]-.003+h*r*q])
                F+=[[o+i,o+(i+1)%n,o+n+(i+1)%n,o+n+i] for i in range(n)];mi+=[m]*n
        def bar(A,B,r=.0018):
            A,B=np.array(A),np.array(B);o=len(P);d=nrm(B-A);u=nrm(np.cross(d,[0,.2,1]));q=np.cross(d,u)
            for X in(A,B):
                for i in range(6):t=i*np.pi/3;P.append(list(X+r*(u*np.cos(t)+q*2*np.sin(t))))
            F.extend([[o+i,o+(i+1)%6,o+6+(i+1)%6,o+6+i] for i in range(6)]);mi.extend([1]*6)
        x0=e[0]*1.06-w;bar([-x0,y-.002,e[2]+.004],[x0,y-.002,e[2]+.004]);x1=e[0]*1.06+w*1.05
        for sg in(-1,1):bar([sg*x1,y+5.5*(x1-.018)**2,e[2]+.003],[sg*.079,s.h('head')[1]+.02,e[2]+.006],.0016)
        s.rigid(P,F,[s.M['lens'],s.M['frame']],None,0,mi)
    def pose(s,p,root=None):
        """p: rot{кость:(x,y,z)°}, hand{L/R:(цель запястья, подсказка локтя, пальцы, ладонь)}, curl{L/R:0..1 или [5]}, face{target:w}; root=(x,y,z,поворот°)"""
        rest=s.rest;
        if p.get('face'):
            d=sum(w*target('expression/units/asian/'+n) for n,w in p['face'].items() if w);
            if not np.isscalar(d):rest=rest+up(d)
        R=np.zeros((len(ORDER),3,3));T=np.zeros((len(ORDER),3));G={}
        for b,i in BI.items():
            pa=RIG[b]['parent'];Rp,Tp=(R[BI[pa]],T[BI[pa]]) if pa else (np.eye(3),np.zeros(3));hh=s.H[i];w=Rp@hh+Tp;Rb=Rp;S=b[-1]
            if b in p.get('rot',{}):Rb=Rp@Rot.from_euler('xyz',p['rot'][b],degrees=True).as_matrix()
            if S in p.get('hand',{}):
                l1,l2,f1,f2,fh,pn,dd=s.arm[S]
                if b[:-2]=='upperarm01':
                    tg,hint,fd,pd=p['hand'][S];tg=np.asarray(tg,float);d=tg-w;L=min(np.linalg.norm(d),(l1+l2)*.995);d=nrm(d);tg=w+d*L;c=(l1*l1+L*L-l2*l2)/(2*l1*L);hp=nrm(np.asarray(hint)-d*np.dot(d,hint));E=w+d*l1*c+hp*l1*np.sqrt(max(0,1-c*c));D1=E-w;D2=tg-E;N=np.cross(D1,D2)
                    if np.linalg.norm(N)<1e-5:N=np.cross(hp,d)
                    G[S]=(frame(D1,N)@f1.T,frame(D2,N)@f2.T,(frame(fd,pd)@fh.T) if fd is not None else frame(D2,N)@f2.T)
                if b[:-2] in('upperarm01','upperarm02'):Rb=G[S][0]
                elif b[:-2]=='lowerarm01':Rb=G[S][1]
                elif b[:-2]=='lowerarm02':
                    q=Rot.from_matrix(G[S][1].T@G[S][2]).as_quat();tw=2*np.arctan2(np.dot(q[:3],dd),q[3]);tw=(tw+np.pi)%(2*np.pi)-np.pi;Rb=G[S][1]@Rot.from_rotvec(dd*tw*.55).as_matrix()
                elif b[:-2]=='wrist':Rb=G[S][2]
            if b.startswith('finger') and S in p.get('curl',{}):
                c=p['curl'][S];k=int(b[6]);j=int(b[8]);c=c if np.isscalar(c) else c[k-1];nx=f'finger{k}-{j+1}.{S}';dr=nrm((s.h(nx)-hh) if j<3 else hh-s.h(f'finger{k}-{j-1}.{S}'));Rb=Rp@Rot.from_rotvec(nrm(np.cross(dr,s.arm[S][5]))*np.radians(c*((35,50,45)[j-1] if k==1 else (78,92,60)[j-1]))).as_matrix()
            R[i]=Rb;T[i]=w-Rb@hh
        x,y,z,a=root or(0,0,0,0);RR=Rot.from_euler('z',a,degrees=True).as_matrix();R=RR@R;T=T@RR.T+[x,y,z];s.R,s.T=R,T;hi=BI['head']
        for o,ids,off in s.parts:
            if ids is None:v=off@R[hi].T+T[hi]
            else:
                q=rest[ids] if off is None else rest[ids]+off;ww=W[ids];A=(ww@R.reshape(-1,9)).reshape(-1,3,3);v=np.einsum('nij,nj->ni',A,q)+ww@T
            o.data.vertices.foreach_set('co',v.astype(np.float32).ravel());o.data.update()
        return s
    def at(s,b,off=(0,0,0)):i=BI[b];return s.R[i]@(s.H[i]+np.asarray(off,float))+s.T[i]
    def tris(s):
        for o,_,_ in s.parts:
            m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',t);yield v.reshape(-1,3),t.reshape(-1,3)
