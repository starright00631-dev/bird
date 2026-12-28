// Local material sources are listed under materials/sources.json (CC0).
import * as THREE from 'three'

const source = {
  sky: 'cloud_layers.jpg',
  grass: 'leafy_grass_diff_1k.jpg',
  concrete: 'concrete_wall_007_diff_1k.jpg',
  wood: 'brown_planks_08_diff_1k.jpg',
  paving: 'pavement_04_diff_1k.jpg',
  road: 'clean_asphalt_diff_1k.jpg',
  leafColor: 'island_tree_01_leaves_diff_1k.jpg',
  leafAlpha: 'island_tree_01_leaves_alpha_1k.jpg'
}

function sheet(width, height = width) {
  const el = document.createElement('canvas')
  el.width = width
  el.height = height
  return el.getContext('2d')
}

export function branch(leaves, alpha) {
  const image = sheet(1024)
  image.drawImage(leaves, 0, 0, 1024, 1024)
  const pixels = image.getImageData(0, 0, 1024, 1024)
  image.drawImage(alpha, 0, 0, 1024, 1024)
  const coverage = image.getImageData(0, 0, 1024, 1024).data
  for (let i = 0; i < coverage.length; i += 4) {
    pixels.data[i + 3] = coverage[i]
  }
  image.putImageData(pixels, 0, 0)
  let seed = 726
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647
  const c = sheet(768)
  const drawTwig = (x, y, a, l, step) => {
    const X = x + Math.cos(a) * l
    const Y = y + Math.sin(a) * l
    c.strokeStyle = '#524c30'
    c.lineWidth = l / 38
    c.beginPath()
    c.moveTo(x, y)
    c.quadraticCurveTo((x + X) * .5 - l * .03, (y + Y) * .5, X, Y)
    c.stroke()
    for (let i = 1; i <= 7; i++) {
      const t = .22 + i * .11
      const sx = x + (X - x) * t
      const sy = y + (Y - y) * t
      const angle = a + (i % 2 ? 1 : -1) * (.47 + random() * .69)
      if (step && i <= 7) {
        drawTwig(sx, sy, angle, l * (.28 + .22 * random()), step - 1)
      }
      if (step <= 1) {
        c.save()
        c.translate(sx, sy)
        c.rotate(angle + Math.PI / 2)
        const h = 74 + random() * 84
        const index = Math.floor(random() * 5)
        c.drawImage(image.canvas, 10 + index * 193, 0, 193, 515, -h * .218, -h, h * .436, h)
        c.restore()
      }
    }
  }
  drawTwig(382, 765, -1.57, 514, 1)
  drawTwig(389, 753, -2.36, 290, 1)
  return c.canvas
}

// Rasterize a radial group of twigs into a small reusable alpha texture.
// Individual leaf sprays and woody branches are separate at walking distance.
export function crown() {
  const c=sheet(512)
  let seed=59159
  const r=()=>(seed=seed*16807%2147483647)/2147483647
  for(let j=0;j<92;j++) {
    const a=j*2.39996+r()*.31
    const radius=(.1+.9*Math.sqrt(1-j/92))*(.65+.35*r())
    const x=256+176*radius*Math.cos(a), y=256+173*radius*Math.sin(a)
    const color=(.49+.51*r())*(1-.36*radius)
    c.lineCap='round'
    c.lineWidth=2.5
    c.strokeStyle='#56482b'
    c.beginPath()
    c.moveTo(256,256)
    c.quadraticCurveTo(x,y*.54+122,x,y)
    c.stroke()
    // Each leaf is oriented along an arcing twig, with gaps at its tip.
    for(let twig=0;twig<14;twig++){
      const b=a+(r()-.5)*4.8
      const dx=Math.cos(b),dy=Math.sin(b),length=21+52*r()
      const u=x+r()*27-13.5,v=y+r()*27-13.5
      c.lineWidth=.96
      c.beginPath()
      c.moveTo(u,v)
      c.lineTo(u+dx*length,v+dy*length)
      c.stroke()
      const light=color*(.69+.44*r())
      for(let i=0;i<11;i++) {
        const t=.124+i*.091
        const s=(i%2===0?1:-1)
        const tx=u+dx*length*t-dy*s*4
        const ty=v+dy*length*t+dx*s*4
        const size=5+r()*6
        const value=Math.floor(35+Math.min(219,light*(.79+.64*r()+.49*t)*166))
        c.fillStyle='rgb('+value+','+value+','+Math.floor(value*.83)+')'
        c.beginPath()
        c.ellipse(tx,ty,size,size*(.25+.28*r()),b+s*(.38+.79*r()),0,Math.PI*2)
        c.fill()
      }
    }
  }
  return c.canvas
}

function texture(image, repeat = true) {
  const tex = new THREE.Texture(image)
  if (repeat) tex.wrapS = tex.wrapT = THREE.RepeatWrapping
  tex.anisotropy = 4
  tex.needsUpdate = true
  return tex
}

