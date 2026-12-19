import * as T from 'three';
import {panelAttrib} from './dusk.js';
const $=id=>document.getElementById(id),R=Math.PI/180;
export class Studio{
 constructor(owner){
  this.owner=owner;this.e=owner.engine;
  const site=owner.site;
  const fits=p=>p&&(p.id==='gate'||site.meshMetrics[p.id]);
  const main=site.poses.map(p=>site.byId.get(p.feature)).filter(fits);
  this.list=[...new Set([...main,...site.places.filter(fits).sort((a,b)=>a.zone.localeCompare(b.zone,'zh')||a.x-b.x||b.y-a.y)])];
  this.root=new T.Group();this.root.name='建筑单体预览';this.e.scene.add(this.root);
  this.deck=new T.Group();this.root.add(this.deck);
  this.deck.visible=true;
  $('singleExit').onclick=()=>this.close(true);
  $('singlePrevious').onclick=()=>this.step(-1);
  $('singleNext').onclick=()=>this.step(1);
  $('singleFit').onclick=()=>this.frame('initial',true);
  $('singlePlan').onclick=()=>this.frame('roof',true);
  $('singleSide').onclick=()=>this.frame('front',true);
  $('singleTurn').onclick=()=>{
   if(this.e.circle){owner.interrupt();return}
   owner.interrupt();this.e.stop();this.e.circle=9;
   $('singleTurn').classList.add('active');
  };
  $('singleSave').onclick=()=>owner.downloadBuilding();
  $('singleBase').onclick=()=>{
   this.deck.visible=!this.deck.visible;$('singleBase').classList.toggle('active',this.deck.visible);this.e.invalidate()
  };
 }
 clear(){
  for(const mesh of this.deck.children){mesh.material.dispose();mesh.geometry.dispose()}
  this.deck.clear();
  for(const mesh of [...this.root.children])if(mesh!==this.deck)this.root.remove(mesh);
 }
 step(direction){
  const i=(this.index+this.list.length+direction)%this.list.length;
  this.open(this.list[i]);
 }
 open(p){
  const e=this.e,app=this.owner;
  const meshes=e.layers.hits.filter(m=>m.userData.key===p.id&&['axis','landmarks','buildings'].includes(m.userData.layerName));
  if(!meshes.length)return;
  app.dismiss();app.interrupt();e.stop();
  if(!this.item){
   app.endTool(false);
   app.discard();
   this.before=e.view();this.original=app.selected?.id===p.id?p:null;
   this.flags=new Map([...e.layers.items].map(([key,obj])=>[key,obj.visible]));
  }
  this.clear();this.item=p;
  this.index=this.list.indexOf(p);app.tool='single';
  document.body.classList.add('singleView');e.studio=this;e.mode='single';
  this.base=p.id==='gate'?38.15:p.ground;
  this.box=new T.Box3();
  for(const mesh of meshes){
   const g=mesh.geometry;
   if(!g.boundingBox)g.computeBoundingBox();
   if(mesh.material.name==='Glazing')panelAttrib(g);
   const copy=new T.Mesh(g,mesh.material);
   copy.applyMatrix4(mesh.matrixWorld);copy.castShadow=true;copy.receiveShadow=true;
   this.root.add(copy);this.box.union(g.boundingBox.clone().applyMatrix4(mesh.matrixWorld));
  }
  const c=this.center=this.box.getCenter(new T.Vector3());
  const size=this.extent=this.box.getSize(new T.Vector3());
  this.high=this.box.max.y-this.base;
  const skirt=Math.max(1.25,Math.max(size.x,size.z)*.057);
  const w=size.x+2*skirt,h=size.z+2*skirt,d=Math.max(this.base-this.box.min.y+.11,Math.min(w,h)*.033,.62);
  const pad=new T.Mesh(new T.BoxGeometry(w,d,h),new T.MeshStandardMaterial({color:0xcfd1bd,roughness:.88,metalness:0}));
  pad.position.set(c.x,this.base-d/2-.005,c.z);pad.receiveShadow=true;pad.castShadow=true;
  const shadow=new T.Mesh(new T.PlaneGeometry(w*8+600,h*8+600),new T.ShadowMaterial({opacity:.19,depthWrite:false}));
  shadow.position.set(c.x,this.base-d-.025,c.z);shadow.rotation.x=-Math.PI/2;shadow.receiveShadow=true;
  this.deck.add(pad,shadow);
  this.deck.visible=true;$('singleBase').classList.add('active');
  $('singleHUD').hidden=false;
  $('singleTitle').textContent=p.title;
  $('singleTitle').title=p.title;
  $('singleZone').textContent=p.zone+'　/　'+p.group;
  $('singleIndex').textContent=(this.index+1)+' / '+this.list.length;
  $('singleBounds').textContent='东西 '+size.x.toFixed(1)+' m　南北 '+size.z.toFixed(1)+' m　最高点 +'+this.high.toFixed(1)+' m';
  $('singleBounds').title='按网格包围盒，最高点以建筑基面为零。包含檐口和构件。';
  this.frame('initial',false);app.address();
 }
 frame(mode='initial',animate=false){
  if(!this.item)return;
  this.viewMode=mode;
  const c=this.center,e=this.e,pose=this.owner.site.spots.get(this.item.id);
  this.owner.interrupt();e.stop();
  let az=pose?.view[3]||-6,el=24;
  if(this.item.id==='gate')az=-6;
  if(mode==='initial')az+=az>45?-22:23;
  if(mode==='roof'){az=0;el=89.75}
  if(mode==='front')el=1.65;
  const A=az*R,E=el*R,alpha=e.cam.aspect;
  const up=this.base+this.high*(mode==='front'?.47:.412);
  const fov=mode==='front'?18:mode==='roof'?16:33;
  const tan=Math.tan(fov*R/2);
  let d=8;
  const portrait=innerWidth<=760&&innerHeight>560;
  const marginX=portrait?.804:.738,marginY=portrait?Math.max(.435,1-2*(innerHeight<=721?147:196)/innerHeight):innerHeight<650?.55:.613;
  for(const x of [this.box.min.x-c.x,this.box.max.x-c.x])for(const z of [this.box.min.z-c.z,this.box.max.z-c.z])
  for(const y of [this.box.min.y-up,this.box.max.y-up]){
   const forward=x*Math.sin(A)+z*Math.cos(A);
   const side=x*Math.cos(A)-z*Math.sin(A);
   const vert=-forward*Math.sin(E)+y*Math.cos(E);
   const dep=forward*Math.cos(E)+y*Math.sin(E);
   d=Math.max(d,Math.abs(side)/(marginX*alpha*tan)+dep,Math.abs(vert)/(marginY*tan)+dep);
  }
  const dt=animate?820:0;
  e.fly([c.x,-c.z,up,az,el,d,fov],dt);
 }
 close(restore=true){
  if(!this.item)return;
  const e=this.e,owner=this.owner,p=this.item;
  e.stop();owner.interrupt();
  this.item=null;e.studio=null;
  this.clear();document.body.classList.remove('singleView');$('singleHUD').hidden=true;
  owner.tool=null;
  for(const [k,state]of this.flags)e.layers.items.get(k).visible=state;
  e.layers.apply();e.mode='orbit';e.invalidate();
  if(restore){
   owner.setPlace(p,true);
   if(p===this.original){owner.atPose=false;e.fly(this.before,0)}
   else e.focus(p,true);
  }
  owner.address();
 }
}
