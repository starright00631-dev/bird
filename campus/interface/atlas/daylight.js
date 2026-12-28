import * as THREE from 'three'

// The sky lights a north-facing tiled wall even when sunlight falls on
// the opposite side. In a gallery or under a bridge, slabs intercept much
// of that sky. Record the directions that remain visible independently of
// the moving sun. Store four depth views in one texture, on high quality.
export function daylight(renderer,scene,depth,resolution){
  const directions = [[.86,1.11,.61],[-.71,1.38,.95],[-.98,1.03,-.74],[.68,1.42,-.97]]
    .map(p=>new THREE.Vector3(...p).normalize())
  const transforms=directions.map(()=>new THREE.Matrix4())
  const size=resolution*2
  const map=new THREE.WebGLRenderTarget(size,size)
  map.depthTexture=new THREE.DepthTexture(size,size,THREE.UnsignedIntType)
  const cam=new THREE.OrthographicCamera(-90,90,90,-90,.5,1740)
  const uniforms={
    skyDepth:{value:null},skyDirections:{value:directions},skyViews:{value:transforms},
    skyScale:{value:0},skyStep:{value:1/size}
  }
  function record(center,radius) {
    const extent=Math.max(62,Math.min(268,radius*.86))
    cam.left=cam.bottom=-extent
    cam.right=cam.top=extent
    cam.updateProjectionMatrix()
    const viewport=renderer.getViewport(new THREE.Vector4())
    const auto=renderer.autoClear
    renderer.autoClear=false
    scene.overrideMaterial=depth
    renderer.setRenderTarget(map)
    renderer.clear()
    for(let i=0;i<4;i++){
      cam.position.copy(center).addScaledVector(directions[i],813)
      cam.lookAt(center)
      cam.updateMatrixWorld()
      transforms[i].multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
      renderer.setViewport((i%2)*resolution, Math.floor(i/2)*resolution, resolution,resolution)
      renderer.render(scene,cam)
    }
    renderer.setRenderTarget(null)
    renderer.setViewport(viewport)
    renderer.autoClear=auto
    scene.overrideMaterial=null
    uniforms.skyDepth.value=map.depthTexture
    uniforms.skyScale.value=extent/resolution
  }
  return {uniforms,record,clear(){uniforms.skyScale.value=0}}
}

export const daylightFragment=`
uniform sampler2D skyDepth;
uniform vec3 skyDirections[4];
uniform mat4 skyViews[4];
uniform float skyScale, skyStep;
float visibleSky(vec3 normal) {
    if (skyScale==0. || reflection || panePass || simple) return .86;
    // The receiver is biased outwards to keep its own tile joints from
    // blocking the sky. A spatial filter softens planter and roof edges.
    float visible=0.;
    float weight=.001;
    vec3 receiver=vWorld+normal*(.061+1.38*skyScale);
    vec2 offsets[4];
    offsets[0]=vec2(-1.591,.254);
    offsets[1]=vec2(1.248,1.137);
    offsets[2]=vec2(.41,-1.46);
    offsets[3]=vec2(-.203,.358);
    for(int i=0;i<4;i++){
        float facing=max(0.,dot(normal,skyDirections[i]));
        if(facing<=0.)continue;
        vec3 clip=(skyViews[i]*vec4(receiver,1.)).xyz;
        float fade=smoothstep(.74,.982,max(abs(clip.x),abs(clip.y)));
        float valid=0.;
        if(fade<1.) {
            vec2 center=vec2(i%2,i/2)*.5+.25;
            vec2 uv=center+clip.xy*.25;
            for(int tap=0;tap<4;tap++) {
                float d=textureLod(skyDepth,uv+offsets[tap]*skyStep,0.).r-.5-clip.z*.5;
                float range=(.21+skyScale*4.21)/1739.5;
                valid+=smoothstep(-range*1.49,-.035*range,d);
            }
            valid*=.25;
        }
        visible+=facing*mix(valid,.886,fade);
        weight+=facing;
    }
    return visible/weight;
}
`
