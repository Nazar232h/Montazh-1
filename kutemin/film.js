// 2.5D-монтаж: сцены = плоскости в CSS 3D, камера летит, глубина размывается. Время T — секунды трека.
const DROP=3.02,LP=14.7692,BAR=LP/4,END=DROP+2*LP,DUR=35.6,BEAT=LP/32;
const C=(a,b,x)=>Math.max(a,Math.min(b,x)),lin=(t,a,b)=>C(0,1,(t-a)/(b-a)),eo=x=>1-(1-x)**3,ei=x=>x**3,eio=x=>x<.5?4*x**3:1-(2-2*x)**3/2,back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2,mix=(a,b,k)=>a+(b-a)*k;
const stage=document.getElementById('stage'),scenes=[];
let cur;
function scene(a,b,bg,cam,build,o={}){const el=document.createElement('div');el.className='sc';el.innerHTML=`<div class="full bg" style="background:${bg}"></div><div class=w></div><canvas class=full width=1080 height=1920></canvas>`;stage.append(el);cur={a,b,cam,el,w:el.querySelector('.w'),cv:el.querySelector('canvas'),bg:el.querySelector('.bg'),items:[],o};scenes.push(cur);build();}
// объект: центр (x,y,z), масштаб s, повороты; fn(T) может вернуть поправки
function O(html,w,h,p,fn){const d=document.createElement('div');d.className='o';d.innerHTML=html;cur.w.append(d);const it={d,w,h,p,fn};cur.items.push(it);return it}
// текст: буквы появляются в интервале [t0,t1]
function T(str,t0,t1,p,o={}){const d=document.createElement('div');d.className='o t';const fs=p.size||200;d.style.fontSize=fs+'px';d.style.color=o.ol?'transparent':o.c||'#14110f';if(o.ol)d.style.webkitTextStroke=`${o.ol}px ${o.c}`;if(o.glow)d.style.textShadow=`0 0 ${o.glow}px ${o.gc||o.c}`;
 d.innerHTML=str.split('\n').map(l=>`<div style="text-align:${o.al||'center'}">${[...l].map(c=>`<span>${c}</span>`).join('')}</div>`).join('');cur.w.append(d);const it={d,p,fn:o.fn,L:[...d.querySelectorAll('span')],t0,t1,st:o.st||'rise',fs,text:1,out:o.out};cur.items.push(it);return it}
