import {THREE,V,col,clamp,lerp,ss,outE,outX,back,rng,PI,toon,flat,skyMat,setSky,loadFonts,word,eagle,inst,noise2,ridge,horn,shanyraq} from './lib.js';
const OFF=10.907,DUR=25.0,W0=1080,H0=1920,TF=Math.tan(PI/6);
let W=W0,H=H0,R,bass,kicks;
const cam=new THREE.PerspectiveCamera(60,9/16,.05,3000);
const fx={flash:0,flashC:col('#fff'),zoom:0,inv:0,ca:0,bar:0,fade:0,shake:0};
const kickAt=t=>{let k=0;for(const[a,v]of kicks)if(t>=a&&t<a+.6)k=Math.max(k,v*Math.exp(-(t-a)*9));return k;};
// ---- каркас шота
class Shot{constructor(t0,t1){this.t0=t0;this.t1=t1;this.s=new THREE.Scene();const sk=new THREE.Mesh(new THREE.PlaneGeometry(2,2),skyMat);sk.frustumCulled=false;sk.renderOrder=-10;this.s.add(sk);this.hud=new THREE.Group();this.s.add(this.hud);this.T=[];}
  add(...a){this.s.add(...a);return a[0];}
  t(str,o){const w=word(str,o);const b=new THREE.Group();b.add(w.root);this.hud.add(b);this.T.push({w,b,o:{d:26,w:.84,x:0,y:0,rz:0,ry:0,rx:0,st:'rise',out:99,...o}});return w;}
  hudUp(t){this.hud.position.copy(cam.position);this.hud.quaternion.copy(cam.quaternion);
    for(const{w,b,o}of this.T){const a=t-o.t;b.visible=a>=-.03&&t<o.out;if(!b.visible)continue;const h=2*o.d*TF,vw=h*9/16;let s=o.w*vw/w.w;const hh=o.y*h/2;
      const k=1+.035*kickAt(t);let sc=s*k,z=-o.d,al=1,ry=o.ry+Math.sin(t*1.3+o.y*4)*.05,rx=o.rx,x=o.x*vw/2,y=hh,rz=o.rz;
      w.L.forEach((m,i)=>{const u=a-i*.018;m.position.set(m.userData.x,0,0);m.rotation.set(0,0,0);m.scale.setScalar(1);
        if(o.st=='rise'){const e=back(u);m.position.y=(e-1)*1.1;m.rotation.x=(1-clamp(e))*-1.5;m.scale.y=Math.max(.01,clamp(e*1.2,0,1.25));}
        else if(o.st=='swing'){const e=back(u);m.rotation.y=(1-e)*2.2;m.scale.setScalar(Math.max(.01,clamp(e,0,1.3)));}
        else if(o.st=='drop'){const e=back(u);m.position.y=(1-e)*2;m.rotation.z=(1-e)*(i%2?.8:-.8);}
        else if(o.st=='scatter'||o.st=='slam'){}});
      if(o.st=='slam'){const e=outX(a*3.4);sc*=lerp(2.8,1,e);rz+=(1-e)*.3;}
      if(o.st=='zip'){const e=outX(a*2.6);sc*=lerp(.12,1,e)*(1+a*.35);const q=clamp((t-(o.out-.11))/.11);if(q>0){sc*=1+q*q*7;}}
      if(o.end){const q=clamp((t-o.end)/.22);if(o.endSt=='fall')w.L.forEach((m,i)=>{const z=Math.max(0,t-o.end-i*.02);m.position.y-=z*z*22;m.rotation.z+=z*(i%2?6:-6);});
        else sc*=1-q*q;if(q>=1&&o.endSt!='fall')b.visible=false;}
      if(o.fly&&t>o.fly){const q=(t-o.fly)/.3;w.L.forEach((m,i)=>{const c=i-(w.L.length-1)/2;m.position.x+=c*q*q*1.6;m.position.z+=q*q*(3+i%3*2);m.rotation.x+=q*(2+i%2);m.rotation.y+=q*c;});}
      b.position.set(x,y,z);b.rotation.set(rx,ry,rz);w.root.scale.setScalar(Math.max(1e-4,sc));}}
}
const sway=(t,a)=>{cam.position.x+=Math.sin(t*2.1)*a;cam.position.y+=Math.sin(t*2.9+1)*a*.6;};
const look=(p,q,roll=0)=>{cam.position.copy(p);cam.up.set(0,1,0);cam.lookAt(q);cam.rotateZ(roll);};
// частицы: аналитическая баллистика
function burst(n,seed,cols,geo,o={}){const r=rng(seed),A=[];for(let i=0;i<n;i++){const a=r()*PI*2,e=(o.cone??1)*(r()-.3),sp=(o.sp??14)*(.35+r());A.push({v:V(Math.cos(a)*sp*.7,sp*(.3+r()*.9)*(o.up??1),Math.sin(a)*sp*.7),r:[r()*6,r()*6,r()*6],w:r()*9,s:(o.s??.3)*(.5+r()),d:r()*.12});}
  const m=inst(geo,toon('#fff','#c9b8b8',{th:.1}),A.map((a,i)=>({p:[0,0,0],c:cols[i%cols.length]})));const q=new THREE.Object3D();
  m.userData.up=(t,p)=>{A.forEach((a,i)=>{const u=t-a.d;const dr=(1-Math.exp(-1.6*u))/1.6;q.position.set(p.x+a.v.x*dr,p.y+a.v.y*dr-(o.g??6)*u*u*.5,p.z+a.v.z*dr);q.rotation.set(a.r[0]+u*a.w,a.r[1]+u*a.w*.7,a.r[2]);q.scale.setScalar(u>0?a.s:.0001);q.updateMatrix();m.setMatrixAt(i,q.matrix);});m.instanceMatrix.needsUpdate=true;};return m;}
// салют
function firework(seed,c1,c2,n=110,R=9){const r=rng(seed),g=new THREE.BoxGeometry(.13,.13,1),D=[];for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,a=i*2.39996,h=Math.sqrt(1-y*y);D.push(V(h*Math.cos(a),y,h*Math.sin(a)).multiplyScalar(R*(.82+.18*r())));}
  const m=inst(g,flat('#fff',{add:1}),D.map((_,i)=>({p:[0,0,0],c:i%3?c1:c2})));const q=new THREE.Object3D();
  m.userData.up=(t,p)=>{m.visible=t>0&&t<1.6;if(!m.visible)return;const e=1-Math.exp(-4.5*t),e2=1-Math.exp(-4.5*Math.max(0,t-.07-.08*t)),f=clamp(1.5-t);D.forEach((d,i)=>{const a=d.clone().multiplyScalar(e),b=d.clone().multiplyScalar(e2);a.y-=t*t*2.2;b.y-=(t-.1)*(t-.1)*2.2;const l=a.distanceTo(b);q.position.set(p.x+(a.x+b.x)/2,p.y+(a.y+b.y)/2,p.z+(a.z+b.z)/2);q.lookAt(p.x+a.x,p.y+a.y,p.z+a.z);q.scale.set(f*(R/9),f*(R/9),Math.max(.08,l));q.updateMatrix();m.setMatrixAt(i,q.matrix);});m.instanceMatrix.needsUpdate=true;};return m;}
function fall(n,seed,geo,mat,box,o){const r=rng(seed),A=[...Array(n)].map(()=>[r(),r(),r(),r()]);const m=inst(geo,mat,A.map(()=>({p:[0,0,0]})));const q=new THREE.Object3D();
  m.userData.up=(t)=>{A.forEach((a,i)=>{const f=x=>x-Math.floor(x);const y=f(a[1]-t*o.v/box[1]*(.7+.6*a[3])),x=f(a[0]+t*(o.wx||0)/box[0]+(o.sw||0)*Math.sin(t*2+a[3]*9)),z=f(a[2]+t*(o.wz||0)/box[2]);
    q.position.set((x-.5)*box[0],(y-.5)*box[1],-z*box[2]);q.rotation.set(o.spin?t*3*a[3]:0,o.spin?a[0]*9+t:0,o.rz||0);q.scale.setScalar(o.s?o.s*(.5+a[3]):1);q.updateMatrix();m.setMatrixAt(i,q.matrix);});m.instanceMatrix.needsUpdate=true;m.position.copy(cam.position);};return m;}
