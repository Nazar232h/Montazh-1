// node render.js [кадры через запятую → превью]  |  node render.js all <папка>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const srv=require('http').createServer((q,r)=>fs.readFile(path.join(__dirname,path.normalize(q.url)),(e,d)=>{r.statusCode=e?404:200;r.end(d)})).listen(0,'127.0.0.1');await new Promise(r=>srv.once('listening',r));
 const b=await chromium.launch(),url=`http://127.0.0.1:${srv.address().port}/index.html`;const [,,m,out]=process.argv;fs.mkdirSync(out,{recursive:true});
 const open=async()=>{const p=await b.newPage({viewport:{width:1440,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(url);await p.evaluate(()=>window.ready);return p};
 const fr=m=='all'?[...Array(39*30).keys()]:m.split(',').map(x=>Math.round(+x*30));let q=0;
 await Promise.all([...Array(4)].map(async()=>{const p=await open();while(q<fr.length){const f=fr[q++];const d=await p.evaluate(f=>{frame(f);return document.getElementById('c').toDataURL('image/jpeg',.95)},f);fs.writeFileSync(path.join(out,String(f).padStart(5,'0')+'.jpg'),Buffer.from(d.split(',')[1],'base64'))}}));
 await b.close();srv.close()})().catch(e=>{console.error(e.message);process.exit(1)});
