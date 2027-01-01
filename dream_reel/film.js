const O=5.0,CUT=.4,END=57.2; // O — когда начинается звук второго ролика
const fade=(u,a,b,c=.25,d=.25)=>sm(a,a+c,u)*(1-sm(b-d,b,u));
const img=s=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=j;i.src=s});
const ready=(async()=>{await Promise.all(['400 extra-condensed 80px NSD','italic 400 extra-condensed 80px NSD','750 80px IT','italic 750 80px IT','500 80px IT','600 80px CV'].map(f=>document.fonts.load(f,'Өқәіңғү Привет abc.')))})();
// ---------- 1. ты ----------
const MIC=[[0,410,1285],[4.1,475,1295],[4.3,461,1295],[4.5,461,1302],[4.7,461,1324],[4.8,453,1277],[5,457,1302],[5.2,471,1306]];
const micAt=s=>{let i=0;while(i<MIC.length-2&&MIC[i+1][0]<s)i++;const a=MIC[i],b=MIC[i+1],k=cl((s-a[0])/(b[0]-a[0]));return[mix(a[1],b[1],k),mix(a[2],b[2],k)]};
const pz=mk(1080,1920);
async function intro(t){const s=t+CUT,n=String(Math.min(171,Math.round(s*30)+1)).padStart(4,'0');
 const z0=1.02+.05*sm(0,3.6,t),k=ei((t-3.82)/.95),z=mix(z0,5.2,k),[mx,my]=micAt(s),fx=cl(mix(540,mx,sm(3.7,4.3,t)),540/z,1080-540/z),fy=cl(mix(960,my,sm(3.7,4.3,t)),960/z,1920-960/z);
 const im=await img(`src/f/${n}.jpg`),T=()=>{X.translate(540,960);X.scale(z,z);X.translate(-fx,-fy)};
 X.save();T();X.filter='brightness(1.28) contrast(1.06) saturate(.94)';X.drawImage(im,0,0);X.restore();
 const flt='brightness(1.28) contrast(1.06) saturate(.94)';
 if(t>2.36&&t<3.3){X.save();cap(t,2.4,3.28,262,[[[2.44,'мотивации.','b',208]]],{max:1000,flat:1});X.restore();
  const h=await img(`src/h/${n}.png`);X.save();T();X.beginPath();X.rect(0,0,1080,900);X.clip();X.filter=flt;X.drawImage(h,0,0);X.restore()}
 const g=X.createLinearGradient(0,1300,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.55)');X.fillStyle=g;X.fillRect(0,1300,1080,620);
 const Y=985;
 cap(t,.28,.7,Y,[[[.33,'Сегодня','s',160]]]);cap(t,.7,1.02,Y,[[[.7,'я','s',160],[.82,'увидел','s',160]]]);
 cap(t,1.02,1.6,Y,[[[.98,'видео,','bi',170]]]);cap(t,1.6,2.1,Y,[[[1.64,'которое','s',160]]]);cap(t,2.1,2.42,Y,[[[2.1,'дало','i',180],[2.18,'мне','i',180],[2.26,'много','i',180]]]);
 cap(t,3.28,3.62,Y,[[[3.3,'Смотрите','s',170]]]);cap(t,3.62,4.06,Y,[[[3.64,'это','i',180],[3.68,'видео.','i',180]]]);
 const q=sm(3.95,4.7,t);if(q>0){const c=Math.round(mix(2,26,q));pz.imageSmoothingEnabled=true;pz.drawImage(cv,0,0,1080/c|0,1920/c|0);X.imageSmoothingEnabled=false;X.drawImage(pz.canvas,0,0,1080/c|0,1920/c|0,0,0,(1080/c|0)*c*1080/((1080/c|0)*c),1920);X.imageSmoothingEnabled=true}
}
// ---------- 2. рисованный мир; u — время внутри звука ----------
const sing=(u,i=0)=>.25+.5*Math.abs(Math.sin(u*7+i*2)*Math.cos(u*3.1+i));
const singer=(u,x,y,s,e={})=>({x,y:y-43*s+Math.sin(u*2.2+x)*.5,s,v:'front',mouth:sing(u,x),eyes:Math.sin(u*.9+x)>.1?'closed':'',tilt:Math.sin(u*1.7+x)*.06,arms:[[[-7,11],[1,14]],[[6,12],[4,25]]],...e});
function V1(u,rp=P.red){const z=mix(14,1.28,Math.pow(sm(-.45,.75,u),.45))*(1+.03*sm(1,5,u)),k=sm(-.45,.75,u),f=[mix(121,135,k),mix(293,292,k)];const S=1.35,bx=135,by=396;
 L(c=>{c.fillStyle=vg(c,0,480,[[0,.05],[.6,.13],[1,.02]]);c.fillRect(0,0,W,H);cam(c,z,...f);for(let i=-2;i<12;i++){c.fillStyle=G(.07+.05*(i&1));c.fillRect(i*26,0,13,372)}
  c.fillStyle=vg(c,372,480,[[0,.3],[.3,.16],[1,.03]]);c.fillRect(-300,372,900,300);disc(c,135,397,80,rg(c,135,397,80,[[0,.85],[.6,.45],[1,.1,0]]),17);cone(c,150,-20,135,397,8,76,.55);cone(c,20,-20,120,397,5,40,.16);cone(c,262,-20,160,397,5,40,.16);
  for(let i=0;i<40;i++){const y=(rnd(i)*390+u*6*(1+rnd(i+3)))%390,x=135+(rnd(i+60)-.5)*(20+y*.32)+Math.sin(u+i)*3;c.fillStyle=G(1,.5);c.fillRect(x|0,y|0,1,1)}},rp);
 L(c=>{cam(c,z,...f);fig(c,singer(u,bx,by,S),1.4,1.2,1);forkmic(c,121,293,6.5,.04)},rp);
 if(u>.8)L(c=>{cam(c,z,...f);for(let i=0;i<9;i++){const a=u-.9-i*.34;if(a<0||a>3.2)continue;const gr=sm(2.95,3.5,u),x=135+(i%2?1:-1)*(28+a*22)+Math.sin(a*3+i)*6,y=272-a*26+gr*Math.pow(Math.max(0,u-3),2)*60;note(c,x,y,.85,i%3==0,G(mix(1,.42,gr),(1-sm(2.4,3.2,a))),Math.sin(a*2+i)*.3+gr*(u-3)*(i%2?1:-1))}},rp);
 L(c=>{cam(c,1+(z-1)*1.3,...f);for(let r=0;r<2;r++)for(let i=-1;i<7;i++){const x=i*48+(r?0:24)-8,y=440+r*26;c.fillStyle=G(.2-r*.08);c.beginPath();c.roundRect(x,y,36,70,9);c.fill();line(c,[[x+6,y+.5],[x+30,y+.5]],1,G(.5-r*.15))}},rp);
 glow(540,80,900,'255,170,90',.2*k);if(z>1.5){const[mx,my]=[540+(121-f[0])*z*4+14*z,960+(293-f[1])*z*4-22*z];glow(mx,my,40+z*9,'60,255,140',.9*(1-k))}
 cap(u,.3,2.9,400,[[[.35,'Жоқ,','s',150],[1.5,'мен','s',150]],[[1.88,'ойлаймын,','i',170]],[[2.5,'Аңсаған,','s',120]]]);
 cap(u,2.92,4.95,400,[[[2.95,'бекер','b',230]],[[3.44,'өлеңмен','i',180]],[[3.84,'айналысайын','s',104],[4.42,'деп','s',104],[4.52,'отырсың.','s',104]]])}