// облако из шаров
function clouds(seed,n,mat,f){const r=rng(seed),A=[];for(let i=0;i<n;i++){const c=f(r,i);if(!c)continue;const k=c.n||9;for(let j=0;j<k;j++){const a=r()*PI*2,d=Math.sqrt(r());const q=1-d*.55;A.push({p:[c.p[0]+Math.cos(a)*d*c.s*1.7,c.p[1]+(r()*.5-.1)*c.s*q,c.p[2]+Math.sin(a)*d*c.s],s:[c.s*q*(.55+.4*r()),c.s*q*(.45+.35*r()),c.s*q*(.55+.3*r())]});}}return inst(new THREE.IcosahedronGeometry(1,3),mat,A);}
function terrain(mat,hf,w=260,l=900,nx=70,nz=240,z0=60){const g=new THREE.PlaneGeometry(w,l,nx,nz);g.rotateX(-PI/2);g.translate(0,0,z0-l/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)+Math.sin(i*12.9)*.8;p.setX(i,x);p.setY(i,hf(x,p.getZ(i)));}g.computeVertexNormals();const m=new THREE.Mesh(g,mat);m.frustumCulled=false;return m;}
function yurt(P){const g=new THREE.Group(),a=(geo,m,y)=>{const q=new THREE.Mesh(geo,m);q.position.y=y;g.add(q);return q;};
  a(new THREE.CylinderGeometry(1.5,1.55,1.1,20),P.w,.55);a(new THREE.CylinderGeometry(1.54,1.54,.2,20),P.r,1.03);a(new THREE.CylinderGeometry(.42,1.66,.85,20),P.w,1.55);a(new THREE.CylinderGeometry(.5,.56,.16,20),P.r,1.98);a(new THREE.CylinderGeometry(.24,.3,.12,16),P.d,2.1);
  for(let i=0;i<4;i++){const s=new THREE.Group();s.rotation.y=i*PI/2+PI/4;const b=new THREE.Mesh(new THREE.BoxGeometry(.16,.03,1.45),P.r);b.position.set(0,1.6,1.03);b.rotation.x=.605;s.add(b);g.add(s);}
  const d=new THREE.Mesh(new THREE.BoxGeometry(.6,.9,.1),P.r);d.position.set(0,.45,1.52);g.add(d);return g;}
function baiterek(){const g=new THREE.Group(),w=toon('#e9f2ff','#5a6ab8',{}),gold=toon('#ffd257','#d9791c',{rim:'#fff2b0',th:.3});const N=14;
  for(let i=0;i<N;i++){const a=i/N*PI*2;for(const s of[1,-1]){const pts=[];for(let k=0;k<=14;k++){const u=k/14;const r=u<.62?lerp(2.6,1.15,ss(0,.62,u)):lerp(1.15,5.4,Math.pow((u-.62)/.38,1.7));const b=a+s*u*1.1;pts.push(V(Math.cos(b)*r,u*26,Math.sin(b)*r));}g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),28,.11,4),w));}}
  g.add(new THREE.Mesh(new THREE.CylinderGeometry(.8,.95,24,12).translate(0,12,0),toon('#7fd8ff','#2a3f9a')));const b=new THREE.Mesh(new THREE.IcosahedronGeometry(4.1,3),gold);b.position.y=27;g.add(b);g.userData.gold=gold;return g;}
function city(seed,n,f,mat){const r=rng(seed),A=[];const cs=['#ffffff','#d8d0ff','#c0e0ff','#ffd0f0'];for(let i=0;i<n;i++){const c=f(r,i);A.push({p:[c[0],c[2]/2+(c[4]||0),c[1]],s:[c[3],c[2],c[3]*(.8+.5*r())],c:cs[r()*4|0]});}return inst(new THREE.BoxGeometry(1,1,1),mat,A);}
const S=[];
// ================= 0. внутри юрты, взгляд в шаңырақ
function intro(){const s=new Shot(0,2.0);const yel=toon('#f2a83b','#7c2f1c',{th:.3,L:V(0,-1,.3)}),red=toon('#e2402f','#5c1426',{th:.3,L:V(0,-1,.3)}),fel=toon('#3b1b33','#1d0d24',{L:V(0,-1,.3)});
  const sh=shanyraq(yel,red);sh.scale.setScalar(2.2);sh.position.z=-9;s.add(sh);const N=36,A=[];for(let i=0;i<N;i++){const a=i/N*PI*2;const p=new THREE.Mesh(new THREE.CylinderGeometry(.07,.1,10,6),i%2?red:yel);const h=new THREE.Group();h.rotation.z=a;p.position.set(0,2.35+3.6,-9+3.6);p.rotation.x=PI/4;h.add(p);s.add(h);}
  const c=new THREE.Mesh(new THREE.CylinderGeometry(2.62,11,8.4,48,1,true),fel);c.rotation.x=-PI/2;c.position.z=-9+4.2;c.rotation.x=PI/2;c.scale.y=-1;s.add(c);
  const e=eagle({dk:'#0b0b22',dk2:'#0b0b22',md:'#0b0b22',md2:'#0b0b22',gd:'#0b0b22',gd2:'#0b0b22',rim:'#000'});e.mats.forEach(m=>{m.uniforms.c1.value.set('#0a0a20');m.uniforms.c2.value.set('#0a0a20');m.uniforms.rim.value.set('#000')});s.add(e.root);
  s.t('ЖАҢА ӨМІР',{t:.35,w:.56,y:-.62,d:5,col:'#ffe3a8',side:'#7c2f1c',st:'rise',end:1.75});s.t('BECKTH',{font:'u',t:.75,w:.2,y:-.76,d:5,col:'#28c8c8',side:'#0c4a5c',st:'rise',end:1.75});
  s.up=t=>{setSky({top:'#1a2a7a',mid:'#24389a',hor:'#24389a',gnd:'#1a2a7a',stars:1,sun:V(.06,.09,-1),sunR:.1,sunC:'#fff3cf'});
    const z=lerp(1.2,-.4,ss(0,1.6,t))-Math.pow(clamp((t-1.55)/.45),3)*10.5;look(V(0,0,z),V(0,0,-100),t*.22);sh.visible=true;
    const q=(t-.25)/1.25;e.root.position.set(lerp(-9,9,q),lerp(-4,6.5,q),-19);e.root.rotation.set(PI/2,0,0);e.root.rotation.order='ZYX';e.root.rotation.z=-PI/4-.2;e.root.scale.setScalar(1.7);e.flap(t*9,.35);
    fx.fade=1-ss(0,.5,t);fx.zoom=ss(1.6,2,t)*.5;};
  return s;}
