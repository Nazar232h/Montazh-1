const BUR='#6b1f35',MUS='#f6b22b',PAP='#efe0d0',RED='#dc1c12',CRE='#fbe6d8',INK='#24110c',CR='#f8e8d6';
const beat=t=>1+.05*env(t),sway=(t,a=1,p=0)=>Math.sin(t*1.7+p)*.02*a;
function scales(x,y,t,ang){ // весы в руке Правосудия
  const L=290,S=250;at(x,y,1,()=>{const ln=(w,c)=>{X.lineWidth=w;X.strokeStyle=c;X.lineCap='round';
      const e=[[-L*Math.cos(ang),70-L*Math.sin(ang)],[L*Math.cos(ang),70+L*Math.sin(ang)]];
      X.beginPath();X.moveTo(0,0);X.lineTo(0,70);X.moveTo(...e[0]);X.lineTo(...e[1]);X.stroke();X.lineWidth=w*.55;
      for(const p of e)for(const q of [-95,0,95]){X.beginPath();X.moveTo(...p);X.lineTo(p[0]+q,p[1]+S);X.stroke()}return e};
    ln(18,'#0b0706');const e=ln(9,CR);X.globalAlpha=1;
    for(const p of e){X.fillStyle=CR;X.strokeStyle='#0b0706';X.lineWidth=5;X.beginPath();X.moveTo(p[0]-112,p[1]+S);X.quadraticCurveTo(p[0],p[1]+S+92,p[0]+112,p[1]+S);X.closePath();X.fill();X.stroke();
      X.lineWidth=2;for(let i=1;i<7;i++){X.beginPath();X.moveTo(p[0]-100+i*13,p[1]+S+i*7);X.lineTo(p[0]+100-i*4,p[1]+S+i*7);X.stroke()}}
    X.fillStyle=CR;X.beginPath();X.arc(0,70,15,0,7);X.fill();X.stroke()});
  return s=>[x+s*L*Math.cos(ang),y+70+s*L*Math.sin(ang)+S]}
function watch(n,x,y,h,r,t,c){im(n,x,y,h,{r,ay:0});at(x,y,1,()=>{X.rotate(r);X.translate(h*.774*.016,h*.645);X.strokeStyle=c;X.fillStyle=c;X.lineCap='round';
    for(const [a,l,w] of [[t*9,.145,.011],[t*1.1+2,.1,.018]]){X.save();X.rotate(a);X.lineWidth=h*w;X.beginPath();X.moveTo(0,h*.03);X.lineTo(0,-h*l);X.stroke();X.restore()}X.beginPath();X.arc(0,0,h*.02,0,7);X.fill()})}
// портреты второго куплета
const PT=[...Array(26)].map((_,i)=>{const a=i/13*6.283+(i>12?.24:0)+(rnd(i)-.5)*.2,q=i>12?.98:.66;return{n:['mini_r','mini2_r','mini2_c','mini_c'][(i*3+(i>>2))%4],x:Math.cos(a)*q*800,y:Math.sin(a)*q*620,h:210+rnd(i+20)*150,d:i>12?.75:1.1+rnd(i+40)*.25,r:(rnd(i+60)-.5)*.6}}).sort((a,b)=>a.d-b.d);

