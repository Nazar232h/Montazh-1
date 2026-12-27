// ---------- the film: 9 shots, 30 s ----------
const SH=[[0,3],[3,2],[5,3],[8,4],[12,4],[16,5],[21,4],[25,3],[28,2]];
let F=0;const s2=()=>Math.floor(F/2);
function shake(a){C.translate((hash(F*3.1)-.5)*a,(hash(F*5.3)-.5)*a)}
function cam(cx,cy,z,r=0){C.translate(W/2,H/2);C.rotate(r);C.scale(z,z);C.translate(-cx,-cy)}
function deskScene(mid,over){C.drawImage(DESK(),-100,-100);mid()}
function deskLight(){C.save();C.globalCompositeOperation='multiply';C.drawImage(DESKLIGHT(),-0,-0,W,H);C.restore();glow(200,-20,820,'#ff9a3c',.28)}
function shot1(t,r){ // hand + larva
 const z=lerp(1,1.42,eio(seg(r,.5,2.7)));cam(lerp(720,960,eio(seg(r,.5,2.7))),lerp(540,520,eio(seg(r,.5,2.7))),z,-.02);
 const mv=t<.9?Math.sin(t*7)*14:0,my=t<.9?Math.cos(t*5)*8-8:0,tw=seg(t,2.35,2.42)*(.6+.4*Math.sin(t*40));
 deskScene(()=>{
  const P1=[[640,560],[770,470],[880,372],[975,356],[1016,398],[1022,470],[1034,560]];
  const d=lerp(-60,508,Math.min(1,t/2.25)+ (t<2.25?.012*Math.sin(t*9):0));
  C.save();C.translate(mv,my);mouseTop();C.restore();hand(mv,my,{tw:t>2.35?tw*.5:0,curl:t>.95&&t<1.1?.5:0});
  const L=crawl(P1,d,t<2.25?t:2.25,31,6,11);C.save();C.globalAlpha=.3;C.fillStyle='#120c38';L.forEach(p=>{C.beginPath();C.arc(p[0]+7,p[1]+10,20,0,TAU);C.fill()});C.restore();
  larva(L,20,{blink:t>2.5&&t<2.62});kbTop()});
 if(t>2.35){line([[1062,560],[1086,540],[1108,532]],5,'#fff');line([[985,565],[965,545],[945,540]],5,'#fff')}
 C.setTransform(1,0,0,1,0,0);deskLight();}
function bigEye(x,y,q,op,ir,refl,quiver=0){at(x,y,1,0,()=>{C.scale(q,1);const h=150*op,w=205*Math.min(1.12,.94+op*.09);
 const e=[[-w,h*.05,1],[-w*.72,-h*.62],[-w*.1,-h*.98],[w*.55,-h*.72],[w,-h*.05],[w*.78,h*.6],[w*.1,h*.93],[-w*.62,h*.62]];
 shape(e,{f:'#ffffff',w:5,inn:()=>{C.fillStyle='#b9c4ea';C.beginPath();C.ellipse(0,-h*1.12,w*1.2,h*.55,0,0,TAU);C.fill();
  const jx=quiver*(hash(s2()*3+x)-.5)*12,jy=quiver*(hash(s2()*7+x)-.5)*10,R=132*ir;
  C.save();C.translate(jx,jy+4);shape(el(0,0,R*.86,R,0,16),{f:'#8a4f2c',w:8});C.save();C.beginPath();C.ellipse(0,0,R*.84,R*.97,0,0,TAU);C.clip();
  C.fillStyle='#4a2519';C.fillRect(-200,-200,400,200-R*.12);C.fillStyle='#e09a50';C.beginPath();C.ellipse(0,R*.62,R*.6,R*.4,0,0,TAU);C.fill();
  for(let i=0;i<26;i++){const a=i/26*TAU;line([[Math.cos(a)*R*.5,Math.sin(a)*R*.55],[Math.cos(a)*R*.8,Math.sin(a)*R*.92]],2.4,'#3a1b14')}C.restore();
  shape(el(0,0,R*.46,R*.55,0,14),{f:'#0c0a18',w:0});
  C.scale(q,1);if(refl)refl(R);shape(el(-R*.38,-R*.46,R*.24,R*.28,.3),{f:'#fff',w:0});shape(el(R*.4,R*.42,R*.1,R*.12),{f:'#fff',w:0});
  C.save();C.globalAlpha=.6;shape(el(-R*.55,R*.25,R*.1,R*.2,-.3),{f:'#ffb45c',w:0});C.restore();C.restore()}});
 line([[-w-6,h*.08],[-w*.72,-h*.66],[-w*.1,-h*1.02],[w*.55,-h*.76],[w+14,-h*.02]],26);line([[-w*.08,-h*1.0],[w*.55,-h*.75],[w+16,-h*.02]],20);
 [[w*.8,-h*.45,w*1.08,-h*.62],[w*.97,-h*.14,w*1.24,-h*.24]].forEach(l=>line([[l[0]-14,l[1]],[(l[0]+l[2])/2,(l[1]+l[3])/2],[l[2],l[3]]],15));
 line([[-w*.7,-h*.92-14],[0,-h*1.2-14],[w*.75,-h*.95-14]],5);line([[-w*.45,h*.92+8],[w*.1,h*1.0+12],[w*.6,h*.85+8]],4)})}