// ================= 1. ЕРТЕҢ ЕРТЕ БІЗДІ
function s1(v){const s=new Shot(2.0,2.93);const e=eagle(v?{rim:'#ff5fb0'}:{rim:'#6f7cff'});s.add(e.root);let sn;
  if(!v){const fog='#5a3f9a';s.add(terrain(toon('#3a3f98','#161a50',{flat:1,fog,fn:30,ff:260}),(x,z)=>noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*4-2));
    s.add(ridge(flat('#3a2f86'),-330,0,75,3));{const r=rng(2),G=[];for(let i=0;i<1500;i++){const x=(r()-.5)*46,z=6-r()*95,y=noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*4-2;G.push({p:[x,y+.2,z],s:[.13,.5+r()*.7,.13],r:[(r()-.5)*.5,0,(r()-.5)*.6],c:['#5a62d0','#7f8af0','#4a4ab0','#c8a0ff'][i%4]});}s.add(inst(new THREE.ConeGeometry(1,1,4),toon('#fff','#8a8ad0',{fog,fn:20,ff:130}),G));
      const pts=[];for(let i=0;i<=40;i++){const z=12-i*5;pts.push([Math.sin(z*.07)*4+1,z]);}const R=[];pts.forEach(([x,z],i)=>{const n=pts[Math.min(40,i+1)],m=pts[Math.max(0,i-1)];const w=1.5;for(const q of[-w,w]){R.push(x+q,Math.max(...[-w,0,w].map(k=>noise2((x+k)*.05,z*.05)*3+Math.pow(Math.abs(x+k)/22,2)*4-2))+.12,z);}});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(R,3));const I=[];for(let i=0;i<40;i++){const a=i*2;I.push(a,a+1,a+2,a+1,a+3,a+2);}g.setIndex(I);const m=new THREE.Mesh(g,flat('#ffd9a0'));m.frustumCulled=false;s.add(m);}s.add(ridge(flat('#6a4aa8'),-420,10,120,8));
    const Y={w:toon('#cfd0ff','#4a4a9c'),r:toon('#f0563c','#7a1c48'),d:flat('#ffcf5a')};[[-11,-34,2],[13,-52,2.2],[-15,-74,2.6],[9,-25,1.5]].forEach(([x,z,k])=>{const y=yurt(Y);y.position.set(x,noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*4-2.2,z);y.scale.setScalar(k);y.rotation.y=-x*.05;s.add(y);});
  }else{const fog='#4a1a78';s.add(new THREE.Mesh(new THREE.PlaneGeometry(400,900).rotateX(-PI/2).translate(0,-9,-400),toon('#2a1a5c','#1a1040',{fog,fn:20,ff:200})));
    s.add(city(5,170,(r,i)=>{const sd=i%2?1:-1,z=-(i/170)*300+20;return[sd*(13+r()*8+(i%3)*9),z,18+r()*42+(i%3)*14,7+r()*4,-10];},toon('#4a35a0','#1c1250',{win:1,fog,fn:40,ff:250,L:V(.6,.5,.4)})));
    sn=s.add(fall(420,3,new THREE.OctahedronGeometry(.07),flat('#fff'),[26,26,34],{v:5,wz:26,sw:.01,s:1}));}
  const c=v?['#fff','#ff2f86']:['#fff4d2','#f0563c'];
  s.t('ЕРТЕҢ',{t:2.0,w:.8,y:.60,d:24,col:c[0],side:c[1],st:v?'swing':'rise'});s.t('ЕРТЕ',{t:2.2,w:.62,y:.24,d:24,col:v?'#35e8ff':'#ffc94a',side:v?'#1c2fa8':c[1],st:v?'swing':'rise'});s.t('БІЗДІ',{t:2.42,w:.72,y:-.13,d:24,col:c[0],side:c[1],st:v?'swing':'rise'});
  s.up=t=>{const a=t-2;setSky(v?{top:'#120a38',mid:'#2c1468',hor:'#c2348a',gnd:'#4a1a78',stars:.6}:{top:'#0d1240',mid:'#27308c',hor:'#e86a7c',gnd:'#5a3f9a',stars:1,sun:V(.3,.45,-1),sunR:.07,sunC:'#fff0c8'});
    const z=-a*34;look(V(Math.sin(a*2)*1.2,3.2-a*.4,z),V(0,4.6,z-20),Math.sin(a*3)*.06);
    e.root.position.set(Math.sin(a*2.4+.6)*.8,2.55-a*.6+(v?.2:0),z-6.6);e.root.rotation.set(.1,Math.sin(a*2)*-.12,-Math.cos(a*2.4+.6)*.35);e.root.scale.setScalar(.92);e.flap(a*13+1,.55);sn&&sn.userData.up(a+3);fx.zoom=.35*Math.exp(-a*8);};
  return s;}
// ================= 2. КҮТЕДІ ЖАҢА КҮН / LIFE
function s2(v){const s=new Shot(2.93,4.63);const e=eagle({rim:v?'#ffb03a':'#fff0b0'});s.add(e.root);let bt,fw=[],sn;const hg=new THREE.Group();s.add(hg);
  const gm=flat(v?'#ffcf4a':'#fff6d6');for(let i=0;i<16;i++){const h=horn(gm,.075);const a=i/16*PI*2;h.position.set(Math.cos(a)*1.14,Math.sin(a)*1.14,0);h.rotation.z=a-PI/2;h.scale.setScalar(.15);hg.add(h);}
  if(!v){s.add(ridge(flat('#0b7f96'),-300,-14,60,5));s.add(ridge(flat('#0a4a72'),-240,-26,56,12));s.add(terrain(toon('#12406e','#0a2450',{flat:1,fog:'#0b7f96',fn:60,ff:240}),(x,z)=>noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*3-8));
    const r=rng(4),st=[],hd=[];for(let i=0;i<420;i++){const x=(r()-.5)*44,z=-r()*70,y=noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*3-8;st.push({p:[x,y+.45,z],s:[.05,1,.05]});hd.push({p:[x,y+1.05,z],s:.34*(.7+r()*.6),c:['#ff3b30','#ffb01f','#ff6a3c'][i%3]});}
    s.add(inst(new THREE.CylinderGeometry(1,1,1,4),flat('#0c6a50'),st));s.add(inst(new THREE.SphereGeometry(1,8,6).scale(.8,1.1,.8),toon('#fff','#b05070'),hd));
  }else{bt=baiterek();bt.scale.setScalar(1.12);bt.position.set(0,-28,-46);s.add(bt);
    s.add(city(8,120,(r,i)=>{const x=(r()-.5)*170;return[x,-70-r()*90,8+r()*26,6+r()*5,-32];},toon('#3a4ab8','#141a58',{win:1,fog:'#2a2a8c',fn:70,ff:220})));
    fw=[[2.95,-9,14,-60,'#ff4f9a','#ffd34a',1],[3.32,10,9,-56,'#3ff0e0','#fff',2],[3.7,-7,-4,-52,'#ffd34a','#ff7a2a',3],[4.12,4,17,-62,'#fff','#ff4f9a',4],[4.14,-12,3,-58,'#7a8cff','#3ff0e0',5]].map(([t,x,y,z,a,b,sd])=>({t,p:V(x,y,z),m:s.add(firework(sd,a,b))}));
    sn=s.add(fall(260,9,new THREE.OctahedronGeometry(.06),flat('#fff'),[24,26,30],{v:3,sw:.01,s:1}));}
  const D=30,k1=v?'#fff':'#0a2450',k2=v?'#c81f6e':'#f6fffb';
  s.t('КҮТЕДІ',{t:2.93,w:.6,y:.72,d:D,col:v?'#5ff0ff':'#fff',side:v?'#1c2fa8':'#0a5a7a',st:'drop',out:4.12});
  s.t('ЖАҢА',{t:3.2,w:.9,y:.31,d:D,col:v?'#ffffff':'#e8332c',side:v?'#c81f6e':'#0a2450',st:'slam',out:4.12});
  s.t('КҮН',{t:3.42,w:.7,y:-.22,d:D,col:v?'#ffd34a':'#fff',side:v?'#a03a10':'#e8332c',st:'slam',out:4.12});
  s.t('LIFE',{font:'u',t:4.1,w:.9,y:.14,d:D,col:'#fff',side:'#000',st:'slam'});s.t('LIFE',{font:'u',t:4.2,w:.9,y:.40,d:D+.6,col:v?'#ff4f9a':'#0a2450',side:'#000',st:'slam'});s.t('LIFE',{font:'u',t:4.3,w:.9,y:-.12,d:D+.6,col:v?'#ff4f9a':'#0a2450',side:'#000',st:'slam'});
  s.up=t=>{const a=t-2.93,L=t>4.11;const R=lerp(.02,.36,back(a*.8))+.02*kickAt(t);
    if(!v)setSky(L?{top:'#e8332c',mid:'#e8332c',hor:'#ff8a3a',gnd:'#0a2450',sun:V(0,.12,-1),sunR:R*1.05,sunC:'#ffc62e',rays:1,rayC:'#f0523a',spin:t*.25}:{top:'#00a7bd',mid:'#19c3cc',hor:'#ffe9b0',gnd:'#0a4a72',sun:V(0,.12,-1),sunR:R,sunC:'#ffc62e',rays:.85,rayC:'#5fdcd8',spin:t*.25});
    else setSky(L?{top:'#ffcc2e',mid:'#ffb020',hor:'#ff7a2a',gnd:'#141a58',rays:1,rayC:'#ffe07a',spin:-t*.25,sun:V(0,.02,-1),sunR:.001,sunC:'#fff'}:{top:'#0c1048',mid:'#1f2a8c',hor:'#6a3ac0',gnd:'#141a58',stars:.8,rays:.5,rayC:'#2f3fb0',spin:-t*.2,sun:V(0,.02,-1),sunR:.001,sunC:'#8a6aff'});
    const z=-a*7;look(V(0,0,z),V(0,v?.8:1.2,z-20),Math.sin(a*2)*.05+(L?.06:0));
    const sun=V(0,.12,-1).normalize().multiplyScalar(200);hg.position.copy(cam.position).add(sun);hg.quaternion.copy(cam.quaternion);hg.rotateZ(-t*.35);hg.scale.setScalar(200*R*1.0);hg.visible=!v;
    if(bt){bt.rotation.y=t*.5;const f=kickAt(t);bt.userData.gold.uniforms.flash.value=f*.35;}
    fw.forEach(f=>{f.p2=f.p.clone();f.p2.z+=z;f.m.userData.up(t-f.t,f.p2);});sn&&sn.userData.up(a+5);
    const rise=outE(a/1.1);e.root.position.set(Math.sin(a*1.7)*.35,lerp(-6,-2.05,rise),z-8);e.root.rotation.set(.55+Math.sin(a*2)*.08,0,Math.sin(a*2.4)*.16);e.root.scale.setScalar(1.12);e.flap(a*8.2+1.2,.6);
    fx.zoom=.4*Math.exp(-a*7)+(L?.3*Math.exp(-(t-4.11)*8):0);fx.flash=.9*Math.exp(-a*13)+(L?.8*Math.exp(-(t-4.11)*14):0);};
  return s;}
