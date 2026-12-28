import * as THREE from 'three'
import {detailScale} from './lens.js'
import {windowBanks,reflectEye} from './mirrors.js'
import {daylight} from './daylight.js'
import {contactPass} from './contact.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { vertex, fragment, skyVertex, skyFragment, finishes } from './lighting.js'
import { surfaces, signTextures } from './textures.js'

const vec = (x,y,z) => new THREE.Vector3(x,y,z)
const uniform = value => ({value})
const isPlant = /^(Grove_|Wood_)/
const SKY = [
  { sun: [.56,.67,.62], light: [1.234,1.156,1.04], ambient: [.241,.324,.428],
    horizon: [.661,.792,.899], haze: .00071, evening: 0 },
  { sun: [-.91,.42,.29], light: [1.44,.957,.56], ambient: [.383,.397,.463],
    horizon: [.968,.794,.599], haze: .00108, evening: .24 },
  { sun: [-1,-.127,.37], light: [.102,.067,.078], ambient: [.095,.125,.184],
    horizon: [.402,.421,.518], haze: .00104, evening: .98 }
]

function panes() {
  // Switch distant glazing to a single front face, retaining every window.
  const plane = new THREE.PlaneGeometry(1, 1)
  plane.rotateX(Math.PI / 2)
  plane.translate(0, -.5, 0)
  return plane
}

function setupShadow(size,crownMap) {
  const map = new THREE.WebGLRenderTarget(size,size)
  map.depthTexture = new THREE.DepthTexture(size,size,THREE.UnsignedIntType)
  // Leaf silhouettes must also be cut out of the depth map. Otherwise
  // sunlight casts rectangular plates across paths and building entrances.
  const depth = new THREE.ShaderMaterial({
    side:THREE.DoubleSide, uniforms:{crownMap},
    vertexShader:`
      attribute float crown;
      varying vec2 card;
      void main(){
        vec4 p=vec4(position,1.);
        card=vec2(-1.);
        #ifdef USE_INSTANCING
          p=instanceMatrix*p;
          if(crown>.5){
            int j=gl_VertexID%6;
            card=vec2(j==1||j==2||j==3 ? 1. : 0.,j==2||j==3||j==4 ? 1. : 0.);
          }
        #endif
        gl_Position=projectionMatrix*modelViewMatrix*p;
      }
    `,
    fragmentShader:`
      uniform sampler2D crownMap;
      varying vec2 card;
      void main(){
        if(card.x>=0. && texture2D(crownMap,card).a<.42)discard;
        gl_FragColor=vec4(0.);
      }
    `
  })
  depth.defaultAttributeValues.crown=[0]
  depth.colorWrite = false
  return { camera: new THREE.OrthographicCamera(-1,1,1,-1,.5,1750), map, depth }
}

