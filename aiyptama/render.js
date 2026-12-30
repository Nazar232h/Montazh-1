// node render.js <папка> all | <секунды...> — 1920x1080, 24 fps; на рывках камеры снимает до 14 подкадров (настоящий смаз)
const{chromium}=require('playwright'),fs=require('fs'),path=require('path');const[,,out,...a]=process.argv,FPS=24,N=436,SH=.6;fs.mkdirSync(out,{recursive:true});
const ks=a[0]=='all'?[...Array(N).keys()]:a.map(t=>Math.round(t*FPS));let i=0;
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});await Promise.all([...Array(Math.min(4,ks.length))].map(async()=>{const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.join(__dirname,'index.html'));await p.evaluate(()=>ready);
 while(i<ks.length){const k=ks[i++],t=k/FPS,v=await p.evaluate(([t,d])=>speed(t,d),[t,SH/FPS]),n=Math.max(1,Math.min(14,Math.ceil(v/11)));
  for(let j=0;j<n;j++){await p.evaluate(([t,tb,m])=>{frame(t,tb,m);return new Promise(r=>requestAnimationFrame(()=>r()))},[t+SH/FPS*j/n,t,n>1?Math.min(9,v/n*.32):0]);await p.screenshot({path:`${out}/${String(k).padStart(4,'0')}_${j}.jpg`,type:'jpeg',quality:95})}}}));await b.close()})();
