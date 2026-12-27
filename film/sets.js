// ---------- backgrounds ----------
function wood(x,y,w,h,a,b){C.fillStyle=a;C.fillRect(x,y,w,h);C.fillStyle=b;for(let i=0;i<26;i++)C.fillRect(x+rr(i,0,w*.7),y+rr(i+50,0,h),rr(i+90,100,w*.5),2.5)}
// panorama 2700x1300 : desk+lamp | window | shelf+bed
const PAN=()=>layer('pan',2700,1300,()=>{
 C.fillStyle='#1b2455';C.fillRect(0,0,2700,1300);C.fillStyle='#202b62';for(let x=0;x<2700;x+=120)C.fillRect(x,0,60,960);
 for(let i=0;i<60;i++){const x=(i%15)*180+(Math.floor(i/15)%2)*90+40,y=Math.floor(i/15)*220+90;star(x,y,11,.4,'#34407f',5,.45)}
 C.fillStyle='#131a40';C.fillRect(0,930,2700,370);for(let i=0;i<9;i++)line([[0,975+i*i*7],[1350,975+i*i*7],[2700,975+i*i*7]],2.4,'#0b1030');
 shape([[0,925,1],[2700,925,1],[2700,962,1],[0,962,1]],{f:'#31407f',s:'#232d62',sh:[0,-12]});
 shape(el(1350,1130,760,110),{f:'#3d4a94',s:'#2a3470',sh:[-10,-14]});shape(el(1350,1126,640,80),{f:'#4a58a6',w:2.5});
 // window
 shape(box(930,150,640,560),{f:'#0d1440',w:4});C.save();C.beginPath();C.rect(930,150,640,560);C.clip();
 const g=C.createLinearGradient(0,150,0,710);g.addColorStop(0,'#0b1244');g.addColorStop(1,'#3b57a8');C.fillStyle=g;C.fillRect(930,150,640,560);
 for(let i=0;i<60;i++){C.fillStyle='#dfe8ff';C.globalAlpha=rr(i,.3,1);C.beginPath();C.arc(rr(i*3,930,1570),rr(i*5,150,600),rr(i*7,1,3.6),0,TAU);C.fill()}C.globalAlpha=1;
 glow(1390,300,260,'#9fb8ff',.7);shape(el(1390,300,72),{f:'#fff6d8',s:'#e4d3a4',sh:[-8,-8],w:2.5});shape(el(1370,285,12,9),{f:'#e9dcb2',w:0});shape(el(1408,322,16,11),{f:'#e9dcb2',w:0});
 for(let i=0;i<9;i++){const x=930+i*76,h=rr(i+4,60,170);C.fillStyle='#0a1035';C.fillRect(x,710-h,70,h);C.fillStyle='#ffc56b';for(let k=0;k<5;k++)if(hash(i*9+k)<.45)C.fillRect(x+12+(k%2)*28,720-h+Math.floor(k/2)*30,14,16)}C.restore();
 [[930,150,640,20],[930,690,640,24],[930,150,20,560],[1550,150,20,560],[1241,150,18,560],[930,415,640,16]].forEach(b=>shape(box(...b),{f:'#6d7fc9',s:'#4a5aa6',sh:[-3,-4],w:2.6}));
 shape(box(905,706,690,30),{f:'#7d8fd8',s:'#4a5aa6',sh:[0,-10]});
 [0,1].forEach(q=>{C.save();if(q){C.translate(2500,0);C.scale(-1,1)}shape([[840,110,1],[1010,110,1],[1015,300],[965,520],[1000,800,1],[950,812],[900,798],[845,812,1],[850,460]],{f:'#5560b8',s:'#363f8a',sh:[-26,0],inn:()=>[880,920,960].forEach(x=>line([[x,110],[x+6,400],[x-8,810]],2.4))});C.restore()});
 shape(box(800,92,900,20),{f:'#c78a4e',s:'#8a5832',sh:[0,-6]});
 // desk
 shape(box(60,640,640,40),{f:'#c98a4c',s:'#8b5638',sh:[0,-14]});[90,620].forEach(x=>shape(box(x,680,40,280),{f:'#a56a3e',s:'#6a4138',sh:[-14,0]}));shape(box(430,680,190,190),{f:'#b57746',s:'#7a4a38',sh:[-10,-10]});shape(el(525,730,11),{f:'#ffd27a'});shape(box(430,772,190,3),{f:INK});shape(el(525,820,11),{f:'#ffd27a'});
 shape(box(330,440,270,170,0),{f:'#2a3260',s:'#1a2048',sh:[-6,-6]});C.fillStyle='#8fc4ff';C.fillRect(344,454,242,142);C.fillStyle='#b8dcff';C.fillRect(344,454,242,22);shape(box(445,610,40,32),{f:'#2a3260'});
 // lamp
 shape(el(190,634,60,14),{f:'#ff9d45',s:'#c0602a',sh:[-5,-4]});line([[190,626],[160,520],[230,420]],14);line([[190,626],[160,520],[230,420]],7,'#ffb45c');shape([[180,350,1],[262,372,1],[300,470,1],[170,450,1]],{f:'#ffa94d',s:'#d9702c',sh:[-10,-6]});shape(el(235,462,44,11,.15),{f:'#fff3c0',w:2});
 // poster
 shape(box(620,190,170,230),{f:'#f3e6cc',s:'#b6a8b8',sh:[-6,-6]});at(705,310,1.1,0,()=>bear());
 // shelf + toys + bed
 shape(box(1840,390,620,26),{f:'#c98a4c',s:'#8b5638',sh:[0,-9]});['#ef7b5a','#ffd06a','#6fb7d8','#9e86d8','#ef7b5a','#79c29a','#ffd06a'].forEach((c,i)=>shape(box(1860+i*36,390-rr(i,110,160),32,rr(i,110,160)),{f:c,s:'#5a4f8a',sh:[-9,0],w:2.6}));
 at(2240,335,1.1,0,()=>bear());shape(el(2390,340,48),{f:'#5fa0d8',s:'#3a5fa8',w:3});shape([[2360,330],[2380,305],[2405,322],[2395,350],[2372,356]],{f:'#7ac78e',w:2});
 shape(rbox(2480,520,60,440,20),{f:'#c98a4c',s:'#7a4a38',sh:[-14,-6]});shape([[1780,740],[1900,700],[2300,700],[2480,720,1],[2480,900,1],[1770,900,1]],{f:'#6f86e0',s:'#3f4fa6',sh:[-14,-30],inn:()=>{for(let i=0;i<14;i++)star(1810+i*50,750+(i%3)*50,15,.3,'#ffd773',5,.45)}});
 shape([[2290,650],[2380,625],[2470,650],[2474,712],[2380,728],[2288,712]],{f:PJ,s:PJs});shape(box(1760,896,730,34),{f:'#b57746',s:'#6a4138',sh:[0,-12]});
 glow(235,470,900,'#ff9a3c',.62);glow(235,470,330,'#ffc46a',.5);
 C.save();C.globalCompositeOperation='multiply';const v=C.createLinearGradient(300,0,2700,0);v.addColorStop(0,'#ffffff');v.addColorStop(1,'#8088c8');C.fillStyle=v;C.fillRect(0,0,2700,1300);C.restore();
});
const PANB=()=>layer('panb',2700,1300,()=>{C.filter='blur(9px)';C.drawImage(PAN(),0,0);C.filter='none'});
function pan(cx,cy,z,blur){C.drawImage(blur?PANB():PAN(),W/2-cx*z,H/2-cy*z,2700*z,1300*z)}
// desk seen from above
const KBX=70,KBY=330;
const DESK=()=>layer('desk',W+200,H+200,()=>{C.translate(100,100);
 C.fillStyle='#8a5638';C.fillRect(-100,-100,1640,1280);for(let i=0;i<5;i++){C.fillStyle=i%2?'#93603c':'#84523a';C.fillRect(-100,-100+i*256,1640,256);line([[-100,-100+i*256],[700,-100+i*256],[1540,-100+i*256]],3)}
 for(let i=0;i<46;i++)line([[rr(i,-100,1100),rr(i*3,-90,1170)],[rr(i,-100,1100)+rr(i*5,60,200),rr(i*3,-90,1170)+4],[rr(i,-100,1100)+rr(i*5,200,420),rr(i*3,-90,1170)]],2,'#5f3a33');
 at(20,0,1,0,()=>{C.fillStyle='rgba(20,10,40,.45)';C.fill(P(smooth(rbox(806,232,630,760,40))));shape(rbox(790,215,630,760,40),{f:'#3f52a8',s:'#2c3a80',sh:[-8,-8],inn:()=>{for(let i=0;i<26;i++)star(rr(i,800,1400),rr(i*3,230,960),rr(i*5,10,20),rr(i,0,1),'#5468c4',5,.45)}})});
 at(190,860,1,-.12,()=>{C.fillStyle='rgba(20,10,40,.4)';C.fillRect(-108,-108,300,300);shape(box(-120,-120,300,300),{f:'#fbf3df',s:'#cbbfd0',sh:[-5,-5]});at(20,0,1.25,0,()=>bear());line([[-90,110],[-20,95],[60,118],[140,100]],3,'#ef7b5a');line([[-90,140],[10,130],[120,142]],3,'#6f86e0')});
 at(460,900,1,.5,()=>{shape(box(-110,-10,190,20),{f:'#ffb340',s:'#d9772c',sh:[0,-6]});shape([[80,-10,1],[118,0,1],[80,10,1]],{f:'#ffe0b8'});shape(box(-128,-10,20,20),{f:'#f28a8a'})});
 C.fillStyle='rgba(20,10,40,.45)';C.beginPath();C.arc(652,130,96,0,TAU);C.fill();shape(tube([[700,60],[770,40],[745,130]],[13,13,13]),{f:'#ef7b5a',s:'#a84a5a'});shape(el(630,108,92),{f:'#ef7b5a',s:'#a84a5a',sh:[-8,-8]});shape(el(630,108,74),{f:'#6a3b2c',s:'#4a2626',sh:[6,8]});shape(el(608,95,20,15),{f:'#fff',w:2});shape(el(645,125,18,14),{f:'#fff',w:2});
});
const DESKLIGHT=()=>layer('dl',W,H,()=>{const g=C.createRadialGradient(330,60,100,520,300,1250);g.addColorStop(0,'#fff0cc');g.addColorStop(.35,'#ffc98a');g.addColorStop(.7,'#8a80c0');g.addColorStop(1,'#39427f');C.fillStyle=g;C.fillRect(0,0,W,H)});
function kbTop(){C.fillStyle='rgba(20,10,40,.5)';C.fill(P(smooth(rbox(KBX+14,KBY+20,650,240,14))));at(KBX,KBY+120,1,0,()=>keyboard(650,240));}
// child's hand on the mouse. gx,gy = offset, cl=index press, tw=index lift
function mouseTop(){line([[1060,370],[1075,240],[1010,120],[1040,-40]],13);line([[1060,370],[1075,240],[1010,120],[1040,-40]],7,'#5a68a8');C.fillStyle='rgba(10,8,40,.5)';C.fill(P(smooth(el(1075,515,98,150))));
 shape([[1060,352],[1118,366],[1150,430],[1154,540],[1130,626],[1060,650],[990,626],[966,540],[970,430],[1002,366]],{f:'#f0f2fb',s:'#9aa6d4',sh:[-12,-8],inn:()=>{line([[1060,350],[1060,410],[1060,480]],3);line([[966,482],[1060,494],[1154,482]],3)}});shape(rbox(1050,385,20,52,9),{f:'#ffb04a',w:2.6})}
