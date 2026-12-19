// Window groups follow the actual glazing bays. Ground light falloff starts at
// the luminaire centres obtained from the original instanced glTF meshes.
import * as T from 'three';

const W=2048,H=1536,E0=-2368,N1=1888,STEP=2;
const axis=(x,n)=>[-867.09+x*.99514+n*.09849,625.48+x*.09849-n*.99514];
function emitters(engine){
 const out=[],p=new T.Vector3(),m=new T.Matrix4();
 const props=engine.layers.props.find(p=>p.key==='objects');
 for(const b of props.batches){
  if(!/^lamp[0123]$/.test(b.asset))continue;
  const light=b.draws.find(el=>el.material.name==='Lamp');
  if(!light)continue;
  if(!light.geometry.boundingBox)light.geometry.computeBoundingBox();
  for(let i=0;i<b.source.length;i+=16){
   m.fromArray(b.source,i);
   light.geometry.boundingBox.getCenter(p).applyMatrix4(m);
   const h=Math.max(.60,p.y-b.source[i+13]);
   out.push([p.x,p.y,p.z,h,Math.min(1.05,Math.max(.21,h*.142)),h>=5?.85:.48]);
  }
 }
 for(const x of [-19.08,19.08])for(const y of [6.2,-14.5,-37.7,-60.4,-84.7,-109.5]){
  const [e,s]=axis(x,y);
  out.push([e,45.59,s,7.34,1.38,1.41]);
 }
 return out;
}
function lightField(lamps,site){
 const data=new Uint8Array(W*H*4);
 const add=(e,s,level,h,levelLux,channel)=>{
  const X=(e-E0)/STEP-.5,Y=(s+N1)/STEP-.5;
  const r=Math.max(h*.915,1.35)/STEP,spread=r*2.65;
  for(let y=Math.max(0,Math.floor(Y-spread));y<=Math.min(H-1,Y+spread);y++){
   for(let x=Math.max(0,Math.floor(X-spread));x<=Math.min(W-1,X+spread);x++){
    const a=((x-X)**2+(y-Y)**2)/(r*r);
    const radial=(1/(1+a)-.124)*Math.exp(-.174*a);
    if(radial<=0)continue;
    const index=(y*W+x)*4;
    const prev=data[index]+data[index+1],inc=117*radial*levelLux;
    data[index+2]=Math.round((data[index+2]*prev+level*1.30*inc)/(prev+inc));
    data[index+channel]=Math.min(255,Math.round(data[index+channel]+inc));
    data[index+3]=255;
   }
  }
 };
 for(const [x,y,z,h,lux]of lamps)add(x,z,y-h,h,lux,0);
 // Additional illumination at selected entrances is an artistic approximation.
 for(const [x,n,r,i]of [
  [-879.5,-753.2,9.7,3.3],[-866.5,-619,8,1.6],[-862.1,-577.8,17,1.6],[-899,-582,10,1.2],[-826,-587,10,1.2],
  [-486.6,-491.7,8.7,2.4],[-1211,-178,6.5,2.07],[-866,-344,14.9,2.23],
  [-1006,-220,14.5,1.7],[-657,-40,13,1.3],[-1179,-374,11,1.25],[-1194.4,-357.4,5,1.78],
  [-1481,-687,13.2,1.44],[-412,-786,18,1.5],[-648,-740,15,1.5],[716,-507,20,1.17],
  [446,-143,9,1.6],[412,-139,17,1.5],[995,-962,9,2.5],[971,342,6,1.78],[889,154,10,1.1]
 ])add(x,-n,site.ground(x,n),r,i,1);
 const tex=new T.DataTexture(data,W,H,T.RGBAFormat);
 tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;
 tex.generateMipmaps=true;tex.needsUpdate=true;
 return tex;
}
function glow(lamps){
 const geometry=new T.BufferGeometry(),xyz=[],radius=[];
 for(const [e,h,s,,,r]of lamps){xyz.push(e,h,s);radius.push(r)}
 geometry.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
 geometry.setAttribute('size',new T.Float32BufferAttribute(radius,1));
 const mat=new T.ShaderMaterial({
  uniforms:{viewport:{value:1000}},
  transparent:true,depthWrite:false,depthTest:true,toneMapped:false,blending:T.AdditiveBlending,
  vertexShader:'uniform float viewport; attribute float size; varying float alpha;\n'+
   'void main(){vec4 eye=modelViewMatrix*vec4(position,1.); float d=max(-eye.z,.1); eye.xyz*=max(.90,1.-.36/d);'+
   'gl_Position=projectionMatrix*eye;float diameter=viewport*size*projectionMatrix[1][1]/d;'+
   'gl_PointSize=clamp(diameter*2.6+6.,2.,120.);alpha=clamp(diameter*.67,.106,1.)*(1.-smoothstep(2300.,8840.,d));}',
  fragmentShader:'varying float alpha;void main(){float d=2.*length(gl_PointCoord-.5);if(d>1.)discard;'+
   'float g=exp(-6.6*d*d)*.24+exp(-63.*d*d)*.55+exp(-277.*d*d)*.53;'+
   'gl_FragColor=vec4(vec3(1.,.68,.32),alpha*g);}'
 });
 const points=new T.Points(geometry,mat);points.name='灯具光晕';points.renderOrder=5;
 points.onBeforeRender=renderer=>{renderer.getCurrentViewport(temp);mat.uniforms.viewport.value=temp.w};
 return points;
}
const temp=new T.Vector4();
// Components of the indexed glass geometry define individual lighting zones.
// Large curtain walls are divided further into office-sized bays.
export function panelAttrib(geo){
 if(geo.attributes.roomCoord)return;
 const pos=geo.attributes.position,idx=geo.index?.array,n=pos.count;
 const parent=new Uint32Array(n);
 for(let i=0;i<n;i++)parent[i]=i;
 const find=a=>{while(parent[a]!==a){parent[a]=parent[parent[a]];a=parent[a]}return a};
 if(idx){
  for(let i=0;i<idx.length;i+=3){
   const a=find(idx[i]);
   parent[find(idx[i+1])]=a;parent[find(idx[i+2])]=a;
  }
 }else for(let i=0;i<n;i+=3)parent[i+1]=parent[i+2]=i;
 const bounds=new Map(),room=new Float32Array(n*3);
 for(let i=0;i<n;i++){
  const key=find(i);parent[i]=key;
  const x=pos.getX(i),y=pos.getY(i),z=pos.getZ(i),b=bounds.get(key);
  if(!b){bounds.set(key,[x,y,z,x,y,z]);continue}
  b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.min(b[2],z);
  b[3]=Math.max(b[3],x);b[4]=Math.max(b[4],y);b[5]=Math.max(b[5],z);
 }
 for(let i=0;i<n;i++){
  const [x,y,z,X,Y,Z]=bounds.get(parent[i]);
  const w=X-x,d=Z-z,h=Y-y;
  const q=w>=d?(pos.getX(i)-x)/Math.max(w,.01):(pos.getZ(i)-z)/Math.max(d,.01);
  const f=(pos.getY(i)-y)/Math.max(h,.01);
  room[i*3]=(.001+.998*q)*Math.max(1,Math.round(Math.hypot(w,d)/3.7));
  room[i*3+1]=(.001+.998*f)*Math.max(1,Math.round(h/3.86));
  room[i*3+2]=Math.abs((x+z*9.217+y*35.69)%253);
 }
 geo.setAttribute('roomCoord',new T.BufferAttribute(room,3));
}
const header='varying vec3 duskPos;\nuniform sampler2D campusLux;\nuniform float nightMix;\nuniform float posts;\n'+
 'float roomHash(vec2 v){vec3 p=fract(vec3(v.xyx)*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}\n';