function V2(u){const rp=P.red,k=sm(5.75,6.55,u),gap=mix(0,62,eo(k)),sag=mix(4,34,k);X.fillStyle='#070506';X.fillRect(0,0,1080,1920);
 L(c=>{c.fillStyle=rg(c,135,300,190,[[0,.3],[1,.03]]);c.fillRect(0,0,W,H);const y=300;const cable=(x0,x1,d)=>{const p=[];for(let i=0;i<=24;i++){const q=i/24;p.push([mix(x0,x1,q),y+Math.sin(q*PI)*sag*d+Math.sin(q*9+u*2)*2*q])}line(c,p,7,G(.26));line(c,p.map(a=>[a[0],a[1]-1.6]),1.6,G(.5))};
  cable(-12,104-gap,1);cable(282,166+gap,-.6);
  c.save();c.translate(130-gap,y);c.fillStyle=G(.42);c.beginPath();c.roundRect(-36,-13,40,26,5);c.fill();c.fillStyle=G(.85);c.fillRect(-34,-11,36,3);c.fillStyle=G(.85);c.fillRect(4,-5,34,10);c.fillStyle=G(1);c.fillRect(4,-4,34,2);poly(c,[[38,-5],[46,0],[38,5]],G(.9));c.fillStyle=G(.15);c.fillRect(14,-5,2,10);c.fillRect(25,-5,2,10);c.restore();
  c.save();c.translate(140+gap,y);c.fillStyle=G(.44);c.beginPath();c.roundRect(0,-17,48,34,6);c.fill();c.fillStyle=G(.85);c.fillRect(3,-15,42,3);disc(c,2,0,3,G(.02),8);c.restore();
  if(k>0&&k<1)for(let i=0;i<14;i++){const a=rnd(i+(u*12|0))*6.3,r=8+rnd(i*3+(u*12|0))*26;line(c,[[135+Math.cos(a)*6,y+Math.sin(a)*6],[135+Math.cos(a)*r,y+Math.sin(a)*r]],1,G(1,1-k))}},rp);
 glow(540,1200,500,'255,150,80',.5*(k>0?1-k:0)+.12);
 cap(u,5,6.78,560,[[[5.08,'Неге?','i',210]],[[5.9,'Айналыспай-ақ','b',128]],[[6.45,'қойсай.','s',190]]])}
const wave=(x,y,w,h,k,col,off)=>{for(let i=0;i<46;i++){const q=(.15+.85*rnd(i*1.7))*h*(.5+.5*Math.sin(i/46*PI));X.fillStyle=i/46<k?col:off;X.fillRect(x+i*w/46,y-q/2,w/46*.55,q)}};
function vinyl(c,x,y,r,a){disc(c,x+5,y+7,r,G(.45,.35));disc(c,x,y,r,G(.1));for(let i=0;i<9;i++){c.beginPath();c.arc(x,y,r*(.42+i*.06),0,7);c.lineWidth=.7;c.strokeStyle=G(.26);c.stroke()}for(const q of[0,PI]){c.beginPath();c.moveTo(x,y);c.arc(x,y,r*.97,a*.12+q-.5,a*.12+q-.15);c.closePath();c.fillStyle=G(.45,.5);c.fill()}disc(c,x,y,r*.34,G(.62));disc(c,x,y,r*.05,G(.98));c.save();c.translate(x,y);c.rotate(a);note(c,-5,12,.85,1,G(.1));c.restore()}
function V3(u){const cr=sm(8.95,9.45,u),x0=eo((u-6.78)/.5);X.fillStyle='#efeadf';X.fillRect(0,0,1080,1920);
 L(c=>{c.fillStyle=rg(c,135,250,330,[[0,1],[.6,.93],[1,.72]]);c.fillRect(0,0,W,H)},P.paper);
 const half=s=>L(c=>{c.translate(135,262);c.scale(mix(.6,1,x0),mix(.6,1,x0));if(cr>0){c.translate(s*cr*26,cr*cr*190);c.rotate(s*cr*.6)}if(u>8.85){c.beginPath();const z=[[0,-95],[7,-60],[-6,-34],[8,-6],[-5,20],[6,48],[0,95]];c.moveTo(s*120,-120);z.forEach(q=>c.lineTo(q[0],q[1]));c.lineTo(s*120,120);c.closePath();c.clip()}vinyl(c,0,0,84,(u-6.7)*3.2)},P.paper);half(-1);if(u>8.85)half(1);
 X.save();X.globalAlpha=x0*(1-sm(8.2,8.4,u));corners(170,640,740,800,'#15130f');tiny('Бірінші ән',170,1500,.95,'left','#15130f',40);tiny('жазылмаған',910,1500,.5,'right','#15130f',34);wave(170,1585,740,90,sm(6.9,8.5,u)*.6,'#15130f','#bdb3a0');X.restore();
 const d=(a,b)=>cl((u-a)/(b-a));const mark=(k,p)=>{if(k<=0)return;X.save();X.strokeStyle='#d8321f';X.lineCap='round';X.lineJoin='round';X.beginPath();for(let i=0;i<=30*k;i++){const q=i/30,x=mix(p[0],p[2],q)+Math.sin(q*7)*14,y=mix(p[1],p[3],q)+Math.sin(q*5+1)*12;X.lineWidth=46;i?X.lineTo(x,y):X.moveTo(x,y)}X.stroke();X.restore()};
 mark(eo(d(8.28,8.46)),[230,700,850,1400]);mark(eo(d(8.5,8.68)),[860,690,220,1410]);
 cap(u,6.8,8.24,340,[[[6.84,'Жоқ,','s',120],[7.24,'шықсын','s',120],[7.48,'да','s',120]],[[7.56,'бірінші','b',170]],[[7.92,'әніңіз.','i',190]]],{ink:'#15130f',flat:1});
 cap(u,8.24,9.46,390,[[[8.26,'Жоқ,','s',130],[8.46,'вообще','i',150]],[[8.7,'керегі жоқ.','b',170]]],{ink:'#15130f',flat:1})}
