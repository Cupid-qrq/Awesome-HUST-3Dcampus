// Vertical section through the *current meshes*. Intersect triangles with the
// vertical plane once, then sample each resulting segment into a height profile.
// Runtime is proportional to the visible geometry, not triangles × ray samples.
import {Vector3} from 'three';
import {clamp,distText} from './site.js';
const sampleLines=[
 ['南门广场 → 喻家山',-875.5,-710,-424,644],
 ['东九楼 → 韵苑',357,-135,1136,-45],
 ['西十二楼 → 南一楼',-1602,-681,-812,-543]
];
const color={ground:'#9ab08b',water:'#62a6b7',bridges:'#906947',roads:'#867751',buildings:'#235b4b',axis:'#205646',landmarks:'#205646',sports:'#b8754f',gardens:'#587956',works:'#8b8069',meadow:'#b4b747',extras:'#627e5a'};
const names={ground:'地形',water:'水面',bridges:'桥梁',roads:'道路',buildings:'校内建筑',axis:'中轴建筑',landmarks:'重点建筑',sports:'运动场地',gardens:'园景',works:'场地建筑',meadow:'花田',extras:'附属构件'};
const allowed=new Set(Object.keys(names));
function intersects(box,row,length,margin=0){
 const [a,b,c,d]=row,{min,max}=box;
 const lo=d+(a>0?min.x:max.x)*a+(b>0?min.y:max.y)*b+(c>0?min.z:max.z)*c;
 if(lo>length+margin)return false;
 const hi=d+(a>0?max.x:min.x)*a+(b>0?max.y:min.y)*b+(c>0?max.z:min.z)*c;
 return hi>=-margin;
}
export function profileAt(start,end,site,layers,N=1536){
 const dx=end.x-start.x,dz=end.z-start.z,L=Math.hypot(dx,dz);
 if(L<.05)return null;
 const ux=dx/L,uz=dz/L;
 const strip=new Array(N+1),step=L/N;
 for(let i=0;i<=N;i++){
  const x=start.x+dx*i/N,n=-start.z-dz*i/N;
  const base=site.ground(x,n,false);
  strip[i]={s:i*step,x,n,base,h:base,kind:'ground',id:'',inside:site.onLand(x,n)};
 }
 const side=new Float64Array(3),run=new Float64Array(3),alt=new Float64Array(3);
 const crossS=new Float64Array(3),crossZ=new Float64Array(3);
 for(const mesh of layers.hits){
  const kind=mesh.userData.layerName;
  if(!allowed.has(kind)||!layers.items.get(kind)?.visible)continue;
  const geo=mesh.geometry,M=mesh.matrixWorld.elements;
  if(!geo.boundingBox)geo.computeBoundingBox();
  // Project local vertex coordinates onto the distance and transverse axes.
  const row=(a,b)=>[M[0]*a+M[2]*b,M[4]*a+M[6]*b,M[8]*a+M[10]*b,(M[12]-start.x)*a+(M[14]-start.z)*b];
  const transverse=row(-uz,ux),tangent=row(ux,uz);
  if(!intersects(geo.boundingBox,transverse,0,.0001)||!intersects(geo.boundingBox,tangent,L,.0001))continue;
  const pos=geo.attributes.position,index=geo.index?.array;
  const size=index?index.length:pos.count;
  const key=mesh.userData.key;
  const [a,b,c,d]=transverse,[e,f,g,h]=tangent;
  for(let i=0;i+2<size;i+=3){
   for(let j=0;j<3;j++){
    const id=index?index[i+j]:i+j;
    const x=pos.getX(id),y=pos.getY(id),z=pos.getZ(id);
    side[j]=a*x+b*y+c*z+d;
    run[j]=e*x+f*y+g*z+h;
    alt[j]=M[1]*x+M[5]*y+M[9]*z+M[13];
   }
   if((side[0]>=0)===(side[1]>=0)&&(side[1]>=0)===(side[2]>=0))continue;
   let k=0;
   for(let j=0;j<3;j++){
    const other=(j+1)%3;
    if((side[j]>=0)===(side[other]>=0))continue;
    const t=side[j]/(side[j]-side[other]);
    crossS[k]=run[j]+(run[other]-run[j])*t;
    crossZ[k]=alt[j]+(alt[other]-alt[j])*t;k++;
   }
   if(k!==2)continue;
   const low=crossS[0]<=crossS[1]?0:1,high=1-low;
   const s=crossS[low],t=crossS[high],z=crossZ[low];
   if(t<0||s>L||t-s<1e-8)continue;
   const m0=Math.max(0,Math.ceil(s/step)),m1=Math.min(N,Math.floor(t/step));
   const m=(crossZ[high]-z)/(t-s);
   for(let j=m0;j<=m1;j++){
    const pt=strip[j],v=z+m*(pt.s-s);
    if(v>pt.h&&pt.inside){pt.h=v;pt.kind=kind;pt.id=key}
   }
  }
 }
 return {strip,L,start,end};
}
const by=k=>document.getElementById(k);
export class Profile{
 constructor(engine,site,draw,focus){
  this.site=site;this.engine=engine;
  this.canvas=by('profile');this.frame=by('sectionBox');
  this.data=null;this.marker=null;this.draw=draw;
  sampleLines.forEach(([text,x,y,a,b])=>{
   const btn=document.createElement('button');btn.textContent=text;
   btn.onclick=()=>{
    const p=(x,y)=>new Vector3(x,site.ground(x,y),-y);
    focus([p(x,y),p(a,b)]);
   };
   by('examples').append(btn);
  });
  this.canvas.onpointermove=this.canvas.onpointerdown=e=>{
   if(!this.data||!this.width)return;
   const r=this.canvas.getBoundingClientRect(),strip=this.data.strip;
   const k=clamp((e.clientX-r.x-this.left)/this.width,0,1);
   this.at=Math.round((strip.length-1)*k);
   this.marker=strip[this.at];this.paint();this.draw();
  };
  this.canvas.onpointerleave=()=>{this.at=null;this.marker=null;this.paint();this.draw()};
  by('saveProfile').onclick=()=>this.save();
  by('collapseProfile').onclick=()=>{
   const small=this.frame.classList.toggle('small');
   by('collapseProfile').textContent=small?'展开':'收起';
   if(!small)this.paint();
  };
  new ResizeObserver(()=>this.paint()).observe(this.canvas);
 }
 show(active,points){
  this.at=null;this.marker=null;
  by('examples').hidden=!active||points.length>0;
  const result=active&&points.length===2?profileAt(...points,this.site,this.engine.layers):null;
  this.data=result;
  this.frame.hidden=!result;
  if(result)this.paint();
 }
 label(p){
  const item=p.id&&this.site.byId.get(p.id);
  return item?.title||names[p.kind]||'场地';
 }
 paint(){
  if(!this.data||this.frame.hidden)return;
  const {strip,L,start,end}=this.data;
  const cv=this.canvas,w=cv.clientWidth,h=cv.clientHeight;
  if(!w||!h)return;
  const scale=clamp(window.devicePixelRatio||1,1.35,2.5);
  cv.width=w*scale;cv.height=h*scale;
  const ctx=cv.getContext('2d');ctx.scale(scale,scale);
  this.left=39;this.width=w-this.left-13;
  let min=Infinity,max=-Infinity,peak=null;
  for(const p of strip)if(p.inside){if(p.h>max){peak=p;max=p.h}min=Math.min(min,p.base)}
  if(!peak)return;
  min=Math.min(min,start.y,end.y);max=Math.max(max,start.y,end.y);
  const dz=Math.max(2,max-min),minZ=min-dz*.15,maxZ=max+dz*.15;
  const px=s=>this.left+s/L*this.width,py=z=>h-18-(z-minZ)/(maxZ-minZ)*(h-23);
  ctx.font='11px Segoe UI, Microsoft YaHei, sans-serif';
  ctx.fillStyle='#536f65';ctx.textAlign='right';ctx.textBaseline='middle';
  ctx.lineWidth=1;ctx.strokeStyle='#164c3d24';
  const rule=(x,y,a,b)=>{ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.stroke()};
  for(const t of [1,.5,0]){
   const z=min+dz*t,y=py(z);ctx.fillText(z.toFixed(dz>25?0:1),this.left-8,y);
   rule(this.left,y,w-10,y);
  }
  const width=this.width/(strip.length-1);
  for(const p of strip){
   if(!p.inside)continue;
   const x=px(p.s),base=py(p.base),top=py(p.h);
   ctx.fillStyle=color.ground;ctx.fillRect(x,base,width+.82,h-18-base);
   if(p.kind!=='ground'){
    ctx.fillStyle=color[p.kind];ctx.fillRect(x,top,width+.82,Math.max(1.1,base-top));
   }
  }
  ctx.fillStyle='#4b655d';
  const ticks=w<500?2:4;
  for(let i=0;i<=ticks;i++){
   ctx.textAlign=i===ticks?'right':i===0?'left':'center';
   ctx.fillText(i===0?'A   0 m':(i===ticks?'B   ':'')+distText(L*i/ticks),px(L*i/ticks),h-6);
  }
  ctx.strokeStyle='#ad5c34';ctx.lineWidth=1.4;ctx.setLineDash([5,4]);
  rule(px(0),py(start.y),px(L),py(end.y));ctx.setLineDash([]);
  const p=this.marker||peak;
  if(this.marker){
   ctx.strokeStyle='#173e35';ctx.lineWidth=1;rule(px(p.s),3,px(p.s),h-18);
  }
  ctx.fillStyle='#ba512b';ctx.beginPath();ctx.arc(px(p.s),py(p.h),3.9,0,Math.PI*2);ctx.fill();
  ctx.strokeStyle='#fffdf3';ctx.stroke();
  const name=this.label(p);
  by('sectionReading').textContent=this.marker?
    (p.inside?distText(p.s)+'  ·  '+name+'  '+p.h.toFixed(1)+' m':'模型外'):
    (w<437?'最高 ':'沿线最高点　')+max.toFixed(1)+' m'+(w>460?'　·　'+name:'');
  by('sectionScale').textContent='高程 m　·　纵向比例 ×'+(((h-23)/(maxZ-minZ))/(this.width/L)).toFixed(2);
 }
 save(){
  if(!this.data)return;
  const text=v=>'"'+String(v).replace(/"/g,'""')+'"';
  const lines=['水平桩距_m,东_m,北_m,地面模型高程_m,可见表面高程_m,类型,对象编号,名称'];
  for(const p of this.data.strip){
   const a=[p.s,p.x,p.n].map(x=>x.toFixed(3));
   lines.push(a.concat(p.inside?[p.base.toFixed(3),p.h.toFixed(3),names[p.kind],text(p.id),text(this.label(p))]:['','','模型外','','']).join(','));
  }
  const a=document.createElement('a');
  a.download='华中科技大学 · 模型剖面.csv';
  a.href=URL.createObjectURL(new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'}));
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
 }
}
