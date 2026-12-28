import {toLocal,toScene} from './navigation.js'
import {clamp,inside} from './ground.js'
import {icon} from './icons.js'

const mapCenter=[-74,679]
const short=site=>({P2_CIRCULAR_COMMONS:'Hub',T29_SSAC_PODIUM:'T29',T4_SSAC:'SSAC'}[site.id]||site.id)
const longCode=site=>site.id.length>9 ? short(site) : site.id
export {short,longCode}

export class Locator {
  constructor(el,data,action){
    this.el=el
    this.data=data
    this.action=action
    this.large=false
    this.view=null
    this.pointer=null
    this.scale=1
    this.plans=true
    this.language='en'
    this.sites=Object.values(data.sites)
    el.addEventListener('click',e=>{
      if(!this.large){action('expand');return}
      const rect=el.getBoundingClientRect()
      const x=this.cx+(e.clientX-rect.x-rect.width/2)/this.scale
      const y=this.cy-(e.clientY-rect.y-rect.height/2)/this.scale
      const candidates=this.sites.filter(s=>this.plans||s.status!=='design')
      const found=candidates.filter(s=>s.outline.some(r=>inside(x,y,r))).sort((a,b)=>a.area-b.area)[0] ||
        candidates.filter(s=>Math.hypot(x-s.xyz[0],y-s.xyz[1])*this.scale<11)
          .sort((a,b)=>Math.hypot(x-a.xyz[0],y-a.xyz[1])-Math.hypot(x-b.xyz[0],y-b.xyz[1]))[0]
      if(found)action('select',found.id)
      else action('go',[clamp(x,-730,535),clamp(y,-375,1790)])
    })
    el.addEventListener('keydown',e=>{
      if(e.key==='Enter'||e.key===' '){e.preventDefault();action('expand')}
    })
    new ResizeObserver(()=>{if(this.view)this.render()}).observe(el)
  }
  setExpanded(active){
    this.large=active
    document.querySelector('#locator').classList.toggle('large',active)
    document.querySelector('#growMap').innerHTML=icon(active?'shrink':'expand')
    this.render()
  }
  update(nav,state){
    this.view=nav.view
    this.bearing=nav.heading
    this.walk=nav.walk
    Object.assign(this,state)
    this.render()
  }
  render(){
    if(!this.view)return
    const [x,y,z,u,v]=this.view
    const w=this.el.clientWidth,h=this.el.clientHeight
    if(!w||!h)return
    const dpi=Math.min(devicePixelRatio,2)
    if(this.el.width!==Math.round(w*dpi)||this.el.height!==Math.round(h*dpi)){
      this.el.width=Math.round(w*dpi)
      this.el.height=Math.round(h*dpi)
    }
    const c=this.el.getContext('2d')
    c.setTransform(dpi,0,0,dpi,0,0)
    const whole=this.large||z>830
    const near=this.walk||z<78
    this.scale=whole?Math.min(w/1120,h/2190):Math.min(w,h)/(near?302:Math.max(448,Math.min(1338,z*3.55)))
    const sc=this.scale
    this.cx=whole ? mapCenter[0] : this.walk ? x : .36*x+.64*u
    this.cy=whole ? mapCenter[1] : this.walk ? y : .36*y+.64*v
    const loc=(a,b)=>[(a-this.cx)*sc+w*.5,(this.cy-b)*sc+h*.5]
    c.fillStyle='#e0eadc'
    c.fillRect(0,0,w,h)
    const path=points=>points.forEach(([a,b],i)=>i?c.lineTo(...loc(a,b)):c.moveTo(...loc(a,b)))
    const area=(points,fill,holes=[])=>{
      c.beginPath()
      path(points)
      holes.forEach(path)
      c.fillStyle=fill
      c.fill('evenodd')
    }
    const line=(lines,width,color)=>{
      c.beginPath()
      for(const p of lines)path(p)
      c.lineWidth=width
      c.strokeStyle=color
      c.stroke()
    }
    c.lineJoin=c.lineCap='round'
    for(const p of this.data.access.courts)area(p,'#90bca1')
    for(const [p,holes] of this.data.water)area(p,'#73b7cd',holes)
    line(this.data.paths,Math.max(1.6,sc*9),'#c2cdc5')
    line(this.data.paths,Math.max(1.2,sc*7),'#ffffff')
    line(this.data.access.walks,Math.max(.65,sc*2.8),'#f9fcf6')
    line(this.data.access.links,Math.max(1,sc*3.9),'#c78c68')
    for(const s of this.sites){
      if(s.status==='design'&&!this.plans)continue
      for(const p of s.outline)area(p,s.id===this.selection?'#155387':s.status!=='mapped'?'#c0bbac':'#95a5a9')
    }
    if(whole&&this.large){
      c.font='600 12px "Segoe UI",sans-serif'
      c.textBaseline='middle'
      for(const [a,b,en,zh] of [
        [-153,1544,'North campus','北区'],[-171,935,'Phase II','二期'],
        [-5,706,'Sports Park','体育公园'],[-316,238,'Bo Ya Town','博雅小镇'],
        [-260,-56,'Phase I','一期'],[275,-224,'Lake','湖畔']
      ]){
        const [X,Y]=loc(a,b)
        c.fillStyle='#254657'
        c.fillText(this.language==='zh'?zh:en,X,Y)
      }
      c.fillStyle='#355361'
      c.font='12px "Segoe UI",sans-serif'
      c.fillText(this.language==='zh'?'点选地点或建筑':'Choose a building or point',14,h-18)
    }
    const [X,Y]=loc(x,y)
    const [U,V]=loc(u,v)
    const clamped=[clamp(X,10,w-10),clamp(Y,10,h-10)]
    if(!this.walk&&Math.hypot(X-U,Y-V)>15) {
      c.strokeStyle='#23597c91'
      c.lineWidth=1.35
      c.setLineDash([3,3])
      c.beginPath();c.moveTo(...clamped);c.lineTo(U,V);c.stroke();c.setLineDash([])
      c.beginPath();c.arc(U,V,3,0,Math.PI*2);c.fillStyle='#225984';c.fill()
    }
    for(const event of this.visits||[]){
      c.beginPath()
      c.arc(...loc(...event.point),3.5,0,Math.PI*2)
      c.fillStyle='#e0a82f';c.strokeStyle='#63471c';c.lineWidth=1
      c.fill();c.stroke()
    }
    c.save()
    c.translate(...clamped)
    c.rotate(-this.bearing)
    c.beginPath();c.moveTo(0,0);c.arc(0,0,29,-2.09,-1.05);c.closePath();c.fillStyle='#15538729';c.fill()
    c.beginPath();c.moveTo(0,-10);c.lineTo(6.7,7);c.lineTo(0,4.2);c.lineTo(-6.7,7);c.closePath()
    c.lineWidth=2;c.strokeStyle='#fff';c.fillStyle='#14568d';c.stroke();c.fill()
    c.restore()
    if(!whole&&w>120){
      const metres=sc>.38?50:sc>.155?100:200
      c.font='600 10px "Segoe UI",sans-serif'
      c.fillStyle='#234353';c.textBaseline='bottom'
      c.fillText(metres+' m',9,h-10)
      c.fillRect(9,h-8,sc*metres,1.8)
    }
  }
}

