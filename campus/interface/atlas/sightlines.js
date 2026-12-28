// Give each solid building its own pixel value and draw everything else
// as an occluder. This check runs on the exported geometry, including the
// instance transforms, walkable ground and foreground canopy.
import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {ground} from './ground.js'

const WIDTH=168,HEIGHT=100
window.sightlines=async data=>{
  const buffer=await document.querySelector('input').files[0].arrayBuffer()
  const root=(await new GLTFLoader().parseAsync(buffer,'')).scene
  const scene=new THREE.Scene()
  scene.add(root)
  const path=ground(data)
  const names=Object.keys(data.sites)
  const camera=new THREE.PerspectiveCamera(46,WIDTH/HEIGHT,.23,4500)
  const renderer=new THREE.WebGLRenderer({antialias:false,powerPreference:'high-performance'})
  const target=new THREE.WebGLRenderTarget(WIDTH,HEIGHT)
  renderer.setRenderTarget(target)
  const palette=new Map()
  const pixels=new Uint8Array(WIDTH*HEIGHT*4)
  root.traverse(obj=>{
    if (!obj.isMesh)return
    const {site,finish,lod}=obj.userData
    if(finish==='balustrade'||finish==='sprays'||lod===2){
      obj.visible=false
      return
    }
    const code=names.indexOf(site)+1
    if(code>=255)throw new Error('Expand the sightline palette')
    if(!palette.has(code)){
      palette.set(code,new THREE.ShaderMaterial({
        uniforms:{key:{value:code/255}},
        vertexShader:`
        void main() {
          vec4 pos=vec4(position,1.);
          #ifdef USE_INSTANCING
          pos=instanceMatrix*pos;
          #endif
          gl_Position=projectionMatrix*modelViewMatrix*pos;
        }`,
        fragmentShader:`uniform float key;
        void main(){gl_FragColor=vec4(key,0.,0.,1.);}`,
        side:THREE.DoubleSide
      }))
    }
    obj.material=palette.get(code)
    obj.matrixAutoUpdate=false
  })
  function fraction([x,y,z,u,v,h,fov],code,walk){
    const eye=walk ? path.nearest(x,y,true,z-1.65) : [x,y,z]
    if(!eye)throw new Error('No ground for '+names[code-1])
    camera.position.set(eye[0],eye[2],-eye[1])
    camera.fov=fov
    camera.lookAt(u,h,-v)
    camera.updateProjectionMatrix()
    renderer.render(scene,camera)
    renderer.readRenderTargetPixels(target,0,0,WIDTH,HEIGHT,pixels)
    let n=0
    for(let j=0;j<pixels.length;j+=4)if(pixels[j]===code)n++
    return Math.round(10000*n/(WIDTH*HEIGHT))/100
  }
  const result={}
  for (const [i,key] of names.entries()){
    const site=data.sites[key]
    result[key]={
      walk:fraction(site.walk,i+1,true),
      search:fraction(site.view,i+1,false)
    }
  }
  target.dispose()
  renderer.dispose()
  return result
}