const kf=(K,T)=>{let i=0;while(i<K.length-1&&T>=K[i+1][0])i++;const A=K[i],B=K[Math.min(i+1,K.length-1)],k=A===B?0:(B[2]||eio)(lin(T,A[0],B[0]));const r={};for(const n of['x','y','z','rx','ry','rz','f'])r[n]=mix(A[1][n]||0,B[1][n]||0,k);return r};
// слово не шире кадра на своей глубине
const fit=(it,q)=>{if(Math.abs(q.rz)>45)return 1;const d=(1600-q.z-90)/1600;return Math.min(1,(it.p.mw||2*(500*d-Math.abs(q.x)))/it.w)};
const kick=T=>T<DROP-.02||T>END+.05?0:Math.exp(-((T-DROP+.001)%BEAT)*9);
function frame(T){for(const s of scenes){const on=T>=s.a&&T<s.b;s.el.style.display=on?'block':'none';if(!on)continue;
 const c=kf(s.cam,T),kz=kick(T)*(s.o.kick??26);c.z+=kz;c.x+=Math.sin(T*.9)*7;c.y+=Math.cos(T*.7)*7;c.rz+=Math.sin(T*.6)*.35;
 s.w.style.transform=`rotateZ(${-c.rz}deg) rotateX(${-c.rx}deg) rotateY(${-c.ry}deg) translate3d(${-c.x}px,${-c.y}px,${c.z}px)`;
 for(const it of s.items){if(it.text&&!it.w){it.d.style.display='block';it.w=it.d.offsetWidth;it.h=it.d.offsetHeight}const q={x:0,y:0,z:0,s:1,sx:1,rx:0,ry:0,rz:0,o:1,b:0,...it.p,...(it.fn?it.fn(T,it.d)||{}:{})};if(it.L)q.s*=it.fit??=fit(it,q);
  let op=q.o;if(it.out)op*=1-lin(T,it.out,it.out+.25);if(it.text&&T<it.t0-.02)op=0;
  const dz=q.z+c.z-kz;if(op<=0||dz>1500){it.d.style.display='none';continue}it.d.style.display='block';
  it.d.style.opacity=op*(1-lin(dz,1050,1450));it.d.style.transform=`translate3d(${q.x}px,${q.y}px,${q.z}px) rotateZ(${q.rz}deg) rotateY(${q.ry}deg) rotateX(${q.rx}deg) scale(${q.s*q.sx},${q.s}) translate(${-it.w/2}px,${-it.h/2}px)`;
  let bl=q.nb?0:Math.max(0,Math.abs(dz-c.f)-140)*.011;bl=Math.min(16,bl+q.b)/q.s;bl=Math.round(bl*4)/4;it.d.style.filter=(bl>.3?`blur(${bl}px) `:'')+(q.br?`brightness(${q.br})`:'')||'none';
  if(it.L){const n=it.L.length,D=it.t1-it.t0;it.L.forEach((l,i)=>{const a=it.t0+D*.72*i/Math.max(1,n),k=lin(T,a,a+Math.max(.16,D*.3)),e=eo(k);if(k>=1){l.style.opacity=1;l.style.transform='none';return}l.style.opacity=C(0,1,k*1.8);
   l.style.transform=it.st=='rise'?`translateY(${(1-e)*.55}em) rotate(${(1-e)*14}deg)`:it.st=='pop'?`scale(${back(k)})`:it.st=='drop'?`translateY(${-(1-e)*1.1}em) rotate(${-(1-e)*20}deg)`:it.st=='slam'?`scale(${1+(1-e)*1.6})`:`translateX(${(1-e)*.4}em)`})}
 }
 const g=s.cv.getContext('2d');g.clearRect(0,0,1080,1920);if(s.o.fx)s.o.fx(g,T,T-s.a);
 // смена сцены: рывок камеры со смазом и вспышка
 const e=lin(T,s.b-.2,s.b),i=1-lin(T,s.a,s.a+.26),din=s.o.in||'',dout=s.o.out||'';let tx=0,ty=0,bx=0,by=0,sc=1;
 const ap=(d,k,sg)=>{if(d=='L'){tx+=sg*-1000*k;bx+=70*k}if(d=='R'){tx+=sg*1000*k;bx+=70*k}if(d=='U'){ty+=sg*-1500*k;by+=80*k}if(d=='D'){ty+=sg*1500*k;by+=80*k}if(d=='Z'){sc*=1+sg*.55*k;bx+=14*k;by+=14*k}};
 ap(dout,ei(e),1);ap(din,ei(i),-1);
 s.el.style.transform=tx||ty||sc!=1?`translate(${tx}px,${ty}px) scale(${sc})`:'none';document.getElementById('mbg').setAttribute('stdDeviation',`${bx} ${by}`);s.w.style.filter='none';stage.style.background=s.o.edge||'#000';s.el.style.filter=bx+by>.5?'url(#mb)':'none';
 }
 let fl=0;for(const[t,p]of FLASH){fl=Math.max(fl,T>=t?p*(1-lin(T,t,t+.32))**2:p*lin(T,t-.07,t)**2)}fx.style.opacity=fl;
 blk.style.opacity=Math.max(1-lin(T,0,.35),lin(T,DUR-.45,DUR-.03));
}
const FLASH=[[DROP,1],[DROP+BAR*2,.0],[DROP+LP,1],[DROP+BAR*6,.0],[DROP+BAR*7,.9],[END,1]];
// частицы
const dust=(col,n=46,up=1,sz=1,seed=5)=>(g,T)=>{const r=rnd(seed);g.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const x0=r()*1200,y0=r()*2100,v=60+r()*260,a=r()*6.3,z=(1+r()*r()*9)*sz,x=x0+Math.sin(T*1.3+a)*50,y=((y0-up*v*T)%2100+2100)%2100-90,k=.35+.65*Math.abs(Math.sin(T*3+a));g.globalAlpha=k*(z>7?.35:.9);const G=g.createRadialGradient(x,y,0,x,y,z*2.4);G.addColorStop(0,col[i%col.length]);G.addColorStop(z>7?.7:.35,col[i%col.length]);G.addColorStop(1,'transparent');g.fillStyle=G;g.beginPath();g.ellipse(x,y,z*2.4,z*3.4,Math.sin(a+T)*.5,0,7);g.fill()}g.globalAlpha=1;g.globalCompositeOperation='source-over'};

