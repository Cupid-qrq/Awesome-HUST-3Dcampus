import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
import {Layers,studioShadow} from './layers.js';
import {clamp} from './site.js';
import {Water} from './water.js';
import {Dusk} from './dusk.js';
import {readAsset} from './resources.js';
const rad=Math.PI/180,deg=180/Math.PI;
const lerp=(a,b,t)=>a+(b-a)*t;
const v0=new T.Vector3(),v1=new T.Vector3(),proj=new T.Vector3();
function shortest(from,to){return from+T.MathUtils.euclideanModulo(to-from+180,360)-180}
const smooth=t=>t*t*t*(t*(t*6-15)+10);

export class Engine {
 constructor(site,canvas){
  this.site=site;this.canvas=canvas;
  const renderer=this.renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  renderer.outputColorSpace=T.SRGBColorSpace;
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.965;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate=false;
  const scene=this.scene=new T.Scene();
  this.shadow=studioShadow(site.land,site.bounds);scene.add(this.shadow);
  this.layers=new Layers(scene);
  scene.fog=new T.FogExp2(0xc4d2d8,.000045);
  const sun=this.sun=new T.DirectionalLight(0xffedcf,3.38);
  this.sunDirection=new T.Vector3(-.56,.84,.66).normalize();
  this.shadowCenter=new T.Vector3(1e6,0,0);this.shadowRange=0;
  scene.add(sun,sun.target);
  sun.castShadow=true;
  sun.shadow.mapSize.setScalar(Math.min(4096,renderer.capabilities.maxTextureSize));
  const hemi=this.hemi=new T.HemisphereLight(0xd3e4f6,0xbdb19e,1.16);
  const side=this.side=new T.DirectionalLight(0xb6d7f3,.34);side.position.set(5,5,-8);
  scene.add(hemi,side);
  const cam=this.cam=new T.PerspectiveCamera(39,innerWidth/innerHeight,.5,16000);
  cam.position.set(0,1000,2500);
  const ctrl=this.ctrl=new OrbitControls(cam,canvas);
  ctrl.enableDamping=true;ctrl.dampingFactor=.135;
  ctrl.target.set(-300,35,-180);
  ctrl.maxPolarAngle=Math.PI*.4998;ctrl.minPolarAngle=.003;
  ctrl.panSpeed=1.025;ctrl.rotateSpeed=.51;ctrl.zoomSpeed=1.27;
  ctrl.minDistance=3.5;ctrl.maxDistance=13600;
  ctrl.zoomToCursor=true;ctrl.screenSpacePanning=false;
  ctrl.update();this.target=ctrl.target;
  ctrl.addEventListener('start',()=>{this.dragging=true;this.stop();this.onInteract?.()});
  ctrl.addEventListener('end',()=>{this.dragging=false;this.changed()});
  ctrl.addEventListener('change',()=>this.changed());
  this.keys=new Set();this.moveVector={x:0,y:0};
  this.mode='orbit';this.quality='auto';this.shadowOn=true;
  this.hdr=new Map();
  this.path=new T.Group();scene.add(this.path);
  this.ruler=new T.Group();scene.add(this.ruler);
  this.slow=0;this.dirty=true;this.forced=true;this.shadowDirty=true;this.ready=false;
  this.last=performance.now();this.lastMotion=-1e5;this.running=false;
  this.bind();this.size();
 }
 async init(status){
  await Promise.all([this.light('day'),this.layers.load(status)]);
  this.water=new Water(this);
  this.ready=true;
  this.frame(performance.now());
 }
 bind(){
  window.addEventListener('resize',()=>this.size());
  const el=this.canvas;
  el.addEventListener('contextmenu',e=>e.preventDefault());
  el.addEventListener('webglcontextlost',e=>{e.preventDefault();this.onLost?.()});
  el.addEventListener('webglcontextrestored',()=>location.reload());
  el.addEventListener('pointerdown',e=>{
   this.down={x:e.clientX,y:e.clientY,id:e.pointerId,at:performance.now(),button:e.button};
   if(this.mode==='walk'){
    el.setPointerCapture(e.pointerId);
    this.drag={x:e.clientX,y:e.clientY};
   }
  });
  el.addEventListener('pointermove',e=>{
   if(this.drag&&this.mode==='walk'){
    this.walk.angle-=(e.clientX-this.drag.x)*.0037;
    this.walk.pitch=clamp(this.walk.pitch-(e.clientY-this.drag.y)*.0037,-1.43,1.42);
    this.drag={x:e.clientX,y:e.clientY};this.updateWalk(0);
   }
  });
  el.addEventListener('pointerup',e=>{
   const down=this.down;
   this.drag=null;this.down=null;
   if(!down||down.id!==e.pointerId||down.button!==0||Math.hypot(e.clientX-down.x,e.clientY-down.y)>6||performance.now()-down.at>760)return;
   if(this.mode!=='walk')this.onTap?.(e.clientX,e.clientY);
  });
  el.addEventListener('pointercancel',()=>{this.drag=null;this.down=null;this.dragging=false});
  el.addEventListener('wheel',e=>{
   if(this.mode!=='walk')return;
   e.preventDefault();this.walk.h=clamp(this.walk.h-e.deltaY*.012,1.65,450);this.updateWalk(0);
  },{passive:false});
  window.addEventListener('blur',()=>{this.keys.clear();this.drag=null;this.dragging=false});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)this.invalidate()});
 }
 async light(key){
  this.lightKey=key;
  const afternoon=key==='afternoon',evening=key==='dusk';
  const sun=this.sun,scene=this.scene;
  const envKey=key==='solar'?'day':key;
  if(!this.hdr.has(envKey)){
   const pending=readAsset(new HDRLoader().setDataType(T.FloatType),envKey+'_1k.hdr').then(sky=>{
    const data=sky.image.data;
    for(let i=0;i<data.length;i++)data[i]=Math.min(data[i],12);
    sky.mapping=T.EquirectangularReflectionMapping;
    const pm=new T.PMREMGenerator(this.renderer);
    const env=pm.fromEquirectangular(sky);pm.dispose();
    return {sky,env};
   });
   this.hdr.set(envKey,pending);
  }
  const {sky,env}=await this.hdr.get(envKey);
  if(key!==this.lightKey)return;
  this.sky=sky;
  scene.environment=env.texture;scene.environmentIntensity=afternoon?.445:.35;
  scene.backgroundIntensity=afternoon?1.12:1.08;
  scene.backgroundBlurriness=.07;scene.backgroundRotation.y=afternoon?1.45:2.4;
  this.sunDirection.set(...(afternoon?[-.80,.414,.47]:[-.492,.731,.538])).normalize();
  sun.color.set(afternoon?0xffbf83:0xffedcf);sun.intensity=afternoon?3.87:3.46;
  this.hemi.intensity=afternoon?.97:1.15;
  this.hemi.color.set(afternoon?0xd5e0f6:0xd3e4f6);
  scene.fog.color.set(afternoon?0xe9d7be:0xc4d2d8);
  this.side.intensity=evening?.085:.34;
  if(evening){
   if(!this.dusk)this.dusk=new Dusk(this);
   this.sunDirection.set(-.949,.207,.24).normalize();
   scene.environmentIntensity=.095;scene.backgroundIntensity=.265;
   scene.backgroundRotation.y=1.78;scene.backgroundBlurriness=.052;
   sun.color.set(0xffb688);sun.intensity=.315;
   this.hemi.intensity=.58;this.hemi.color.set(0x82a8ef);this.hemi.groundColor.set(0x9d8279);
   scene.fog.color.set(0x566988);
  }else this.hemi.groundColor.set(0xbdb19e);
  this.dusk?.set(evening);document.body.classList.toggle('dusk',evening);
  if(key==='solar')this.applySun();
  this.invalidate();
 }
 applySun(){
  const s=this.solar;
  if(!s)return;
  const warmth=clamp((31.-s.elevation)/27.,0,1);
  this.sunDirection.set(s.east,s.up,-s.north).normalize();
  this.sun.color.set(0xffefd6).lerp(new T.Color(0xffad65),warmth);
  this.sun.intensity=1.52+2.05*Math.pow(Math.max(.01,s.up),.30);
  this.hemi.intensity=1.12-.41*warmth;
  this.scene.environmentIntensity=.335-.128*warmth;
  this.scene.backgroundIntensity=1.07-.43*warmth;
  this.scene.backgroundRotation.y=2.4+(322-s.azimuth)*Math.PI/180;
  this.invalidate();
 }
 size(){
  const cam=this.cam;
  cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();
  this.ratio=0;this.invalidate();
  if(this.ready)this.onResize?.();
 }
 resolution(moving,override){
  const budget=this.quality==='fine'?5350000:this.quality==='fast'?1430000:3080000;
  let ratio=Math.min(devicePixelRatio,Math.sqrt(budget/Math.max(innerWidth*innerHeight,1)));
  if(moving&&this.quality!=='fine')ratio=Math.min(ratio,this.quality==='fast'?.61:.8);
  ratio=override||ratio;
  if(Math.abs(this.ratio-ratio)>.001){
   this.ratio=ratio;
   this.renderer.setPixelRatio(ratio);this.renderer.setSize(innerWidth,innerHeight,false);
  }
 }
 view(){
  const v=this.target;
  v0.copy(this.cam.position).sub(v);
  return [v.x,-v.z,v.y,Math.atan2(v0.x,v0.z)*deg,Math.asin(clamp(v0.y/v0.length(),-1,1))*deg,v0.length(),this.cam.fov];
 }
 // Fit the actual footprint inside the space reserved by the floating controls.
 fit(pose){
  const v=pose.view.slice(),aspect=this.cam.aspect;
  if(pose.id==='all'){
   const portrait=aspect<.78;
   if(portrait){v[3]=-79;v[4]=64;v[0]=-567;v[1]=-155;v[5]=9000;}
   else {v[3]=-12;v[4]=clamp(73-aspect*14,38,55);v[1]=-24;}
   const area=clamp(1-(innerHeight<560?140:innerHeight<725?175:246)/innerHeight,.56,.78);
   const mx=portrait?.83:aspect<1.15?.843:.86;
   const cx=portrait?-.10:-.016,cy=portrait?.01:innerHeight<740?.055:.071;
   const a=v[3]*rad,el=v[4]*rad;
   const half=Math.tan(v[6]*rad/2);
   const ca=Math.cos(a),sa=Math.sin(a),ce=Math.cos(el),se=Math.sin(el);
   // Solve for both the look-at point and range. The long lake to the north
   // makes a symmetric extent around the geographical centre a poor fit.
   for(let t=0;t<8;t++){
    let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity;
    for(const [x,n] of this.site.land){
     const dx=x-v[0],dz=v[1]-n;
     const side=dx*ca-dz*sa,along=dx*sa+dz*ca;
     const vert=-along*se-18*ce;
     const dep=along*ce-18*se;
     const u=side/((v[5]-dep)*half*aspect),w=vert/((v[5]-dep)*half);
     x0=Math.min(x0,u);x1=Math.max(x1,u);y0=Math.min(y0,w);y1=Math.max(y1,w);
    }
    const sx=((x0+x1)*.5-cx)*v[5]*half*aspect,sy=-((y0+y1)*.5-cy)*v[5]*half/se;
    v[0]+=sx*ca+sy*sa;v[1]+=sx*sa-sy*ca;
    v[5]=clamp(v[5]*Math.max((x1-x0)*.5/mx,(y1-y0)*.5/area),2500,13440);
   }
   return v;
  }
  if(aspect<1.43){
   const f=Math.min(2.34,1.43/aspect);
   v[6]=Math.min(70,Math.atan(Math.tan(v[6]*rad/2)*Math.sqrt(f))*deg*2);
   v[5]*=v[5]<70?Math.min(1.23,Math.sqrt(f)):Math.sqrt(f);
  }
  return v;
 }
 setView(v){
  const [x,y,z,az,el,d,fov]=v;
  this.cam.fov=fov;this.cam.updateProjectionMatrix();
  this.target.set(x,z,-y);
  this.cam.position.setFromSphericalCoords(d,(90-el)*rad,az*rad).add(this.target);
  this.cam.lookAt(this.target);
  this.ctrl.update();this.dirty=true;
 }
 fly(view,duration=1450,done){
  this.stop();this.leaveWalk(false);
  const from=this.view(),to=view.slice();
  to[3]=shortest(from[3],to[3]);
  const jump=Math.hypot(to[0]-from[0],to[1]-from[1]);
  const high=clamp(jump*.32-(from[5]+to[5])*.11,0,825);
  if(duration<=0||matchMedia('(prefers-reduced-motion: reduce)').matches){
   this.setView(to);this.lastMotion=-1e6;this.invalidate();done?.();return;
  }
  this.flight={from,to,high,duration,start:performance.now(),done};
  this.changed();
 }
 stop(){this.flight=null;this.circle=0}
 motion(time){
  const {flight}=this;
  if(!flight)return;
  const {start,duration,from,to,high,done}=flight;
  const phase=clamp((time-start)/duration,0,1),t=smooth(phase);
  const mid=Math.sin(t*Math.PI),v=from.map((f,i)=>lerp(f,to[i],t));
  v[5]=Math.exp(lerp(Math.log(from[5]),Math.log(to[5]),t))+high*mid;
  v[4]+=Math.min(25,high*.135,83-v[4])*mid;
  this.setView(v);
  if(phase===1){this.flight=null;this.invalidate();done?.()}
 }
 changed(){
  this.dirty=true;this.lastMotion=performance.now();
 }
 invalidate(){
  this.dirty=true;this.forced=true;this.shadowDirty=true
 }
 zoom(by){
  if(this.mode==='walk'){this.walk.h=clamp(this.walk.h*by,1.65,450);this.updateWalk(0);return}
  const target=this.view();target[5]=clamp((this.flight?.to[5]||target[5])*by,4,13450);
  this.fly(target,335);
 }
 focus(p,instant=false){
  const spot=this.site.spots.get(p.id);
  if(spot){this.fly(this.fit(spot),instant?0:1660);return}
  const d=p.group==='片区'?635:p.group==='山林'?535:clamp((p.span||32)*1.63+(p.height||6)*1.2+28,52,1120);
  this.fly(this.fit({view:[p.x,p.y,p.z,-17,p.group==='道路'?53:35,d,39]}),instant?0:1350);
 }
 constrain(){
  if(this.mode==='walk'||this.flight)return;
  const v=this.target,c=this.cam.position;
  if(this.studio){
   const center=this.studio.center;
   const extent=this.studio.extent.length()*1.31;
   const x=clamp(v.x,center.x-extent,center.x+extent);
   const z=clamp(v.z,center.z-extent,center.z+extent);
   c.x+=x-v.x;c.z+=z-v.z;
   const y=clamp(v.y,this.studio.box.min.y-1,this.studio.box.max.y+10);
   c.y+=y-v.y;v.set(x,y,z);this.cam.lookAt(v);return
  }
  const bounds=this.site.bounds;
  const margin=this.view()[5]*.09;
  const x=clamp(v.x,bounds[0]-margin,bounds[2]+margin);
  const z=clamp(v.z,-bounds[3]-margin,-bounds[1]+margin);
  const y=clamp(v.y,Math.max(10,this.site.ground(x,-z)-.5),220);
  c.x+=x-v.x;c.z+=z-v.z;c.y+=y-v.y;v.set(x,y,z);
  c.y=Math.max(c.y,this.site.ground(c.x,-c.z)+1.33);
  this.cam.lookAt(v);
 }
 walkTo(point){
  if(this.mode!=='walk')this.returnView=this.view();
  const az=this.view()[3]*rad;
  this.stop();this.ctrl.enabled=false;this.mode='walk';
  this.cam.fov=65;this.walk={x:point.x,y:-point.z,h:1.7,angle:az,pitch:-.025};
  this.updateWalk(0);this.invalidate();
 }
 leaveWalk(restore=true){
  if(this.mode!=='walk')return;
  this.ride?.stop();
  this.mode='orbit';this.ctrl.enabled=true;this.walk=null;this.moveVector={x:0,y:0};
  this.keys.clear();this.ctrl.update();this.invalidate();
  if(restore&&this.returnView)this.fly(this.returnView,885);
 }
 updateWalk(dt){
  if(this.ride){this.ride.update(dt);return}
  const w=this.walk,k=this.keys,move=this.moveVector;
  const speed=k.has('ShiftLeft')||k.has('ShiftRight')?22:clamp(w.h*1.55,4.7,68);
  const fy=(+k.has('KeyW')-k.has('KeyS'))+move.y,fx=(+k.has('KeyD')-k.has('KeyA'))+move.x;
  const vz=(+k.has('KeyE')-k.has('KeyQ')),va=(+k.has('ArrowLeft')-k.has('ArrowRight')),vp=(+k.has('ArrowUp')-k.has('ArrowDown'));
  if(dt&&!fy&&!fx&&!vz&&!va&&!vp)return;
  w.angle+=va*dt*1.39;w.pitch=clamp(w.pitch+vp*dt*1.05,-1.42,1.41);
  const dx=Math.sin(w.angle),dy=Math.cos(w.angle);
  w.h=clamp(w.h+dt*vz*clamp(speed,6,56),1.65,450);
  const tx=w.x+dt*speed*(-dx*fy+dy*fx),ty=w.y+dt*speed*(dy*fy+dx*fx);
  if(this.site.onLand(tx,ty)){w.x=tx;w.y=ty}
  const eye=this.cam.position;
  eye.set(w.x,this.site.ground(w.x,w.y)+w.h,-w.y);
  this.target.set(-dx*Math.cos(w.pitch),Math.sin(w.pitch),-dy*Math.cos(w.pitch)).multiplyScalar(28).add(eye);
  this.cam.lookAt(this.target);this.changed()
 }
 adjustLight(view,moving,force){
  const [x,y,z,,el,d]=view;
  const scene=this.scene,sun=this.sun,renderer=this.renderer;
  const far=this.mode!=='walk'&&(el>34||d>595);
  scene.background=far||this.studio?null:this.sky;
  this.shadow.visible=far&&!this.studio;
  scene.fog.density=far?.000038:Math.min(.00067,.000109+1/(d*8.4));
  const sw=this.studio?Math.max(17,this.studio.extent.length()*.94):Math.min(2440,d*.94+103);
  const center=v1.set(x,z,-y);
  const range=this.shadowRange;
  sun.castShadow=this.shadowOn;
  if(this.shadowOn&&(force||this.shadowDirty||this.shadowCenter.distanceTo(center)>Math.max(17,sw*(moving?.47:.07))||sw>range*(moving?1.52:1.12)||sw<range*(moving?.56:.87))){
   const distance=sw*1.8+370;
   const pos=v0.copy(this.sunDirection).multiplyScalar(distance);
   sun.position.copy(center).add(pos);sun.target.position.copy(center);
   Object.assign(sun.shadow.camera,{top:sw,bottom:-sw,left:-sw,right:sw,near:1,far:distance+sw*1.72});
   sun.shadow.camera.updateProjectionMatrix();
   sun.shadow.bias=-.000058;sun.shadow.normalBias=Math.max(.05,sw/4400);
   renderer.shadowMap.needsUpdate=true;this.shadowCenter.copy(center);this.shadowRange=sw;this.shadowDirty=false;
  }
 }
 render(moving=false,capture=0){
  const cam=this.cam;
  const q=capture||this.quality==='fine'?2:this.quality==='fast'?.2:moving?.5:1;
  this.resolution(moving,capture);
  const view=this.view(),d=view[5];
  cam.near=this.mode==='walk'?.096:clamp(d*.008,.11,140);
  cam.far=Math.max(6200,d+4600);
  cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
  const force=this.forced||this.prevMotion!==moving||capture>0;
  this.adjustLight(view,moving,force);
  if(this.studio){for(const group of this.layers.items.values())group.visible=false}
  else this.layers.update(cam,q,force);
  this.dusk?.sync();
  this.water?.update(moving,q);
  this.renderer.render(this.scene,cam);
  this.forced=false;this.dirty=false;this.prevMotion=moving;
  this.onFrame?.(view,moving);
 }
 frame(time){
  requestAnimationFrame(t=>this.frame(t));
  const dt=clamp((time-this.last)*.001,0,.125);this.last=time;
  if(!this.ready||document.hidden)return;
  if(this.mode==='walk')this.updateWalk(dt);
  else if(this.flight)this.motion(time);
  else if(this.circle){
   const v=this.view();v[3]+=this.circle*dt;
   this.setView(v);this.changed();
  }else if(this.ctrl.update()||this.dirty)this.constrain();
  const moving=this.dragging||!!this.flight||!!this.circle||time-this.lastMotion<195;
  if(this.dirty||moving!==this.prevMotion)this.render(moving);
 }
 project(x,y,z){
  proj.set(x,z,-y).project(this.cam);
  if(proj.z< -1||proj.z>1)return null;
  return [(proj.x+1)*innerWidth*.5,(1-proj.y)*innerHeight*.5];
 }
 pick(x,y){return this.layers.pick(this.cam,x,y)}
 clearPath(group=this.path){
  group.traverse(m=>{m.geometry?.dispose();m.material?.dispose()});group.clear()
 }
 markPlace(p){
  this.clearPath();if(!p)return;
  if(p.route){
   for(const path of p.route){
    const pts=this.site.routeHeight(path).map(v=>new T.Vector3(...v));
    if(pts.length<2)continue;
    const curve=new T.CatmullRomCurve3(pts,false,'centripetal');
    this.path.add(new T.Mesh(new T.TubeGeometry(curve,Math.max(10,pts.length*5),1.04,6,false),
     new T.MeshBasicMaterial({color:0xffb949,opacity:.87,transparent:true,depthTest:false,depthWrite:false})));
   }
  }else if(p.foot){
   for(const poly of p.foot){
    const pts=poly[0].map(([x,y])=>new T.Vector3(x,p.ground+p.height+.24,-y));
    const line=new T.Line(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({color:0xffda84,opacity:.97,transparent:true,depthTest:false,depthWrite:false}));
    line.renderOrder=30;this.path.add(line);
   }
  }
 }
 snapshot(name){
  const ratio=clamp(Math.min(3840/innerWidth,2460/innerHeight),.55,3);
  const transparent=!this.scene.background;
  this.render(false,ratio);
  const output=document.createElement('canvas');
  output.width=this.canvas.width;output.height=this.canvas.height;
  const ctx=output.getContext('2d');
  if(transparent){ctx.fillStyle=this.lightKey==='dusk'?'#142130':'#ebece4';ctx.fillRect(0,0,output.width,output.height)}
  ctx.drawImage(this.canvas,0,0);
  output.toBlob(blob=>{
   const a=document.createElement('a');a.download='Cupid-'+name+'.png';a.href=URL.createObjectURL(blob);a.click();
   setTimeout(()=>URL.revokeObjectURL(a.href),6000);
  });
  this.invalidate();
 }
}
