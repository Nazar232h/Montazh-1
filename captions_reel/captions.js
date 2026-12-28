// Kinetic captions composited between background plate and person matte.
const W=1080,H=1920,FPS=30,cv=document.getElementById('c'),X=cv.getContext('2d');
const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c.getContext('2d')};
const L=mk(),P=mk(),S=mk();
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),out=x=>1-(1-cl(x))**4,io=x=>(x=cl(x))<.5?4*x**3:1-(2-2*x)**3/2,
 back=x=>{x=cl(x)-1;return 1+2.4*x**3+1.4*x*x},mix=(a,b,k)=>a+(b-a)*k;
const FONT={serif:s=>`700 ${s}px PF`,sans:s=>`800 ${s}px Sans`,cond:s=>`700 ${s}px Cond`,mono:s=>`500 ${s}px Mono`,monob:s=>`400 ${s}px Mono`};
const TR={serif:-.012,sans:-.035,cond:.07,mono:0,monob:-.03};
const Y='#F4DF4E',INK='#12110f';
let F=[];
// ---------- text ----------
const cache=new Map();
function layout(b){
  if(cache.has(b.id))return cache.get(b.id);
  const ls=b.lines.map(l=>{
    X.font=FONT[l.f](l.s);X.letterSpacing=(TR[l.f]*l.s)+'px';
    let str='',ch=[];l.w.forEach(([w,t],wi)=>{if(wi){str+=' ';ch.push(null)}[...w].forEach((c,i)=>{ch.push({c,t,i,pre:str,wi,n:w.length});str+=c})});
    const g=ch.filter(Boolean);g.forEach(o=>{o.w=X.measureText(o.c).width;o.x=X.measureText(o.pre+o.c).width-o.w});
    const w=X.measureText(str).width;return{...l,g,w}});
  X.letterSpacing='0px';
  const m=Math.max(...ls.map(l=>l.w)),mx=b.al?1010-b.x:1000;if(m>mx){const k=mx/m;b.lines=b.lines.map(l=>({...l,s:l.s*k,lh:l.lh&&l.lh*k}));return layout(b)}
  const h=ls.slice(1).reduce((a,l)=>a+(l.lh??l.s*.95),0),t0=ls[0].w0??b.lines[0].w[0][1],R=F.slice(Math.round(t0*FPS),Math.round(Math.min(b.out??b.til,45)*FPS));
  if(b.hb!=null)ls.y=Math.max(Math.min(...R.map(o=>o.stop))+b.hb-h,b.lines[0].s*.8+110);
  else if(b.fb)ls.y=chin(t0,b.out??b.til)+b.lines[0].s*.78+30;else ls.y=b.y;
  cache.set(b.id,ls);return ls}