const GLOW=(c,r)=>`<div style="width:${r*2}px;height:${r*2}px;background:radial-gradient(circle,${c},transparent 68%)"></div>`;
const flip=h=>`<div style="transform:scaleX(-1)">${h}</div>`;
const W1=[3.22,3.88,4.38,4.82,5.30,6.4],W2=[6.91,7.59,8.05,8.53,8.99,9.45,9.77,10.1],W3=[10.61,11.27,11.85,12.21,12.97,13.55,13.9],W4=[14.29,14.78,15.46,16.14,16.64,17.32,17.7];
const S=DROP,B=i=>DROP+BAR*i,P2=a=>a.map(t=>t+LP);

// 0 — остров, он один ждёт
scene(0,S,'linear-gradient(#efe6da,#e2d3c4)',[[0,{z:-500,y:-120,ry:-9}],[S-.35,{z:-60,y:-20,ry:5},x=>x],[S,{z:900,x:190,y:30,ry:0},ei]],()=>{
 O(GLOW('#ffffffcc',700),1400,1400,{x:180,y:-420,z:-700});
 const isl=T=>({y:200+Math.sin(T*1.6)*14});
 O(ART.island(),1100,1000,{x:0,y:200,s:.96},isl);
 O(GLOW('#ffd24a99',200),400,400,{x:264,y:-120,z:6},T=>({...isl(T),y:isl(T).y-330}));
 O(ART.guySit(),300,330,{x:135,z:8,s:.6},T=>({y:isl(T).y-107}));
 T('КҮТЕ,',.12,.8,{x:-190,y:-600,z:-160,size:360,ry:14,rz:-4},{c:'#c81f3c',st:'drop'});
 T('КҮТЕ',1.45,2.2,{x:190,y:-350,z:-380,size:460,ry:-10,rz:-4},{c:'#c81f3c',ol:5,st:'drop'});
},{edge:'#e8dccf',kick:0});

// 1 — Күтемін сенің маған деген сезімдеріңді
scene(S,B(1),'radial-gradient(circle at 50% 40%,#fff,#ece7e2)',[[S,{x:-60,y:-330,z:560,ry:-16,f:560}],[4.3,{x:0,y:-120,z:60,ry:-5,f:0},eo],[5.2,{x:20,y:-40,z:0,ry:4},x=>x],[B(1),{x:0,y:70,z:70,ry:5},eio]],()=>{
 const w=W1;
 T('КҮТЕМІН',w[0],w[1],{x:0,y:-470,z:-330,size:520,rz:-5},{c:'#e9a9b0',st:'rise'});
 T('СЕНІҢ',w[1],w[2],{x:-310,y:-240,z:-90,mw:440,size:240,ry:22},{c:'#14110f'});
 T('МАҒАН',w[2],w[3],{x:330,y:-90,z:-60,mw:430,size:240,ry:-22},{c:'#c81f3c',st:'drop'});
 T('ДЕГЕН',w[3],w[4],{x:-325,y:50,z:-90,mw:430,size:230,ry:22},{c:'#14110f',ol:5});
 O(`<div style="width:560px;height:90px;border-radius:50%;background:#14110f"></div>`,560,90,{x:0,y:760,z:-10,o:.16,b:10});
 O(ART.guy(),400,960,{x:0,y:200,s:1.2},T=>({rz:Math.sin(T*1.7)*.6}));
 O(ART.heart(),500,520,{x:-28,y:20,z:70},T=>{const k=lin(T,5.2,5.6);return{o:k>0?1:0,s:.02+back(k)*(.36+kick(T)*.07),y:20-eo(k)*40,rz:-8}});
 T('СЕЗІМ',w[4],w[4]+.5,{x:0,y:400,z:180,size:460,rz:-4},{c:'#c81f3c',st:'slam'});
 T('ДЕРІҢДІ',w[4]+.45,w[5],{x:0,y:660,z:200,size:400,rz:-4},{c:'#14110f',st:'slam'});
},{out:'U',edge:'#ece7e2'});