// ================= 3. БІРАҚ ОЛ ДА ТЕЗ ӨТЕ КЕТЕДІ — таймлапс
function s3(v){const s=new Shot(4.63,6.08);const e=eagle({rim:'#ffffff'});s.add(e.root);const fogs=[];const M=(a,b,o={})=>{const m=toon(a,b,{fog:'#fff',fn:30,ff:190,...o});fogs.push(m);return m;};
  if(!v){s.add(terrain(M('#e0a040','#a05a30',{flat:1}),(x,z)=>Math.abs(x)<5?-2:noise2(x*.08,z*.08)*3+Math.pow(Math.abs(x)/16,2)*3-2.2,200,900,60,200));
    const w=M('#6a3a2a','#3a1c24'),m=M('#e8f0f4','#6a7a90');const A=[],B=[],C=[];for(let i=0;i<440;i++)A.push({p:[0,-1.75,20-i*2],s:[3.6,.18,.7]});for(let i=0;i<46;i++)for(const x of[-5.6,5.6]){B.push({p:[x,2.6,10-i*19],s:[.26,9.6,.26]});B.push({p:[x,6.6,10-i*19],s:[2.6,.2,.2]});}
    s.add(inst(new THREE.BoxGeometry(1,1,1),w,A));s.add(inst(new THREE.BoxGeometry(1,1,1),w,B));for(const x of[-1.1,1.1])C.push({p:[x,-1.55,-400],s:[.16,.18,900]});for(const x of[-6.7,-4.5,4.5,6.7])C.push({p:[x,6.75,-400],s:[.05,.05,900]});s.add(inst(new THREE.BoxGeometry(1,1,1),m,C));
  }else{s.add(new THREE.Mesh(new THREE.PlaneGeometry(200,1000).rotateX(-PI/2).translate(0,-2,-450),M('#241a4c','#140e34')));
    const L=[],r=rng(8);for(let i=0;i<150;i++){const sd=r()<.5?-1:1;L.push({p:[sd*(2+r()*4.5),-1.6+r()*.4,20-r()*560],s:[.1,.1,6+r()*16],c:sd<0?'#fff0c0':'#ff2a4a'});}s.add(inst(new THREE.BoxGeometry(1,1,1),flat('#fff'),L));
    const A=[];for(let i=0;i<60;i++){const z=10-i*11,c=['#ff2f86','#35e8ff','#ffd34a'][i%3];A.push({p:[-8,4,z],s:[.25,12,.25],c},{p:[8,4,z],s:[.25,12,.25],c},{p:[0,10,z],s:[16.2,.25,.25],c});}s.add(inst(new THREE.BoxGeometry(1,1,1),flat('#fff'),A));
    s.add(city(18,220,(r,i)=>[(i%2?1:-1)*(16+r()*14),20-i*2.7,10+r()*40,7+r()*3,-3],M('#40309c','#181048',{win:1})));}
  const P=v?[['#fff','#ff2f86'],['#ffd34a','#b03a10'],['#35e8ff','#1c2fa8']]:[['#fff','#c8321e'],['#102a5c','#fff'],['#e8332c','#fff']];
  [['БІРАҚ',4.72,5.08,.84,.34],['ОЛ ДА',5.08,5.33,.8,.34],['ТЕЗ',5.33,5.5,.84,.3],['ӨТЕ',5.5,5.65,.84,.3],['КЕТЕДІ',5.65,6.09,.76,.34]].forEach(([w,a,b,k,y],i)=>s.t(w,{t:a,out:b,w:k,y,d:24,col:P[i%3][0],side:P[i%3][1],st:'zip',depth:.3}));
  const pal=[['#1aa6c8','#7fe0dc','#fff2c0'],['#e84a3a','#ff8a3a','#ffd36a'],['#1a1a5c','#4a2a8c','#e0569a'],['#0c1444','#1c2a7c','#3a5ac0'],['#7a4ac0','#ff8a9a','#ffe0a0'],['#1aa6c8','#7fe0dc','#fff2c0']].map(a=>a.map(col));
  s.up=t=>{const a=t-4.63;const ph=clamp(a/1.45)*4.99,i=Math.floor(ph),f=ph-i;const c=[0,1,2].map(j=>pal[i][j].clone().lerp(pal[i+1][j],f));const an=ph*1.9;
    if(!v){setSky({top:c[0],mid:c[1],hor:c[2],gnd:c[2],sun:V(Math.cos(an)*.6,Math.sin(an)*.55+.12,-1),sunR:.07,sunC:'#fff7d8',stars:i==2||i==3?.8:0});fogs.forEach(m=>m.uniforms.fog.value.copy(c[2]));}
    else{setSky({top:'#0c0830',mid:'#20105c',hor:'#e0367a',gnd:'#e0367a',stars:.5});fogs.forEach(m=>m.uniforms.fog.value.set('#a02a80'));}
    const z=-(a*120+a*a*60);look(V(Math.sin(a*5)*.5,1.5,z),V(0,2.9,z-20),Math.sin(a*5)*.1);
    e.root.position.set(Math.sin(a*4)*.7,.05+Math.sin(a*7)*.2,z-6.2);e.root.rotation.set(-.05,0,Math.sin(a*4+1.3)*.6);e.root.scale.setScalar(.85);e.flap(1.4,.25,.55+.1*Math.sin(a*20));
    fx.zoom=.1+.5*Math.exp(-a*8);fx.shake=.5;fx.flash=.5*Math.exp(-a*14);};
  return s;}