function eyesShot(t,r,horror){
 const pop=horror?back(seg(t,.42,.62)):back(seg(t,.75,.95)),bl=horror?0:(t>.3&&t<.48);
 const op=bl?.12:lerp(horror?.95:.72,horror?1.72:1.62,pop),ir=lerp(horror?.95:.9,horror?.42:.62,pop),on=pop>.05;
 const z=lerp(1.02,on?1.13:1.05,pop)+r*.012;if(on)shake(horror?10:9*(1-seg(t,.9,1.4)));cam(720,540,z);
 C.fillStyle=horror&&on?'#c4c8ee':SK;C.fillRect(-200,-200,W+400,H+400);
 C.fillStyle=horror&&on?'#8790cf':SKs;C.beginPath();C.moveTo(1640,-200);C.lineTo(1180,-200);C.quadraticCurveTo(1430,560,1160,1300);C.lineTo(1640,1300);C.fill();
 if(horror&&on){for(let i=0;i<22;i++){const x=80+i*62;line([[x,170],[x+2,300],[x-2,rr(i,380,560)]],4,'#3c4290')}}
 else{C.globalAlpha=.6;shape(el(210,840,150,62),{f:'#ff9d92',w:0});shape(el(1230,840,150,62),{f:'#ff9d92',w:0});C.globalAlpha=1;for(let i=0;i<4;i++){line([[150+i*36,815],[128+i*36,868]],5,'#c8504e');line([[1176+i*36,815],[1154+i*36,868]],5,'#c8504e')}}
 const one=R=>{at(R*.1,-R*.02,1,0,()=>larva(crawl([[-R*.3,R*.12],[R*.3,R*.06]],R*.55,t,R*.11,6,R*.05),R*.09,{face:0,faceUp:1}))};
 const five=R=>{for(let i=0;i<5;i++){const x=(i-2)*R*.2,y=(i%2)*R*.2-R*.08;larva([[x-R*.04,y+R*.2],[x,y+R*.1],[x,y]],R*.08,{face:0,faceUp:1})}};
 bigEye(395,600,-1,op,ir,horror?five:one,on?(horror?1.4:.8):0);bigEye(1045,600,1,op,ir,horror?five:one,on?(horror?1.4:.8):0);
 line([[712,850],[724,862],[738,858]],6);
 if(horror&&on){line([[640,1010],[680,985],[720,1010],[760,985],[800,1010]],9)}
 // fringe
 const hy=on?-28:0;const p=[[-150,-200,1],[-150,430,1],[-20,330],[40,460+hy,1],[120,250],[215,372+hy,1],[300,215],[400,335+hy,1],[500,200],[600,350+hy,1],[690,205],[770,352+hy,1],[860,200],[985,330+hy,1],[1070,210],[1190,372+hy,1],[1290,250],[1385,460+hy,1],[1470,330],[1590,430,1],[1590,-200,1]];
 C.save();C.globalAlpha=.8;C.translate(-6,46);C.fillStyle=horror&&on?'#8790cf':SKs;C.globalCompositeOperation='multiply';C.globalAlpha=.55;C.fill(P(smooth(p)));C.restore();
 [-1,1].forEach(q=>{const c=720+q*325;line([[c+q*150,on?235:290],[c+q*20,on?190:262],[c-q*130,horror&&on?160:on?225:290]],22)});
 shape(p,{f:HA,s:HAs,sh:[-12,-14],w:5,inn:()=>{for(let i=0;i<20;i++)line([[60+i*70,-150],[50+i*72,60],[44+i*73,250]],4,'#3a406c');const q=[];for(let i=0;i<=30;i++)q.push([-60+i*52,70+(i%2?0:28),1]);for(let i=30;i>=0;i--)q.push([-60+i*52,112+(i%2?-8:34),1]);shape(q,{f:'#5a6fc4',w:0})}});
 if(on)shape([[1335,470],[1372,560],[1335,612],[1298,560]].map(a=>[a[0],a[1]+(t%1)*60]),{f:'#c9ecff',s:'#86b8ec',w:5});
 C.setTransform(1,0,0,1,0,0);if(on)focus(720,600,800,70,horror?'#141a4a':'#ffffff',s2()*13,.9,30);
 if(horror)fill('#2a2f8a',on?.18:.05);else glow(0,540,1100,'#ff9a3c',.3)}
function bust(o){ // front view at the desk; origin chest
 // far arm (screen right) = flinging arm drawn by caller via o.arm
 shape([[-190,330,1],[-176,150],[-160,40],[-70,-10],[70,-10],[160,40],[176,150],[190,330,1]],{f:PJ,s:PJs,sh:[-26,-8],inn:()=>{line([[-120,120],[-108,220],[-120,320]],3);line([[120,120],[106,220],[118,320]],3)}});
 at(0,165,1.5,0,()=>bear());shape([[-66,-14,1],[0,46],[66,-14,1],[34,-50],[-34,-50]],{f:SK,s:SKs,w:3});line([[-88,-12],[-42,52],[0,40]],4);line([[88,-12],[44,52],[0,40]],4)}