// 2 — ночь, сигнальный огонь
scene(B(1),B(2),'linear-gradient(#050a24,#13245c 55%,#5a3a7a)',[[B(1),{y:-500,z:-150,ry:8}],[7.7,{y:-260,z:0,ry:3},eo],[8.9,{y:-60,z:60,ry:-6}],[9.7,{y:-230,z:-60,ry:-3}],[B(2),{y:-420,z:260,x:60,ry:4},ei]],()=>{
 const w=W2,r=rnd(9);let st='';for(let i=0;i<150;i++)st+=`<circle cx="${r()*2600}" cy="${r()*2000}" r="${1+r()*3.5}" fill="#fff" opacity="${.3+r()*.7}"/>`;
 O(svg(2600,2000,st),2600,2000,{y:-600,z:-900,nb:1});
 O(GLOW('#9fc4ff88',800),1600,1600,{x:-120,y:-560,z:-650});O(ART.moon(),700,700,{x:-120,y:-560,z:-600,s:1.5});
 T('КҮТЕМІН',w[0],w[1],{x:-120,y:-640,z:-560,size:290,rz:-6,mw:800},{c:'#1c2f6e',out:9.3});
 T('СЕНІ',w[1],w[2],{x:-100,y:-400,z:-550,size:320,rz:-6,mw:600},{c:'#c81f3c',st:'pop',out:9.3});
 O(ART.city(3,'#0b1438'),2200,700,{x:0,y:330,z:-520,s:1.1});O(ART.city(8,'#070d26'),2200,700,{x:-160,y:520,z:-260});
 T('МАҒАН',w[2],w[3],{x:-220,y:-90,z:-160,mw:560,size:300,ry:20,rz:-6},{c:'#a8c8ea'});
 T('ДЕРЕУ',w[3],w[4],{x:-220,y:170,z:-100,mw:540,size:300,ry:20,rz:-6},{c:'#ffd24a',ol:6,st:'side'});
 O(ART.roof(),1600,700,{x:0,y:1010,z:-10});
 O(ART.guyBack(),400,960,{x:230,y:300,s:1.05});
 const fire=T=>{const k=lin(T,8.95,9.45);return[mix(368,150,eo(k)),mix(-270,-760,eo(k)),k]};
 O(GLOW('#ff5a3cee',240),480,480,{z:30,nb:1},T=>{const[x,y,k]=fire(T);return{x,y,s:.7+.25*Math.sin(T*40)+kick(T)*.5+k*2.2*(1-lin(T,9.45,10.4)*.4)}});
 O(GLOW('#fff6d0',60),120,120,{z:34,nb:1},T=>{const[x,y,k]=fire(T);return{x,y,s:1+k+.2*Math.sin(T*50)}});
 T('БЕЛГІ',w[4],w[5],{x:0,y:-790,z:60,size:440,rz:4},{c:'#fff3d6',glow:50,gc:'#ff4a2c',st:'slam'});
 T('БЕР ЕНДІ!',w[5],w[7],{x:0,y:-440,z:110,size:330,rz:4},{c:'#ff6a4a',glow:30,gc:'#ff3a1c',st:'slam'});
},{in:'U',out:'Z',edge:'#0a1440',fx:(g,T)=>{const k=lin(T,8.95,9.3);if(k>0){g.globalAlpha=k;dust(['#ff7a3c','#ffd24a','#ff4a2c'],60,-.8,.8)(g,T);g.globalAlpha=1}}});

