// ---------- characters & props ----------
const SK='#ffe0c6',SKs='#e3a596',HA='#1a1b30',HAs='#0e0e1c',PJ='#f8f4ec',PJs='#a7b2dd';
function bear(s=1){ // white teddy, centre of the pyjama
 const o={f:'#ffffff',s:'#cfd8f2',sh:[-5,-5],w:2.6};
 union([el(-34,-34,17),el(34,-34,17),el(0,0,50,44)],o);
 shape(el(-34,-35,8),{f:'#dfe4f6',w:0});shape(el(34,-35,8),{f:'#dfe4f6',w:0});
 shape(el(0,14,20,15),{f:'#eef1fb',w:1.8});shape(el(0,7,8,5.5),{f:INK,w:0});
 line([[0,12],[0,18],[-8,22]],1.8);line([[0,18],[8,22]],1.8);
 shape(el(-20,-6,5,6),{f:INK,w:0});shape(el(20,-6,5,6),{f:INK,w:0});
 shape(el(-31,10,6,4),{f:'#f9c9cd',w:0});shape(el(31,10,6,4),{f:'#f9c9cd',w:0});}
function eye(x,y,sx,o,side){ // small eye used on the head
 const op=o.open??1,ir=o.iris??1,h=29*op,w=21*sx*(op>1.2?1.16:1);
 if(op<.15){line([[x-w,y+3],[x,y+9],[x+w,y+3]],5);return}
 shape([[x-w,y-h*.35],[x-w*.4,y-h*.95],[x+w*.45,y-h*.95],[x+w,y-h*.3],[x+w*.82,y+h*.6],[x,y+h*.92],[x-w*.82,y+h*.6]],{f:'#fff',w:2.4,inn:()=>{
  C.fillStyle='#c3cbea';C.fillRect(x-40,y-60,80,60-h*.55);
  const ix=x+(o.lx||0)*8,iy=y+(o.ly||0)*8;
  shape(el(ix,iy,15*ir*sx,20*ir),{f:'#6b3f2a',w:3});shape(el(ix,iy+8*ir,10*ir*sx,9*ir),{f:'#b9743f',w:0});shape(el(ix,iy-1,8*ir*sx,11*ir),{f:INK,w:0});
  shape(el(ix-6*sx,iy-9*ir,5.4*sx,6.5),{f:'#fff',w:0});shape(el(ix+6*sx,iy+8*ir,2.8,3.4),{f:'#fff',w:0});}});
 line([[x-w-3,y-h*.22],[x-w*.45,y-h*.98],[x+w*.45,y-h*.98],[x+w+3,y-h*.22]],8);
 line([[x+side*(w-1),y-h*.35],[x+side*(w+8),y-h*.42]],4);}
function mouth(x,y,m){
 if(m=='o')shape(el(x,y,9,12),{f:'#8c2f3a',w:3});
 else if(m=='shout')shape([[x-24,y-12],[x,y-17],[x+24,y-12],[x+17,y+16],[x,y+25],[x-17,y+16]],{f:'#8c2f3a',w:3.4,inn:()=>{shape(el(x,y+20,17,11),{f:'#f0808a',w:0});C.fillStyle='#fff';C.fillRect(x-20,y-20,40,9)}});
 else if(m=='grit')shape([[x-24,y-7,1],[x+24,y-9,1],[x+19,y+11],[x-19,y+12]],{f:'#fff',w:3.2,inn:()=>{line([[x-22,y+2],[x+22,y+1]],1.8);[-10,0,10].forEach(k=>line([[x+k,y-10],[x+k,y+13]],1.6))}});
 else if(m=='pout'){line([[x-9,y+3],[x-3,y-3],[x,y],[x+3,y-3],[x+9,y+3]],4);line([[x-4,y+8],[x+4,y+8]],2)}
 else if(m=='smile')line([[x-15,y-4],[x,y+5],[x+15,y-4]],3.6);
 else line([[x-10,y],[x+10,y]],3.4)}
