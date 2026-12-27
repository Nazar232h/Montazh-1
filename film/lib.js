// ---------- mini ink/cel drawing engine ----------
const W=1440,H=1080,FPS=24;
let C,BOIL=0,CNT=0,LW=3.4;
const TAU=Math.PI*2,INK='#0b0b16';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t;
const seg=(t,a,b)=>clamp((t-a)/(b-a));
const eo=t=>1-Math.pow(1-t,3),ei=t=>t*t*t,eio=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
const back=t=>{const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const rr=(n,a,b)=>a+(b-a)*hash(n);
function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const cache={};
function layer(key,w,h,fn){if(!cache[key]){const c=mk(w,h),o=C,b=BOIL;C=c.getContext('2d');C.lineJoin=C.lineCap='round';BOIL=0;fn();C=o;BOIL=b;cache[key]=c}return cache[key]}
function at(x,y,s,r,fn,sy){C.save();C.translate(x,y);if(r)C.rotate(r);C.scale(s,sy===undefined?s:sy);fn();C.restore()}
function scr(){const m=C.getTransform();return Math.sqrt(Math.abs(m.a*m.d-m.b*m.c))||1}
// Catmull-Rom; a point with 3rd element =1 is a hard corner
function smooth(p,closed=true,k=9){const n=p.length,o=[];const g=i=>closed?p[(i+n)%n]:p[clamp(i,0,n-1)];
 for(let i=0;i<(closed?n:n-1);i++){const a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);
  const t1=b[2]?[0,0]:[(c[0]-a[0])/2,(c[1]-a[1])/2],t2=c[2]?[0,0]:[(d[0]-b[0])/2,(d[1]-b[1])/2];
  for(let j=0;j<k;j++){const t=j/k,u=t*t,v=u*t,h1=2*v-3*u+1,h2=v-2*u+t,h3=-2*v+3*u,h4=v-u;
   o.push([h1*b[0]+h2*t1[0]+h3*c[0]+h4*t2[0],h1*b[1]+h2*t1[1]+h3*c[1]+h4*t2[1]])}}
 if(!closed)o.push(p[n-1]);return o}
function wob(p){CNT++;const j=.9/scr();return p.map((q,i)=>[q[0]+(hash(CNT*31+i*7+BOIL*101)-.5)*2*j,q[1]+(hash(CNT*37+i*13+BOIL*57)-.5)*2*j,q[2]])}
function P(poly,closed=true){const a=new Path2D();poly.forEach((q,i)=>i?a.lineTo(q[0],q[1]):a.moveTo(q[0],q[1]));if(closed)a.closePath();return a}
function inkline(poly,closed,w,col=INK){w=(w||LW)/Math.pow(scr(),.8);C.strokeStyle=col;C.lineCap='round';const n=poly.length,s0=CNT*1.7;
 if(!closed){if(n<2)return;const A=[],B=[];for(let i=0;i<n;i++){const p=poly[Math.max(0,i-1)],q=poly[Math.min(n-1,i+1)],l=Math.hypot(q[0]-p[0],q[1]-p[1])||1,h=w*.5*(.16+.92*Math.pow(Math.sin(Math.PI*clamp((i+.3)/(n-.4))),.7)),nx=-(q[1]-p[1])/l*h,ny=(q[0]-p[0])/l*h;A.push([poly[i][0]+nx,poly[i][1]+ny]);B.push([poly[i][0]-nx,poly[i][1]-ny])}C.fillStyle=col;C.fill(P(A.concat(B.reverse())));return}
 for(let i=0;i<n;i+=2){const a=poly[i],b=poly[(i+1)%n],c=poly[(i+2)%n],q=.72+.38*Math.sin(i/n*TAU*2+s0);
  C.lineWidth=w*q;C.beginPath();C.moveTo(a[0],a[1]);C.lineTo(b[0],b[1]);C.lineTo(c[0],c[1]);C.stroke()}}