function bill(c,x,y,w,r,fl,b){const sx=Math.cos(fl);c.save();c.translate(x,y);c.rotate(r);c.scale(w/60*(Math.abs(sx)<.08?.08:sx),w/60);c.fillStyle=G(b*.72);c.fillRect(-30,-15,60,30);c.fillStyle=G(b*.34);c.fillRect(-28,-13,56,26);c.fillStyle=G(b*.56);c.fillRect(-26.5,-11.5,53,23);disc(c,0,0,9,G(b*.9));line(c,[[-4,-4.6],[4,-4.6]],1.4,G(.08));line(c,[[-4,-1.8],[4,-1.8]],1.4,G(.08));line(c,[[0,-1.8],[0,5.5]],1.6,G(.08));for(const q of[-1,1]){disc(c,q*20,0,3.4,G(b*.34));for(const v of[-8,8])line(c,[[q*23,v],[q*14,v]],1,G(b*.9))}c.restore()}
function V4(u){const rp=P.green,a=u-9.46;L(c=>{c.fillStyle=vg(c,0,480,[[0,.02],[1,.16]]);c.fillRect(0,0,W,H);for(let i=0;i<46;i++){const z=.35+.9*rnd(i),y=((rnd(i+50)*640+a*(70+150*z))%640)-80;bill(c,rnd(i+90)*300-15+Math.sin(a*2+i)*8,y,58*z,Math.sin(i+a*1.5)*.7,a*(2+rnd(i+4)*3)+i,.25+.62*z)}},rp);
 X.fillStyle='rgba(3,6,4,.45)';X.fillRect(0,0,1080,1920);
 const pts=[.05,.16,.12,.3,.26,.46,.4,.62,.58,.86,.98],k=sm(10.45,11.8,u)*(pts.length-1);if(k>0){X.save();X.beginPath();let px,py;for(let i=0;i<=k+1&&i<pts.length;i++){const f=i<=k?0:i-k;const j=Math.max(0,i-1);px=mix(i/(pts.length-1),j/(pts.length-1),f)*1140-30;py=1660-mix(pts[i],pts[j],f)*720;i?X.lineTo(px,py):X.moveTo(px,py)}X.lineJoin='round';X.strokeStyle='#3dff6e';X.shadowColor='#1eff5a';X.shadowBlur=50;X.lineWidth=13;X.stroke();X.stroke();X.fillStyle='#eafff0';X.beginPath();X.arc(px,py,15,0,7);X.fill();X.restore()}
 cap(u,9.5,10.5,620,[[[9.96,'Жынды ма?','i',210]]]);cap(u,10.5,11.93,620,[[[10.54,'Ақшаның','b',240]],[[10.94,'бәрі','s',150],[11.1,'сол','s',150],[11.22,'жақта','s',150]],[[11.38,'дейді ғой','i',130],[11.68,'қазір.','i',130]]])}
function V5(u){const rp=P.paper,a=u-11.93;L(c=>{c.fillStyle=rg(c,135,290,300,[[0,1],[.5,.9],[1,.55]]);c.fillRect(0,0,W,H);disc(c,137,352,34,G(.5,.8),6)},rp);
 L(c=>{cam(c,1+.06*a);fig(c,{x:135,y:309,s:1,v:'front',arms:[[[-5,11],[-8,21]],[[9,8],[5,-10]]],hd:[0,-14.5],tilt:.16,k:{top:.3,skin:.78,pants:.14,shoe:.55}},1.2,1,0)},rp,.8);
 X.save();X.translate(540,1130);X.rotate(-a*.55);const s='не үшін? · '.repeat(4);setF('b',118);X.fillStyle='#15130f';X.textAlign='center';const n=s.length,vis=eo(a/.5)*n;for(let i=0;i<vis;i++){X.save();X.rotate(i/n*2*PI);X.translate(0,-400);X.fillText(s[i],0,0);X.restore()}X.restore();
 cap(u,11.95,13.3,360,[[[11.97,'Жоқ,','s',140],[12.16,'не үшін','i',160]],[[12.52,'істейін','b',180]],[[12.82,'деп жатсың?','s',150]]],{ink:'#15130f',flat:1})}
function city(c,t,seed,y,b,lit){for(let i=0;i<14;i++){const w=16+rnd(i+seed)*18,h=40+rnd(i+seed+20)*90,x=i*22-14;c.fillStyle=G(b);c.fillRect(x,y-h,w,h+300);for(let q=0;q<h/9;q++)for(let p=0;p<w/6-1;p++)if(rnd(i*31+q*7+p*3+seed)>.66){c.fillStyle=G(lit*(.6+.4*rnd(q+p+i)));c.fillRect(x+3+p*6,y-h+5+q*9,2,3)}}}
function V6(u){const rp=P.night,a=u-13.3;
 // полёт: бросок -> стена -> падение
 const hit=14.95;let px,py,r;if(u<hit){const k=cl((u-13.55)/(hit-13.55));px=mix(66,196,k);py=300-Math.sin(k*PI*.62)*92;r=mix(-.75,.12,k)}else{const f=u-hit;px=196-eo(f/.9)*36;py=212+f*f*150;r=.12-f*3.1;py=Math.min(py,404)}
 L(c=>{c.fillStyle=vg(c,0,480,[[0,.1],[.55,.36],[1,.2]]);c.fillRect(0,0,W,H);stars(c,90,u,250);city(c,u,3,400,.14,.5);c.fillStyle=G(.07);c.fillRect(0,410,W,90);line(c,[[0,410],[W,410]],1,G(.45));
  c.fillStyle=G(.13);c.fillRect(216,70,70,345);for(let y=70;y<410;y+=12)for(let x=(y/12&1)*9;x<60;x+=18){c.fillStyle=G(.24+.1*rnd(x+y));c.fillRect(218+x,y+1,16,10)}line(c,[[216,70],[216,410]],1.6,G(.7));
  if(u>hit&&u<hit+.4)for(let i=0;i<12;i++){const q=i/12*6.28,z=(u-hit)*80;line(c,[[206+Math.cos(q)*z*.6,213+Math.sin(q)*z*.6],[206+Math.cos(q)*z,213+Math.sin(q)*z]],1.4,G(1,1-(u-hit)/.4))}},rp);
 L(c=>{const th=sm(13.3,13.55,u)-sm(13.55,13.75,u),d=sm(15.1,15.7,u);fig(c,{x:48,y:367,s:1,v:'side',ft:5,hd:[1+d*3,-15+d*2],tilt:d*.35-.12*(1-d),arms:[[[-2,12],[-1,24]],[[mix(10,-3,d)-th*16,mix(2,12,d)-th*6],[mix(21,-1,d)-th*30,mix(-6,24,d)-th*8]]],legs:[[[-5,20],[-9,41]],[[5,20],[6,41]]],wind:-1.5},-1.3,.9,.9);
  if(u<hit)for(let i=1;i<14;i++){const k=cl((u-i*.045-13.55)/(hit-13.55));if(k>0)disc(c,mix(66,196,k)-14,300-Math.sin(k*PI*.62)*92+4,1,G(.9,1-i/14))}
  plane(c,px,py,.95,r)},rp);
 cap(u,13.32,13.9,420,[[[13.36,'Зачем?','i',190]]]);
 for(const[i,t]of[[0,13.92],[1,14.34],[2,14.72]]){if(u>t-.02&&u<16.1)cap(u,t,16.1,250+i*150,[[[t,'вдруг'+(i==2?'':','),['s','i','b'][i],[130,150,170][i]]]],{x:[330,480,560][i]})}
 cap(u,14.98,16.1,715,[[[15,'өтпей','s',150],[15.72,'қалады.','s',150]]],{x:440})}
