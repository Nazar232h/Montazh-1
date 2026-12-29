// монтаж по словам. t в секундах
const spr=(c,s=1,fx=1)=>{X.save();X.scale(s*fx,s);X.drawImage(c,-c.width/2,-c.height/2);X.restore()};
const SIL={cols:['#ffffff','#b9b9b2','#f2f2ea'],ext:14,extc:'#4a4a44',ex:-.25,ey:.6};
function s1(t){ // профили -> «влюбиться в тебя»
 bg('#e9e8e4');cam={x:kf(t,[0,-10],[.9,0],[1.5,30,k=>k*k*k]),y:kf(t,[0,0],[.95,14],[1.5,60,k=>k*k]),z:kf(t,[0,-1080],[.95,-960],[1.5,-420,k=>k*k*k]),r:kf(t,[0,-.012],[1.5,.05]),f:1};
 const dr=t*7;at(-292+dr,60,0,()=>{spr(A.m,.92)},{dof:3});at(338-dr,40,40,()=>spr(A.f,.9,-1),{dof:3});
 at(-110,250,-120,()=>word('ВЛЮБИТЬСЯ',102,t,.24,{...SIL,st:.05}),{k:[-.07,-.1],dof:4});at(-60,372,-170,()=>word('В ТЕБЯ',128,t,.9,{...SIL,st:.04,du:.22}),{k:[-.07,-.1],dof:4})}
function s2(t){ // чёрный круг, контур, ангел, слова по дуге
 const R=Math.pow(P(t,1.3,1.72),1.7)*1000;if(t<1.75){s1(t);if(R<=0)return;X.save();X.beginPath();X.arc(W/2,H/2,R,0,7);X.shadowColor='#000';X.shadowBlur=50;X.fillStyle='#070706';X.fill();X.clip()}else X.save();bg('#070706');
 cam={x:kf(t,[1.3,0],[1.75,40],[2.35,420,io],[3.1,560,io],[4.1,600]),y:kf(t,[1.3,0],[1.75,0],[2.35,140,io],[3.1,380,io],[4.1,395]),z:kf(t,[1.3,-1250],[1.8,-960],[2.35,-1060,io],[3.1,-1250,io],[4.1,-1330]),r:kf(t,[1.3,0],[1.75,.05],[2.35,.16,io],[3.1,-.1,io],[4.1,-.14]),f:.9};
 dust(8,70,t,['#ff9a3c','#8fd0ff','#ffffff'],{a:.7});
 at(0,30,60,()=>{X.save();X.globalAlpha*=.35;X.translate(26,22);word('БЫЛО',210,t,1.34,{line:'#ff8a34',lw:2,st:.03,du:.2,dx:0});X.restore();word('БЫЛО',210,t,1.28,{line:'#ff8a34',lw:3,st:.03,du:.2,dx:0})},{dof:4});
 const e=out(P(t,1.6,2.5));at(lerp(760,330,e),lerp(520,300,e)-t*12,-30,()=>spr(A.a,.78),{r:lerp(.5,-.06,e)+t*.01,b:(1-e)*18,a:cl(e*3)});
 at(330,340,-60,()=>word('ПРОЩЕ',168,t,1.66,{arc:470,a0:.78,cols:['#ff5a14','#ff9a26','#ffd27a'],ext:12,extc:'#6a2203',st:.07,du:.28,ls:.06}),{dof:5});
 const e2=out(P(t,2.3,3.2));at(lerp(1700,1210,e2),lerp(300,180,e2),200,()=>spr(A.a2,.62,-1),{r:lerp(-.6,.2,e2),b:(1-e2)*16,a:cl(e2*3)});
 at(690,140,-140,()=>word('ВСЕГО',205,t,2.16,{arc:640,a0:-.08,dir:-1,cols:['#ffffff','#f3d3e2','#e9a9c9'],ext:14,extc:'#5e3a4c',st:.05,du:.26,ls:.05}),{dof:5});
 at(690,1010,-60,()=>word('НА СВЕТЕ',122,t,2.5,{cols:['#ffd9a0','#ffffff','#f6b7d2'],st:.055,du:.28,ext:9,extc:'#4e2c22'}),{r:.1,dof:5});X.restore()}
