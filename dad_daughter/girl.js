// Рисует части дочки (SVG -> PNG 700x1100, точка опоры 350,1060). node girl.js <outdir>
const {chromium}=require('playwright'),fs=require('fs');const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const L='#33221f',defs=`<defs>
<filter id="tx" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="4" seed="4" result="n"/><feColorMatrix in="n" values="0 0 0 0 .3  0 0 0 0 .13  0 0 0 0 .06  1.5 0 0 0 -.55" result="d"/><feComposite in="d" in2="SourceAlpha" operator="in" result="d2"/><feComponentTransfer in="d2" result="d3"><feFuncA type="linear" slope=".34"/></feComponentTransfer><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="d3"/></feMerge></filter>
<filter id="b" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="14"/></filter><filter id="b2" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="5"/></filter>
<linearGradient id="coat" x1="0" x2="1"><stop offset="0" stop-color="#8f2f28"/><stop offset=".35" stop-color="#b8443a"/><stop offset="1" stop-color="#a93a31"/></linearGradient>
<linearGradient id="slv" x1="0" x2="1"><stop offset="0" stop-color="#94322a"/><stop offset=".5" stop-color="#bb483d"/><stop offset="1" stop-color="#a0372f"/></linearGradient>
<radialGradient id="ber" cx=".55" cy=".3" r=".8"><stop offset="0" stop-color="#fbeedd"/><stop offset=".7" stop-color="#ecd9c2"/><stop offset="1" stop-color="#c9ae94"/></radialGradient>
<linearGradient id="skin" x1="0" x2="1"><stop offset="0" stop-color="#f0b48c"/><stop offset="1" stop-color="#fbcfa9"/></linearGradient></defs>`;
const P=(d,f,w=5,x='')=>`<path d="${d}" fill="${f}" stroke="${w?L:'none'}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const ln=(d,w=4,c=L,o=.8)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" opacity="${o}"/>`;
const T=s=>`<g filter="url(#tx)">${s}</g>`;
const leg=dk=>T(P('M322 840L320 960L384 960L382 840Z',dk?'#40353a':'#4d4147')+
 P('M314 968C312 1000 306 1030 308 1052C330 1062 420 1062 440 1054C444 1028 420 1010 392 1002L390 968Z',dk?'#6f4030':'#87503a')+ln('M308 1046C350 1054 400 1054 440 1046',5,'#4a2a20')+
 P('M302 940C300 925 320 922 332 926C345 918 362 920 372 926C388 920 404 930 400 946C410 958 402 978 388 976C372 984 352 980 340 978C322 984 300 976 302 960Z','#f0e0cb',4));
const body=T(P('M286 452C262 520 236 700 214 868C290 898 410 902 492 874C484 720 462 540 424 452Z','url(#coat)',5)+
 `<path d="M214 868C225 780 240 690 262 580C270 700 262 800 270 886Z" fill="#6d211c" opacity=".35" filter="url(#b2)"/>`+
 ln('M418 500C440 620 450 750 452 884',4)+ln('M222 838C300 866 400 870 488 846',3,L,.45)+
 [560,640,720].map((y,i)=>`<circle cx="${405+i*7}" cy="${y}" r="13" fill="#6e2620" stroke="${L}" stroke-width="3"/><circle cx="${402+i*7}" cy="${y-4}" r="4" fill="#c96a5c"/>`).join('')+
 P('M322 744L368 706L380 720L334 760Z','#a63a31',3)+
 P('M276 462C268 500 282 528 318 534C356 538 384 520 392 500C404 522 432 524 444 500C446 476 434 458 420 448L300 446Z','#f3e4d0',4)+ln('M392 500L394 470',3));
const arm=T(P('M318 492C290 510 280 600 276 690L352 696C362 620 372 540 362 506C354 486 334 484 318 492Z','url(#slv)',5)+ln('M277 672L352 678',3,L,.5)+
 P('M284 694C276 730 276 772 300 782C326 790 346 776 346 744C362 742 366 722 352 712L346 696Z','#f3e4d0',4));
// arms folded over a folded scarf
const hold=T(P('M392 540C430 528 480 532 500 548C506 610 508 680 502 742L398 746C388 680 384 600 392 540Z','#f6e8d6',4)+ln('M404 580C440 570 480 572 500 580',3,L,.35)+ln('M420 600L424 742M446 598L450 742M474 598L477 742',3,L,.3)+
 [404,420,436,452,468,484,498].map(x=>ln(`M${x} 744L${x-1} 768`,5,'#ead6be',1)).join('')+
 P('M318 496C284 520 278 590 296 640C312 668 380 662 432 636L418 566C392 580 372 584 362 576C370 548 368 510 356 496C344 486 330 488 318 496Z','url(#slv)',5)+
 P('M416 566C440 548 482 548 492 576C498 606 474 634 434 640Z','#f3e4d0',4)+ln('M452 560C462 566 468 574 466 584',3));
