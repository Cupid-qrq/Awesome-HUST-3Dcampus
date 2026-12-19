// Generate the same standalone objects as the browser export button.
import {openLayer,extract} from '../viewer/src/extract.mjs';
import {createRequire} from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require=createRequire(import.meta.url);
const validate=require('../.work/node_modules/gltf-validator');
const src='viewer/data/',stage='.work/library';
fs.mkdirSync(stage,{recursive:true});
const content=JSON.parse(fs.readFileSync(src+'catalog.json','utf8'));
const stats=JSON.parse(fs.readFileSync(src+'meshmetrics.json','utf8'));
const byId=new Map(content.places.map(p=>[p.id,p]));
let report=[];
for(const key of ['buildings','axis','landmarks']){
 // Use Uint8Array, since Buffer.slice can alias an original in-memory GLB.
 const pack=openLayer(new Uint8Array(fs.readFileSync(src+key+'.glb')));
 for(const node of pack.doc.nodes){
  const id=node.extras.feature,p=byId.get(id);
  if(!p)throw Error('No corresponding entry '+id);
  const result=extract(pack,p);
  const {bytes,offset,triangles,maxDelta,images}=result;
  const file=id+'.glb';
  const check=await validate.validateBytes(bytes,{uri:file,maxIssues:50});
  const q=check.issues;
  if(q.numErrors||q.numWarnings)throw Error(file+JSON.stringify(q.messages.slice(0,3)));
  if(stats[id]&&triangles!==stats[id][0])throw Error('Triangle count '+id);
  if(maxDelta>.0001)throw Error('Offset '+id+' '+maxDelta);
  fs.writeFileSync(path.join(stage,file),bytes);
  report.push({id,layer:key,triangles,images,bytes:bytes.length,translation:offset,maxDelta,errors:q.numErrors,warnings:q.numWarnings});
  if(report.length%80===0)console.log('Exported',report.length,Math.round(Date.now()/1000));
 }
}
if(report.length!==638||new Set(report.map(p=>p.id)).size!==638)throw Error('Invalid package count');
const total=report.reduce((s,q)=>s+q.triangles,0);
if(total!==1009136)throw Error('Missing faces '+total);
console.log('OK',report.length,total,Math.max(...report.map(a=>a.maxDelta)));
fs.writeFileSync('.work/checks/building-library.json',JSON.stringify(report,null,1));