const pool=`
  vec2 fieldUV=(duskPos.xz+vec2(2368.,1888.))/vec2(4096.,3072.);
  vec3 ray=texture2D(campusLux,fieldUV).rgb;
  float offsetH=max(0.,duskPos.y-ray.b*196.154);
  vec3 bounce=vec3(1.,.606,.275)*(ray.r*posts*3.73/(1.+offsetH*offsetH*.019)+ray.g*2.15/(1.+offsetH*offsetH*.0065));
  outgoingLight+=bounce*(diffuseColor.rgb*.57+vec3(.037));
`;
const rooms=`
  vec2 tile=floor(cell);
  vec2 pane=fract(cell);
  float family=roomHash(tile+baseSeed);
  float warm=roomHash(tile+baseSeed+vec2(74.17,37.4));
  vec3 luminous=mix(vec3(1.,.522,.18),vec3(.937,.81,.636),warm);
  float shade=.65+.35*smoothstep(.04,.94,pane.y);
  float luma=family<.33?.017:.27+.64*roomHash(tile+baseSeed+8.4);
  float blind=1.-.53*smoothstep(.47,.70,roomHash(tile+baseSeed+17.15))*(.5+.5*cos(pane.x*58.));
  outgoingLight+=luminous*luma*shade*blind*eligible;
`;
function illuminate(mat,variant,u){
 const panel=variant==='panes',tile=variant==='facade';
 const vertHeader='varying vec3 duskPos;\n'+(panel?'attribute vec3 roomCoord;\nvarying vec3 bay;\n':'');
 const fragHeader=header+(panel?'varying vec3 bay;\n':'');
 const roomCode=panel?
  'vec2 cell=bay.xy;vec2 baseSeed=vec2(bay.z,21.25);vec2 frame=min(fract(cell),1.-fract(cell));'+
  'float eligible=smoothstep(.009,.026,frame.x)*smoothstep(.015,.079,frame.y)*.91;'+rooms:
  tile?'vec2 cell=vMapUv*4.;vec2 baseSeed=vec2(2.84,3.75);float eligible=1.-smoothstep(.305,.572,roughnessFactor);'+rooms:'';
 const extra=variant==='metal'?'outgoingLight+=diffuseColor.rgb*ray.g*.82;':
   variant==='lamp'?'outgoingLight+=vec3(2.7,1.79,.8);':'';
 mat.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,u);
  sh.vertexShader=vertHeader+sh.vertexShader.replace('#include <worldpos_vertex>',
    '#include <worldpos_vertex>\nvec4 posLux=vec4(transformed,1.);\n#ifdef USE_INSTANCING\n posLux=instanceMatrix*posLux;\n#endif\n duskPos=(modelMatrix*posLux).xyz;\n'+(panel?'bay=roomCoord;\n':''));
  sh.fragmentShader=fragHeader+sh.fragmentShader.replace('#include <opaque_fragment>',
   'if(nightMix>.5){\n'+pool+roomCode+extra+'\n}\n#include <opaque_fragment>');
 };
 mat.customProgramCacheKey=()=> 'campusDusk3.'+variant;
 mat.needsUpdate=true;
}
export class Dusk{
 constructor(engine){
  const lamps=emitters(engine);
  this.layers=engine.layers;
  this.halos=glow(lamps);
  this.halos.visible=false;engine.scene.add(this.halos);
  this.u={campusLux:{value:lightField(lamps,engine.site)},nightMix:{value:0},posts:{value:1}};
  const prepared=new Set();
  const keys=['terrain','roads','buildings','landmarks','axis','gardens','extras','sports','works','bridges','objects','details','life','context','meadow'];
  for(const k of keys)this.layers.items.get(k)?.traverse(m=>{
   if(!m.isMesh||!m.material.isMeshStandardMaterial||m.material.name==='Water')return;
   const mat=m.material,n=mat.name;
   const v=n==='Glazing'&&['buildings','landmarks','axis'].includes(k)?'panes':
    n.startsWith('Facade_')&&mat.map&&mat.roughnessMap?'facade':
    n==='Lamp'?'lamp':n==='Copper'?'metal':'light';
   if(v==='panes')panelAttrib(m.geometry);
   if(prepared.has(mat))return;
   illuminate(mat,v,this.u);prepared.add(mat);
  });
 }
 set(on){this.u.nightMix.value=+on;this.sync()}
 sync(){
  this.u.posts.value=+this.layers.visibility.get('props');
  this.halos.visible=!!this.u.nightMix.value&&!!this.u.posts.value&&!document.body.classList.contains('singleView');
 }
}
