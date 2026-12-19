// NOAA approximate solar position equations. Inputs are the calendar date,
// China Standard Time in minutes, and the WGS84 origin of the local campus grid.
// See https://gml.noaa.gov/grad/solcalc/solareqns.PDF
const rad=Math.PI/180;
const {sin,cos,atan2,acos,asin,PI}=Math;
export function sun(date,minutes,center=[114.417,30.517]){
 const [year,month,day]=date.split('-').map(Number);
 const jan=Date.UTC(year,0,1),t=Date.UTC(year,month-1,day),days=(Date.UTC(year+1,0,1)-jan)/86400000;
 const angle=2*PI/days*((t-jan)/86400000+(minutes-720)/1440);
 const eq=229.18*(.000075+.001868*cos(angle)-.032077*sin(angle)-.014615*cos(2*angle)-.040849*sin(2*angle));
 const dec=.006918-.399912*cos(angle)+.070257*sin(angle)-.006758*cos(2*angle)+.000907*sin(2*angle)-.002697*cos(3*angle)+.00148*sin(3*angle);
 const lat=center[1]*rad,offset=eq+4*center[0]-8*60;
 const a=((minutes+offset)/4-180)*rad;
 const east=-cos(dec)*sin(a),north=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(a);
 const up=sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(a);
 const elevation=asin(Math.min(1,Math.max(-1,up)))/rad;
 const azimuth=(atan2(east,north)/rad+360)%360;
 const noon=720-offset;
 // Avoid very grazing light, where flat-horizon geometry and finite shadow
 // coverage are a poor representation of the local skyline.
 const extent=4*acos((sin(5*rad)-sin(lat)*sin(dec))/(cos(lat)*cos(dec)))/rad;
 const lo=Math.ceil((noon-extent)/5)*5,hi=Math.floor((noon+extent)/5)*5;
 return {east,north,up,elevation,azimuth,noon,lo,hi,shade:10./Math.tan(elevation*rad)};
}
export function solarControls(engine,changed,params){
 const $=id=>document.getElementById(id);
 const day=$('sunDate'),clock=$('sunMinutes'),chart=$('sunPlot');
 if(/^\d{4}-\d\d-\d\d$/.test(params.get('date')||''))day.value=params.get('date');
 if(!day.value)day.value='2026-06-21';
 const pad=v=>String(v).padStart(2,'0');
 const hm=v=>pad(Math.floor(v/60))+':'+pad(Math.floor(v%60));
 let time=720;
 if(params.has('minute')&&Number.isFinite(Number(params.get('minute'))))time=Number(params.get('minute'));
 function paint(){
  const pos=engine.solar,ctx=chart.getContext('2d');
  const W=chart.width,H=chart.height,lo=Number(clock.min),hi=Number(clock.max);
  const x=t=>12+(W-24)*(t-lo)/(hi-lo),y=h=>H-28-(H-46)*h/90;
  ctx.clearRect(0,0,W,H);
  ctx.lineWidth=1.8;ctx.lineCap='round';
  ctx.strokeStyle='#cad7ce';ctx.beginPath();ctx.moveTo(12,H-28);ctx.lineTo(W-12,H-28);ctx.stroke();
  ctx.setLineDash([4,8]);ctx.beginPath();ctx.moveTo(x(pos.noon),12);ctx.lineTo(x(pos.noon),H-28);ctx.stroke();ctx.setLineDash([]);
  ctx.lineWidth=3.2;ctx.strokeStyle='#54836e';
  ctx.beginPath();
  for(let t=lo;t<=hi;t+=5)ctx.lineTo(x(t),y(sun(day.value,t,engine.site.center).elevation));
  ctx.stroke();ctx.lineTo(x(hi),H-28);ctx.lineTo(12,H-28);ctx.closePath();
  ctx.fillStyle='#4a825f1a';ctx.fill();
  const u=x(Number(clock.value)),v=y(pos.elevation);
  ctx.fillStyle='#bc6130';ctx.strokeStyle='#fffdf7';ctx.lineWidth=3;ctx.beginPath();ctx.arc(u,v,8.3,0,2*PI);ctx.fill();ctx.stroke();
  ctx.fillStyle='#44685e';ctx.font='20px Segoe UI';ctx.textAlign='left';ctx.fillText(hm(lo),7,H-4);
  ctx.textAlign='center';ctx.fillText(hm(Math.round(pos.noon)),x(pos.noon),H-4);
  ctx.textAlign='right';ctx.fillText(hm(hi),W-7,H-4);
 }
 function update(on=true){
  if(!day.value)return;
  const center=engine.site.center;
  const bounds=sun(day.value,720,center);
  clock.min=bounds.lo;clock.max=bounds.hi;clock.value=time;time=Number(clock.value);
  const pos=engine.solar=sun(day.value,time,center);
  engine.solar.date=day.value;engine.solar.minutes=time;
  $('solarTime').textContent=hm(time);
  $('sunAltitude').textContent=pos.elevation.toFixed(1)+'°';
  $('sunAzimuth').textContent=pos.azimuth.toFixed(1)+'°';
  $('sunLength').textContent=pos.shade.toFixed(1)+' m';
  paint();
  if(on&&engine.lightKey==='solar'){engine.applySun();changed()}
 }
 day.onchange=()=>{if(!day.value)day.value=engine.solar.date;update()};
 clock.oninput=()=>{time=Number(clock.value);update()};
 $('solarNoon').onclick=()=>{time=Math.round(engine.solar.noon/5)*5;update()};
 update(false);
}
