// Serves the repo and three.js, runs a page function, saves a PNG. Used by the contact-sheet scripts.
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const ROOT=path.resolve(__dirname,'../..'),THREE_DIR=process.env.THREE_DIR;
const mime={'.html':'text/html','.js':'text/javascript','.json':'application/json','.png':'image/png'};
module.exports=async function(jobs){const srv=http.createServer((q,s)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/three/')?path.join(THREE_DIR,u.slice(7)):u.startsWith('/data/')?path.join(process.env.DATA_DIR,u.slice(6)):path.join(ROOT,u);fs.readFile(f,(e,d)=>{s.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});s.end(e?'':d)})}).listen(0);
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h}});p.on('console',m=>{const t=m.text();if(!/GPU stall|Multiple instances/.test(t))console.log('[page]',t)});p.on('pageerror',e=>console.log('[error]',e.message));await p.goto(`http://localhost:${srv.address().port}/tools/preview/viewer.html`);await p.waitForFunction('window.ready');const u=await p.evaluate(j.fn,j.arg);if(j.views)u.forEach((d,i)=>fs.writeFileSync(j.out(j.views[i]),Buffer.from(d.split(',')[1],'base64')));else await p.screenshot({path:j.out});await p.close();console.log('wrote',j.out)}
 await b.close();srv.close()};
