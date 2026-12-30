// Неоновый 2.5D-полёт под «Айыптама». T — секунды трека; времена слов — из выравнивания по вокалу.
const DUR=18.16,C=(a,b,x)=>Math.max(a,Math.min(b,x)),lin=(t,a,b)=>C(0,1,(t-a)/(b-a)),eo=x=>1-(1-x)**3,ei=x=>x**3,eio=x=>x<.5?4*x**3:1-(2-2*x)**3/2,id=x=>x,mix=(a,b,k)=>a+(b-a)*k,back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2;
const rnd=s=>()=>((s=Math.imul(s^s>>>15,1|s)+0x6D2B79F5|0,(s^s>>>14)>>>0)/4294967296);
const BT=.4684,B0=3.08,kick=T=>Math.exp(-(((T-B0)%BT+BT)%BT)*8);
const stage=document.getElementById('stage'),scenes=[];let cur;
const W='#fdfdf6',Y='#ffe21a',R='#ff2636',S='#ff9a86',INK='#17100f',CR='#e0143c';
function scene(a,b,bg,cam,build,edge){const el=document.createElement('div');el.className='sc';el.innerHTML='<div class="full bg"></div><div class=w></div>';stage.append(el);cur={a,b,bg,cam,el,w:el.querySelector('.w'),be:el.querySelector('.bg'),items:[]};scenes.push(cur);build()}
function add(d,w,h,p,fn){d.classList.add('o');cur.w.append(d);const it={d,w,h,p,fn};cur.items.push(it);return it}
function I(name,w,p,fn,flip){const d=document.createElement('div');d.innerHTML=`<img src="img/${name}.png" width=${w} height=${w} style="${flip?'transform:scaleX(-1)':''}">`;return add(d,w,w,p,fn)}
function H(html,w,h,p,fn){const d=document.createElement('div');d.innerHTML=html;return add(d,w,h,p,fn)}
// строка: [[слово,t0,t1],...]; буквы слетаются из точек
function T(words,size,p,o={}){const d=document.createElement('div');d.className='t';const c=o.c||W,g=o.g||c;
 d.style.cssText=`padding:${o.ink?.25:.95}em;font:${o.wt||500} ${size}px/1.05 H;color:${c};letter-spacing:.02em;`+(o.ink?'':`text-shadow:0 0 ${size*.05}px ${c},0 0 ${size*.16}px ${g},0 0 ${size*.4}px ${g},0 0 ${size*.75}px ${g}88`);
 const L=[];words.forEach(([w,a,b],i)=>{const n=[...w].length;[...w].forEach((ch,j)=>{const s=document.createElement('span');s.textContent=ch;d.append(s);const t=a-.05+(b-a)*.75*j/n;L.push({s,t,e:t+Math.max(.17,(b-a)*.3),j,n})});if(i<words.length-1){const s=document.createElement('span');s.innerHTML='&nbsp;';d.append(s)}});
 const it=add(d,0,0,p,o.fn);Object.assign(it,{L,size,out:o.out,text:1,sy:o.sy||1,st:o.st||'fly',t0:words[0][1]-.06,seed:cur.items.length});return it}