function hand(x=0,y=0,o={}){C.save();C.translate(x,y);const k=o.tw||0,cr=o.curl||0;
 C.save();C.globalAlpha=.32;C.fillStyle='#120c38';C.fill(P(smooth([[985,520],[1010,430],[1150,440],[1200,560],[1260,1200],[1020,1200],[960,640]])));C.restore();
 const ix=1018-k*20,iy=420+cr*30-k*12;
 const idx=tube([[1046,640],[1026,530],[ix,iy]],[36,31,25]),mid=tube([[1090,640],[1092,520],[1098,402+cr*22]],[36,31,25]),rin=tube([[1130,650],[1156,550],[1164,470+cr*16]],[34,29,23]),pin=tube([[1156,680],[1196,600],[1206,540+cr*10]],[31,25,20]),th=tube([[1040,740],[968,680],[944,590]],[38,32,25]);
 const palm=[[1010,640],[1060,606],[1130,612],[1184,650],[1192,740],[1168,830],[1150,900],[1050,900],[1034,830],[1006,740]];
 union([pin,rin,mid,idx,th,palm],{f:SK,s:SKs,sh:[-10,-8]});
 // nails, knuckles
 [[ix,iy+2,-.12],[1098,404+cr*22,.05],[1164,472+cr*16,.08],[1206,541+cr*10,.12],[945,592,-.25]].forEach((n,i)=>shape(el(n[0],n[1]-6,i==3?10:13,i==3?12:16,n[2]),{f:'#ffc9b8',w:2}));
 [[1022,520],[1093,512],[1156,548],[1194,600]].forEach(n=>{line([[n[0]-11,n[1]],[n[0]+2,n[1]-4],[n[0]+12,n[1]]],2,'#a8605c')});
 [[1052,632],[1098,622],[1140,640]].forEach(n=>line([[n[0]-13,n[1]+8],[n[0],n[1]],[n[0]+12,n[1]+7]],2.2,'#a8605c'));
 line([[1072,600],[1070,580]],3);line([[1118,604],[1122,580]],3);line([[1162,642],[1172,622]],3);
 shape([[1018,850],[1090,834],[1172,850],[1230,960],[1290,1300],[980,1300],[992,960]],{f:PJ,s:PJs,sh:[-22,-6],inn:()=>{line([[1040,930],[1056,1000],[1050,1090]],2.6);line([[1170,900],[1184,980],[1200,1060]],2.6)}});
 shape([[1008,838],[1092,820],[1182,838],[1190,884],[1094,872],[1002,884]],{f:PJ,s:PJs,sh:[-14,-6]});C.restore()}