function neon(p,k,c,w){if(k<=0)return;X.save();X.beginPath();spline(X,p);let L=0;for(let i=1;i<p.length;i++)L+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);L*=1.08;X.setLineDash([L*k,L*3]);X.lineCap='butt';X.strokeStyle=c;X.lineWidth=w;X.stroke();X.globalAlpha*=.55;X.strokeStyle='#ffd9ee';X.lineWidth=w*.16;X.stroke();X.restore()}
function s3(t){ // ничто для меня не имеет значения
 bg('#050505');cam={x:kf(t,[4.05,0],[5.9,40]),y:kf(t,[4.05,0],[5.9,36]),z:kf(t,[4.05,-560],[4.75,-880,out],[5.9,-1130]),r:kf(t,[4.05,-.03],[5.9,.045]),f:1000/kf(t,[4.05,560],[4.75,880,out],[5.9,1130])};
 dust(18,50,t,['#ff7a3c','#7b5cff','#ffffff'],{a:.6});const k=a=>io(P(t,a,a+.75));
 at(0,0,120,()=>neon([[-900,160],[-420,190],[-160,240],[20,380],[130,700]],k(4.45),'#ff5b2a',22),{dof:12});at(0,0,-160,()=>neon([[-260,-700],[-230,-330],[60,-290],[260,-120],[390,250],[560,700]],k(4.62),'#6a35ff',24),{dof:12});at(0,0,300,()=>neon([[1100,-260],[640,-200],[300,190],[-240,330],[-900,300]],k(4.85),'#d43cc0',16),{dof:12});
 at(0,0,0,()=>word('НИЧТО',142,t,4.12,{fill:'#ffffff',st:.04,du:.26}));at(0,104,-20,()=>word('ДЛЯ МЕНЯ',74,t,4.5,{fill:'#ffffff',st:.025,du:.22}));
 const L=[[-420,-300,250,84,'#6b3bff'],[430,-215,120,96,'#d052e8'],[-440,270,60,92,'#f1b8d8'],[450,250,-80,112,'#ffd2b0'],[330,-440,-260,170,'#2348ff'],[-830,-120,420,84,'#ff7a45']];
 L.forEach(([x,y,z,s,c],i)=>at(x,y,z,()=>word('НЕ ИМЕЕТ',s*.86,t,4.84+i*.035,{fill:c,st:.022,du:.24}),{k:[-.06,-.12],dof:11}));
 at(20,430,-120,()=>word('ЗНАЧЕНИЯ',165,t,5.28,{cols:['#ffffff','#ffe6ef','#ffffff'],st:.035,du:.26,ext:10,extc:'#5b4b58'}),{k:[-.05,-.08],dof:4});
 const f=P(t,5.72,5.84);if(f){X.globalAlpha=f;bg('#050505');X.globalAlpha=1}}
function couple(t,wa,ma,wc,mc){ // она светится, он тень
 at(-86,470,0,()=>{X.globalAlpha*=wa;halo(10,-240,520,wc,.75);halo(10,-10,300,wc,.5);X.save();X.shadowColor=wc;X.shadowBlur=60;fig(WOMAN,'#fffdf2');X.restore();fig(WOMAN,'#fffdf2');folds(WOMAN,rgba('#8a6a48',.2),[[5,[4,-340],[0,-250],[6,-90]],[4,[-40,-300],[-46,-200],[-58,-88]],[4,[48,-290],[46,-200],[56,-90]],[3,[4,-455],[-4,-430],[-10,-386]],[3,[16,-455],[24,-425],[28,-386]]])},{dof:2});
 at(176,474,0,()=>{X.globalAlpha*=ma;fig(MAN,mc);X.save();X.beginPath();spline(X,MAN,true);X.clip();const g=X.createLinearGradient(-140,0,20,0);g.addColorStop(0,rgba(wc,.3));g.addColorStop(1,rgba(wc,0));X.fillStyle=g;X.fillRect(-140,-480,160,480);X.restore()},{dof:2})}