function chin(a,b){return Math.max(...F.slice(Math.round(a*FPS),Math.round(Math.min(b,45)*FPS)).map(o=>o.y+o.h/2))}
// each glyph is animated on its own: blur-in, rise, optional perspective shrink to the right
function text(c,t,b){
  const end=b.out??1e9,xd=b.xd??.2;if(t<b.lines[0].w[0][1]-.02||t>end+xd)return;
  const ls=layout(b);L.clearRect(0,0,W,H);L.save();
  L.translate(b.x,ls.y+(b.drop?b.drop(t):0));L.rotate((b.rot||0)*Math.PI/180);if(b.skew)L.transform(1,b.skew,0,1,0,0);
  L.textBaseline='alphabetic';let y=0;const mw=Math.max(...ls.map(l=>l.w));
  ls.forEach((l,li)=>{
    if(li)y+=l.lh??l.s*.95;
    const x0=(b.al=='l'?0:b.al=='r'?-l.w:-l.w/2)+(l.dx||0);L.font=FONT[l.f](l.s);
    for(const o of l.g){
      const st=(l.st??(l.f=='serif'?.028:.008))*o.i,age=t-o.t-st+.05;if(age<=0)continue;
      const type=l.type,p=type?1:out(age/(l.d??.32)),bl=(1-p)*l.s*.2;
      let gx=x0+o.x+o.w/2,k=1,gy=y;
      if(b.persp){const u=b.al=='l'?gx/mw:(gx+mw/2)/mw;k=1-b.persp*u;gx=gx*(1-b.persp*u*.5);gy=y*(1-b.persp*u*.75)}
      L.save();L.translate(gx,gy+(1-p)*l.s*(l.rise??.45));L.scale(k,k);L.globalAlpha=cl(p*1.25);
      if(bl>.5)L.filter=`blur(${bl.toFixed(1)}px)`;
      L.fillStyle=l.col||b.col||'#fff';L.textAlign='center';L.fillText(o.c,0,0);
      L.restore()}
    if(l.type){const a=l.g.filter(o=>t>=o.t+(l.st??.03)*o.i-.05).pop();
      if(a&&t<l.g.at(-1).t+.55){L.fillStyle=l.col||b.col||'#fff';L.fillRect(x0+a.x+a.w+5,y-l.s*.78,l.s*.07,l.s)}}
    if(l.strike&&t>l.strike){const p=io((t-l.strike)/.3);L.fillStyle=l.sc||'#D4263F';L.fillRect(x0-24,y-l.s*.36,(l.w+48)*p,l.s*.085)}
  });L.restore();
  const q=cl((t-end)/xd);c.save();
  if(!b.flat){c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=26;c.shadowOffsetY=4}
  if(q<=0)c.drawImage(L.canvas,0,0);
  else if(b.exit=='smear'){const e=q*q,n=14;c.shadowColor='transparent';for(let i=0;i<n;i++){c.globalAlpha=(1-q)*2.6/n;c.drawImage(L.canvas,(b.dir||-1)*e*(500+i*46),0)}}
  else{c.globalAlpha=1-q;c.filter=`blur(${(q*22).toFixed(1)}px)`;c.drawImage(L.canvas,0,q*-26)}
  c.restore()}
// words travelling over the head on an arc, last ones sinking behind it
function arc(c,t,ws,o){
  X.font=FONT.sans(o.s);let pos=0;const a=ws.map(([w,s,f])=>{X.font=FONT[f||'sans'](f?o.s*1.18:o.s);X.letterSpacing=(f?0:-.035*o.s)+'px';
    const g=[];let acc='';for(const ch of w){const cw=X.measureText(ch).width;acc+=ch;g.push([ch,X.measureText(acc).width-cw/2])}
    const r={g,s,f,x:pos};pos+=X.measureText(w).width;r.e=pos;pos+=o.s*.3;return r});X.letterSpacing='0px';
  let sc=a[0].e;a.forEach((w,i)=>{if(i)sc=mix(sc,w.e,io((t-w.s+.12)/.3))});
  const q=cl((t-o.out)/.18);
  L.clearRect(0,0,W,H);L.textAlign='center';L.textBaseline='alphabetic';
  a.forEach(w=>{if(t<w.s-.06)return;const p=out((t-w.s+.06)/.34);w.g.forEach(([ch,gx])=>{
    const ph=o.end-(sc-(w.x+gx))/o.R;if(ph<-2.3)return;
    const dep=cl(1-Math.max(0,-ph-.55)/1.6),k=.42+.58*dep;
    const x=o.cx+Math.sin(cl(ph,-1.57,1.57))*o.R*(ph<-1.57?1-(-ph-1.57)*1.1:1),y=o.cy-Math.cos(ph)*o.Ry+(1-p)*40;
    L.save();L.translate(x,y);L.rotate(cl(ph,-.9,.9)*.42);L.scale(k*(.3+.7*Math.abs(Math.cos(cl(ph,-1.35,1.35)))),k);
    const bl=(1-p)*15+(1-dep)*7;if(bl>.5)L.filter=`blur(${bl.toFixed(1)}px)`;
    L.globalAlpha=p*cl(dep*1.5);L.font=FONT[w.f||'sans'](w.f?o.s*1.18:o.s);L.fillStyle='#fff';L.fillText(ch,0,0);L.restore()})});
  c.save();c.globalAlpha=1-q;if(q>0)c.filter=`blur(${q*18}px)`;c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=24;c.drawImage(L.canvas,0,0);c.restore()}
