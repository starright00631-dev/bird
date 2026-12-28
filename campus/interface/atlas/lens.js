// Directions on a rectilinear lens, with the horizon kept level. Anchor
// the ray under the cursor or midpoint of a pinch through a zoom and turn.
import {clamp} from './ground.js'
const degrees=180/Math.PI
export const minFov=3
export const tangent=fov=>Math.tan(fov/(2*degrees))

export function reframe({heading,pitch,fov},factor,from=[0,0],to=from) {
  const scale=tangent(fov)
  const next=clamp(2*degrees*Math.atan(scale*factor),minFov,90)
  const a=from[0]*scale, b=from[1]*scale
  const c=to[0]*tangent(next), d=to[1]*tangent(next)
  const latitude=(Math.sin(pitch)-b*Math.cos(pitch))/Math.hypot(1,a,b)
  const longitude=heading-Math.atan2(a,Math.cos(pitch)+b*Math.sin(pitch))
  const angle=Math.asin(clamp(latitude*Math.hypot(1,c,d)/Math.hypot(1,d),-1,1))
  const tilt=clamp(Math.atan(d)+angle,-1.561,1.561)
  return {fov:next,pitch:tilt,heading:longitude+Math.atan2(c,Math.cos(tilt)+d*Math.sin(tilt))}
}

// A detail at 200 m fills the same pixels at 4x as it does at 50 m at 1x.
// Reflections and shadow maps have independent projections.
export function detailScale(fov) {
  return clamp(tangent(46)/tangent(fov),1,16)
}
