import * as THREE from 'three'

// Draw geometry once. The resolved depth texture gives the folds between
// adjacent floors and leaves, even on the side facing away from the sun.
const vertexShader=`
varying vec2 vUv;
void main(){
  vUv=uv;
  gl_Position=vec4(position.xy,0.,1.);
}
`

const depthTools=`
varying vec2 vUv;
uniform sampler2D depthMap;
uniform vec2 pixel, lens;
uniform float near, far;
float depthAt(vec2 p) {
  float z=textureLod(depthMap,p,0.).r;
  return near*far/(far+z*(near-far));
}
vec3 positionAt(vec2 p, float d){
  return vec3((p*2.-1.)*lens,-1.)*d;
}
vec3 tangentAt(vec3 c, vec2 dt){
  vec3 a=positionAt(vUv+dt,depthAt(vUv+dt))-c;
  vec3 b=c-positionAt(vUv-dt,depthAt(vUv-dt));
  return abs(a.z)<abs(b.z)?a:b;
}
`

const shadows=depthTools+`
void main(){
  float z=depthAt(vUv);
  if(z>1750.){gl_FragColor=vec4(1.);return;}
  vec3 p=positionAt(vUv,z);
  vec3 dx=tangentAt(p,vec2(pixel.x,0.));
  vec3 dy=tangentAt(p,vec2(0.,pixel.y));
  vec3 n=normalize(cross(dx,dy));
  float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  float ang=noise*6.283185;
  vec2 dir=vec2(cos(ang),sin(ang));
  mat2 rot=mat2(-.73737,.67549,-.67549,-.73737);
  float mpp=pixel.y*2.*z*lens.y;
  float radius=clamp(.81+z*.022,.86,12.);
  float radiusPx=clamp(radius/mpp,4.,69.);
  float occ=0.;
  float bias=.084+min(.11,z*.00016);
  for(int i=0;i<20;i++){
     float t=(float(i)+noise)*.05;
     float s=1.28+radiusPx*(.057+t*.92)*t;
     vec2 uv=vUv+dir*pixel*s;
     float d=depthAt(uv);
     vec3 v=positionAt(uv,d)-p;
     float r2=max(dot(v,v),.00001);
     float w=1.-smoothstep(radius*.38,radius*1.52,sqrt(r2));
     occ+=max(0.,dot(n,v)*inversesqrt(r2)-bias)*w;
     dir=rot*dir;
  }
  float ao=clamp(1.-occ*(.133-.046*smoothstep(170.,600.,z)),.48,1.);
  gl_FragColor=vec4(ao,ao,ao,1.);
}
`

const compose=depthTools+`
uniform sampler2D surface, shadow;
void main(){
  float z=depthAt(vUv);
  float ao=0., w=0.;
  float sigma=.021+z*.0065;
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
     vec2 v=vec2(float(i),float(j));
     vec2 at=vUv+pixel*v*1.47;
     float weight=1./(1.+abs(z-depthAt(at))/sigma+.5*dot(v,v));
     ao+=textureLod(shadow,at,0.).r*weight;
     w+=weight;
  }
  vec3 col=textureLod(surface,vUv,0.).rgb;
  float factor=ao/w;
  col*=mix(vec3(.98,.99,1.),vec3(1.),factor)*factor;
  // Modest contrast curve, with the sky and reflective highlights protected.
  vec3 curve=col*col*(3.-2.*col);
  col=mix(col,curve,.186);
  float edge=dot(vUv-.5,vUv-.5);
  col*=1.-.085*edge;
  gl_FragColor=vec4(col,1.);
}
`

export function contactPass(renderer,camera){
  const size=new THREE.Vector2()
  const rgba=new THREE.WebGLRenderTarget(8,8,{samples:Math.min(4,renderer.capabilities.maxSamples)})
  rgba.depthTexture=new THREE.DepthTexture(8,8,THREE.UnsignedIntType)
  const ao=new THREE.WebGLRenderTarget(8,8,{depthBuffer:false})
  const viewport=new THREE.OrthographicCamera(-1,1,1,-1,0,1)
  const plane=new THREE.PlaneGeometry(2,2)
  const uniforms={
    surface:{value:rgba.texture},depthMap:{value:rgba.depthTexture},shadow:{value:ao.texture},
    near:{value:0},far:{value:0},pixel:{value:new THREE.Vector2()},lens:{value:new THREE.Vector2()}
  }
  const mesh=fragmentShader=>{
     const mat=new THREE.ShaderMaterial({vertexShader,fragmentShader,uniforms,depthTest:false,depthWrite:false})
     const o=new THREE.Mesh(plane,mat)
     o.frustumCulled=false
     return o
  }
  const calc=mesh(shadows)
  const apply=mesh(compose)
  return function render(scene){
     renderer.getDrawingBufferSize(size)
     rgba.setSize(size.x,size.y)
     ao.setSize(size.x,size.y)
     uniforms.near.value=camera.near
     uniforms.far.value=camera.far
     uniforms.pixel.value.set(1/size.x,1/size.y)
     uniforms.lens.value.set(1/camera.projectionMatrix.elements[0],1/camera.projectionMatrix.elements[5])
     renderer.setRenderTarget(rgba)
     renderer.render(scene,camera)
     const {calls,triangles}=renderer.info.render
     renderer.setRenderTarget(ao)
     renderer.render(calc,viewport)
     renderer.setRenderTarget(null)
     renderer.render(apply,viewport)
     return {calls:calls+2,triangles:triangles+4}
  }
}
