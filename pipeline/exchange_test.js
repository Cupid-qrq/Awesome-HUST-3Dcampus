// Import a standalone GLB in Three.js. Intentionally independent of the campus viewer.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
const file=location.search.slice(1).split('&')[0];
async function run(){
 const start=performance.now();
 const canvas=document.querySelector('canvas');
 const r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true,powerPreference:'low-power'});
 r.setSize(1280,800);
 r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.01;
 const sc=new T.Scene();sc.background=new T.Color(0xe6e9e2);
 const [gl,sky]=await Promise.all([new GLTFLoader().loadAsync(file+'.glb'),new HDRLoader().setDataType(T.FloatType).loadAsync('day_1k.hdr')]);
 const pm=new T.PMREMGenerator(r);
 for(let i=0;i<sky.image.data.length;i++)sky.image.data[i]=Math.min(12,sky.image.data[i]);
 sc.environment=pm.fromEquirectangular(sky).texture;sc.environmentIntensity=.46;
 sc.add(new T.HemisphereLight(0xe6eaf1,0x918c7d,1.02));
 const sun=new T.DirectionalLight(0xffefd0,2.63);sun.position.set(-7,11,9);sc.add(sun);
 sc.add(gl.scene);
 let ids=new Set(),instances=new Map(),meshes=0,draws=0,count=0;
 for(const root of gl.scene.children){
  root.traverse(o=>{
   if(o.userData.layer==='architecture')ids.add(o.userData.feature);
   if(o.isMesh)meshes++;
   if(o.isInstancedMesh){
    draws++;count+=o.count;
    let q=o;
    while(q&&!q.userData.asset&&q.userData.species===undefined)q=q.parent;
    if(q)instances.set(q.userData.asset||('tree'+q.userData.form),o.count);
   }
  })
 }
 const nr=Array.from(instances.values()).reduce((a,b)=>a+b,0);
 const cam=gl.cameras[0];
 if(!cam)throw Error('missing camera');
 gl.scene.updateMatrixWorld(true);
 cam.aspect=1.6;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
 r.render(sc,cam);
 const ctx=r.getContext();ctx.finish();
 const report={file,milliseconds:Math.round(performance.now()-start),ids:ids.size,webglError:ctx.getError(),meshes,instancedPrimitives:draws,instances:nr,
  distinctForms:instances.size,cameras:gl.cameras.length,triangles:r.info.render.triangles,calls:r.info.render.calls};
 console.log(JSON.stringify(report));
 if(ids.size!==637||file==='HUST'&&nr!==110291||report.webglError)throw new Error(JSON.stringify(report));
 document.title='ready '+file;document.body.dataset.report=JSON.stringify(report);
}
run().catch(e=>{document.title='error '+e.message;console.error(e.message,e.stack)});