// full ring round the head: far half goes behind, near half in front
function ring(c,t,front,ws,o){
  const q=cl((t-o.out)/.22);if(t>o.out+.22)return;
  const spin=t<o.t1?(t-o.t0)*o.v:(o.t1-o.t0)*o.v+(t-o.t1)*o.v2;
  ws.forEach(([w,s,f,th0,col])=>{if(t<s-.05)return;const p=out((t-s+.05)/.35),th=th0+spin,z=-Math.cos(th);
    if((z>0)!=front)return;const x=o.cx+Math.sin(th)*o.Rx,y=o.cy+z*o.Ry,k=(.86+.2*z)*(1+q*.5);
    c.save();c.translate(x,y+(1-p)*40);c.transform(1,Math.sin(th)*z*-.28,0,1,0,0);c.scale(k*(.34+.66*Math.abs(z)),k);
    const bl=(1-p)*14+(1-Math.abs(z))*4+q*16;if(bl>.5)c.filter=`blur(${bl.toFixed(1)}px)`;
    c.globalAlpha=cl(p*1.2)*(1-q);c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=22;c.textAlign='center';
    c.font=FONT[f](f=='serif'?o.s*1.25:o.s);c.letterSpacing=TR[f]*o.s+'px';c.fillStyle=col||'#fff';c.fillText(w,0,0);c.restore()})}
// ---------- shapes ----------
const NS='http://www.w3.org/2000/svg';
function ribbon(c,d,p,cols,w=58){if(p<=0)return;const e=document.createElementNS(NS,'path');e.setAttribute('d',d);const n=e.getTotalLength();
  c.save();const g=c.createLinearGradient(0,0,W,900);cols.forEach((k,i)=>g.addColorStop(i/(cols.length-1),k));
  c.lineCap='round';c.lineWidth=w;c.strokeStyle=g;c.shadowColor='rgba(40,20,5,.35)';c.shadowBlur=22;c.shadowOffsetY=10;c.setLineDash([n*cl(p),n*2]);c.stroke(new Path2D(d));c.restore()}
const BR=['#5a341d','#a8713a','#6b4024','#94602f'],BL=['#4f8fd0','#bfe0fb','#5b9bd8','#cfe9ff'];
function arrow(c,d,p,w=7){if(p<=0)return;const e=document.createElementNS(NS,'path');e.setAttribute('d',d);const n=e.getTotalLength(),l=n*cl(p);
  c.save();c.strokeStyle='#fff';c.lineWidth=w;c.lineCap=c.lineJoin='round';c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=14;c.setLineDash([l,n*2]);c.stroke(new Path2D(d));c.setLineDash([]);
  const a=e.getPointAtLength(l),b=e.getPointAtLength(Math.max(0,l-14));c.translate(a.x,a.y);c.rotate(Math.atan2(a.y-b.y,a.x-b.x));c.beginPath();c.moveTo(-24,-17);c.lineTo(0,0);c.lineTo(-24,17);c.stroke();c.restore()}
function dash(c,d,p){if(p<=0)return;const e=document.createElementNS(NS,'path');e.setAttribute('d',d);const n=e.getTotalLength()*cl(p);const a=[];let s=0;while(s<n){a.push(Math.min(13,n-s),10);s+=23}a.push(0,9e4);
  c.save();c.strokeStyle='#fff';c.lineWidth=5;c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=10;c.setLineDash(a);c.stroke(new Path2D(d));c.restore()}
