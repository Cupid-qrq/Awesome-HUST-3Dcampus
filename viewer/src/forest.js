import * as T from 'three';
const origin=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3(),up=new T.Vector3(0,1,0);
const buf=new T.Matrix4();
function tweak(m){
  const a=m.name||'';
  if (/Leaf|Bloom|Crown|Foliage/.test(a)){
    m.roughness=.94; m.metalness=0;
    if(m.alphaTest>0){
      m.alphaTest=/LeafSpray|Pine|Willow|Bloom/.test(a)?.30:.38;
      // The normals describe radiance over a crown, not a flat sheet.
      m.onBeforeCompile=shader=>{
        shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_begin>',
          '#include <normal_fragment_begin>\n if(!gl_FrontFacing){ normal *= -1.0; }');
      };
      m.customProgramCacheKey=()=> 'tree-two-sided-3';
      m.forceSinglePass=true;
    }
  }
  if(m.map)m.map.anisotropy=/Bark/.test(a)?4:1;
  m.needsUpdate=true;
}
function templates(g){
  const a=new Map();
  for(const node of g.scene.children){
    const draws=[];
    let v=node.userData.form;
    node.traverse(t=>{
      if(!t.isMesh)return;
      if(v===undefined)v=t.userData.form;
      tweak(t.material);
      draws.push(t);
    });
    if(draws.length)a.set(+v,draws);
  }
  return a;
}
export class Forest {
  constructor(array,low){
    this.group=new T.Group();this.group.name='喻家山与校园林冠';
    const plants=this.plants=array;
    this.count=plants.length/8;
    this.records=new Map();
    const lowMap=templates(low);
    const sizes=new Uint32Array(120),ids=[];
    this.valid=true;
    for(let i=0;i<this.count;i++){
      const code=plants[i*8+7];
      sizes[code]++;
    }
    this.matrices=new Float32Array(this.count*16);
    this.colours=new Float32Array(this.count*3);
    for(let i=0;i<this.count;i++){
      const j=i*8, k=i*3;
      origin.set(plants[j],plants[j+2],-plants[j+1]);
      q.setFromAxisAngle(up,plants[j+3]);const h=plants[j+4]/12;
      s.set(h*plants[j+5],h,h*plants[j+5]);
      buf.compose(origin,q,s).toArray(this.matrices,i*16);
      let shade=plants[j+6]**1.44;
      this.colours[k]=shade*(.855+.092*Math.sin(i*8.17));
      this.colours[k+1]=shade*(.865+.059*Math.cos(i*4.25));
      this.colours[k+2]=shade*(.96+.08*Math.sin(i*2.51));
    }
    this.sizes=sizes;
    this.addLevel(lowMap,0);
    this.level=0;
    this.prev=new T.Vector3(Infinity,0,0);
    this.dir=new T.Vector3();
    this.lastQ=-10;
    this.frustum=new T.Frustum();
    this.proj=new T.Matrix4();this.look=new T.Vector3();
    this.stats=[0,0,0];this.mode='summer';
  }
  addLevel(source,level){
    for(const [code,draws] of source){
      if(!this.sizes[code])continue;
      const capacity=Math.min(this.sizes[code],level===0?Infinity:level===1?1450:245);
      const rec={draws:[],count:0,capacity,code,level};
      let ia,ca;
      for(const child of draws){
        const mesh=new T.InstancedMesh(child.geometry,child.material,capacity);
        if(!ia){
          ia=mesh.instanceMatrix;ia.setUsage(T.DynamicDrawUsage);
          ca=new T.InstancedBufferAttribute(new Float32Array(capacity*3),3);
          ca.setUsage(T.DynamicDrawUsage);rec.matrix=ia.array;rec.color=ca.array;
        }
        mesh.instanceMatrix=ia;mesh.instanceColor=ca;
        mesh.name=code+'@'+level;
        mesh.frustumCulled=false;
        mesh.castShadow=true;mesh.receiveShadow=true;
        mesh.count=0;mesh.visible=false;
        rec.draws.push(mesh);this.group.add(mesh);
      }
      this.records.set(level*100+code,rec);
    }
  }
  install(gl,level){
    this.addLevel(templates(gl),level);
    this.level=Math.max(this.level,level);this.lastQ=-10;
  }
  setPalette(key){
    this.mode=key;this.lastQ=-10;
  }
  update(cam,quality=1,force=false){
    if(!this.group.visible){this.lastQ=-10;return false;}
    cam.getWorldDirection(this.look);
    const limit=quality>1?1.5:Math.max(3,cam.position.y*.026);
    if(!force&&quality===this.lastQ&&this.prev.distanceToSquared(cam.position)<limit*limit&&this.look.dot(this.dir)>.9978)return false;
    this.prev.copy(cam.position);this.dir.copy(this.look);this.lastQ=quality;
    cam.updateMatrixWorld(true);
    this.frustum.setFromProjectionMatrix(this.proj.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
    const planes=this.frustum.planes, records=this.records;
    for(const r of records.values())r.count=0;
    const arr=this.plants,xx=cam.position.x,yy=cam.position.y,zz=cam.position.z;
    const mats=this.matrices,colors=this.colours,L=this.level;
    const cache=[];
    for(const [k,v] of records)cache[k]=v;
    const near=quality>=2?236:quality>=1?136:quality>=.5?68:0;
    const mid=quality>=2?685:quality>=1?435:quality>=.5?275:60;
    const near2=near*near,mid2=mid*mid,stats=[0,0,0];
    const palette=this.mode;
    const maxDist=yy>400?Infinity:quality<.5?2200:3150;
    next:for(let i=0,j=0;i<this.count;i++,j+=8){
      const x=arr[j],y=arr[j+2]+arr[j+4]*.61,z=-arr[j+1],code=arr[j+7];
      const dist=(x-xx)**2+(y-yy)**2+(z-zz)**2;
      if(dist>maxDist*maxDist)continue;
      const padding=26+Math.min(146,Math.sqrt(dist)*.097);
      if(dist>900)for(let k=0;k<6;k++){
        const p=planes[k],n=p.normal;
        if(n.x*x+n.y*y+n.z*z+p.constant < -padding)continue next;
      }
      const factor=code>=90?.18:1;
      const level=Math.min(L,dist<near2*factor?2:dist<mid2*factor?1:0);
      let rec=cache[level*100+code];
      if(!rec||rec.count>=rec.capacity)rec=cache[code];
      if(!rec||rec.count>=rec.capacity)continue;
      let u=rec.count*16,v=i*16,d=rec.count*3,cc=i*3;
      for(let k=0;k<16;k++)rec.matrix[u+k]=mats[v+k];
      const isGolden=code<10||code>=30&&code<40||code>=70&&code<90||code>=20&&code<30&&i%4===0;
      const isBlossom=code>=60&&code<70;
      const fall=palette==='autumn'&&isGolden,spring=palette==='spring'&&isBlossom;
      rec.color[d]=colors[cc]*(fall?2.55:spring?2.78:1.);
      rec.color[d+1]=colors[cc+1]*(fall?(.49+(i%5)*.094):spring?1.48:1.);
      rec.color[d+2]=colors[cc+2]*(fall?.46:spring?3.8:1.);
      rec.count++;stats[rec.level]++;
    }
    for(const rec of records.values()){
      for(const mesh of rec.draws){mesh.visible=rec.count>0;mesh.count=rec.count;}
      if(!rec.count)continue;
      const first=rec.draws[0];
      first.instanceMatrix.clearUpdateRanges();first.instanceMatrix.addUpdateRange(0,rec.count*16);first.instanceMatrix.needsUpdate=true;
      first.instanceColor.clearUpdateRanges();first.instanceColor.addUpdateRange(0,rec.count*3);first.instanceColor.needsUpdate=true;
    }
    this.stats=stats;return true;
  }
}