// 3 — шахматы: какой следующий ход?
scene(B(2),B(3),'radial-gradient(circle at 50% 35%,#5a1026,#1b0610 75%)',[[B(2),{x:260,y:-500,z:500,ry:20,rx:-14,f:400}],[11.3,{x:0,y:-190,z:0,ry:10,rx:-9},eo],[12.8,{x:-30,y:-170,z:60,ry:-9,rx:-8},x=>x],[13.45,{x:0,y:-240,z:90,ry:-3,rx:-6}],[B(3),{x:0,y:-300,z:420,ry:0,rx:-2},ei]],()=>{
 const w=W3;
 O(ART.board(),2400,2400,{x:0,y:700,z:-300,rx:90,s:1.15,nb:1});
 T('КҮТЕМІН',w[0],w[1],{x:0,y:-760,z:-420,size:500},{c:'#f4ead8',st:'drop'});
 T('СЕНІ',w[1],w[2],{x:0,y:-360,z:-420,size:480},{c:'#ff8a9c',ol:6,st:'drop'});
 O(ART.queen('#3a1b2b','#1f0c17','#7a3a55'),300,620,{x:-560,y:230,z:-900,s:1.4});O(ART.king('#3a1b2b','#1f0c17','#7a3a55'),300,620,{x:600,y:230,z:-900,s:1.4});
 O(`<div style="width:340px;height:90px;border-radius:50%;background:#000"></div>`,340,90,{x:280,y:690,z:-206,rx:80,o:.5,b:6});
 O(ART.queen(GR,GRd,'#ff7b8d'),300,620,{x:285,y:330,z:-200,s:1.2});
 O(ART.king('#f4ead8','#c7b394','#fff'),300,620,{z:-10,s:1.2},T=>{const k=eio(lin(T,12.2,12.7));return{x:-300+k*130,y:330-Math.sin(k*3.14)*230,rz:Math.sin(k*3.14)*10}});
 T('ЕНДІ',w[2],w[3],{x:-270,y:-120,z:20,mw:400,size:230,ry:14},{c:'#ffd24a',out:12.95});
 T('КЕЛЕСІ',w[3],w[4],{x:205,y:-120,z:40,mw:540,size:270,ry:-14},{c:'#ffd24a',st:'pop',out:12.95});
 T('АМАЛЫМ',w[4],w[5],{x:0,y:-130,z:130,size:410,rz:-4},{c:'#fff',glow:26,gc:'#000',st:'slam'});
 T('НЕ?',w[5],w[6],{x:0,y:250,z:200,size:520,rz:-4},{c:'#ffd24a',glow:30,gc:'#000',st:'slam'});
},{in:'Z',out:'L',edge:'#2a0a16',fx:dust(['#ff5a6e55','#ffd24a88'],26,.3,1.1)});

// 4 — лицом к лицу, письмо между ними
scene(B(3),B(4),'radial-gradient(circle at 50% 45%,#7a1f12,#170a14 70%)',[[B(3),{x:-190,z:300,y:-60,ry:-10,f:100}],[15.2,{x:-60,z:40,y:-40,ry:-4},eo],[16.1,{x:60,z:40,y:-20,ry:5}],[17.3,{x:20,z:0,y:20,ry:0}],[B(4),{x:0,z:760,y:-30,rz:-5},ei]],()=>{
 const w=W4,st={c:'#fff3e2'};
 T('МАҒАН',w[0],w[1],{x:0,y:-770,z:-220,size:470},{...st,st:'drop'});
 T('ЖАУАБЫН',w[1],w[2],{x:0,y:-425,z:-220,size:470},{c:'#ffc52e',st:'drop'});
 T('БЕР',w[2],w[3],{x:0,y:30,z:-220,size:620},{c:'#ff6a4a',ol:7,st:'slam'});
 O(ART.him(),760,1250,{z:0,s:1.05},T=>({x:-385+eo(lin(T,B(3),15))*30+Math.sin(T*1.3)*5,y:290}));
 O(flip(ART.her()),760,1250,{z:0,s:1.05},T=>({x:395-eo(lin(T,B(3),15))*30-Math.sin(T*1.3)*5,y:310}));
 O(GLOW('#ffb04acc',240),480,480,{x:5,y:250,z:20,nb:1},T=>({s:1+kick(T)*.3}));
 O(ART.envelope(),420,300,{z:40},T=>({x:5,y:250+Math.sin(T*2.4)*16,s:.6*back(lin(T,14.35,14.8))+.001+kick(T)*.05,rz:Math.sin(T*1.9)*7,ry:Math.sin(T*1.5)*25}));
 T('МАҒАН',w[3],w[4],{x:-170,y:500,z:160,mw:560,size:280,rz:-6,ry:12},{...st,glow:20,gc:'#000',st:'side'});
 T('ЖАУАБЫН',w[4],w[5],{x:20,y:720,z:190,size:360,rz:-4},{c:'#ffc52e',glow:24,gc:'#000',st:'rise'});
 T('БЕР!',w[5],w[6],{x:260,y:460,z:230,mw:380,size:330,rz:7},{c:'#ff5a3c',glow:24,gc:'#000',st:'slam'});
},{in:'L',edge:'#2a0e14',fx:dust(['#ff9a3c','#ffd24a','#ff5a2c'],50)});