function shot3(t,r){const flg=seg(t,1.55,1.72),wh=ei(seg(r,1.72,2.05));
 if(r>2.0){ // whip pan streak world following the larva
  const k=seg(r,2,3);const x=lerp(3000,5200,eo(k));C.fillStyle='#232e6c';C.fillRect(0,0,W,H);
  streaks(0,90,['#33439a','#141a48','#5a6fc4','#ff9d45','#0b1034'],F*19,1,60);streaks(0,40,['#ffffff'],F*23,.8,7);
  const lx=lerp(250,820,eo(k)),ly=520+Math.sin(k*3)*-60;at(lx,ly,1,t*16,()=>larva([[-105,14],[-66,0],[-28,-6],[12,-2],[52,2],[94,0]],46,{dizzy:1,face:1.57}));
  for(let i=0;i<5;i++)line([[lx-170-i*20,ly-60+i*30],[lx-420,ly-62+i*31],[lx-760-i*30,ly-60+i*30]],7,'#fff');return}
 C.save();const px=wh*1900;const pop=back(seg(t,.35,.55)),puff=pop*(1-seg(t,1.58,1.66));
 const z=1.12+.05*seg(r,0,1.5);C.save();cam(720,585,z*1.12);C.save();C.translate(-px,0);pan(1330,520,1.0,true);C.restore();
 C.translate(-px*1.15,0);const sh=t>.55&&t<1.5?(hash(s2()*9)-.5)*7:0,an=seg(t,1.15,1.5);
 const lean=lerp(0,-.13,eo(an))+flg*.3;
 C.save();C.translate(690+sh,740);C.rotate(lean);
 bust();const turn=lerp(.25,-.35,an)+flg*1.1;
 // resting arm
 limb([-138,64],[-205,215],[-110,330],[54,52,46],sleeve);
 at(6,-165,1.72,lean*.4+(t>.55?Math.sin(t*50)*.008:0),()=>head({turn:t<1.15?.4:clamp(turn,-.5,.7),puff,brow:t>.35?1:-1,mouth:t<.35?'flat':t<1.56?'pout':'shout',eye:t<.35?{open:1.25,iris:.7,lx:.9,ly:.4}:{open:.82,iris:.95,lx:t<1.5?.8:1,ly:.1},wind:flg*-46,lift:flg*20}));
 // flinging arm
 const A0=[250,150],A1=[-10,175],A2=[470,-190];const hx=an<1||flg==0?[lerp(A0[0],A1[0],eo(an)),lerp(A0[1],A1[1],eo(an))]:[lerp(A1[0],A2[0],eo(flg)),lerp(A1[1],A2[1],eo(flg))];
 const S=[140,60];if(flg>0&&flg<1||t>1.55&&t<1.8)swoosh(140,60,250,430,2.9+.4,TAU-.55,['#f8f4ec','#ffe0c6'],s2());
 const k1=ik(...S,...hx,200,190,-1),k0=[lerp(170,205,an),lerp(262,235,an)],kk=flg>0?[lerp(k0[0],k1[0],eo(flg)),lerp(k0[1],k1[1],eo(flg))]:k0;limb(S,kk,hx,[54,50,42],sleeve);
 const ha=Math.atan2(hx[1]-kk[1],hx[0]-kk[0]);at(hx[0],hx[1],1,ha,()=>{union([el(24,0,42,38),tube([[40,-18],[80,-26],[112,-22]],[15,14,12]),tube([[30,-30],[36,-58],[52,-70]],[15,14,12])],{f:SK,s:SKs,sh:[-6,-6]});line([[50,4],[64,8]],3);line([[46,18],[58,22]],3);line([[44,-2],[70,-6]],3)});
 if(t<1.6){const c=[hx[0]+Math.cos(ha)*98+Math.sin(ha)*52,hx[1]+Math.sin(ha)*98-Math.cos(ha)*52];const w=Math.sin(t*10)*4;larva([[-54,8],[-34,0],[-14,-6-w],[8,-6-w],[28,-2],[50,-6]].map(p=>[c[0]+p[0],c[1]+p[1]]),20,{face:0,faceUp:1,blink:t>.8&&t<.9})}
 C.restore();
 if(puff>.5&&t<1.5){const k=(s2()%3)*8;[-1,1].forEach(q=>{[0,1,2].forEach(i=>line([[690+q*(225+k),560+i*34-30],[690+q*(275+k*1.4),550+i*46-46]],7,'#fff'))})}
 // desk edge
 C.fillStyle='#8a5638';shape(box(-400,1010,4000,300),{f:'#c98a4c',s:'#8b5638',sh:[0,20],w:5});C.restore();
 if(t>1.5)streaks(0,Math.floor(20+60*wh),['#fff','#0b1034','#ff9d45'],F*17,.3+.7*wh,18);
 C.restore();glow(-60,460,1000,'#ff9a3c',.32)}