const limb=(a,k,b,w,o)=>union([tube([a,[(a[0]+k[0])/2,(a[1]+k[1])/2],k],[w[0],w[1]]),tube([k,[(k[0]+b[0])/2,(k[1]+b[1])/2],b],[w[1],w[2]],false),el(k[0],k[1],w[1])],o);
// f=lit colour, s=shade colour, sh=[dx,dy] lit offset, w=line width (0=no line), inn=draw clipped inside
function shape(p,o={}){const poly=smooth(wob(p)),pa=P(poly);
 if(o.f){C.fillStyle=o.s||o.f;C.fill(pa)}
 if(o.s||o.inn){C.save();C.clip(pa);if(o.s){const d=o.sh||[-12,-10];C.save();C.translate(d[0],d[1]);C.fillStyle=o.f;C.fill(pa);C.restore()}if(o.inn)o.inn();C.restore()}
 if(o.w!==0)inkline(poly,true,o.w,o.c);return poly}
function line(p,w,c){inkline(smooth(wob(p),false),false,w,c)}
function area(p){let a=0;p.forEach((q,i)=>{const r=p[(i+1)%p.length];a+=q[0]*r[1]-r[0]*q[1]});return a}
// union of several shapes with one outline
function union(list,o){const pa=new Path2D();const ps=list.map(p=>{let q=smooth(wob(p));if(area(q)<0)q.reverse();return q});
 ps.forEach(q=>{inkline(q,true,(o.w||LW)*2);pa.addPath(P(q))});
 C.fillStyle=o.s||o.f;C.fill(pa);C.save();C.clip(pa);const d=o.sh||[-10,-8];if(o.s){C.save();C.translate(d[0],d[1]);C.fillStyle=o.f;C.fill(pa);C.restore()}if(o.inn)o.inn();C.restore()}