const braid=T(P('M262 392C226 400 214 440 226 470C206 500 214 540 236 556C228 584 238 606 254 620C274 604 282 580 272 556C292 536 292 500 276 474C296 450 296 410 284 392Z','#2b2424',4)+
 ln('M228 470C244 484 262 484 276 474',3,'#6b5a58',.8)+ln('M236 556C248 564 262 564 272 556',3,'#6b5a58',.8)+ln('M246 410C240 430 244 450 252 462M244 500C240 520 246 536 254 546',3,'#6b5a58',.7)+
 P('M232 560C222 548 210 560 214 574C222 582 238 578 252 570C266 580 284 580 288 568C288 552 270 550 252 566Z','#c74d42',3));
function head(e){const open=e.eye=='open',up=e.eye=='up',sad=e.sad;
 const eye=(x,y,s)=>e.eye=='closed'?ln(`M${x-15*s} ${y}C${x-7*s} ${y+11} ${x+7*s} ${y+11} ${x+15*s} ${y-1}`,6,L,1):
  `<ellipse cx="${x}" cy="${y}" rx="${12*s}" ry="17" fill="#241a18"/><circle cx="${x+4*s}" cy="${y-(up?10:6)}" r="${5*s}" fill="#fff"/>`+ln(`M${x-15*s} ${y-12}C${x-8*s} ${y-22} ${x+8*s} ${y-22} ${x+13*s} ${y-14}`,5,L,1);
 return T(P('M250 250C214 330 226 410 262 432C330 452 420 440 440 380L440 200Z','#2b2424',4))+
 `<g>`+P('M300 210C286 300 290 400 340 438C376 462 440 462 474 436C496 418 502 396 503 380C510 374 508 364 505 358C522 352 528 338 516 326C506 314 506 296 506 270C506 230 480 190 440 180Z','url(#skin)',4.5)+
 `<ellipse cx="408" cy="372" rx="36" ry="26" fill="#ee7f6c" opacity=".6" filter="url(#b)"/><ellipse cx="488" cy="374" rx="12" ry="18" fill="#ee7f6c" opacity=".35" filter="url(#b2)"/>`+
 eye(434,322,1)+eye(490,320,.72)+
 (sad?ln('M412 288C424 278 436 272 450 272',6)+ln('M480 270C490 272 498 278 504 286',5):ln('M414 280C424 270 440 270 450 276',6)+ln('M480 274C488 268 496 270 502 276',5))+
 (sad?ln('M456 408C466 400 480 400 490 406',5,'#8a3a32',1):e.eye=='closed'?ln('M448 396C460 410 480 412 494 398',5,'#8a3a32',1):`<path d="M448 392C458 416 484 418 495 394C480 400 464 400 448 392Z" fill="#a2443b" stroke="#6d2b26" stroke-width="3"/>`)+
 (e.tear?`<path d="M424 340C414 358 416 368 424 369C433 368 433 356 424 340Z" fill="#dff1ff" stroke="#8fb6d6" stroke-width="2"/>`:'')+`</g>`+
 T(P('M306 322C284 318 276 344 290 364C300 378 318 374 320 360Z','#f3b78f',4)+ln('M296 338C304 340 308 350 306 360',3,'#a8553f'))+
 T(P('M262 230C250 320 268 380 290 400C300 380 288 330 306 322C318 320 330 300 334 276C352 290 376 282 388 262C400 280 424 276 434 258C446 270 470 268 478 254C490 262 502 262 508 252C500 190 440 150 370 150C310 150 270 190 262 230Z','#2b2424',4)+
 ln('M330 200C322 236 322 260 332 276M380 190C378 220 380 246 388 262M428 192C428 220 430 244 434 258M290 240C280 290 280 330 286 370',3,'#6b5a58',.8))+
 T(P('M232 268C190 236 196 160 262 108C330 58 452 62 502 128C532 170 524 214 506 226C450 196 330 206 270 262C256 274 242 276 232 268Z','url(#ber)',5)+ln('M240 262C300 200 430 172 510 206',4,L,.5)+ln('M286 116C270 150 262 190 262 226M380 76C376 110 372 150 374 184',3,'#a88c74',.45)+P('M338 82C326 66 336 48 354 50C372 52 374 72 362 80Z','#f3e4d0',4))}
const sleeve=T(P('M310 480C286 500 280 640 286 760L366 760C374 640 372 520 356 490C344 474 324 472 310 480Z','#4a5a3c',5)+P('M290 760C280 800 286 850 316 858C350 862 370 830 364 760Z','#f3e4d0',4));
const knee=T(P('M330 960C300 960 240 1000 150 1002L140 1052L400 1056C420 1010 400 960 330 960Z','#6b5346',5)+P('M160 996L96 990C70 1000 50 1010 44 1058L70 1062C90 1050 110 1056 160 1056Z','#a4501f',5));
const parts={sleeve,knee,legF:leg(1),legN:leg(0),body,arm,hold,braid,smile:head({eye:'open'}),sad:head({eye:'open',sad:1}),closed:head({eye:'closed'}),sadclosed:head({eye:'closed',sad:1}),cry:head({eye:'closed',sad:1,tear:1}),up:head({eye:'up',sad:1,tear:1}),upsmile:head({eye:'up'})};
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:700,height:1100}});
for(const k in parts){await p.setContent(`<body style="margin:0;background:transparent"><svg width="700" height="1100">${defs}${parts[k]}</svg>`);await p.screenshot({path:`${out}/${k}.png`,omitBackground:true})}
await b.close()})();