function track(c,f,t,a,b,col=Y,lab=Y){if(t<a||t>b)return;const h=F[f],p=out((t-a)/.3),q=1-cl((t-b+.12)/.12),g=mix(1.5,1,p);
  if(t-a<.24&&Math.floor((t-a)*30)%3==1)return;
  const w=h.w*g*1.06,hh=h.h*g*1.02,x=h.x-w/2,y=h.y-hh/2,k=58;c.save();c.globalAlpha=p*q;c.strokeStyle=col;c.lineWidth=6;
  for(const[i,j]of[[0,0],[1,0],[0,1],[1,1]]){const X0=x+i*w,Y0=y+j*hh,sx=i?-1:1,sy=j?-1:1;c.beginPath();c.moveTo(X0+sx*k,Y0);c.lineTo(X0,Y0);c.lineTo(X0,Y0+sy*k);c.stroke()}
  c.lineWidth=4;for(const[ex,ey]of h.eyes){c.beginPath();c.moveTo(ex-12,ey);c.lineTo(ex+12,ey);c.moveTo(ex,ey-12);c.lineTo(ex,ey+12);c.stroke()}
  c.font='600 25px Mono';c.fillStyle=lab;const z=n=>String(Math.round(n)).padStart(4,'0');c.textAlign='left';if(lab==Y){c.shadowColor='rgba(0,0,0,.8)';c.shadowBlur=8}
  const lx=Math.max(36,x-10);c.fillText(`FACE ${h.c.toFixed(3)}`,lx,y-52);c.fillText(`X ${z(h.x)}  Y ${z(h.y)}`,lx,y-20);c.restore()}
// ---------- scenes ----------
const B=(id,o)=>({id,...o});
function scene(t){ // returns plate mode
  if(t>=2.44&&t<4.02)return'paper';if(t>=13.04&&t<13.98)return'sil';if(t>=13.98&&t<14.78)return'navy';
  if(t>=21.22&&t<22.75)return'paper';if(t>=39.16&&t<42.75)return'paper';return'live'}