const SC=[
{t:0,bg:'#050404',bo:BUR,o:[-1,0],c:t=>({x:kf(t,[[0,20],[2.5,-30]]),y:kf(t,[[0,60],[1.1,-10],[2.5,0]]),s:kf(t,[[0,1.12],[1.3,1],[2.5,1.05]]),r:-.01}),f(t){
  const w=seg(t,1.32,1.85),x=370,y=lerp(1050,150,eo((t+.15)/1));circle(330,-40,w*1500,BUR,1);
  im('rose_c',-330+t*30,400+900*(1-seg(t,1.3,2.1,eo)),300,{r:t*.3,d:.8,a:seg(t,1.3,1.5),sh:.3});
  im('skel',x,y,1180,{r:sway(t),sh:.5});im('hour',x-340,y-10,350,{r:.12+sway(t,4)+seg(t,1.35,2.1)*3.14,sh:.5});
  const c=mix(CR,'#ffb978',w);word('ТОҚТАТПАСАҢ',-655,-292,84,.3,{al:'l',d:.6,r:-.17,c,glow:w<1});word('ДЕР',-640,-130,92,1.33,{al:'l',d:.6,r:-.1,c});word('КЕЗІНДЕ',-640,-14,92,1.6,{al:'l',d:.6,r:-.1,c});
  im('peony',-560,560+500*(1-seg(t,1.4,2.2,eo)),720,{d:1.6,blur:9,r:-.3+t*.05,sh:0,a:seg(t,1.4,1.6)})}},

{t:2.52,bg:MUS,o:[-1,0],c:t=>({x:kf(t,[[2.5,-40],[4.9,30]]),y:kf(t,[[2.5,-20],[4.2,-30],[4.9,10]]),s:kf(t,[[2.5,1.1],[3.1,.98],[4.9,1.06]]),r:kf(t,[[2.5,.02],[4.9,-.015]])}),f(t){
  const k=seg(t,3.12,3.95,back),h=760,y=170,cy=.3,q=sway(t,.6);
  im('rose_c',-540,460,420,{r:-t*.1,d:1.4,blur:5,sh:.2});
  const fl=(n,x,up,hh,r,dl)=>{const e=seg(t,3.15+dl,3.95+dl,eo);im(n,x*e,y-h*(.5-cy)+110-up*e,hh*(.3+.7*e),{r:r+sway(t,3,dl*9),sh:.35,a:clamp(e*4)})};
  im('youth',10*k+30*k,y-215*k,h,{r:.2*k+q,clip:[0,cy]});
  fl('peony',150,190,430,.5,.05);fl('peony',-175,170,420,-.55,.1);fl('rose_c',-120,175,215,-.4,.12);fl('rose_c',115,160,230,.7,.0);fl('rose_c',5,225,215,2.1,.2);
  im('youth',0,y,h,{r:q,clip:[cy,1]});
  word('МЕН',-650,-190,108,2.56,{al:'l',d:.5,c:INK,r:-.05});word('ДЕ',-650,-74,108,2.86,{al:'l',d:.5,c:INK,r:-.05});word('ЕСІМДІ',662,-172,80,3.14,{al:'r',d:.5,c:INK,r:.04});word('БІЛМЕЙ',662,-78,76,3.64,{al:'r',d:.5,c:INK,r:.04});
  ransom('КЕТЕМ',0,400,185,4.24,{pal:['#1a0c0a','#fff1df'],r:-.03})}},

{t:4.92,bg:PAP,bo:'#070505',o:[0,-1],c:t=>({x:kf(t,[[4.9,-110],[5.75,-90],[6.25,100],[7.2,110]]),y:0,s:kf(t,[[4.9,.9],[5.9,1],[7.2,1.07]]),r:0}),f(t){
  const n=t>=5.96;if(n)fill('#070505');
  if(!n){at(0,0,.6,()=>{X.strokeStyle='rgba(120,40,40,.16)';X.lineWidth=2;for(let i=1;i<9;i++){X.beginPath();X.arc(0,0,i*150-(t*120)%150,0,7);X.stroke()}})}
  else circle(0,0,330+90*env(t),'#3a0a12',.9);
  const p=1+.09*Math.pow(Math.max(0,Math.sin(t*7.4)),6);im(n?'heart_r':'heart_c',0,10,640*p,{r:sway(t,2),sh:n?0:.35});
  const c=n?CR:INK;word('БҰЛ',-655,-120,150,4.92,{al:'l',d:.15,c,r:-.05,glow:n});word('СЕЗІМДІ',-655,12,72,5.3,{al:'l',d:.15,c:n?CR:'#a5182a',r:-.05,glow:n});
  word('ЕШ',660,-120,180,5.98,{al:'r',d:.15,c:'#ff6a48',r:.04,glow:1});word('СЕЗІМГЕ',660,32,76,6.36,{al:'r',d:.15,c,r:.04,glow:1})}},

{t:7.2,bg:'#0f4b4a',o:[-1,0],c:t=>({x:kf(t,[[7.2,-70],[9.7,40]]),y:kf(t,[[7.2,-80],[8.2,0],[9.7,20]]),s:kf(t,[[7.2,1.12],[8.1,1],[9.7,1.05]]),r:0}),f(t){
  circle(170,30,500*seg(t,7.2,7.8,eo),'#d9a441',.85);
  const x=-420,y=150;im('peony',620,470,640,{d:1.35,r:.5+sway(t,2),flip:1,sh:.3});
  im('justice',x,y,1060,{r:sway(t,.4)});
  const ang=kf(t,[[7.3,-.1],[8,.05],[8.35,-.04],[8.75,.36],[9.1,.27],[9.6,.31]]),P=scales(x+313,y-240,t,ang);let[a,b]=P(1);im('heart_r',a,b-105,300*beat(t),{r:.15,sh:0});
  [a,b]=P(-1);im('watch_c',a-30,b-62,150,{r:-.5});im('rose_c',a+42,b-42,105,{r:.4});
  line([['ТЕҢЕУГЕ',7.2],['ДЕ',8.14]],660,-440,92,{al:'r',d:.5,c:CR,r:-.02});line([['КЕЛМЕЙДІ',8.38]],655,-270,92,{al:'r',d:.5,c:INK,r:-.03});line([['ЕКЕН',9.2]],655,-165,92,{al:'r',d:.5,c:INK,r:-.03})}},

{t:9.7,bg:'#9cbfe0',o:[-1,0],zoom:1,c:t=>{const z=ei((t-11.72)/.32);return{x:lerp(kf(t,[[9.7,-30],[10.62,20],[11,1300],[12,1310]]),1253,z),y:lerp(kf(t,[[9.7,0],[11.6,0],[12,30]]),-123,z),s:kf(t,[[9.7,1.06],[10.5,1],[10.8,.9],[11.1,1],[11.7,1.05]])*(1+16*z),r:z*.5}},f(t){
  sky('#f3e4e0','#6da3da');im('sky',600,0,1500,{d:.45,sh:0,a:.55,op:'soft-light'});im('cloud1',-300,470,560,{d:.6,sh:.15});im('cloud2',900,480,620,{d:.6,sh:.15});
  im('mini2_c',-370,-440,900,{ay:0,r:.05+Math.sin((t-9.7)*3.2)*.09*Math.exp(-(t-9.7)*.6)});at(-370,-440,1,()=>{X.strokeStyle='#8a6a35';X.lineWidth=7;X.beginPath();X.moveTo(0,8);X.lineTo(0,-300);X.stroke()});
  if(t<10.85)word('СУРЕТІҢНЕН',660,-60,84,9.76,{al:'r',r:-.05,grad:['#4c63c4','#7a4fb0'],glow:'rgba(255,255,255,.6)'});im('rose_c',420,310,330,{r:t*.2,d:1.1});
  im('eye_c',1330,-130,580,{r:sway(t,2)});im('rose_c',800,330,300,{r:-t*.2,d:1.3,blur:4});im('peony',1960,250,680,{r:-.3,d:1.3,flip:1});
  word('КӨЗІМДІ',1300,262,118,10.8,{r:-.03,c:'#2c2a63'});word('АЛМАЙ',1300,398,130,11.52,{r:-.03,c:'#ff5a1f',glow:'rgba(255,240,220,.8)'});
  const z=seg(t,11.86,12.02,x=>x);if(z>0){X.globalAlpha=z;fill('#070505');X.globalAlpha=1}}},

{t:12.02,bg:'#070505',o:[0,1],in:0,c:t=>({x:kf(t,[[12,-40],[14.5,20]]),y:0,s:kf(t,[[12,1.3],[12.5,1],[14.5,1.06]]),r:kf(t,[[12,.03],[14.5,-.01]])}),f(t){
  circle(0,-20,1500*seg(t,12.02,12.5,eo),BUR,1);circle(0,-20,430*seg(t,12.15,12.7,eo),'#8f2f43',.9);
  im('lady',0,230,1000,{r:sway(t,.5)});const k=seg(t,13.14,13.75,back);im('mask2',lerp(5,-330,k),lerp(-10,190,k),lerp(600,560,k),{r:-.42*k+sway(t,.5),sh:.5});
  word('КҮНДЕ',-655,-300,98,12.02,{al:'l',d:.5,c:'#ffb978',r:-.04});word('ОСЫЛАЙ',-655,-190,84,12.46,{al:'l',d:.5,c:'#ffb978',r:-.04});word('ӨЗІМДІ',655,-270,88,13.14,{al:'r',d:.5,c:CR,r:.04});
  ransom('АЛДАЙМЫН',0,415,150,13.84,{pal:['#fff1df','#140c0a'],r:-.025,step:.045})}},

{t:14.52,bg:PAP,o:[1,0],c:t=>({x:kf(t,[[14.5,-130],[16.75,170]]),y:kf(t,[[14.5,110],[16.75,-60]]),s:kf(t,[[14.5,1.5],[15.3,1.05],[16.75,1.16]]),r:kf(t,[[14.5,-.09],[16.75,.035]])}),f(t){
  im('maze_t',0,0,1560,{d:.9,sh:0});const p=(t-14.52)/2.2;
  im('key',lerp(720,-140,io(p*1.05)),lerp(420,215,io(p))+Math.sin(t*5)*16,350,{r:-1.1+p*2.6,sh:.75});
  word('ТАБАЙЫҚШЫ-АУ',0,-240,98,14.54,{d:.4,c:CR,strip:'#120807',r:-.05});word('БІР',-300,-92,98,15.56,{d:.4,c:INK,strip:MUS,r:-.03});word('АМАЛЫН',125,-104,98,15.84,{d:.4,c:INK,strip:MUS,r:-.03})}},

{t:16.74,bg:'#a9c6e4',o:[0,-1],c:t=>({x:kf(t,[[16.7,-30],[19.2,30]]),y:kf(t,[[16.7,-160],[18.3,0],[19.2,60]]),s:kf(t,[[16.7,1.08],[19.2,1]]),r:0}),f(t){
  sky('#f6dfd6','#4f92da');im('sky',0,-20,1500,{d:.4,sh:0,a:.6,op:'soft-light'});const p=(t-16.7)/2.5;
  im('cloud2',-380,330-p*160,620,{d:.6,sh:.2});im('cloud1',420,330-p*260,640,{d:.8,sh:.2});
  im('icarus',lerp(260,60,p),lerp(-620,80,eo(p*1.7))+p*130,640,{r:-.7+p*1.5,sh:.35});
  for(let i=0;i<9;i++)im('rose_c',-600+i*150+rnd(i)*90,-900+((t-16)*(330+rnd(i+5)*420)+rnd(i+9)*900)%2100,60+rnd(i+2)*60,{r:t*(1+rnd(i)*2),d:.8,sh:.15});
  im('cloud1',-520,640-p*330,560,{d:1.3,sh:.25,flip:1});im('cloud2',560,690-p*300,560,{d:1.5,sh:.25});
  line([['БАРА',16.76,{grad:['#3850b8','#3f6fd0']}],['ЖАТЫР',17.1,{grad:['#3f6fd0','#6b46b0']}]],-640,-385,116,{al:'l',d:.4,r:-.04});
  word('ТӨЗІМІМ',-650,230,104,17.82,{al:'l',d:.4,r:-.03,c:'#ff5a1f',glow:'rgba(60,10,0,.55)'});word('ҚАЛМАЙ',650,365,136,18.36,{al:'r',d:.4,r:-.03,c:'#ff5a1f',glow:'rgba(60,10,0,.55)'})}},

{t:19.2,bg:'#050404',bo:RED,o:[-1,0],c:t=>({x:kf(t,[[19.2,10],[21.45,-30]]),y:kf(t,[[19.2,-40],[20.2,0]]),s:kf(t,[[19.2,1.03],[20.2,1],[21.45,1.06]]),r:-.01}),f(t){
  const w=seg(t,20.15,20.7);circle(330,60,w*1500,RED);im('peony_r',-560,430+500*(1-seg(t,20.2,20.9,eo)),760,{d:1.3,r:-.25,a:seg(t,20.2,20.4)});
  watch('watch_r',400,-790+lerp(-900,0,eo((t-19.1)/.8)),1420,Math.sin(t*2.6)*.13,t*(1+seg(t,20.2,21.4)*.4),'#2a0505');
  im('skel',-90,330+500*(1-seg(t,20.4,21,eo)),620,{r:sway(t,3),a:seg(t,20.4,20.55),sh:.4});
  word('ТОҚТАТПАСАҢ',-655,-292,84,19.2,{al:'l',d:.6,r:-.17,c:CR,glow:w<1});word('ДЕР',-640,-130,92,20.2,{al:'l',d:.6,r:-.1,c:CR});word('КЕЗІНДЕ',-640,-14,92,20.55,{al:'l',d:.6,r:-.1,c:CR})}},

{t:21.45,bg:CRE,o:[-1,0],c:t=>({x:kf(t,[[21.4,-30],[23.9,30]]),y:kf(t,[[21.4,40],[23.9,-40]]),s:kf(t,[[21.4,1.1],[22,1],[23.9,1.04]]),r:kf(t,[[21.4,-.02],[23.9,.015]])}),f(t){
  circle(0,60,400*seg(t,21.45,22,eo),'#f3b9a4',.85);const h=1080,y=185,k=seg(t,21.9,23.9),hx=-30+k*70+Math.sin(t*2)*18,hy=lerp(-160,-330,k);
  im('credi_r',0,y,h,{clip:[.385,1]});at(-28,y-h*.115,1,()=>{X.fillStyle='#5c0d0b';X.beginPath();X.ellipse(0,0,48,11,0,0,7);X.fill()});
  at(0,0,1,()=>{X.strokeStyle='#3a0a08';X.lineWidth=5;X.beginPath();X.moveTo(-28,y-h*.115);X.quadraticCurveTo(-90+Math.sin(t*3)*30,(hy+y-h*.1)/2,hx,hy+90);X.stroke()});
  im('rose_r',hx,hy,lerp(310,390,k),{r:sway(t,6)});
  const c='#5c1712';line([['МЕН',21.62],['ДЕ',21.86]],-655,-190,94,{al:'l',d:.5,c,r:-.05});word('ЕСІМДІ',-655,-80,94,22.02,{al:'l',d:.5,c,r:-.05});word('БІЛМЕЙ',655,-130,88,22.68,{al:'r',d:.5,c,r:.04});
  ransom('КЕТЕМ',0,410,180,23.16,{pal:[RED,'#fff4ea'],r:.03})}},

{t:23.92,bg:'#f2b7a3',o:[0,1],c:t=>({x:kf(t,[[23.9,-30],[26.1,30]]),y:kf(t,[[23.9,50],[25,0]]),s:kf(t,[[23.9,1.1],[24.6,1],[26.1,1.07]]),r:0}),f(t){
  sky('#ffeadc','#e9806a');im('sky_r',0,0,1500,{d:.4,sh:0,a:.5});im('cloud2_r',300,420,640,{d:.6,sh:.2});im('cloud1_r',-380,450,620,{d:.8,sh:.2});
  const k=seg(t,23.95,25.2,eo),p=1+.12*Math.pow(Math.max(0,Math.sin(t*7.4)),6);
  circle(0,30,170*p,'rgba(220,28,18,.22)');circle(0,30,240*p,'rgba(220,28,18,.12)');
  im('adamL_r',lerp(-1100,-560,k),30+Math.sin(t*2)*8,520,{r:.02});im('adamR_r',lerp(1100,570,k),70-Math.sin(t*2)*8,520,{r:-.02});im('heart_r',0,30,330*p,{r:sway(t,3)});
  im('cloud1_r',-560,640,520,{d:1.3,sh:.25,flip:1});im('cloud2_r',600,650,520,{d:1.4,sh:.25});
  line([['БҰЛ',23.95],['СЕЗІМДІ',24.2]],0,-370,124,{r:-.03,d:.5,c:'#8e1512'});line([['ЕШ',24.98],['СЕЗІМГЕ',25.26]],0,385,130,{r:-.03,d:.5,c:'#fff',glow:'rgba(120,10,0,.9)'})}},

{t:26.18,bg:'#050404',o:[1,0],c:t=>({x:0,y:kf(t,[[26.2,30],[28.6,0]]),s:kf(t,[[26.2,.92],[28.6,1.08]]),r:0}),f(t){
  at(0,120,.9,()=>{X.strokeStyle=RED;X.lineWidth=9;X.shadowColor=RED;X.shadowBlur=40;X.beginPath();X.arc(0,0,300,-1.57,-1.57+6.284*seg(t,26.3,27.6));X.stroke();X.shadowBlur=0});
  const mg=()=>{const s=IM.magd,h=640,w=h*s.width/s.height;X.save();X.beginPath();X.arc(0,0,296,0,7);X.clip();X.filter='brightness(1.35)';X.drawImage(s,-w*.5,-h*.5,w,h);X.filter='none';X.restore()},ma=seg(t,26.2,26.6);
  at(0,120,.9,()=>{X.globalAlpha=ma;mg()});at(0,740,.9,()=>{X.globalAlpha=ma*.3;X.scale(1,-1);mg()});
  at(0,620,1,()=>{const q=X.createLinearGradient(0,-170,0,60);q.addColorStop(0,'rgba(5,4,4,0)');q.addColorStop(1,'#050404');X.fillStyle=q;X.fillRect(-3000,-170,6000,1500)});
  line([['ТЕҢЕУГЕ',26.28],['ДЕ',27]],0,-395,122,{c:CR,glow:1,d:.5});line([['КЕЛМЕЙДІ',27.34],['ЕКЕН',28]],0,-275,92,{c:'#ff6a48',glow:1,d:.5})}},

{t:28.58,bg:RED,o:[0,-1],c:t=>({x:0,y:0,s:kf(t,[[28.6,.86],[29.55,1],[29.75,1.3],[30.95,1.42]]),r:kf(t,[[28.6,-.05],[29.55,0],[30.95,.03]])}),f(t){
  const k=seg(t,28.55,29.3,eo);circle(0,0,520,'#b5120c',.6);
  for(const p of PT)im(p.n,p.x*k,p.y*k,p.h,{r:p.r+sway(t,2,p.x),d:p.d,sh:.45,blur:p.d>1.35?4:0});
  if(t<29.66)word('СУРЕТІҢНЕН',0,0,128,28.6,{c:CR,r:-.05,strip:'#1a0504'});
  else{const e=seg(t,29.62,29.95,back);im('eye_c',12,-145,330*e,{r:sway(t,3),sh:.6});word('КӨЗІМДІ',0,60,100,29.68,{c:CR,strip:'#1a0504',r:-.03});ransom('АЛМАЙ',0,215,112,30.3,{pal:['#fff1df','#1a0504'],r:-.02})}}},

{t:30.95,bg:CRE,o:[1,0],c:t=>({x:kf(t,[[30.9,-30],[33.2,20]]),y:0,s:kf(t,[[30.9,1.12],[31.5,1],[33.2,1.06]]),r:0}),f(t){
  im('peony_r',-600,480,620,{r:-.2,d:1.2});im('peony_r',620,480,620,{r:.2,flip:1,d:1.2});
  const h=900,y=130,k=seg(t,31.3,32.1),m=seg(t,32,32.35),N=6;
  for(let i=0;i<N;i++){const o=[0,70,-90,60,-50,30][i]*(k+.35*env(t)*k)*(1-.5*m),odd=i%2;im(odd?'youth_r':'youth',o,y,h,{clip:[i/N,(i+1)/N+.002]});
    if(odd&&m>0)im('mask1_r',o+lerp(420,0,m),y+10,h*1.02,{clip:[i/N,(i+1)/N+.002],a:clamp(m*3)});
    if(k>.2)at(o,y+h*(i/N-.5),1,()=>{X.strokeStyle='#fff6ee';X.lineWidth=5;X.beginPath();X.moveTo(-330,0);X.lineTo(330,0);X.globalAlpha=k*.9;X.stroke()})}
  const c='#5c1712';word('КҮНДЕ',-655,-330,98,30.95,{al:'l',d:.5,c,r:-.04});word('ОСЫЛАЙ',-655,-222,80,31.32,{al:'l',d:.5,c,r:-.04});word('ӨЗІМДІ',655,-280,86,31.96,{al:'r',d:.5,c:RED,r:.04});
  ransom('АЛДАЙМЫН',0,415,150,32.7,{pal:['#1a0504','#fff4ea'],r:.02,step:.04})}},

{t:33.25,bg:'#040303',o:[0,0],c:t=>({x:0,y:kf(t,[[33.2,40],[35.4,0],[38,20]]),s:kf(t,[[33.2,1.1],[34.2,1],[38,1.1]]),r:0}),f(t){
  const z=1-seg(t,37.95,38.45),fl=(.88+.12*Math.sin(t*23)*Math.sin(t*13.7)+.12*env(t));at(0,60,1,()=>{const s=IM.candle,h=1420,w=h*s.width/s.height;X.globalAlpha=seg(t,33.2,33.6)*z*clamp(fl);X.drawImage(s,-w*.415,-h*.5,w,h);
      X.globalAlpha=1;const q=X.createRadialGradient(20,-30,170,20,20,520);q.addColorStop(0,'rgba(4,3,3,0)');q.addColorStop(.72,'rgba(4,3,3,.86)');q.addColorStop(1,'rgba(4,3,3,1)');X.fillStyle=q;X.fillRect(-1200,-1000,2400,2000);
      X.globalCompositeOperation='screen';X.globalAlpha=z*fl*.5;const u=X.createRadialGradient(0,-150,0,0,-150,560);u.addColorStop(0,'#ff9a3c');u.addColorStop(.3,'rgba(200,70,20,.35)');u.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=u;X.fillRect(-900,-900,1800,1800)});
  for(let i=0;i<34;i++){const p=(t*.22*(1+rnd(i))+rnd(i+7))%1;circle(-650+rnd(i+30)*1300+Math.sin(t+i)*30,500-p*1100,1.5+rnd(i)*3,`rgba(255,150,70,${.7*(1-p)*z})`,1.2)}
  if(t>37.95)at(0,-190,1,()=>{const k=t-37.95;X.strokeStyle=`rgba(200,190,185,${.3*clamp(1-k/.8)})`;X.lineWidth=14;X.filter='blur(7px)';X.beginPath();for(let i=0;i<40;i++)X.lineTo(Math.sin(i*.24+t*4)*i*.9,-i*11*clamp(k*2.4));X.stroke();X.filter='none'});
  const f=Math.max(0,t-37.95),c=CR,o='#ff9d42';word('ТАБАЙЫҚШЫ-АУ',-660,-440,66,33.36,{al:'l',d:.4,c:o,glow:1,fall:f});line([['БІР',34.42],['АМАЛЫН',34.74]],660,-440,66,{al:'r',d:.4,c,glow:1,fall:f});
  word('БАРА',-655,-60,112,35.52,{al:'l',d:.4,c,glow:1,r:-.03,fall:f});word('ЖАТЫР',-655,62,92,36,{al:'l',d:.4,c,glow:1,r:-.03,fall:f});word('ТӨЗІМІМ',655,0,80,36.64,{al:'r',d:.4,c,glow:1,r:.03,fall:f});
  ransom('ҚАЛМАЙ',0,410,150,37.28,{pal:['#ff9d42','#160806'],fall:f});
  const e=seg(t,38.35,38.85,x=>x);if(e>0){X.globalAlpha=e;fill('#000');X.globalAlpha=1}}}
];
const DUR=39;
function scene(t){T=t;let i=SC.length-1;while(i>0&&SC[i].t>t)i--;const s=SC[i],n=SC[i+1],p=SC[i-1];let v=0;off=[0,0];
  if(p&&s.in!==0){const k=(t-s.t)/.42,e=1-eo(k);if(k<1){off=[-p.o[0]*W*.55*e,-p.o[1]*H*.55*e];v=e>.03}}
  if(n&&!s.zoom){const k=(t-(n.t-.17))/.17;if(k>0){const e=ei(k);off=[s.o[0]*W*.6*e,s.o[1]*H*.6*e];v=1}}
  if(s.zoom&&t>11.7)v=1;
  let bg=s.bg;if(p&&t-s.t<.12)bg=mix(p.bo||p.bg,s.bg,.5+.5*(t-s.t)/.12);if(n&&n.t-t<.12&&!s.zoom)bg=mix(s.bo||s.bg,n.bg,.5*(1-(n.t-t)/.12));
  X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.globalCompositeOperation='source-over';fill(bg);cam=s.c(t);cam.s*=1+.012*env(t);s.f(t);return v}
const acc=mk(W,H),ac=acc.getContext('2d');
window.frame=f=>{const t=f/FPS,fast=scene(t);if(!fast){post(scr,f);return}
  ac.globalAlpha=1;ac.drawImage(scr,0,0);const N=12;for(let i=1;i<N;i++){scene(t+i/N*.6/FPS);ac.globalAlpha=1/(i+1);ac.drawImage(scr,0,0)}post(acc,f)};
window.ready=load().then(()=>initPost());
