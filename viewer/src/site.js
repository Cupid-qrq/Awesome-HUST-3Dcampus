// Gazetteer, plan coordinates and the model's original 4-m terrain field.
import {readLocal as get} from './resources.js';
const numerals='零一二三四五六七八九';
export function normal(value){
 return String(value||'').normalize('NFKC').toLowerCase()
 .replace(/[〇零一二三四五六七八九十]+/g,s=>{
   const i=s.indexOf('十'),digits=q=>Array.from(q,c=>Math.max(0,numerals.indexOf(c))).join('');
   if(i===-1) return digits(s);
   return String((Number(digits(s.slice(0,i)))||1)*10+Number(digits(s.slice(i+1))));
 }).replace(/[\s.,·。()，\-_#号]/g,'');
}
const valid=(v,min,max)=>Math.max(min,Math.min(max,v));
function inside(x,y,p){
 let b=false;
 for(let i=0,j=p.length-1;i<p.length;j=i++){
  const a=p[i],c=p[j];
  if((a[1]>y)!=(c[1]>y)&&x<(c[0]-a[0])*(y-a[1])/(c[1]-a[1])+a[0]) b=!b;
 }
 return b;
}
export class Site{
 static async load(){
  let [book,info,b,walks,meshMetrics]=await Promise.all([get('catalog.json'),get('elev.json'),get('elev.bin','arrayBuffer'),get('walks.json'),get('meshmetrics.json')]);
  return new Site({...book,walks,meshMetrics},info,new Int16Array(b));
 }
 constructor(book,info,elev){
  Object.assign(this,book);
  this.grid=info;this.elev=elev;
  this.byId=new Map(book.places.map(p=>[p.id,p]));
  this.viewMap=new Map(book.poses.map(p=>[p.id,p]));
  this.spots=new Map(book.poses.map((p,i)=>[p.feature,{...p,seq:i}]));
  this.index=book.places.map(v=>{
   const b=this.spots.get(v.id);
   const searchable=[v.name,b?.title,...(v.alias||'').split(' '),v.addr,...(v.py||'').split(' '),v.id].filter(Boolean).map(normal);
   return {v,primary:[normal(v.name),normal(b?.title)],searchable,group:[v.group,v.zone].map(normal),priority:b?6:v.name?3:0};
  });
  this.lakes=book.waters.flatMap(w=>w.p.map(loops=>{
   const xs=loops[0].map(a=>a[0]),ys=loops[0].map(a=>a[1]);
   return {level:w.level,loops,x0:Math.min(...xs),x1:Math.max(...xs),y0:Math.min(...ys),y1:Math.max(...ys)};
  }));
 }
 search(raw,limit=48){
  const q=normal(raw);
  if(!q)return this.poses.filter(p=>p.id!=='all').map(p=>this.byId.get(p.feature)).filter(Boolean);
  const results=[];
  for(const row of this.index){
   let best=0;
   for(const name of row.searchable){
    const i=name.indexOf(q);
    if(i<0)continue;
    const score=(q===name?100:i===0?70:45)-Math.min(12,(name.length-q.length)*1.25)+(row.primary.includes(name)?10:0);
    best=Math.max(best,score);
   }
   if(!best&&row.group.some(p=>p.includes(q)))best=10;
   if(!best&&normal(row.group.join('')+row.v.title).includes(q))best=8;
   if(best)results.push([best+row.priority,row.v]);
  }
  return results.sort((a,b)=>b[0]-a[0]).slice(0,limit).map(pair=>pair[1]);
 }
 ground(x,y,water=true){
  const grid=this.grid,a=this.elev,m=grid.nx;
  const i=valid((x-grid.x0)/grid.step,0,m-1.001),j=valid((y-grid.y0)/grid.step,0,grid.ny-1.001);
  const k=Math.floor(j)*m+Math.floor(i),u=i%1,v=j%1;
  let z=(u+v<1?a[k]*(1-u-v)+a[k+1]*u+a[k+m]*v:
    a[k+m+1]*(u+v-1)+a[k+1]*(1-v)+a[k+m]*(1-u))*.01;
  if(water)for(const w of this.lakes){
   if(w.x0<=x&&w.x1>=x&&w.y0<=y&&w.y1>=y&&inside(x,y,w.loops[0])&&!w.loops.slice(1).some(r=>inside(x,y,r)))z=Math.max(z,w.level);
  }
  return z;
 }
 onLand(x,y){return inside(x,y,this.land);}
 nearby(x,y,max=60){
  let best=null,d=max;
  for(const p of this.places){
   if(!p.name||p.group==='片区'||p.group==='全貌')continue;
   const dist=Math.hypot(p.x-x,p.y-y);
   if(dist<d){best=p;d=dist}
  }
  return best;
 }
 routeHeight(p){return p.map(([x,y])=>[x,this.ground(x,y)+.32,-y])}
}
export const sourceNames={
 'OSM-levels':'开放街图楼层记录','GBA+type':'GBA 高度与建筑类型推算',
 'reference':'公开资料综合判断','photo/type':'影像与建筑类型估计',
 'type':'同类建筑估计','OSM-height':'开放街图高度记录','interpretation':'场地与照片推定'
};
export const distText=d=>d>=1000?(d/1000).toFixed(2)+' km':d>=100?Math.round(d)+' m':d.toFixed(1)+' m';
export const scaleOf=m=>{let base=10**Math.floor(Math.log10(m));return (m>=base*5?5:m>=base*2?2:1)*base};
export const clamp=valid;