// ================= 4. САҒАТҚА ҚАРАМАЙ — циферблат
function s4(v){const s=new Shot(6.08,7.33);const e=eagle({rim:'#fff0c0',L:V(.3,.5,1)});s.add(e.root);const root=new THREE.Group();s.add(root);const L=V(-.5,.6,.8);const wed=[];const r=rng(3);
  const f1=v?['#1c2468','#10164a']:['#2fae7a','#1c8a66'],f2=v?['#242e80','#161d5c']:['#3cc48a','#249a72'];const Y={w:toon('#fff6e0','#d8a67a',{L}),r:toon('#e8332c','#8c1c3a',{L}),d:flat('#3a1424')};const gold=toon('#ffd257','#c0661c',{L}),wh=toon('#fff','#9aa0e0',{L}),gf=flat('#ffd257'),cf=flat('#fff3cf');
  for(let i=0;i<12;i++){const g=new THREE.Group();const a0=PI/2-i*PI/6;const sh=new THREE.Shape();sh.moveTo(0,0);sh.absarc(0,0,v?13.6:40,a0-PI/12,a0+PI/12,false);sh.lineTo(0,0);g.add(new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:.8,bevelEnabled:false,curveSegments:8}).translate(0,0,-.8),toon(...(i%2?f1:f2),{L})));
    const c=Math.cos(a0),q=Math.sin(a0);if(!v){const y=yurt(Y);const o=new THREE.Group();y.rotation.x=PI/2-.75;o.add(y);o.position.set(c*11.4,q*11.4,0);o.scale.setScalar(i%3?1.05:1.5);g.add(o);const h=horn(cf,.09);h.position.set(c*7.4,q*7.4,.1);h.rotation.z=a0-PI/2;h.scale.setScalar(1.05);g.add(h);}
    else{const b=new THREE.Mesh(new THREE.BoxGeometry(i%3?.4:.9,i%3?1.5:2.6,.5),i%3?wh:gold);b.position.set(c*11.4,q*11.4,.3);b.rotation.z=a0-PI/2;g.add(b);const h=horn(gf,.08);h.position.set(c*7.6,q*7.6,.1);h.rotation.z=a0-PI/2;h.scale.setScalar(1);g.add(h);
      const rm=new THREE.Mesh(new THREE.TorusGeometry(13.6,.5,8,8,PI/6),gold);rm.rotation.z=a0-PI/12;g.add(rm);}
    root.add(g);wed.push({g,c,q,sp:16+r()*16,rx:(r()-.5)*7,ry:(r()-.5)*7,z:r()*26});}
  const hand=(l,w,m)=>{const g=new THREE.Shape();g.moveTo(-w,-1.6);g.lineTo(-w*1.3,l*.72);g.lineTo(0,l);g.lineTo(w*1.3,l*.72);g.lineTo(w,-1.6);const q=new THREE.Mesh(new THREE.ExtrudeGeometry(g,{depth:.35,bevelEnabled:false}),m);q.position.z=.7;root.add(q);return q;};
  const hm=hand(9.6,.28,v?wh:toon('#fff6e0','#d8a67a',{L})),hh=hand(6.2,.42,v?toon('#ff3f8c','#8c1c5a',{L}):toon('#e8332c','#8c1c3a',{L}));const hub=new THREE.Mesh(new THREE.CylinderGeometry(.8,.8,.7,20).rotateX(PI/2),gold);hub.position.z=1;root.add(hub);
  const w1=s.t('САҒАТҚА',{t:6.15,w:.88,y:.70,d:20,col:v?'#fff':'#fff6e0',side:v?'#ff3f8c':'#c8321e',st:'rise'}),w2=s.t('ҚАРАМАЙ',{t:6.42,w:.88,y:-.62,d:20,col:v?'#ffd257':'#ffd23f',side:v?'#8c1c5a':'#c8321e',st:'slam'});
  s.up=t=>{const a=t-6.08,b=Math.max(0,t-6.84);setSky(v?{top:'#0a0a30',mid:'#1a1258',hor:'#5a2a9c',gnd:'#1a1258',stars:1,sun:V(0,0,-1),sunR:.001,sunC:'#a06aff'}:{top:'#ffc62e',mid:'#ffc62e',hor:'#ffc62e',gnd:'#ffc62e',rays:1,rayC:'#ffd968',sun:V(0,0,-1),spin:t*.3,sunR:.001,sunC:'#fff'});
    look(V(0,0,31-a*3.5),V(0,0,0),.12-a*.16);root.rotation.set(-.32+a*.2,.22-a*.3,0);
    const sp=Math.pow(a,2.2)*(v?-14:14)*1.0;hm.rotation.z=-sp-(v?.5:0);hh.rotation.z=-sp/6+(v?.2:1);
    for(const w of wed){const u=b*1.0;w.g.position.set(w.c*w.sp*u,w.q*w.sp*u,w.z*u*1.4);w.g.rotation.set(w.rx*u,w.ry*u,0);}
    hm.position.set(b*18,b*16,.7+b*30);hh.position.set(-b*20,b*9,.7+b*26);hm.rotation.y=b*9;hh.rotation.x=b*8;hub.visible=b<=0;
    if(b<=0){const g=PI/2-sp*.35-1.2;const rr=5.2;e.root.position.set(Math.cos(g)*rr,Math.sin(g)*rr,6);e.root.rotation.set(PI/2,0,0);e.root.rotation.order='ZXY';e.root.rotation.z=g-PI;e.root.scale.setScalar(1.9);e.root.visible=true;}
    else{const u=b/.48;e.root.rotation.order='XYZ';e.root.position.set(0,lerp(-4,1,u),lerp(-12,23,u*u));e.root.rotation.set(.25,PI,Math.sin(u*5)*.4);e.root.scale.setScalar(2.4);}
    e.flap(t*14,.55);fx.zoom=.3*Math.exp(-a*8)+(b>0?.5*Math.exp(-b*6):0);fx.flash=.8*Math.exp(-a*13)+(b>0?.6*Math.exp(-b*13):0);};
  return s;}