export async function makeCampus(canvas, data, model, urlFor, onInvalidate) {
  const renderer = new THREE.WebGLRenderer({canvas, antialias: true, powerPreference: 'high-performance'})
  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(46,1,.23,6600)
  const reflected = new THREE.PerspectiveCamera()
  const ctx = renderer.getContext()
  const ext = ctx.getExtension('WEBGL_debug_renderer_info')
  const description = ext ? ctx.getParameter(ext.UNMASKED_RENDERER_WEBGL) : ''
  const software = /swiftshader|llvmpipe|software/i.test(description)
  const compact = matchMedia('(max-width: 760px)').matches
  const lowPower = software || compact
  const loader = new GLTFLoader()
  const [glb, maps] = await Promise.all([
    loader.parseAsync(model,''),
    surfaces(urlFor,data)
  ])
  const signs = signTextures(data)
  const root = glb.scene
  scene.add(root, signs)
  root.updateMatrixWorld(true)
  const depthSize = lowPower ? 1536 : 3072
  const shadow = setupShadow(depthSize,maps.crownMap)
  const mirror = new THREE.WebGLRenderTarget(640,360,{samples:lowPower ? 0 : 4})
  const glazing = new THREE.WebGLRenderTarget(24,24,{samples:lowPower?0:2})
  const cube = new THREE.WebGLCubeRenderTarget(lowPower?192:384)
  const probe = new THREE.CubeCamera(.75,1200,cube)
  const indirect=daylight(renderer,scene,shadow.depth,lowPower?512:1024)
  const uniforms = {
    ...maps,...indirect.uniforms,
    shadowTexel:uniform(1/depthSize), shadowSlope:uniform(1), shadowBias:uniform(.14),
    panePlane:uniform(new THREE.Vector4()), paneMatrix:uniform(new THREE.Matrix4()),
    glazing:uniform(null), panePass:uniform(false), hasPane:uniform(false),
    mirror:uniform(null), shadeMap:uniform(null), probe:uniform(null),
    shadeMatrix:uniform(new THREE.Matrix4()), mirrorMatrix:uniform(new THREE.Matrix4()),
    reflection:uniform(false), hasMirror:uniform(false), hasProbe:uniform(false),
    hasShade:uniform(false), simple:uniform(false), clockTime:uniform(0),
    evening:uniform(0), haze:uniform(.0009), cloudShift:uniform(.5),
    sun:uniform(vec(0,1,0)), sunlight:uniform(vec(1,1,1)), skyline:uniform(vec(1,1,1)),
    ambient:uniform(vec(.4,.4,.4))
  }
  const sky = new THREE.Mesh(new THREE.BoxGeometry(2,2,2),
    new THREE.ShaderMaterial({uniforms, vertexShader:skyVertex, fragmentShader:skyFragment,
      depthWrite:false, side:THREE.BackSide}))
  sky.frustumCulled = false
  sky.renderOrder = 999
  scene.add(sky)
  const materials = new Map()
  const all = []
  const terrainOccluders = []
  const glass = panes()
  const pickables = []
  const region = new THREE.Box3()
  const keyOf = o => o.userData.site
  root.traverse(o => {
    if (!o.isMesh) return
    const {site, finish, lod} = o.userData
    if (!site || !finish) throw new Error('Missing campus object metadata')
    if((finish==='leaves'||finish==='forest')&&!o.geometry.attributes.crown) {
      const n=o.geometry.attributes.position.count
      o.geometry.setAttribute('crown',new THREE.BufferAttribute(new Float32Array(n).fill(1),1))
    }
    const hasColors = !!o.geometry.attributes.color
    const library = finish==='glass' && site==='LRC'
    const cultural = site==='CC' && (finish==='glass'||finish==='stone'||finish==='frame')
    const key = finish + (library ? 'Reading' : cultural ? 'Cultural' : '') + (hasColors ? 'Faces' : 'Parts')
    if (!materials.has(key)) {
      const shader = new THREE.ShaderMaterial({
        uniforms:{...uniforms, library:uniform(library), cultural:uniform(cultural), finish:uniform(Math.max(0,finishes.indexOf(finish)))},
        vertexShader:vertex, fragmentShader:fragment,
        side:['sprays','foliage','palm','fabric','leaves','forest','balustrade'].includes(finish)
              ? THREE.DoubleSide : THREE.FrontSide,
        transparent:finish==='balustrade',
        depthWrite:finish!=='balustrade',
        vertexColors:hasColors
      })
      shader.forceSinglePass = true
      materials.set(key,shader)
    }
    o.material = materials.get(key)
    o.matrixAutoUpdate=false
    o.receiveShadow=false
    if (o.isInstancedMesh) o.computeBoundingSphere()
    if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere()
    const sphere = (o.boundingSphere || o.geometry.boundingSphere).clone().applyMatrix4(o.matrixWorld)
    const siteInfo = data.sites[site]
    if (siteInfo) pickables.push(o)
    if (!siteInfo && site!=='Horizon' && (['water','meadow','paving','asphalt'].includes(finish) ||
      ['Lake_walk','Canopies','BoYaClock','Waterfront','Pond_path','Academic_walk','Gate','Island'].includes(site)
      && !['balustrade','sprays','leaves','bark','foliage'].includes(finish)))terrainOccluders.push(o)
    if (finish==='water')region.expandByObject(o)
    const flat = finish==='glass' && o.isInstancedMesh
    const item = {o, finish, original:o.geometry, flat, site, lod, sphere,
      structure:!!siteInfo, plant:isPlant.test(site), detail:!!siteInfo && o.isInstancedMesh}
    all.push(item)
  })
  const findWindowBank=windowBanks(all)
  const previousShadow = vec(1e5,1e5,1e5)
  const previousProbe = vec(1e5,1e5,1e5)
  let shadowScale = 0
  let quality = lowPower ? 'balanced' : 'high'
  let plans = true
  let mood = 0
  const center = vec(0,0,0)
  const groundSpot = vec(0,0,0)
  const forward = vec(0,0,-1)
  const up = vec(0,1,0)
  const wanted = new THREE.Vector2()
  const post=contactPass(renderer,camera)
  const frustum = new THREE.Frustum()
  const vp = new THREE.Matrix4()
  let rendered = {}
  const refresh = () => {
    previousShadow.setScalar(1e5)
    previousProbe.setScalar(1e5)
    uniforms.hasProbe.value=false
  }
  function light(i) {
    mood=i
    const settings=SKY[i]
    uniforms.sun.value.fromArray(settings.sun).normalize()
    uniforms.sunlight.value.fromArray(settings.light)
    uniforms.skyline.value.fromArray(settings.horizon)
    uniforms.ambient.value.fromArray(settings.ambient)
    uniforms.evening.value=settings.evening
    uniforms.haze.value=settings.haze
    uniforms.cloudShift.value=.88-Math.atan2(settings.sun[2],settings.sun[0])/(2*Math.PI)
    refresh()
  }
  light(0)
  function resize() {
    const w=canvas.clientWidth, h=canvas.clientHeight
    if (!w || !h) return
    const cap = quality==='high' ? 2.9e6 : 1.55e6
    const dpr = Math.min(devicePixelRatio,1.8,Math.sqrt(cap/(w*h)))
    renderer.setPixelRatio(dpr)
    renderer.setSize(w,h,false)
    camera.aspect=w/h
    camera.updateProjectionMatrix()
    const scale = Math.min(1,(quality==='high'?1440:640)/Math.max(w,h))
    mirror.setSize(Math.max(4,Math.floor(w*scale)), Math.max(4,Math.floor(h*scale)))
    glazing.setSize(mirror.width, mirror.height)
    refresh()
    onInvalidate()
  }
  function visible(pass,fast=false) {
    const shadowPass=pass==='shadow'||pass==='sky'
    const extra=pass!=='main'
    const ref=shadowPass ? groundSpot : pass==='probe' ? probe.position : camera.position
    const balanced=quality!=='high'
    const moving=fast&&balanced
    const aerial=camera.position.y>240
    const scale=extra?1:detailScale(camera.fov)
    const farLimit=shadowPass ? shadowScale*1.55 : pass==='probe' ? 405 : Math.max(630,camera.position.y*2.4)
    for(const b of all){
      const {o,finish,site,sphere,detail,lod,plant,flat} = b
      const dist=Math.max(0,sphere.center.distanceTo(ref)-sphere.radius)/scale
      let yes=true
      if(!plans && data.sites[site]?.status==='design')yes=false
      if(site==='Horizon' && extra)yes=false
      if(lod===1 && (extra||moving||dist>(balanced?76:132)))yes=false
      if(lod===2 && (pass==='probe'||moving||dist>(extra?67:balanced?137:226)))yes=false
      if(finish==='sprays' && (extra || dist>(balanced?110:193)))yes=false
      if(lod===3 && dist>(balanced?870:1320)+camera.position.y*1.45)yes=false
      if(extra && ['water','balustrade','mark'].includes(finish))yes=false
      if(extra && finish==='lamp' && (shadowPass||uniforms.evening.value<.27))yes=false
      if(shadowPass && finish==='forest' && (dist>270 || balanced))yes=false
      if(shadowPass && ['meadow','paving','asphalt','glass','turf','screen'].includes(finish))yes=false
      if(extra && dist>farLimit && (plant||b.structure))yes=false
      if(plant && finish!=='forest' && dist>Math.max(moving?260:balanced?536:850,camera.position.y*1.57))yes=false
      if(detail && dist>(moving?225:extra?320:balanced?430:630)+camera.position.y*.29) {
        yes=yes&&['glass','frame','brick','balustrade','stone'].includes(finish) && dist<farLimit*1.22
      }
      if(moving&&lod!==0 && lod!==3)yes=false
      if(detail && dist>farLimit*1.26 && !aerial)yes=false
      if(pass==='sky'){
        // Keep the sky test small. Omit mullions and planting, include
        // the walkable canopy floors excluded from the direct sun pass.
        const opaque=['stone','brick','frame','roof','slate','surface','timber','paving','solar']
        yes=b.structure && lod===0 && dist<Math.min(486,shadowScale*1.86)
          && opaque.includes(finish) && (plans||data.sites[site]?.status!=='design')
      }
      if(flat)o.geometry=dist>58||extra||fast ? glass : b.original
      o.visible=yes
    }
    signs.visible=!shadowPass && pass!=='window'
    sky.visible=!shadowPass
  }
  function shaded(radius) {
    const scale=radius>380 ? 780 : radius>225 ? 472 : radius>125 ? 283 : radius>60 ? 171 : 89
    const pos=groundSpot.copy(center)
    if(pos.y>71||camera.position.distanceTo(pos)>280&&camera.position.y<28){
      camera.getWorldDirection(forward)
      pos.copy(camera.position).addScaledVector(forward,68)
    }
    pos.y=0
    if(previousShadow.distanceTo(pos)<scale*.17 && scale===shadowScale)return
    shadowScale=scale
    previousShadow.copy(pos)
    const c=shadow.camera
    c.position.copy(pos).addScaledVector(uniforms.sun.value,822)
    c.lookAt(pos)
    c.left=-scale
    c.right=scale
    c.top=scale
    c.bottom=-scale
    c.updateProjectionMatrix()
    c.updateMatrixWorld()
    uniforms.shadeMatrix.value.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
    uniforms.shadowBias.value=Math.max(.025,.49*scale/depthSize)
    uniforms.shadowSlope.value=2*scale*scale/(c.far-c.near)
    visible('shadow')
    scene.overrideMaterial=shadow.depth
    renderer.setRenderTarget(shadow.map)
    renderer.render(scene,c)
    renderer.setRenderTarget(null)
    scene.overrideMaterial=null
    uniforms.shadeMap.value=shadow.map.depthTexture
    uniforms.hasShade.value=true
    if(quality==='high'&&!software&&scale<=472){
      visible('sky')
      indirect.record(pos,scale)
    }else indirect.clear()
  }
  function localProbe(high){
    uniforms.hasProbe.value=false
    if(!high||camera.position.y>135||camera.position.y<.15)return
    if(previousProbe.distanceTo(camera.position)>39){
      probe.position.copy(camera.position)
      probe.position.y=Math.min(24,Math.max(4,probe.position.y))
      previousProbe.copy(camera.position)
      visible('probe')
      uniforms.probe.value=null
      probe.update(renderer,scene)
      uniforms.probe.value=cube.texture
    }
    uniforms.hasProbe.value=true
  }
  function reflectLake() {
    reflectEye(camera,reflected,up,.138,uniforms.mirrorMatrix.value)
    uniforms.reflection.value=true
    uniforms.mirror.value=null
    visible('mirror')
    renderer.setRenderTarget(mirror)
    renderer.render(scene,reflected)
    renderer.setRenderTarget(null)
    uniforms.reflection.value=false
    uniforms.mirror.value=mirror.texture
    uniforms.hasMirror.value=true
  }
  function reflectWindow(bank) {
    const {normal,distance}=bank
    reflectEye(camera,reflected,normal,distance,uniforms.paneMatrix.value)
    uniforms.panePlane.value.set(normal.x,normal.y,normal.z,-distance)
    uniforms.panePass.value=true
    uniforms.glazing.value=null
    visible('window')
    renderer.setRenderTarget(glazing)
    renderer.render(scene,reflected)
    renderer.setRenderTarget(null)
    uniforms.panePass.value=false
    uniforms.glazing.value=glazing.texture
    uniforms.hasPane.value=true
  }
  const lakes = data.water.map(([rim])=>{
    const box = new THREE.Box3()
    for(const [x,y] of rim)box.expandByPoint(vec(x,.14,-y))
    return box
  })
  function render(focus,fast=false) {
    center.copy(focus)
    const r = camera.position.distanceTo(center)
    camera.near=Math.min(11,Math.max(.17,camera.position.y*.0053))
    camera.far=21600
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    uniforms.hasMirror.value=false
    uniforms.hasPane.value=false
    uniforms.simple.value=fast
    if(!fast)shaded(Math.max(camera.position.y*1.32,Math.min(r*.69,490)))
    if(!fast)localProbe(quality==='high')
    frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
    if (!fast && quality==='high' && !software && camera.position.y<54) {
      const bank=findWindowBank(camera,frustum,data,plans)
      if(bank)reflectWindow(bank)
    }
    const waterInView=camera.position.y>.3 && camera.position.y<420 &&
        lakes.some(box=>box.distanceToPoint(camera.position)<527 && frustum.intersectsBox(box))
    if (waterInView && (!fast||quality==='high'&&!software&&camera.position.y<140)) reflectLake()
    visible('main',fast)
    const ao=quality==='high'&&!fast&&!software
    if(!ao)renderer.render(scene,camera)
    const {calls,triangles}=ao?post(scene):renderer.info.render
    rendered = {calls,triangles,detailScale:detailScale(camera.fov),ao,paneReflection:uniforms.hasPane.value,
      skyLight:indirect.uniforms.skyScale.value>0,mirror:uniforms.hasMirror.value,probe:uniforms.hasProbe.value,shadows:uniforms.hasShade.value}
  }
  function hit(x,y,filter=null){
    const bounds=canvas.getBoundingClientRect()
    wanted.set((x-bounds.left)/bounds.width*2-1,1-2*(y-bounds.top)/bounds.height)
    const ray=new THREE.Raycaster()
    ray.setFromCamera(wanted,camera)
    // Bounding spheres run first, before individual per-pane tests.
    const candidates=pickables.filter(o=>o.visible &&
      ray.ray.intersectsSphere((o.boundingSphere||o.geometry.boundingSphere).clone().applyMatrix4(o.matrixWorld)))
    const first=ray.intersectObjects(candidates,false)[0]
    if(!first || filter && filter!==keyOf(first.object))return null
    // A lower deck can hide a facade from a low camera. Do not allow a
    // field note to pass through solid ground, water or a bridge.
    ray.far=first.distance-.025
    if(ray.intersectObjects(terrainOccluders.filter(o=>o.visible),false).length)return null
    const {point,object,instanceId,face}=first
    const m=object.matrixWorld.clone()
    if(instanceId!==undefined){
      const local=new THREE.Matrix4()
      object.getMatrixAt(instanceId,local)
      m.multiply(local)
    }
    const n=face.normal.clone().applyNormalMatrix(new THREE.Matrix3().getNormalMatrix(m))
    return {site:keyOf(object),point,normal:n,finish:object.userData.finish}
  }
  resize()
  return {scene, camera, render, resize, hit, root,
    get stats(){return {...rendered,quality,software,plans,mood}},
    get plans(){return plans},
    set plans(value){plans=value;refresh();onInvalidate()},
    get quality(){return quality},
    set quality(value){quality=value;resize()},
    get mood(){return mood},
    set mood(i){light(i);onInvalidate()}
  }
}
