'use strict';
(()=>{
const $=id=>document.getElementById(id),data=window.BUILDINGS,all=new Map(data.map(p=>[p.id,p]));
const standard=['r13699933','w98869006','w1023544717'];
const labels={a:'东南轴测',s:'南立面',e:'东立面',n:'北立面',w:'西立面',p:'屋顶平面'};
const qs=new URLSearchParams(location.search),given=(qs.get('ids')||'').split(',').filter(k=>all.has(k));
let mode=Object.hasOwn(labels,qs.get('face'))?qs.get('face'):'a';
let ids=given.length?[...new Set(given)].slice(0,4):standard.slice(),page=0,epoch=0,alertTimer;
const view=k=>'index.html?building='+encodeURIComponent(k);
const mobile=()=>innerWidth<761,measure=p=>p.size.map(n=>n.toFixed(1));
const src=(id,k)=>'orthos/'+id+(k?'-'+k:'')+'.jpg';
const text=(tag,value,parent)=>{const n=document.createElement(tag);n.textContent=value;parent.append(n);return n};
const show=s=>{clearTimeout(alertTimer);$('toast').textContent=s;$('toast').hidden=false;alertTimer=setTimeout(()=>$('toast').hidden=true,2100)};
const selected=()=>ids.map(k=>all.get(k));
const local=location.protocol==='file:';
const status=k=>k==='a'?'从南向东偏 29°，俯角 29°':k==='p'?'正北朝上':'从正'+labels[k][0]+'向内看，基面齐平';
function units(p){
 const [x,y,h]=measure(p);
 return '东西 '+x+'　南北 '+y+'　高 '+h+' m'
}
function address(){
 const q=new URLSearchParams();
 if(ids.length)q.set('ids',ids.join(','));
 q.set('face',mode);
 try{history.replaceState(null,'','?'+q)}catch{}
}
const rule=(ctx,ax,ay,bx,by,c,w=.75)=>{
 ctx.beginPath();ctx.moveTo(ax,ay);ctx.lineTo(bx,by);ctx.lineWidth=w;ctx.strokeStyle=c;ctx.stroke()
};
const images=new Map();
async function load(k,side){
 const path=src(k,side);
 let el=images.get(path);
 if(!el){el=new Image();el.src=path;images.set(path,el)}
 if(images.size>36)images.delete(images.keys().next().value);
 await el.decode();return el
}
function nice(r){
 const base=10**Math.floor(Math.log10(r));
 return [5,2,1].find(k=>k*base<=r)*base
}
function paint(cv,pics,list,W,k,quality,output=false){
 const n=list.length,cell=W/n,isSide=k!=='a'&&k!=='p';
 const maxW=Math.max(...list.map(p=>p[k][0])),maxH=Math.max(...list.map(p=>p[k][1]));
 const clip=output?515:mobile()?231:Math.max(242,Math.min(428,innerHeight*.345));
 const px=Math.min((cell-(output?66:Math.min(58,cell*.14)))/maxW,clip/maxH);
 const title=output?94:0,base=output?155:0;
 const h=Math.round(maxH*px)+(output?116:77);
 const height=h+title+base;
 cv.width=Math.round(W*quality);cv.height=Math.round(height*quality);
 if(!output)cv.style.height=height+'px';
 const g=cv.getContext('2d');g.scale(cv.width/W,cv.height/height);
 const dark='#123e36',muted='#51675b';
 const write=(x,y,t,size=12,f=muted,align='left',font='"Segoe UI","Microsoft YaHei",sans-serif')=>{
    g.textAlign=align;g.fillStyle=f;g.font=size+'px '+font;g.fillText(t,x,y)
 };
 g.fillStyle='white';g.fillRect(0,0,W,height);
 if(output){
  write(34,54,'Cupid-华中科技大学三维校园',29,dark,'left','"STZhongsong","SimSun",serif');
  write(W-34,54,labels[k]+'　·　'+status(k),19,dark,'right');
  rule(g,34,81,W-34,81,dark,1);
  g.translate(0,title)
 }
 const tick=nice(84/px),step=tick*px,datum=h-(output?41:26),ax=output?36:19,t=output?28:21;
 const col='#d9e2db',faint='#e9eeea';
 if(isSide){
  for(let i=0;i*step<maxH*px+.1;i++){
   const yy=datum-step*i;
   rule(g,10,yy,W-10,yy,i?col:'#a3b7ae',i?.7:1);
  }
 }
 for(let i=0;i<n;i++){
  const p=list[i],mid=cell*(i+.5),[w,v,d]=p[k],bw=w*px,bh=v*px;
  const x=mid-bw/2,y=isSide?datum+px*d-bh:datum-(maxH*px+bh)*.5;
  if(i)rule(g,i*cell,t+20,i*cell,h-15,faint);
  if(!isSide){
   const dx=Math.max(10,step*.5);
   g.fillStyle='#dce5dd';
   for(let u=0;u<cell*.46;u+=dx)for(let j=datum;j>t+17;j-=dx){
    g.fillRect(mid+u-.69,j-.69,1.38,1.38);
    if(u)g.fillRect(mid-u-.69,j-.69,1.38,1.38)
   }
  }
  g.drawImage(pics[i],x,y,bw,bh);
  if(output){
   if(p.title.length>20)write(mid,h+24,p.title,16,dark,'center');
   else write(mid,h+24,p.title,Math.min(26,(cell-26)/p.title.length),dark,'center','"STZhongsong","SimSun",serif');
   write(mid,h+53,units(p),16,muted,'center');
   write(mid,h+78,p.id+'　/　'+p.zone+'　/　'+p.group,14,muted,'center')
  }
 }
 rule(g,ax,t,ax+step,t,dark,1.45);
 for(let j=0;j<=2;j++)rule(g,ax+step*j/2,t-(j===1?0:4),ax+step*j/2,t+4,dark,1.1);
 write(ax+step+9,t+4,tick+' m',output?16:12,dark);
 write(W-ax,t+4,(k==='p'?'↑ N　　':'')+'同一比例  /  '+labels[k],output?16:12,dark,'right');
 if(output){
   rule(g,34,h+102,W-34,h+102,col);
   write(34,h+133,'建筑正投影　·　单位 m',15);
   write(W-34,h+133,'© OpenStreetMap contributors  /  GlobalBuildingAtlas  ·  CC BY-NC 4.0',14,muted,'right')
 }
 cv.dataset.pixelsPerMeter=px.toFixed(7);cv.dataset.projection=k;
}
async function refresh(){
 const thisEpoch=++epoch,list=selected(),k=mode;
 $('selection').textContent=ids.length+' / 4';
 $('empty').hidden=!!ids.length;$('portraits').hidden=!ids.length;
 $('clear').disabled=$('download').disabled=!ids.length;
 $('views').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.v===mode)));
 const swipe=widthOverflow()?'左右滑动查看更多。':'';
 $('caption').textContent='网格正投影　·　'+status(mode)+'。'+swipe+'点 ＋ 加入对照。';
 $('labels').replaceChildren();$('labels').style.gridTemplateColumns='repeat('+Math.max(1,ids.length)+',minmax(0,1fr))';
 const width=Math.max($('draw').clientWidth,ids.length*(mobile()?254:279));
 $('portraits').style.width=width+'px';
 for(const p of list){
   const div=text('div','',$('labels'));div.className='unit';
   const link=text('a',p.title,text('h3','',div));link.href=view(p.id);link.title='单独查看'+p.title+' · '+p.id;
   const r=text('button','×',div);r.title='移除'+p.title;r.setAttribute('aria-label',r.title);r.onclick=()=>toggle(p.id);
   text('p',units(p),div);
 }
 address();
 if(!ids.length)return;
 try{
   const pics=await Promise.all(ids.map(id=>load(id,k)));
   if(thisEpoch!==epoch)return;
   paint($('paper'),pics,list,width,k,Math.max(1.5,Math.min(devicePixelRatio,2.5)));
   $('paper').dataset.ids=ids.join(',');
 }catch(e){show('图像载入失败，请保留 orthos 目录');console.error(e)}
}
function update(){
 refresh();
 document.querySelectorAll('article[data-id]').forEach(n=>styleCard(n));
 $('return').classList.toggle('show',$('shelf').getBoundingClientRect().top<35&&ids.length>0)
}
function widthOverflow(){return ids.length*(mobile()?254:279)>$('draw').clientWidth}
function toggle(id){
 if(ids.includes(id))ids=ids.filter(k=>k!==id);
 else if(ids.length===4){show('一次最多比较四项。请先点 × 或 ✓ 移除一项。');return}
 else {ids.push(id);requestAnimationFrame(()=>$('draw').scrollLeft=$('draw').scrollWidth)}
 update()
}
function styleCard(n){
 const key=n.dataset.id,on=ids.includes(key);
 n.classList.toggle('in',on);
 const b=n.querySelector('button');b.textContent=on?'✓':'＋';b.setAttribute('aria-pressed',String(on));
 b.title=(on?'移出对照':'加入对照')+' · '+all.get(key).title;b.setAttribute('aria-label',b.title)
}
function card(p){
 const n=document.createElement('article');n.dataset.id=p.id;
 text('small',p.zone+'　/　'+p.group,n);
 text('button','',n).onclick=()=>toggle(p.id);
 const a=text('a','',n);a.href=view(p.id);a.title='查看三维单体 · '+p.title;
 const img=text('img','',a);img.src=src(p.id);img.alt=p.title+'轴测图';img.loading='lazy';img.decoding='async';
 text('h3',p.title,a);
 const ll=text('p','',a);text('span',p.id,ll);text('span','高 '+p.size[2].toFixed(1)+' m',ll);
 styleCard(n);return n
}
const clean=s=>s.toLowerCase().replaceAll('教学楼','楼').replace(/\s+/g,'');
const searchable=data.map((p,i)=>[p,clean([p.title,p.alias,p.id,p.py,p.zone,p.group].join(' ')),i]);
function library(reset=false){
 const zone=$('zone').value,group=$('type').value,q=clean($('q').value),sort=$('sorting').value;
 let matches=searchable.filter(([p,qry])=>(!q||qry.includes(q)||qry.includes(q.replace(/[1-9]/g,d=>'〇一二三四五六七八九'[d])))&&(!zone||p.zone===zone)&&(!group||p.group===group));
 const metric=p=>sort==='a'?+p.area||0:sort==='e'?-p.x:p.size['xyz'.indexOf(sort)];
 if(sort)matches.sort(([a],[b])=>metric(b)-metric(a));
 const limit=mobile()?16:20,pages=Math.ceil(matches.length/limit);
 page=reset||!pages?0:Math.min(Math.max(0,page),pages-1);
 $('total').textContent=matches.length+' / '+data.length;
 $('none').hidden=!!pages;document.querySelector('.pager').hidden=pages<2;
 $('collection').replaceChildren(...matches.slice(page*limit,(page+1)*limit).map(([p])=>card(p)));
 $('numbers').textContent=(page+1)+' / '+pages;
 $('prev').disabled=!page;$('next').disabled=page+1>=pages;
}
for(const [id,field]of [['zone','zone'],['type','group']]){
 const terms=[...new Set(data.map(p=>p[field]))].sort((a,b)=>a.localeCompare(b,'zh-CN'));
 for(const term of terms)$(id).add(new Option(term,term))
}
$('views').querySelectorAll('button').forEach(b=>b.onclick=()=>{mode=b.dataset.v;refresh()});
for(const id of ['q','zone','type','sorting'])$(id).addEventListener('input',()=>library(true));
$('all').onclick=()=>{for(const id of ['q','zone','type','sorting'])$(id).value='';library(true)};
$('reset').onclick=()=>{ids=standard.slice();mode='a';update();$('draw').scrollLeft=0};
$('clear').onclick=()=>{ids=[];update()};
$('prev').onclick=()=>{page--;library();$('shelf').scrollIntoView()};
$('next').onclick=()=>{page++;library();$('shelf').scrollIntoView()};
$('return').onclick=()=>window.scrollTo({top:0,behavior:'smooth'});
window.addEventListener('scroll',()=>$('return').classList.toggle('show',$('shelf').getBoundingClientRect().top<35&&ids.length>0),{passive:true});
if(local)$('download').lastChild.nodeValue='打印对照图';
$('download').onclick=async()=>{
 if(!ids.length)return;
 if(local){window.print();return}
 const cv=document.createElement('canvas'),k=mode,list=selected();
 try{
   const pics=await Promise.all(list.map(p=>load(p.id,k)));
   paint(cv,pics,list,1650,k,2,true);
   cv.toBlob(blob=>{
    if(!blob){show('无法保存，请用浏览器打印');return}
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='Cupid-'+labels[k]+'-'+list.map(p=>p.title).join('·')+'.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),12000)
   })
 }catch{window.print()}
};
let width=innerWidth;
window.addEventListener('resize',()=>{if(width!==innerWidth){if((width<761)!==mobile())library(true);width=innerWidth}refresh()});
update();library()
})();