export async function surfaces(urlFor, data) {
  const images = {}
  await Promise.all(Object.entries(source).map(async ([key, name]) => {
    const img = new Image()
    img.src = urlFor(name)
    await img.decode()
    images[key] = img
  }))
  const result = {}
  for (const k of ['sky', 'grass', 'concrete', 'wood', 'paving', 'road']) {
    result[k] = {value: texture(images[k])}
  }
  result.sky.value.wrapT = THREE.ClampToEdgeWrapping
  result.sprayMap = { value: texture(branch(images.leafColor, images.leafAlpha), false) }
  result.crownMap={value:texture(crown(),false)}
  result.contact = { value: texture(ambient(data), false) }
  return result
}

function ambient(data) {
  // Real building footprints and tree locations contribute two scales of
  // contact shadow. Occlusion uses the horizontal metre grid, north up.
  const map = sheet(2048, 4096)
  const layer = sheet(2048, 4096)
  layer.setTransform(1.6, 0, 0, -1.6, 800 * 1.6, 4096 - 540 * 1.6)
  layer.fillStyle = '#000'
  for (const [, base, , outline, holes] of data.solids) {
    if (base > 1) continue
    layer.beginPath()
    for (const points of [outline, ...holes]) {
      points.forEach(([x, y], i) => i ? layer.lineTo(x, y) : layer.moveTo(x, y))
      layer.closePath()
    }
    layer.fill('evenodd')
  }
  layer.fillStyle = 'rgba(0,0,0,.52)'
  for (const [x, y, , , d] of data.trees) {
    layer.beginPath()
    layer.arc(x, y, d * .48, 0, Math.PI * 2)
    layer.fill()
  }
  map.fillStyle = '#fff'
  map.fillRect(0, 0, 2048, 4096)
  for (const [blur, opacity] of [[13, .61], [3, .55]]) {
    map.filter = 'blur(' + blur + 'px)'
    map.globalAlpha = opacity
    map.drawImage(layer.canvas, 0, 0)
  }
  return map.canvas
}