function V6b(u){const rp=P.night,a=u-16.1,z=1.02+.05*a;L(c=>{cam(c,z);c.fillStyle=vg(c,0,480,[[0,.06],[.5,.2],[1,.42]]);c.fillRect(-20,-20,320,520);for(let i=0;i<9;i++){const q=((i*.37+a*.9)%1),x=rnd(i+7)*260+5,y=300+rnd(i+33)*150;c.beginPath();c.ellipse(x,y,q*26,q*7,0,0,7);c.lineWidth=1;c.strokeStyle=G(.85,1-q);c.stroke()}disc(c,138,352,70,G(.55,.5),14);disc(c,138,352,48,G(.75,.35),8)},rp);
 L(c=>{cam(c,z);c.globalAlpha=.35;c.save();c.translate(0,700);c.scale(1,-1);plane(c,135,356,2.5,-.25,.6);c.restore();c.globalAlpha=1;c.save();plane(c,135,332,2.5,.22+Math.sin(a*8)*.006);c.restore();line(c,[[112,318],[128,330],[120,341]],1.2,G(.3));line(c,[[150,326],[143,335]],1.2,G(.3))},rp);
 L(c=>{for(let i=0;i<70;i++){const y=((rnd(i)*520+a*(520+rnd(i+5)*200))%520)-20,x=rnd(i+200)*290-y*.06;line(c,[[x,y],[x-1.2,y+13]],.8,G(.8,.55))}},rp);
 const k=eo((u-17.25)/.35);if(k>0){X.save();X.globalAlpha=k;const w=mix(1000,690,k),h=mix(900,500,k);corners(540-w/2,1310-h/2,w,h);tiny('ән_01',540-w/2,1310-h/2-26,.9);tiny('өтпеді',540+w/2,1310-h/2-26,.6,'right');X.restore()}
 cap(u,16.1,17.24,480,[[[16.14,'Вот,','s',150]],[[16.46,'көрдің бе?','i',200]]]);cap(u,17.26,19.15,480,[[[17.28,'Қара:','s',140]],[[18.1,'вдруг','b',210]],[[18.42,'өтпей','i',170],[18.88,'қалады.','i',170]]])}
function room(u){const rp=P.night,a=u-19.15,z=1.05+.035*a;L(c=>{cam(c,z,140,228);c.fillStyle=G(.07);c.fillRect(-20,-20,320,540);c.save();c.beginPath();c.rect(42,92,190,262);c.clip();c.fillStyle=vg(c,92,354,[[0,.16],[.6,.4],[1,.62]]);c.fillRect(42,92,190,262);stars(c,120,u,300);disc(c,178,162,60,rg(c,178,162,60,[[0,.9,.8],[.5,.7,.4],[1,.5,0]]));disc(c,178,162,25,G(1));disc(c,170,156,5,G(.84));disc(c,186,170,3.4,G(.86));disc(c,182,153,2.2,G(.86));city(c,u,11,356,.17,.85);c.restore();
  c.strokeStyle=G(.3);c.lineWidth=5;c.strokeRect(42,92,190,262);line(c,[[137,92],[137,354]],3,G(.27));line(c,[[42,200],[232,200]],3,G(.27));
  for(const s of[0,1])for(let i=0;i<5;i++){const x=s?222+i*12:0+i*11-8,w=Math.sin(u*.8+i)*1.5;poly(c,[[x+w*0,70],[x+13,70],[x+12+w,392],[x-1+w,392]],G(.11+.06*(i&1)))}
  c.fillStyle=G(.34);c.fillRect(22,354,232,10);c.fillStyle=G(.14);c.fillRect(22,364,232,130);poly(c,[[60,480],[210,480],[196,364],[84,364]],G(.2,.5))},rp);
 L(c=>{cam(c,z,140,228);fig(c,{x:92,y:350,s:1.12,v:'side',nk:[-5,-32],hd:[3,-15],tilt:-.22+Math.sin(u)*.03,ft:5,legs:[[[27,-2],[50,1]],[[21,-22],[33,0]]],arms:[[[6,11],[14,18]],[[11,12],[24,9]]],wind:Math.sin(u*2),k:{pants:.36,top:.5}},-1.3,-.9,.95);plane(c,212,346,.6,-.1)},rp)}
function panel(u,a,b,y,h,draw,lab){const k=eo((u-a)/.45)*(1-sm(b-.15,b,u));if(k<=0)return;X.save();const w=mix(300,920,k),hh=h*mix(.2,1,k);X.beginPath();X.rect(540-w/2,y-hh/2,w,hh);X.clip();draw();X.restore();X.save();X.globalAlpha=k;corners(540-w/2,y-hh/2,w,hh);tiny(lab,540-w/2+24,y-hh/2+50,.95,'left','#faf8f0',34);X.restore()}
function winA(u,oy){L(c=>{c.translate(0,oy);c.fillStyle=vg(c,-90,90,[[0,.12],[1,.5]]);c.fillRect(0,-110,W,230);for(let i=0;i<6;i++)cone(c,i*48+14,-100,135+(i-2.5)*16+Math.sin(u*2+i)*20,64,2,20,.5);disc(c,135,66,50,G(.95,.8),8)},P.gold);
 L(c=>{c.translate(0,oy);fig(c,singer(u,135,64,.95,{arms:[[[-7,11],[1,14]],[[11,-4],[17,-21]]]}),1.3,1,1);forkmic(c,125.5,-9,4.4);for(let i=0;i<26;i++){const x=i*11-2,y=86+rnd(i)*12+Math.sin(u*9+i*2)*3;disc(c,x,y,6,G(.06));if(i%2)line(c,[[x,y+6],[x+Math.sin(u*6+i)*4,y-20]],3.6,G(.06))}for(let i=0;i<26;i++){c.fillStyle=G(.7+.3*rnd(i));c.fillRect((rnd(i+3)*W+Math.sin(u*3+i)*5)|0,((rnd(i+8)*200+u*50)%200-100)|0,2,2)}},P.gold)}