function head(o={}){ // radius ~100, turn -1..1
 const t=o.turn||0,wd=o.wind||0,pf=o.puff||0,lf=o.lift||0,tx=t*26;
 // back hair (straight, chin length)
 shape([[0,-128],[72,-108],[112,-40],[116+wd*.5,20],[120+wd,66-lf,1],[100+wd*.8,58-lf],[92+wd,82-lf,1],[60,60],[-60,60],[-92+wd,82-lf,1],[-100+wd*.8,58-lf],[-120+wd,66-lf,1],[-116+wd*.5,20],[-112,-40],[-72,-108]],{f:HA,s:HAs});
 if(Math.abs(t)>.25)shape(el(-Math.sign(t)*86,26,14,20),{f:SK,s:SKs,sh:[-3,-3]});
 const pL=pf*(t>0?28:40),pR=pf*(t<0?28:40);
 shape([[-86+tx*.2,-30],[-88+tx*.1-pL*.6,20],[-76-pL,58],[-42+tx*.3-pL*.3,88],[tx*.45,101],[42+tx*.3+pR*.3,88],[76+pR,58],[88+tx*.1+pR*.6,20],[86+tx*.2,-30],[55,-92],[-55,-92]],{f:SK,s:SKs,sh:[-9,-7],inn:()=>{
  // shadow cast by the fringe
  C.fillStyle=SKs;C.beginPath();C.moveTo(-110,-120);C.lineTo(110,-120);C.lineTo(110,-6);for(let i=0;i<=8;i++)C.lineTo(96-i*24,i%2?-2:-20);C.fill()}});
 const e=o.eye||{},far=1-.22*Math.abs(t);
 if(o.blush!==0){C.globalAlpha=.55;const b=1+pf*.7;shape(el(-56+tx,54,17*b,10*b),{f:'#ff8f8a',w:0});shape(el(56+tx,54,17*b,10*b),{f:'#ff8f8a',w:0});C.globalAlpha=1;
  [-1,1].forEach(q=>[-6,2,10].forEach(k=>line([[q*56+tx+k,50],[q*56+tx+k-4,58]],1.7,'#c8504e')))}
 eye(-40+tx*1.05,22,t<0?far:1,e,-1);eye(40+tx*1.05,22,t>0?far:1,e,1);
 line([[tx*1.5-2,46],[tx*1.5+3*Math.sign(t||1),50]],3);
 mouth(tx*1.25,72,o.mouth);
 if(pf)[-1,1].forEach(q=>line([[q*(62)+tx*.6,80],[q*74+tx*.4,72],[q*80+tx*.4,60]],2.2));
 // fringe
 const B=[[-98,24,1],[-90,-10],[-80,2,1],[-66,-22],[-56,-4,1],[-38,-28],[-30,-4,1],[-12,-30],[-2,-2,1],[14,-28],[26,-6,1],[40,-28],[52,-4,1],[66,-22],[78,2,1],[90,-12],[98,24,1]].map(q=>[q[0]+tx*(1-Math.abs(q[0])/130)+wd*.16*(q[2]||0),q[1],q[2]]);
 shape([[-112,40+0*lf],...[],...B,[112,40],[114,-30],[76,-106],[0,-130],[-76,-106],[-114,-30]],{f:HA,s:HAs,sh:[-6,-5],inn:()=>{
  const p=[];for(let i=0;i<=14;i++){const x=-88+i*12.6;p.push([x+tx*.3,-72-26*Math.cos(x/75)+(i%2?0:9),1])}for(let i=14;i>=0;i--){const x=-88+i*12.6;p.push([x+tx*.3,-58-26*Math.cos(x/75)+(i%2?-3:13),1])}shape(p,{f:'#5a6fc4',w:0});
  [-60,-20,22,62].forEach(x=>line([[x*.35+tx*.3,-124],[x+tx*.5,-70],[x*1.08+tx*.6,-20]],1.8,'#3a406c'))}});
 // brows over fringe
 const br=o.brow||0;[-1,1].forEach(q=>line([[q*62+tx,-28+(br<0?br*-6:br*-8)],[q*40+tx,-36-Math.abs(br)*2],[q*20+tx,-28+br*13]],5.5));
 if(o.sweat)shape([[96,-60-o.sweat*10],[106,-38],[96,-26],[86,-38]],{f:'#bfe6ff',w:2.4});
}
function fist(x,y,r,rot=0){at(x,y,r/20,rot,()=>{shape([[-18,-14],[0,-20],[17,-14],[21,2],[15,17],[-4,20],[-19,12]],{f:SK,s:SKs,sh:[-4,-4]});[-6,3,11].forEach((k,i)=>line([[4,-13+i*9],[19,-11+i*9]],2.2))})}
function foot(x,y,r){at(x,y,1,r,()=>{shape([[-15,-16],[10,-17],[34,-4],[42,8],[34,16],[-12,16],[-19,4]],{f:SK,s:SKs,sh:[-3,-5]});[28,34].forEach(k=>line([[k,3],[k+5,8]],1.8))})}
const sleeve={f:PJ,s:PJs,sh:[-7,-6]};
// full figure. origin = pelvis. feet/hands in pelvis space
function child(o){const L=o.lean||0,rot=(x,y)=>[x*Math.cos(L)-y*Math.sin(L),x*Math.sin(L)+y*Math.cos(L)];
 const shN=rot(-34,-122),shF=rot(36,-122),[hN,hF]=o.hands,[fN,fF]=o.feet;
 const arm=(s,h,d)=>{const k=ik(...s,...h,82,78,d);limb(s,k,h,[25,24,23],sleeve);const a=Math.atan2(h[1]-k[1],h[0]-k[0]);line([[h[0]-18*Math.sin(a)-10*Math.cos(a),h[1]+18*Math.cos(a)-10*Math.sin(a)],[h[0]+18*Math.sin(a)-10*Math.cos(a),h[1]-18*Math.cos(a)-10*Math.sin(a)]],2);line([[k[0]-6,k[1]-8],[k[0]+4,k[1]+4]],2)};
 const leg=(x,f)=>{foot(f[0]+4,f[1],f[2]||0);const k=ik(x,-4,f[0],f[1]-12,92,92,-1);limb([x,-4],k,[f[0],f[1]-12],[35,30,27],sleeve);line([[k[0]-14,k[1]],[k[0]+6,k[1]+5]],2)};
 if(!o.handsUnder)arm(shF,hF,o.bF??1);
 leg(24,fF);leg(-20,fN);
 const hd=()=>at(...rot(4,-206),.7,L*.5+(o.hr||0),()=>head(o.head));
 C.save();C.rotate(L);
 shape([[-50,14],[-46,-50],[-50,-118],[-26,-142],[26,-142],[50,-118],[46,-50],[52,12],[0,22]],{f:PJ,s:PJs,sh:[-12,-6],inn:()=>{line([[-48,2],[0,10],[50,0]],2);line([[-40,-20],[-24,-10]],2);line([[42,-30],[28,-18]],2)}});
 at((o.head?.turn||0)*12,-66,.58,0,()=>bear());
 shape([[-28,-140,1],[0,-122],[28,-140,1],[16,-150],[-16,-150]],{f:SK,s:SKs,w:2.4});
 line([[-34,-140],[-16,-118],[0,-122]],3);line([[34,-140],[18,-118],[0,-122]],3);C.restore();
 if(o.itemBehind)o.item();hd();if(!o.itemBehind&&o.item)o.item();
 if(o.handsUnder)arm(shF,hF,o.bF??1);
 arm(shN,hN,o.bN??1);fist(hF[0],hF[1],21,o.hrot||0);fist(hN[0],hN[1],21,o.hrot||0)}
