'use strict';
(()=>{
const $=id=>document.getElementById(id),cv=$('canvas'),g=cv.getContext('2d',{alpha:false});
const name='maptiles/',W=3776,H=2816,west=-2208,north=1760;
const bound=(a,l,h)=>Math.max(l,Math.min(h,a)),ratio=()=>Math.min(2,devicePixelRatio||1);
const screen=([x,y])=>[(x-cx)*px+innerWidth/2,(cy-y)*px+innerHeight/2];
const world=([x,y])=>[(x-innerWidth*.5)/px+cx,(innerHeight*.5-y)/px+cy];
const tiny=()=>innerWidth<=756;
const places=window.BUILDINGS,lookup=new Map(places.map(q=>[q.id,q]));
function normal(s){
 const ns='零一二三四五六七八九';
 return s.normalize('NFKC').toLowerCase().replace(/[零〇一二三四五六七八九十]+/g,w=>{
  const i=w.indexOf('十'),d=q=>Array.from(q,k=>Math.max(0,ns.indexOf(k))).join('');
  return i<0?d(w):String((Number(d(w.slice(0,i)))||1)*10+Number(d(w.slice(i+1))))
 }).replace(/[\s号·#]/g,'')
}
for(const [i,q]of places.entries()){
 const [number,modules]=window.SHEETS[q.id];
 q.pg=number;q.order=i;q.foot=modules;q.words=[q.id,q.alias,q.py,q.title,q.zone].map(normal);
 q.path=new Path2D();
 for(const rings of modules)for(const ring of rings){
  ring.forEach(([x,y],j)=>j?q.path.lineTo(x,y):q.path.moveTo(x,y));q.path.closePath()
 }
 if(!modules.length)q.path.ellipse(q.x,q.y,13,13,0,0,Math.PI*2)
}
let px=1,cx=-320,cy=352,fit=.2,pin=null,over=null,inMeasure=false,closed=false,chain=[],mouse=null,lastLabels=[];
const cache=new Map(),pointers=new Map();
let dirty=false,showNames=true,showOutlines=false;
function update(){
 if(dirty)return;
 dirty=true;requestAnimationFrame(()=>{dirty=false;draw()})
}
function tx(z,x,y){
 const id=z+'-'+x+'-'+y;
 if(cache.has(id))return cache.get(id);
 const i=new Image();
 i.decoding='async';i.onload=update;i.onerror=()=>{$('message').hidden=false;$('message').textContent='图块不可用，请检查 maptiles 目录'};
 i.src=name+id+'.jpg';cache.set(id,i);
 if(cache.size>114)for(const [key]of cache)if(+key[0]>1){cache.delete(key);break}
 return i
}
function fitArea(){
 fit=Math.max(.025,Math.min((innerWidth-16)/W,(innerHeight-(tiny()?177:156))/H))
}
function resize(){
 const r=px/fit;
 cv.width=Math.round(innerWidth*ratio());cv.height=Math.round(innerHeight*ratio());fitArea();
 px=bound(fit*r,fit,9);update()
}
function center(x,y,d){
 document.querySelector('#preset .on')?.classList.remove('on');
 px=bound(d,fit,9);cx=bound(x,west,west+W);cy=bound(y,north-H,north);update()
}
function zoom(pt,factor){
 const [x,y]=world(pt),d=bound(px*factor,fit,9);
 center(x-(pt[0]-innerWidth*.5)/d,y+(pt[1]-innerHeight*.5)/d,d)
}
function origin(k){
 const [x,y,w,h]=({all:[-320,352,3776,2816],west:[-1433,-180,1285,1486],middle:[-669,-244,1280,1290],east:[790,-98,1462,1404],hill:[-453,646,1518,1250]})[k];
 const d=k==='all'?fit:Math.min(innerWidth/(w*(tiny()?.83:1)),(innerHeight-122)/h);
 pin=null;over=null;$('info').hidden=true;
 center(x,y-(tiny()?-2:6)/d,d);
 for(const a of document.querySelectorAll('[data-key]'))a.classList.toggle('on',a.dataset.key===k);
 address()
}
function address(){
 const q=pin?'?id='+encodeURIComponent(pin.id):'';
 try{history.replaceState(null,'',location.pathname+q)}catch{}
}
function tileLayer(z,x0,y0){
 const n=2**z,tw=W*px/n,th=H*px/n;
 const i0=Math.max(0,Math.floor(-x0/tw)),j0=Math.max(0,Math.floor(-y0/th));
 const i1=Math.min(n,Math.ceil((innerWidth-x0)/tw)),j1=Math.min(n,Math.ceil((innerHeight-y0)/th));
 let count=0;
 for(let y=j0;y<j1;y++)for(let x=i0;x<i1;x++){
   const im=tx(z,x,y);
   if(!im.complete||!im.naturalWidth){count++;continue}
   const X=Math.round((x0+x*tw)*ratio())/ratio(),Y=Math.round((y0+y*th)*ratio())/ratio();
   const right=Math.round((x0+(x+1)*tw)*ratio())/ratio(),bottom=Math.round((y0+(y+1)*th)*ratio())/ratio();
   g.drawImage(im,X,Y,right-X,bottom-Y)
 }
 return count
}
function roof(p,bold){
 g.lineWidth=(bold?2.15:1.05)/px;
 g.strokeStyle=bold?'#f91':showNames?'#f8f7e6be':'#fffce7bc';
 g.fillStyle=bold?'#ffc15248':'#172c290f';
 g.fill(p.path,'evenodd');g.stroke(p.path)
}
function disk(x,y,r,col,rim='#fff'){
 g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.fillStyle=col;g.fill();g.lineWidth=1.5;g.strokeStyle=rim;g.stroke()
}
function label(p){
 const [x,y]=screen([p.x,p.y]),high=p===pin||p===over;
 if(x<-60||x>innerWidth+60||y<-30||y>innerHeight+30)return;
 if(!high&&(!p.known||!showNames||!p.custom&&px<.47||px<.32&&p.order>14||px<.7&&p.title.length>12))return;
 const size=high?14:tiny()?11.5:px>1.7?13:12;
 g.font='500 '+size+'px "Microsoft YaHei","Segoe UI",sans-serif';
 const name=p.title.length>17?p.title.slice(0,16)+'…':p.title;
 const w=g.measureText(name).width+17,h=size+9,l=x-w/2,t=y-h-7;
 if(!high&&(l<4||l+w>innerWidth-4||t<5||t+h>innerHeight-6))return;
 if(!high&&(tiny()&&t<108||!tiny()&&t<97&&(l<276||l+w>innerWidth-700)))return;
 if(!high&&pin&&(tiny()&&t+h>innerHeight-310||!tiny()&&l<369&&t<380))return;
 if(!high&&lastLabels.some(b=>b.x1>l-5&&b.x0<l+w+5&&b.y1>t-6&&b.y0<t+h+5))return;
 lastLabels.push({x0:l,x1:l+w,y0:t,y1:t+h+7,p});
 disk(x,y,high?4.5:2.8,high?'#bf5121':'#37624a');
 g.beginPath();g.roundRect(l,t,w,h,5);
 g.fillStyle=high?'#153d32':'#fffdf1ea';g.shadowBlur=4;g.shadowColor='#152d2561';g.fill();g.shadowBlur=0;
 g.fillStyle=high?'#fff':'#193d30';g.textAlign='center';g.textBaseline='middle';g.fillText(name,x,t+.5*h-.2)
}
function along(){
 if(!chain.length)return;
 const points=chain.map(screen),[x0,y0]=points[0];
 g.beginPath();g.moveTo(x0,y0);
 for(const t of points.slice(1))g.lineTo(...t);
 if(closed){g.closePath();g.fillStyle='#fed66038';g.fill()}
 else if(mouse&&pointers.size===0)g.lineTo(...mouse);
 g.strokeStyle='#17382b';g.lineWidth=4.5;g.stroke();g.strokeStyle='#ffe190';g.lineWidth=2.4;g.stroke();
 points.forEach(([x,y],i)=>disk(x,y,i?4.5:6,i?'#b74d22':'#1a5640'))
}
function draw(){
 g.setTransform(ratio(),0,0,ratio(),0,0);
 g.fillStyle='#cacbcd';g.fillRect(0,0,innerWidth,innerHeight);
 const [x0,y0]=screen([west,north]);
 const z=bound(Math.ceil(Math.log2(px*ratio()*4)-.12),0,4);
 let missing=0;
 for(let i=0;i<=z;i++)missing=tileLayer(i,x0,y0);
 cv.dataset.level=z;cv.dataset.pending=missing;
 g.save();g.translate(innerWidth*.5-px*cx,innerHeight*.5+px*cy);g.scale(px,-px);
 if(showOutlines)for(const p of places)roof(p,false);
 for(const p of [pin,over])if(p)roof(p,true);
 g.restore();
 lastLabels=[];if(pin)label(pin);if(over&&over!==pin)label(over);
 if(showNames)for(const p of places)if(p!==pin&&p!==over)label(p);
 along();const max=(tiny()?66:112)/px,p=10**Math.floor(Math.log10(max));
 const u=[5,2,1].find(v=>v*p<=max)*p;
 $('length').textContent=u+' m';$('line').style.width=px*u+'px';
 $('plus').disabled=px>=9;$('minus').disabled=px<=fit;
}
function hit(s){
 for(const b of lastLabels)if(s[0]>=b.x0&&s[0]<=b.x1&&s[1]>=b.y0&&s[1]<=b.y1)return b.p;
 const [x,y]=world(s);let winner=null,dist=11;
 g.save();g.setTransform(1,0,0,1,0,0);
 for(const q of places){
  if(Math.abs(q.x-x)>q.size[0]+17||Math.abs(q.y-y)>q.size[1]+17)continue;
  if(g.isPointInPath(q.path,x,y,'evenodd')){winner=q;break}
  const r=Math.hypot(q.x-x,q.y-y)*px;
  if(r<dist){winner=q;dist=r}
 }
 g.restore();return winner
}
function select(p,move=true){
 pin=p;over=null;$('info').hidden=!p;address();
 if(p){
  if(inMeasure)measure(false);
  const [x,y,z]=p.size;
  $('where').textContent=p.zone+'　/　'+p.group+'　·　'+p.id;
  $('title').textContent=p.title;
  $('dimensions').replaceChildren();
  [x,y,z].forEach((d,i)=>{
   const a=document.createElement('span');a.textContent=['东西跨度','南北跨度','最高点距基面'][i]+' / m';
   const b=document.createElement('b');b.textContent=d.toFixed(2);a.append(b);$('dimensions').append(a)
  });
  $('position').textContent='E '+p.x.toFixed(2)+'　N '+p.y.toFixed(2)+'　·　模型米制坐标';
  $('inCampus').href='index.html?place='+p.id;$('solo').href='index.html?building='+p.id;
  $('sheet').href='../output/pdf/HUST-Buildings.pdf#page='+p.pg;$('sheet').textContent='图纸 '+p.pg+' ↗';
  $('compare').href='buildings.html?ids='+p.id+'&face=p';
  if(move){
   const zf=bound(Math.min((innerWidth-(tiny()?75:Math.min(506,innerWidth*.45)))/Math.max(50,x*1.5),(innerHeight-(tiny()?382:170))/Math.max(70,y*1.5)),fit,4.1);
   center(p.x-(tiny()?0:Math.min(128,innerWidth*.09))/zf,p.y-(tiny()?91:0)/zf,zf)
  }
 }
 update()
}
function dismiss(){ $('results').hidden=true;$('query').blur() }
function search(){
 const t=normal($('query').value),box=$('results');
 box.replaceChildren();box.hidden=false;
 const terms=places.filter(q=>q.words.some(s=>s.includes(t))).sort((a,b)=>Number(b.words.includes(t))-Number(a.words.includes(t)));
 if(!terms.length){const p=document.createElement('p');p.textContent='没有匹配的建筑';box.append(p)}
 for(const p of terms.slice(0,32)){
   const b=document.createElement('button');b.textContent=p.title;const s=document.createElement('small');s.textContent=p.known?p.zone:p.id;b.append(s);
   b.onclick=()=>{select(p);dismiss();$('query').value=''};box.append(b)
 }
 box.querySelector('button')?.classList.add('current')
}
$('query').oninput=search;$('query').onfocus=search;
$('query').onkeydown=e=>{
 const choices=[...$('results').querySelectorAll('button')];
 const i=choices.findIndex(a=>a.classList.contains('current'));
 if(e.key==='Enter'){choices[i]?.click();e.preventDefault()}
 if(e.key==='Escape'){e.stopPropagation();dismiss()}
 if(e.key.startsWith('Arrow')&&i>=0){
    const d=e.key==='ArrowDown'?1:e.key==='ArrowUp'?-1:0;if(!d)return;
    choices[i].classList.remove('current');const b=choices[(i+d+choices.length)%choices.length];
    b.classList.add('current');b.scrollIntoView({block:'nearest'});e.preventDefault()
 }
};
window.addEventListener('pointerdown',e=>{if(!$('search').contains(e.target))dismiss()});
function recalc(){
 let v=0,area=0;
 if(chain.length>1)for(let i=0;i<chain.length;i++){
  const [x,y]=chain[i],[a,b]=chain[(i+1)%chain.length];
  if(i<chain.length-1||closed)v+=Math.hypot(a-x,b-y);
  area+=x*b-a*y
 }
 $('distance').textContent=(closed?'周长 ':'长度 ')+v.toFixed(2)+' m';
 $('area').textContent=closed?'面积 '+(Math.abs(area)*.5).toFixed(2)+' ㎡':chain.length+' 个测点';
 $('loop').disabled=closed||chain.length<3;$('undo').disabled=$('erase').disabled=chain.length===0;
 update()
}
function measure(active){
 inMeasure=active;over=null;mouse=null;
 document.body.classList.toggle('measuring',active);
 $('ruler').setAttribute('aria-pressed',String(active));$('readout').hidden=!active;
 if(active)select(null);
 chain=[];closed=false;recalc()
}
$('ruler').onclick=()=>measure(!inMeasure);$('end').onclick=()=>measure(false);
$('erase').onclick=()=>{closed=false;chain=[];recalc()};$('undo').onclick=()=>{if(closed)closed=false;else chain.pop();recalc()};
$('loop').onclick=()=>{if(chain.length>=3)closed=true;recalc()};
$('label').onclick=()=>{$('label').setAttribute('aria-pressed',String(showNames=!showNames));update()};
$('outline').onclick=()=>{$('outline').setAttribute('aria-pressed',String(showOutlines=!showOutlines));update()};
$('close').onclick=()=>select(null);
for(const b of document.querySelectorAll('[data-key]'))b.onclick=()=>origin(b.dataset.key);
$('home').onclick=()=>origin('all');
for(const k of ['plus','minus'])$(k).onclick=()=>zoom([innerWidth*.5,innerHeight*.5],k==='plus'?1.6:1/1.6);
let start=null,moved=false,clickId,lastTap=null;
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const midpoint=(a,b)=>[(a[0]+b[0])*.5,(a[1]+b[1])*.5];
const pos=e=>[e.clientX,e.clientY];
cv.oncontextmenu=e=>e.preventDefault();
cv.onpointerdown=e=>{
 if(e.button!==0)return;
 cv.setPointerCapture(e.pointerId);pointers.set(e.pointerId,pos(e));start=pos(e);moved=pointers.size>1;
 if(moved)clearTimeout(clickId)
};
cv.onpointermove=e=>{
 const s=pos(e),[x,y]=world(s);mouse=s;
 $('coords').hidden=false;
 $('coords').textContent='E '+x.toFixed(1)+'　 N '+y.toFixed(1)+'　m';
 if(pointers.has(e.pointerId)){
  const a=pointers.get(e.pointerId);pointers.set(e.pointerId,s);
  if(pointers.size===1){center(cx-(s[0]-a[0])/px,cy+(s[1]-a[1])/px,px)}
  else{
    const b=[...pointers.entries()].find(([i])=>i!==e.pointerId)[1];
    const old=midpoint(a,b),now=midpoint(s,b),r=dist(s,b)/Math.max(1,dist(a,b));
    zoom(old,r);center(cx-(now[0]-old[0])/px,cy+(now[1]-old[1])/px,px);
  }
  if(dist(start,s)>5)moved=true;
  over=null;cv.classList.remove('active');update()
 }else if(!inMeasure){
  const q=hit(s);cv.classList.toggle('active',!!q);
  if(q!==over){over=q;update()}
 }else update()
};
cv.onpointercancel=e=>{pointers.delete(e.pointerId);moved=true};
cv.onpointerleave=()=>{mouse=over=null;$('coords').hidden=true;update()};
cv.onpointerup=e=>{
 if(!pointers.has(e.pointerId))return;
 pointers.delete(e.pointerId);
 if(moved||pointers.size)return;
 const s=pos(e),now=performance.now();
 if(inMeasure){
   if(closed){chain=[];closed=false}
   if(chain.length>2&&dist(screen(chain[0]),s)<13)closed=true;
   else chain.push(world(s));recalc();return
 }
 if(lastTap&&now-lastTap.at<308&&dist(s,lastTap.s)<20){
   clearTimeout(clickId);lastTap=null;zoom(s,2.2);return
 }
 lastTap={s,at:now};
 const p=hit(s);clearTimeout(clickId);clickId=setTimeout(()=>select(p),242)
};
cv.addEventListener('wheel',e=>{e.preventDefault();clearTimeout(clickId);zoom(pos(e),Math.exp(-bound(e.deltaY*(e.deltaMode?18:1),-275,275)*.0021))},{passive:false});
window.addEventListener('resize',resize);
window.addEventListener('keydown',e=>{
 if(e.target.matches('input'))return;
 if(e.key==='/'){e.preventDefault();$('query').focus()}
 if(e.key==='Escape'){document.body.classList.remove('hidden');if(inMeasure)measure(false);else select(null);dismiss()}
 if(e.key.toLowerCase()==='h')document.body.classList.toggle('hidden');
 if(e.key==='Home')origin('all');
 if(e.key==='+'||e.key==='=')$('plus').click();if(e.key==='-')$('minus').click();
});
const query=new URLSearchParams(location.search),first=lookup.get(query.get('id'));
resize();origin('all');if(first)select(first)
})();