function behind(c,t,f){
  const h=F[f],cx=h.sx,top=h.stop;
  if(t<2.44)arc(c,t,[['Слушай,',.66,'serif'],['я',1.56],['понимаю,',1.68],['что',1.9],['ты',2.06],['сейчас',2.2]],{s:92,cx:540,cy:top+330,R:450,Ry:430,end:.72,out:9});
  if(t>=2.44&&t<4.02){ribbon(c,'M640,-60 C420,220 60,520 130,860 C190,1130 560,1130 1160,1090',io((t-2.46)/.75),BR);
    text(c,t,B('a',{x:540,hb:24,til:4,col:INK,flat:1,lines:[{w:[['вообще',2.5],['не',2.78]],f:'serif',s:104},{w:[['понимаешь,',3.0]],f:'serif',s:192,lh:178}]}))}
  if(t>4.9&&t<8.2)ring(c,t,false,RING,{...RO,cx:cx,cy:top+458});
  text(c,t,B('d',{x:70,y:250,al:'l',rot:7,persp:.3,out:9.36,exit:'smear',lines:[{w:[['каждый',8.33],['что-то',8.52]],f:'sans',s:96},{w:[['делает,',8.86]],f:'serif',s:190,lh:158}]}));
  text(c,t,B('g',{x:540,hb:10,out:15.0-2.05,lines:[{w:[['и,',12.32],['возможно,',12.56]],f:'serif',s:150}]}));
  if(t>=13.04&&t<14.78){const n=t>=13.98,k=n?BL:BR,col=n?'#F1F2F5':INK;
    ribbon(c,'M-80,90 C380,60 860,240 1180,560',io((t-13.06)/.6),k);ribbon(c,'M-80,960 C300,900 800,960 1180,1130',io((t-13.2)/.6),k);
    text(c,t,B('h'+n,{x:540,y:HY(),col,flat:1,lines:[{w:[['ты',13.1],['уже',13.26],['просто',13.42]],f:'serif',s:100,type:1},{w:[['УСТАЛ',13.72]],f:'cond',s:230,lh:236,st:0,rise:.15,d:.2}]}))}
  text(c,t,B('j',{x:540,hb:30,out:18.55,lines:[{w:[['Даже',16.3],['не',16.6]],f:'sans',s:92},{w:[['знаешь,',16.88]],f:'serif',s:212,lh:172}]}));
  text(c,t,B('l',{x:540,hb:42,out:21.1,lines:[{w:[['Подожди',19.7]],f:'serif',s:232,st:.05,d:.5}]}));
  if(t>=21.22&&t<22.75){ribbon(c,'M1140,150 C820,20 420,120 180,420 C20,640 60,980 -80,1120',io((t-21.24)/.7),BR);
    text(c,t,B('m',{x:540,hb:24,til:22.7,col:INK,flat:1,lines:[{w:[['ты',21.28],['же',21.4],['не',21.5]],f:'serif',s:104},{w:[['сдаёшься.',21.6]],f:'serif',s:206,lh:186}]}))}
  text(c,t,B('n',{x:66,y:206,al:'l',rot:8,persp:.3,out:26.12,exit:'smear',lines:[{w:[['не',23.1],['обязательно',23.2]],f:'sans',s:84},{w:[['прямо',23.42],['сейчас',23.68]],f:'sans',s:112,lh:110},{w:[['знать,',24.08]],f:'serif',s:190,lh:150}]}));
  text(c,t,B('q',{x:540,hb:40,out:31.7,lines:[{w:[['что',30.08],['ты',30.26],['уже',30.46]],f:'sans',s:92},{w:[['опоздал',30.66]],f:'monob',s:218,lh:200,col:Y,st:.02,strike:31.02}]}));
  text(c,t,B('r',{x:540,hb:18,out:33.95,xd:.25,lines:[{w:[['у',32.24],['тебя',32.28],['ещё',32.4]],f:'sans',s:96},{w:[['куча',32.62]],f:'monob',s:330,lh:262,col:Y,st:.03}]}));
  if(t>=39.16&&t<42.75){ribbon(c,'M-80,1180 C120,1120 210,900 130,640 C60,400 260,110 560,120 C860,130 1000,60 1160,-40',io((t-39.2)/1.7),BR);
    text(c,t,B('v',{x:540,hb:24,col:INK,flat:1,out:40.4,xd:.15,lines:[{w:[['и',39.24],['они',39.32],['тебя',39.5]],f:'serif',s:100},{w:[['приведут',39.88]],f:'serif',s:200,lh:184}]}));
    text(c,t,B('w',{x:540,hb:24,til:42.7,col:INK,flat:1,lines:[{w:[['к',40.6],['чему-то',40.9]],f:'serif',s:100},{w:[['классному.',41.6]],f:'serif',s:196,lh:190,st:.035}]}))}
}
const HY=()=>Math.min(...F.slice(391,443).map(o=>o.stop))+45-236;
const RING=[['вокруг',5.05,'sans',0],['всего,',5.42,'serif',-1.6],['всего-всего',6.55,'sans',-3.3],['меняется,',6.98,'serif',-5.0,Y]],RO={s:112,Rx:385,Ry:480,t0:5.05,t1:7.8,v:1.75,v2:2.4,out:7.95};
function front(c,t,f){
  const h=F[f],cx=h.sx;
  if(t>=2.44&&t<4.02){ribbon(c,'M1160,1330 C800,1330 420,1430 -80,1620',io((t-3.1)/.55),BR);
    text(c,t,B('b',{x:540,fb:1,til:4,col:'#fff',lines:[{w:[['что',3.5],['происходит.',3.62]],f:'sans',s:92}]}))}
  if(t>4.9&&t<8.2)ring(c,t,true,RING,{...RO,cx:cx,cy:h.stop+458});
  // running words
  if(t>9.3&&t<11){const go=t>10.35?(t-10.35)**2*4200:0;c.save();c.translate(go,0);
    text(c,t,B('e',{x:80,fb:1,al:'l',skew:-.1,out:10.7,exit:'smear',dir:1,lines:[{w:[['кто-то',9.45],['куда-то',9.72]],f:'sans',s:98},{w:[['бежит,',10.02]],f:'serif',s:200,lh:176}]}));c.restore();
    c.save();c.translate(0,chin(9.4,10.7)-1230);[['M700,1520 C800,1500 880,1470 980,1410',10.06],['M720,1590 C830,1590 900,1570 1010,1525',10.14],['M690,1650 C800,1668 890,1660 990,1640',10.22]].forEach(([d,s])=>{if(t<10.75)arrow(c,d,out((t-s)/.3))});c.restore()}
  track(c,f,t,11.05,12.98);
  text(c,t,B('f',{x:540,fb:1,out:12.3,lines:[{w:[['что-то',11.25],['пытается',11.46]],f:'sans',s:92},{w:[['успеть,',11.8]],f:'mono',s:170,col:Y,lh:160}]}));
  track(c,f,t,13.04,14.78,t>=13.98?'#1B2FD0':Y,t>=13.98?'#1B2FD0':Y);
  if(t>=13.98&&t<14.78)text(c,t,B('i',{x:540,fb:1,til:14.78,col:INK,flat:1,lines:[{w:[['от',14.18],['всего.',14.3]],f:'serif',s:190}]}));
  if(t>17.2&&t<18.9){dash(c,'M200,1735 L890,1735 L890,1330',io((t-17.3)/.45)*(1-cl((t-18.55)/.2)));
    text(c,t,B('k',{x:545,y:chin(17.3,18.6)+80,out:18.55,drop:t=>back((t-17.86)/.35)*90,lines:[{w:[['что',17.34],['делать',17.58]],f:'sans',s:96},{w:[['дальше.',17.88]],f:'serif',s:176,lh:150}]}))}
  text(c,t,B('o',{x:540,fb:1,out:26.12,exit:'smear',lines:[{w:[['что',25.42],['ты',25.52]],f:'sans',s:96},{w:[['хочешь,',25.62]],f:'serif',s:200,lh:172}]}));
  text(c,t,B('p',{x:540,fb:1,out:29.05,lines:[{w:[['не',26.42],['обязательно',26.52]],f:'sans',s:92},{w:[['во',26.8],['всём',27.2]],f:'sans',s:112,lh:112},{w:[['разбираться.',27.88]],f:'serif',s:150,lh:140,st:.018}]}));
  text(c,t,B('p2',{x:540,fb:1,out:31.7,lines:[{w:[['просто',29.5],['не',29.64]],f:'sans',s:96},{w:[['думай,',29.82]],f:'serif',s:200,lh:172}]}));
  track(c,f,t,32.2,33.95);
  text(c,t,B('s',{x:540,fb:1,out:33.95,lines:[{w:[['времени',33.12]],f:'sans',s:160}]}));
  // small steps: staircase
  if(t>34&&t<39){c.save();c.translate(0,Math.max(0,chin(34.4,38.7)-1230));const o={out:38.75,al:'l'};
    text(c,t,B('t1',{...o,x:80,y:1290,lines:[{w:[['просто',34.5],['делай',34.72]],f:'sans',s:96}]}));
    text(c,t,B('t2',{...o,x:210,y:1395,lines:[{w:[['маленькие',36.7]],f:'sans',s:70}]}));
    text(c,t,B('t3',{...o,x:400,y:1545,lines:[{w:[['шаги',37.22]],f:'serif',s:196}]}));
    text(c,t,B('t4',{...o,x:500,y:1650,lines:[{w:[['каждый',37.86],['день',38.04]],f:'sans',s:84}]}));
    dash(c,'M80,1320 L190,1320 L190,1425 L380,1425 L380,1590 L480,1590 L480,1685 L960,1685',(t<37.7?mix(0,.62,io((t-36.65)/.8)):mix(.62,1,io((t-37.8)/.45)))*(1-cl((t-38.75)/.2)));c.restore()}
  if(t>=39.16&&t<42.75)ribbon(c,'M1160,1390 C820,1350 420,1480 -80,1690',io((t-41.3)/.6),BR);
  text(c,t,B('z',{x:540,fb:1,out:44.6,xd:.4,lines:[{w:[['Вот',43.1],['так',43.4],['вот.',43.58]],f:'serif',s:180,st:.03}]}));
}
const img=(u,b)=>fetch(u).then(r=>r.blob()).then(createImageBitmap);
async function draw(f){
  const t=f/FPS,n=String(f).padStart(5,'0'),[bg,al]=await Promise.all([img(`w/fr/${n}.jpg`),img(`w/al/${n}.png`)]),m=scene(t);
  P.globalCompositeOperation='source-over';P.clearRect(0,0,W,H);P.drawImage(al,0,0);P.globalCompositeOperation='source-in';
  if(m=='sil'||m=='navy'){P.fillStyle=m=='navy'?'#EDEEF2':'#12110f';P.fillRect(0,0,W,H)}
  else{P.filter=m=='paper'?'grayscale(1) contrast(1.45) brightness(.82)':'none';P.drawImage(bg,0,0);P.filter='none'}
  X.save();
  if(m=='live')X.drawImage(bg,0,0);else{X.fillStyle=m=='navy'?'#101722':'#F3F0E9';X.fillRect(0,0,W,H)}
  behind(X,t,f);
  if(m=='paper'){S.globalCompositeOperation='source-over';S.clearRect(0,0,W,H);S.drawImage(al,0,0);S.globalCompositeOperation='source-in';S.fillStyle='#F3F0E9';S.fillRect(0,0,W,H);
    for(let i=0;i<12;i++)X.drawImage(S.canvas,Math.cos(i*Math.PI/6)*7,Math.sin(i*Math.PI/6)*7)} // paper-cut outline keeps black type readable against black hair
  X.drawImage(P.canvas,0,0);front(X,t,f);
  const gl=Math.max(1-cl(t/.55),0,t>44.55?io((t-44.55)/.5):0);
  if(gl>0){S.globalCompositeOperation='source-over';S.clearRect(0,0,W,H);S.drawImage(al,0,0);S.globalCompositeOperation='source-in';S.fillStyle='#fff';S.fillRect(0,0,W,H);
    X.globalAlpha=gl;X.filter='blur(34px)';X.drawImage(S.canvas,0,0);X.filter='blur(5px)';X.drawImage(S.canvas,0,0)}
  X.restore();bg.close();al.close()}
async function init(){
  await Promise.all(['700 90px PF','800 90px Sans','700 90px Cond','500 90px Mono'].map(f=>document.fonts.load(f,'Аbж')));
  const R=await(await fetch('w/face.json')).json();let last;
  const raw=R.map(q=>{if(q)last={x:q[0]+q[2]/2,y:q[1]+q[3]/2,w:q[2],h:q[3],e:[q[4],q[5],q[6],q[7]],c:q[8],top:q[9]};return last});
  const sm=(i,g,r)=>{let a=0,b=0;for(let j=-r;j<=r;j++){const o=raw[i+j];if(!o)continue;const w=Math.exp(-2*(j/r)**2);a+=w*g(o);b+=w}return a/b};
  F=raw.map((o,i)=>({x:sm(i,o=>o.x,3),y:sm(i,o=>o.y,3),w:sm(i,o=>o.w,6),h:sm(i,o=>o.h,6),c:o.c,eyes:[[sm(i,o=>o.e[0],2),sm(i,o=>o.e[1],2)],[sm(i,o=>o.e[2],2),sm(i,o=>o.e[3],2)]],sx:sm(i,o=>o.x,25),stop:sm(i,o=>o.top,25)}));return F.length}