function shot4(t,r){const cx=720,cy=530,co=seg(t,1.3,1.75),bu=seg(r,3.1,3.45);
 C.fillStyle='#141b4e';C.fillRect(0,0,W,H);const sl=1-seg(r,.5,1.2);
 C.save();C.globalAlpha=1-sl;pan(1300,430,.9+.04*r,true);fill('#0c1140',.5);C.restore();
 if(sl>0)streaks(-.12,70,['#33439a','#0b1034','#5a6fc4','#ff9d45'],F*19,sl,40);
 if(r>2.6)shake(8+30*seg(r,2.6,3.1));
 glow(cx,cy,lerp(200,760,seg(r,.7,2.4))*(1+.05*Math.sin(r*18)),'#ffb52e',seg(r,.6,1.4)*.9);
 if(t>.8)focus(cx,cy,560,40,'#ffd978',s2()*7,.3*seg(t,.8,1.5),14);
 const y=cy+Math.sin(t*5)*12;
 if(co<1){const sp=t*(14-4*t),n=t<.7?3:1;for(let k=n-1;k>=0;k--){C.save();C.globalAlpha=k?.28:1;at(cx,y,lerp(1.25,1.0,seg(t,0,1.2)),sp-k*.45,()=>{const c=seg(t,.7,1.4);larva([0,1,2,3,4,5].map(i=>{const a=lerp(0,4.2,c)*(i/5-.5),x=(i-2.5)*lerp(48,30,c);return [x,lerp(0,-Math.cos(a)*40+20,c)]}),50,{dizzy:t<.7,blink:t>=.7,gold:t>1.1,face:1.57})});C.restore()}
  if(t<.8)for(let i=0;i<3;i++){const a=t*14+i*2.1;const p=[];for(let j=0;j<9;j++)p.push([cx+Math.cos(a+j*.13)*(210+i*22),y+Math.sin(a+j*.13)*(210+i*22)]);inkline(p,false,9,'#fff')}}
 // golden threads
 if(t>.65&&t<2.0){const k=seg(t,.65,1.6);for(let i=0;i<9;i++){const p=[];for(let j=0;j<=26;j++){const u=j/26,a=u*5+t*9+i*.7,R=lerp(620,118,k)*(1-.25*u);p.push([cx+Math.cos(a)*R,y+(i-4)*36*lerp(1.6,1,k)+Math.sin(a)*R*.32])}inkline(p,false,9,'#e08a1c');inkline(p,false,5,'#ffe38a')}}
 if(co>0&&bu<.5){const pu=1+.03*Math.sin(t*20)+.1*seg(t,2.6,3.1),q=back(co);
  at(cx+(t>2.2?(hash(s2())-.5)*14*seg(t,2.2,3):0),y,q*pu,Math.sin(t*(t>2.2?26:4))*.05,()=>{
   shape([[0,-255],[78,-205],[128,-90],[134,40],[98,165],[34,238],[0,262,1],[-34,238],[-98,165],[-134,40],[-128,-90],[-78,-205]],{f:'#ffd23e',s:'#ef8f1e',sh:[-22,-16],w:5,inn:()=>{for(let i=0;i<9;i++){const yy=-230+i*56;line([[-150,yy+34],[-20,yy+8],[150,yy-34]],4,'#b85f10');line([[-150,yy-6],[10,yy+20],[150,yy+44]],3,'#fff2b0')}C.globalAlpha=.8;shape(el(-52,-90,20,62,.2),{f:'#fffbe0',w:0});C.globalAlpha=1}});
   if(t>2.3){const n=Math.ceil(seg(t,2.3,3)*5);const cr=[[[0,-250],[-30,-160],[20,-110],[-14,-30]],[[-14,-30],[40,30],[4,100]],[[4,100],[-50,150],[-20,230]],[[-14,-30],[-80,0],[-130,20]],[[40,30],[90,0],[130,30]]];
    C.save();C.globalCompositeOperation='screen';for(let i=0;i<n;i++){const c=cr[i][1],a=i*1.4+.4;C.fillStyle='rgba(255,240,170,.55)';C.beginPath();C.moveTo(c[0],c[1]);C.lineTo(c[0]+Math.cos(a)*1200,c[1]+Math.sin(a)*1200);C.lineTo(c[0]+Math.cos(a+.2)*1200,c[1]+Math.sin(a+.2)*1200);C.fill()}C.restore();
    cr.slice(0,n).forEach(l=>{const p=l.map(a=>[...a,1]);inkline(p,false,18,'#fff');inkline(p,false,9,'#fffbd0')})}})}
 for(let i=0;i<34;i++){const a=i*2.4+t*(1+hash(i)),R=lerp(150,620,hash(i*3+Math.floor(t*1.3+hash(i))))*(1-.3*((t*1.3+hash(i))%1)),k=Math.sin(Math.PI*((t*1.3+hash(i))%1));if(t>.7)star(cx+Math.cos(a)*R,y+Math.sin(a)*R*.8,26*k*rr(i,.4,1.2),t*2,'#fff0a8')}
 if(bu>0){const e=eo(bu);star(cx,cy,1500*e,.2,'#ffb52e',11,.42,6);star(cx,cy,1200*e,.45,'#ffe98a',13,.45);star(cx,cy,950*e,.1,'#ffffff',12,.55);
  for(let i=0;i<16;i++){const a=i*.4,R=e*820*rr(i,.6,1.3);at(cx+Math.cos(a)*R,cy+Math.sin(a)*R,rr(i,.6,1.4),i+t*9,()=>shape([[-40,-20,1],[30,-34,1],[46,20,1],[-20,36,1]],{f:'#ffd23e',s:'#ef8f1e'}))}
  fill('#fffdf0',seg(r,3.3,3.6))}}
