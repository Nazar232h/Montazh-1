// Рисованный мир: низкое разрешение 270x480, свет -> дизеринг по палитре, как в референсе.
const W=270,H=480,PI=Math.PI,cv=document.getElementById('c'),X=cv.getContext('2d');
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,k)=>a+(b-a)*k,
 sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},eo=x=>1-Math.pow(1-cl(x),3),ei=x=>Math.pow(cl(x),3),
 rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)},G=(v,a=1)=>{v=Math.round(cl(v)*255);return`rgba(${v},${v},${v},${a})`};
const mk=(w=W,h=H)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{willReadFrequently:true})};
const lo=mk(),sc=mk(),t1=mk(),t2=mk();
const B8=(()=>{let m=[[0]];for(let n=1;n<8;n*=2){const r=[];for(let y=0;y<2*n;y++){r[y]=[];for(let x=0;x<2*n;x++)r[y][x]=4*m[y%n][x%n]+[[0,2],[3,1]][y/n|0][x/n|0]}m=r}return m.map(r=>r.map(v=>(v+.5)/64))})();
const hx=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const P={
 red:['#080405','#260a0f','#5c1419','#a8322a','#e5813f','#fbe0ac'],
 night:['#04060d','#0c1430','#1c2e64','#3d5ca8','#8fb0e2','#f6f2e0'],
 gold:['#0d0605','#38170f','#7f391b','#d27d29','#f8c05a','#fff4d4'],
 green:['#030604','#08210f','#10592b','#23ad4b','#8cf09a','#f2fff2'],
 paper:['#15130f','#5f574b','#a89e8b','#d9d1c0','#efeadf','#f8f5ee'],
 dusk:['#070510','#1d1136','#4b2260','#a33f6d','#f08a62','#ffe6b8'],
};for(const k in P)P[k]=P[k].map(hx);
const ramp=(a,b,k)=>P[a].map((c,i)=>c.map((v,j)=>mix(v,P[b][i][j],cl(k))));
// слой: рисуем серым, переводим в палитру
function L(draw,rp,str=1){lo.setTransform(1,0,0,1,0,0);lo.globalAlpha=1;lo.globalCompositeOperation='source-over';lo.clearRect(0,0,W,H);lo.save();draw(lo);lo.restore();
 const im=lo.getImageData(0,0,W,H),d=im.data,n=rp.length-1;
 for(let y=0,i=0;y<H;y++)for(let x=0;x<W;x++,i+=4){const a=d[i+3];if(!a)continue;const b=B8[y&7][x&7];if(a<255&&a/255<b){d[i+3]=0;continue}
  const c=rp[cl(Math.floor(d[i]/255*n+.5+(b-.5)*str),0,n)];d[i]=c[0];d[i+1]=c[1];d[i+2]=c[2];d[i+3]=255}
 sc.putImageData(im,0,0);X.imageSmoothingEnabled=false;X.drawImage(sc.canvas,0,0,1080,1920);X.imageSmoothingEnabled=true}
