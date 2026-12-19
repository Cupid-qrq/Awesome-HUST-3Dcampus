// A second, north-up view drawn from the very same terrain, road and footprint index.
import {clamp,distText,scaleOf} from './site.js';
const accent='#174f42', ink='#173d36', warm='#b9633b';
function ring(ctx,p,close=true){
 ctx.moveTo(p[0][0],p[0][1]);
 for(let i=1;i<p.length;i++)ctx.lineTo(p[i][0],p[i][1]);
 if(close)ctx.closePath();
}
function poly(ctx,polygons,color,outline,width=1){
 ctx.beginPath();for(const a of polygons)for(const p of a)ring(ctx,p);
 if(color){ctx.fillStyle=color;ctx.fill('evenodd')}
 if(outline){ctx.lineWidth=width;ctx.strokeStyle=outline;ctx.stroke()}
}
function boxOverlap(a,b){return a[2]>b[0]&&a[0]<b[2]&&a[1]<b[3]&&a[3]>b[1]}
const aliases={w1023153414:'图书馆',r13705821:'光电信息大楼',w1228689191:'计算机大楼',w1487063536:'研究生公寓',w1015415257:'精密重力中心',w104635265:'校史馆',riverarch:'湖溪河'};
const priority=['w98869006','w1023544717','hill','r13699933','w1023153563','yunyuan','w1023153414','r13705821','r20203998','zisong','w1228689191','qinyuan','w103495743','wutong','w1007360991','w104635265','r13706666','r13708564','r14428307','w1015415257','yuyuan','w1487063536','r13705724','gate','eastgate','w104350466','riverarch','w98868030','w98868568','w103495763','w1023544709','w98867867','r20973246','w98868572','r20973247','w103814566','sunflower','w1484333085','w988817194','n1260855436','n1179083162','w1009117948','w103802597','w200387857'];
function labelPlaces(site){
 const ordered=priority.map(k=>site.byId.get(k)).filter(Boolean);
 return [...new Set([...ordered,...site.places.filter(p=>p.name&&p.name.length<14&&p.foot&&p.area>345).sort((a,b)=>b.area-a.area)])];
}
const text=p=>aliases[p.id]||p.title;
export class Plan {
 constructor(site,canvas,mini,trigger){
  this.site=site;this.canvas=canvas;this.mini=mini;this.open=false;
  this.places=labelPlaces(site);
  const [x0,y0,x1,y1]=site.bounds;
  this.center=[(x0+x1)/2,(y0+y1)/2];this.base=this.center.slice();
  this.w=x1-x0+98;this.h=y1-y0+98;this.zoom=1;
  this.art=document.createElement('canvas');
  this.art.width=2800;this.art.height=Math.ceil(2800*this.h/this.w);
  this.draw();
  this.labels=[];this.miniDrawn=false;
  const pos=e=>{
   const rect=canvas.getBoundingClientRect();
   return [e.clientX-rect.left,e.clientY-rect.top];
  }
  canvas.addEventListener('pointerdown',e=>{
   canvas.setPointerCapture(e.pointerId);
   this.down={p:pos(e),c:this.center.slice()};
  });
  canvas.addEventListener('pointermove',e=>{
   if(!this.down)return;
   const [x,y]=pos(e),k=this.k;
   this.center=[this.down.c[0]-(x-this.down.p[0])/k,this.down.c[1]+(y-this.down.p[1])/k];
   this.constrain();this.refresh();
  });
  canvas.addEventListener('pointercancel',()=>{this.down=null});
  canvas.addEventListener('pointerup',e=>{
   if(!this.down)return;
   const [x,y]=pos(e),d=this.down;this.down=null;
   if(Math.hypot(x-d.p[0],y-d.p[1])>5)return;
   const picked=this.labels.find(({rect:r})=>x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3]);
   const [a,b]=this.fromScreen(x,y);
   if(picked){trigger(picked.v);return}
   if(!site.onLand(a,b))return;
   const building=site.places.find(p=>p.foot&&Math.abs(a-p.x)<p.span&&Math.abs(b-p.y)<p.span&&p.foot.some(t=>insidePoly(a,b,t[0])&&!t.slice(1).some(r=>insidePoly(a,b,r))));
   const close=building||site.nearby(a,b,14/this.k);
   trigger(close||{x:a,y:b,z:site.ground(a,b)+2,group:'地图',title:'地图选点',span:140});
  });
  canvas.addEventListener('wheel',e=>{
   e.preventDefault();const xy=pos(e),at=this.fromScreen(...xy);
   this.zoom=clamp(this.zoom*Math.exp(-e.deltaY*.0018),1,13);
   this.metrics();
   const now=this.fromScreen(...xy);
   this.center[0]+=at[0]-now[0];this.center[1]+=at[1]-now[1];
   this.constrain();this.refresh();
  },{passive:false});
 }
 draw(){
  const ctx=this.art.getContext('2d'),s=this.art.width/this.w,site=this.site;
  ctx.translate(this.art.width/2,this.art.height/2);
  ctx.scale(s,-s);ctx.translate(-this.base[0],-this.base[1]);
  ctx.lineJoin='round';ctx.lineCap='round';
  poly(ctx,[[site.land]],'#d6dfca',accent,2.7);
  ctx.save();ctx.clip();
  const g=site.grid,st=g.step,arr=site.elev;
  const shade=document.createElement('canvas');
  shade.width=g.nx;shade.height=g.ny;
  const c=shade.getContext('2d'),im=c.createImageData(g.nx,g.ny);
  for(let j=0;j<g.ny;j++)for(let i=0;i<g.nx;i++){
   const a=j*g.nx+i,q=a*4;
   const z=arr[a]/100,al=clamp((z-31)/88,0,1);
   const slope=clamp(((arr[a-1]||arr[a])-(arr[a+1]||arr[a])+(arr[a+g.nx]||arr[a])-(arr[a-g.nx]||arr[a]))/50,-30,26);
   const r=slope-(al&&Math.floor(z/10)!==Math.floor((arr[a+1]||arr[a])/1000)?11:0);
   im.data[q]=220-113*al+r;im.data[q+1]=227-72*al+r;im.data[q+2]=205-85*al+r;im.data[q+3]=255;
  }
  c.putImageData(im,0,0);
  ctx.drawImage(shade,g.x0-st*.5,g.y0-st*.5,st*g.nx,st*g.ny);
  for(const water of site.waters)poly(ctx,water.p,'#93c3c3','#669d9d',2);
  for(const land of site.fields)poly(ctx,[[land]],'#c49275','#fbf6e8',3);
  for(const a of site.grounds)poly(ctx,a,'#9ebf97','#fffbe8',1.65);
  for(let t=0;t<3;t++)for(const r of site.roads){
   if(r.t!==t)continue;
   ctx.beginPath();ring(ctx,r.v,false);
   ctx.lineWidth=Math.max(r.w*1.18,t===0?2.5:6.5);ctx.strokeStyle=['#f1f1dd','#fffdf0','#c7bc9d'][t];ctx.stroke();
  }
  for(const p of site.places){
   if(!p.foot)continue;
   const col=p.group.includes('宿舍')?'#8e9684':p.group.includes('体育')?'#aca083':'#81938c';
   poly(ctx,p.foot,site.spots.has(p.id)?'#4a7269':col,'#faf4e3',1.45);
  }
  ctx.restore();
 }
 constrain(){
  for(let i=0;i<2;i++){
   const half=(i?this.h:this.w)*.5*(1-1/this.zoom);
   this.center[i]=clamp(this.center[i],this.base[i]-half,this.base[i]+half);
  }
 }
 metrics(){
  this.width=this.canvas.clientWidth;this.height=this.canvas.clientHeight;
  this.k=Math.min((this.width-34)/this.w,(this.height-28)/this.h)*this.zoom;
 }
 fromScreen(x,y){return [this.center[0]+(x-this.width/2)/this.k,this.center[1]-(y-this.height/2)/this.k]}
 setZoom(f){
  if(f===0){this.center=this.base.slice();this.zoom=1}
  else this.zoom=clamp(this.zoom*f,1,13);
  this.constrain();this.refresh();
 }
 show(open){
  this.open=open;
  if(open)this.refresh();
 }
 refresh(){
  if(!this.open||!this.view)return;
  this.metrics();this.paint(this.canvas,this.k,this.center,false);
 }
 update(view,marker){
  this.view=view;this.marker=marker;
  const el=this.mini;
  if(el.clientWidth)this.paint(el,Math.min((el.clientWidth-8)/this.w,(el.clientHeight-8)/this.h),this.base,true);
  this.refresh();
 }
 paint(canvas,k,c,mini){
  const dpr=Math.min(devicePixelRatio,2),w=canvas.clientWidth,h=canvas.clientHeight;
  if(!w||!h)return;
  if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){
   canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)
  }
  const ctx=canvas.getContext('2d');
  ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
  const px=x=>w/2+(x-c[0])*k,py=y=>h/2+(c[1]-y)*k;
  ctx.drawImage(this.art,px(this.base[0]-this.w/2),py(this.base[1]+this.h/2),this.w*k,this.h*k);
  if(!mini){
   this.labels=[];
   ctx.font='600 13px "Microsoft YaHei", sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';
   for(let i=0;i<this.places.length;i++){
    if(k<.29&&i>19||k<.7&&i>44)break;
    const p=this.places[i],name=text(p);
    const x=px(p.x),y=py(p.y),hw=ctx.measureText(name).width/2+7;
    if(x<hw+2||x>w-hw-2||y<13||y>h-13)continue;
    const rect=[x-hw,y-13,x+hw,y+13];
    if(this.labels.some(obj=>boxOverlap(obj.rect,rect)))continue;
    this.labels.push({v:p,rect});
    ctx.lineWidth=4;ctx.strokeStyle='rgba(251,250,242,.96)';
    ctx.strokeText(name,x,y);ctx.fillStyle=ink;ctx.fillText(name,x,y);
   }
   const length=scaleOf(90/k),x=20,y=h-24;
   ctx.fillStyle=ink;ctx.fillRect(x,y,k*length,2);ctx.font='12px Segoe UI';ctx.textAlign='left';
   ctx.fillText(distText(length),x,y-11);
  }
  const [x,y,,az,el,d]=this.view,focus=this.marker||[x,y];
  const cx=px(focus[0]),cy=py(focus[1]);
  const l=clamp(k*d*Math.cos(el*Math.PI/180)*.5,mini?9:18,mini?35:79);
  ctx.save();ctx.translate(cx,cy);ctx.rotate(-az*Math.PI/180);
  ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,l,Math.PI*.34,Math.PI*.66);ctx.closePath();
  ctx.fillStyle='rgba(176,76,34,.28)';ctx.fill();
  ctx.beginPath();ctx.arc(0,0,mini?3:5.7,0,Math.PI*2);
  ctx.lineWidth=mini?1.5:2.5;ctx.strokeStyle='#fffef6';ctx.fillStyle=warm;ctx.fill();ctx.stroke();ctx.restore();
 }
}
function insidePoly(x,y,p){
 let on=false;
 for(let j=p.length-1,i=0;i<p.length;j=i++){
  const a=p[j],b=p[i];
  if((a[1]>y)!=(b[1]>y)&&x<(a[0]-b[0])*(y-b[1])/(a[1]-b[1])+b[0])on=!on;
 }
 return on;
}