function shot5(t,r){const sp=t<.9?.08*Math.sin(t*3)+.1:back(seg(t,.9,1.45)),fl=t>1.5?Math.sin((t-1.5)*4.6)*.7:0,ey=seg(t,1.7,1.95)*(1+.12*Math.sin(t*20));
 const imp=t>.95&&t<1.9?1-seg(t,.95,1.9):0;C.save();shake(26*imp+(t>1.7?4:0));cam(720,540,lerp(1.12,1,eo(seg(r,.8,1.8)))+.02*r);
 pan(1250,450,1.18,false);fill('#0a0f3a',.42);glow(780,430,900,'#8fa8ff',.4+.2*ey);if(t>.9)focus(780,440,560,60,'#dfe8ff',s2()*11,.35*imp+.12,20);
 at(790,lerp(560,450,eo(seg(t,.2,1.5)))+Math.sin(t*3)*12,lerp(.8,1.16,eo(seg(t,.85,1.5))),0,()=>moth({sp,fl,ey}));
 if(imp>.3){[-1,1].forEach(q=>{for(let i=0;i<4;i++){const p=[];for(let j=0;j<10;j++){const a=-1.3+j*.13;p.push([790+q*Math.cos(a)*(650+i*34),470+Math.sin(a)*(520+i*30)])}inkline(p,false,10,'#ffffff')}})}
 // silver dust
 for(let i=0;i<60;i++){const u=(t*.35+hash(i))%1;star(rr(i,-20,1460)+Math.sin(t*2+i)*30,rr(i*3,-50,900)+u*260,rr(i*5,5,17)*Math.sin(Math.PI*u),t+i,i%4?'#e8eeff':'#ffd873')}
 if(ey>0){[-1,1].forEach(q=>{const x=790+q*49,y=343;star(x,y,190*(1-seg(t,1.95,2.5))*seg(t,1.7,1.9),0,'#fff3b0',4,.08)})}
 C.restore();
 // child from behind, foreground
 const w=imp*70+(t>1.5?Math.sin(t*9)*12+18:0),fx=300-seg(t,.95,1.1)*26*imp,fy=870+seg(t,.95,1.1)*14;
 C.save();shake(8*imp);at(fx,fy,2.35+.05*r,-.05+ -.03*imp,()=>{
  shape([[-190,260,1],[-170,130],[-100,72],[-30,54],[30,54],[100,72],[170,130],[190,260,1]],{f:'#dfe2f2',s:'#7f8cc4',sh:[14,8],inn:()=>{line([[-80,110],[-70,160],[-84,230]],2.6);line([[70,110],[76,160],[66,230]],2.6)}});
  shape([[-46,64],[0,50],[46,64],[40,82],[0,76],[-40,82]],{f:PJ,s:PJs,sh:[6,3]});
  shape(el(-98,10,13,20),{f:SK,s:SKs,sh:[4,-2]});shape(el(98,10,13,20),{f:SK,s:SKs,sh:[4,-2]});
  shape([[0,-126],[70,-106],[108,-44],[112-w*.2,20],[106-w*.6,66,1],[84-w*.5,54],[72-w*.8,82,1],[50-w*.4,62],[36-w*.6,88,1],[14-w*.3,66],[0-w*.6,90,1],[-18-w*.4,66],[-38-w*.7,88,1],[-54-w*.5,62],[-74-w*.9,82,1],[-86-w*.6,54],[-108-w,66,1],[-112-w*.2,20],[-108,-44],[-70,-106]],{f:HA,s:HAs,sh:[8,8],w:5,inn:()=>{for(let i=-4;i<=4;i++)line([[i*7,-120],[i*21,-40],[i*24-w*.4,70]],2,'#3a406c');const p=[];for(let i=0;i<=16;i++){const x=-92+i*11.5;p.push([x,-44-30*Math.cos(x/70)+(i%2?0:9),1])}for(let i=16;i>=0;i--){const x=-92+i*11.5;p.push([x,-32-30*Math.cos(x/70)+(i%2?-2:14),1])}shape(p,{f:'#6f86e0',w:0})}});
  line([[104,-60],[113,-10],[108-w*.3,30]],7,'#cdd9ff')});C.restore();
 fill('#fffdf0',1-seg(r,0,.45));glow(-80,900,700,'#ff9a3c',.3)}
