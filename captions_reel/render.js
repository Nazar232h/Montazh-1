// node render.js <workdir with fr/ al/ face.json> <outdir> [frame,frame,...]
const{chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const[,,wd,od,list]=process.argv,N=4;fs.mkdirSync(od,{recursive:true});
const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];const f=u.startsWith('/w/')?path.join(wd,u.slice(3)):path.join(__dirname,u);
  fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':u.endsWith('.html')?'text/html; charset=utf-8':u.endsWith('.js')?'text/javascript; charset=utf-8':'application/octet-stream'});r.end(d)})});
srv.listen(0,'127.0.0.1',async()=>{const u=`http://127.0.0.1:${srv.address().port}/index.html`;
  await Promise.all([...Array(N).keys()].map(async k=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));
    await p.goto(u);const n=await p.evaluate(()=>init());const fr=list?list.split(',').map(Number):[...Array(n).keys()];
    for(let i=k;i<fr.length;i+=N){const s=await p.evaluate(async f=>{await draw(f);return cv.toDataURL('image/jpeg',.95)},fr[i]);
      fs.writeFileSync(path.join(od,String(fr[i]).padStart(5,'0')+'.jpg'),Buffer.from(s.split(',')[1],'base64'))}
    await b.close()}));srv.close()});
