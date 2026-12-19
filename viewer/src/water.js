import * as T from 'three';

// One additional view, across the closest visible water surface. We only
// refresh the reflection after a camera move, never on a permanent timer.
const up=new T.Vector3(0,1,0);
const forward=new T.Vector3(),look=new T.Vector3();
const clip=new T.Plane(),p=new T.Vector4(),q=new T.Vector4(),zero=new T.Vector3();
const test=new T.Frustum(),mat=new T.Matrix4();
const bias=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
export class Water {
 constructor(engine){
  this.engine=engine;
  this.group=engine.layers.items.get('water');
  this.cam=new T.PerspectiveCamera();
  this.map=new T.WebGLRenderTarget(1024,672,{type:engine.renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,
    minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true});
  this.u={
   reflectionMap:{value:this.map.texture},waterProjection:{value:new T.Matrix4()},
   surfaceLevel:{value:-1e4},weightWater:{value:0}
  };
  this.list=[];
  this.group.traverse(m=>{
   if(!m.isMesh||m.material.name!=='Water')return;
   const g=m.geometry;g.computeBoundingBox();
   this.list.push({box:g.boundingBox,water:g.boundingBox.max.y-.017});
   const material=m.material;
   material.roughness=.257;material.metalness=.153;
   material.normalScale?.setScalar(.31);
   material.onBeforeCompile=shader=>{
    Object.assign(shader.uniforms,this.u);
    shader.vertexShader='varying vec3 wPos;\n'+shader.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\n wPos=(modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader='varying vec3 wPos;\nuniform sampler2D reflectionMap;\nuniform mat4 waterProjection;\nuniform float surfaceLevel;\nuniform float weightWater;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
      if (weightWater>0.001 && abs(wPos.y-surfaceLevel)<0.09) {
        vec4 hu=waterProjection*vec4(wPos,1.);
        vec2 uvMirror=hu.xy/max(0.0001,hu.w);
        vec2 shore=min(uvMirror,1.-uvMirror);
        float softEdge=smoothstep(0.002,0.065,min(shore.x,shore.y));
        vec2 waves=vec2(0.,0.);
        #ifdef USE_NORMALMAP
          vec2 ripples=texture2D(normalMap,vNormalMapUv + vec2(0.371,-0.139)).xy-.5;
          vec2 crossWave=texture2D(normalMap,wPos.xz*vec2(.049,.101)).xy-.5;
          waves=ripples*vec2(.033,.064)+crossWave*vec2(.032,.035);
        #endif
        float angle=1.0-abs(dot(normalize(vViewPosition),normal));
        vec3 pond=texture2D(reflectionMap,uvMirror+waves,0.87).rgb;
        float r=clamp(.134+.75*pow(angle,1.9),.13,.78);
        outgoingLight=mix(outgoingLight,pond*vec3(.78,.854,.84),r*softEdge*weightWater);
      }
      #include <opaque_fragment>
    `);
   };
   material.customProgramCacheKey=()=> 'lake-surface-4';
   material.needsUpdate=true;
  });
 }
 update(moving,quality){
  const {renderer,scene,cam,shadow,path,sky,target}=this.engine;
  this.u.weightWater.value=0;
  if(!this.group.visible||moving||quality<1||cam.position.y>193)return;
  test.setFromProjectionMatrix(mat.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
  let score=Infinity,level;
  for(const {box,water} of this.list){
   if(water+.275>cam.position.y||!test.intersectsBox(box))continue;
   const near=box.distanceToPoint(cam.position);
   const s=near+.5*box.distanceToPoint(target);
   if(s<score){score=s;level=water}
  }
  if(level===undefined||score>285)return;
  // Mirror both position and basis vectors. Oblique near-plane clipping
  // excludes submerged triangles (Lengyel, 2004, as in Three.js Reflector).
  const reflection=this.cam;
  reflection.copy(cam,false);
  reflection.position.y=2*level-cam.position.y;
  cam.getWorldDirection(forward);forward.y=-forward.y;
  reflection.up.copy(up).applyQuaternion(cam.quaternion);reflection.up.y*=-1;
  reflection.lookAt(look.copy(reflection.position).add(forward));reflection.updateMatrixWorld(true);
  const projection=reflection.projectionMatrix;
  this.u.waterProjection.value.copy(bias).multiply(projection).multiply(reflection.matrixWorldInverse);
  clip.setFromNormalAndCoplanarPoint(up,zero.set(0,level-.025,0)).applyMatrix4(reflection.matrixWorldInverse);
  p.set(clip.normal.x,clip.normal.y,clip.normal.z,clip.constant);
  const a=projection.elements;
  q.set((Math.sign(p.x)+a[8])/a[0],(Math.sign(p.y)+a[9])/a[5],-1,(1+a[10])/a[14]);
  const den=p.dot(q);
  if(Math.abs(den)<.00012)return;
  p.multiplyScalar(2/den);
  a[2]=p.x;a[6]=p.y;a[10]=p.z+1-.0006;a[14]=p.w;
  reflection.projectionMatrixInverse.copy(projection).invert();
  const screen=renderer.getRenderTarget(),background=scene.background,showShadow=shadow.visible;
  const wide=Math.min(quality>1?1696:1000,renderer.domElement.width);
  const high=Math.min(quality>1?1350:893,Math.round(wide/cam.aspect));
  this.map.setSize(wide,high);
  try {
   shadow.visible=this.group.visible=path.visible=false;scene.background=sky;
   renderer.setRenderTarget(this.map);
   renderer.render(scene,reflection);
  }finally{
   renderer.setRenderTarget(screen);shadow.visible=showShadow;this.group.visible=path.visible=true;
   scene.background=background;
  }
  this.u.surfaceLevel.value=level;
  this.u.weightWater.value=T.MathUtils.smoothstep(290-score,0,180);
 }
}