function winB(u,oy){L(c=>{c.translate(0,oy);c.fillStyle=vg(c,-90,90,[[0,.04],[1,.22]]);c.fillRect(0,-110,W,230);cone(c,135,-100,135,60,4,40,.3);disc(c,135,62,44,G(.5,.7),7);for(let i=0;i<30;i++){const x=rnd(i)*W,y=((rnd(i+9)*220+u*330)%220)-105;line(c,[[x,y],[x-1,y+9]],.7,G(.6,.5))}},P.night);
 L(c=>{c.translate(0,oy);fig(c,{x:135,y:24,s:.95,v:'back',hd:[0,-12],arms:[[[-4,12],[-3,24]],[[4,12],[3,24]]]},1.2,1,.85);forkmic(c,178,55,4,1.5,.7)},P.night)}
function V7(u){room(u);X.fillStyle=`rgba(4,6,14,${.55*fade(u,21.9,24.7,.3,.3)})`;X.fillRect(0,0,1080,1920);
 cap(u,19.2,20.38,300,[[[19.26,'Мен','s',130],[19.46,'қазір','s',130]],[[19.76,'ойлап','i',210]],[[20.06,'жүремін да,','s',130]]]);
 cap(u,20.38,21.95,300,[[[20.4,'мысалы','s',130],[20.62,'үшін:','s',130]],[[20.94,'істемей…','i',200]]]);
 panel(u,21.95,24.62,780,640,()=>winA(u,195),'өтіп кетсем');panel(u,24.0,24.62,1420,560,()=>winB(u,355),'өтпесем');
 if(u<24.02)cap(u,21.96,24.02,1390,[[[21.98,'өтіп','s',150],[22.9,'кетсем','i',170]],[[23.14,'қалай болады екен?','b',110]]]);
 cap(u,24.02,24.6,1805,[[[24.04,'Өтпесем?','i',170]]]);
 cap(u,24.55,25.25,420,[[[24.57,'Соны','s',150]],[[24.74,'білмейсің ғой.','b',150]]])}
// бег в гору
function V8(u){const rp=ramp('night','dusk',.65),a=u-25.25;L(c=>{c.fillStyle=vg(c,0,480,[[0,.1],[.6,.55],[1,.3]]);c.fillRect(0,0,W,H);stars(c,70,u,230);for(let q=0;q<3;q++){c.beginPath();c.moveTo(-5,500);for(let x=-5;x<280;x+=5)c.lineTo(x,300+q*30-x*.12*(q+1)+Math.sin(x*.03+q*2+a*(q+1)*.5)*(18-q*4)+Math.sin(x*.09+q)*4);c.lineTo(280,500);c.closePath();c.fillStyle=G(.42-q*.13);c.fill()}poly(c,[[-5,500],[-5,425],[280,330],[280,500]],G(.06));line(c,[[-5,425],[280,330]],1.6,G(.85));for(let i=0;i<30;i++){const x=((i*13-a*190)%390+390)%390-50;line(c,[[x,425-x*.333],[x-2,420-x*.333-rnd(i)*5]],1,G(.5))}},rp);
 const w=a*13.5,x=mix(95,140,a/1.2),y=424-x*.333,L1=p=>{const s=Math.sin(w+p),q=Math.cos(w+p);return[[6+s*12,17-Math.max(0,q)*6],[s*19-3-Math.max(0,q)*7,38-Math.max(0,q)*16]]};
 L(c=>{fig(c,{x,y:y-41-Math.abs(Math.sin(w))*4,s:1.15,v:'side',nk:[8,-31],hd:[5,-14],ft:5,legs:[L1(0),L1(PI)],arms:[0,PI].map(p=>{const s=Math.sin(w+p+PI);return[[s*10-2,10],[s*14+8,12-s*6]]}),wind:-3.5,mouth:.3},1.3,-.8,1)},rp);glow(1000,500,800,'255,150,110',.28);
 cap(u,25.28,26.45,470,[[[25.3,'Істеп','b',230]],[[25.58,'барып','s',150],[25.86,'көресің.','i',180]]])}
const SX=150,SY=118;
function hand(c,x,y,s,r,v=.5,o=0){c.save();c.translate(x,y);c.rotate(r);c.scale(s,s);const sk=G(v);poly(c,[[-16,46],[-26,300],[34,300],[17,46]],G(.2));poly(c,[[-19,62],[-29,300],[38,300],[20,62]],G(.17));line(c,[[-18,62],[19,62]],7,G(.26));poly(c,[[-12,60],[-15,30],[15,30],[13,60]],sk);
 const f=[[-13,22,-20,-6,-21-o*2,-26],[-4.5,16,-7,-16,-6-o,-41],[4.5,16,6,-16,8+o*.5,-38],[13,20,18,-6,22+o*2,-23]];f.forEach((q,i)=>{line(c,[[q[0],q[1]+10],[q[0],q[1]],[q[2],q[3]],[q[4],q[5]]],9.4-(i==3?1.2:0),G(v*(.88+.06*i)))});line(c,[[-10,40],[-24,24],[-33-o*2,9]],9.8,sk);c.beginPath();c.roundRect(-18,14,36,34,10);c.fillStyle=sk;c.fill();line(c,[[-9,36],[0,30],[11,31]],1,G(v*.62));line(c,[[-10,44],[-3,36],[-5,25]],1,G(v*.62));c.restore()}