// 5 — песочные часы
scene(B(4),B(5),'linear-gradient(150deg,#ffcf5a,#ff8f3a)',[[B(4),{z:820,y:-20,rz:12,f:700}],[18.9,{z:0,y:-60,rz:0,ry:-9},eo],[20,{z:30,y:0,ry:8},x=>x],[B(5),{z:140,y:130,ry:0},eio]],()=>{
 const w=P2(W1);
 T('КҮТЕМІН',w[0],w[1],{x:0,y:-690,z:-260,size:530},{c:'#fff3d6',st:'rise'});
 T('СЕНІҢ',w[1],w[2],{x:-345,y:-300,z:-60,size:215,rz:-90},{c:'#3a1b2b'});
 T('МАҒАН',w[2],w[3],{x:370,y:-180,z:-60,size:230,rz:90},{c:'#c81f3c'});
 T('ДЕГЕН',w[3],w[4],{x:-355,y:240,z:-60,size:220,rz:-90},{c:'#3a1b2b',ol:5});
 O(`<div style="width:760px;height:110px;border-radius:50%;background:#7a2a10"></div>`,760,110,{x:0,y:480,z:-20,o:.4,b:12});
 O(ART.glass(),520,900,{x:0,y:-10,s:1.1},(T,d)=>{const k=lin(T,B(4),B(5)),q=n=>d._q??={a:d.querySelector('.sandT'),b:d.querySelector('.sandT2'),c:d.querySelector('.sandB')},e=q();e.a.setAttribute('y',150+k*230);e.b.setAttribute('y',150+k*230);e.c.setAttribute('transform',`translate(0 ${200-k*190})`);return{rz:180*(1-eo(lin(T,B(4),B(4)+.85)))+Math.sin(T*2)*1.2}});
 O(ART.heart(),500,520,{x:0,z:14},T=>({y:mix(-300,-190,lin(T,B(4)+.4,B(5))),s:.3+kick(T)*.05,rz:Math.sin(T*2)*6,o:lin(T,B(4)+.7,B(4)+.95)}));
 T('СЕЗІМ',w[4],w[4]+.5,{x:0,y:470,z:180,size:460,rz:-3},{c:'#c81f3c',st:'slam'});
 T('ДЕРІҢДІ',w[4]+.45,w[5],{x:0,y:740,z:200,size:400,rz:-3},{c:'#3a1b2b',st:'slam'});
},{out:'R',edge:'#ffa53f',fx:dust(['#fff3d6'],30,-.4,.8)});

// 6 — переписка: слова приходят сообщениями
const bub=(t,me)=>`<div style="padding:26px 44px 34px;border-radius:52px;border-bottom-${me?'right':'left'}-radius:12px;background:${me?'#e9a41c':'#43307a'};color:${me?'#1a1030':'#fff'};font:400 124px/1 S;white-space:nowrap">${t}</div>`;
scene(B(5),B(6),'radial-gradient(circle at 50% 50%,#6a2fa0,#150a2c 75%)',[[B(5),{x:-200,y:-250,z:-250,ry:24,rx:4}],[22.5,{y:-200,z:120,ry:14,rx:3},eo],[24,{y:40,z:200,ry:-12,rx:0},x=>x],[24.7,{y:150,z:120,ry:-6}],[B(6),{y:190,z:480,ry:0},ei]],()=>{
 const w=P2(W2);
 T('КҮТЕМІН',w[0],w[1],{x:0,y:-830,z:-520,size:700},{c:'#a46be0',ol:7});T('КҮТЕМІН',w[0]+.1,w[1]+.1,{x:0,y:560,z:-520,size:700},{c:'#a46be0',ol:7});
 O(GLOW('#b06bff88',800),1600,1600,{z:-300});O(ART.phone(),760,1500,{});
 const say=(t,at,y,me)=>{const it=O(bub(t,me),0,0,{y,z:36});it.text=1;it.t0=at;it.fn=T=>({x:me?310-it.w/2:-310+it.w/2,s:.001+back(lin(T,at-.03,at+.2)),rz:(1-eo(lin(T,at,at+.25)))*(me?8:-8)});return it};
 say('КҮТЕМІН',w[0],-440,1);say('СЕНІ',w[1],-240,1);say('МАҒАН',w[2],-40,1);say('ДЕРЕУ',w[3],160,1);
 O(`<div style="display:flex;gap:20px;padding:40px 46px;border-radius:52px;border-bottom-left-radius:12px;background:#43307a">${'<i style="width:28px;height:28px;border-radius:50%;background:#fff"></i>'.repeat(3)}</div>`,232,108,{x:-194,y:350,z:40},(T,d)=>{[...d.querySelectorAll('i')].forEach((e,i)=>{const k=Math.max(0,Math.sin(T*9-i*.9));e.style.transform=`translateY(${-k*16}px)`;e.style.opacity=.45+k*.55});return{s:.001+back(lin(T,w[3]+.25,w[3]+.45))}});
 T('БЕЛГІ',w[4],w[5],{x:-40,y:180,z:240,size:480,rz:-6},{c:'#fff',glow:44,gc:'#ff3a78',st:'slam'});
 T('БЕР',w[5],w[6],{x:-230,y:530,z:240,mw:370,size:400,rz:-6},{c:'#ffc52e',glow:30,gc:'#150a2c',st:'slam'});
 T('ЕНДІ!',w[6],w[7]+.1,{x:165,y:580,z:250,mw:400,size:400,rz:-6},{c:'#ff5a8a',glow:30,gc:'#150a2c',st:'slam'});
},{in:'R',out:'Z',edge:'#2a1450',fx:dust(['#ff7ab8aa','#b06bffaa'],30,.4,1.2)});

