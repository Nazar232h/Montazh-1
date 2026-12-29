const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
// node render.js <out> <scale> <N> <fps> <part/parts | t1,t2,..>
const [,,out,sc='1',N='5',fps='30',sel='0/1']=process.argv;fs.mkdirSync(out,{recursive:true});
(async()=>{const srv=http.createServer((q,r)=>{try{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));r.setHeader('content-type',f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream');r.end(fs.readFileSync(f))}catch{r.statusCode=404;r.end()}}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('console',m=>/GPU stall|swiftshader/i.test(m.text())||console.log('>',m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,500)));
await p.goto(`http://localhost:${srv.address().port}/shell.html`);await p.evaluate(s=>boot(s),+sc);
let L=[];if(sel.includes('/')){const[a,n]=sel.split('/').map(Number),T=Math.round(25*fps);for(let i=Math.floor(T*a/n);i<Math.floor(T*(a+1)/n);i++)L.push([i/fps,String(i).padStart(5,'0')]);}else L=sel.split(',').map(t=>[+t,'t'+(+t).toFixed(2).padStart(5,'0')]);
const t0=Date.now();for(const[t,n]of L){const f=`${out}/${n}.jpg`;if(sel.includes('/')&&fs.existsSync(f))continue;const d=await p.evaluate(([t,N,f])=>{frame(t,N,.55,f);return grab()},[t,+N,+fps]);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));}
console.log(L.length,'кадров',((Date.now()-t0)/L.length|0)+'мс/кадр');await b.close();srv.close();})();
