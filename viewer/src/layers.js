import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {Forest} from './forest.js';
import {readAsset,readLocal} from './resources.js';

const STATIC=['terrain','buildings','water','context','axis','landmarks','gardens','sports','roads','bridges','details','works','extras','meadow'];
const loader=new GLTFLoader();
const loadGL=name=>readAsset(loader,name+'.glb');
const vector=new T.Vector3();
const pov=new T.Frustum(),matrix=new T.Matrix4();
export const CHECKS=[
 ['buildings','校内建筑',['buildings','axis','landmarks']],
 ['forest','树木与灌丛',['forest']],
 ['gardens','亭台与园景',['gardens','extras','meadow','flowers']],
 ['water','湖泊与河道',['water']],
 ['sports','运动场地',['sports']],
 ['road','道路与桥梁',['roads','bridges']],
 ['props','街道设施与车辆',['objects','details']],
 ['life','行人、骑行与跑步者',['life']],
 ['works','校门与建设场地',['works']],
 ['context','周边参照建筑',['context']]
];
function configure(m,name){
 const mat=m.material;
 m.castShadow=!['terrain','water'].includes(name)&&!mat.name.startsWith('Sign_');
 m.receiveShadow=true;
 if(mat.map)mat.map.anisotropy=/^Land_|Sign_|Facade_|Paving|Asphalt/.test(mat.name)?8:4;
}
function feature(t){
 while(t){
  if(t.userData.feature)return t.userData.feature;
  t=t.parent;
 }
 return '';
}
// A second index retains the original GLB primitives for per-building picking.
// The renderer batches identical surfaces. District borders never cut a building.
function batch(gl,name,hitMeshes,signs){
 const obj=new T.Group(),bins=new Map();
 obj.name=name;gl.scene.updateMatrixWorld(true);
 gl.scene.traverse(m=>{
  if(!m.isMesh)return;
  const mat=m.material;
  configure(m,name);
  m.userData.key=feature(m);m.userData.layerName=name;
  if(!['context','details'].includes(name))hitMeshes.push(m);
  const geo=m.geometry;
  const canBatch=['buildings','axis','landmarks','sports','gardens','bridges','context','works'].includes(name);
  const small=mat.name.startsWith('Sign_');
  if(!canBatch||small){
   const mesh=new T.Mesh(geo,mat);mesh.applyMatrix4(m.matrixWorld);
   configure(mesh,name);
   if(small){geo.computeBoundingSphere();signs.push([mesh,geo.boundingSphere.center.clone().applyMatrix4(m.matrixWorld)])}
   obj.add(mesh);return;
  }
  if(!geo.boundingBox)geo.computeBoundingBox();
  const center=geo.boundingBox.getCenter(vector);
  const cell=name==='buildings'?1370:2700;
  const key=mat.uuid+'-'+Object.keys(geo.attributes).join('.')+'_'+Math.floor((center.x+2200)/cell)+'_'+Math.floor((center.z+1800)/cell);
  if(!bins.has(key))bins.set(key,{mat,geos:[]});
  const geos=bins.get(key).geos;
  geos.push(m.matrixWorld.equals(IDENTITY)?geo:geo.clone().applyMatrix4(m.matrixWorld));
 });
 for(const {geos,mat} of bins.values()){
  const geo=geos.length===1?geos[0]:mergeGeometries(geos,false);
  if(!geo)throw new Error('几何体合并失败 '+mat.name);
  const mesh=new T.Mesh(geo,mat);configure(mesh,name);obj.add(mesh);
 }
 obj.traverse(m=>{m.updateMatrix();m.matrixAutoUpdate=false});
 return obj;
}
const IDENTITY=new T.Matrix4();
class Props{
 constructor(gl,key){
  this.root=gl.scene;this.batches=[];this.key=key;
  for(const node of gl.scene.children){
   const draws=[];
   node.traverse(m=>{
    if(!m.isInstancedMesh)return;
    configure(m,key);
    draws.push(m);m.frustumCulled=false;
   });
   if(!draws.length)continue;
   const meta=node.userData;
   let first=draws[0],source=first.instanceMatrix.array.slice();
   first.instanceMatrix.setUsage(T.DynamicDrawUsage);
   for(const m of draws)m.instanceMatrix=first.instanceMatrix;
   this.batches.push({draws,source,mat:first.instanceMatrix,type:meta.group,asset:meta.asset,range:meta.range||480});
  }
 }
 update(cam,q,visibility){
  if(!this.root.visible)return;
  const eye=cam.position;
  const planes=pov.setFromProjectionMatrix(matrix.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)).planes;
  for(const b of this.batches){
   const src=b.source,dst=b.mat.array;
   let count=0,range=b.type==='bloom'?[0,27,46,70][q>=2?3:q>=1?2:1]:b.range*(q>=2?1.32:q>=1?1.:.72);
   if(b.type==='hvac'&&!visibility.get('buildings')||b.type==='grasses'&&!visibility.get('forest'))range=0;
   if(b.type==='bloom'&&eye.y>130)range=0;
   if(range>0&&eye.y<range+190)
   next:for(let j=0;j<src.length;j+=16){
    const x=src[j+12],y=src[j+13],z=src[j+14];
    if((x-eye.x)**2+(y-eye.y)**2+(z-eye.z)**2>range*range)continue;
    for(const p of planes){
     const n=p.normal;
     if(n.x*x+n.y*y+n.z*z+p.constant< -14)continue next;
    }
    let k=count*16;
    for(let i=0;i<16;i++)dst[k+i]=src[j+i];
    count++;
   }
   for(const m of b.draws){m.visible=count>0;m.count=count}
   if(count){b.mat.clearUpdateRanges();b.mat.addUpdateRange(0,count*16);b.mat.needsUpdate=true}
  }
 }
}
export class Layers {
 constructor(scene){
  this.scene=scene;this.items=new Map();this.props=[];this.signs=[];this.hits=[];
  this.ray=new T.Raycaster();this.ndc=new T.Vector2();
  this.visibility=new Map(CHECKS.map(([id])=>[id,true]));
  this.season='summer';
 }
 add(key,root){
  root.name=key;this.items.set(key,root);this.scene.add(root)
 }
 async load(status){
  let ready=0;
  const count=STATIC.length+6;
  const done=()=>status(++ready/count);
  const flora=Promise.all([loadGL('forest'),readLocal('plants.bin','arrayBuffer')])
  .then(([lo,data])=>{
   this.forest=new Forest(new Float32Array(data),lo);
   this.add('forest',this.forest.group);done();
  });
  const queue=STATIC.slice();
  async function job(w){
   while(queue.length){
    const key=queue.shift(),gl=await loadGL(key);
    w.add(key,batch(gl,key,w.hits,w.signs));done();
   }
  }
  await Promise.all([
   ...Array.from({length:4},()=>job(this)),flora,
   ...['objects','flowers','life'].map(async key=>{
    const p=new Props(await loadGL(key),key);this.props.push(p);
    this.add(key,p.root);done();
   }),
   ...['grove','botany'].map(async (key,i)=>{
    const gl=await loadGL(key);await flora;
    this.forest.install(gl,i+1);done();
   })
  ]);
  this.apply();
 }
 apply(){
  for(const [k,,keys] of CHECKS){
   for(const key of keys){
    const obj=this.items.get(key);
    if(obj)obj.visible=this.visibility.get(k)&&(this.season==='summer'||!['meadow','flowers'].includes(key));
   }
  }
  if(this.forest)this.forest.setPalette(this.season);
 }
 update(cam,q,force){
  this.forest?.update(cam,q,force);
  for(const item of this.props)item.update(cam,q,this.visibility);
  for(const [m,center]of this.signs)m.visible=cam.position.distanceToSquared(center)<(q<1?240000:650000);
 }
 pick(cam,x,y,selectable=false){
  this.ndc.set(x/innerWidth*2-1,1-y/innerHeight*2);
  this.ray.setFromCamera(this.ndc,cam);
  const meshes=this.hits.filter(m=>this.items.get(m.userData.layerName)?.visible&&(!selectable||m.userData.key&&!['roads'].includes(m.userData.layerName)));
  const hit=this.ray.intersectObjects(meshes,false)[0];
  return hit?{point:hit.point,id:hit.object.userData.key,layer:hit.object.userData.layerName}:null;
 }
}
export function studioShadow(land,bounds){
 const canvas=document.createElement('canvas');
 const pad=260,diam=4700,x=(bounds[0]+bounds[2])/2,y=(bounds[1]+bounds[3])/2;
 const size=1536,scale=size/diam;
 canvas.width=canvas.height=size;
 const ctx=canvas.getContext('2d');
 ctx.beginPath();
 for(const [a,b] of land)ctx.lineTo((a-x)*scale+size/2,(y-b)*scale+size/2);
 ctx.closePath();
 ctx.fillStyle='#263c36';
 for(const [blur,alpha,offset] of [[pad*.22,.4,36],[pad*.04,.36,12]]){
  ctx.shadowBlur=blur*scale;
  ctx.shadowOffsetY=offset*scale;
  ctx.shadowOffsetX=offset*scale*.8;
  ctx.shadowColor='rgba(35,51,43,'+alpha+')';ctx.fill();
 }
 const tex=new T.CanvasTexture(canvas);
 tex.colorSpace=T.SRGBColorSpace;
 let plane=new T.Mesh(new T.PlaneGeometry(diam,diam),new T.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,toneMapped:false,fog:false}));
 plane.position.set(x,-.55,-y);
 plane.rotation.x=-Math.PI/2;
 return plane;
}