// keyboard, origin = grip end, extends +x
function keyboard(w=400,h=128,seed=0){shape(rbox(0,-h/2,w,h,12),{f:'#4c5a94',s:'#2a3260',sh:[-3,-9]});
 const cw=(w-24)/13,ch=(h-26)/4;for(let r=0;r<4;r++)for(let c=0;c<13;c++){if(r==3&&c>3&&c<8)continue;if(seed&&hash(seed+r*13+c)<.12)continue;const x=12+c*cw,y=-h/2+9+r*ch;C.fillStyle='#141a3a';C.fillRect(x+1,y+3,cw-3,ch-2);C.fillStyle=(r==0&&c==0)?'#ff9a4a':(r==2&&c==12)?'#ffc861':'#d8def2';C.fillRect(x+1,y,cw-4,ch-5);C.fillStyle='#ffffff';C.fillRect(x+3,y+2,cw-9,(ch-5)*.45)}
 const x=12+4*cw,y=-h/2+9+3*ch;C.fillStyle='#d8def2';C.fillRect(x+1,y,cw*4-4,ch-5);C.fillStyle='#fff';C.fillRect(x+4,y+2,cw*4-10,(ch-5)*.45)}
// larva: list of points from tail to head
function larva(pts,r,o={}){const n=pts.length;C.save();const R=i=>r*(i==n-1?1.12:.72+.3*Math.sin(Math.PI*(i+.7)/n));
 const lw=2.6/Math.pow(scr(),.8);
 pts.forEach((p,i)=>{C.fillStyle=INK;C.beginPath();C.arc(p[0],p[1],R(i)+lw,0,TAU);C.fill()});
 pts.forEach((p,i)=>{C.fillStyle='#b9c4e8';C.beginPath();C.arc(p[0],p[1],R(i),0,TAU);C.fill();C.save();C.clip();C.fillStyle=o.gold?'#ffe9a0':'#fffdf6';C.beginPath();C.arc(p[0]-R(i)*.2,p[1]-R(i)*.26,R(i)*.98,0,TAU);C.fill();C.restore();
  if(i<n-1){const q=pts[i+1],a=Math.atan2(q[1]-p[1],q[0]-p[0]);C.strokeStyle='#6d78a8';C.lineWidth=lw*.8;C.beginPath();C.arc(p[0],p[1],R(i)*.97,a-.75,a+.75);C.stroke()}});
 const h=pts[n-1],q=pts[n-2],a=o.face??Math.atan2(h[1]-q[1],h[0]-q[0]);
 C.translate(h[0],h[1]);C.rotate(a+(o.faceUp?0:Math.PI/2));const k=r*1.12;
 [-1,1].forEach(s=>{if(o.dizzy){C.strokeStyle=INK;C.lineWidth=lw;C.beginPath();C.moveTo(s*k*.42-k*.17,-k*.35);C.lineTo(s*k*.42+k*.17,-k*.05);C.moveTo(s*k*.42+k*.17,-k*.35);C.lineTo(s*k*.42-k*.17,-k*.05);C.stroke()}else{C.fillStyle=INK;C.beginPath();C.ellipse(s*k*.42,-k*.2,k*.17,o.blink?k*.04:k*.24,0,0,TAU);C.fill();if(!o.blink){C.fillStyle='#fff';C.beginPath();C.arc(s*k*.42-k*.05,-k*.3,k*.075,0,TAU);C.fill()}}
  C.fillStyle='#ffa9a6';C.beginPath();C.ellipse(s*k*.66,k*.12,k*.16,k*.1,0,0,TAU);C.fill()});
 C.strokeStyle=INK;C.lineWidth=lw*.8;C.beginPath();C.arc(0,k*.02,k*.14,.2,Math.PI-.2);C.stroke();
 [-1,1].forEach(s=>{C.beginPath();C.moveTo(s*k*.25,-k*.92);C.quadraticCurveTo(s*k*.35,-k*1.4,s*k*.6,-k*1.45);C.stroke();C.fillStyle=INK;C.beginPath();C.arc(s*k*.6,-k*1.45,k*.09,0,TAU);C.fill()});
 C.restore()}
