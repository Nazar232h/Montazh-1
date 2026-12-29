// Маркер по бумаге: дрожащая линия, зерно
const W=1080,H=1920,INK='#323236',PAPER='#edebef';
const cv=document.getElementById('c');cv.width=W;cv.height=H;const g=cv.getContext('2d');
let boil=0,sid=0,tex,grain;
const hash=n=>{n=Math.imul(n^(n>>>15),0x2c1b3c6d);n=Math.imul(n^(n>>>12),0x297a2d39);return((n^(n>>>15))>>>0)/4294967296};
const noise=(x,s)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return(hash(i*7919+s*104729)*(1-u)+hash((i+1)*7919+s*104729)*u)*2-1};
function mk(w,fn){const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d'),d=x.createImageData(W,H);for(let i=0;i<W*H;i++){const v=fn(i);d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=255}x.putImageData(d,0,0);return c}
function textures(){let p=0;tex=mk(0,i=>{p=p*.6+(hash(i+5)-.5)*9;const x=i%W/W-.5,y=(i/W|0)/H-.5;return 252+p-22*(x*x+y*y)});let q=0;grain=mk(0,i=>{q=q*.72+(hash(i+99)-.5)*22;return Math.max(0,14+q)})}
function smooth(p,closed){const o=[],n=p.length,at=i=>closed?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];for(let i=0;i<(closed?n:n-1);i++){const a=at(i-1),b=at(i),c=at(i+1),d=at(i+2),m=Math.max(3,Math.ceil(Math.hypot(c[0]-b[0],c[1]-b[1])/9));for(let k=0;k<m;k++){const t=k/m,f=j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t);o.push([f(0),f(1)])}}if(!closed)o.push(p[n-1]);return o}
function lin(p,closed){const o=[],n=p.length;for(let i=0;i<(closed?n:n-1);i++){const a=p[i],b=p[(i+1)%n],m=Math.max(2,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/9));for(let k=0;k<m;k++)o.push([a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m])}if(!closed)o.push(p[n-1]);return o}
// st(точки, толщина, {f:заливка,c:замкнуть,l:ломаная,n:без линии,a:дрожь})
function st(p,w=17,o={}){const id=++sid*13+boil*977,q=(o.l?lin:smooth)(p,o.c),A=o.a??(w>9?2.3:1.3);let d=0;const L=q.length;
 const r=q.map((v,i)=>{if(i)d+=Math.hypot(v[0]-q[i-1][0],v[1]-q[i-1][1]);const e=o.c?Math.min(1,i/6,(L-i)/6):1;return[v[0]+noise(d/48,id)*A*e,v[1]+noise(d/48,id+1)*A*e]});if(o.c)r.push(r[0]);
 if(o.f){g.fillStyle=o.f;g.beginPath();r.forEach(v=>g.lineTo(v[0],v[1]));g.fill()}
 if(o.n)return;g.strokeStyle=o.s||INK;g.lineCap=g.lineJoin='round';for(let i=0;i<r.length-1;i+=4){g.lineWidth=w*(1+.13*noise(i/7,id+2));g.beginPath();for(let k=i;k<=Math.min(i+4,r.length-1);k++)g.lineTo(r[k][0],r[k][1]);g.stroke()}}
const ell=(x,y,a,b,n=14,r=0)=>[...Array(n)].map((_,i)=>{const t=i/n*2*Math.PI-1.9;const u=a*Math.cos(t),v=b*Math.sin(t);return[x+u*Math.cos(r)-v*Math.sin(r),y+u*Math.sin(r)+v*Math.cos(r)]});
const T=(p,x,y,s=1,r=0,m=1)=>p.map(([a,b])=>{a*=m*s;b*=s;return[x+a*Math.cos(r)-b*Math.sin(r),y+a*Math.sin(r)+b*Math.cos(r)]});
const dot=(x,y,r)=>{g.fillStyle=INK;g.beginPath();g.ellipse(x+noise(boil,++sid)*1.2,y+noise(boil,++sid)*1.2,r,r*1.05,0,0,7);g.fill()};
function finish(){g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='multiply';g.drawImage(tex,0,0);g.globalCompositeOperation='screen';g.drawImage(grain,0,0);g.globalCompositeOperation='source-over'}
