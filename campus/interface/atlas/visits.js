// Observation intake is independent of the renderer and usable in Node tests.
import {finishes} from './lighting.js'
export const format='bnbu-field-visits/1'
export const storageKey='bnbu.field.visits.v1'
export const maxBytes=12*1024*1024
export const states=['completed','interrupted','not_surveyed']
const fields='id site model asset point normal finish view walk mood start end state effortMinutes count notes observer'.split(' ')
const validString=(s,max)=>typeof s==='string'&&s.length<=max&&!s.includes('\0')
const vector=(p,n)=>Array.isArray(p)&&p.length===n&&p.every(Number.isFinite)
const exact=(r,keys)=>r&&typeof r==='object'&&!Array.isArray(r)&&Object.keys(r).length===keys.length&&keys.every(k=>Object.hasOwn(r,k))
const between=(n,a,b)=>Number.isFinite(n)&&n>=a&&n<=b
const fail=(key,i)=>{throw Object.assign(new Error(key),{code:key,row:i})}

export const problems={
  format:['Choose a BNBU field notes JSON backup.','请选择本工具导出的 JSON 巡查记录。'],
  size:['Backup is too large.','文件过大。'],
  shape:['Incomplete or unrecognized visit fields.','记录字段缺失或格式未知。'],
  site:['Unknown or proposed building.','建筑未知或仍属设计阶段。'],
  model:['This file refers to another version of the model.','此文件使用了不同版本的校园模型。'],
  point:['Pin is outside the building or invalid.','标记的位置或方向无效。'],
  view:['Invalid camera position or lighting.','视角位置或光照无效。'],
  date:['Enter valid dates with an end later than the start.','请填写有效日期，且结束时间须晚于开始时间。'],
  effort:['Enter positive search minutes within the visit duration.','有效搜索时间须大于零，并且不能超过巡查时长。'],
  count:['Enter a whole count. Enter 0 only for a completed search with no finds.','请填写整数。完成巡查且未发现时才可填 0。'],
  missing:['Leave effort and count empty for incomplete searches.','未完成的巡查须留空时长和数量。'],
  conflict:['Two different visits share the same ID. Your saved notes are unchanged.','同一编号有不同内容。原有记录未改变。'],
  changed:['Another window changed the saved notes. Export a backup before reloading.','其他窗口已修改本地记录。请先导出再刷新。'],
  storage:['Storage is unavailable. Export a backup before closing.','浏览器无法保存。请在关闭前导出备份。']
}

export const wallTime=(ms=Date.now())=>new Date(ms+8*3600000).toISOString().slice(0,16)
export const stamp=wall=>wall+':00+08:00'
function instant(value){
 if(typeof value!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:00\+08:00$/.test(value))return NaN
 const ms=Date.parse(value)
 return Number.isFinite(ms)&&stamp(wallTime(ms))===value ? ms : NaN
}

export function validate(v,data,index=0){
 const bad=key=>fail(key,index)
 if(!exact(v,fields)||typeof v.id!=='string'||!/^visit-[a-f\d]{32}$/.test(v.id)||
    !validString(v.observer,100)||!validString(v.notes,3000)||!states.includes(v.state))bad('shape')
 if(v.model!==data.version||v.asset!==data.model.sha256)bad('model')
 if(typeof v.site!=='string'||!Object.hasOwn(data.sites,v.site)||data.sites[v.site].status==='design')bad('site')
 const [west,south,east,north]=data.sites[v.site].bounds
 if(!vector(v.point,3)||!between(v.point[0],west-21,east+21)||
    !between(v.point[1],south-21,north+21)||!between(v.point[2],-5,110)||
    !vector(v.normal,3)||Math.abs(Math.hypot(...v.normal)-1)>.003||!finishes.includes(v.finish))bad('point')
 if(!vector(v.view,7)||v.view.some(x=>Math.abs(x)>6500)||
    !between(v.view[2],.1,4800)||!between(v.view[6],3,90)||
    Math.hypot(...v.view.slice(0,3).map((x,i)=>x-v.view[i+3]))<.01||
    typeof v.walk!=='boolean'||![0,1,2].includes(v.mood))bad('view')
 const elapsed=(instant(v.end)-instant(v.start))/60000
 if(!(elapsed>0))bad('date')
 if(v.state==='completed'){
   if(!Number.isInteger(v.effortMinutes)||!between(v.effortMinutes,1,elapsed))bad('effort')
   if(!Number.isSafeInteger(v.count)||v.count<0)bad('count')
 }else if(v.count!==null||v.effortMinutes!==null)bad('missing')
 return v
}

export function encode(records,pretty=false){
 const raw=JSON.stringify({format,visits:records},null,pretty?2:0)
 if(new Blob([raw]).size>maxBytes)fail('size')
 return raw
}
const identical=(a,b)=>fields.every(k=>JSON.stringify(a[k])===JSON.stringify(b[k]))
export function merge(raw,current,data){
 if(new Blob([raw]).size>maxBytes)fail('size')
 let pack
 try{pack=JSON.parse(raw)}catch{fail('format')}
 if(!exact(pack,['format','visits'])||pack.format!==format||!Array.isArray(pack.visits))fail('format')
 const result=new Map(current.map(r=>[r.id,r]))
 pack.visits.forEach((v,i)=>{
    validate(v,data,i+1)
    const previous=result.get(v.id)
    if(previous&&!identical(previous,v))fail('conflict',i+1)
    result.set(v.id,v)
 })
 const records=[...result.values()]
 encode(records,true)
 return {records,added:result.size-current.length,duplicates:pack.visits.length-(result.size-current.length)}
}

export function newId(){
 const bytes=crypto.getRandomValues(new Uint8Array(16))
 return 'visit-'+Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('')
}

export function notebook(data){
 let items=[],saved=null,problem=null
 try{
    saved=localStorage.getItem(storageKey)
    if(saved!==null)items=merge(saved,[],data).records
    else{
      localStorage.setItem(storageKey+'.test','1')
      localStorage.removeItem(storageKey+'.test')
    }
 }catch(e){problem=e.code&&Object.hasOwn(problems,e.code)?e.code:'storage'}
 function commit(records){
    const raw=encode(records,true)
    if(!problem){
      try{
        if(localStorage.getItem(storageKey)!==saved)problem='changed'
        else{
          localStorage.setItem(storageKey,raw)
          saved=raw
        }
      }catch{problem='storage'}
    }
    items=records
 }
 return {
   get items(){return items},
   get problem(){return problem},
   commit,
   upsert(v){validate(v,data);commit([v,...items.filter(u=>u.id!==v.id)])},
   remove(id){commit(items.filter(u=>u.id!==id))},
   review(raw){return merge(raw,items,data)}
 }
}
