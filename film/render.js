// node render.js OUTDIR [frame,frame,...]   (no list = all 720 frames)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const list=process.argv[3]?process.argv[3].split(',').map(Number):[...Array(720).keys()];
const b=await chromium.launch();let n=0;
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.join(__dirname,'index.html'));
while(n<list.length){const f=list[n++];const d=await p.evaluate(f=>{renderFrame(f);return document.getElementById('c').toDataURL('image/jpeg',.97)},f);fs.writeFileSync(path.join(out,String(f).padStart(4,'0')+'.jpg'),Buffer.from(d.split(',')[1],'base64'))}}));
await b.close()})();