// key-pose interpolation with snap: K=[t,{..numbers}]
function pose(K,t){let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],u=b[2]?b[2](seg(t,a[0],b[0])):seg(t,a[0],b[0]),o={};for(const k in a[1])o[k]=lerp(a[1][k],b[1][k],u);return o}
const HITS=[.75,1.45,2.15,2.75,3.3,4.25];
function crescent(x,y,s,rot,a=1){C.save();C.globalAlpha=a;glow(x,y,170*s,'#ffb52e',.8);at(x,y,s,rot,()=>{shape([[-20,-120,1],[40,-70],[62,0],[40,70],[-20,120,1],[10,60],[20,0],[10,-60]],{f:'#ffdf5e',s:'#f59a22',sh:[-8,-4],w:4});shape([[2,-88,1],[36,-40],[44,0],[36,40],[2,88,1],[26,36],[30,0],[26,-36]],{f:'#fffbe0',w:0})});C.restore()}
function shot6(t,r){let near=0,hit=-1;HITS.forEach((h,i)=>{if(t>=h&&t<h+.22){near=1-(t-h)/.22;hit=i}});
 C.save();shake(18*near);cam(720,540,1+.05*near+.015*r,(hit%2?1:-1)*.012*near);
 pan(1420-r*22,640,.98,false);fill('#0a0f3a',.3);
 streaks(.03,16,['#ffffff','#7f95e8'],s2()*17,.22,7);
 const mx=1150+Math.sin(t*2.2)*20,my=430+Math.sin(t*3.4)*26;glow(mx,my,620,'#9fb4ff',.35);
 at(mx,my,.8,-.08,()=>{C.scale(.8,1);moth({sp:.95,fl:Math.sin(t*9),ey:1})});
 // child poses. a=keyboard angle, hx/hy=hands, x,y pelvis, l=lean
 const up={a:-2.3,hx:-112,hy:-168,x:0,y:0,l:-.16,f1:-80,f2:70},dn={a:.35,hx:92,hy:-70,x:46,y:22,l:.24,f1:-120,f2:112},bk={a:2.6,hx:-70,hy:-40,x:-10,y:14,l:-.06,f1:-100,f2:84},hi={a:-.75,hx:86,hy:-140,x:30,y:-4,l:-.1,f1:-90,f2:96};
 const K=[[0,up],[.62,up],[.76,dn,ei],[1.05,dn],[1.3,bk,eo],[1.36,bk],[1.48,hi,ei],[1.75,hi],[2.0,up,eo],[2.04,up],[2.17,dn,ei],[2.4,dn],[2.6,bk,eo],[2.64,bk],[2.77,hi,ei],[3.0,up,eo],[3.18,up],[3.32,dn,ei],[3.55,dn],[3.95,{...bk,a:3.0,l:-.25,y:34},eo],[4.12,{...bk,a:3.0,l:-.25,y:34}],[4.27,{...hi,a:-1.0-0,l:.05,y:-46,x:70},ei],[4.6,{...hi,a:-1.15,l:.0,y:-30,x:70},eo],[5.1,{...hi,a:-1.1,l:0,y:0,x:60}]];
 const p=pose(K,t),q=pose(K,Math.max(0,t-.13)),bx=350,by=880-190*1.3;
 // crescents flying in
 const tgt=i=>[bx+470,by-110+[50,-90,30,-80,60,-170][i]];
 HITS.forEach((h,i)=>{const T0=h-.62,g=tgt(i);if(t>=T0&&t<h){const u=seg(t,T0,h);const x=lerp(mx-60,g[0],u),y=lerp(my-30,g[1],u)-Math.sin(u*Math.PI)*70*(i%2?1:-1);if(u>.1)for(let k=3;k>0;k--)crescent(x+k*46,y-k*6*(i%2?1:-1),.5+u*.5,Math.PI+t*0,.13*(4-k));crescent(x,y,(i==5?1.5:1)*(.55+u*.5),Math.PI+Math.sin(u*6)*.3)}
  else if(t>=h&&t<h+.55){const u=(t-h)/.55,a=[-1.0,-2.1,-.6,-1.7,-1.2,-.7][i];crescent(g[0]+Math.cos(a)*1100*u,g[1]+Math.sin(a)*1100*u,.95,a+u*14)}});
 const spd=Math.abs(p.a-q.a);
 C.save();C.translate(bx+p.x*1.3,by+p.y*1.3);C.scale(1.3,1.3);C.save();C.globalAlpha=.4;C.fillStyle='#050830';C.beginPath();C.ellipse(0,196-p.y,190,22,0,0,TAU);C.fill();C.restore();
 const hot=hit>=0&&near>.4;
 const kb=()=>{if(spd>.55)swoosh(p.hx,p.hy,120,400,q.a,p.a,['#dfe6fb','#8fa3ee','#5a68a8'],s2());
  const tail=[p.hx-Math.cos(p.a)*30,p.hy-Math.sin(p.a)*30],w=Math.sin(t*12)*24;const cab=[tail,[tail[0]-60,tail[1]+40+w],[tail[0]-130,tail[1]+20-w],[tail[0]-200,tail[1]+70+w]];line(cab,11);line(cab,6,'#5a68a8');
  at(p.hx,p.hy,1,p.a,()=>{C.translate(-46,0);keyboard(spd>.55?430:380,112,t>2.7?5:0);if(hot)glow(320,0,240,'#ffd23e',.8)})};
 const jump=p.y<-10?p.y:0;
 child({lean:p.l,feet:[[p.f1-p.x*.6,186-p.y+(jump?jump*.8:0),0],[p.f2-p.x*.5,190-p.y+(jump?jump*.9:0),0]],hands:[[p.hx,p.hy],[p.hx+Math.cos(p.a)*-34,p.hy+Math.sin(p.a)*-34]],hrot:p.a,item:kb,bN:p.hy<-120?-1:1,bF:-1,
  head:{turn:.75,brow:1,mouth:hit>=0||spd>.4?'shout':'grit',eye:{open:.88,iris:.9,lx:.8,ly:-.2},wind:-20-Math.sin(t*10)*10-spd*16,lift:14+spd*8}});C.restore();
 if(hit>=0){const g=tgt(hit),e=1-near,big=hit==5?1.6:1;star(g[0],g[1],260*big*(1-e*.4),hit,'#ff9d2e',9,.4,5);star(g[0],g[1],190*big*(1-e*.5),hit+.3,'#fff2a0',8,.4);star(g[0],g[1],110*big*(1-e),hit,'#fff',8,.5);
  for(let i=0;i<20;i++){const a=rr(i+hit*40,0,TAU),R=rr(i*3+hit,140,430)*eo(clamp(e*1.2+.15))*big,x=g[0]+Math.cos(a)*R,y=g[1]+Math.sin(a)*R+e*e*90;line([[x,y],[x-Math.cos(a)*30,y-Math.sin(a)*30],[x-Math.cos(a)*(70*near+8),y-Math.sin(a)*(70*near+8)]],9,i%2?'#fff3b0':'#ffb52e')}
  if(near>.75)focus(g[0],g[1],330,60,'#fff',F*7,.75,22)}
 // popped keycaps
 [2.15,3.3,4.25].forEach((h,j)=>{if(t>h&&t<h+1)for(let i=0;i<5;i++){const u=t-h,g=tgt(2);at(g[0]+rr(i+j*9,-420,260)*u,g[1]-rr(i*3+j,200,560)*u+900*u*u,1,u*rr(i,-14,14),()=>shape(rbox(-15,-14,30,28,6),{f:'#fff',s:'#9aa6d4',sh:[-4,-6],w:3}))}});
 C.restore();glow(-60,480,900,'#ff9a3c',.35)}
