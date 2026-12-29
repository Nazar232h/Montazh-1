// камера, буквы, цветокор
const cv=document.getElementById('c'),W=1440,H=1080,FPS=24,DUR=19;let X=cv.getContext('2d');
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,k)=>a+(b-a)*k,P=(t,a,b)=>cl((t-a)/(b-a));
const out=k=>1-Math.pow(1-k,3),io=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2,sm=k=>k*k*(3-2*k);
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// ключи [время,значение]; между ними плавно
const kf=(t,...k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0])return lerp(k[i-1][1],k[i][1],(k[i][2]||sm)(P(t,k[i-1][0],k[i][0])));return k[k.length-1][1]};
const hex=c=>[1,3,5].map(i=>parseInt(c.substr(i,2),16)),mix=(a,b,k)=>{a=hex(a);b=hex(b);return'rgb('+a.map((v,i)=>Math.round(lerp(v,b[i],k)))+')'};
const ramp=(cs,k)=>{k=cl(k)*(cs.length-1);const i=Math.min(cs.length-2,k|0);return mix(cs[i],cs[i+1],k-i)};
let cam={x:0,y:0,z:-1000,r:0,f:1};
// слой в глубине z: масштаб и расфокус считаются от камеры
function at(x,y,z,fn,o={}){const d=z-cam.z;if(d<60)return;const s=1000/d;X.save();X.translate(W/2,H/2);X.rotate(cam.r);X.scale(s,s);X.translate(x-cam.x,y-cam.y);if(o.r)X.rotate(o.r);if(o.k)X.transform(1,o.k[0],o.k[1],1,0,0);if(o.s)X.scale(o.s,o.s);
 const b=(o.b||0)+Math.abs(s-cam.f)*(o.dof??7);X.B=b;X.filter=b>.6?`blur(${b.toFixed(1)}px)`:'none';if(o.a!=null)X.globalAlpha*=o.a;if(X.globalAlpha>.003)fn(s,b);X.restore()}
const SX=1.26,font=s=>`900 ${s}px M`;
const mW=(w,s,ls=0)=>{X.font=font(s);return[...w].map(c=>X.measureText(c).width*SX+ls*s)};
// одна буква: объём, заливка либо контур
function glyph(c,s,o,a){X.save();X.scale(SX,1);X.font=font(s);X.textAlign='center';X.textBaseline='alphabetic';X.globalAlpha*=a;
 if(o.ext){X.fillStyle=o.extc||'#000';for(let i=o.ext;i>0;i-=1.5)X.fillText(c,i*(o.ex??.6),i*(o.ey??1))}
 if(o.line){X.lineWidth=(o.lw||2.5)*2;X.lineJoin='round';X.strokeStyle=o.line;X.strokeText(c,0,0);X.fillStyle=o.in||'#060606';X.fillText(c,0,0)}else{X.fillStyle=o.fill;X.fillText(c,0,0)}X.restore()}
// слово: буквы вылетают по очереди с размытием. arc — радиус дуги, a0 — угол начала
function word(w,s,t,t0,o={}){const ws=mW(w,s,o.ls||0),T=ws.reduce((a,b)=>a+b,0),st=o.st??.045,du=o.du??.32,base=X.filter,bb=X.B||0;let p=o.arc?0:-T/2;
 [...w].forEach((c,i)=>{const k=P(t,t0+i*st,t0+i*st+du),q=out(k);const m=p+ws[i]/2;p+=ws[i];if(k<=0||c==' ')return;const u=T?m/T:0,oo={...o};
  if(o.cols)oo.fill=ramp(o.cols,o.arc?u:u+.5);if(o.flash!==0)oo.fill=k<1&&oo.fill&&oo.fill[0]=='#'?mix('#ffffff',oo.fill,k):oo.fill;
  const bl=bb+(1-q)*14;X.save();X.filter=bl>.6?`blur(${bl.toFixed(1)}px)`:'none';
  if(o.arc){const a=(o.a0??0)+(m-T/2)/o.arc*(o.dir||1);X.rotate(a);X.translate(0,-o.arc*(o.dir||1))}else X.translate(m,0);
  X.translate((1-q)*(o.dx??s*.35),(1-q)*(o.dy??0));glyph(c,s,oo,cl(k*2.2));X.restore()});X.filter=base;return T}
const rgba=(c,a)=>`rgba(${hex(c)},${a})`;
function halo(x,y,r,c,a){const f=X.filter;X.filter='none';const g=X.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,rgba(c,a));g.addColorStop(.35,rgba(c,a*.42));g.addColorStop(1,rgba(c,0));X.fillStyle=g;X.fillRect(x-r,y-r,2*r,2*r);X.filter=f}
const bg=c=>{X.fillStyle=c;X.fillRect(0,0,W,H)};
function dust(seed,n,t,cols,o={}){const R=rng(seed);for(let i=0;i<n;i++){const x=(R()-.5)*2600,y0=(R()-.5)*2000,z=lerp(-650,900,R()),c=cols[R()*cols.length|0],v=(R()-.3)*60,r=lerp(2,6,R()*R()),ph=R()*9;
 at(x+Math.sin(t*.8+ph)*30,y0-v*t,z+(o.z||0),()=>{X.fillStyle=c;X.beginPath();X.ellipse(0,0,r,r*(o.e||1),ph,0,7);X.fill()},{a:(o.a??.8)*(.5+.5*Math.sin(t*2+ph*3)*.6),dof:5})}}
const bl=mk(W/4,H/4),bx=bl.getContext('2d');let noise=[];
function mkNoise(){const R=rng(5);for(let n=0;n<5;n++){const c=mk(480,360),x=c.getContext('2d'),d=x.createImageData(480,360);for(let i=0;i<d.data.length;i+=4){const v=128+(R()+R()+R()-1.5)*95;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);noise.push(c)}}
function post(k,o){X.setTransform(1,0,0,1,0,0);X.filter='none';X.globalAlpha=1;
 if(o.mono){X.globalCompositeOperation='saturation';X.globalAlpha=o.mono;bg('#808080');X.globalCompositeOperation='soft-light';X.globalAlpha=o.mono*.8;bg('#4a1626');X.globalAlpha=o.mono;X.globalCompositeOperation='multiply';bg('#ffc9d8');X.globalAlpha=1}
 for(const[r,a]of[[5,.55],[22,.6]]){bx.filter='none';bx.drawImage(cv,0,0,W/4,H/4);bx.filter=`brightness(.8) contrast(1.9) blur(${r}px)`;bx.drawImage(cv,0,0,W/4,H/4);X.globalCompositeOperation='screen';X.globalAlpha=a*(o.bloom??1);X.drawImage(bl,0,0,W,H)}
 X.globalAlpha=1;X.globalCompositeOperation='multiply';let g=X.createRadialGradient(W/2,H/2,380,W/2,H/2,980);g.addColorStop(0,'#fff');g.addColorStop(1,o.vig||'#8d8a86');X.fillStyle=g;X.fillRect(0,0,W,H);
 if(o.fade){X.globalCompositeOperation='source-over';X.globalAlpha=o.fade;bg(o.fadec||'#000');X.globalAlpha=1}
 X.globalCompositeOperation='overlay';X.globalAlpha=.2;X.drawImage(noise[(k>>1)%5],0,0,W,H);X.globalAlpha=1;
 X.globalCompositeOperation='screen';bg('#171613');X.globalCompositeOperation='source-over'}
