// Мини-движок коллажа: камера с параллаксом, вырезки, слова, «газетные» буквы, постобработка
const W=1440,H=1080,FPS=30,cv=document.getElementById('c'),out=cv.getContext('2d');
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const scr=mk(W,H),g=scr.getContext('2d',{alpha:false});let X=g;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t;
const io=t=>(t=clamp(t),t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2),eo=t=>1-Math.pow(1-clamp(t),4),ei=t=>Math.pow(clamp(t),3);
const seg=(t,a,b,e=io)=>e((t-a)/(b-a));
const back=t=>{t=clamp(t)-1;return 1+2.4*t*t*t+1.4*t*t};
const kf=(t,k)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0])return lerp(k[i-1][1],k[i][1],io((t-k[i-1][0])/(k[i][0]-k[i-1][0])));return k[k.length-1][1]};
const rnd=s=>{let x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mix=(a,b,t)=>{a=hex(a);b=hex(b);return'#'+a.map((v,i)=>Math.round(lerp(v,b[i],t)).toString(16).padStart(2,'0')).join('')};
const env=t=>ENV[clamp(Math.floor(t*FPS),0,ENV.length-1)]||0;
const IM={},SH={};
const NAMES='skel hour youth lady mask1 mask2 peony heart key watch icarus justice maze sky candle cloud1 cloud2 rose_c mini_c mini2_c eye_c credi_c adamL_c adamR_c magd watch_c heart_c'.split(' ');
async function load(){
  await Promise.all(NAMES.map(async n=>{const i=new Image();i.src='assets/'+n+'.webp';await i.decode();const c=mk(i.width,i.height);c.getContext('2d').drawImage(i,0,0);IM[n]=c}));
  for(const f of ['800 40px M','700 40px O','900 40px P'])await document.fonts.load(f,'АӘҚA');
  duo('credi_c','credi_r');duo('adamL_c','adamL_r');duo('adamR_c','adamR_r');duo('sky','sky_r');duo('cloud1','cloud1_r');duo('cloud2','cloud2_r');duo('rose_c','rose_r');
  duo('mini_c','mini_r');duo('mini2_c','mini2_r');duo('youth','youth_r');duo('mask1','mask1_r');duo('peony','peony_r');duo('watch','watch_r');duo('eye_c','eye_r');
  duo('heart','heart_r',['#120000','#a5101a','#ff5a3c','#ffe3d2']);duo('maze','maze_t',['#22080f','#6b1f35','#e9b88c','#fbe9d6']);
  for(const n of ['watch','watch_r']){const c=IM[n],x=c.getContext('2d');x.fillStyle=n=='watch'?'#f7efe2':'#fff0e4';x.beginPath();x.arc(c.width*.516,c.height*.645,c.width*.205,0,7);x.fill()}
}
function duo(a,b,st=['#1c0404','#8e1512','#ee6a50','#ffeadc']){ // градиентная карта
  const s=IM[a],c=mk(s.width,s.height),x=c.getContext('2d');x.drawImage(s,0,0);const d=x.getImageData(0,0,c.width,c.height),p=d.data,L=[];
  for(let i=0;i<256;i++){const v=i/255*3,k=Math.min(2,Math.floor(v)),q=hex(mix(st[k],st[k+1],v-k));L.push(q)}
  for(let i=0;i<p.length;i+=4){const y=Math.round(p[i]*.3+p[i+1]*.59+p[i+2]*.11),q=L[y];p[i]=q[0];p[i+1]=q[1];p[i+2]=q[2]}
  x.putImageData(d,0,0);IM[b]=c}
function shadow(n){if(SH[n])return SH[n];const s=IM[n],k=8,p=12,c=mk(Math.ceil(s.width/k)+p*2,Math.ceil(s.height/k)+p*2),x=c.getContext('2d');
  x.filter='blur(3px)';x.drawImage(s,p,p,s.width/k,s.height/k);x.filter='none';x.globalCompositeOperation='source-in';x.fillStyle='#000';x.fillRect(0,0,c.width,c.height);return SH[n]={c,k,p}}
let cam={x:0,y:0,s:1,r:0},off=[0,0],T=0;
const at=(x,y,d,f)=>{X.save();X.translate(W/2+off[0]*d,H/2+off[1]*d);X.rotate(cam.r||0);const s=1+(cam.s-1)*d;X.scale(s,s);X.translate(x-cam.x*d,y-cam.y*d);f();X.restore()};
// вырезка: центр x,y, высота h
function im(n,x,y,h,o={}){const {r=0,d=1,a=1,flip=0,sh=.35,blur=0,ax=.5,ay=.5,clip=null,op=null}=o,s=IM[n],k=h/s.height,w=s.width*k;if(a<=0)return;
  at(x,y,d,()=>{X.rotate(r);if(flip)X.scale(-1,1);X.globalAlpha=a;if(op)X.globalCompositeOperation=op;
    if(clip){X.beginPath();X.rect(-w*ax-50,h*(clip[0]-ay),w+100,h*(clip[1]-clip[0]));X.clip()}
    if(sh&&!clip){const q=shadow(n),z=q.k*k;X.globalAlpha=a*sh;X.drawImage(q.c,-w*ax-q.p*z+10,-h*ay-q.p*z+22,q.c.width*z,q.c.height*z);X.globalAlpha=a}
    if(blur)X.filter=`blur(${blur}px)`;X.drawImage(s,-w*ax,-h*ay,w,h);X.filter='none'})}
const LS=1.5,SX=1.1;
// слово: появляется из тени с лёгким расфокусом
function word(s,x,y,z,t0,o={}){const {r=0,c='#f6e7d6',d=1,glow=0,strip=null,dark=null,fall=0,grad=null,al=''}=o,k=clamp((T-t0)/.2);if(k<=0)return;
  at(x,y,d,()=>{X.rotate(r);X.translate(0,(1-eo(k))*26);X.scale(SX,1);X.font=`800 ${z}px M`;X.textBaseline='middle';X.textAlign='left';X.globalAlpha=k*(1-ei(fall/1.1));
    const ws=[...s].map((_,i)=>X.measureText(s.slice(0,i)).width+i*LS),tw=X.measureText(s).width+(s.length-1)*LS;if(al)X.translate(al=='l'?tw/2:-tw/2,0);
    if(strip){X.fillStyle=strip;X.save();X.scale(eo(k),1);const hh=z*.62;X.beginPath();X.moveTo(-tw/2-34,-hh+4);X.lineTo(tw/2+30,-hh-6);X.lineTo(tw/2+38,hh-3);X.lineTo(-tw/2-28,hh+7);X.fill();X.restore()}
    if(k<1)X.filter=`blur(${(1-k)*7}px)`;
    if(glow){X.shadowColor=typeof glow=='string'?glow:c;X.shadowBlur=22}
    if(grad){const q=X.createLinearGradient(-tw/2,0,tw/2,0);grad.forEach((v,i)=>q.addColorStop(i/(grad.length-1),v));X.fillStyle=q}else X.fillStyle=k<1&&dark?mix(dark,c,k):c;
    [...s].forEach((ch,i)=>{X.save();X.translate(-tw/2+ws[i],0);if(fall>0){const f=Math.max(0,fall-rnd(i+z+x)*.25);X.translate(rnd(i*3+x)*60*f-30*f,900*f*f);X.rotate((rnd(i*7+y)-.5)*4*f)}X.fillText(ch,0,z*.03);X.restore()});
    X.shadowBlur=0;X.filter='none'})}
// строка из слов с разным временем входа: x — край (al l/r) или центр
function line(ws,x,y,z,o={}){const al=o.al||'c',r=o.r||0;X.font=`800 ${z}px M`;const w=ws.map(q=>(X.measureText(q[0]).width+(q[0].length-1)*LS)*SX),gp=z*.32,tw=w.reduce((a,b)=>a+b)+gp*(w.length-1);
  let p=al=='l'?0:al=='r'?-tw:-tw/2;ws.forEach((q,i)=>{const c=p+w[i]/2;word(q[0],x+c*Math.cos(r),y+c*Math.sin(r),z,q[1],{...o,...(q[2]||{}),al:''});p+=w[i]+gp})}
// буквы, вырезанные из газет
const RF=[['M',800,1],['O',700,1.18],['P',900,1.05],['M',900,.94],['P',900,1.1],['O',600,1.12]];
function ransom(s,x,y,z,t0,o={}){const {pal=['#f6e7d6','#140c0a'],r=0,d=1,step=.05,fall=0}=o;let px=0;const L=[...s].map((ch,i)=>{const f=RF[(i*5+s.length)%6];X.font=`${f[1]} ${z*f[2]}px ${f[0]}`;const w=X.measureText(ch).width+z*.3,q={ch,f,w,x:px};px+=w-z*.05;return q});
  L.forEach((q,i)=>{const k=clamp((T-t0-i*step)/.16);if(k<=0)return;const b=back(k),inv=i%3==1,A=inv?pal[1]:pal[0],B=inv?pal[0]:pal[1],f=Math.max(0,fall-rnd(i+4)*.2),j=n=>(rnd(i*9+n+z)-.5)*z*.09;
    at(x,y,d,()=>{X.rotate(r);X.translate(-px/2+q.x+q.w/2+(rnd(i)-.5)*80*f,(rnd(i+s.length)-.5)*z*.2+900*f*f);X.rotate((rnd(i*3+1)-.5)*.2+(1-b)*.6+f*(rnd(i)-.5)*5);X.scale(b,b);X.globalAlpha=1-ei(fall/1.1);
      const w=q.w/2,h=z*.68;const P=e=>{X.beginPath();X.moveTo(-w+j(1),-h+j(2)+e);X.lineTo(w+j(3),-h+j(4)+e);X.lineTo(w+j(5),h+j(6)+e);X.lineTo(-w+j(7),h+j(8)+e);X.closePath();X.fill()};
      X.fillStyle='rgba(0,0,0,.28)';P(10);X.fillStyle=A;P(0);
      X.fillStyle=B;X.font=`${q.f[1]} ${z*q.f[2]}px ${q.f[0]}`;X.textAlign='center';X.textBaseline='middle';X.fillText(q.ch,0,z*.05)})})}
const fill=c=>{X.fillStyle=c;X.fillRect(0,0,W,H)};
const circle=(x,y,r,c,d=1)=>{if(r>0)at(x,y,d,()=>{X.fillStyle=c;X.beginPath();X.arc(0,0,r,0,7);X.fill()})};
function sky(a,b){const q=X.createLinearGradient(W*.2,0,W*.7,H);q.addColorStop(0,a);q.addColorStop(1,b);X.fillStyle=q;X.fillRect(0,0,W,H)}
// пост: зерно, бумага, свечение, виньетка
const gr=[],B1=mk(W/6,H/6),b1=B1.getContext('2d'),VG=mk(W,H);let PAPER;
function initPost(){for(let k=0;k<4;k++){const c=mk(W/2,H/2),x=c.getContext('2d'),d=x.createImageData(W/2,H/2);let s=k*7919+13;for(let i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;const v=118+(s>>16)%20;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);gr.push(c)}
  const c=mk(90,68),x=c.getContext('2d');for(let i=0;i<90;i++)for(let j=0;j<68;j++){const v=236+rnd(i*91+j*7)*19|0;x.fillStyle=`rgb(${v},${v},${v})`;x.fillRect(i,j,1,1)}PAPER=c;
  const v=VG.getContext('2d'),q=v.createRadialGradient(W/2,H/2,H*.45,W/2,H/2,H*.98);q.addColorStop(0,'rgba(20,6,4,0)');q.addColorStop(1,'rgba(20,6,4,.42)');v.fillStyle=q;v.fillRect(0,0,W,H)}
function post(src,f){const o=out;o.globalCompositeOperation='source-over';o.globalAlpha=1;o.drawImage(src,0,0);
  o.globalCompositeOperation='multiply';o.drawImage(PAPER,0,0,W,H);
  b1.globalCompositeOperation='copy';b1.filter='blur(4px) contrast(1.5) brightness(.8)';b1.drawImage(src,0,0,W/6,H/6);b1.filter='none';
  o.globalCompositeOperation='screen';o.globalAlpha=.24;o.drawImage(B1,0,0,W,H);
  o.globalCompositeOperation='source-over';o.globalAlpha=1;o.drawImage(VG,0,0);
  o.globalCompositeOperation='overlay';o.globalAlpha=.55;o.drawImage(gr[f%4],0,0,W,H);o.globalCompositeOperation='source-over';o.globalAlpha=1}
