import {esc,icon} from './icons.js'
import {$,district,status} from './text.js'
import {short} from './map.js'

const normalize=v=>(v||'').toLowerCase().normalize('NFKC').replace(/[\s_.\/·-]+/g,'')
const synonyms={
 LRC:'library 图书馆', 'N-LRC':'library 图书馆', 'P2_CIRCULAR_COMMONS':'alumni center UIC alumni',
 T1:'FBM 商学院', T4_SSAC:'SSAC T4-203 Chuihui Yuan', T4:'学生事务处 T4-101 Student Affairs Office', T29:'SSAC T29-106 师生活动中心', IAS:'campus dining 饭堂 食堂 academic building',
 TENNIS:'网球场 Huitong sports park 会同体育公园', SPORT:'体育中心 gym gymnasium', HALL:'UH', THEATRE:'theater 演艺厅', ART:'arts center 艺峰',
 CC:'gallery 美术馆', PLAZA:'lake 湖畔广场'
}

export function finder(data,app){
 const {t}=app
 const input=$('query'),list=$('matches')
 const corpus=[
   ...Object.values(data.sites).map(s=>({id:s.id,type:'site',record:s})),
   ...data.places.map(p=>({id:p.id,type:'place',record:p})),
   ...Object.entries(data.cameras).map(([id,c])=>({id,type:'camera',record:{name:c.cn,en:c.en}}))
 ]
 let current=-1,results=[]
 const pick=i=>{
   if(!results[i])return
   const {id,type}=results[i]
   close()
   app.open(type,id)
 }
 function close(){
   list.hidden=true
   input.value=''
   input.setAttribute('aria-expanded','false')
   input.removeAttribute('aria-activedescendant')
   $('clearSearch').hidden=true
   $('keyhint').hidden=false
   input.blur()
 }
 function mark(i){
   current=i
   const children=list.querySelectorAll('button')
   for(const [n,b] of children.entries())b.setAttribute('aria-selected',String(n===i))
   if(i>=0){
     input.setAttribute('aria-activedescendant',children[i].id)
     children[i].scrollIntoView({block:'nearest'})
   }else input.removeAttribute('aria-activedescendant')
 }
 const rank=(entry,query)=>{
   const {id,type,record:s}=entry
   if(type==='site'&&s.status==='design'&&!app.plans())return -1
   if(!query)return type==='camera'?-1:type==='site'?0:1
   const code=type==='site'?normalize(id):''
   if(code===query)return 0
   const [name,en]=[s.name,s.en].map(normalize)
   if(query===name||query===en||query===normalize(s.alias))return 1
   if(code.startsWith(query))return 2
   if(name.startsWith(query)||en.startsWith(query))return 3
   const tags=type==='site'?[s.alias,synonyms[id],s.district,district(s.district,t),short(s)] : [s.kind,id]
   return [s.name,s.en,...tags].some(v=>normalize(String(v??'')).includes(query))?4:-1
 }
 function update(){
   const query=normalize(input.value)
   results=corpus.map(entry=>({...entry,rank:rank(entry,query)}))
         .filter(e=>e.rank>=0).sort((a,b)=>a.rank-b.rank)
   list.hidden=false
   input.setAttribute('aria-expanded','true')
   $('keyhint').hidden=true
   $('clearSearch').hidden=false
   const title=results.length?query?t(results.length+' results',results.length+' 个结果'):t('Buildings and places','建筑与地点'):
     t('No match. Try LRC, T4, library or a Chinese name.','没有匹配结果。试试 LRC、T4、图书馆或其他中文名。')
   list.innerHTML=`<h3>${title}</h3>`+results.map(({id,type,record:s},i)=>{
      const site=type==='site'
      const desc=site?district(s.district,t)+(s.status==='mapped'?'':' · '+status(s,t)):type==='place'?t('Map location','地图位置'):t('Viewpoint','预设视角')
      const label=t(s.en||s.name,s.name||s.en)
      const second=t(s.name,s.en)
      const code=site&&short(s).length<=5?esc(short(s)):icon(site?'building':type==='camera'?'gallery':'pin',18)
      return `<button class="match" id="match-${i}" data-index="${i}" role="option" tabindex="-1">
        <span class="code">${code}</span><span><b>${esc(label)}</b>
        <small>${esc(second&&second!==label?second+' · ':'')}${esc(desc)}</small></span></button>`
   }).join('')
   list.scrollTop=0
   mark(results.length&&query?0:-1)
 }
 list.addEventListener('click',e=>{
   const item=e.target.closest('[data-index]')
   if(item)pick(Number(item.dataset.index))
 })
 input.addEventListener('focus',()=>{
    if(!app.before()){close();return}
    update()
 })
 input.addEventListener('input',update)
 input.addEventListener('keydown',e=>{
   if(e.isComposing||!results.length)return
   const n=results.length
   if(e.key==='Enter'){e.preventDefault();pick(Math.max(0,current))}
   if(e.key==='ArrowDown'||e.key==='ArrowUp'){
      e.preventDefault()
      mark((current<0?(e.key==='ArrowDown'?0:n-1):current+(e.key==='ArrowDown'?1:-1)+n)%n)
   }
 })
 $('clearSearch').onclick=close
 document.addEventListener('pointerdown',e=>{
   if(!list.hidden&&!e.target.closest('#find,#matches'))close()
 })
 return {close,update}
}
