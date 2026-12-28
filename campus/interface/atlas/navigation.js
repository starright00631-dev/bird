import * as THREE from 'three'
import {clamp,ground} from './ground.js'

import {reframe,tangent} from './lens.js'

const rad=Math.PI/180
const round=v=>Math.round(v*10000)/10000
export const toScene=([x,y,z])=>new THREE.Vector3(x,z,-y)
export const toLocal=v=>[v.x,-v.z,v.y].map(round)
const activeInput=()=>['INPUT','TEXTAREA','SELECT','BUTTON'].includes(document.activeElement?.tagName)
const reduced=matchMedia('(prefers-reduced-motion: reduce)')

export class Navigation {
  constructor(engine, canvas, data, hooks){
    this.engine=engine
    this.camera=engine.camera
    this.canvas=canvas
    this.hooks=hooks
    this.data=data
    this.ground=ground(data)
    this.focus=new THREE.Vector3()
    this.frame=0
    this.last=0
    this.motion=0
    this.down=new Map()
    this.keys=new Set()
    this.joy=[0,0]
    this.walk=false
    this.lens=false
    this.wide=46
    this.flight=null
    this.pointer=null
    this.full=null
    this.heading=0
    this.pitch=0
    this.distance=100
    this.events()
  }
  events(){
    const c=this.canvas
    c.addEventListener('contextmenu',e=>e.preventDefault())
    c.addEventListener('pointerdown',e=>{
      if(e.button>2)return
      c.focus({preventScroll:true})
      c.setPointerCapture(e.pointerId)
      this.flight=null
      this.down.set(e.pointerId,[e.clientX,e.clientY])
      this.pointer=this.down.size===1&&e.button===0 ? [e.clientX,e.clientY] : null
      c.classList.add('dragging')
    })
    c.addEventListener('pointermove',e=>{
      const p=this.down.get(e.pointerId)
      if(!p)return
      const x=e.clientX,y=e.clientY,dx=x-p[0],dy=y-p[1]
      if(this.pointer&&Math.hypot(x-this.pointer[0],y-this.pointer[1])>4)this.pointer=null
      if(!this.pointer || this.down.size>1){
        if(this.down.size>1){
          const other=[...this.down.entries()].find(([k])=>k!==e.pointerId)?.[1]
          if(!other)return
          const f=Math.hypot(p[0]-other[0],p[1]-other[1])/Math.max(8,Math.hypot(x-other[0],y-other[1]))
          if(this.lens){
            const middle=(u,v)=>this.screen((u+other[0])/2,(v+other[1])/2)
            this.optical(clamp(f,.35,3),middle(...p),middle(x,y))
          }else if(this.walk)this.move(0,clamp(1-f,-.21,.21)*5)
          else{this.zoom(f);this.pan(dx*.5,dy*.5)}
        }else if(this.lens)this.optical(1,this.screen(...p),this.screen(x,y))
        else if((e.buttons&6)||e.shiftKey){this.pan(dx,dy)}
        else this.rotate(dx,dy)
      }
      this.down.set(e.pointerId,[x,y])
    })
    const end=e=>{
      this.down.delete(e.pointerId)
      if(!this.down.size){
        c.classList.remove('dragging')
        if(this.pointer&&e.type==='pointerup'&&Math.hypot(e.clientX-this.pointer[0],e.clientY-this.pointer[1])<6){
          this.hooks.pick(e.clientX,e.clientY)
        }
        this.pointer=null
        this.request()
      }
    }
    c.addEventListener('pointerup',end)
    c.addEventListener('pointercancel',end)
    c.addEventListener('lostpointercapture',e=>{if(this.down.has(e.pointerId))end(e)})
    c.addEventListener('wheel',e=>{
      e.preventDefault()
      const delta=clamp(e.deltaY*(e.deltaMode===1?21:1),-273,273)
      if(this.lens)this.optical(Math.exp(delta*.00173),this.screen(e.clientX,e.clientY))
      else if(this.walk)this.move(0,-delta*.012)
      else this.zoom(Math.exp(delta*.00159))
    },{passive:false})
    window.addEventListener('keydown',e=>{
      if(activeInput()||e.metaKey||e.ctrlKey||e.altKey||this.hooks.blocked())return
      if(['KeyA','KeyD','KeyW','KeyS','ArrowLeft','ArrowUp','ArrowDown','ArrowRight','ShiftLeft','ShiftRight'].includes(e.code)){
        e.preventDefault()
        this.keys.add(e.code)
        this.flight=null
        this.request()
      }
      if(e.key==='+'||e.key==='=')this.zoom(.78)
      if(e.key==='-')this.zoom(1.28)
    })
    window.addEventListener('keyup',e=>{this.keys.delete(e.code)})
    window.addEventListener('blur',()=>{this.keys.clear();this.down.clear();this.joy=[0,0]})
    document.addEventListener('visibilitychange',()=>{if(document.hidden)this.keys.clear()})
  }
  joystick(el){
    const knob=el.firstElementChild
    const move=e=>{
      if(!el.hasPointerCapture(e.pointerId))return
      const bounds=el.getBoundingClientRect()
      const dx=e.clientX-bounds.left-bounds.width/2, dy=e.clientY-bounds.top-bounds.height/2
      const s=Math.max(24,Math.hypot(dx,dy))
      this.joy=[dx/s,-dy/s]
      knob.style.transform='translate('+dx/s*24+'px,'+dy/s*24+'px)'
      this.request()
    }
    el.addEventListener('pointerdown',e=>{el.setPointerCapture(e.pointerId);move(e)})
    el.addEventListener('pointermove',move)
    el.addEventListener('lostpointercapture',()=>{this.joy=[0,0];knob.style.transform='';this.request()})
  }
  request(fast=false){
    if(fast)this.motion=performance.now()+108
    if(!this.frame)this.frame=requestAnimationFrame(t=>this.draw(t))
  }
  draw(time){
    this.frame=0
    const dt=Math.min(.087,Math.max(0,(time-this.last)/1000))
    this.last=time
    if(this.flight){
      const f=this.flight
      const t=clamp((time-f.start)/f.duration,0,1)
      const ease=t*t*(3-2*t)
      this.camera.position.lerpVectors(f.from,f.to,ease)
      this.camera.position.y+=f.peak*4*ease*(1-ease)
      this.focus.lerpVectors(f.at,f.aim,ease)
      this.camera.fov=THREE.MathUtils.lerp(f.old,f.fov,ease)
      this.sync()
      if(t>=1)this.flight=null
    }
    const keys=this.keys
    const pressed=(...codes)=>codes.some(k=>keys.has(k))?1:0
    const x=pressed('KeyD','ArrowRight')-pressed('KeyA','ArrowLeft')+this.joy[0]
    const y=pressed('KeyW','ArrowUp')-pressed('KeyS','ArrowDown')+this.joy[1]
    const moving=(x!==0||y!==0)&&!this.hooks.blocked()&&!this.flight
    if(moving){
      const speed=(pressed('ShiftLeft','ShiftRight')?2.6:1)*dt/Math.max(1,Math.hypot(x,y))
      if(this.lens){
        const rate=speed*2.31*tangent(this.camera.fov)
        this.heading-=x*rate/Math.max(.31,Math.cos(this.pitch))
        this.pitch=clamp(this.pitch-y*rate,-1.561,1.561)
        this.align()
      }else if(this.walk)this.move(x*speed*3.26,y*speed*3.26)
      else this.slide(x*speed*this.distance*.61,y*speed*this.distance*.61)
    }
    this.camera.lookAt(this.focus)
    const fast=!!this.flight||moving||this.motion>time
    this.engine.render(this.focus,fast)
    this.hooks.frame(this)
    if(this.flight||moving)this.request()
    else if(fast){
      clearTimeout(this.full)
      this.full=setTimeout(()=>this.request(),131)
    }
  }
  get view(){
    return [...toLocal(this.camera.position),...toLocal(this.focus),round(this.camera.fov)]
  }
  sync(){
    const v=this.camera.position.clone().sub(this.focus)
    this.distance=Math.max(.01,v.length())
    this.heading=Math.atan2(v.x,v.z)
    this.pitch=Math.asin(clamp(v.y/this.distance,-1,1))
  }
  align(){
    const d=this.distance, r=d*Math.cos(this.pitch)
    const offset=new THREE.Vector3(Math.sin(this.heading)*r,d*Math.sin(this.pitch),Math.cos(this.heading)*r)
    if(this.walk||this.lens)this.focus.copy(this.camera.position).sub(offset)
    else{
      this.camera.position.copy(this.focus).add(offset)
      const min=Math.max(1.28,this.ground.height(this.camera.position.x,-this.camera.position.z)+1.2)
      if(this.camera.position.y<min){
        this.camera.position.y=min
        this.sync()
      }
    }
    this.request(true)
  }
  rotate(dx,dy){
    this.flight=null
    const s=clamp(3.1/Math.max(360,this.canvas.clientWidth),.0019,.0073)
    this.heading-=dx*s
    this.pitch=clamp(this.pitch+(this.walk?dy:-dy)*s,this.walk?-1.38:-.64,1.553)
    this.align()
  }
  pan(dx,dy){
    if(this.walk){this.move(-dx*.036,dy*.036);return}
    const ratio=2*this.distance*Math.tan(this.camera.fov*rad*.5)/this.canvas.clientHeight
    this.slide(-dx*ratio,dy*ratio)
  }
  slide(dx,dy){
    this.flight=null
    this.focus.x=clamp(this.focus.x+dx*Math.cos(this.heading)-dy*Math.sin(this.heading),-820,625)
    this.focus.z=clamp(this.focus.z-dx*Math.sin(this.heading)-dy*Math.cos(this.heading),-1900,486)
    this.align()
  }
  rotateNorth(){
    this.heading=0
    this.flight=null
    this.align()
  }
  // Use half the viewport height as the unit on both axes. This also
  // handles portrait phones and photo comparison's inset canvas.
  screen(x,y){
    const box=this.canvas.getBoundingClientRect()
    return [2*(x-box.x-box.width/2)/box.height,1-2*(y-box.y)/box.height]
  }
  setLens(on,wide=this.camera.fov){
    if(this.lens===on)return
    this.flight=null
    this.keys.clear()
    this.joy=[0,0]
    if(on)this.wide=wide
    else this.camera.fov=this.wide
    this.lens=on
    this.hooks.mode(this.walk,this.lens)
    this.request()
  }
  optical(factor,from,to){
    const p=reframe({heading:this.heading,pitch:this.pitch,fov:this.camera.fov},factor,from,to)
    this.camera.fov=p.fov
    this.heading=p.heading
    this.pitch=p.pitch
    this.align()
  }
  zoom(factor){
    if(this.lens){this.optical(factor);return}
    this.flight=null
    if(this.walk){
      this.camera.fov=clamp(this.camera.fov*factor,32,83)
      this.request(true)
      return
    }
    this.distance=clamp(this.distance*factor,1.36,3300)
    this.align()
  }
  move(dx,dy){
    this.flight=null
    const v=this.camera.position
    const steps=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.21))
    const X=(dx*Math.cos(this.heading)-dy*Math.sin(this.heading))/steps
    const Y=(-dx*Math.sin(this.heading)-dy*Math.cos(this.heading))/steps
    let changed=false
    for(let i=0;i<steps;i++){
      for(const [u,t] of [[X,Y],[X,0],[0,Y]]){
        if(!u&&!t)continue
        const z=this.ground.at(v.x+u,-v.z-t,v.y-1.65,this.engine.plans)
        if(z===null)continue
        v.x+=u;v.z+=t;v.y=z+1.65
        changed=true
        break
      }
    }
    if(!changed&&Math.abs(dx)+Math.abs(dy)>.001)this.hooks.edge()
    this.align()
  }
  jump(view,{walk=false,animate=true,exact=false,lens=false,wide}={}){
    const p=toScene(view),focus=toScene(view.slice(3))
    this.keys.clear()
    this.joy=[0,0]
    if(walk&&!exact){
      const q=this.ground.nearest(p.x,-p.z,this.engine.plans,p.y-1.65)
      if(!q)return false
      p.copy(toScene(q))
    }
    const fov=exact||walk ? view[6] : Math.min(78,view[6]*Math.max(1,Math.min(1.52,1/this.camera.aspect)))
    const before=this.camera.position.distanceTo(p)
    if(animate&&!reduced.matches&&before>4&&!walk&&!this.engine.stats.software){
      this.flight={start:performance.now(),from:this.camera.position.clone(),to:p,at:this.focus.clone(),aim:focus,
                   peak:Math.min(148,before*.32),duration:clamp(before*2.77,438,935),old:this.camera.fov,fov}
    } else {
      this.flight=null
      this.camera.position.copy(p)
      this.focus.copy(focus)
      this.camera.fov=fov
      this.sync()
    }
    this.walk=walk
    this.lens=lens
    this.wide=wide??fov
    this.hooks.mode(walk,lens)
    this.request()
    return true
  }
  setWalk(active,site){
    if(active===this.walk)return
    const p=toLocal(this.camera.position), f=toLocal(this.focus)
    if(!active){
      const d=clamp(this.distance*.68,10,50)
      const at=[p[0]-Math.sin(this.heading)*d,p[1]+Math.cos(this.heading)*d,3]
      this.jump([p[0]+Math.sin(this.heading)*12,p[1]-Math.cos(this.heading)*12,p[2]+21,...at,49])
    }else if(site){
      this.jump(this.data.sites[site].walk,{walk:true})
    }else{
      const distance=clamp(this.distance*.52,10,47)
      const x=f[0]+Math.sin(this.heading)*distance, y=f[1]-Math.cos(this.heading)*distance
      const near=this.ground.nearest(...(p[2]<10?p.slice(0,2):[x,y]),this.engine.plans)
      if(near)this.jump([...near,near[0]-Math.sin(this.heading)*32,near[1]+Math.cos(this.heading)*32,near[2]+2.5,61],{walk:true})
      else this.jump(this.data.sites.LRC.walk,{walk:true})
    }
  }
}