const NE={cols:['#ff8a00','#ffc400','#ffe45c'],st:.045,du:.3};
function s4(t){ // только ты -> море, день первой встречи
 bg('#060606');cam={x:kf(t,[5.8,-90],[7.2,-60],[8.2,20,io],[10.7,40]),y:kf(t,[5.8,150],[7.2,130],[8.2,60,io],[10.7,20]),z:kf(t,[5.8,-560],[7.2,-650],[8.2,-930,io],[10.7,-1130]),r:kf(t,[5.8,.03],[8,-.01],[10.7,.012]),f:1};
 const s=sm(P(t,7.2,8.2));at(0,-10,700,()=>{spr(A.sea,1.7)},{a:s,dof:4});
 if(s){at(0,-170,500,()=>halo(0,0,900,'#ffb347',.34*s))}
 const o1=1-P(t,7.05,7.35);at(-90,-30,120,()=>word('ТОЛЬКО',150,t,5.8,{...NE,st:.03}),{b:5,a:o1});
 at(222,130,100,()=>{word('ТЫ',168,t,6.05,{fill:'#ffffff',st:.1,du:.3})},{a:o1});
 const T=(w,x,y,s,a,b=0,z=200)=>at(x,y,z,()=>word(w,s,t,a,a>8.5?{...NE,cols:['#ffffff','#ffffff']}:NE),{b:Math.max(b,(1-P(t,a,a+.5))*9),k:[-.03,0]});
 if(t>7.3){const h=1-P(t,8.84,9.0);if(h){X.globalAlpha=h;T('Я ЛЮБИЛ ТЕБЯ',10,-330,136,7.46,1);T('В ДЕНЬ НАШЕЙ',10,-150,136,8.14,1);X.globalAlpha=1}
  T('ПЕРВОЙ',-90,-370,215,8.86,2);T('ВСТРЕЧИ',50,-160,215,9.12,2)}
 couple(t,sm(P(t,6.0,6.35)),sm(P(t,7.45,7.95)),'#ffe9b0','#0a0b0b');dust(40,50,t,['#fff1c0','#ffb040'],{a:.6*P(t,6,7)})
 }
function s5(t){ // белый: я люблю тебя сейчас
 bg('#efeeec');cam={x:kf(t,[10.5,-260],[11.45,-60,io],[12.0,40,io],[12.8,50]),y:kf(t,[10.5,330],[11.45,120,io],[12.0,-40,io],[12.8,-60]),z:kf(t,[10.5,-760],[11.45,-960,io],[12.8,-1090]),r:kf(t,[10.5,-.38],[11.5,-.1,io],[12.1,.05,io],[12.8,.07]),f:1};
 dust(60,150,t,['#c98a55','#d9b48c','#a8431a','#cfc8bf'],{a:.75,e:1.5});
 const V={cols:['#3a22e0','#8a2fc0','#c23a4a','#ff6a1a'],ext:22,extc:'#241038',ex:.5,ey:.8,st:.05,du:.28,flash:0,ls:.03};
 const arc=(f)=>at(60,1010,-20,f,{dof:4});const sh=X.shadowBlur;X.shadowColor='rgba(70,30,150,.075)';X.shadowBlur=60;
 arc(()=>word('Я ЛЮБЛЮ',186,t,10.94,{...V,arc:900}));X.shadowBlur=60;arc(()=>word('ТЕБЯ',186,t,11.32,{...V,cols:['#c23a4a','#ff6a1a'],arc:680}));X.shadowBlur=0;X.shadowColor='transparent';
 const e=out(P(t,11.45,11.95));if(e)at(40,lerp(-900,-300,e),40,()=>{const n=60,w=1500,h=430;for(let i=0;i<n;i++){const u=(i+.5)/n-.5;X.drawImage(A.ban,i*w/n,0,w/n+1,h,u*w-w/n/2,-h/2-u*u*4*84,w/n+1.6,h)}
   word('СЕЙЧАС',200,t,11.62,{cols:['#fff27a','#ffffff','#ffe94a'],st:.045,du:.26,ext:9,extc:'#a86a08'})},{dof:3});
 const R=rng(88);for(let i=0;i<9;i++){const x=(R()-.5)*1700,y=lerp(-900,300,R())+(t-11)*lerp(120,260,R()),z=lerp(-600,-250,R()),s=lerp(.3,.6,R());at(x,y,z,()=>spr(A.sun[i%3],s),{r:t*(R()-.5)*3,a:P(t,11.3,11.8),dof:9})}}
