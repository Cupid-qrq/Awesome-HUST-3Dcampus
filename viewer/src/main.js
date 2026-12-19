import {Site,distText,scaleOf,sourceNames} from './site.js';
import {Engine} from './engine.js';
import {CHECKS} from './layers.js';
import {Plan,Labels} from './plan.js';
import {Profile} from './section.js';
import {Ride} from './ride.js';
import {openLayer,extract} from './extract.mjs';
import {readLocal,thumbnail} from './resources.js';
import {solarControls} from './solar.mjs';
import {Studio} from './isolate.js';
import {icons,icon,setIcon} from './icons.js';
const $=id=>document.getElementById(id);
const $$=s=>Array.from(document.querySelectorAll(s));
const action=key=>document.querySelector('[data-action="'+key+'"]');
const el=(tag,cls='',text='')=>{
 const node=document.createElement(tag);
 if(cls)node.className=cls;
 node.textContent=text;return node;
};
const fmt=n=>Math.round(n).toLocaleString('zh-CN');
const two=n=>String(n).padStart(2,'0');
const show=(id,on=true)=>{$(id).hidden=!on};
const progress=(n,msg)=>{
 $('progress').firstElementChild.style.transform='scaleX('+n+')';
 $('phase').textContent=msg+'　'+Math.round(n*100)+'%';
};
let toastTimer;
function toast(message,ms=2350){
 $('toast').textContent=message;show('toast');
 clearTimeout(toastTimer);toastTimer=setTimeout(()=>show('toast',false),ms);
}
function failure(err){
 console.error(err);
 $('loading').classList.remove('done');show('loading');
 $('phase').textContent='场景未能加载。请检查本地服务和浏览器硬件加速。\n'+String(err.message||err).slice(0,110);
 $('retry').onclick=()=>location.reload();show('retry');
}
class Campus{
 constructor(site){
  this.site=site;this.list=site.poses;
  this.engine=new Engine(site,$('world'));
  this.plan=new Plan(site,$('map'),$('mini'),v=>this.locate(v));
  this.pins=new Labels($('pins'),site,v=>this.locate(v));
  this.pose=site.poses[0];
  this.index=0;this.info=null;this.selected=null;this.tool=null;
  this.measure=[];this.oneClick=0;this.tour=null;this.results=[];this.at=0;
  this.profile=new Profile(this.engine,site,()=>this.updateMeasure(),points=>this.example(points));
  this.ride=new Ride(this);
  this.studio=new Studio(this);
  this.lastMode='';this.ballot=[];this.currentPanel=null;this.clean=false;
  this.engine.onFrame=(v,m)=>this.frame(v,m);
  this.engine.onInteract=()=>{this.interrupt();this.atPose=false;this.dismiss()};
  this.engine.onTap=(x,y)=>this.tap(x,y);
  this.engine.onResize=()=>{
   if(this.studio.item){this.studio.frame(this.studio.viewMode);return}
   if(this.atPose&&this.pose&&!this.tool)this.engine.fly(this.engine.fit(this.pose),0);
   this.plan.refresh();
  };
  this.engine.onLost=()=>failure(new Error('WebGL 绘图设备暂停响应，正在等待恢复'));
  this.createStrip();this.createToggles();this.bind();
  this.updateTitle(site.byId.get(this.pose.feature));
  const {buildings,trees}=site.stats;
  $('nBuilding').textContent=buildings+' 个校内建筑对象';
  $('about').textContent='校内建筑 '+fmt(buildings)+' 个　·　乔木 '+fmt(trees)+' 株';
 }
 async begin(){
  const e=this.engine;
  const params=new URLSearchParams(location.search);
  solarControls(e,()=>this.address(),params);
  const key=params.get('view'),p=this.site.byId.get(params.get('place'));
  const v=this.site.viewMap.get(key)||this.pose;
  if(p)e.focus(p,true);else e.setView(e.fit(v));
  e.lastMotion=-1000;
  this.setPlace(p||this.site.byId.get(v.feature),!!p);
  await e.init(t=>progress(.08+.86*t,t<.3?'读取地形与校舍':t<.75?'组装建筑与道路':'布置林木与场景'));
  progress(.985,'准备光照');
  const light=params.get('light'),season=params.get('season');
  if(['spring','autumn'].includes(season)&&v.id!=='sunflower'){
   document.querySelector('[data-season='+season+']').click();
  }
  if(['dusk','afternoon','solar'].includes(light)){
   await e.light(light);
   show('sunStudy',light==='solar');
   $$('[data-light]').forEach(b=>b.classList.toggle('active',b.dataset.light===light));
  }
  const route=this.site.walks.find(q=>q.key===params.get('route'));
  if(route)this.ride.begin(route);
  const one=this.site.byId.get(params.get('building'));
  if(one&&!route)this.studio.open(one);
  this.address();
  await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
  progress(1,'华中科技大学');
  $('loading').classList.add('done');
  setTimeout(()=>{if($('loading').classList.contains('done'))show('loading',false)},700);
  document.body.dataset.ready='true';
 }
 createStrip(){
  const box=$('frames');
  for(const pose of this.list){
   const btn=el('button','frame');
   btn.dataset.view=pose.id;btn.title=pose.title;
   const pic=el('img');pic.src=thumbnail(pose.id);pic.alt='';
   const name={ai:'计算机大楼',gravity:'精密重力中心',light:'光电信息大楼'}[pose.id]||pose.title;
   btn.append(pic,el('span','',name));box.append(btn);
  }
  box.addEventListener('wheel',ev=>{
   if(Math.abs(ev.deltaY)>Math.abs(ev.deltaX)){
    ev.preventDefault();box.scrollBy({left:Math.sign(ev.deltaY)*Math.max(104,box.clientWidth*.51),behavior:'smooth'});
   }
  },{passive:false});
 }
 createToggles(){
  for(const [id,title] of [['names','地点标注'],...CHECKS]){
   const check=el('input');check.type='checkbox';check.checked=true;check.id='layer-'+id;
   const label=el('label','toggle',title);label.append(check);
   $('checks').append(label);this.ballot.push(check);
   check.onchange=()=>{
    if(id==='names')this.pins.on=check.checked;
    else{
     this.engine.layers.visibility.set(id,check.checked);
     this.engine.layers.apply();
     if(id==='buildings'&&!check.checked)this.discard();
    }
    this.engine.invalidate();
    if(this.tool==='measure')this.profile.show(true,this.measure);
   };
  }
 }
 bind(){
  document.addEventListener('click',e=>{
   const btn=e.target.closest('button');
   if(!btn){
    if(e.target.closest('#find'))$('query').focus();
    else if(!e.target.closest('.popup,.modal section')&&!e.target.closest('#world'))this.dismiss();
    return;
   }
   if(btn.dataset.view)this.go(btn.dataset.view);
   else if(btn.dataset.action)this.action(btn.dataset.action);
   else if(btn.dataset.map)this.plan.setZoom(Number(btn.dataset.map));
   else for(const key of ['light','season','quality']){
    const v=btn.dataset[key];
    if(v){
     $$('[data-'+key+']').forEach(b=>b.classList.toggle('active',b===btn));
     if(key==='light'){
      show('sunStudy',v==='solar');
      if(v==='solar'&&!this.engine.shadowOn)$('shadow').click();
      this.engine.light(v).catch(err=>toast(err.message));
     }
     if(key==='season'){
      this.engine.layers.season=v;this.engine.layers.apply();
      if(v!=='summer'&&this.pose?.id==='sunflower')toast('毕业花海仅在夏季显示');
     }
     if(key==='quality')this.engine.quality=v;
     this.engine.invalidate();
     this.address();
    }
   }
  });
  $('shadow').onchange=()=>{
   this.engine.shadowOn=$('shadow').checked;this.engine.invalidate();
  };
  $('brand').onclick=()=>this.go('all');
  $('saveMesh').onclick=()=>this.downloadBuilding();
  $('shelfFold').onclick=()=>{
   const folded=$('walkShelf').classList.toggle('small');
   setIcon($('shelfFold'),folded?'up':'down',folded?'展开路线':'收起路线');
  };
  $('compass').onclick=()=>{
   this.interrupt();this.atPose=false;const v=this.engine.view();v[3]=0;this.engine.fly(v,720);
  };
  $('location').onclick=()=>{
   if(this.info)this.discard();
   else if(this.selected)this.card(this.selected);
  };
  $('world').addEventListener('dblclick',e=>{
   if(this.tool)return;
   clearTimeout(this.oneClick);this.interrupt();
   const hit=this.engine.pick(e.clientX,e.clientY);
   if(!hit)return;
   const p=hit.point,v=this.engine.view();
   this.atPose=false;this.discard();
   this.engine.fly([p.x,-p.z,p.y,v[3],Math.max(v[4],25),Math.max(16,v[5]*.38),40],700);
  });
  const query=$('query');
  query.addEventListener('focus',()=>{this.interrupt();this.panel('search');this.search()});
  query.addEventListener('input',()=>{this.panel('search');this.search()});
  query.addEventListener('keydown',ev=>{
   if(ev.isComposing)return;
   if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();this.dismiss();return}
   if(!this.results.length)return;
   if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){
    ev.preventDefault();
    this.at=(this.at+(ev.key==='ArrowDown'?1:-1)+this.results.length)%this.results.length;this.highlight();
   }
   if(ev.key==='Enter'){ev.preventDefault();this.locate(this.results[this.at])}
  });
  window.addEventListener('keydown',e=>this.key(e));
  window.addEventListener('keyup',e=>this.engine.keys.delete(e.code));
  const pad=$('pad'),stick=pad.firstElementChild;
  const move=e=>{
   if(!pad.hasPointerCapture(e.pointerId))return;
   const r=pad.getBoundingClientRect(),dx=e.clientX-r.left-r.width/2,dy=e.clientY-r.top-r.height/2;
   const len=Math.max(38,Math.hypot(dx,dy));
   stick.style.transform='translate('+dx*33/len+'px,'+dy*33/len+'px)';
   this.engine.moveVector={x:dx/len,y:-dy/len};
  };
  pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);move(e)};
  pad.onpointermove=move;
  pad.onlostpointercapture=()=>{stick.style.transform='none';this.engine.moveVector={x:0,y:0}};
  for(const b of $$('[data-move]')){
   b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);this.engine.keys.add(b.dataset.move)};
   b.onlostpointercapture=()=>this.engine.keys.delete(b.dataset.move);
  }
 }
 key(e){
  if(e.isComposing||e.target.id==='query'||e.ctrlKey||e.altKey||e.metaKey)return;
  if(e.key==='Escape'){
   if(this.clean)this.cleanMode();
   else if(this.currentPanel)this.dismiss();
   else if(this.tool)this.endTool();
   else if(this.tour||this.engine.circle)this.interrupt();
   else this.discard();
   return;
  }
  if(this.currentPanel==='help'||this.currentPanel==='plan')return;
  if(e.target.tagName==='INPUT'&&e.target.id!=='ridePosition')return;
  if(this.ride.route){
   if(e.code==='Space'){e.preventDefault();this.ride.toggle();return}
   if(e.code==='KeyR'){e.preventDefault();this.ride.center();return}
  }
  if(this.engine.mode==='walk'&&['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','ShiftLeft','ShiftRight','ArrowLeft','ArrowRight','ArrowDown','ArrowUp'].includes(e.code)){
   e.preventDefault();this.engine.keys.add(e.code);return;
  }
  if(e.key==='/'&&!this.clean){e.preventDefault();$('query').focus();$('query').select();return}
  if(e.code==='KeyH'){this.cleanMode();return}
  if(e.code==='Home')this.go('all');
  if(e.key==='ArrowRight')this.step(1);
  if(e.key==='ArrowLeft')this.step(-1);
  if(e.key==='+'||e.key==='=')this.action('in');
  if(e.key==='-')this.action('out');
 }
 search(){
  const raw=$('query').value.trim();
  this.results=this.site.search(raw);
  const box=$('hits');box.replaceChildren();
  $('resultsTitle').textContent=raw?'搜索结果　'+this.results.length:'推荐地点';
  if(!this.results.length)box.append(el('p','empty','未找到对应地点。试试“东九楼”、“1037”或“Wutongyu”。'));
  for(const p of this.results){
   const b=el('button'),title=el('span','hitText');
   const spot=this.site.spots.get(p.id);
   if(spot){const pic=el('img');pic.src=thumbnail(spot.id);pic.alt='';b.append(pic)}
   else{const pic=el('span','generic');pic.innerHTML=icon('pin');b.append(pic)}
   title.append(el('b','',p.title),el('small','',[p.zone,p.group,p.addr].filter(Boolean).join(' · ')));
   b.append(title);b.onclick=()=>this.locate(p);box.append(b);
  }
  this.at=0;box.scrollTop=0;this.highlight();
 }
 highlight(){
  $$('#hits button').forEach((b,i)=>{
   b.classList.toggle('selected',this.at===i);
   if(this.at===i)b.scrollIntoView({block:'nearest'});
  });
 }
 panel(key){
  if(this.currentPanel===key)return;
  this.dismiss(key==='search');
  if(innerWidth<=760&&this.info)this.discard();
  this.currentPanel=key;show(key);action(key)?.classList.add('active');
  if(key==='plan')this.plan.show(true);
  $('find').classList.toggle('open',key==='search');
 }
 dismiss(holdSearch=false){
  if(!holdSearch){$('query').blur();$('find').classList.remove('open')}
  if(!this.currentPanel)return;
  const key=this.currentPanel;
  show(key,false);action(key)?.classList.remove('active');
  if(key==='plan')this.plan.show(false);
  this.currentPanel=null;
 }
 action(key){
  const e=this.engine;
  if(['light','layers','help','plan','more'].includes(key)){
   this.interrupt();
   if(key==='plan'&&this.tool)this.endTool(false);
   if(this.currentPanel===key)this.dismiss();else this.panel(key);
   return;
  }
  if(key!=='reset')this.dismiss();
  switch(key){
   case 'gallery': this.interrupt();window.open('gallery.html?view='+(this.site.spots.get(this.studio.item?.id)?.id||this.pose?.id||'axis')+(e.lightKey==='dusk'?'&light=dusk':''),'_blank','noopener');break;
   case 'in':case 'out':this.interrupt();this.atPose=false;e.zoom(key==='in'?.61:1.64);break;
   case 'home':this.go('all');break;
   case 'next':this.step(1);break;
   case 'prev':this.step(-1);break;
   case 'play':if(this.tour)this.interrupt();else this.play();break;
   case 'discard':this.discard();break;
   case 'walk':case 'measure':if(key===this.tool)this.endTool();else this.startTool(key);break;
   case 'cancel':this.endTool();break;
   case 'single':if(this.info)this.studio.open(this.info);break;
   case 'shot':this.interrupt();e.snapshot((this.studio.item||this.selected)?.title?.replace(/[\\/:*?"<>|]/g,'·')||'校园');toast('正在导出无界面高清图');break;
   case 'clean':this.cleanMode();break;
   case 'fold':{
    const folded=$('reel').classList.toggle('folded');
    setIcon(action('fold'),folded?'up':'down',folded?'展开取景点':'收起取景点');
    if(!folded)this.activeFrame();break;
   }
   case 'full':
    if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
    else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>toast('当前环境不支持全屏显示'));
    else toast('当前环境不支持全屏显示');
    break;
   case 'reset':
    for(const input of this.ballot)if(!input.checked){input.checked=true;input.onchange()}
    break;
   case 'orbit':
    if(e.circle){this.interrupt();break}
    this.interrupt();e.stop();this.atPose=false;e.circle=4.5;
    action('orbit').classList.add('active');break;
   case 'refocus':if(this.info)this.locate(this.info);break;
   case 'above':
    if(!this.info)break;
    this.interrupt();this.atPose=false;
    const p=this.info,f=this.site.spots.get(p.id);
    let d=p.id==='campus'?e.fit(this.site.viewMap.get('all'))[5]*1.13:p.route?770:Math.max(90,(p.span||f?.view[5]*.56||120)*1.79);
    if(p.group==='片区')d=Math.max(d,866);
    e.fly(e.fit({view:[p.x,p.y,p.z,0,89.72,d,40]}),910);
    break;
  }
 }
 cleanMode(){
  this.clean=!this.clean;this.dismiss();
  document.body.classList.toggle('clean',this.clean);
  show('restore',this.clean);
  if(!this.clean)this.engine.invalidate();
 }
 activeFrame(){
  const id=this.pose?.id;
  $$('.tabs button').forEach(b=>{
   const which=id==='all'?'all':(this.selected?.x??0)>355?'east':'west';
   b.classList.toggle('active',b.dataset.view===which);
   b.setAttribute('aria-pressed',String(b.dataset.view===which));
  });
  $$('.frame').forEach(b=>{
   b.classList.toggle('active',b.dataset.view===id);
   b.setAttribute('aria-pressed',String(b.dataset.view===id));
   if(b.dataset.view===id){
    const box=$('frames');
    if(b.offsetLeft<box.offsetLeft+box.scrollLeft||b.offsetLeft+b.clientWidth>box.offsetLeft+box.scrollLeft+box.clientWidth)
     box.scrollTo({left:b.offsetLeft-box.offsetLeft-box.clientWidth/2+b.clientWidth/2,behavior:'smooth'});
   }
  });
 }
 updateTitle(p){
  $('counter').textContent=this.pose?two(this.index+1)+' / '+this.list.length:p.group;
  $('district').textContent=this.pose?.zone||p.zone||'主校区';
  $('placeTitle').textContent=this.pose?.title||p.title;
  this.activeFrame();
 }
 setPlace(p,info){
  const spot=this.site.spots.get(p.id);
  this.pose=spot;this.selected=p;this.atPose=true;
  if(spot)this.index=spot.seq;
  if(spot?.id==='sunflower'&&this.engine.layers.season!=='summer'){
   document.querySelector('[data-season="summer"]').click();
  }
  this.updateTitle(p);
  if(info)this.card(p);else this.discard();
  this.address();
 }
 address(){
  const spot=this.pose;
  const q=new URLSearchParams();
  if(this.studio?.item)q.set('building',this.studio.item.id);
  else if(this.ride?.route)q.set('route',this.ride.route.key);
  else if(this.info||!spot)q.set('place',this.selected.id);
  else if(spot.id!=='all')q.set('view',spot.id);
  if(this.engine.lightKey&&this.engine.lightKey!=='day')q.set('light',this.engine.lightKey);
  if(this.engine.lightKey==='solar'&&this.engine.solar){
   q.set('date',this.engine.solar.date);q.set('minute',this.engine.solar.minutes);
  }
  if(this.engine.layers.season!=='summer')q.set('season',this.engine.layers.season);
  const ref=q.size?'?'+q.toString():'';
  if(location.search!==ref)history.replaceState(null,'',location.pathname+ref);
 }
 go(key,play=false){
  const spot=this.site.viewMap.get(key);if(!spot)return;
  if(!play)this.interrupt();
  this.endTool(false);this.dismiss();
  this.setPlace(this.site.byId.get(spot.feature),false);
  this.engine.fly(this.engine.fit(spot),play?2240:1500);
 }
 step(n){
  if(this.studio.item){this.studio.step(n);return}
  this.go(this.list[(this.index+n+this.list.length)%this.list.length].id);
 }
 locate(p){
  if(!p)return;
  if(this.studio.item&&(p.id==='gate'||this.site.meshMetrics[p.id])){this.studio.open(p);return}
  this.interrupt();this.dismiss();this.endTool(false);
  if(p.foot&&!this.engine.layers.visibility.get('buildings'))$('layer-buildings').click();
  this.setPlace(p,true);this.engine.focus(p)
 }
 card(p){
  if(this.tool)return;
  this.info=p;
  const pose=this.site.spots.get(p.id);
  $('zone').textContent=[pose?.zone||p.zone,p.group].filter(Boolean).join('　·　');
  $('cardName').textContent=p.title;
  $('note').textContent=pose?.note||'';
  const drawn=!!this.site.meshMetrics[p.id]||p.id==='gate';
  show('placeLinks',!!pose||drawn);
  show('plateLink',!!pose);show('panoLink',false);show('orthoLink',drawn);
  if(drawn)$('orthoLink').href='buildings.html?ids='+encodeURIComponent(p.id);
  $('overheadLink').href='overhead.html'+(drawn?'?id='+encodeURIComponent(p.id):'');
  if(pose){
   $('plateLink').href='gallery.html?mode=plates&view='+pose.id+(this.engine.lightKey==='dusk'?'&light=dusk':'');
   const pano=window.CAMPUS_GUIDE?.stations?.some(v=>v.id===pose.id);
   show('panoLink',!!pano);
   if(pano)$('panoLink').href='gallery.html?mode=stations&view='+pose.id;
  }
  const row=$('metrics');row.replaceChildren();
  const metric=(label,value)=>{
   const a=el('div');a.append(el('small','',label),el('b','',value));row.append(a)
  }
  const b=$('basis');b.textContent='';
  const metrics=this.site.meshMetrics[p.id];
  show('singleView',!!metrics||p.id==='gate');
  show('meshInfo',!!metrics||p.id==='gate');
  $('meshInfo').open=false;
  if(p.id==='gate')$('meshBody').textContent='南门中轴整体，包括校名石、广场、碑体、灯具和门房。';
  if(metrics){
   $('meshBody').textContent='对象 '+p.id+'　·　'+fmt(metrics[0])+' 个三角面。含屋面构件的最高顶点距模型基面 '+metrics[1].toFixed(2)+' m，模型高程 '+metrics[2].toFixed(2)+' m。';
  }
  if(p.height){
   metric(p.id==='w98869006'?'房产资料':'模型层数',p.levels+' 层');metric('估算高度',p.height.toFixed(1)+' m');metric('轮廓面积',fmt(p.area)+' ㎡');
   const src=p.geometry==='OSM'?'开放街图轮廓':p.geometry==='GBA'?'全球建筑图集轮廓':p.geometry==='OSM-area'?'开放街图场地边界':'结合公开资料补绘';
   b.textContent=src+' · '+(sourceNames[p.evidence]||'模型估计');
   if(p.id==='w98869006')b.textContent='房产记录 9 层，主立面 8 层窗带。';
  }else if(p.id==='campus'){
   const s=this.site.stats;
   metric('建筑对象',s.buildings);metric('标名建筑',s.plots);metric('乔木',fmt(s.trees));
   b.textContent='模型单位为米。可在图层面板隐藏周边建筑。';
  }else if(p.route){
   const length=p.route.reduce((acc,pts)=>acc+pts.slice(1).reduce((v,[x,y],i)=>v+Math.hypot(x-pts[i][0],y-pts[i][1]),0),0);
   b.textContent='模型中同名路段共 '+distText(length)+'，含部分分隔路段。';
  }else if(!pose){
   b.textContent='该处地面模型高程约 '+this.site.ground(p.x,p.y).toFixed(1)+' m。';
  }
  this.engine.markPlace(p.route&&pose?null:p);
  show('card');this.address();this.engine.invalidate();
 }
 async downloadBuilding(){
  const p=this.studio.item||this.info;
  if(!p||$('saveMesh').disabled)return;
  $('saveMesh').disabled=true;$('saveMesh').textContent='正在提取单体…';
  try{
   const item=this.engine.layers.hits.find(m=>m.userData.key===p.id&&['buildings','landmarks','axis'].includes(m.userData.layerName));
   if(!item)throw Error('当前地点没有单体模型');
   const data=await readLocal(item.userData.layerName+'.glb','arrayBuffer');
   const {bytes}=extract(openLayer(data),p);
   const a=document.createElement('a');
   a.href=URL.createObjectURL(new Blob([bytes],{type:'model/gltf-binary'}));
   a.download=p.id+'_'+p.title.replace(/[\\/:*?"<>|]/g,'·')+'.glb';a.click();
   setTimeout(()=>URL.revokeObjectURL(a.href),10000);
   toast('单体以米为单位，复位坐标已写入节点属性');
  }catch(err){toast('无法导出 · '+err.message)}
  finally{$('saveMesh').disabled=false;$('saveMesh').textContent='导出单体 GLB　↓'}
 }
 discard(){
  if(!this.info)return;
  this.info=null;show('card',false);this.engine.clearPath();this.engine.invalidate();
  this.address();
  if(this.engine.circle&&!this.tour)this.interrupt();
 }
 tap(x,y){
  clearTimeout(this.oneClick);
  if(this.studio.item)return;
  if(this.tool){
   const hit=this.engine.pick(x,y);
   if(!hit){toast('请在模型范围内选点');return}
   if(this.tool==='measure'){
    if(this.measure.length===2)this.measure=[];
    this.measure.push(hit.point.clone());
    this.profile.show(true,this.measure);
    this.updateMeasure();
    const [a,b]=this.measure;
    if(!b){this.mode('rule','已选起点','再选择一个表面点');return}
    const d=a.distanceTo(b),flat=Math.hypot(a.x-b.x,a.z-b.z),dz=b.y-a.y;
    this.mode('rule','直线 '+distText(d)+'　水平 '+distText(flat),'高差 '+(dz>=0?'+':'')+dz.toFixed(2)+' m　·　再次点击重新测量');
   }else{
    this.engine.walkTo(hit.point);
    show('walkShelf',false);
    document.body.classList.remove('picking');document.body.classList.add('walk');
    this.mode('walk','步行视角',innerWidth>700?'拖动转向　WASD 移动　Q / E 升降　Shift 加速':'拖动查看，使用摇杆移动');
    show('walking');
   }
   return;
  }
  this.oneClick=setTimeout(()=>{
   const hit=this.engine.pick(x,y),p=hit&&this.site.byId.get(hit.id);
   if(p){
    this.interrupt();this.setPlace(p,true);this.atPose=false;
   }else this.discard();
  },220);
 }
 example(points){
  if(this.tool!=='measure')return;
  const [a,b]=points;
  this.measure=points;
  const flat=Math.hypot(a.x-b.x,a.z-b.z),dz=b.y-a.y;
  const d=Math.max(Math.abs(a.x-b.x)/(innerWidth/innerHeight*.72),Math.abs(a.z-b.z)/.475)/.728;
  const h=(a.y+b.y)/2;
  this.engine.fly([(a.x+b.x)/2,-(a.z+b.z)/2-d*.038,h,0,79,d,40],950);
  this.profile.show(true,points);this.updateMeasure();
  this.mode('rule','直线 '+distText(a.distanceTo(b))+'　水平 '+distText(flat),'高差 '+(dz>=0?'+':'')+dz.toFixed(2)+' m　·　再次点击重新测量');
 }
 updateMeasure(){
  const svg=$('lines');svg.replaceChildren();show('number',false);
  if(!this.measure.length)return;
  const pts=this.measure.map(p=>this.engine.project(p.x,-p.z,p.y));
  const shape=(tag,attr)=>{
   const s=document.createElementNS('http://www.w3.org/2000/svg',tag);
   for(const [key,value]of Object.entries(attr))s.setAttribute(key,value);
   svg.append(s);
  };
  if(pts.length===2&&pts.every(Boolean)){
   const [[x1,y1],[x2,y2]]=pts;
   shape('line',{x1,y1,x2,y2,stroke:'#173c34','stroke-width':4.4});
   shape('line',{x1,y1,x2,y2,stroke:'#ffdb81','stroke-width':2.5});
   const label=$('number');
   label.style.left=(x1+x2)*.5+'px';label.style.top=(y1+y2)*.5+'px';
   label.textContent=distText(this.measure[0].distanceTo(this.measure[1]));show('number');
  }
  for(const [i,pt] of pts.entries())if(pt){
   shape('circle',{cx:pt[0],cy:pt[1],r:5.5,fill:'#ffda73',stroke:'#174338','stroke-width':2.5});
   shape('text',{x:pt[0]+10,y:pt[1]-7,fill:'#fff8d1',stroke:'#173e35','paint-order':'stroke','stroke-width':3,'font-weight':'bold'});
   svg.lastElementChild.textContent=i?'B':'A';
  }
  const m=this.profile.marker;
  if(m?.inside){
   const pt=this.engine.project(m.x,m.n,m.h);
   if(pt)shape('circle',{cx:pt[0],cy:pt[1],r:6.5,fill:'#be542a',stroke:'#fff9e4','stroke-width':2.5});
  }
 }
 mode(key,title,hint){
  show('mode');setIcon($('modeIcon'),key);
  $('mode').querySelector('b').textContent=title;$('modeNote').textContent=hint;
 }
 startTool(key){
  this.interrupt();this.discard();this.endTool(false);this.atPose=false;
  this.tool=key;this.engine.mode=key==='walk'?'land':'measure';
  this.profile.show(this.tool==='measure',this.measure);
  show('walkShelf',key==='walk');
  document.body.classList.add('picking');
  action(key).classList.add('active');
  if(key==='measure')this.mode('rule','两点测距','依次点击两个表面点，拖动可调整视角');
  else this.mode('walk','选择落脚点','点击地面自由步行，或选择下方路线');
  this.engine.invalidate();
 }
 endTool(restore=true){
  clearTimeout(this.oneClick);
  if(!this.tool)return;
  if(this.studio.item){this.studio.close(restore);return}
  action(this.tool).classList.remove('active');
  this.tool=null;this.measure=[];this.profile.show(false,[]);this.updateMeasure();show('mode',false);show('walking',false);
  show('walkShelf',false);
  document.body.classList.remove('picking','walk');
  this.engine.leaveWalk(restore);this.engine.mode='orbit';this.engine.invalidate();
 }
 interrupt(){
  $('singleTurn').classList.remove('active');
  if(this.tour){clearTimeout(this.tour);this.tour=null;setIcon($('play'),'play','自动导览');this.engine.stop()}
  this.engine.circle=0;action('orbit').classList.remove('active');
 }
 play(){
  this.endTool(false);this.discard();this.interrupt();
  setIcon($('play'),'pause','暂停导览');
  const next=()=>{
   const pose=this.list[(this.index+1)%this.list.length];
   this.go(pose.id,true);
   this.tour=setTimeout(()=>{
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches)this.engine.circle=pose.view[5]<50?.46:1.22;
    this.tour=setTimeout(next,5260);
   },2440);
  };
  next();
 }
 frame(v,moving){
  this.pins.update(this.engine,v,this.info?.id||this.pose?.feature);
  const [x,y,,az,el,d,fov]=v;
  const walk=this.engine.walk;
  this.plan.update(v,walk?[walk.x,walk.y]:null);
  if(this.measure.length)this.updateMeasure();
  document.body.classList.toggle('closeup',d<2580&&!this.studio.item);
  $('direction').setAttribute('transform','rotate('+az+' 28 28)');
  const metres=2*d*Math.tan(fov*Math.PI/360)/innerHeight;
  const s=scaleOf(metres*(innerWidth<761?48:100));
  $('scale').firstElementChild.style.width=s/metres+'px';
  $('scale').lastElementChild.textContent=distText(s).replace('.0 m',' m');
  if(!moving||this.ride.route){
   const viewName=this.studio.item?.title||this.ride.route?.title||(this.pose?.id==='all'?'':this.pose?.title||this.selected.title);
   document.title=(viewName?viewName+' · ':'')+'Cupid-华中科技大学三维校园';
  }
 }
}
async function run(){
 document.body.classList.toggle('campusOnly',!window.CAMPUS_GUIDE);
 icons();
 progress(.03,'读取校园索引');
 const site=await Site.load();
 const ui=new Campus(site);
 $('restore').onclick=()=>ui.cleanMode();
 progress(.08,'读取地形与校舍');
 await ui.begin();
}
run().catch(failure);