function pillow(w,h,sq=0){shape([[-w,-h,1],[-w*.4,-h*.86-sq],[w*.4,-h*.86-sq],[w,-h,1],[w*.9,0],[w,h,1],[w*.4,h*.88+sq],[-w*.4,h*.88+sq],[-w,h,1],[-w*.9,0]],{f:'#fbfaff',s:'#a7b4e6',sh:[-24,-26],w:5,inn:()=>{for(let i=0;i<5;i++)for(let j=0;j<4;j++)star(-w*.8+i*w*.4+(j%2)*40,-h*.7+j*h*.48,24,.3,'#8ea2ee',5,.45);line([[-w*.8,-h*.82],[-w*.5,-h*.5],[-w*.3,-h*.44]],3);line([[w*.8,h*.8],[w*.5,h*.5],[w*.36,h*.4]],3)}})}
function shot7(t,r){const I=1.25;
 if(t<I){const u=seg(t,.55,I),j=eio(seg(t,.35,I));C.save();const sw=eio(seg(t,.78,1.15));cam(720,540,.93+.07*u,.0);pan(1400+u*60,600-j*60,1.02,false);fill('#0a0f3a',.3);
  streaks(-.35,40,['#fff','#7f95e8','#0b1034'],F*13,.2+.6*u,14);
  at(1080,460,.95,.05,()=>moth({sp:.9-.2*u,fl:t>.6?-.6:Math.sin(t*9),ey:1}));
  const x=lerp(400,600,j),y=lerp(650,440,Math.sin(j*Math.PI*.62)/.93),a=lerp(lerp(-1.75,-2.35,eo(seg(t,0,.8))),-.12,sw);
  C.translate(x,y);C.scale(1.12,1.12);const ha=lerp(-2.55,-.12,sw),hx=Math.cos(ha)*128,hy=-150+Math.sin(ha)*(sw>0?120:120);
  if(sw>.05)swoosh(hx,hy,150,470,Math.max(-2.4,a-1.9),a,['#ffffff','#c5d0f6','#8ea2ee'],s2());
  child({lean:lerp(-.2,.35,sw),feet:j<.05?[[-80,186],[76,190]]:[[-96,120+30*sw,.7],[80,96-40*sw,-.3]],hands:[[hx,hy],[hx+26,hy-20]],bN:-1,bF:-1,itemBehind:sw<.3,
   item:()=>{at(hx,hy,1,a,()=>{C.translate(225,0);pillow(235,180,Math.sin(t*12)*10)})},
   head:{turn:.7,brow:1,mouth:t>.4?'shout':'grit',puff:t<.4?.7:0,eye:{open:.95,iris:.9,lx:.8,ly:-.3},wind:-34,lift:26}});C.restore();glow(-60,480,900,'#ff9a3c',.3);return}
 if(t<I+.17){ // impact frames
  const k=s2()%2;C.fillStyle=k?'#fff':'#0b0b16';C.fillRect(0,0,W,H);shake(30);focus(900,470,300,90,k?'#0b0b16':'#fff',F*3,1,46);star(900,470,430,.2,k?'#0b0b16':'#fff',12,.5);star(900,470,300,.5,k?'#fff':'#ffcf4a',11,.5);return}
 const u=t-I-.17;C.save();shake(22*(1-seg(u,0,.6)));cam(720,540,1.06);pan(1400,620,1.05,true);fill('#0a0f3a',.25);
 if(u<.5){glow(900,470,700,'#ffffff',.8*(1-u*2));at(940+u*300,430-u*200,.8*(1-u*1.7),u*5,()=>moth({sp:.35,fl:.5,ey:0}));for(let i=0;i<8;i++){const a=i*.8;at(900+Math.cos(a)*u*1300,470+Math.sin(a)*u*1000,1.4,i+u*9,()=>shape([[-60,-30,1],[40,-44,1],[66,20,1],[0,30],[-40,50,1]],{f:'#fbfaff',s:'#a7b4e6'}))}}
 // tiny larva falls
 const fy=seg(u,.75,1.35),gy=850,ly=lerp(-60,gy,ei(fy)*.4+fy*fy*.6),ln=u>1.35,sq=ln?1-.45*Math.exp(-(u-1.35)*9)*Math.cos((u-1.35)*26):1.15;
 const N=250;const fe=(i,front)=>{const a=rr(i,0,TAU),R=rr(i*3,150,980)*eo(clamp(u*2.2)),sw=Math.sin(u*3+i)*50,f=60+rr(i*7,60,250);let x=900+Math.cos(a)*R*1.15+sw-120*clamp(u*2),y=470+Math.sin(a)*R*.85+f*u-60;const cl=seg(u,.9,1.5);const dx=x-720;x=720+Math.sign(dx)*lerp(Math.abs(dx),290+Math.abs(dx)*.75+(i%3==0?700:0),cl);feather(x,y,rr(i,0,6)+Math.sin(u*2.5+i)*.7,rr(i*9,.9,2.4)*(front?1.35:.85))};
 for(let i=0;i<N*.55;i++)fe(i,0);
 if(fy>0){if(!ln)for(let k=-2;k<=2;k++)line([[720+k*30,ly-90],[720+k*30,ly-190],[720+k*30,ly-300-Math.abs(k)*-30]],7,'#fff');
  C.save();C.globalAlpha=.35*fy;C.fillStyle='#050830';C.beginPath();C.ellipse(720,gy+44,120*fy,18,0,0,TAU);C.fill();C.restore();
  C.save();C.translate(720,gy+40);if(!ln)C.translate(0,ly-gy);C.scale(1/Math.sqrt(sq),sq);C.translate(0,-40);larva([[-96,10],[-62,6],[-28,6],[6,4],[40,-2],[74,-26]],38,{dizzy:ln&&u<2,face:Math.sin(u*9)*.15,faceUp:1});if(ln)feather(82,-84,-.2,.62);C.restore();
  if(ln){const v=u-1.35;for(let i=0;i<3;i++){const a=t*7+i*2.1;star(794+Math.cos(a)*86,gy-130+Math.sin(a)*24,20,t*3,'#ffd23e',5,.45,3)}if(v<.35)[-1,1].forEach(q=>[0,1,2].forEach(i=>line([[720+q*(130+v*200),gy+30-i*22],[720+q*(175+v*330),gy+20-i*38]],7,'#fff')))}}
 for(let i=Math.floor(N*.55);i<N;i++)fe(i,1);
 C.restore();fill('#fff',1-seg(u,0,.3));glow(-60,480,900,'#ff9a3c',.3)}
