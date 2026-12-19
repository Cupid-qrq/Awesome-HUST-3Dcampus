// File-friendly exhibition. Native projected cube faces also work without WebGL.
(()=>{
'use strict';
const G=window.CAMPUS_GUIDE, $=k=>document.getElementById(k);
const modes={plates:'取景点',stations:'全景机位',chapters:'影片章节'};
const routes=['plates','stations','chapters'];
const R=Math.PI/180,clamp=(a,l,h)=>Math.max(l,Math.min(h,a)),two=v=>String(v).padStart(2,'0');
const draw=(el,k,label)=>{
 const d={
  plus:'M5 12h14M12 5v14',minus:'M5 12h14',next:'m9 5 7 7-7 7',prev:'m15 5-7 7 7 7',close:'M6 6l12 12M18 6 6 18',
  expand:'M13 3h8v8M21 3l-8 8M3 13v8h8M3 21l8-8',reduce:'M21 11h-8V3m0 8 8-8M3 13h8v8m0-8-8 8',
  full:'M3 9V3h6m6 0h6v6m0 6v6h-6M9 21H3v-6',focus:'M3 12h5m8 0h5M12 3v5m0 8v5M5 12a7 7 0 1 0 14 0 7 7 0 1 0-14 0',
  sign:'M12 4V2m0 12v7M4 5h12l5 4-5 4H4Z',rotate:'M18 15c4-1 4-6 0-8S3 4 3 11s9 7 12 6l-3 3m3-3-3-3',
  menu:'M4 6h1M4 12h1M4 18h1M9 6h11M9 12h11M9 18h11',external:'M8 5H4v15h15v-4M10 14l10-10m0 0h-8m8 0v8',
  box:'m12 2 9 5v10l-9 5-9-5V7ZM3 7l9 5 9-5m-9 5v10'
 };
 el.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.65"><path d="'+d[k]+'"/></svg>';
 if(label)el.title=label;
 if(el.title)el.setAttribute('aria-label',el.title);
};
document.querySelectorAll('[data-icon]').forEach(el=>draw(el,el.dataset.icon));
const toggle=(k,b)=>$(k).setAttribute('aria-pressed',String(b));
let mode='',idx=0,serial=0,medium=G.plates[0],spin=false,markers=true,hiding=false,zooming=false,selection,showHint,waitTimer;
const plate=$('plate'),video=$('video'),room=$('room'),box=$('entries');
const params=new URLSearchParams(location.search);
let dusk=params.get('light')==='dusk';
let pointers=new Map(),pitch=0,yaw=0,ratio=1,base=0,hot=[],lastTime=0,ticker=0;
const field={f:'',r:'rotateY(-90deg)',b:'rotateY(180deg)',l:'rotateY(90deg)',u:'rotateX(-90deg)',d:'rotateX(90deg)'};
const spinOverride=on=>{
 spin=on;toggle('spin',on);cancelAnimationFrame(ticker);
 if(spin){lastTime=performance.now();ticker=requestAnimationFrame(advance)}
};
function advance(now){
 if(!spin||mode!=='stations')return;
 yaw+=(Math.min(60,now-lastTime))*.0057;lastTime=now;
 point();ticker=requestAnimationFrame(advance);
}
function hints(){
 if(!showHint)return;clearTimeout(showHint);showHint=null;$('panohint').style.opacity='0';
}
function point(){
 if(mode!=='stations')return;
 const w=room.clientWidth,h=room.clientHeight;
 if(!w||!h)return;
 const f=base=Math.max(w*.559,h*.61)*ratio;
 $('shell').style.perspective=f+'px';
 $('cube').style.transform='translateZ('+f+'px) rotateX('+pitch+'deg) rotateY('+yaw+'deg)';
 const heading=((medium.bearing+yaw)%360+360)%360;
 $('needle').style.transform='rotate('+(-heading)+'deg)';
 $('heading').textContent=Math.round(heading)%360+'°';
 const near=[],C=Math.cos(pitch*R),S=Math.sin(pitch*R);
 for(const mark of hot){
  const u=(mark.bearing-heading)*R;
  const side=Math.sin(u),ahead=Math.cos(u);
  const z=ahead*C-mark.down*S;
  mark.button.hidden=true;
  if(z<.15||!markers)continue;
  const x=w*.5+f*side/z,y=h*.5+f*(mark.down*C+ahead*S)/z;
  if(x<92||x>w-92||y<66||y>h-90||near.some(a=>Math.abs(x-a.x)<167&&Math.abs(y-a.y)<41))continue;
  near.push({x,y});
  mark.button.style.left=x+'px';mark.button.style.top=y+'px';mark.button.hidden=false;
 }
}
function connections(){
 $('marks').replaceChildren();
 hot=G.stations.map((a,i)=>{
   const dx=a.pos[0]-medium.pos[0],dy=a.pos[1]-medium.pos[1];
   return {bearing:Math.atan2(dx,dy)/R,d:Math.hypot(dx,dy),down:.173+(.019*(i%3)),i};
 }).filter(a=>a.i!==idx).sort((a,b)=>a.d-b.d).slice(0,5);
 for(const a of hot){
  const button=a.button=document.createElement('button');
  const l=G.stations[a.i];button.textContent=l.title;
  button.title='切换至'+l.title+'　·　水平距离约 '+Math.round(a.d)+' m';
  button.onclick=()=>show(a.i);
  $('marks').append(button);
 }
}
function reset(){
 spinOverride(false);ratio=1;yaw=0;pitch=Number(medium.pitch||0);point();
}
function beginning(){
 if(mode!=='stations')return;
 $('panohint').style.opacity='1';
 clearTimeout(showHint);showHint=setTimeout(hints,3800);
}
function wait(msg,delay=0){
 clearTimeout(waitTimer);$('wait').hidden=true;
 if(msg)waitTimer=setTimeout(()=>{$('wait').textContent=msg;$('wait').hidden=false},delay);
}
function panorama(k,ticket){
 reset();pointers.clear();$('cube').replaceChildren();$('marks').replaceChildren();
 wait('正在载入全景',215);room.setAttribute('aria-busy','true');
 const faces=Object.entries(field).map(([side,tr])=>{
  const img=new Image();img.draggable=false;img.alt='';
  img.style.transform=tr+' translateZ(-511.55px)';
  img.src='orbits/'+k+'-'+side+'.jpg';return img;
 });
 Promise.all(faces.map(x=>x.decode())).then(()=>{
  if(serial!==ticket)return;
  $('cube').replaceChildren(...faces);
  wait();connections();point();beginning();room.setAttribute('aria-busy','false');
 }).catch(()=>{if(serial===ticket)wait('全景未能载入，请检查 orbits 目录')});
}
function zoom(factor){
 spinOverride(false);ratio=clamp(ratio*factor,.73,3.75);point();hints();
}
room.addEventListener('wheel',ev=>{
 ev.preventDefault();zoom(Math.exp(-ev.deltaY*.00135));
},{passive:false});
room.onpointerdown=ev=>{
 if(ev.target.closest('button')||ev.button!==0)return;
 hints();spinOverride(false);room.setPointerCapture(ev.pointerId);pointers.set(ev.pointerId,[ev.clientX,ev.clientY]);
};
room.onpointermove=ev=>{
 const prev=pointers.get(ev.pointerId);
 if(!prev||!base)return;
 const x=ev.clientX,y=ev.clientY;
 if(pointers.size===1){
  yaw-=(x-prev[0])/base/R;pitch=clamp(pitch+(y-prev[1])/base/R,-89.95,89.95);point();
 }else if(pointers.size===2){
  const [a,b]=[...pointers.values()].find(v=>v!==prev);
  zoom(Math.hypot(x-a,y-b)/Math.max(1,Math.hypot(prev[0]-a,prev[1]-b)));
 }
 pointers.set(ev.pointerId,[x,y]);
};
room.onlostpointercapture=room.onpointercancel=ev=>pointers.delete(ev.pointerId);
room.ondblclick=ev=>{if(!ev.target.closest('button'))reset()};
$('spin').onclick=()=>{hints();spinOverride(!spin)};
$('start').onclick=reset;
$('markers').onclick=()=>{markers=!markers;toggle('markers',markers);point()};
$('zoomIn').onclick=()=>zoom(1.22);
$('zoomOut').onclick=()=>zoom(1/1.22);
toggle('markers',true);toggle('spin',false);
const magnify=(yes,x=0,y=0)=>{
 zooming=!!yes;
 $('picture').classList.toggle('magnify',zooming);
 plate.style.transform=zooming?'scale(2.12)':'none';
 if(zooming)origin(x,y);
};
function origin(x,y){
 const rect=$('picture').getBoundingClientRect();
 plate.style.transformOrigin=clamp(x-rect.x,0,rect.width)+'px '+clamp(y-rect.y,0,rect.height)+'px';
}
$('picture').onpointermove=e=>{if(zooming)origin(e.clientX,e.clientY)};
$('picture').onclick=e=>magnify(!zooming,e.clientX,e.clientY);
$('picture').ondblclick=()=>magnify(false);
const timecode=v=>two(Math.floor(v/60))+':'+two(Math.floor(v%60));
const list=()=>G[mode];
function cards(){
 box.replaceChildren();
 for(const [i,a] of list().entries()){
  const b=document.createElement('button'),img=new Image(),words=document.createElement('span');
  const name=document.createElement('b'),caption=document.createElement('small');
  const spot=G.plates.find(v=>v.id===a.id);
  img.alt='';img.src=mode==='stations'?'orbits/'+a.id+'.jpg':mode==='plates'&&dusk?'evening/'+a.id+'-thumb.jpg':'assets/'+a.id+'.webp';
  name.textContent=a.title;
  caption.textContent=mode==='chapters'?timecode(a.at):two(i+1)+'　'+spot.zone;
  words.append(caption,name);b.append(img,words);
  b.onclick=()=>{show(i);if(mode==='chapters')video.play().catch(()=>{})};
  box.append(b);
 }
}
function select(i,auto=false){
 idx=i;medium=list()[i];
 const b=box.children[i];
 if(selection)selection.removeAttribute('aria-current');
 selection=b;b.setAttribute('aria-current','true');
 const br=b.getBoundingClientRect(),cr=box.getBoundingClientRect();
 if(br.top<cr.top||br.bottom>cr.bottom)b.scrollIntoView({block:'nearest',behavior:auto?'smooth':'instant'});
 const a=medium,spot=G.plates.find(v=>v.id===a.id);
 const [x,y]=mode==='stations'?a.pos:spot.pos;
 const marker=$('diagram').firstElementChild;
 marker.hidden=a.id==='all';
 marker.style.left=(x+2208)/37.76+'%';marker.style.top=(1760-y)/28.16+'%';
 $('zone').textContent=spot.zone;
 $('title').textContent=a.title;
 $('cnt').textContent=mode==='chapters'?timecode(a.at):two(i+1);
 $('subtitle').textContent=mode==='stations'?'拖动环视，点地名切换机位。':spot.note;
 if(mode==='chapters'&&a.id==='all')$('subtitle').textContent='华中科技大学洪山主校区全景。';
 const target=$('image');
 target.href=mode==='plates'?'../output/'+(dusk?'Dusk':'4K')+'/'+spot.file+'.png':mode==='stations'?'../output/360/'+a.id+'.jpg':'../output/HUST.mp4';
 target.textContent=mode==='plates'?(dusk?'Three.js · 4K':'Cycles · 4K'):mode==='stations'?'展开全景图':'打开影片';
 target.title=mode==='plates'?(dusk?'打开 Three.js 暮色模拟原图':'打开 Blender Cycles 日景原图'):target.textContent;
 const arrow=document.createElement('span');draw(arrow,'external');target.append(arrow);
 const state=mode==='plates'&&dusk?'&light=dusk':'';
 $('visit').href='index.html?view='+a.id+state;
 document.title=a.title+' · Cupid-华中科技大学三维校园';
 try{history.replaceState(null,'','?mode='+mode+'&view='+a.id+state)}catch{}
}
function show(i){
 const ticket=++serial;spinOverride(false);magnify(false);wait();directory(false);
 i=(i+list().length)%list().length;
 select(i);
 if(mode!=='chapters')video.pause();
 if(mode==='stations')panorama(medium.id,ticket);
 if(mode==='plates'){
  const src=(dusk?'evening/':'plates/')+medium.id+'.jpg';plate.alt=medium.title;
  plate.style.opacity=.28;wait('正在载入图录',250);
  plate.src=src;
  plate.decode().then(()=>{if(serial===ticket){plate.style.opacity=1;wait()}}).catch(()=>{if(serial===ticket)wait('未找到该机位的图像')});
 }
 if(mode==='chapters'){
  if(!video.getAttribute('src'))video.src='../output/HUST.mp4';
  video.currentTime=medium.at;
 }
}
function change(key,id){
 if(!routes.includes(key))key='plates';
 mode=key;
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===key)));
 $('picture').hidden=mode!=='plates';room.hidden=mode!=='stations';video.hidden=mode!=='chapters';
 $('lighting').hidden=mode!=='plates';toggle('day',!dusk);toggle('dusk',dusk);
 document.body.classList.toggle('evening',dusk&&mode==='plates');
 document.body.classList.toggle('movie',mode==='chapters');
 document.body.classList.toggle('station',mode==='stations');
 $('indexTitle').textContent=modes[mode];$('size').textContent=mode==='chapters'?'01:37　/　20 章':list().length+' 处';
 cards();
 const i=list().findIndex(v=>v.id===id);
 show(i<0?0:i);
}
video.ontimeupdate=()=>{
 if(mode!=='chapters'||video.seeking)return;
 const i=G.chapters.reduce((n,row,i)=>row.at<=video.currentTime+.014?i:n,0);
 if(i!==idx)select(i,true);
};
video.onerror=()=>{if(mode==='chapters')wait(G.proof?'影片正在渲染':'请检查 output 目录中的 HUST.mp4')};
function directory(open){
 if(hiding&&open)clean();
 $('index').classList.toggle('shown',open);$('shade').hidden=!open;
 if(open)selection?.scrollIntoView({block:'center'});
}
function clean(){
 directory(false);hiding=!hiding;document.body.classList.toggle('hide',hiding);
 draw($('clean'),hiding?'reduce':'expand',hiding?'恢复界面  H':'沉浸浏览  H');point();
}
function full(){
 if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
 else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>clean());
 else clean();
}
$('clean').onclick=clean;$('full').onclick=full;
$('browse').onclick=()=>directory(true);
$('close').onclick=$('shade').onclick=()=>directory(false);
$('prev').onclick=()=>show(idx-1);$('next').onclick=()=>show(idx+1);
$('day').onclick=()=>{if(dusk){dusk=false;change('plates',medium.id)}};
$('dusk').onclick=()=>{if(!dusk){dusk=true;change('plates',medium.id)}};
for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>change(b.dataset.mode,medium.id);
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.key==='Escape'){
  if(!$('shade').hidden)directory(false);
  else if(zooming)magnify(false);
  else if(hiding)clean();
  else if(spin)spinOverride(false);
  return;
 }
 if(e.code==='KeyH')clean();
 if(e.code==='KeyD'&&mode==='plates'){dusk=!dusk;change(mode,medium.id)}
 if(e.code==='KeyF')full();
 if(e.code==='KeyI'&&getComputedStyle($('browse')).display!=='none')directory($('shade').hidden);
 if(mode==='chapters'&&e.target===video)return;
 if(e.code==='ArrowLeft'||e.code==='ArrowRight'){e.preventDefault();show(idx+(e.code==='ArrowLeft'?-1:1))}
 if(mode==='stations'){
  if(e.key==='+'||e.key==='=')zoom(1.14);
  if(e.key==='-')zoom(1/1.14);
  if(e.key==='Home')reset();
 }
});
new ResizeObserver(()=>point()).observe(room);
window.addEventListener('resize',()=>{if(getComputedStyle($('browse')).display==='none')directory(false)});
change(params.get('mode')||'plates',params.get('view')||'axis');
})();