// 7 — лабиринт
scene(B(6),B(7),'#c9d9d4',[[B(6),{z:900,y:-120,rz:30,rx:0,f:900}],[26.2,{z:-150,y:0,rz:6,rx:0},eo],[27.6,{z:-200,y:20,rz:-8,rx:22}],[28.2,{z:-160,y:60,rz:-3,rx:16}],[B(7),{z:-1100,y:0,rz:-26,rx:0},ei]],()=>{
 const w=P2(W3);
 O('<div style="width:2200px;height:2200px;background:#e4efe9"></div>',2200,2200,{z:-60,nb:1});
 for(let i=0;i<8;i++)O(ART.maze(i==7?'#2f8f83':i%2?'#134840':'#0f3b35',30),2200,2200,{z:-60+i*11,nb:1});
 O(GLOW('#ffd24a',150),300,300,{x:0,y:0,z:0,nb:1},T=>({s:1+kick(T)*.5}));
 O(ART.guy(),400,960,{x:0,y:-18,z:60,s:.2,nb:1},T=>({rz:Math.sin(T*3)*3}));
 T('КҮТЕМІН',w[0],w[1],{x:0,y:-590,z:120,size:460,rz:4},{c:'#c81f3c',st:'drop'});
 T('СЕНІ',w[1],w[2],{x:0,y:-290,z:120,size:380,rz:4},{c:'#14110f',st:'drop'});
 T('ЕНДІ',w[2],w[3],{x:-280,y:150,z:130,mw:380,size:250},{c:'#14110f',st:'pop'});
 T('КЕЛЕСІ',w[3],w[4],{x:200,y:150,z:140,mw:520,size:290},{c:'#c81f3c',st:'pop'});
 T('АМАЛЫМ',w[4],w[5],{x:0,y:420,z:200,size:430,rz:-3},{c:'#14110f',st:'slam'});
 T('НЕ?',w[5],w[6],{x:0,y:730,z:220,size:500,rz:-3},{c:'#c81f3c',st:'slam'});
},{in:'Z',edge:'#c9d9d4'});

