import {$,external} from './text.js'
import {clamp} from './ground.js'

// Copy immediately after rendering. WebGL's default buffer is discarded at
// the next paint. This avoids retaining it on every frame just for exports.
// Neither a photo nor a private note is part of the WebGL scene.
export function saveView(canvas,engine,nav,t,toast) {
  try {
    engine.render(nav.focus)
    const output=document.createElement('canvas')
    output.width=canvas.width
    output.height=canvas.height
    const ctx=output.getContext('2d')
    ctx.drawImage(canvas,0,0)
    const size=Math.max(10,Math.round(Math.min(output.width/37,output.height/45)))
    const credit=t('BNBU · 3D reconstruction','北师香港浸会大学 · 三维重建')+'    © OpenStreetMap contributors'
    ctx.font=size+'px "Segoe UI", sans-serif'
    const width=Math.min(ctx.measureText(credit).width+size*2,output.width)
    const h=size*2.32
    ctx.fillStyle='#0c2739d6'
    ctx.fillRect(0,output.height-h,width,h)
    ctx.fillStyle='#fff'
    ctx.fillText(credit,size,output.height-size*.76,width-size*2)
    output.toBlob(blob=>{
      if(!blob){toast(t('Could not create a picture.','无法生成图片。'));return}
      const a=document.createElement('a')
      a.href=URL.createObjectURL(blob)
      a.download='BNBU-3D-'+new Date().toISOString().slice(0,19).replaceAll(':','-')+'.png'
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),60000)
    },'image/png')
  } catch {
    toast(t('This browser could not save the view.','浏览器无法保存该视图。'))
  }
}