// ================= 5. облака: радость / печаль
function s5(v){const s=new Shot(7.33,10.27);const e=eagle({rim:v?'#5fffd0':'#fff0d0'});s.add(e.root);const fogs=[];const cm=toon(v?'#8fb8ff':'#fff3ee',v?'#2f3aa8':'#f08aa0',{fog:v?'#3a2f9c':'#ffc9b0',fn:60,ff:260,th:.42,L:V(-.4,.8,.1)});
  s.add(clouds(4,190,cm,(r,i)=>{const z=20-r()*250;return{p:[(r()-.5)*(50+Math.abs(z)*.7),-7-r()*3,z],s:4+r()*4.5,n:10};}));
  s.add(clouds(9,16,cm,(r,i)=>({p:[(i%2?1:-1)*(15+r()*16),2+r()*18,-30-i*13],s:3.5+r()*3,n:12})));
  if(v)s.add(city(2,26,(r,i)=>[(i%2?1:-1)*(7+r()*20),-20-i*8,20+r()*13,5+r()*3,-20],toon('#5a48c0','#241a70',{win:1,fog:'#3a2f9c',fn:60,ff:260})));
  const cols=v?['#ffd34a','#ff4f9a','#3ff0e0','#fff']:['#ff3b30','#ffb01f','#fff','#19c3cc'];const pg=new THREE.CircleGeometry(1,6).scale(.6,1,1);const b1=s.add(burst(420,7,cols,pg,{sp:17,s:.34,g:5}));
  const fw=v?[[8.62,-8,10,-46,'#ffd34a','#fff',11],[8.85,9,14,-50,'#ff4f9a','#ffd34a',12],[9.05,0,19,-52,'#3ff0e0','#fff',13]].map(([t,x,y,z,a,b,sd])=>({t,p:V(x,y,z),m:s.add(firework(sd,a,b))})):[];
  const rn=v?s.add(fall(700,5,new THREE.OctahedronGeometry(.075),flat('#e8f0ff'),[22,26,26],{v:16,wx:26,s:1})):s.add(fall(520,5,new THREE.BoxGeometry(.03,1.5,.03),flat('#b8c8ff'),[22,26,26],{v:52,wx:9,rz:.17}));
  const bolt=new THREE.Group();s.add(bolt);{const r=rng(12);const bm=flat('#fff');for(let k=0;k<3;k++){let p=V((k-1)*9+2,26,-60);for(let i=0;i<13;i++){const q=p.clone().add(V((r()-.5)*5,-2.9,0));const m=new THREE.Mesh(new THREE.CylinderGeometry(.16,.2,p.distanceTo(q),5),bm);m.position.copy(p).add(q).multiplyScalar(.5);m.quaternion.setFromUnitVectors(V(0,1,0),p.clone().sub(q).normalize());bolt.add(m);p=q;}}}
  const c=v?['#fff','#3a2fd0']:['#fff','#e0566a'];
  s.t('БІЗДІ',{t:7.36,w:.56,x:-.24,y:.74,d:26,col:c[0],side:c[1],st:'drop',out:8.62});s.t('ӘЛІ',{t:7.65,w:.38,x:.42,y:.46,d:26,col:v?'#5fffd0':'#ffe14a',side:v?'#0c5a7a':'#d8501e',st:'drop',out:8.62});
  s.t('ТАЛАЙ',{t:7.95,w:.84,y:.12,d:26,col:v?'#fff':'#3a2f9c',side:v?'#3a2fd0':'#fff',st:'slam',out:8.62});s.t('КҮТЕДІ',{t:8.26,w:.62,y:-.2,d:24,col:v?'#5fffd0':'#e8332c',side:v?'#0c5a7a':'#fff',st:'rise',out:8.62});
  s.t('ЖАҢА',{t:8.62,w:.6,y:.66,d:26,col:v?'#fff':'#0a2450',side:v?'#c81f6e':'#fff',st:'slam',out:9.27});s.t('ҚУАНЫШ',{t:8.84,w:.92,y:.27,d:26,col:v?'#ffd34a':'#e8332c',side:v?'#c81f6e':'#fff',st:'swing',out:9.27});
  s.t('ЖАҢА',{t:9.27,w:.5,y:.64,d:26,col:'#8fa0e0',side:'#141a48',st:'drop',end:9.85,endSt:'fall'});s.t('ҚАЙҒЫ',{t:9.45,w:.88,y:.24,d:26,col:'#dfe8ff',side:'#141a48',st:'drop',end:9.92,endSt:'fall'});
  s.up=t=>{const a=t-7.33,J=t>=8.62&&t<9.27,G=t>=9.27;
    if(G)setSky({top:'#0c1034',mid:'#1c2458',hor:'#4a5a94',gnd:'#1c2458'});else if(J)setSky(v?{top:'#5a1a9c',mid:'#c8307c',hor:'#ffb04a',gnd:'#ff7a5a',rays:.6,rayC:'#ff6a9a',spin:t*.4,sun:V(0,.1,-1),sunR:.001,sunC:'#ffd34a'}:{top:'#ffb81f',mid:'#ffc93f',hor:'#fff0b0',gnd:'#ffd98a',rays:1,rayC:'#ffe07a',spin:t*.4,sun:V(0,.1,-1),sunR:.16,sunC:'#fffbe8'});
    else setSky(v?{top:'#0a0a38',mid:'#1a1a6c',hor:'#5a4ad0',gnd:'#3a2f9c',stars:.9,aur:.8,sun:V(.22,.42,-1),sunR:.09,sunC:'#eaf6ff'}:{top:'#5a7ae0',mid:'#a89af0',hor:'#ffd0b8',gnd:'#ffc9b0',sun:V(.2,.16,-1),sunR:.12,sunC:'#fff6dc'});
    const U=cm.uniforms;if(G){U.c1.value.set('#6a7ab8');U.c2.value.set('#1c2458');U.fog.value.set('#4a5a94');}else if(J){U.c1.value.set(v?'#ffd0b0':'#fffbe8');U.c2.value.set(v?'#e0407c':'#ffa03a');U.fog.value.set(v?'#ff9a5a':'#ffe9a0');}else{U.c1.value.set(v?'#8fb8ff':'#fff3ee');U.c2.value.set(v?'#2f3aa8':'#f08aa0');U.fog.value.set(v?'#5a4ad0':'#ffc9b0');}
    const z=-a*16;look(V(Math.sin(a*1.4)*1.5,1+Math.sin(a*1.9)*.4,z),V(0,3.2,z-20),Math.sin(a*1.6)*.07+(G?.1*Math.sin(t*9):0));
    const up=outE(a/.9);let ex=Math.sin(a*2)*.9,ey=lerp(-7,-1.1,up),roll=Math.cos(a*2)*-.3,ph=a*8,px=.35*(1-up)+.12;
    if(J){const u=(t-8.62)/.65;roll=ss(0,1,u)*PI*2;ey+=Math.sin(u*PI)*.9;}if(G){const u=t-9.27;ey+=-.5*ss(0,.8,u)+Math.sin(t*17)*.09;ex+=Math.sin(t*6)*.5;roll=Math.sin(t*8)*.45;ph=t*17;px=-.12;}
    e.root.position.set(ex,ey+1,z-7.4);e.root.rotation.set(px,0,roll);e.root.scale.setScalar(1);e.flap(ph,G?.75:.5);
    b1.visible=J;if(J)b1.userData.up(t-8.62+.03,V(0,-4,z-15));fw.forEach(f=>{const p=f.p.clone();p.z+=z;f.m.userData.up(J?t-f.t:-1,p);});
    rn.visible=G;if(G)rn.userData.up(t);bolt.visible=!v&&((t>9.57&&t<9.72)||(t>10.09&&t<10.2));bolt.position.set(t>10?5:0,0,z);
    e.mats.forEach(m=>m.uniforms.flash.value=0);
    fx.zoom=.3*Math.exp(-a*8)+(J?.4*Math.exp(-(t-8.62)*8):0)+(G?.3*Math.exp(-(t-9.27)*8):0);fx.flash=.7*Math.exp(-a*13)+(J?.8*Math.exp(-(t-8.62)*13):0)+(G&&t>9.57?.7*Math.exp(-(t-9.57)*12):0)+(t>10.09?.6*Math.exp(-(t-10.09)*12):0);fx.shake=G?.45:0;};
  return s;}