function V9(u){const tc=28.62,k=sm(26.4,tc,u),g=sm(tc-.05,tc+.5,u),rp=ramp('night','gold',g),pu=1+.05*Math.sin(u*5);const hy=mix(470,SY+76,Math.pow(k,1.5))-Math.sin(u*9)*.6*(1-g);
 L(c=>{c.fillStyle=vg(c,0,480,[[0,.12],[.6,.26],[1,.1]]);c.fillRect(0,0,W,H);disc(c,SX,SY,180,rg(c,SX,SY,180,[[0,.95,.9],[.25,.6,.6],[1,.2,0]]));stars(c,130,u,420);for(let i=0;i<20;i++){const q=i/20*6.283+u*.12,l=mix(34,50,i%2)+g*90;line(c,[[SX+Math.cos(q)*26,SY+Math.sin(q)*26],[SX+Math.cos(q)*l,SY+Math.sin(q)*l]],g>.1?2:1,G(1,.2+.35*g))}const rr=(u-tc)*260;if(rr>0){c.beginPath();c.arc(SX,SY,rr,0,7);c.lineWidth=5;c.strokeStyle=G(1,cl(1-rr/330));c.stroke()}star(c,SX,SY,19*pu*(1+.3*g),G(1),Math.sin(u*1.3)*.1,.52)},rp);
 L(c=>{const d=c,a=mk();a.save();hand(a,SX-4+Math.sin(u*2)*1.5*(1-g),hy,1.02,mix(-.14,.02,k),.42,mix(.5,2.4,k));a.restore();const b=mk();b.drawImage(a.canvas,0,0);b.globalCompositeOperation='destination-out';b.drawImage(a.canvas,0,2.2);b.globalCompositeOperation='source-in';b.fillStyle='#fff';b.fillRect(0,0,W,H);d.drawImage(a.canvas,0,0);d.drawImage(b.canvas,0,0)},rp);
 glow(SX*4,SY*4,mix(380,900,g),'255,225,150',.55+.3*g);if(u>tc&&u<tc+.25){X.fillStyle=`rgba(255,246,220,${.85*(1-(u-tc)/.25)})`;X.fillRect(0,0,1080,1920)}
 cap(u,26.42,28.2,1010,[[[26.46,'Ой','i',230]],[[27.5,'жеткен','s',150],[27.9,'жерге','s',150]]]);cap(u,28.24,29.72,1150,[[[28.28,'қол','b',240],[28.56,'жетер.','b',240]]])}
// вершина: пауза, подышать
function V10(u){const a=u-29.72,rp=ramp('gold','dusk',.55),z=mix(1.5,1,eo(a/2.9));
 L(c=>{cam(c,z,135,270);c.fillStyle=vg(c,-60,400,[[0,.1],[.45,.3],[.85,.78],[1,.9]]);c.fillRect(-60,-60,400,620);stars(c,110,u,230);const s=((a*.55)%1);for(const[x,y,d]of[[230,40,.2],[120,20,1.1],[260,110,1.9]]){const q=(a-d)/.5;if(q>0&&q<1)line(c,[[x-q*90,y+q*40],[x-q*90+26,y+q*40-11.5]],1.5,G(1,1-q))}
  disc(c,135,345,90,rg(c,135,345,90,[[0,1],[.35,.95,.8],[1,.7,0]]));
  for(let q=0;q<4;q++){c.beginPath();c.moveTo(-60,560);for(let x=-60;x<335;x+=4)c.lineTo(x,352+q*16+Math.sin(x*.035+q*1.9)*13+Math.sin(x*.11+q*4)*5);c.lineTo(335,560);c.closePath();c.fillStyle=G(.66-q*.13);c.fill()}
  for(let i=0;i<8;i++)disc(c,((i*47+a*9)%420)-70,372+rnd(i)*40,40,G(.9,.25),5)},rp);
 L(c=>{cam(c,z,135,270);poly(c,[[135,322],[118,330],[104,352],[84,372],[60,410],[20,450],[-40,560],[320,560],[250,455],[212,412],[188,380],[166,350],[150,329]],G(.1));line(c,[[118,330],[104,352],[84,372],[60,410]],1.2,G(.5));poly(c,[[135,322],[150,329],[166,350],[150,346],[140,352]],G(.24));
  fig(c,{x:135,y:280,s:1,v:'back',hd:[1,-15.5],tilt:.08,arms:[[[-5,12],[-4,24]],[[7,-10],[12,-29]]],wind:2+Math.sin(u*4)*1.4,k:{top:.3,skin:.6}},-1.3,-1,1);star(c,155,211,7.5,G(1),Math.sin(u)*.2,.5);
  const p=sm(0,3.1,a);plane(c,mix(-30,262,p),mix(300,120,Math.pow(p,1.5))+Math.sin(a*3)*4,.8,-.55+Math.sin(a*3)*.1)},rp);
 const gx=540+(155-135)*z*4,gy=960+(211-270)*z*4;glow(gx,gy,330,'255,232,170',.75);glow(540,960+75*z*4,900,'255,170,90',.25)}
// лестница: мечты спрятаны в действиях
function V11(u){const a=u-32.8,rp=P.night,st=i=>[18+i*36,420-i*40];const wk=cl((u-35.6)/2.4)*6,i=Math.min(5,Math.floor(wk)),f=wk-i,mv=sm(.1,.85,f),[x0,y0]=st(i),[x1,y1]=st(i+1),bx=mix(x0,x1,mv)+18,by=mix(y0,y1,mv)-Math.sin(mv*PI)*10,cz=mix(1,1.16,sm(35.4,38,u)),cy=mix(0,-112,sm(35.5,38,u)),go=wk>0&&wk<6;
 const C=c=>{cam(c,cz,mix(135,bx,.35*sm(35.4,37,u)),240+cy)};
 L(c=>{C(c);c.fillStyle=vg(c,-60,480,[[0,.07],[1,.34]]);c.fillRect(-80,-80,440,640);stars(c,150,u,430);disc(c,250,40,110,rg(c,250,40,110,[[0,.9,.8],[.3,.5,.5],[1,.2,0]]))},rp);
 L(c=>{C(c);for(let j=0;j<9;j++){const[x,y]=st(j);c.fillStyle=vg(c,y,y+170,[[0,.2],[1,.05]]);c.fillRect(x,y,37,400);line(c,[[x,y],[x+36,y]],1.6,G(j<=wk?.95:.55));line(c,[[x,y],[x,y+40]],1,G(.4))}
  fig(c,{x:bx,y:by-43,s:1,v:'side',ft:5,hd:[1,-15.5],tilt:-.2,nk:[go?3:0,-33],legs:go?[[[2+8*Math.cos(f*PI),18],[-6+12*f,40]],[[10*Math.sin(f*PI),15],[8-10*f+8*Math.sin(f*PI),40-14*Math.sin(f*PI)]]]:undefined,arms:go?[[[6*Math.sin(f*6.28),11],[9*Math.sin(f*6.28)+3,21]],[[-6*Math.sin(f*6.28),11],[-9*Math.sin(f*6.28)+3,21]]]:undefined,wind:-1},1.3,-.9,.95)},rp);
 L(c=>{C(c);for(let j=1;j<7;j++){const[x,y]=st(j),on=sm(j-.25,j+.25,wk),hint=sm(33.6,34.6,u)*.0+.12*sm(36.9,37.1,u),v=Math.max(on,hint);c.strokeStyle=G(.5+.5*v,.35+.6*v);c.lineWidth=1;c.strokeRect(x+7,y+9,22,22);if(v>.02)star(c,x+18,y+20.5,7*(.6+.4*on),G(1,v),Math.sin(u*2+j)*.15,.5)}star(c,250,40,13*(1+.06*Math.sin(u*4)),G(1),.1,.5)},P.gold);
 for(let j=1;j<7;j++){const on=sm(j-.25,j+.25,wk);if(on>0){const[x,y]=st(j),fx=mix(135,bx,.35*sm(35.4,37,u));glow(540+(x+18-fx)*cz*4,960+(y+20-240-cy)*cz*4,170,'255,205,110',.55*on)}}
 glow(540+(250-mix(135,bx,.35*sm(35.4,37,u)))*cz*4,960+(40-240-cy)*cz*4,420,'255,225,160',.55);
 cap(u,32.84,35.7,480,[[[32.86,'Біз','s',140],[34.3,'жете алмай','i',170]],[[34.94,'жүрген','s',140]],[[35.2,'армандар','b',200]]],{x:470,max:860});
 cap(u,35.72,38.66,430,[[[35.74,'біз','s',130],[36.08,'жасай алмай','i',160]],[[36.66,'жүрген','s',130]],[[36.9,'амалдарға','b',180]],[[37.42,'жасырылған.','i',210,'#ffdf9a']]],{x:440,max:780})}