export class Labels{
 constructor(root,site,go){
  this.root=root;this.site=site;this.on=true;
  this.list=labelPlaces(site);this.widgets=[];
  for(let i=0;i<20;i++){
   const el=document.createElement('button');el.className='pin';
   el.addEventListener('click',()=>{if(el.place)go(el.place)});
   el.hidden=true;root.appendChild(el);this.widgets.push(el);
  }
 }
 update(engine,view,excluded){
  const [, , , ,el,d]=view;
  const w=innerWidth,h=innerHeight,phone=w<700;
  const enabled=this.on&&engine.mode==='orbit'&&d>240&&el>18&&this.root.offsetParent;
  const occupied=[];let index=0;
  if(enabled)for(let i=0;i<this.list.length;i++){
   if(d>2500&&i>9||d>970&&i>29||d>560&&i>48||d<=350&&i>17)break;
   const p=this.list[i];
   if(excluded===p.id||p.foot&&!engine.layers.visibility.get('buildings'))continue;
   const pt=engine.project(p.x,p.y,p.height?p.ground+p.height:p.z+6);
   if(!pt)continue;
   const [x,y]=pt,label=text(p),hw=label.length*(phone?5.8:6.55)+14;
   const lift=phone?14:d>2100?22:18;
   const top=y-lift-26;
   if(x<hw+12||x>w-hw-(phone?43:89)||top<(phone?114:88)||y>h-(phone?155:151))continue;
   if((x<255&&y>h-225||x>w-250&&y>h-244)&&!phone)continue;
   const r=[x-hw-6,top-5,x+hw+6,y+5];
   if(occupied.some(b=>boxOverlap(b,r)))continue;
   occupied.push(r);const btn=this.widgets[index++];
   if(btn.place!==p){btn.textContent=label;btn.place=p}
   btn.hidden=false;
   btn.style.transform='translate3d('+Math.round(x)+'px,'+Math.round(y-lift)+'px,0) translate(-50%,-100%)';
   btn.style.setProperty('--lift',lift+'px');
   if(index>=(phone?6:d>2400?9:16))break;
  }
  for(let i=index;i<this.widgets.length;i++)this.widgets[i].hidden=true;
 }
}