// crawl along polyline path, d = head distance, inchworm pulse
function crawl(path,d,t,gap,n=6,hump=8){const m=smooth(path,false,14),L=[0];for(let i=1;i<m.length;i++)L.push(L[i-1]+Math.hypot(m[i][0]-m[i-1][0],m[i][1]-m[i-1][1]));
 const g=s=>{if(s<0){const a=Math.atan2(m[1][1]-m[0][1],m[1][0]-m[0][0]);return [m[0][0]+Math.cos(a)*s,m[0][1]+Math.sin(a)*s,a]}let i=1;while(i<m.length-1&&L[i]<s)i++;const f=(s-L[i-1])/(L[i]-L[i-1]||1);return [lerp(m[i-1][0],m[i][0],f),lerp(m[i-1][1],m[i][1],f),Math.atan2(m[i][1]-m[i-1][1],m[i][0]-m[i-1][0])]};
 const o=[];const pu=.5+.5*Math.sin(t*9);for(let i=0;i<n;i++){const s=d-(n-1-i)*gap*(1-.28*pu),q=g(s),w=Math.sin(t*9-i*1.1)*hump*.35;o.push([q[0]-Math.sin(q[2])*w,q[1]+Math.cos(q[2])*w])}return o}
function feather(x,y,r,s,sh=0){at(x,y,s,r,()=>{shape([[-52,4,1],[-30,-13],[8,-20],[44,-10],[58,2,1],[36,12],[22,9,1],[14,17],[-12,15],[-18,9,1],[-30,12]],{f:'#ffffff',s:'#b4c0ea',sh:[-3,-6],w:2.6});line([[-66,8],[-20,1],[46,0]],2,'#5e6a9c')})}
// giant moth. sp=spread 0..1, fl=flap, ey=eye glow. wings ~±620
const WG={up:[[30,-40],[120,-230],[300,-370],[500,-430],[640,-420,1],[610,-300],[600,-200],[545,-100],[400,-20],[200,20],[40,10]],
 lo:[[30,0],[180,20],[380,30],[470,110],[455,230],[390,290],[375,390,1],[320,330],[230,310],[130,220],[40,90]]};
