import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test} from 'node:test'
import {detailScale,minFov,reframe,tangent} from './lens.js'
import {ground} from './ground.js'
import {stamp,wallTime,merge,encode,validate,notebook,storageKey} from './visits.js'

const data=JSON.parse(readFileSync(new URL('../../generated/campus.json',import.meta.url)))
const walk=ground(data)

test('a clear start for every building',()=>{
  for(const site of Object.values(data.sites)){
    const [x,y,z]=site.walk
    const eye=walk.nearest(x,y,true,z-1.65)
    assert.ok(eye&&Math.hypot(eye[0]-x,eye[1]-y)<1,site.id)
    assert.ok(eye[2]>=1.6&&eye[2]<15,site.id)
    assert.notEqual(walk.at(eye[0],eye[1],eye[2]-1.65),null,site.id)
  }
  assert.equal(walk.at(-1200,0),null)
  assert.equal(walk.at(1200,0),null)
  assert.equal(walk.at(226,-110),null)
})

test('walk every stair and elevated path in both directions',()=>{
  for(const key of ['stairs','ramps']){
    const runs=data.access[key]
    assert.ok(runs.length>=27)
    for(const [i,[p,q,b,t]] of runs.entries())for(const backwards of [false,true]){
      const n=Math.ceil(Math.hypot(p[0]-q[0],p[1]-q[1])/.17)
      let previous=backwards?t:b
      for(let k=0;k<=n;k++){
        const ratio=backwards?1-k/n:k/n
        const x=p[0]+(q[0]-p[0])*ratio,y=p[1]+(q[1]-p[1])*ratio
        const floor=walk.at(x,y,previous)
        assert.ok(floor!==null&&Math.abs(floor-previous)<.86,
          key+' '+i+' point '+[x,y]+' height '+previous+' → '+floor)
        previous=floor
      }
      assert.ok(Math.abs(previous-(backwards?b:t))<.55,key+' '+i+' end '+previous)
    }
  }
})

const sample={
  id:'visit-'+'a'.repeat(32),model:data.version,asset:data.model.sha256,
  site:'LRC',point:[177,-85,11],normal:[0,-1,0],view:data.cameras.lake.view,
  finish:'glass',walk:false,mood:0,observer:'Team 2',notes:'树荫',
  start:'2026-04-01T15:40:00+08:00',end:'2026-04-01T15:52:00+08:00',
  state:'completed',effortMinutes:11,count:0
}
test('a completed zero requires deliberate input',()=>{
  assert.equal(validate(sample,data).count,0)
  assert.equal(stamp(wallTime(Date.parse(sample.start))),sample.start)
  for(const patch of [
    {state:'interrupted'},{state:'not_surveyed'},{count:null},{count:false},{count:-1},{count:.2},
    {effortMinutes:0},{effortMinutes:12.1},{effortMinutes:13},{end:sample.start},
    {start:'2026-02-30T14:00:00+08:00'},{start:'2026-04-01T14:00:00Z'},
    {asset:'other'},{model:'other'},{site:'N-LRC'},{site:'__proto__'},
    {point:[0,0,1]},{view:[1,2,3]},{view:[1,2,3,1,2,3,42]},
    {normal:[0,0,0]},{finish:'door-fake'},{mood:12},{walk:'no'},
    {id:'html'},{observer:45},{notes:'n'.repeat(3001)},{pane_id:'automatic'}
  ])assert.throws(()=>validate({...sample,...patch},data),String(patch))
  for(const state of ['interrupted','not_surveyed']){
    const incomplete={...sample,state,count:null,effortMinutes:null}
    assert.equal(validate(incomplete,data).count,null)
  }
})

test('a merge validates the whole file before any update',()=>{
  const incoming={...sample,id:'visit-'+'b'.repeat(32),count:4}
  const rows=[sample]
  const result=merge(encode([incoming,sample,incoming]),rows,data)
  assert.deepEqual(result,{added:1,duplicates:2,records:[sample,incoming]})
  assert.deepEqual(merge(encode([Object.fromEntries(Object.entries(sample).reverse())]),rows,data).records,rows)
  assert.throws(()=>merge(encode([incoming,{...sample,count:1}]),rows,data),/conflict/)
  assert.throws(()=>merge(encode([incoming,{...sample,effortMinutes:99}]),rows,data),/effort/)
  for(const raw of ['{','null','[]','{}', '{"format":"other","visits":[]}'])assert.throws(()=>merge(raw,rows,data),/format/)
  assert.deepEqual(rows,[sample])
})

