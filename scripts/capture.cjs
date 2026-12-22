// node capture.cjs letter.html staging [--proof] [--png]
const {chromium}=require("playwright-core"), fs=require("fs"), path=require("path");
const args=process.argv.slice(2), dir=path.resolve(args[1]), proof=args.includes('--proof'), png=args.includes('--png');
fs.mkdirSync(dir,{recursive:true});
const id=n=>String(n).padStart(2,'0');
(async()=>{
const options={headless:true};
if(process.env.BROWSER_PATH) options.executablePath=process.env.BROWSER_PATH;
else if(process.platform==='win32'&&fs.existsSync('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'))options.channel='msedge';
const b=await chromium.launch(options);
try{
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
const errs=[];p.on('pageerror',e=>errs.push(String(e)));
await p.route(/^https?:/,r=>r.abort());
await p.goto(require('url').pathToFileURL(path.resolve(args[0])).href);
await p.addStyleTag({content:'nav,#note{display:none!important}#env{width:88vw!important}#reader{padding:90px 18px!important;animation:none!important;background:none!important}#sheet{transform:scale(1.16)!important}#holder{margin:0!important;width:1044px!important;height:1740px!important}#sky{object-position:65% 88%}body{overflow:hidden}'})
await p.evaluate(async()=>{window.exporting=true;await Promise.all(Array.from(document.fonts,f=>f.load()));await document.fonts.ready})
const snap=async name=>p.screenshot({path:path.join(dir,name+'.jpg'),type:'jpeg',quality:97});
await snap('cover');
if(!proof){
 await p.evaluate(()=>{void intro.offsetWidth;intro.classList.add('opening');void intro.offsetWidth;window.anims=document.getAnimations();for(const a of anims){a.pause();a.currentTime=0}})
 for(let i=0;i<=38;i++){
  await p.evaluate(t=>{for(const a of anims)a.currentTime=t},i*40)
  await snap('open'+id(i))
 }
}
let count=await p.evaluate(()=>{intro.hidden=true;reader.hidden=false;return pages.length})
let records=[]
for(let i=0;i<count;i++){
 const v=await p.evaluate(async i=>{
 render(i,false);await Promise.all(Array.from($('text').querySelectorAll('img'),a=>a.decode()));await document.fonts.ready;fit()
 let a=$('text'),clone=a.cloneNode(true);clone.querySelectorAll('figure').forEach(u=>u.remove())
 let overflow=Array.from(a.querySelectorAll('p,h1,pre,figure,blockquote')).some(t=>t.scrollWidth>t.offsetWidth+4);
 return {no:i+1,height:a.offsetHeight,font:parseFloat(a.style.fontSize),length:a.textContent.length,text:clone.textContent,overflow}
 },i)
 console.log(v.no,v.height,v.font,v.overflow?'overflow':'')
 if(v.height>1135||v.overflow)errs.push('Page '+(i+1)+' too full')
 await snap('p'+id(i+1));records.push(v)
}
fs.writeFileSync(path.join(dir,'pages.json'),JSON.stringify(records))
if(errs.length)throw Error(errs.join('\n'))
if(png){
 const hd=await b.newPage({viewport:{width:900,height:1500},deviceScaleFactor:2})
 await hd.route(/^https?:/,r=>r.abort())
 await hd.goto(require('url').pathToFileURL(path.resolve(args[0])).href)
 await hd.addStyleTag({content:'nav,#intro{display:none!important}#reader{padding:0!important;animation:none!important}#sheet{transform:none!important}#holder{margin:0!important;width:900px!important;height:1500px!important}'})
 await hd.evaluate(async()=>{window.exporting=true;reader.hidden=false;await Promise.all(Array.from(document.fonts,f=>f.load()))})
 fs.mkdirSync(path.join(dir,'sheets'),{recursive:true})
 for(let i=0;i<count;i++){
 await hd.evaluate(async n=>{render(n,false);await Promise.all(Array.from($('text').querySelectorAll('img'),e=>e.decode()));fit()},i)
 await hd.screenshot({path:path.join(dir,'sheets',id(i+1)+'.png')})
 }
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

