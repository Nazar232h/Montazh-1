// node render.js <папка> all | <секунды...>   — кадры 1080x1920, 30 fps, в 4 потока
const{chromium}=require('playwright'),fs=require('fs'),path=require('path');const[,,out,...a]=process.argv,FPS=30,N=1068;fs.mkdirSync(out,{recursive:true});
const ks=a[0]=='all'?[...Array(N).keys()]:a.map(t=>Math.round(t*FPS));let i=0;
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});await Promise.all([...Array(Math.min(4,ks.length))].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.join(__dirname,'index.html'));await p.evaluate(()=>ready);
 while(i<ks.length){const k=ks[i++];await p.evaluate(t=>{frame(t);return new Promise(r=>requestAnimationFrame(()=>r()))},k/FPS);await p.screenshot({path:`${out}/${String(k).padStart(4,'0')}.jpg`,type:'jpeg',quality:94})}}));await b.close()})();