export function photoComparison({photos,canvas,data,nav,engine,t,clear,toast}){
  const sheet=$('compareSheet'),space=$('compareSpace'),frame=$('matchView')
  const picture=$('matchPhoto'),wipe=$('wipe'),select=$('reference'),lens=$('matchFov')
  const file=$('photoFile'),choose=$('loadPhoto'),credit=$('matchCredit')
  let saved,selected,view
  let fraction=.5,ratio=4/3,pending=0,local
  const setFraction=x=>{
    fraction=clamp(x,0,1)
    frame.style.setProperty('--split',100*fraction+'%')
    wipe.setAttribute('aria-valuenow',Math.round(fraction*100))
    $('leftCaption').hidden=fraction<.18
    $('rightCaption').hidden=fraction>.82
  }
  function measure(){
    if(sheet.hidden)return
    const w=Math.round(Math.min(space.clientHeight*ratio,space.clientWidth))
    const h=Math.round(w/ratio)
    if(w<1||h<1)return
    const left=Math.round((space.clientWidth-w)*.5)
    const top=Math.round((space.clientHeight-h)*.5)
    const {left:x,top:y}=space.getBoundingClientRect()
    Object.assign(frame.style,{width:w+'px',height:h+'px',left:left+'px',top:top+'px'})
    Object.assign(canvas.style,{width:w+'px',height:h+'px',left:Math.round(x)+left+'px',top:Math.round(y)+top+'px'})
    engine.resize()
  }
  new ResizeObserver(measure).observe(space)
  const error=msg=>{
    $('matchError').textContent=msg
    $('matchError').hidden=!msg
  }
  const fov=()=>{
    $('lensValue').textContent=Number(lens.value).toFixed(1)+'°'
  }
  const reset=()=>{
    nav.jump(view,{animate:false,exact:true})
    lens.value=view[6]
    fov()
    setFraction(.5)
  }
  function show(key){
    const photo=key==='local'?local:photos[key]
    if(!photo)return
    selected=key
    select.value=key
    picture.src=photo.src
    picture.alt=key==='local'?t('Your local photo','本地照片'):t(photo.en,photo.zh)
    if(key==='local'){
      credit.textContent=t('Your photo stays on this device.','照片只在此设备显示。')
    }else{
      credit.innerHTML=external(data.sources[photo.source][1],'© '+photo.author+' · '+photo.date)+
       '  '+external(photo.terms,photo.license)
    }
    $('matchTip').textContent=t('Approximate match · Drag the line to compare, or drag the scene to orbit.',
                                   '视角为估算值。拖动竖线对比，拖动画面旋转。')
    if(engine.mood!==(photo.mood??saved.mood)) engine.mood=photo.mood??saved.mood
    view=photo.view
    ratio=photo.ratio||4/3
    measure()
    reset()
    error('')
  }
  function open(station){
    if(!sheet.hidden||!clear())return
    saved={view:nav.view,walk:nav.walk,mood:engine.mood,lens:nav.lens,wide:nav.wide}
    $('app').classList.add('comparing')
    $('hud').inert=true
    $('markers').inert=true
    sheet.hidden=false
    select.replaceChildren()
    for(const [id,photo] of Object.entries(photos)){
      select.add(new Option(t(photo.en,photo.zh),id))
    }
    show(({gate:'gate',t4:'island',walkway:'island',gallery:'gallery',hall:'gallery',bridge:'dusk'})[station]||'waterfront')
    wipe.focus({preventScroll:true})
  }
  function close(){
    if(sheet.hidden)return
    pending++
    sheet.hidden=true
    $('app').classList.remove('comparing')
    $('hud').inert=false
    $('markers').inert=false
    picture.removeAttribute('src')
    if(local)URL.revokeObjectURL(local.src)
    file.value=''
    local=null
    Object.assign(canvas.style,{width:'',height:'',left:'',top:''})
    engine.resize()
    if(engine.mood!==saved.mood)engine.mood=saved.mood
    nav.jump(saved.view,{walk:saved.walk,animate:false,exact:true,lens:saved.lens,wide:saved.wide})
    $('compare').focus({preventScroll:true})
  }
  choose.onclick=()=>file.click()
  file.onchange=async()=>{
    const chosen=file.files[0]
    file.value=''
    if(!chosen)return
    const ticket=++pending
    if(!['image/png','image/jpeg','image/webp'].includes(chosen.type)||chosen.size>35*1024**2){
      error(t('Choose a JPEG, PNG or WebP up to 35 MB.','请选择不超过 35 MB 的 JPEG、PNG 或 WebP 文件。'))
      return
    }
    const src=URL.createObjectURL(chosen)
    try {
      const tmp=new Image()
      tmp.src=src
      await tmp.decode()
      if(sheet.hidden||pending!==ticket){URL.revokeObjectURL(src);return}
      if(local)URL.revokeObjectURL(local.src)
      else select.add(new Option(t('My photo','我的照片'),'local'))
      // Start at the original view. A student can stand in the same spot in
      // the model before loading a field photograph.
      local={src,ratio:tmp.naturalWidth/tmp.naturalHeight,view:saved.view}
      show('local')
    }catch{
      URL.revokeObjectURL(src)
      if(ticket===pending)error(t('That file could not be opened as a photo.','无法将此文件作为照片打开。'))
    }
  }
  lens.oninput=()=>{
    nav.camera.fov=Number(lens.value)
    fov()
    nav.request(true)
  }
  select.onchange=()=>{pending++;show(select.value)}
  $('exitCompare').onclick=close
  $('resetMatch').onclick=reset
  $('snapshot').onclick=()=>saveView(canvas,engine,nav,t,toast)
  const move=e=>{
    const rect=frame.getBoundingClientRect()
    setFraction((e.clientX-rect.left)/rect.width)
  }
  // Some touch browsers infer a page fling from fast slider motion and
  // cancel the next tap. The slider already consumes the drag via pointer events.
  wipe.addEventListener('touchmove',e=>{if(e.cancelable)e.preventDefault()},{passive:false})
  wipe.onpointerdown=e=>{
    wipe.setPointerCapture(e.pointerId)
    wipe.focus({preventScroll:true})
    move(e)
  }
  wipe.onpointermove=e=>{if(wipe.hasPointerCapture(e.pointerId))move(e)}
  wipe.onkeydown=e=>{
    if(!['ArrowRight','ArrowLeft','Home','End'].includes(e.key))return
    e.stopPropagation()
    e.preventDefault()
    setFraction(e.key==='Home'?0:e.key==='End'?1:fraction+(e.key==='ArrowRight'?.03:-.03))
  }
  return {open,close,get active(){return !sheet.hidden},get reference(){return selected}}
}