test('offline storage failures and stale browser tabs keep existing data',()=>{
  const unavailable=notebook(data)
  unavailable.upsert(sample)
  assert.equal(unavailable.problem,'storage')
  assert.equal(unavailable.items.length,1)
  const memory=new Map()
  globalThis.localStorage={getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,v),removeItem:k=>memory.delete(k)}
  try{
    const a=notebook(data),b=notebook(data)
    a.upsert(sample)
    assert.deepEqual(notebook(data).items,[sample])
    b.upsert({...sample,count:1})
    assert.equal(b.problem,'changed')
    assert.deepEqual(notebook(data).items,[sample])
    const c=notebook(data)
    c.remove(sample.id)
    assert.deepEqual(notebook(data).items,[])
    memory.set(storageKey,'unrecognized')
    const bad=notebook(data)
    bad.upsert(sample)
    assert.equal(bad.problem,'format')
    assert.equal(memory.get(storageKey),'unrecognized')
  }finally{delete globalThis.localStorage}
})

test('every flight and deck has a usable landing beyond each end',()=>{
  // Walking only the centreline misses an elevated tread or span that
  // stops in mid-air. Test turning off onto a landing at either end.
  for(const key of ['stairs','ramps']){
    for(const [i,[p,q,b,t]] of data.access[key].entries()){
      for(const [at,other,z] of [[p,q,b],[q,p,t]]){
        const direction=Math.atan2(at[1]-other[1],at[0]-other[0])
        function canLeave(a){
          let h=z
          for(let d=.155;d<=1.8;d+=.155){
            h=walk.at(at[0]+d*Math.cos(a),at[1]+d*Math.sin(a),h)
            if(h===null)return false
          }
          return true
        }
        assert.ok(Array.from({length:15},(_,j)=>direction+(j-7)*.171).some(canLeave),
          key+' '+i+' landing '+at)
      }
    }
  }
  assert.ok(data.access.designStairs.length>0)
  for(const i of data.access.designStairs){
    const [p,q,b,t]=data.access.stairs[i]
    const x=(p[0]+q[0])/2,y=(p[1]+q[1])/2
    assert.ok(Math.abs(walk.at(x,y,null,true)-(b+t)/2)<.01)
    assert.ok(walk.at(x,y,null,false)<b+.25)
  }
})

import * as THREE from 'three'
import {windowBanks,reflectEye} from './mirrors.js'

test('street-side reflection follows the outward pane face and hides design-only banks',()=>{
  const panes=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshBasicMaterial(),2)
  panes.rotation.x=-Math.PI/2
  for(let i=0;i<2;i++){
    const transform=new THREE.Matrix4().makeScale(2,.1,2)
    transform.setPosition(2*i-1,-.5,2)
    panes.setMatrixAt(i,transform)
  }
  panes.updateMatrixWorld(true)
  const bank=windowBanks([{o:panes,site:'N-LRC',structure:true,flat:true}])
  const eye=new THREE.PerspectiveCamera(50,1,.1,100)
  const lookup=(side,plans)=>{
    eye.position.set(1.5,2.4,side*6)
    eye.lookAt(0,2,.55)
    eye.updateMatrixWorld()
    const clip=new THREE.Matrix4().multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse)
    return bank(eye,new THREE.Frustum().setFromProjectionMatrix(clip),data,plans)
  }
  assert.equal(lookup(1,false),undefined)
  assert.equal(lookup(-1,true),undefined)
  const face=lookup(1,true)
  assert.ok(face && Math.abs(face.distance-.55)<.00001)
  const other=eye.clone(),projection=new THREE.Matrix4()
  reflectEye(eye,other,face.normal,face.distance,projection)
  assert.ok(Math.abs(other.position.z+4.9)<1e-5)
  assert.equal(eye.position.z,6)
  assert.ok(other.getWorldDirection(new THREE.Vector3()).z>0)
  const center=new THREE.Vector3(0,2,.55).applyMatrix4(projection)
  assert.ok(Math.hypot(center.x,center.y)<1e-5)
})

function follow(path,name) {
  for (const stops of [path,[...path].reverse()]){
    let previous=stops[0][2]
    for(let i=1;i<stops.length;i++){
      const [px,py]=stops[i-1],[x,y,z]=stops[i]
      const count=Math.ceil(Math.hypot(x-px,y-py)/.126)
      for(let j=0;j<=count;j++){
        const a=px+(x-px)*j/count,b=py+(y-py)*j/count
        const floor=walk.at(a,b,previous)
        assert.ok(floor!==null && Math.abs(floor-previous)<.86,name+' at '+[a,b,previous])
        previous=floor
      }
      assert.ok(Math.abs(previous-z)<.28,name+' at '+stops[i]+' height '+previous)
    }
  }
}

test('the T7 lecture stairs lead to the gallery and turn onto the link to T8',()=>{
  follow([[114.16,74.01,.13],[113.696,73.227,.13],[110.185,66.837,3.39],
          [109.122,64.901,3.39],[100.031,48.357,6.635],[95.671,40.45,6.635],
          [86.191,37.963,6.635],[80.491,58.196,6.635]],'T7')
  follow([[88.84,21.14,.12],[85.314,39.284,.12]],'T7 underpass')
})

