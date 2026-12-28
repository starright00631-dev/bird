// Walking uses local metres. Every elevated route is drawn from the same
// endpoints as its visible deck, so a path across water has a floor.
export const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v))

export function inside(x,y,points){
  let hit=false
  for(let i=0,j=points.length-1;i<points.length;j=i++){
    const [a,b]=points[j], [c,d]=points[i]
    if((b>y)!==(d>y) && x<(c-a)*(y-b)/(d-b)+a)hit=!hit
  }
  return hit
}

function area(outline,holes=[]){
  const xs=outline.map(p=>p[0]),ys=outline.map(p=>p[1])
  const lo=Math.min(...xs),hi=Math.max(...xs),south=Math.min(...ys),north=Math.max(...ys)
  return (x,y)=>x>=lo&&x<=hi&&y>=south&&y<=north&&inside(x,y,outline)&&!holes.some(p=>inside(x,y,p))
}

function slope([p,q,b,t,width]){
  const dx=q[0]-p[0],dy=q[1]-p[1],l=dx*dx+dy*dy
  return (x,y)=>{
    const f=((x-p[0])*dx+(y-p[1])*dy)/l
    if(f<-.02||f>1.02)return -1
    const across=Math.abs((x-p[0])*dy-(y-p[1])*dx)
    if(across>width*.5*Math.sqrt(l))return -1
    return b+clamp(f,0,1)*(t-b)
  }
}

export function ground(data){
  const access=data.access
  const obstacles=data.solids.map(([id,b,t,p,holes])=>({id,b,t,contains:area(p,holes)}))
  const lakes=data.water.map(([p,holes])=>area(p,holes))
  const decks=access.decks.map(([p,z])=>({contains:area(p),z}))
  const balconies=access.high.map(([p,z,id])=>({contains:area(p),z,id}))
  const villas=access.villas.map(p=>area(p))
  const lawns=(access.lawns||[]).map(([p,h])=>area(p,h))
  const [east,north,intercept,lo,hi]=access.lawnPlane
  const wells=access.lightWells.map(p=>area(p))
  const stairs=access.stairs.map(slope)
  const builtStairs=stairs.filter((s,i)=>!access.designStairs?.includes(i))
  const slopes=access.ramps.map(slope)
  const trails=(access.trails||[]).map(([p,rise])=>({contains:area(p),rise}))
  const trunks=new Map()
  for(const [x,y,b,h] of data.trees){
    const key=Math.round(x)+','+Math.round(y)
    if(!trunks.has(key))trunks.set(key,[])
    trunks.get(key).push([x,y,b,h])
  }
  function height(x,y){
    const [west,south,step,grid]=data.ground
    const col=clamp((x-west)/step,0,grid[0].length-1.001)
    const row=clamp((y-south)/step,0,grid.length-1.001)
    const i=Math.floor(col),j=Math.floor(row),u=col-i,v=row-j
    const a=grid[j][i], b=grid[j][i+1], c=grid[j+1][i], d=grid[j+1][i+1]
    return u>=v ? a+(b-a)*u+(d-b)*v : a+(c-a)*v+(d-c)*u
  }
  function at(x,y,previous=null,plans=true){
    if(x < -790 || x > 975 || y < -422 || y > 1842)return null
    let z=Math.max(.085,height(x,y)), bridge=false
    for(const trail of trails)if(trail.contains(x,y))z=height(x,y)+trail.rise
    for(const d of decks)if(d.contains(x,y)){
      z=Math.max(d.z,z)
      bridge=true
    }
    for (const [cx,cy,rx,ry,rise] of access.berms||[]) {
      const r2=((x-cx)/rx)**2+((y-cy)/ry)**2
      if (r2<1)z=Math.max(z,.095+rise*(1-r2)**1.6)
    }
    for(const [cx,cy,a,width,depth,h] of access.shelves||[]){
      const dx=x-cx,dy=y-cy
      const u=dx*Math.cos(a)+dy*Math.sin(a), v=dy*Math.cos(a)-dx*Math.sin(a)
      if(Math.abs(u)>=width||Math.abs(v)>=depth)continue
      z=Math.max(z,.095+h*clamp(1.78-Math.abs(u)*1.78/width,0,1)*Math.max(0,1-Math.abs(v)/depth)**1.31)
    }
    if(lawns.some(a=>a(x,y)))z=Math.max(z,clamp(x*east+y*north+intercept,lo,hi))
    if(wells.some(a=>a(x,y)))return null
    for(const s of slopes) {
      const t=s(x,y)
      if(t>=0 && (previous===null||Math.abs(previous-t)<.83)){
        z=Math.max(z,t)
        bridge=true
      }
    }
    for(const d of balconies)if((plans||!d.id)&&d.contains(x,y)&&previous!==null&&Math.abs(previous-d.z)<.72){
      z=Math.max(z,d.z)
      bridge=true
    }
    // At a landing, the ramp and the deck overlap in plan. Follow the
    // treads through that overlap so descending works in either direction.
    let onStep=null
    for(const flight of (plans?stairs:builtStairs)){
      const h=flight(x,y)
      if(h<0||previous!==null&&Math.abs(previous-h)>.85)continue
      if(onStep===null||Math.abs(h-previous)<Math.abs(onStep-previous))onStep=h
    }
    if(onStep!==null){
      z=onStep
      bridge=true
    }
    if(!bridge&&lakes.some(a=>a(x,y)))return null
    if(villas.some(a=>a(x,y)))return null
    for(const {id,b,t,contains} of obstacles){
      if(!plans&&data.sites[id]?.status==='design')continue
      if(z+1.7<b || z>=t-.001 || !contains(x,y))continue
      if(previous!==null&&t<previous+.64){z=t+.12;continue}
      if(t>z+.35)return null
    }
    if(previous!==null&&Math.abs(z-previous)>.86)return null
    for(const [u,v,b,h] of trunks.get(Math.round(x)+','+Math.round(y))||[]){
      if(Math.hypot(x-u,y-v)<.28&&z<b+h*.54)return null
    }
    return z
  }
  function nearest(x,y,plans=true,preferredHeight=null){
    // A chosen upper terrace can share XY coordinates with the shops below.
    if(preferredHeight!==null){
      const floor=at(x,y,preferredHeight,plans)
      if(floor!==null)return [x,y,floor+1.65]
    }
    for(let d=0;d<105;d+=d<7?.64:1.9){
      const n=Math.max(1,Math.ceil(d*2.36))
      for(let i=0;i<n;i++){
        const u=x+d*Math.cos(i*2*Math.PI/n),v=y+d*Math.sin(i*2*Math.PI/n)
        const z=at(u,v,null,plans)
        if(z!==null)return [u,v,z+1.65]
      }
    }
    return null
  }
  return {at,height,nearest}
}
