// Embed only used Fontsource unicode-range shards, with original notices.
const fs=require("fs"),path=require("path");
const doc=JSON.parse(fs.readFileSync(process.argv[2],"utf8").replace(/^\uFEFF/,""));
const css=[];
for(const [face,pkg,s] of [
 ['Ma','ma-shan-zheng',doc.title+doc.to+doc.salute+doc.pages.flat().map(o=>o.title||"").join("")],
 ['Wen','lxgw-wenkai-tc',JSON.stringify(doc)+"收起轻触火漆，拆开信封再读"]]){
 const root=path.dirname(require.resolve('@fontsource/'+pkg+'/400.css'));
 const read=f=>fs.readFileSync(path.join(root,f),"utf8");
 const points=new Set(Array.from(s,c=>c.codePointAt(0)));
 css.push('/*'+read('LICENSE')+'*/');
 for(const m of read('400.css').matchAll(/@font-face\s*{([^}]+)}/g)){
   const ranges=m[1].match(/unicode-range:\s*([^;]+)/i)[1];
   const used=ranges.split(',').some(r=>{
     const [a,b=a]=r.trim().slice(2).split('-').map(x=>parseInt(x,16));
     for(let i=a;i<=b;i++)if(points.has(i))return true;
     return false;
   });
   if(!used)continue;
   const src=m[1].match(/url\(([^)]+\.woff2)\)/)[1];
   const data=fs.readFileSync(path.join(root,src)).toString('base64');
   css.push('@font-face{font-family:'+face+';src:url(data:font/woff2;base64,'+data+') format("woff2");unicode-range:'+ranges+'}');
 }
}
fs.writeFileSync(process.argv[3],css.join('\n'));