function shot8(t,r){const k=eio(seg(r,1.0,2.6));cam(lerp(760,610,k),lerp(540,560,k),lerp(1.02,1.12,k),.015);
 const e=eo(seg(t,.1,.7)),hx=lerp(260,0,e),hy=lerp(620,0,e),st=t>1.9;
 C.drawImage(DESK(),-100,-100);
 [[300,200,.4,1],[860,900,2,1.2],[560,700,-.5,.9],[1300,260,1.2,1],[90,650,.2,.8],[760,250,2.6,.9]].forEach(f=>feather(...f));
 mouseTop();
 // five larvae, each under the keyboard then out
 const ps=[[150,0],[290,.25],[425,.1],[560,.38],[680,.2]];ps.forEach((q,i)=>{const d=lerp(-10,175+(i%2)*34,eo(seg(t,1.0+q[1],2.45+q[1]*.5)));const L=crawl([[q[0],500],[q[0]+(i-2)*10,620],[q[0]+(i-2)*22,760],[q[0]+(i-2)*30,860]],d+20,t+i*.4,27,6,9);
  C.save();C.globalAlpha=.3;C.fillStyle='#120c38';L.forEach(p=>{C.beginPath();C.arc(p[0]+7,p[1]+10,20,0,TAU);C.fill()});C.restore();larva(L,21,{face:Math.sin(t*4+i)*.15,faceUp:1,blink:t>2.55&&t<2.68})});
 at(0,t>.95&&t<2.4?Math.sin(t*34)*2.5:0,1,0,()=>kbTop());feather(420,372,.3,.8);
 hand(hx+(st?(hash(s2())-.5)*7:0),hy,{curl:t>.75&&t<.9?.5:0,tw:st?.35:0});
 if(st)[-1,0,1].forEach(q=>line([[1062+q*70,330-Math.abs(q)*-20],[1062+q*92,272-Math.abs(q)*-20]],7,'#fff'));
 C.setTransform(1,0,0,1,0,0);deskLight()}
const GR=[0,1,2,3].map(k=>()=>layer('gr'+k,360,270,()=>{const d=C.createImageData(360,270);for(let i=0;i<360*270;i++){const v=hash(i*1.13+k*977)*255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=255}C.putImageData(d,0,0)}));
function renderFrame(f){F=f;CNT=0;const T=f/FPS;BOIL=Math.floor(f/3);C=document.getElementById('c').getContext('2d',{willReadFrequently:true});C.setTransform(1,0,0,1,0,0);C.globalAlpha=1;C.lineJoin=C.lineCap='round';C.fillStyle='#000';C.fillRect(0,0,W,H);
 if(T>=29.35)return;let i=8;while(SH[i][0]>T+1e-6)i--;const r=T-SH[i][0],t=Math.floor((f-SH[i][0]*FPS)/2)*2/FPS;
 C.save();[shot1,(a,b)=>eyesShot(a,b,false),shot3,shot4,shot5,shot6,shot7,shot8,(a,b)=>eyesShot(a,b,true)][i](t,r);C.restore();C.setTransform(1,0,0,1,0,0);C.globalAlpha=1;
 C.globalCompositeOperation='soft-light';C.globalAlpha=.1;C.drawImage(GR[s2()%4](),0,0,W,H);C.globalAlpha=1;C.globalCompositeOperation='source-over';
 const v=C.createRadialGradient(720,540,560,720,540,980);v.addColorStop(0,'rgba(6,8,36,0)');v.addColorStop(1,'rgba(6,8,36,.42)');C.fillStyle=v;C.fillRect(0,0,W,H)}