function wing(g,fn){shape(WG[g],{f:'#e6ebf7',s:'#8f9dcc',sh:[-16,-20],w:4.6,inn:fn})}
function moth(o={}){const sp=o.sp??1,fl=o.fl||0,ey=o.ey??1;
 [-1,1].forEach(q=>{C.save();C.scale(q,1);
  const sx=lerp(.12,1,sp)*(1-.16*Math.abs(fl));
  C.save();C.rotate(lerp(.9,.03,sp)+fl*.13);C.scale(sx,lerp(.8,1,sp));
  wing('lo',()=>{C.fillStyle='#a9b5dc';C.fill(P(smooth([[380,20],[500,110],[480,260],[390,420],[300,360],[390,230],[400,120]])));
   shape(el(285,165,62,58),{f:'#5b6aa5',w:3});shape(el(285,165,42,38),{f:'#ffcf4a',s:'#e08a2c',sh:[-6,-6],w:2.6});shape(el(285,165,19,19),{f:'#161a3a',w:0});shape(el(276,155,7,7),{f:'#fff',w:0});
   [[90,60,220,120],[70,100,200,230]].forEach(l=>line([[l[0]-40,l[1]-40],[l[2],l[3]]],2.4,'#5b6aa5'))});C.restore();
  C.save();C.rotate(lerp(1.25,0,sp)-fl*.2);C.scale(sx,1);
  wing('up',()=>{C.fillStyle='#a9b5dc';C.fill(P(smooth([[500,-450],[660,-440],[640,-190],[540,-70],[430,0],[500,-130],[530,-250],[525,-350]])));
   for(let i=0;i<7;i++)shape(el(540+Math.sin(i*.9)*16-i*i*2.4,-385+i*52,13,15),{f:'#5b6aa5',w:0});
   shape([[150,-250],[215,-170],[240,-80],[230,30],[205,30],[205,-70],[180,-160],[130,-220]],{f:'#7785ba',w:0});
   shape(el(375,-215,82,74,-.3),{f:'#5b6aa5',w:3.4});shape(el(375,-215,58,52,-.3),{f:'#ffcf4a',s:'#e08a2c',sh:[-7,-8],w:3});shape(el(375,-215,27,27),{f:'#161a3a',w:0});shape(el(362,-230,9,9),{f:'#fff',w:0});
   [[330,-385],[560,-330],[590,-200],[470,-60]].forEach(l=>line([[40,-20],[l[0]*.5,l[1]*.45],l],2.4,'#5b6aa5'))});C.restore();
  C.restore()});
 // body
 const fz=(cx,cy,rx,ry,n,k)=>{const p=[];for(let i=0;i<n*2;i++){const a=i/n/2*TAU,q=i%2?1:1+k;p.push([cx+Math.cos(a)*rx*q,cy+Math.sin(a)*ry*q,i%2?0:1])}return p};
 shape(fz(0,150,64,150,22,.12),{f:'#dfe4f3',s:'#8d9ac8',sh:[-14,-6],w:4,inn:()=>{[70,120,170,220].forEach(y=>line([[-60,y],[0,y+16],[60,y]],3,'#5b6aa5'))}});
 [-1,1].forEach(q=>{[0,1].forEach(i=>line([[q*50,30+i*50],[q*(110-i*10),70+i*60],[q*(92-i*10),130+i*64]],9,'#2b3157'))});
 shape(fz(0,5,112,78,22,.2),{f:'#ffffff',s:'#aab6e0',sh:[-10,-14],w:4});
 // antennae
 [-1,1].forEach(q=>{const A=[];for(let i=0;i<=10;i++){const t=i/10;A.push([q*(30+t*150+Math.sin(t*3)*24),-130-t*130+t*t*70+fl*12*t])}line(A,6);for(let i=2;i<=10;i++){const p=A[i],l=34*Math.sin(Math.PI*i/11)+8;line([p,[p[0]+q*6,p[1]-l]],3);line([p,[p[0]+q*16,p[1]+l*.8]],3)}});
 shape(fz(0,-88,82,66,18,.09),{f:'#f3f6fd',s:'#a5b1dc',sh:[-9,-10],w:4});
 [-1,1].forEach(q=>{shape(el(q*42,-92,31,35,q*.25),{f:ey>.1?'#ffd23e':'#39406b',s:ey>.1?'#f08a1d':'#272c52',sh:[-5,-7],w:4});
  if(ey>.1){shape(el(q*40,-90,9,20),{f:'#4a2208',w:0});shape(el(q*42-10,-106,8,9),{f:'#fff',w:0});line([[q*12,-112],[q*40,-134],[q*78,-126]],8)}});
 shape([[-9,-54],[9,-54],[0,-42]],{f:INK,w:2});
 if(ey>.1)[-1,1].forEach(q=>{glow(q*42,-92,190*ey,'#ffb52e',.75*ey)});}
