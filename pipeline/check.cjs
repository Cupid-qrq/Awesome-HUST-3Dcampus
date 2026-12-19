const fs = require('fs');
const path = require('path');
const v = require('../.work/node_modules/gltf-validator');
async function check(file){
  const b=fs.readFileSync(file);
  const r=await v.validateBytes(new Uint8Array(b.buffer,b.byteOffset,b.byteLength),{uri:path.basename(file),maxIssues:10000});
  let i=r.issues;
  console.log(file, 'errors / warnings / info',i.numErrors,i.numWarnings,i.numInfos);
  const stats=new Map();for(const m of i.messages)stats.set(m.code,(stats.get(m.code)||0)+1);
  console.log(Object.fromEntries(stats),i.messages.filter(m=>m.severity<2).slice(0,2));
  fs.writeFileSync(path.join('.work','check-'+path.basename(file)+'.json'),JSON.stringify(r,null,1));
  if(i.numErrors)process.exitCode=1;
}
(async()=>{const dir='viewer/data';let a=process.argv.slice(2);if(!a.length)a=fs.readdirSync(dir).filter(a=>a.endsWith('.glb')).map(a=>path.join(dir,a));for(const f of a)await check(f)})()
