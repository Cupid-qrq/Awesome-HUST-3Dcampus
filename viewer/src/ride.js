import {clamp,distText} from './site.js';
import {setIcon} from './icons.js';
import {thumbnail} from './resources.js';
const el=id=>document.getElementById(id);
const F=[1.5,5,11,24],level=[1.82,3.33,48];
const label=['人眼','低空','俯瞰'];
const toX=e=>(2208+e)/3776, toY=n=>(1760-n)/2816;
const smooth=(value,a,b)=>{const q=clamp((value-a)/(b-a),0,1);return q*q*(3-2*q)};
export class Ride{
 constructor(owner){
  this.owner=owner;this.e=owner.engine;this.site=owner.site;this.route=null;
  this.speed=2;this.level=1;this.paused=false;
  for(const w of this.site.walks){
   const btn=document.createElement('button');btn.title=w.note;
   btn.innerHTML='<img src="'+thumbnail(w.key)+'" alt=""><span><b>'+w.title+'</b><small>'+distText(w.length)+'</small></span>';
   btn.onclick=()=>this.begin(w);
   el('routeList').append(btn);
  }
  const control=el('ridePosition');
  control.oninput=()=>{if(!this.route)return;this.s=Number(control.value)*this.route.length*.0001;this.update(0)};
  control.onpointerdown=()=>{this.scrubbing=true};
  control.onlostpointercapture=control.onpointercancel=()=>{this.scrubbing=false};
  control.addEventListener('pointerup',()=>{this.scrubbing=false;control.blur()});
  el('routeSpeed').onclick=()=>{this.speed=(this.speed+1)%F.length;this.settings()};
  el('routeHeight').onclick=()=>{this.level=(this.level+1)%level.length;this.e.walk.h=level[this.level];this.settings();this.center()};
  el('ridePlay').onclick=()=>this.toggle();
  el('routeCenter').onclick=()=>this.center();
  el('rideMore').onclick=()=>{
   this.owner.go('all');this.owner.startTool('walk');
  };
  el('rideFree').onclick=()=>this.free();
  el('rideOverview').onclick=ev=>{
   const rect=el('rideOverview').getBoundingClientRect(),x=(ev.clientX-rect.x)/rect.width,y=(ev.clientY-rect.y)/rect.height;
   let nearest=Infinity,start=0;
   this.route.pts.forEach(([e,n],i)=>{
    const d=Math.hypot(3776*(toX(e)-x),2816*(toY(n)-y));
    if(d<nearest){start=i;nearest=d}
   });
   this.s=this.route.length*start/(this.route.pts.length-1);this.center();
  };
 }
 begin(r){
  const app=this.owner,e=this.e;
  if(app.tool!=='walk')app.startTool('walk');
  this.route=r;this.s=0;this.paused=false;this.scrubbing=false;
  const [x,n]=r.pts[0];
  e.walkTo({x,z:-n});
  e.ride=this;e.cam.fov=66;e.walk.h=level[this.level];
  document.body.classList.remove('picking');document.body.classList.add('walk','guided');
  el('walkShelf').hidden=true;el('walking').hidden=true;el('rideHUD').hidden=false;
  app.mode('walk',r.title,'拖动环顾　·　空格暂停　·　R 回正');
  el('rideMap').setAttribute('points',r.pts.filter((v,i)=>i%3===0||i===r.pts.length-1).map(([x,y])=>(x+2208).toFixed(1)+','+(1760-y).toFixed(1)).join(' '));
  this.settings();this.center();app.address();
 }
 settings(){
  el('routeSpeed').textContent=F[this.speed]+' m/s';
  el('routeHeight').textContent=label[this.level];
  setIcon(el('ridePlay'),this.paused?'play':'pause',this.paused?'继续漫游':'暂停漫游');
 }
 center(){
  const v=this.e.walk;if(!v)return;
  v.angle=0;v.pitch=0;this.update(0);
 }
 toggle(){
  if(!this.route)return;
  if(this.s>=this.route.length-.01){this.s=0;this.paused=false;this.center()}
  else this.paused=!this.paused;
  this.settings();this.e.invalidate();
 }
 stop(){
  this.route=null;this.e.ride=null;el('rideHUD').hidden=true;el('walkShelf').hidden=true;
  document.body.classList.remove('guided');
  this.owner.address();
 }
 free(){
  const e=this.e,view=e.view(),w=e.walk;
  w.angle=view[3]*Math.PI/180;w.pitch=-view[4]*Math.PI/180;
  this.stop();
  el('walking').hidden=false;
  this.owner.mode('walk','步行视角',innerWidth>700?'拖动转向　WASD 移动　Q / E 升降　Shift 加速':'拖动查看，使用摇杆移动');
  e.updateWalk(0);e.invalidate();
 }
 at(d){
  const r=this.route,t=clamp(d/r.length,0,1)*(r.pts.length-1),i=Math.min(Math.floor(t),r.pts.length-2);
  const a=r.pts[i],b=r.pts[i+1],u=t-i;
  return [a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u];
 }
 update(dt){
  const e=this.e,w=e.walk,k=e.keys,r=this.route;
  const va=(+k.has('ArrowLeft')-k.has('ArrowRight'))+(+k.has('KeyA')-k.has('KeyD'));
  const vp=+k.has('ArrowUp')-k.has('ArrowDown');
  const go=+k.has('KeyW')-k.has('KeyS'),climb=+k.has('KeyE')-k.has('KeyQ');
  if(dt&&(this.paused||this.scrubbing)&&!va&&!vp&&!go&&!climb)return;
  w.angle+=va*dt*1.34;w.pitch=clamp(w.pitch+vp*dt,-1.36,1.36);
  w.h=clamp(w.h+climb*dt*8,1.69,144);
  const rate=F[this.speed]*(k.has('ShiftLeft')?1.8:1);
  if(!this.scrubbing)this.s=clamp(this.s+dt*(go?go*rate:this.paused?0:rate),0,r.length);
  if(this.s>=r.length&&!this.paused){this.paused=true;this.settings()}
  const [x,n,z]=this.at(this.s);
  w.x=x;w.y=n;
  const look=clamp(rate*.33,2.9,7.1)+Math.min(w.h/6,8);
  const [x1,y1,z1]=this.at(this.s-look*.62),[x2,y2,z2]=this.at(this.s+look);
  const heading=Math.atan2(x2-x1,y2-y1)-w.angle;
  const slope=clamp(Math.atan2(z2-z1,Math.hypot(x2-x1,y2-y1)),-.10,.10);
  const pitch=clamp(slope-.012-smooth(w.h,4,47)*.51+w.pitch,-1.48,1.46);
  const eye=e.cam.position;
  eye.set(x,z+w.h,-n);
  e.target.set(Math.sin(heading)*Math.cos(pitch),Math.sin(pitch),-Math.cos(heading)*Math.cos(pitch)).multiplyScalar(27).add(eye);
  e.cam.lookAt(e.target);e.changed();
  let road=r.sections[0][1];
  for(const [start,name]of r.sections)if(start<=this.s)road=name;
  if(r.key==='avenue'&&Math.abs(x-348)<32)road='东西区通道';
  el('rideRoad').textContent=road;
  el('rideMeter').textContent=distText(this.s)+' / '+distText(r.length);
  el('ridePosition').value=this.s/r.length*10000;
  el('rideDot').setAttribute('transform','translate('+(2208+x)+' '+(1760-n)+') rotate('+(heading*180/Math.PI)+')');
  el('ridePosition').style.setProperty('--done',(100*this.s/r.length)+'%');
 }
}