// 8 — разбитое сердце
scene(B(7),END,'linear-gradient(100deg,#e9a41c 0 47%,#b51835 53%)',[[B(7),{z:700,rz:-10,f:600}],[29.9,{z:0,rz:0,ry:-6},eo],[31,{z:40,ry:6}],[32,{z:0,ry:0}],[END,{z:1050,y:-60},ei]],()=>{
 const w=P2(W4),gap=T=>eo(lin(T,w[3]-.1,w[3]+.35))*90+eo(lin(T,w[5]-.05,w[5]+.25))*70+kick(T)*12;
 O(ART.him(),760,1250,{y:480,z:-420,s:1.4},T=>({x:-480-gap(T)*.4,o:1}));O(flip(ART.her()),760,1250,{y:500,z:-420,s:1.4},T=>({x:490+gap(T)*.4}));
 T('МАҒАН',w[0],w[1],{x:0,y:-720,z:-60,size:420},{c:'#fff3e2',glow:16,gc:'#3a0b1688',st:'drop'});
 const G={y:-30,s:1.5};
 O(GLOW('#fff3c0cc',420),840,840,{y:-20,z:-30,nb:1},T=>({s:.2+gap(T)/110}));
 O(ART.heartL(),500,520,{...G},T=>({x:-gap(T)*.8,rz:-gap(T)*.07}));O(ART.heartR(),500,520,{...G,z:-1},T=>({x:gap(T)*.8,rz:gap(T)*.07}));
 T('ЖАУА',w[1],w[1]+.3,{y:-110,z:30,size:185,mw:250,rz:-6},{c:'#fff',fn:T=>({x:-168-gap(T)*.8})});T('БЫН',w[1]+.3,w[2],{y:-130,z:30,size:185,mw:210,rz:6},{c:'#fff',fn:T=>({x:180+gap(T)*.8})});
 T('БЕР',w[2],w[3],{x:0,y:90,z:60,size:300},{c:'#ffd24a',glow:20,gc:'#4a0510',st:'slam',out:w[3]-.15});
 T('МАҒАН',w[3],w[4],{x:-150,y:440,z:140,size:290,rz:-5},{c:'#fff3e2',glow:24,gc:'#3a0b16',st:'side'});
 T('ЖАУАБЫН',w[4],w[5],{x:0,y:690,z:170,size:380,rz:-4},{c:'#ffd24a',glow:24,gc:'#3a0b16',st:'rise'});
 T('БЕР!',w[5],w[6],{x:0,y:60,z:240,size:620,rz:5},{c:'#fff',glow:40,gc:'#d8102e',st:'slam'});
},{edge:'#7a1020',fx:dust(['#ffd24a','#fff3d6','#ff7a5a'],44)});

// 9 — её взгляд
scene(END,DUR+1,SK,[[END,{x:-328,y:-66,z:1210,rz:-8,f:1210}],[33.3,{x:-328,y:-60,z:900,rz:-3,f:900},eo],[34.3,{x:0,y:60,z:-260,f:-260},eio],[DUR,{x:0,y:40,z:-140,f:-140},x=>x]],()=>{
 O(ART.eyes(),1500,1500,{x:0,y:20,z:0,s:.8,nb:1});
 // отражение: он ждёт внутри зрачка
 const e=[-328,-52];O(GLOW('#ffd24a99',60),120,120,{x:e[0],y:e[1],z:4,nb:1},T=>({s:.8+.1*Math.sin(T*5)}));O(ART.guy(),400,960,{x:e[0],y:e[1]+4,z:6,s:.09,nb:1});
 // моргание
 for(const s of[-1,1])O(`<div style="width:520px;height:250px;background:${SK};border-bottom:20px solid ${K};border-radius:46% 46% 50% 50%"></div>`,520,250,{x:s*320,z:9,nb:1},T=>{const k=Math.max(0,1-Math.abs(T-34.02)/.13);return{y:-190+k*110,s:.86,o:k>.02?1:0}});
 T('АҺ,',END+.25,END+.75,{x:-328,y:-190,z:60,size:120,rz:-5},{c:'#fff',glow:14,gc:'#5a1020',st:'pop',out:33.4});
 T('ҚАЛАЙ',33.5,34.1,{x:0,y:-690,z:80,size:520,rz:-3},{c:'#ff5f80',st:'drop'});
 T('ҚАРАЙСЫҢ?',34.0,34.75,{x:0,y:860,z:90,size:460,rz:-3,mw:1080},{c:'#fff',glow:26,gc:'#4a0510',st:'slam'});
},{edge:SK,kick:0});

stage.insertAdjacentHTML('beforeend',`<svg width=0 height=0 style="position:absolute"><filter id=mb x="-15%" y="-15%" width="130%" height="130%"><feGaussianBlur id=mbg stdDeviation="0 0"/></filter></svg><div class=full style="backdrop-filter:blur(7px);-webkit-mask:radial-gradient(ellipse 66% 60% at 50% 50%,transparent 74%,#000 108%)"></div><div class=full style="background:radial-gradient(ellipse 80% 75% at 50% 50%,transparent 60%,#0005)"></div><div id=fx class=full style="background:#fff"></div><div id=blk class=full style="background:#000"></div>`);
const fx=document.getElementById('fx'),blk=document.getElementById('blk');
const ready=Promise.all(['Ү','a','К'].map(c=>document.fonts.load('400 100px S',c)));
if(location.hash=='#play'){ready.then(()=>{const t=performance.now();(function f(){frame((performance.now()-t)/1000%DUR);requestAnimationFrame(f)})()})}