function el(x,y,rx,ry=rx,rot=0,n=10){const o=[];for(let i=0;i<n;i++){const a=i/n*TAU,u=Math.cos(a)*rx,v=Math.sin(a)*ry;o.push([x+u*Math.cos(rot)-v*Math.sin(rot),y+u*Math.sin(rot)+v*Math.cos(rot)])}return o}
const box=(x,y,w,h,r=0)=>r?[[x+r,y],[x+w-r,y],[x+w,y+r],[x+w,y+h-r],[x+w-r,y+h],[x+r,y+h],[x,y+h-r],[x,y+r]]:[[x,y,1],[x+w,y,1],[x+w,y+h,1],[x,y+h,1]];
function rbox(x,y,w,h,r){return [[x+r,y,1],[x+w-r,y,1],[x+w-r*.3,y+r*.3],[x+w,y+r,1],[x+w,y+h-r,1],[x+w-r*.3,y+h-r*.3],[x+w-r,y+h,1],[x+r,y+h,1],[x+r*.3,y+h-r*.3],[x,y+h-r,1],[x,y+r,1],[x+r*.3,y+r*.3]]}
function tube(c,ws,cap=true){const m=smooth(c,false,5),n=m.length,L=[],R=[];
 m.forEach((q,i)=>{const a=m[Math.max(0,i-1)],b=m[Math.min(n-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l,ny=(b[0]-a[0])/l;
  const f=i/(n-1)*(ws.length-1),k=Math.min(ws.length-2,Math.floor(f)),w=lerp(ws[k],ws[k+1],f-k);L.push([q[0]+nx*w,q[1]+ny*w]);R.push([q[0]-nx*w,q[1]-ny*w])});
 const o=L.filter((_,i)=>i%2==0||i==n-1);if(cap){const e=m[n-1],p=m[n-2],l=Math.hypot(e[0]-p[0],e[1]-p[1])||1,w=ws[ws.length-1];o.push([e[0]+(e[0]-p[0])/l*w,e[1]+(e[1]-p[1])/l*w])}
 return o.concat(R.filter((_,i)=>i%2==0||i==n-1).reverse())}
function ik(ax,ay,bx,by,l1,l2,dir){const d=clamp(Math.hypot(bx-ax,by-ay),1,l1+l2-.5),a=Math.atan2(by-ay,bx-ax),c=Math.acos(clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1));return [ax+Math.cos(a+dir*c)*l1,ay+Math.sin(a+dir*c)*l1]}
function glow(x,y,r,col,a=1,op='screen'){C.save();C.globalCompositeOperation=op;C.globalAlpha=a;const g=C.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(.35,col+'88');g.addColorStop(1,col+'00');C.fillStyle=g;C.fillRect(x-r,y-r,2*r,2*r);C.restore()}
function fill(c,a=1){C.save();C.setTransform(1,0,0,1,0,0);C.globalAlpha*=a;C.fillStyle=c;C.fillRect(0,0,W,H);C.restore()}
// radial focus lines
function focus(x,y,r,n,col,seed,a=1,th=16){C.save();C.globalAlpha=a;C.fillStyle=col;for(let i=0;i<n;i++){const an=(i+hash(seed+i))/n*TAU,q=r*rr(seed+i*3,.85,1.5),w=rr(seed+i*5,.2,1)*th/1300;C.beginPath();C.moveTo(x+Math.cos(an)*q,y+Math.sin(an)*q);C.lineTo(x+Math.cos(an-w)*1500,y+Math.sin(an-w)*1500);C.lineTo(x+Math.cos(an+w)*1500,y+Math.sin(an+w)*1500);C.fill()}C.restore()}
// parallel speed streaks
function streaks(ang,n,cols,seed,a=1,mw=16){C.save();C.translate(W/2,H/2);C.rotate(ang);C.globalAlpha=a;for(let i=0;i<n;i++){const y=rr(seed+i,-900,900),x=rr(seed+i*7,-1100,500),l=rr(seed+i*11,300,1300),w=rr(seed+i*13,1.5,mw);C.fillStyle=cols[i%cols.length];C.beginPath();C.moveTo(x,y);C.quadraticCurveTo(x+l/2,y-w,x+l,y);C.quadraticCurveTo(x+l/2,y+w,x,y);C.fill()}C.restore()}
// tapered crescent swoosh from a1 (tail) to a2 (head)
function swoosh(x,y,r1,r2,a1,a2,cols,seed=1){const n=22;cols.forEach((c,k)=>{const f=k/cols.length*.45,A=[],B=[];for(let i=0;i<=n;i++){const t=i/n,a=lerp(lerp(a1,a2,f),a2,t),m=lerp(r1,r2,.62),q=Math.pow(t,.6);A.push([x+Math.cos(a)*lerp(m,r2*(1-f*.12),q),y+Math.sin(a)*lerp(m,r2*(1-f*.12),q)]);B.push([x+Math.cos(a)*lerp(m,r1*(1+f*.3),q),y+Math.sin(a)*lerp(m,r1*(1+f*.3),q)])}
  const p=A.concat(B.reverse());C.fillStyle=c;C.fill(P(p));if(k==0)inkline(p,true,2.6)});
 for(let i=0;i<5;i++){const r=lerp(r1,r2,rr(seed+i,.15,.95)),s=rr(seed+i*3,.1,.5),p=[];for(let j=0;j<=10;j++){const a=lerp(a1,a2,lerp(s,1,j/10));p.push([x+Math.cos(a)*r,y+Math.sin(a)*r])}inkline(p,false,2.4)}}
function star(x,y,r,rot,col,n=4,inr=.22,w=0){const p=[];for(let i=0;i<n*2;i++){const a=rot+i/n*Math.PI,q=i%2?r*inr:r;p.push([x+Math.cos(a)*q,y+Math.sin(a)*q,1])}shape(p,{f:col,w})}