const cam=(c,z,fx=135,fy=240,r=0)=>{c.translate(135,240);c.rotate(r);c.scale(z,z);c.translate(-fx,-fy)};
const poly=(c,p,f)=>{c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.fillStyle=f;c.fill()};
const line=(c,p,w,s)=>{c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.lineWidth=w;c.strokeStyle=s;c.lineCap=c.lineJoin='round';c.stroke()};
const disc=(c,x,y,r,f,ry=r,a=0)=>{c.beginPath();c.ellipse(x,y,Math.max(0,r),Math.max(0,ry),a,0,2*PI);c.fillStyle=f;c.fill()};
const vg=(c,y0,y1,st)=>{const g=c.createLinearGradient(0,y0,0,y1);st.forEach(s=>g.addColorStop(s[0],G(s[1],s[2]??1)));return g};
const rg=(c,x,y,r,st)=>{const g=c.createRadialGradient(x,y,0,x,y,r);st.forEach(s=>g.addColorStop(s[0],G(s[1],s[2]??1)));return g};
const glow=(x,y,r,col,a)=>{if(a<=0)return;X.save();X.globalCompositeOperation='screen';const g=X.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(.35,`rgba(${col},${a*.35})`);g.addColorStop(1,`rgba(${col},0)`);X.fillStyle=g;X.fillRect(0,0,1080,1920);X.restore()};
const stars=(c,n,t,yb=480,s=1)=>{for(let i=0;i<n;i++){const a=.35+.6*Math.abs(Math.sin(t*(.6+rnd(i+9))+i));c.fillStyle=G(.55+.45*rnd(i+77),a);const q=rnd(i+40)>.9?2:1;c.fillRect(Math.floor(rnd(i)*W),Math.floor(rnd(i+500)*yb),q,q)}};
function star(c,x,y,r,f,a=0,k=.45){c.beginPath();for(let i=0;i<10;i++){const q=i%2?r*k:r,b=a-PI/2+i*PI/5;c.lineTo(x+Math.cos(b)*q,y+Math.sin(b)*q)}c.closePath();c.fillStyle=f;c.fill();c.lineJoin='round';c.lineWidth=r*.22;c.strokeStyle=f;c.stroke()}
const cone=(c,x,y,x2,y2,w0,w1,a)=>{const g=c.createLinearGradient(x,y,x2,y2);g.addColorStop(0,G(1,a));g.addColorStop(1,G(1,a*.12));poly(c,[[x-w0,y],[x+w0,y],[x2+w1,y2],[x2-w1,y2]],g)};
function note(c,x,y,s,k,f,r=0){c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);disc(c,0,0,4,f,3,-.4);line(c,[[3.4,-1],[3.4,-17]],1.5,f);if(k){disc(c,12,-2,4,f,3,-.4);line(c,[[15.4,-3],[15.4,-19]],1.5,f);line(c,[[3.4,-17],[15.4,-19]],3.2,f)}else line(c,[[3.4,-17],[8,-13],[9,-9]],2,f);c.restore()}
// микрофон на вилке: тот самый
function forkmic(c,x,y,r,rot=0,b=1){c.save();c.translate(x,y);c.rotate(rot);c.scale(r/10,r/10);
 for(const i of[-1,0,1,2])line(c,[[i*4.2-2,4],[i*3.8-2,24]],2,G(.75*b));poly(c,[[-7.5,22],[7,22],[4,34],[1,38],[-1.5,38],[-4.5,34]],G(.68*b));line(c,[[-.3,36],[-.3,86]],2.6,G(.62*b));
 disc(c,0,0,11,G(.34*b));disc(c,0,0,10,G(.12*b));c.lineWidth=1.9;c.strokeStyle=G(.8*b);c.beginPath();c.arc(0,0,6,-.2,PI-.5);c.stroke();c.beginPath();c.arc(0,0,6,PI-.1,2*PI-.5);c.stroke();line(c,[[2.5,-3.5],[-1,-1],[1.5,1],[-2.5,3.5]],1.9,G(.8*b));c.restore()}