export class Markers {
  constructor(el,action){
    this.el=el
    this.items=[]
    this.action=action
  }
  refresh(data,state){
    this.el.replaceChildren()
    this.items=[]
    const add=(kind,id,text,p,cls,title)=>{
      const el=document.createElement('button')
      el.type='button'
      el.className='marker '+cls
      el.title=title
      el.setAttribute('aria-label',title)
      if(kind==='site')el.textContent=text
      else el.innerHTML=icon('pin',17)
      el.addEventListener('click',()=>this.action(kind,id))
      this.items.push({p:toScene(p),el,cls})
      this.el.appendChild(el)
    }
    if(state.place)add('place',state.place.id,'',state.place.point,'visit active',state.place.name)
    if(state.drawPins)for(const v of state.visits){
      const desc=v.site+' · '+v.start.replace('T',' ').slice(0,16)
      add('visit',v.id,'',v.point,'visit'+(state.active===v.id?' active':''),desc)
    }
    if(state.point)add('draft','', '',state.point,'visit active',state.lang==='zh'?'当前标记':'Current pin')
    const sites=Object.values(data.sites).sort((a,b)=>Number(b.id===state.selected)-Number(a.id===state.selected))
    for(const s of sites){
      const selected=state.selected===s.id
      if(!selected&&!state.drawLabels || s.status==='design'&&!state.plans)continue
      const name=state.lang==='zh'?s.name:s.en
      const label=selected && s.id.length<5 ? s.id+'  '+name : short(s)
      const pos=s.xyz.slice()
      pos[2]+=2.42
      add('site',s.id,label,pos,selected?'selected':'',name)
    }
  }
  update(camera,walking){
    const w=this.el.clientWidth,h=this.el.clientHeight
    const used=[]
    for(const {el,p,cls} of this.items){
      const pos=p.clone().project(camera)
      const x=Math.round((1+pos.x)*.5*w)
      const y=Math.round((1-pos.y)*.5*h)
      const d=p.distanceTo(camera.position)
      let show=pos.z>=-1&&pos.z<=1&&x>10&&x<w-10&&y>22&&y<h-18
      if(cls==='')show=show&&d<(walking?126:Math.max(337,camera.position.y*1.81))
      if(show&&!cls.includes('active')){
        if(!cls.includes('selected')&&used.some(([a,b])=>Math.abs(x-a)<54&&Math.abs(y-b)<33))show=false
        if(show)used.push([x,y])
      }
      if(show)el.style.transform='translate('+x+'px,'+y+'px) translate(-50%,calc(-100% - 3px))'
      el.hidden=!show
    }
  }
}
