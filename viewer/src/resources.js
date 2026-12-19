// The offline, single-file and HTTP editions all read identical gzip payloads.
export const thumbnail=key=>window.PICS?.[key]??('assets/'+key+'.webp');
const jobs=new Map();
const mime=name=>name.endsWith('.glb')?'model/gltf-binary':name.endsWith('.json')?'application/json':'application/octet-stream';
function unpack(data){
 if(!window.DecompressionStream)throw Error('当前浏览器不支持解压，请使用新版 Chrome、Edge 或 Firefox。');
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(data):fromChunks(data);
 const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
 return new Response(stream).blob();
}
function fromChunks(str){
 const parts=[],limit=262144;
 for(let i=0;i<str.length;i+=limit){
  const s=atob(str.slice(i,i+limit)),p=new Uint8Array(s.length);
  for(let j=0;j<s.length;j++)p[j]=s.charCodeAt(j);
  parts.push(p);
 }
 return new Blob(parts);
}
window.receiveCampusAsset=(name,data)=>{
 const job=jobs.get(name);if(!job)return;
 jobs.delete(name);job.script.remove();
 Promise.resolve().then(()=>unpack(data)).then(job.resolve,job.reject);
};
function packed(name){
 if(window.PACKS?.[name])return unpack(window.PACKS[name]);
 if(!/^[A-Za-z0-9_]+\.(glb|hdr|bin|json)$/.test(name))throw new Error('未知资源名称');
 if(jobs.has(name))return jobs.get(name).pending;
 const job={script:document.createElement('script')};jobs.set(name,job);
 job.pending=new Promise((resolve,reject)=>{
  Object.assign(job,{resolve,reject});
  job.script.src='packs/'+name+'.js';job.script.async=true;
  job.script.onerror=()=>{jobs.delete(name);job.script.remove();reject(Error('缺少离线数据 '+name))};
  document.head.append(job.script);
 });
 return job.pending;
}
export async function readLocal(name,format='json'){
 const v=await packed(name);
 return format==='json'?JSON.parse(await v.text()):v.arrayBuffer();
}
export async function readAsset(loader,name){
 const b=await packed(name);
 const url=URL.createObjectURL(b.slice(0,b.size,mime(name)));
 try{return await loader.loadAsync(url)}
 finally{URL.revokeObjectURL(url)}
}