function s6(t){ // и буду любить до конца своих дней
 bg('#040405');const s=sm(P(t,14.38,15.4));cam={x:kf(t,[12.6,0],[19,20]),y:kf(t,[12.6,0],[14.3,-6],[15.2,30,io],[19,0]),z:kf(t,[12.6,-820],[14.3,-940],[15.2,-1000,io],[19,-1290]),r:kf(t,[12.6,-.03],[14.6,.01],[19,-.012]),f:kf(t,[12.6,1.2],[15,1],[19,.8])};
 if(s){at(0,-40,900,()=>spr(A.night,2.1),{a:s,dof:4});at(250,40,800,()=>{halo(0,0,1250,'#5f9fe8',.42*s);halo(0,0,640,'#ffc6dc',.5*s);X.fillStyle='#e9d9e4';X.globalAlpha*=s;X.beginPath();X.arc(0,0,400,0,7);X.fill()},{dof:7});
  const w=out(P(t,14.9,16.6));X.globalAlpha=s;X.save();at(-72,190,60,()=>{X.scale(lerp(.25,.62,w),.62);const R=rng(7);X.globalAlpha*=.92*w;X.drawImage(A.wl,-900,-900);},{dof:5});X.restore();couple(t,.96,1,'#8fb8ea','#05070c');X.globalAlpha=1;
  at(0,560,-60,()=>spr(A.field,1),{a:s,dof:4});at(100,700,-420,()=>spr(A.field,.9,-1),{a:s,dof:12})}
 dust(70,110,t,['#bfe2ff','#ffffff','#ffc6dd'],{a:.85*P(t,12.7,14)});
 const u=io(P(t,14.3,14.9)),y=lerp(-50,-400,u),q=lerp(1,.6,u);
 at(0,y,-20,()=>word('И БУДУ',120,t,12.62,{line:'#ffffff',lw:3,in:mix('#060606','#0b1530',s),st:.035,du:.24}),{s:q});at(0,y+140*q,-20,()=>{word('ЛЮБИТЬ',172,t,13.0,{cols:['#ff5f9a','#ffc0d8','#ff5f9a'],st:.065,du:.32,ext:12,extc:'#5c1433'})},{s:q});
 at(0,-160,-40,()=>word('ДО КОНЦА',158,t,14.6,{fill:'#ffffff',st:.045,du:.3,ext:10,extc:'#3c4a66'}),{dof:3});at(-245,450,-120,()=>word('СВОИХ',118,t,15.0,{fill:'#ffffff',st:.03,du:.24,ext:9,extc:'#2c3a58'}),{dof:3});
 X.save();at(325,450,-120,()=>word('ДНЕЙ',118,t,15.36,{fill:'#ffb3d0',st:.05,du:.3,ext:9,extc:'#5c1433'}),{dof:3});X.restore()}
function scene(t){X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.filter='none';if(t<1.3)s1(t);else if(t<4.05)s2(t);else if(t<5.84)s3(t);else if(t<10.72)s4(t);else if(t<12.62)s5(t);else s6(t)}
const acc=mk(W,H),ax=acc.getContext('2d');
const FAST=[[1.1,3.1],[4.05,4.8],[5.25,5.5],[7.2,8.2],[10.7,12.1],[14.3,15]];
function frame(k){const t=k/FPS,n=FAST.some(([a,b])=>t>=a&&t<b)?(t>11.4&&t<11.75?9:4):1;if(!A.wl){A.wl=mk(1800,1800);const x=A.wl.getContext('2d');x.translate(900,900);x.save();x.translate(-20,0);wing(x,rng(1),-1);x.restore();x.translate(20,0);wing(x,rng(2),1)}
 for(let j=0;j<n;j++){scene(t+j/n*.55/FPS);if(n>1){ax.globalAlpha=1/(j+1);ax.drawImage(cv,0,0)}}X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.filter='none';if(n>1)X.drawImage(acc,0,0);
 const white=t<1.5||(t>=10.72&&t<12.62);let fade=0,fadec='#000';if(t<.25)fade=1-t/.25;if(t>3.9&&t<4.05)fade=P(t,3.9,4.05);if(t>10.35&&t<10.72){fade=P(t,10.35,10.7);fadec='#fff4f6'}if(t>=10.72&&t<11){fade=1-P(t,10.72,11);fadec='#fff4f6'}if(t>12.5&&t<12.62)fade=P(t,12.5,12.6);if(t>17.3)fade=sm(P(t,17.3,18.8));
 post(k,{bloom:white?.16:.85,vig:white?'#c9c6c1':'#7d7a78',mono:t<10.72&&t>8.84?P(t,8.84,8.98):0,fade,fadec})}