test('from the clock steps into the residence garden at the correct level',()=>{
  follow([[14.65,49.51,.08],[2.52,49.22,7.33],[-30.52,48.54,7.33],
    [-45.6,47.8,7.308],[-59,51.8,7.308]],'T29 garden')
  for(const id of ['T29','V25','V26']){
    const [x,y,z]=data.sites[id].walk
    const result=walk.nearest(x,y,true,z-1.65)
    assert.ok(Math.abs(result[2]-8.96)<.12,id)
    assert.equal(walk.at(x,y,.1),null)
  }
})

test('planted deck light wells and sports courts remain separate',()=>{
  const {lightWells,courts}=data.access
  assert.equal(lightWells.length,4)
  assert.ok(courts.length>=8)
  for(const [areas,blocked] of [[lightWells,true],[courts,false]]){
    for(const p of areas){
      const [x,y]=p.slice(0,-1).reduce(([u,v],[a,b])=>[u+a/(p.length-1),v+b/(p.length-1)],[0,0])
      assert.equal(walk.at(x,y)===null,blocked,'centre '+[x,y])
    }
  }
})

test('the teaching green has separate, continuous routes above and below each balcony',()=>{
  for (const z of [.111,3.675]) {
    follow([[80.456,-92.719,z],[50.277,-88.667,z]],'T2 gallery '+z)
    follow([[48.674,-51.853,z],[17.248,-43.969,z]],'T3 gallery '+z)
  }
  follow([[17.81,-65.98,.11],[22.701,-49.275,3.675],[23.747,-45.599,3.675],
     [17.248,-43.969,3.675],[17.63,-42.323,3.675],[20.007,-32.846,.11]],'T3 street to green')
  follow([[60.83,-110.08,.11],[63.273,-93.096,3.675],[63.706,-90.47,3.675],
     [80.456,-92.719,3.675]],'T2 street to gallery')
  follow([[35.644,-44.197,.11],[29.276,-65.94,.11]],'T3 ground passage')
  follow([[71.04,-86,.11],[68.23,-110.8,.11]],'T2 ground passage')
  assert.equal(walk.at(45.95,-49.17,.111),null,'column')
})

test('V16 court links both stairways and the open portico at the raised level',()=>{
  const court=[230.452,64.471,2.416],mid=[260.785,56.705,2.416]
  follow([[228.631,57.364,.11],court,mid,[262.925,65.057,2.416]],'V16 portico')
  follow([mid,[294.978,47.941,2.416],[293.165,40.864,.11]],'V16 east stair')
  follow([[320.866,74.244,1.52],[312.693,76.349,2.416]],'Arts Hill')
  assert.equal(walk.at(258.54,58.87,2.416),null,'portico pier')
})

test('zoom and two-finger panning hold the selected window under the pointer',()=>{
  // Compare the same line of sight before and after an off-centre
  // wheel event or a pinch whose centre moves across a portrait screen.
  function ray({heading:h,pitch:p,fov},[sx,sy]){
    const x=sx*tangent(fov),y=sy*tangent(fov)
    const depth=Math.cos(p)+y*Math.sin(p)
    return [x*Math.cos(h)-depth*Math.sin(h),y*Math.cos(p)-Math.sin(p),
           -depth*Math.cos(h)-x*Math.sin(h)].map(n=>n/Math.hypot(1,x,y))
  }
  for(const pitch of [-.47,0,.61,1.01]){
    const old={pitch,heading:3.084,fov:66}
    const a=[.73,.251]
    for(const b of [a,[-.23,.483]]){
       const next=reframe(old,.28,a,b)
       const r1=ray(old,a),r2=ray(next,b)
       assert.ok(Math.hypot(...r1.map((v,i)=>v-r2[i]))<1e-7)
       assert.ok(detailScale(next.fov)>2)
    }
    const close=reframe(old,.00001)
    assert.equal(close.fov,minFov)
    assert.ok(420/detailScale(close.fov)<40,'keep frames at 420 m in view')
    assert.equal(reframe(old,127).fov,90)
  }
  for(const pitch of [-1.56,1.56]){
    const result=reframe({heading:3,pitch,fov:5},6,[.9,.01],[-.77,-.98])
    assert.ok(Number.isFinite(result.heading)&&Math.abs(result.pitch)<Math.PI/2)
  }
})

test('the café stair turns on the middle landing and the T4 canopy is open underneath',()=>{
  follow([[307.714,-6.94,.224],[307.584,-6.667,.246],[306.942,-3.417,1.979],
    [306.431,-2.121,1.979],[304.451,.714,3.743],[302.864,3.559,3.743],
    [299.723,5.168,3.743]],'Chunhui Yuan terrace')
  follow([[250,9,.12],[265.341,10.167,.12],[265.56,17.81,.12],[268.209,21.878,.12]],'T4 canopy')
  follow([[261.467,12.479,.11],[261.436,13.638,.164],[261.247,21.933,3.737],[261.25,25.18,3.737]],'T4 west stair')
})