export function signTextures(data) {
  // One transparent atlas for the whole scene keeps draw calls low.
  const c = sheet(4096, 2048)
  const points = [], uv = [], colors = []
  let left = 4, top = 4, line = 0
  const cache = new Map()
  function draw(text, w, h, bg) {
    const key = [text, w, h, bg].join('|')
    if (cache.has(key)) return cache.get(key)
    const width = Math.min(948, Math.max(75, Math.round(w * 67)))
    const height = Math.min(380, Math.max(48, Math.round(h * 67)))
    if (left + width + 4 > c.canvas.width) {
      left = 4
      top += line + 6
      line = 0
    }
    if (top + height > c.canvas.height) throw new Error('Campus sign atlas is full')
    line = Math.max(height, line)
    const mapping = [left / 4096, 1 - (top + height) / 2048, (left + width) / 4096, 1 - top / 2048]
    c.save()
    c.translate(left, top)
    c.fillStyle = '#ffffff'
    c.textAlign = 'center'
    c.textBaseline = 'middle'
    if (text === '@clock') {
      const d=width/2
      c.translate(d,d)
      c.beginPath()
      c.arc(0,0,d*.988,0,Math.PI*2)
      c.fill()
      c.strokeStyle='#111921'
      c.fillStyle='#111921'
      // The two faces visible in the campus close-up have twelve spokes
      // and a simple ring. Raised hands and rims are part of the 3D mesh.
      for(const r of [.978,.61]){
        c.lineWidth=d*.031
        c.beginPath()
        c.arc(0,0,d*r,0,Math.PI*2)
        c.stroke()
      }
      for(let j=0;j<12;j++){
        c.beginPath()
        c.lineWidth=d*.034
        c.moveTo(0,-d*.61)
        c.lineTo(0,-d*.982)
        c.stroke()
        if(j%2){
          c.lineWidth=d*.013
          c.beginPath()
          c.moveTo(0,-d*.142)
          c.lineTo(0,-d*.619)
          c.stroke()
        }
        c.rotate(Math.PI/6)
      }
      c.beginPath()
      c.arc(0,0,d*.146,0,Math.PI*2)
      c.fill()
    } else if (/^T[1-8] +[\u4e00-\u9fff]/.test(text) && w>8) {
      const [code,zh,...en]=text.trim().split(/\s+/)
      // Individual characters are fitted to the bilingual nameplate.
      // A lower dark face and a thin top edge read as cast metal at eye height.
      const words=en.join(' ')
      const bronze=text.includes('厚德楼')
      const inscription=(s,start,span,h)=>{
        c.textAlign='left'
        c.font='bold '+Math.round(h*height)+'px "Times New Roman", "SimSun",serif'
        const scale=width*span/c.measureText(s).width
        c.save()
        c.translate(width*start,height*.563)
        c.scale(scale,1)
        c.shadowColor='rgba(18,20,22,.67)'
        c.shadowBlur=height*.043
        c.shadowOffsetX=height*.069
        c.shadowOffsetY=height*.066
        c.fillStyle=bronze?'#503f33':'#6e7173'
        c.fillText(s,height*.029,height*.043)
        c.shadowColor='transparent'
        c.fillStyle='#ffffff'
        c.fillText(s,0,0)
        c.restore()
      }
      inscription(code,.013,.05,.965)
      inscription(zh,.146,.131,.822)
      inscription(words,.297,.684,.673)
    } else if(text==='艺峯'){
      c.font='bold '+Math.round(height*.47)+'px KaiTi,STKaiti,FangSong,serif'
      c.shadowColor='rgba(8,12,18,.63)'
      c.shadowBlur=width*.041
      c.shadowOffsetX=width*.036
      c.shadowOffsetY=width*.022
      for(let i=0;i<2;i++)c.fillText(text[i],width*.5,height*(.262+.476*i),width*.97)
    } else if(text==='GALLERY'){
      c.translate(width*.5,height*.5)
      c.rotate(Math.PI*.5)
      c.font='900 '+Math.round(width*1.29)+'px Impact,"Arial Black",sans-serif'
      c.shadowColor='rgba(14,21,31,.72)'
      c.shadowBlur=width*.08
      c.shadowOffsetX=width*.06
      c.fillText(text,0,width*.04,height*.976)
    } else if(/^[1-6]$/.test(text)) {
      // Two vertical gaps in the large stencilled house numerals.
      c.font='900 '+Math.round(height*1.21)+'px "Arial Black",Arial,sans-serif'
      c.fillText(text,width*.5,height*.545,width*.88)
      for(const dx of [.39,.59])c.clearRect(dx*width,0,width*.034,height)
    } else {
      const vertical = h > w * 1.6 && text.length > 1
      const lines = vertical ? [...text] : [text]
      if (['LEARNING','RESOURCE','CENTRE'].includes(text)) {
        c.shadowColor = '#132734'
        c.shadowBlur = height * .11
        c.shadowOffsetX = height * .063
        c.shadowOffsetY = height * .04
      }
      const row = height / lines.length
      const seal=text==='北师香港浸会大学'
      const letters=seal||text.startsWith('BEIJING NORMAL')
      if(letters){
        c.shadowColor='rgba(0,26,66,.83)'
        c.shadowOffsetX=-row*.065
        c.shadowOffsetY=row*.088
        c.shadowBlur=row*.033
      }
      c.font = (seal?'bold ':'650 ') + Math.round(row*(seal?.826:.975))+
               (seal?'px "KaiTi","STKaiti","FangSong",serif':'px "Segoe UI","Microsoft YaHei",sans-serif')
      for (let i = 0; i < lines.length; i++) {
        c.fillText(lines[i], width * .5, row * (i + .54), width * .99)
      }
    }
    c.restore()
    left += width + 5
    cache.set(key, mapping)
    return mapping
  }
  for (const [, x, y, z, a, w, h, text, color, bg, tilt = 0] of data.labels) {
    const [u0,v0,u1,v1] = draw(text, w, h, bg)
    const c3 = new THREE.Color('#' + color).convertLinearToSRGB()
    for (const i of [0, 1, 2, 2, 3, 0]) {
      const right = i === 1 || i === 2
      const up = i >= 2
      const dx = w * (right ? .5 : -.5), dy = h * (up ? .5 : -.5)
      const r = Math.cos(tilt) * dx - Math.sin(tilt) * dy
      points.push(x + r * Math.cos(a), z + Math.sin(tilt) * dx + Math.cos(tilt) * dy, -y - r * Math.sin(a))
      uv.push(right ? u1 : u0, up ? v1 : v0)
      colors.push(c3.r, c3.g, c3.b)
    }
  }
  const geom = new THREE.BufferGeometry()
  geom.setAttribute('position', new THREE.Float32BufferAttribute(points, 3))
  geom.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2))
  geom.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3))
  const map = texture(c.canvas, false)
  // Draw signage in the same display space as the architectural shader.
  // This preserves colors when an intermediate AO or mirror target is used.
  const mat = new THREE.ShaderMaterial({
    uniforms:{lettering:{value:map}},vertexColors:true,transparent:true,depthWrite:false,
    polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-1,
    vertexShader:`varying vec3 tint;
      varying vec2 coord;
      void main(){
        tint=color;
        coord=uv;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`uniform sampler2D lettering;
      varying vec3 tint;
      varying vec2 coord;
      void main(){
        vec4 texel=texture2D(lettering,coord);
        if(texel.a<.07)discard;
        gl_FragColor=vec4(tint*texel.rgb,min(1.,texel.a*1.21));
      }`
  })
  const mesh = new THREE.Mesh(geom, mat)
  mesh.name = 'Building lettering'
  return mesh
}
