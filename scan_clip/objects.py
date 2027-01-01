"""python3 objects.py <выход> <hat|trumpet|mic> — предметы для карточек-перебивок (Blender, прозрачный фон)"""
import sys,os;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,tex
from mathutils import Vector
OUT,K=sys.argv[1:3];os.makedirs(f'{OUT}/{K}',exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);tex.make(f'{OUT}/{K}')
import mats;from human import Char,mkmesh,nrm
M=mats.build(f'{OUT}/{K}');sc=bpy.context.scene;sin,cos,pi=np.sin,np.cos,np.pi
def tube(P,r,m,n=16):
    P=np.array(P,float);V=[];u=None
    for i,p in enumerate(P):
        d=nrm(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);u=nrm(np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0])) if u is None else nrm(u-d*np.dot(u,d));w=np.cross(d,u);V+=[p+r*(u*cos(2*pi*k/n)+w*sin(2*pi*k/n)) for k in range(n)]
    return mkmesh('t',V,[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(len(P)-1) for k in range(n)]+[list(range(n)),list(range((len(P)-1)*n,len(P)*n))],m)
def lathe(pr,m,n=64):return mkmesh('l',[[r*cos(2*pi*k/n),r*sin(2*pi*k/n),z] for r,z in pr for k in range(n)],[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(len(pr)-1) for k in range(n)],m)
E=bpy.data.objects.new('e',None);sc.collection.objects.link(E)
if K=='hat':
    c=Char(M);o=next(p[0] for p in c.parts if p[0].data.materials[0]==M['hat']);[bpy.data.objects.remove(p[0]) for p in c.parts if p[0]!=o];v=np.array([x.co[:] for x in o.data.vertices]);v-=(v.max(0)+v.min(0))/2;o.data.vertices.foreach_set('co',(v*2.1).ravel());o.parent=E;s=o.modifiers.new('t','SOLIDIFY');s.thickness=.012
elif K=='trumpet':
    L=[lathe([(.006,0),(.0055,.10),(.0055,.34),(.008,.40),(.014,.45),(.026,.485),(.046,.508),(.061,.518),(.058,.512),(.024,.48),(.005,.40)],M['brass']),lathe([(.001,0),(.013,0),(.011,.012),(.005,.03),(.0055,.06)],M['metal'])]
    for x in L:x.rotation_euler=(pi/2,0,0)
    L.append(tube([[0,-.36,0]]+[[0,-.36-.035*sin(a),-.045+.045*cos(a)] for a in np.linspace(0,pi,24)]+[[0,-.10,-.09]]+[[0,-.10+.045*sin(a),-.045-.045*cos(a)] for a in np.linspace(0,pi,24)],.0055,M['brass']))
    for k in range(3):y=-.20-.03*k;L+=[tube([[0,y,-.12],[0,y,.03]],.0125,M['brass'],24),tube([[0,y,.03],[0,y,.055]],.004,M['metal']),tube([[0,y,.055],[0,y,.059]],.010,M['white'])]
    for x in L:x.parent=E;x.location=Vector(x.location)+Vector((0,.26,.02))
else:
    L=[lathe([(.001,0),(.022,.004),(.027,.02),(.027,.10),(.022,.118),(.001,.122)],M['metal'])]+[lathe([(.0285,.03+.012*k),(.0295,.033+.012*k),(.0285,.036+.012*k)],M['dark']) for k in range(6)]+[lathe([(.0295,.014),(.0295,.022)],M['frame']),tube([[0,0,0],[0,0,-.06],[0,-.01,-.5]],.008,M['dark'])]
    for x in L:x.parent=E;x.scale=(2.3,)*3;x.location=(0,0,-.13)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.82,.74,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45
for p,e,s in(((-1,-1.2,1.3),26,.5),((1.2,.4,.9),16,.3)):l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.lens=60;co.location=(0,-1.25,.42 if K=='hat' else .18);co.rotation_euler=(-Vector(co.location)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.render.film_transparent=True;sc.render.resolution_x,sc.render.resolution_y=800,600;sc.render.threads_mode='FIXED';sc.render.threads=1
for f in range(24):
    u=f/23;E.rotation_euler=dict(hat=(.18*sin(u*3),.12,-.9+1.5*u),trumpet=(.12,.1,1.0+.75*u),mic=(.25-.2*u,.35,u*.8))[K];sc.render.filepath=f'{OUT}/{K}/{f:02d}.png';bpy.ops.render.render(write_still=True)
