// node render.js <папка кадров> <папка src с f/*.jpg и h/*.png> all|<секунды...>   (30 к/с)
const{chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');const[,,out,src,...a]=process.argv;fs.mkdirSync(out,{recursive:true});
const TOT=1881,ks=a[0]=='all'?[...Array(TOT).keys()].filter(k=>!fs.existsSync(`${out}/${String(k).padStart(4,'0')}.jpg`)):a.map(x=>Math.round(x*30)),N=Math.min(4,ks.length);
(async()=>{const mt={js:'text/javascript',html:'text/html',woff2:'font/woff2',jpg:'image/jpeg',png:'image/png'};
const sv=http.createServer((q,r)=>{const u=q.url.slice(1)||'index.html',f=u.startsWith('src/')?path.join(src,path.normalize(u.slice(4))):path.join(__dirname,path.basename(u));const g=fs.existsSync(f)?f:path.join(__dirname,"../dream_reel",path.basename(u));fs.readFile(g,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',mt[f.split('.').pop()]||'');r.end(d)})}).listen(0);
const b=await chromium.launch();let n=0;await Promise.all([...Array(N)].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`http://127.0.0.1:${sv.address().port}/index.html`);await p.evaluate(()=>ready);
while(n<ks.length){const k=ks[n++];fs.writeFileSync(`${out}/${String(k).padStart(4,'0')}.jpg`,Buffer.from(await p.evaluate(k=>shot(k),k),'base64'))}}));await b.close();sv.close()})();
