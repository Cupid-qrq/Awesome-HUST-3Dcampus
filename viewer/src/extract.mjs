// Copy a single architectural object and just its own buffer views into a
// self-contained glTF 2.0 file. All positions are in metres around the local pad.
// The ENU offset is embedded, so the model can be restored to campus space.
const MAGIC=0x46546c67,JSON_TYPE=0x4e4f534a,BIN_TYPE=0x004e4942;
const align=n=>(n+3)&~3;
export function openLayer(buffer){
 const bytes=buffer instanceof Uint8Array?buffer:new Uint8Array(buffer);
 const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 const read=n=>view.getUint32(n,true),size=read(12);
 if(read(0)!==MAGIC||read(4)!==2||read(8)!==bytes.length||read(16)!==JSON_TYPE||read(size+24)!==BIN_TYPE)throw Error('Invalid GLB layer');
 const doc=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+size)));
 return {doc,bin:bytes.subarray(size+28)};
}
export function extract(layer,p){
 const src=layer.doc,bytes=layer.bin;
 const node=src.nodes.find(n=>n.extras?.feature===p.id);
 if(!node||!Number.isInteger(node.mesh))throw Error('未找到建筑网格 '+p.id);
 if(node.matrix||node.scale||node.rotation||node.translation)throw Error('不支持的外部变换');
 const x=p.x,y=p.y,z=p.id==='gate'?38.15:p.ground;
 const offset=[x,z,-y];
 if(!offset.every(Number.isFinite))throw Error('缺失建筑定位数据');
 const dst={asset:{...src.asset,copyright:'Map data © OpenStreetMap contributors (ODbL). GBA, Zhu et al., CC BY-NC 4.0. See viewer/credits.html.'},
  scene:0,scenes:[{name:p.title,nodes:[0]}],nodes:[{name:node.name,mesh:0,
   extras:{...node.extras,originENU:[x,y,z],translationToCampusGLTF:offset,unit:'metre',projection:'WGS84 / AEQD 114.417E 30.517N'}}],
  meshes:[],buffers:[],bufferViews:[],accessors:[],materials:[],textures:[],images:[],samplers:[]};
 const remap={},parts=[];
 let length=0,maxDelta=0,triangles=0;
 function take(type,index,change){
  if(!Number.isInteger(index)||!src[type]?.[index])throw Error('GLB resource missing '+type);
  const memo=remap[type]||(remap[type]=new Map());
  if(memo.has(index))return memo.get(index);
  const draft=structuredClone(src[type][index]);
  if(change)change(draft);
  const key=dst[type].push(draft)-1;memo.set(index,key);return key;
 }
 function block(id,position){
  return take('bufferViews',id,b=>{
   const start=b.byteOffset||0;
   const data=bytes.slice(start,start+b.byteLength);
   b.buffer=0;b.byteOffset=length;
   if(position){
    if(position.componentType!==5126||position.type!=='VEC3'||b.byteStride)throw Error('Invalid positions');
    const at=position.byteOffset||0;
    const vertices=new Float32Array(data.buffer,data.byteOffset+at,position.count*3);
    const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
    for(let i=0;i<vertices.length;i++){
     const j=i%3,v=vertices[i];
     vertices[i]=v-offset[j];
     min[j]=Math.min(min[j],vertices[i]);max[j]=Math.max(max[j],vertices[i]);
     maxDelta=Math.max(maxDelta,Math.abs(vertices[i]+offset[j]-v));
    }
    position.min=min;position.max=max;
   }
   parts.push([length,data]);length+=align(data.length);
  });
 }
 function acc(id,position=false){
  return take('accessors',id,a=>{a.bufferView=block(a.bufferView,position?a:null)});
 }
 function texture(item){
  if(!item)return;
  item.index=take('textures',item.index,t=>{
   if(t.sampler!==undefined)t.sampler=take('samplers',t.sampler);
   t.source=take('images',t.source,img=>{img.bufferView=block(img.bufferView)});
  });
 }
 take('meshes',node.mesh,mesh=>{
  for(const pr of mesh.primitives){
   for(const [k,ref]of Object.entries(pr.attributes))pr.attributes[k]=acc(ref,k==='POSITION');
   triangles+=src.accessors[pr.indices].count/3;
   pr.indices=acc(pr.indices);
   pr.material=take('materials',pr.material,m=>{
    texture(m.pbrMetallicRoughness?.baseColorTexture);
    texture(m.pbrMetallicRoughness?.metallicRoughnessTexture);
    texture(m.normalTexture);texture(m.emissiveTexture);texture(m.occlusionTexture);
   });
  }
 });
 for(const key of ['textures','images','samplers'])if(!dst[key].length)delete dst[key];
 dst.buffers=[{byteLength:length}];
 const json=new TextEncoder().encode(JSON.stringify(dst)),n=align(json.length),base=n+28;
 const output=new Uint8Array(base+length),view=new DataView(output.buffer);
 const write=(start,val)=>view.setUint32(start,val,true);
 write(0,MAGIC);write(4,2);write(8,output.length);write(12,n);write(16,JSON_TYPE);
 output.fill(32,20,20+n);output.set(json,20);
 write(n+20,length);write(n+24,BIN_TYPE);
 for(const [at,data]of parts)output.set(data,base+at);
 return {bytes:output,triangles,offset,maxDelta,images:dst.images?.length||0};
}
