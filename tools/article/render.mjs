// Renders the article pictures and the turning recording from docs/model.glb. Needs Google Chrome, node with the `ws` package, and docs/ served on localhost:8420.
// usage: node tools/article/render.mjs OUT_DIR   -> OUT_DIR/at.json (label anchor points), OUT_DIR/frames/*.jpg; writes docs/img/{hero,exploded,candle}.webp
import WebSocket from'ws';import{spawn}from'child_process';import fs from'fs';import path from'path';import{fileURLToPath}from'url';
const A=path.dirname(fileURLToPath(import.meta.url)),DOCS=path.resolve(A,'../../docs'),OUT=path.resolve(process.argv[2]);fs.mkdirSync(OUT+'/frames',{recursive:true});fs.copyFileSync(A+'/render.html',DOCS+'/_r.html');
const ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--use-angle=metal','--remote-debugging-port=9379','--user-data-dir='+OUT+'/chrome','--no-first-run','about:blank'],{stdio:'ignore'});const z=ms=>new Promise(r=>setTimeout(r,ms));let t;for(let i=0;i<40&&!t;i++){await z(300);try{t=(await(await fetch('http://127.0.0.1:9379/json')).json()).find(x=>x.type==='page')}catch{}}
const ws=new WebSocket(t.webSocketDebuggerUrl,{maxPayload:2e8});await new Promise(r=>ws.on('open',r));let id=0;const w={};ws.on('message',m=>{m=JSON.parse(m);if(w[m.id])w[m.id](m.result||m.error);if(m.method==='Runtime.exceptionThrown')console.log('EXC',JSON.stringify(m.params.exceptionDetails).slice(0,600))});
const c=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))}),ev=async x=>(await c('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true})).result?.value;
await c('Runtime.enable');await c('Page.enable');await c('Page.navigate',{url:'http://localhost:8420/_r.html'});for(let i=0;i<80&&!await ev('window.ready');i++)await z(300);
const base=['case','lid','bar','knob','dot','plate','pedestal','ring1','ring2','beads'];      // the optional jacket (jfront, jback) is left out
const F={hero:{w:1100,h:1900,dir:[-.62,.42,1],show:base,persp:16},
exploded:{w:1500,h:1700,dir:[-.75,.5,1],show:['case','lid','bar','knob','dot','plate','pedestal','ring1','ring2','motor','screws','driver','led','xiao','pot','nut'],
 off:{lid:[0,0,128],motor:[0,0,106],screws:[0,0,84],pedestal:[0,0,150],ring1:[0,0,166],ring2:[0,0,174],driver:[0,0,72],led:[0,0,72],xiao:[0,0,72],knob:[0,-104,0],dot:[0,-116,0],bar:[0,-46,-4],plate:[-34,0,0],pot:[0,0,76],nut:[0,-22,0]}},
candle:{w:700,h:1900,dir:[0,.1,1],show:['beads'],pad:1.02}};
const at={};for(const[k,o]of Object.entries(F)){const q=await ev(`shot(${JSON.stringify(o)})`);fs.writeFileSync(DOCS+'/img/'+k+'.webp',Buffer.from(q.url.split(',')[1],'base64'));at[k]=q.at}fs.writeFileSync(OUT+'/at.json',JSON.stringify(at));console.log(JSON.stringify(at));
const N=300;await ev(`shot(${JSON.stringify({w:720,h:900,dir:[-.62,.42,1],show:base,persp:16,pad:1.08})})`);for(let i=0;i<N;i++)fs.writeFileSync(`${OUT}/frames/${String(i).padStart(4,'0')}.jpg`,Buffer.from((await ev(`frame(${i},${N})`)).split(',')[1],'base64'));console.log('frames',N);
fs.unlinkSync(DOCS+'/_r.html');ch.kill();process.exit()