function V12(u){const a=u-38.66,sad=sm(41.4,42.4,u),dr=1-sm(40.4,41.3,u)*.55-sad*.38,rp=ramp('dusk','night',sad*.9);
 L(c=>{c.fillStyle=G(.1);c.fillRect(0,0,W,H);disc(c,135,210,215,rg(c,135,210,215,[[0,.82*mix(1,.5,sad)],[.55,.62*mix(1,.45,sad)],[1,.12]]),225);c.fillStyle=vg(c,408,480,[[0,.2],[1,.04]]);c.fillRect(0,408,W,80);line(c,[[0,408],[W,408]],1,G(.4))},rp);
 L(c=>{c.globalAlpha=1;const p=singer(u*1.1,120,420,2.45,{k:{skin:.2,hair:.2,top:.2,pants:.2,shoe:.2},mouth:0,arms:[[[-7,11],[1,14]],[[12,-7],[19,-26]]],eyes:'closed'});const q=mk();fig(q,p,0,0,0,mix(.05,.8,0));forkmic(q,120-9.5*2.45,420-77*2.45,11,0,.25);q.globalCompositeOperation='source-in';q.fillStyle=G(.16);q.fillRect(0,0,W,H);c.globalAlpha=cl(dr);c.drawImage(q.canvas,0,0);c.globalAlpha=1},rp,.7);
 if(dr>.5)L(c=>{for(let i=0;i<12;i++){const q=(a*.4+rnd(i))%1;star(c,40+rnd(i+5)*190,330-q*260,2+rnd(i+2)*3.5,G(1,Math.sin(q*PI)*sm(.5,.9,dr)),q*2,.45)}},P.gold);
 L(c=>{const b=sad;poly(c,[[196,440],[200,402],[236,402],[240,440]],G(.09));c.fillStyle=G(.13);c.fillRect(198,398,40,6);c.fillRect(234,352,5,50);line(c,[[234,352],[234,398]],1,G(.5));fig(c,{x:219,y:394,s:1.05,f:1,v:'side',nk:[mix(1,8,b),mix(-33,-30,b)],hd:[mix(0,7,b),mix(-15.5,-11,b)],tilt:mix(-.28,.6,b),eyes:b>.5?'closed':'',ft:5,legs:[[[19,1],[18,26]],[[21,2],[24,26]]],arms:[[[8,12],[17,6+b*6]],[[9,13],[18,8+b*6]]]},-1.3,-.9,mix(.95,.7,b))},rp);
 glow(160,1650,700,'255,150,90',.25*(1-sad));
 cap(u,38.7,40.38,320,[[[38.74,'Біз','s',130]],[[39.2,'армандайсың,','i',190]],[[39.96,'армандайсың да,','i',150]]]);
 cap(u,40.4,41.42,320,[[[40.42,'бірақ','s',140]],[[40.6,'істеп','b',200]],[[40.78,'көрмейсің.','b',170]]]);
 cap(u,41.46,43.0,450,[[[41.5,'«Ой,','h',165],[41.66,'мен','h',165]],[[41.84,'лайықты','h',185]],[[42,'емеспін»','h',185]],[[42.38,'деп ойлайсың.','s',120]]])}
function V13(u){const rp=ramp('night','gold',sm(43,43.5,u)),z=mix(1.9,1,eo((u-43.85)/1)),x0=135;
 const N=7,xs=j=>135+(j-3)*37,on=j=>j==3?sm(43.02,43.3,u):sm(44.9+Math.abs(j-3)*.27+(j>3?.13:0)-.05,45.1+Math.abs(j-3)*.27+(j>3?.13:0),u);
 L(c=>{cam(c,z,135,mix(330,228,eo((u-43.85)/1)));c.fillStyle=vg(c,0,480,[[0,.03],[1,.14]]);c.fillRect(-60,-60,400,620);c.fillStyle=vg(c,380,480,[[0,.18],[1,.05]]);c.fillRect(-60,386,400,200);for(let j=0;j<N;j++){const o=on(j);if(o>0){cone(c,xs(j),-30,xs(j),402,2,j==3?24:18,.5*o);disc(c,xs(j),402,21,G(.95,.8*o),5)}}},rp);
 L(c=>{cam(c,z,135,mix(330,228,eo((u-43.85)/1)));for(let j=0;j<N;j++){const o=on(j),s=j==3?1:[.9,1.06,.84,1,.94,1.1,.88][j],st=sm(43.05,43.5,u);const p=singer(u,xs(j),402,s,{k:{top:[.5,.3,.62,.38,.55,.28,.46][j]*mix(.25,1,o),skin:.72*mix(.2,1,o),pants:.2*mix(.5,1,o),shoe:.8*mix(.2,1,o),hair:[.1,.2,.08,.1,.16,.06,.22][j]}});if(j==3&&st<1){p.tilt=mix(.3,0,st);p.hd=[0,mix(-11,-15,st)];p.y+=mix(3,0,st);p.arms=[[[-7,mix(13,11,st)],[mix(-4,1,st),mix(24,14,st)]],[[6,12],[4,25]]]}fig(c,p,1.2,1,.35+.65*o);if(j!=3||st>.3)forkmic(c,xs(j)-9.5*s,402-77*s,4.2*s,0,mix(.25,1,o))}},rp);
 glow(540,60,1100,'255,190,100',.18*sm(44.9,46.5,u));
 if(u>45)L(c=>{for(let i=0;i<16;i++){const q=(u*.35+rnd(i))%1;note(c,20+rnd(i+4)*235,300-q*190,.6,i%2,G(1,Math.sin(q*PI)*.8),Math.sin(u*2+i)*.3)}},P.gold);
 cap(u,43.0,43.94,380,[[[43.02,'Істеп','s',170],[43.26,'көру','i',190]],[[43.46,'керек.','b',250]]]);
 cap(u,43.96,46.3,390,[[[43.98,'Онша емес','s',130],[44.4,'әнші','i',150]],[[44.6,'болсаң да,','s',130]],[[45.32,'ондайлар','s',130],[45.72,'көп','b',170]],[[45.94,'болып жүр ғой.','s',120]]]);
 cap(u,46.32,48.32,390,[[[46.34,'Солардың','s',160]],[[47.3,'қатарында','i',210]],[[47.92,'жүреміз.','b',200]]])}