// человек: суставы относительно таза, рост ~100
const SK={skin:.72,hair:.1,top:.38,pants:.2,shoe:.8};
function body(c,p){const k={...SK,...p.k},v=p.v||'front';c.save();c.translate(p.x,p.y);c.scale((p.f?-1:1)*(p.s||1),p.s||1);
 const nk=p.nk||[0,-33],hd=p.hd||[0,-15],sh=p.sh??8.5,legs=p.legs||[[[-4,20],[-5,41]],[[4,20],[5,41]]],arms=p.arms||[[[-4,12],[-3,24]],[[4,12],[3,24]]];
 const arm=i=>{const o=[nk[0]+(i?sh:-sh),nk[1]+5],a=arms[i],e=[o[0]+a[0][0],o[1]+a[0][1]],h=[o[0]+a[1][0],o[1]+a[1][1]];line(c,[o,e,h],7.4,G(k.top*(i?1.06:.86)));disc(c,h[0],h[1],3.3,G(k.skin))};
 if(p.back0!==undefined)arm(p.back0);
 legs.forEach((l,i)=>{const o=[i?3.6:-3.6,-1];line(c,[o,l[0],l[1]],8.2,G(k.pants*(i?1.1:.85)));const f=l[1],d=p.ft??(v=='side'?4:(i?2:-2));line(c,[[f[0]-.5,f[1]+2],[f[0]+d,f[1]+2.4]],4.6,G(k.shoe))});
 const n=nk,w=sh;poly(c,[[n[0]-w-1,n[1]+5],[n[0]-4,n[1]],[n[0]+4,n[1]],[n[0]+w+1,n[1]+5],[8.6,2],[-8.6,2]],G(k.top));line(c,[[-7.6,1],[7.6,1]],3.4,G(k.top*.8));
 disc(c,n[0],n[1]+2,7,G(k.top*.72),4.4);line(c,[[n[0],n[1]+1],[n[0]+hd[0]*.4,n[1]+hd[1]*.45]],5,G(k.skin*.8));
 const hxx=n[0]+hd[0],hy=n[1]+hd[1],tl=p.tilt||0;c.save();c.translate(hxx,hy);c.rotate(tl);
 if(v!='back'){disc(c,0,1.2,8.8,G(k.skin),10);if(v=='side')poly(c,[[8,-1],[10.8,3.2],[8,4.6]],G(k.skin));
  const ex=v=='side'?4.4:0,cz=p.eyes=='closed';for(const q of v=='side'?[0]:[-3.5,3.5]){if(cz)line(c,[[ex+q-1.5,2.2],[ex+q,2.9],[ex+q+1.5,2.2]],.9,G(.1));else disc(c,ex+q,2.2,1.05,G(.08),1.4);line(c,[[ex+q-1.7,-.9],[ex+q+1.7,-1.1]],.8,G(.14))}
  const m=p.mouth||0;if(m>.1)disc(c,v=='side'?6.6:0,7,1.3+m*.5,G(.14),.5+m*1.7);else line(c,[[(v=='side'?5:-1.6),6.8],[(v=='side'?7.6:1.6),6.6]],.9,G(.25));disc(c,v=='side'?-1:-9,2.4,1.8,G(k.skin*.85))}
 // лохматые волосы
 const hh=G(k.hair),w2=(p.wind||0);if(v=='back')disc(c,0,0,9.6,hh,10);
 c.beginPath();c.moveTo(-10,v=='back'?6:3);for(const q of[[-12.4,-2],[-10.6,-4],[-13+w2,-8],[-8.6,-9],[-9+w2,-14],[-4,-11.6],[-1+w2,-15.6],[2.6,-12],[7+w2,-14],[7.4,-9.6],[12+w2,-8],[9.8,-4],[11.4,0],[9,v=='back'?6:2.6]])c.lineTo(q[0],q[1]);
 if(v=='back'){c.lineTo(5,11);c.lineTo(0,9);c.lineTo(-5,11)}else for(const q of[[7.6,-3],[5,-1],[4,-4.4],[1,-1.4],[-1,-4.6],[-4,-.8],[-5.4,-4],[-8,0]])c.lineTo(q[0],q[1]);c.closePath();c.fillStyle=hh;c.fill();c.restore();
 if(p.back0===undefined){arm(0);arm(1)}else arm(1-p.back0);c.restore()}
// фигура с контровым светом
function fig(c,p,rx=1.4,ry=1,rv=.95,base){const m=c.getTransform();for(const q of[t1,t2]){q.setTransform(1,0,0,1,0,0);q.globalCompositeOperation='source-over';q.clearRect(0,0,W,H)}
 t1.setTransform(m);body(t1,p);t1.setTransform(1,0,0,1,0,0);if(base!==undefined){t1.globalCompositeOperation='source-atop';t1.fillStyle=G(0,base);t1.fillRect(0,0,W,H)}
 t2.drawImage(t1.canvas,0,0);t2.globalCompositeOperation='destination-out';t2.drawImage(t1.canvas,rx,ry);t2.globalCompositeOperation='source-in';t2.fillStyle=G(rv);t2.fillRect(0,0,W,H);
 c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(t1.canvas,0,0);if(rv>0)c.drawImage(t2.canvas,0,0);c.restore()}
function plane(c,x,y,s,r,b=1){c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);poly(c,[[22,0],[-16,-13],[-9,-1]],G(.95*b));poly(c,[[22,0],[-9,-1],[-12,9]],G(.5*b));poly(c,[[22,0],[-12,9],[-18,4],[-9,-1]],G(.75*b));for(const i of[0,1,2])line(c,[[14-i*2,-1.2-i*1.2],[-10+i,-3.2-i*3]],.5,G(.35*b));disc(c,-3,-4,1.5,G(.1));line(c,[[-1.7,-4],[-1.7,-9]],.7,G(.1));c.restore()}
const ruc=(x,y,z,f)=>{X.fillStyle=f;X.fillRect(x-z/2,y-z/2,z,z)};
function corners(x,y,w,h,f='#f7f5ee',z=12){for(const a of[0,1])for(const b of[0,1])ruc(x+a*w,y+b*h,z,f);X.strokeStyle=f;X.globalAlpha*=.5;X.lineWidth=2;X.strokeRect(x,y,w,h);X.globalAlpha/=.5}
// смена кадра пиксельным растворением: k=доля закрытия цветом
function dissolve(k,col,cell=40,seed=0){if(k<=0)return;X.fillStyle=col;for(let y=0;y<1920;y+=cell)for(let x=0;x<1080;x+=cell)if(rnd(x*.013+y*.37+seed)<k)X.fillRect(x,y,cell+1,cell+1)}