const kf=(K,T)=>{let i=0;while(i<K.length-1&&T>=K[i+1][0])i++;const A=K[i],B=K[Math.min(i+1,K.length-1)],k=A===B?0:(B[2]||eio)(lin(T,A[0],B[0])),r={};for(const n of['x','y','z','rx','ry','rz','f'])r[n]=mix(A[1][n]||0,B[1][n]||0,k);return r};
const camAt=(s,T)=>{const c=kf(s.cam,T);c.x+=Math.sin(T*1.1)*14;c.y+=Math.cos(T*.9)*12;c.rz+=Math.sin(T*.8)*.8;return c};
function speed(T,dt){const s=scenes.find(s=>T>=s.a&&T<s.b);if(!s||T+dt>=s.b)return 0;const a=camAt(s,T),b=camAt(s,T+dt);return Math.hypot(b.x-a.x,b.y-a.y)+Math.abs(b.z-a.z)*.55+(Math.abs(b.rz-a.rz)+Math.abs(b.ry-a.ry)*.8+Math.abs(b.rx-a.rx)*.6)*13}
function frame(T,TB=T,mb=0){for(const s of scenes){const on=TB>=s.a&&TB<s.b;s.el.style.display=on?'block':'none';if(!on)continue;
 s.be.style.background=typeof s.bg=='function'?s.bg(TB):s.bg;const c=camAt(s,T),kz=kick(TB)*22;
 s.w.style.transform=`rotateZ(${-c.rz}deg) rotateX(${-c.rx}deg) rotateY(${-c.ry}deg) translate3d(${-c.x}px,${-c.y}px,${c.z+kz}px)`;
 const cy=Math.cos(c.ry/57.3),sy=Math.sin(c.ry/57.3);
 for(const it of s.items){if(it.text&&!it.w){it.d.style.display='block';it.w=it.d.offsetWidth;it.h=it.d.offsetHeight}
  const q={x:0,y:0,z:0,s:1,rx:0,ry:0,rz:0,o:1,b:0,...it.p,...(it.fn?it.fn(T,it):{})};let op=q.o;if(it.out)op*=1-lin(T,it.out,it.out+.3);if(it.text&&T<it.t0)op=0;
  // глубина относительно объектива с учётом поворота камеры
  const X=q.x-c.x,Z=q.z+c.z,dz=Z*cy+X*sy;if(op<=.004||dz>1330||dz<-9000){it.d.style.display='none';continue}
  it.d.style.display='block';it.d.style.opacity=op*(1-lin(dz,1050,1320));it.d.style.transform=`translate3d(${q.x}px,${q.y}px,${q.z}px) rotateZ(${q.rz}deg) rotateY(${q.ry}deg) rotateX(${q.rx}deg) scale(${q.s},${q.s*(it.sy||1)}) translate(${-it.w/2}px,${-it.h/2}px)`;
  let bl=q.nb?0:Math.min(20,Math.max(0,Math.abs(dz-c.f)-130)*.017+q.b+mb)/q.s;bl=Math.round(bl*3)/3;
  it.d.style.filter=((it.text?`url(#r${(Math.floor(TB*9)+it.seed)%3}) `:'')+(bl>.4?`blur(${bl}px)`:''))||'none';
  if(it.L)for(const l of it.L){const k=lin(T,l.t,l.e),e=eo(k),m=l.j-(l.n-1)/2;if(k<=0){l.s.style.opacity=0;continue}if(k>=1){l.s.style.opacity=1;l.s.style.transform='none';continue}l.s.style.opacity=C(0,1,k*2)*(it.st=='fly'?.6+.4*Math.abs(Math.sin(T*47+l.j)):1);
   l.s.style.transform=it.st=='slam'?`scale(${mix(2.6,1,e)}) rotate(${(1-e)*(l.j%2?14:-14)}deg)`:`translate(${m*.55*(1-e)}em,${(1-e)*.7*Math.sin(l.j*2.1)}em) scale(${mix(.08,1,e)}) rotate(${(1-e)*50}deg)`}
 }}
 edge.style.display=mb>2.5?"none":"block";let f=0;for(const[t,p,d]of FL)f=Math.max(f,TB>=t?p*(1-lin(TB,t,t+d))**2:0);fx.style.opacity=f;blk.style.opacity=Math.max(1-lin(TB,0,.5),lin(TB,DUR-.75,DUR-.08));
}
const glow=(c,r)=>H(`<div style="width:${r*2}px;height:${r*2}px;background:radial-gradient(circle,${c},transparent 68%)"></div>`,r*2,r*2,{});
const G=(c,r,p,fn)=>{const it=glow(c,r);it.p={...p,nb:1};it.fn=fn;return it};
// брызги на белом
function splat(seed,n,w,h,z){const r=rnd(seed);let s='';for(let i=0;i<n;i++){const x=r()*w,y=r()*h,q=(2+r()**5*26),b=r()>.93;s+=`<circle cx="${x}" cy="${y}" r="${q*3.2}" fill="url(#sg)"/><circle cx="${x}" cy="${y}" r="${b?q*1.3:q*.8}" fill="#e00f1c" opacity="${.65+r()*.35}"/>`}
 H(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><defs><radialGradient id="sg"><stop offset="0" stop-color="#ff2a2a" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a4a" stop-opacity="0"/></radialGradient></defs>${s}</svg>`,w,h,{z})}
// бабочка: крылья машут в 3D
const WING='M8 120C20 40 110 -10 190 10C230 24 220 90 170 130C140 150 90 150 60 146C120 160 150 200 130 240C100 280 40 240 8 150Z';
function fly(p,sp,ph,path){const w=s=>`<svg width="230" height="280" viewBox="0 0 230 280" style="position:absolute;left:0;top:0;overflow:visible"><path d="${WING}" fill="#c80d22"/><path d="M14 122C40 70 110 24 176 28C196 50 176 90 140 112C100 130 50 130 14 122ZM16 150C60 156 110 176 112 220C86 244 44 214 16 150Z" fill="#ff3b45"/><path d="M8 120C60 90 120 40 186 22M8 124C70 114 130 100 190 80M10 146C50 170 90 200 116 232" stroke="#2a0509" stroke-width="5" fill="none"/><path d="${WING}" fill="none" stroke="#17060a" stroke-width="11"/></svg>`;
 const it=H(`<div style="width:460px;height:280px;position:relative"><div class=l style="position:absolute;left:230px;top:0;width:230px;height:280px;transform-origin:0 50%">${w()}</div><div class=r style="position:absolute;left:0;top:0;width:230px;height:280px;transform-origin:100% 50%"><div style="transform:scaleX(-1);width:230px;height:280px;position:relative">${w()}</div></div><div style="position:absolute;left:222px;top:70px;width:16px;height:170px;border-radius:9px;background:#17060a"></div></div>`,460,280,p,(T,it)=>{const k=.18+.82*Math.abs(Math.cos(T*sp+ph));it.d.querySelector('.l').style.transform=`scaleX(${k})`;it.d.querySelector('.r').style.transform=`scaleX(${k})`;return path(T)});return it}

// ——— 1. Пустота: падение, ладони, название
const float=(x,y,rz,a=1)=>T=>({x:x+Math.sin(T*1.3)*14*a,y:y+Math.cos(T*1.1)*16*a,rz:rz+Math.sin(T*.9)*4*a});
scene(0,7.2,'radial-gradient(ellipse at 50% 50%,#101010,#050505 70%)',[
 [0,{y:-520,z:-900,rz:-14,f:-500}],[1.35,{y:0,z:0,rz:0},eo],[2.65,{y:-20,z:90,rz:3},id],
 [3.45,{x:2500,y:-40,z:-60,rz:-9,ry:-14}],[4.55,{x:2790,y:-40,z:-60,rz:-2,ry:8},id],[5.35,{x:2290,y:50,z:-40,rz:6,ry:12}],[6.45,{x:2200,y:80,z:20,rz:8,ry:4},id],[7.2,{x:1712,y:290,z:1500,rz:-60,ry:0,f:1200},ei]],()=>{
 G('#ffffff1c',700,{z:-300});
 I('fallA',560,{z:20},T=>{const k=eo(lin(T,0,1.5));return{x:20+Math.sin(T*1.2)*12,y:mix(-1300,-215,k)+Math.sin(T*2)*14,rz:mix(-60,0,k)+Math.sin(T)*5,o:1-lin(T,2.9,3.3)}});
 const hd=s=>T=>{const k=eo(lin(T,.35,1.5));return{x:s*(395+Math.sin(T*1.5)*8),y:mix(900,215,k)+Math.sin(T*1.7+s)*9,rz:s*36,o:1-lin(T,2.9,3.3)}};
 I('hand',640,{z:0},hd(-1));I('hand',640,{z:0},hd(1),1);
 T([['АЙЫПТАМА',1.21,2.1]],150,{x:0,y:80,z:30},{out:2.85});
 // вторая точка пустоты
 G('#ff263622',900,{x:2350,y:80,z:-500},T=>({o:lin(T,4.6,5.2)}));
 I('fallB',860,{z:20},T=>({...float(0,20,4)(T),x:mix(2560,2730,eio(lin(T,4.6,5.3)))+Math.sin(T*1.3)*14}));
 T([['АРМАНДАЙ',3.62,4.24]],190,{x:3050,y:-260,z:-150,ry:-14,rz:7},{out:4.95});
 T([['БЕРМЕ',4.26,4.7]],240,{x:3110,y:-20,z:-60,ry:-14,rz:7},{out:4.95});
 T([['ҚЫЗҒАНЫП',4.72,5.72]],225,{x:2060,y:-90,z:-110,rz:-11},{c:R});
 T([['ӨЗГЕГЕ',5.76,6.5]],310,{x:2060,y:190,z:-60,rz:-11},{c:S,g:'#ff5a44'});
});
// ——— 2. Белое: счастье, о котором мечтал
scene(7.2,9.93,'#f5f1ee',[[7.2,{x:-420,y:120,z:900,rz:34,f:700}],[7.62,{x:-330,y:20,z:0,rz:4,ry:-6},eo],[8.12,{x:-250,y:0,z:40,rz:1,ry:-2},id],[8.42,{x:260,y:-20,z:-160,rz:-3,ry:6},eo],[8.92,{x:360,y:-10,z:-110,rz:-4,ry:8},id],[9.32,{x:1330,y:40,z:-20,rz:3,ry:-8}],[9.72,{x:1420,y:30,z:20,rz:5,ry:-6},id],[9.93,{x:1450,y:30,z:900,rz:20,f:600},ei]],()=>{
 splat(3,230,4600,2400,-700);splat(8,90,3800,1900,-150);
 T([['СЕН',7.26,7.56],['АҢСАҒАН',7.58,8.2]],170,{x:-330,y:200,z:40,rz:5},{out:8.3,c:INK,ink:1});
 T([['БАҚЫТ',8.24,8.9]],480,{x:380,y:-10,z:-240,rz:-4},{out:8.95,c:CR,ink:1,wt:700,sy:1.3,st:'slam'});
 I('fallB',420,{z:60},T=>({x:mix(-200,1110,eio(lin(T,8.2,9.4)))+Math.sin(T*2)*10,y:-140+Math.cos(T*1.7)*14,rz:Math.sin(T*1.4)*14-8}));
 T([['ӨЗГЕ',9.04,9.54]],240,{x:1500,y:-170,z:-30,rz:-7},{c:INK,ink:1});T([['ЕМЕС',9.58,9.86]],290,{x:1580,y:120,z:30,rz:-7},{c:CR,ink:1,wt:700,st:'slam'});
 [[-900,-120,240,520,1],[-960,640,260,520,2],[980,560,-60,400,3],[1130,-330,420,520,4],[2010,330,220,480,5],[-120,-560,-380,360,6]].forEach(([x,y,z,w,n])=>I('balloon',w,{z},T=>({x:x+Math.sin(T*1.6+n)*26,y:y-(T-7.2)*(90+n*14),rz:Math.sin(T*1.9+n)*9})));
});
// ——— 3. Сердце в ладонях: «өзіңде»
scene(9.93,11.03,T=>T>=10.56?'#f5f1ee':'radial-gradient(ellipse at 50% 50%,#141009,#050505 65%)',[[9.93,{z:520,rz:-16,f:500}],[10.3,{z:0,rz:-2},eo],[10.72,{z:60,rz:2},id],[11.03,{z:950,rz:14,y:-10,f:700},ei]],()=>{
 G('#ffd21a66',620,{z:-80},T=>({o:T>=10.56?.0:1}));
 I('hand',760,{z:-20},T=>({x:-420+Math.sin(T*3)*5,y:110,rz:40}));I('hand',760,{z:-20},T=>({x:420-Math.sin(T*3)*5,y:110,rz:-40}),1);
 I('heart',620,{x:0,y:-20,z:10},T=>({s:1+kick(T)*.1}));
 T([['ӨЗІҢДЕ',9.96,10.45]],330,{x:0,y:40,z:120},{c:Y,g:'#ff9d00'});
});
// ——— 4. Зеркало: «мені де бір сәт»
scene(11.03,12.21,'radial-gradient(ellipse at 50% 50%,#151515,#050505 70%)',[[11.03,{x:300,z:-900,rz:22,f:-700}],[11.42,{x:0,z:0,rz:-3},eo],[11.9,{x:0,z:70,rz:-7},id],[12.21,{x:0,y:0,z:1250,rz:-34,f:1100},ei]],()=>{
 G('#ffb84a2e',700,{z:-200});
 I('mirror',860,{z:0},T=>({ry:Math.sin((T-11)*2.2)*16}));
 G('#ff2636aa',150,{x:0,y:10,z:14},T=>({s:.7+kick(T)*.5}));
 I('fallB',350,{x:0,y:15,z:20},T=>({rz:Math.sin(T*2)*8,ry:Math.sin((T-11)*2.2)*16}));
 T([['МЕНІ',11.07,11.42]],165,{x:-590,y:-70,z:30,ry:14,rz:-6});T([['ДЕ',11.5,11.66]],210,{x:-580,y:140,z:50,ry:14,rz:-6});
 T([['БІР',11.73,11.9]],190,{x:560,y:-110,z:30,ry:-14,rz:-6});T([['СӘТ',11.94,12.15]],250,{x:580,y:130,z:60,ry:-14,rz:-6},{c:R});
});
// ——— 5. Белое: «бақытыңа ұқсат»
scene(12.21,14.68,'#f5f1ee',[[12.21,{z:1000,rz:-30,f:800}],[12.62,{x:-60,z:-120,rz:-3,ry:5},eo],[13.35,{x:60,z:-60,rz:2,ry:-6},id],[13.8,{x:1500,y:60,z:0,rz:-6,ry:8}],[14.4,{x:1590,y:50,z:60,rz:-9,ry:2},id],[14.68,{x:1600,y:900,z:300,rz:-20,f:200},ei]],()=>{
 splat(13,230,4800,2600,-700);splat(21,90,4200,2200,-150);
 T([['БАҚЫТЫҢА',12.23,13.3]],335,{x:0,y:-20,z:-200,rz:-3},{out:13.5,c:CR,ink:1,wt:700,sy:1.35,st:'slam'});
 I('fallA',560,{z:50},T=>({x:mix(120,1400,eio(lin(T,13.25,13.95)))+Math.sin(T*2)*10,y:mix(130,-215,eio(lin(T,13.25,13.95)))+Math.cos(T*1.8)*16,rz:Math.sin(T*1.5)*12}));
 T([['ҰҚСАТ',13.67,14.3]],400,{x:1600,y:165,z:0,rz:-6},{c:INK,ink:1,st:'fly'});
 fly({x:0,z:260,s:.9},9,0,T=>({x:-720+(T-12.2)*130,y:-240-Math.sin(T*3)*60,rz:24}));fly({z:120,s:.55},11,1,T=>({x:560+Math.sin(T*2)*60,y:290-(T-12.2)*110,rz:-22}));fly({z:-100,s:.5},10,2,T=>({x:-420+(T-12.2)*60,y:330-(T-12.2)*80,rz:12}));
 fly({z:330,s:.8},9,.5,T=>({x:2150-(T-13)*190,y:-270+Math.sin(T*3)*50,rz:-28}));fly({z:60,s:.5},12,1.4,T=>({x:1180+(T-13)*70,y:330-(T-13)*90,rz:18}));fly({z:150,s:.45},11,2.2,T=>({x:1900,y:-120-(T-13)*60,rz:-8}));
 I('balloon',560,{z:300},T=>({x:900,y:620-(T-12.2)*210,rz:Math.sin(T*2)*8}));I('balloon',420,{z:-60},T=>({x:2300,y:560-(T-12.2)*170,rz:Math.sin(T*2+1)*8}));
});
// ——— 6. Ухо: слова уходят внутрь
const EE=[...'СӨЗІМЕЕЕЕЕЕ'];
scene(14.68,DUR+1,'radial-gradient(ellipse at 45% 50%,#121212,#050505 70%)',[[14.68,{x:200,y:-900,z:-300,rz:-26,f:-200}],[15.05,{x:0,y:0,z:0,rz:-3,ry:4},eo],[15.4,{x:-20,z:30,rz:0,ry:0},id],[16.1,{x:-20,y:20,z:-40,rz:5,ry:-8}],[17.2,{x:60,y:20,z:60,rz:8,ry:-4},id],[DUR,{x:450,y:10,z:980,rz:18,ry:0,f:500},ei]],()=>{
 G('#ffffff18',700,{x:480,z:-250});
 for(let i=0;i<4;i++)H(`<div style="width:900px;height:900px;border-radius:50%;border:7px solid ${i%2?R:W};box-shadow:0 0 30px ${i%2?R:W},inset 0 0 30px ${i%2?R:W}"></div>`,900,900,{x:520,y:-30,z:-60},T=>{const k=((T-14.8)/(BT*4)+i/4)%1;return{s:1.9-1.55*k,o:T<14.8?0:Math.sin(k*3.14)*.55*lin(T,14.8,15.3)}});
 I('ear',900,{x:520,y:-10,z:0},T=>({s:1+kick(T)*.03,rz:-4+Math.sin(T)*2}));
 T([['ҚҰЛАҚ',14.77,15.28]],255,{x:-370,y:-280,z:0,rz:-3});T([['АС',15.31,15.46]],290,{x:-160,y:-50,z:40,rz:-3},{c:R,st:'slam'});
 // «сөзімеее»: буквы тянутся дугой в ухо, уменьшаясь
 EE.forEach((ch,i)=>{const t=i<5?15.47+i*.09:15.92+(i-5)*.13;T([[ch,t,t+.12]],330,{},{c:i<6?Y:'#ffb21a',g:'#ff9d00',fn:T=>{const u=C(0,1,.01+i/10.2+Math.sin(T*1.4)*.008),k=mix(0,1,u),sc=mix(1,.13,k**.8);return{x:mix(-690,455,k**.84),y:mix(215,40,k)+Math.sin(k*3.14)*120,z:mix(120,40,k),s:sc,rz:mix(6,-26,k)}}})});
 I('fallA',300,{z:80},T=>({x:-560+Math.sin(T)*20,y:-70+(T-15)*16,rz:(T-15)*14,o:lin(T,16,16.5)}));
});
const FL=[[7.2,1,.28],[9.93,.0,.2],[10.56,.6,.2],[12.21,1,.3]];
stage.insertAdjacentHTML('beforeend',`<div id=edge class=full style="backdrop-filter:blur(6px);-webkit-mask:radial-gradient(ellipse 62% 66% at 50% 50%,transparent 74%,#000 108%)"></div><div class=full style="background:radial-gradient(ellipse 80% 80% at 50% 50%,transparent 62%,#0003)"></div><div id=fx class=full style="background:#fff"></div><div id=blk class=full style="background:#000"></div>`);
const edge=document.getElementById("edge"),fx=document.getElementById('fx'),blk=document.getElementById('blk');
const ready=Promise.all([500,700].flatMap(w=>['Қ','Б','a'].map(c=>document.fonts.load(w+' 100px H',c)))).then(()=>Promise.all([...document.images].map(i=>i.decode())));
if(location.hash=='#play')ready.then(()=>{const t=performance.now();(function f(){frame((performance.now()-t)/1000%DUR);requestAnimationFrame(f)})()});