// ================= 6. ҰМТЫЛАЙЫҚ ЖАРЫҚ ЖАҚҚА, БРАТ
function s6(v){const s=new Shot(10.27,11.7);const n=v?9:2,E=[];for(let i=0;i<n;i++){const e=eagle(i==1?{rim:'#fff6d0',dk:'#e8dcc8',dk2:'#8a7a94',md:'#fffaf0',md2:'#b0a0b0',gd:'#ffd45a',gd2:'#d08a2a'}:{rim:'#ffe08a'});s.add(e.root);E.push(e);}
  const cm=toon(v?'#a48cff':'#7a8ae0',v?'#2a1660':'#1a1f5c',{fog:v?'#ffd0e8':'#ffeec0',fn:20,ff:120,th:.5,L:V(0,.9,.3)});
  s.add(clouds(6,150,cm,(r,i)=>{const a=r()*PI*2,R=11+r()*6;return{p:[Math.cos(a)*R,-10+i*1.05,Math.sin(a)*R],s:3+r()*2.5,n:8};}));
  const st=[];{const r=rng(5);for(let i=0;i<150;i++){const a=r()*PI*2,R=3+r()*5.5;st.push({p:[Math.cos(a)*R,r()*150-5,Math.sin(a)*R],s:[.035,2+r()*5,.035],c:['#fff','#ffe08a',v?'#ff8ac8':'#8fe8ff'][i%3]});}}s.add(inst(new THREE.BoxGeometry(1,1,1),flat('#fff'),st));
  const k=v?['#fff','#ff3f8c']:['#fff','#e8332c'];
  s.t('ҰМТЫЛАЙЫҚ',{t:10.3,w:.92,y:.68,d:14,col:k[0],side:k[1],st:'rise',out:11.43});s.t('ЖАРЫҚ',{t:10.72,w:.82,y:.37,d:14,col:'#ffd23f',side:'#d8501e',st:'swing',out:11.43});s.t('ЖАҚҚА',{t:11.1,w:.82,y:-.02,d:14,col:k[0],side:k[1],st:'swing',out:11.43});
  s.t('БРАТ!',{t:11.43,w:.92,y:.42,d:14,col:v?'#fff':'#ffd23f',side:v?'#ff3f8c':'#e8332c',st:'slam'});
  s.up=t=>{const a=t-10.27;setSky({top:v?'#ffe0f0':'#fff6d8',mid:v?'#c86ac8':'#e8b070',hor:v?'#3a1c80':'#2a2f7c',gnd:v?'#2a1660':'#1a1f5c',sun:V(0,1,-.12),sunR:.2+a*.08,sunC:'#fffdf2',rays:.5,rayC:'#fff',spin:t*.6});
    const y=a*30+a*a*22;cam.up.set(0,0,1);cam.position.set(Math.sin(a*2)*.6,y,2.4);cam.up.set(0,0,-1);cam.lookAt(0,y+20,-3.4);cam.rotateZ(Math.sin(a*1.4)*.25);
    const sw=back(clamp((t-11.42)*1.6,0,2));E.forEach((e,i)=>{const r=e.root;let x=0,z=0,d=0;if(i==0){x=lerp(0,-1.05,ss(11.35,11.6,t));z=1.6;}else if(i==1){x=lerp(8,1.15,sw);z=lerp(4,1.2,sw);d=.6;}else{const q=ss(10.6,11.3,t);const k=i-1,sd=i%2?1:-1;x=sd*(1.1+Math.ceil(k/2)*.95)*1.15+sd*(1-q)*9;z=2.3+Math.ceil(k/2)*.5;d=3+Math.ceil(k/2)*1.7;}
      r.position.set(x+Math.sin(t*3+i)*.12,y+7.2+d,z+Math.cos(t*4+i)*.1+.55);r.rotation.set(PI/2-.55,0,0);r.rotation.order='XYZ';r.rotation.y=0;r.rotation.z=(i==1?(1-clamp(sw))*1.2:0)+Math.sin(t*3+i)*.15;r.scale.setScalar(i>1?.62:.88);e.flap(t*13+i*1.3,.6);});
    fx.zoom=.08+.35*Math.exp(-a*8)+(t>11.43?.4*Math.exp(-(t-11.43)*8):0);fx.flash=.6*Math.exp(-a*13)+(t>11.43?.6*Math.exp(-(t-11.43)*14):0);fx.shake=.2;};
  return s;}
// ================= 7. БІЗ ДЕ ЖАҢАРАЙЫҚ — сквозь шаңырақ
function s7(v){const s=new Shot(11.65,12.907);const E=[eagle({rim:'#fff'}),eagle({rim:'#fff',dk:'#e8dcc8',dk2:'#8a7a94',md:'#fffaf0',md2:'#b0a0b0',gd:'#ffd45a',gd2:'#d08a2a'})];E.forEach(e=>s.add(e.root));
  const rg=[];for(let i=0;i<7;i++){const c=v?[['#ff4f9a','#7a1c6a'],['#4a7aff','#24189a']]:[['#ffc62e','#d8641c'],['#0b8fa8','#0a4a72']];const g=i==0?shanyraq(toon(...c[0],{L:V(-.3,.7,.8)}),toon(...c[1],{L:V(-.3,.7,.8)})):new THREE.Group();
    const h=toon(...c[i%2],{L:V(-.3,.7,.8)});if(i){g.add(new THREE.Mesh(new THREE.TorusGeometry(1.1,.05,6,64),h));for(let k=0;k<16;k++){const q=horn(h,.1);const a=k/16*PI*2;q.position.set(Math.cos(a)*1.32,Math.sin(a)*1.32,0);q.rotation.z=a-PI/2;q.scale.setScalar(.17);g.add(q);}}
    g.scale.setScalar(i==0?7:6.4+i*.25);g.position.z=-34-(i?0:0)+(i?(i-1)*-13+16:-62);s.add(g);rg.push(g);}
  const c=v?['#fff','#c81f6e']:['#e8332c','#fff'];s.t('БІЗ ДЕ',{t:11.71,w:.6,y:.6,d:10,col:c[0],side:c[1],st:'drop',fly:12.62});const w=s.t('ЖАҢАРАЙЫҚ',{t:12.05,w:.88,y:.27,d:10,col:v?'#ffe14a':'#0a2450',side:v?'#c81f6e':'#fff',st:'slam',fly:12.62});
  const b=s.add(burst(320,17,v?['#ffd34a','#ff4f9a','#3ff0e0','#fff']:['#ff3b30','#ffb01f','#19c3cc','#fff'],new THREE.CircleGeometry(1,5).scale(.6,1,1),{sp:12,s:.22,g:3}));
  s.up=t=>{const a=t-11.7,k=Math.max(0,t-12.3);setSky(v?{top:'#2a0f6c',mid:'#6a1f9c',hor:'#ff6a8a',gnd:'#6a1f9c',rays:.7,rayC:'#8a2fb0',spin:t*.7,sun:V(0,.0,-1),sunR:.1+k*.3,sunC:'#fff0c0',stars:.6}:{top:'#19c3cc',mid:'#4fd8d8',hor:'#c8f4e8',gnd:'#4fd8d8',rays:1,rayC:'#a8f0e4',spin:t*.7,sun:V(0,0,-1),sunR:.12+k*.3,sunC:'#fffbe0'});
    const z=-a*26-k*k*70;look(V(Math.sin(a*3)*.4,0,z),V(0,0,z-20),a*.3);rg.forEach((g,i)=>g.rotation.z=(i%2?1:-1)*t*.6);
    E.forEach((e,i)=>{const sd=i?1:-1;const q=a*3.2;e.root.position.set(Math.cos(q)*sd*1.35,Math.sin(q)*sd*.55-1.7,z-7.4-k*4);e.root.rotation.set(.1,0,sd*-.25+Math.sin(q)*.3);e.root.scale.setScalar(.72);e.flap(t*12+i,.55);});
    b.visible=k>0;if(k>0)b.userData.up(k+.02,V(0,-2,z-13));fx.zoom=.05+.55*Math.exp(-a*8)+(k>0?.4*Math.exp(-k*7):0);fx.flash=.7*Math.exp(-a*13)+(k>0?.5*Math.exp(-k*13):0)+ss(12.72,12.9,t)*(v?0:1);};
  return s;}
// ================= 8. финал 2027
function fin(){const s=new Shot(23.72,99);const E=[0,1,2].map(i=>{const e=eagle({rim:'#ffd98a'});s.add(e.root);return e;});
  s.add(ridge(flat('#1c1a5c'),-300,-30,60,5));s.add(ridge(flat('#120f40'),-200,-34,44,2));s.add(terrain(toon('#3a3f98','#161a50',{flat:1,fog:'#1c1a5c',fn:30,ff:170}),(x,z)=>noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*3-9));
  const Y={w:toon('#e8e4ff','#5a5ab0'),r:toon('#f0563c','#7a1c48'),d:flat('#ffcf5a')};[[-8,-34,2],[8.5,-40,2.4],[0,-52,2.6]].forEach(([x,z,k])=>{const y=yurt(Y);y.position.set(x,noise2(x*.05,z*.05)*3+Math.pow(Math.abs(x)/22,2)*3-9.2,z);y.scale.setScalar(k);s.add(y);});
  const fw=[[23.74,0,15,-62,'#ffd34a','#fff',21,15],[23.95,-11,8,-58,'#ff4f9a','#ffd34a',22,9],[24.1,11,6,-58,'#3ff0e0','#fff',23,9],[24.3,-6,20,-60,'#ff7a2a','#ffd34a',24,10],[24.42,8,20,-60,'#7a8cff','#fff',25,10]].map(([t,x,y,z,a,b,sd,R])=>({t,p:V(x,y,z),m:s.add(firework(sd,a,b,150,R))}));
  const sn=s.add(fall(260,9,new THREE.OctahedronGeometry(.06),flat('#fff'),[24,26,30],{v:2.4,sw:.01,s:1}));
  s.t('2027',{t:23.72,w:.86,y:.3,d:30,col:'#ffd34a',side:'#e8332c',st:'slam',depth:.22});s.t('ЖАҢА ЖЫЛ',{t:23.95,w:.7,y:-.1,d:30,col:'#fff',side:'#e8332c',st:'rise'});s.t('ҚҰТТЫ БОЛСЫН!',{t:24.1,w:.7,y:-.28,d:30,col:'#5ff0ff',side:'#1c2fa8',st:'rise'});
  s.up=t=>{const a=t-23.72;setSky({top:'#0a0a38',mid:'#1f1a78',hor:'#c8408a',gnd:'#1c1a5c',stars:1,aur:.35});look(V(0,0,-a*2),V(0,3,-20-a*2),0);fw.forEach(f=>f.m.userData.up(t-f.t,f.p));sn.userData.up(t);
    E.forEach((e,i)=>{e.root.position.set((i-1)*2.6*(1+a*.2),-3.6-(i==1?0:.5)+a*.6,-11-a*6+(i==1?-1.5:0));e.root.rotation.set(.25,0,(i-1)*-.18);e.root.scale.setScalar(.8);e.flap(t*9+i,.5);});
    fx.flash=Math.exp(-a*8);fx.zoom=.5*Math.exp(-a*6);fx.fade=ss(24.75,25,t);};
  return s;}