const fin=51.5;
function V14(u){const a=u-48.35,rp=P.gold,z=1+.03*a;
 L(c=>{cam(c,z,135,260);c.fillStyle=vg(c,-20,420,[[0,.12],[.6,.5],[1,.85]]);c.fillRect(-40,-40,360,560);disc(c,135,300,150,rg(c,135,300,150,[[0,1],[.5,.8,.6],[1,.5,0]]));for(let i=0;i<8;i++)cone(c,i*38,-30,135+(i-3.5)*50+Math.sin(u*2.4+i)*26,420,2,16,.3);c.fillStyle=G(.3);c.fillRect(-40,392,360,120)},rp);
 L(c=>{cam(c,z,135,260);const j=Math.abs(Math.sin(u*5))*3;fig(c,{x:135,y:392-43*1.35-j,s:1.35,v:'front',mouth:.5,eyes:'closed',hd:[0,-15.5],tilt:-.05,arms:[[[-10,-5],[-15,-25]],[[10,-5],[15,-25]]]},1.4,1,1);forkmic(c,169,219-j,7,.1,.42);star(c,102,247-j,9,G(1),Math.sin(u*3)*.3,.5)},rp);
 L(c=>{for(let i=0;i<70;i++){const y=((rnd(i)*520+a*(60+60*rnd(i+1)))%520)-20,w=Math.abs(Math.cos(a*5+i))*4+.6;c.save();c.translate(rnd(i+9)*W+Math.sin(a*2+i)*7,y);c.rotate(a*2+i);c.fillStyle=G(.55+.45*rnd(i+2));c.fillRect(-w/2,-1.5,w,3);c.restore()}plane(c,mix(-30,310,cl(a/3)),mix(250,90,cl(a/3))+Math.sin(a*4)*5,1,-.45)},P.dusk);
 L(c=>{for(let r=0;r<2;r++)for(let i=0;i<10;i++){const x=i*30+(r?0:15)-2,cl_=Math.abs(Math.sin(u*11+i*1.3+r)),y=430+r*24+rnd(i+r*9)*12;disc(c,x,y+14,11,G(.1-.06*r),13);for(const s of[-1,1]){const hx_=x+s*(1.5+cl_*6);line(c,[[x+s*11,y+34],[x+s*12,y+6],[hx_,y-13]],6.4,G(.08-.05*r));line(c,[[hx_,y-13],[hx_-s*.6,y-23]],6.4,G(.09-.05*r));}line(c,[[x-8,y+4],[x-3,y+1],[x+3,y+1],[x+8,y+4]],1,G(.45-r*.2))}},rp);
 glow(540,1100,1000,'255,190,90',.22);
 cap(u,48.36,49.38,330,[[[48.4,'Молодец!','b',230]]]);cap(u,49.4,49.9,330,[[[49.42,'Молодец!','bi',230]]]);cap(u,49.9,53,330,[[[49.94,'Конечно,','s',150]],[[50.08,'шапалақтайық!','i',210]]])}
const SC=[[-.45,V1],[4.95,V2],[6.78,V3],[9.46,V4],[11.93,V5],[13.3,V6],[16.1,V6b],[19.15,V7],[25.25,V8],[26.42,V9],[29.72,V10],[32.8,V11],[38.66,V12],[43,V13],[48.35,V14]];
let GR;function grain(k){if(!GR){GR=mk(256,256);const d=GR.createImageData(256,256);for(let i=0;i<d.data.length;i+=4){const v=rnd(i)*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=16}GR.putImageData(d,0,0)}X.save();X.globalCompositeOperation='overlay';X.translate(-(rnd(k)*256|0),-(rnd(k+.5)*256|0));X.fillStyle=X.createPattern(GR.canvas,'repeat');X.fillRect(0,0,1400,2300);X.restore();const g=X.createRadialGradient(540,960,620,540,960,1180);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.42)');X.fillStyle=g;X.fillRect(0,0,1080,1920)}
async function shot(k){await ready;const t=k/30,u=t-O;X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.filter='none';X.fillStyle='#000';X.fillRect(0,0,1080,1920);
 if(t<4.68)await intro(t);
 if(t>=4.55){const s=SC.reduce((p,q)=>u>=q[0]-1e-6?q:p,SC[0]);
  if(t<4.68){pz.clearRect(0,0,1080,1920);pz.drawImage(cv,0,0);V1(u);const a=mk(1080,1920);a.drawImage(cv,0,0);X.drawImage(pz.canvas,0,0);const kk=(t-4.53)/.15;for(let y=0;y<1920;y+=40)for(let x=0;x<1080;x+=40)if(rnd(x*.013+y*.37)<kk)X.drawImage(a.canvas,x,y,40,40,x,y,40,40)}else s[1](u);
  for(const q of SC){if(q[0]<0)continue;const d=u-q[0];const paper=q[1]==V3||q[1]==V5;const col=paper?'#efeadf':q[1]==V9||q[1]==V14?'#ffe9b8':'#050508';if(d>=-.1&&d<0)dissolve((d+.1)/.1*.75,col,60,q[0]);else if(d>=0&&d<.17)dissolve((1-d/.17)*.75,col,60,q[0])}}
 grain(k);const fo=sm(END-1.0,END-.15,t);if(fo>0){X.fillStyle=`rgba(0,0,0,${fo})`;X.fillRect(0,0,1080,1920)}
 return cv.toDataURL('image/jpeg',.93).split(',')[1]}