const DEF=[[0,2.0,intro,0,0]];for(const v of[0,1]){const o=v*OFF;[[2.0,2.93,s1],[2.93,4.63,s2],[4.63,6.08,s3],[6.08,7.33,s4],[7.33,10.27,s5],[10.27,11.70,s6],[11.70,v?23.72-OFF:12.907,s7]].forEach(([a,b,f])=>DEF.push([a+o,b+o,f,v,o]));}DEF.push([23.72,99,fin,0,0]);
// ---------- постобработка
let rtA,rtS,rtB1,rtB2,Q,qs,qc,mAcc,mBlur,mPost;
const VS=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
function post(){const T=THREE.HalfFloatType;const mk=(w,h,d,t)=>new THREE.WebGLRenderTarget(w,h,{type:t||T,depthBuffer:d});rtS=mk(W,H,true,THREE.UnsignedByteType);rtA=mk(W,H,false);rtB1=mk(W>>2,H>>2,false);rtB2=mk(W>>2,H>>2,false);
  qs=new THREE.Scene();qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);Q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));Q.frustumCulled=false;qs.add(Q);const M=(f,u,o={})=>new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false,...o});
  mAcc=M(`varying vec2 u;uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(texture2D(a,u).rgb*k,1.);}`,{a:{value:null},k:{value:1}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,transparent:true});
  mBlur=M(`varying vec2 u;uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-8;i<=8;i++){float g=exp(-float(i*i)/28.);vec3 s=texture2D(a,u+d*float(i)).rgb;s*=mix(1.,smoothstep(.72,1.,max(s.r,max(s.g,s.b))),th);c+=s*g;w+=g;}gl_FragColor=vec4(c/w,1.);}`,{a:{value:null},d:{value:new THREE.Vector2()},th:{value:1}});
  mPost=M(`varying vec2 u;uniform sampler2D a,b;uniform float zoom,flash,fade,ca,seed;uniform vec3 fc;uniform vec2 res,sh;
   float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
   vec3 S(vec2 p){vec2 d=(p-.5);float k=ca*dot(d,d);return vec3(texture2D(a,p+d*k).r,texture2D(a,p).g,texture2D(a,p-d*k).b);}
   void main(){vec2 p=u+sh;vec3 c;if(zoom>.01){c=vec3(0.);float j=h(u*res);for(int i=0;i<10;i++){float t=(float(i)+j)/10.;c+=S(.5+(p-.5)*(1.-t*zoom*.22*smoothstep(.02,.45,length((p-.5)*vec2(.7,1.)))));}c/=10.;}else c=S(p);
   vec3 bl=texture2D(b,p).rgb;c=1.-(1.-min(c,1.))*(1.-bl*.26);
   float l=dot(c,vec3(.3,.59,.11));vec2 q=mat2(.707,-.707,.707,.707)*(u*res)/7.;float dt=length(fract(q)-.5);c*=1.-.14*smoothstep(.5,.08,l)*step(dt,.36);c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,1.12);c=mix(c,c*c*(3.-2.*c),.35)*1.04;
   float g=h(u*res+seed)+h(u*res*.5+seed*1.7)-1.;c+=g*.035;vec2 v=u-.5;c*=1.-.32*pow(dot(v,v)*1.7,1.5);
   c=mix(c,fc,clamp(flash,0.,1.));c*=1.-fade;gl_FragColor=vec4(c,1.);}`,{a:{value:null},b:{value:null},zoom:{value:0},flash:{value:0},fade:{value:0},ca:{value:.02},seed:{value:0},fc:{value:col('#fff8e8')},res:{value:new THREE.Vector2(W,H)},sh:{value:new THREE.Vector2()}});}
const pass=(m,t)=>{Q.material=m;R.setRenderTarget(t);R.render(qs,qc);};
let cur=null,curI=-1;
function shotAt(t){let i=DEF.findIndex(d=>t<d[1]);if(i<0)i=DEF.length-1;if(i!==curI){cur=DEF[i][2](DEF[i][3]);curI=i;}return[cur,DEF[i][4]];}
const base={flash:0,zoom:0,fade:0,shake:0};
window.frame=(t,N=5,shut=.5,fps=30)=>{const i0=DEF.findIndex(d=>t<d[1]);R.autoClear=false;R.setRenderTarget(rtA);R.setClearColor(0,1);R.clear();let f0;
  for(let k=0;k<N;k++){let tt=t+(k/N)*shut/fps;tt=Math.min(tt,DEF[i0][1]-1e-4);const[s,o]=shotAt(tt);const ct=tt-o;Object.assign(fx,base);cam.fov=60;s.up(ct);
    const kk=kickAt(tt);cam.fov=60-kk*3.2;const jx=((k*.618+.31)%1)-.5,jy=((k*.382+.17)%1)-.5;cam.setViewOffset(W,H,jx,jy,W,H);cam.updateProjectionMatrix();
    s.hudUp(ct);cam.updateMatrixWorld(true);const U=skyMat.uniforms;U.iv.value.copy(cam.matrixWorld);U.ip.value.copy(cam.projectionMatrixInverse);U.time.value=tt;
    R.setRenderTarget(rtS);R.setClearColor(0,1);R.clear();R.render(s.s,cam);mAcc.uniforms.a.value=rtS.texture;mAcc.uniforms.k.value=1/N;pass(mAcc,rtA);if(!f0)f0={...fx,kk};}
  mBlur.uniforms.a.value=rtA.texture;mBlur.uniforms.th.value=1;mBlur.uniforms.d.value.set(5.5/W,0);pass(mBlur,rtB1);mBlur.uniforms.a.value=rtB1.texture;mBlur.uniforms.th.value=0;mBlur.uniforms.d.value.set(0,5.5/H);pass(mBlur,rtB2);
  const u=mPost.uniforms;u.a.value=rtA.texture;u.b.value=rtB2.texture;u.zoom.value=f0.zoom;u.flash.value=f0.flash;u.fade.value=f0.fade;u.ca.value=.012+f0.kk*.07;u.seed.value=(t*91.7)%13;const am=f0.shake*.006+f0.kk*.005;u.sh.value.set(Math.sin(t*71)*am,Math.cos(t*83)*am*.7);
  pass(mPost,null);};
window.grab=(q=.95)=>document.getElementById('c').toDataURL('image/jpeg',q);
window.boot=async(sc=1)=>{W=W0*sc;H=H0*sc;const c=document.getElementById('c');R=new THREE.WebGLRenderer({canvas:c,preserveDrawingBuffer:true,antialias:false});R.outputColorSpace=THREE.LinearSRGBColorSpace;R.setPixelRatio(1);R.setSize(W,H);post();await loadFonts();kicks=await(await fetch('out/kicks.json')).json();};
