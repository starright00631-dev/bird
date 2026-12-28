import {esc,icon} from './icons.js'
import {action,head,$} from './text.js'
import {notebook,newId,encode,maxBytes,wallTime,stamp,states,problems} from './visits.js'
import {short} from './map.js'

export function fieldbook(data,app){
 const {t,toast}=app
 const el=$('overlay'),upload=$('importFile')
 const book=notebook(data)
 let editing=null,dirty=false,review=null,active=null,filter='',limit=25
 function error(e){
   const msg=problems[e.code]||problems.format
   return (e.row?t('Visit '+e.row+' · ','第 '+e.row+' 条 · '):'')+t(...msg)
 }
 const title=s=>({
   completed:t('Completed','已完成'),
   interrupted:t('Interrupted','中断'),
   not_surveyed:t('Not surveyed','未巡查')
 })[s]
 const read=()=>[...book.items].sort((a,b)=>b.start.localeCompare(a.start))
 const displayTime=value=>value.slice(0,16).replace('T',' ')
 function sync(){
   $('counter').hidden=!book.items.length
   $('counter').textContent=book.items.length>99?'99+':book.items.length
   app.refresh()
 }
 function alertBox(){
   return book.problem?`<p class="warning">${esc(error({code:book.problem}))} ${t('New notes are only in this tab.','新增记录仅在当前页面保留。')}</p>`:''
 }
 function card(v){
   const site=data.sites[v.site],name=short(site)
   const btn=(kind,svg,title)=>`<button data-action="${kind}" aria-label="${title}" title="${title}">${icon(svg,18)}</button>`
   const summary=v.state==='completed'?t(v.count+' found in '+v.effortMinutes+' min',v.effortMinutes+' 分钟内发现 '+v.count+' 只'):title(v.state)
   return `<article class="visit-card" data-id="${v.id}">
      <div class="visit-meta"><span>${esc(name)} · ${esc(summary)}</span>
        ${active===v.id?icon('pin',17):''}</div>
      <time>${displayTime(v.start)} – ${v.start.slice(0,10)===v.end.slice(0,10)?v.end.slice(11,16):displayTime(v.end)}</time>
      ${v.observer||v.notes?`<p>${esc([v.observer,v.notes].filter(Boolean).join(' · '))}</p>`:''}
      <div class="actions">
        ${action('revisit','eye',t('Revisit','定位'))}
        ${btn('repeat','copy',t('New visit here','在这里再记录'))}
        ${btn('edit','edit',t('Edit visit','编辑记录'))}
        ${btn('delete','delete',t('Delete visit','删除记录'))}
      </div></article>`
 }
 function list(selected='',id=null){
   editing=null
   dirty=false
   review=null
   filter=selected
   active=id
   const items=read()
   const visits=items.filter(v=>!filter||v.site===filter)
   if(active)visits.sort((a,b)=>Number(b.id===active)-Number(a.id===active))
   const sites=[...new Set(items.map(v=>v.site))].sort()
   const done=visits.filter(v=>v.state==='completed')
   const minutes=done.reduce((n,v)=>n+v.effortMinutes,0)
   const count=done.reduce((n,v)=>n+v.count,0)
   const summary=t(done.length+' complete · '+minutes+' min · '+count+' found',
     '完成 '+done.length+' 次 · '+minutes+' 分钟 · 发现 '+count+' 只')
   el.hidden=false
   el.innerHTML=head(t('Field notes','巡查记录'),t)+`<div class="body">
      ${alertBox()}
      <p>${t('Pin a building surface and log a search for birds below the windows. Times are local to Zhuhai.','在建筑表面定位，记录窗下鸟类巡查。时间按珠海当地时间填写。')}</p>
      ${action('add','pin',t('Place a pin','添加标记'),'primary full')}
      <div class="actions">${action('save-file','export',t('Export all','全部导出'))}
        ${action('read-file','import',t('Import','导入'))}</div>
      <p class="fine">${t('This browser only. Export before moving the file, clearing storage or changing devices.','仅保存在此浏览器。移动网页文件、清除数据或更换设备前请先导出。')}</p>
      ${items.length?`<label class="row">${t('Building','建筑')}
        <select id="visitFilter"><option value="">${t('All buildings','全部建筑')} (${items.length})</option>
        ${sites.map(key=>`<option ${key===filter?'selected':''} value="${esc(key)}">${esc(short(data.sites[key]))}</option>`).join('')}</select></label>
        <p>${esc(summary)}</p>
        ${visits.slice(0,limit).map(card).join('')}
        ${visits.length>limit?action('more','down',t('Show more','查看更多'),'full'):''}`:
        `<h3>${t('No visits yet','尚无记录')}</h3><p>${t('Save a visit to come back to the same window and camera angle.','保存后即可回到同一视角查看标记。')}</p>`}
      <p id="importError" role="alert"></p>
      <details><summary>${t('Before research use','用于研究前')}</summary>
        <p>${t('A pin is an estimated location. Review the physical pane and the visit separately before counting it in a monitoring study. Totals above cover completed searches only.','标记位置为模型估算。纳入监测研究前请分别核实实际玻璃和巡查内容。汇总仅包含已完成的巡查。')}</p>
      </details>
     </div>`
   if($('visitFilter'))$('visitFilter').onchange=e=>{limit=25;list(e.target.value)}
   el.scrollTop=0
   sync()
 }
 function form(pin,existing=null){
   const v=existing||{
       id:newId(),model:data.version,asset:data.model.sha256,...pin,
       observer:'',notes:'',state:'completed',start:stamp(wallTime(Date.now()-600000)),
       end:stamp(wallTime()),effortMinutes:null,count:null
   }
   editing=v
   active=existing?v.id:null
   dirty=false
   const site=data.sites[v.site]
   el.hidden=false
   el.innerHTML=head(existing?t('Edit visit','编辑记录'):t('New visit','新建记录'),t,true)+`<div class="body">
    ${alertBox()}
    <strong>${esc(short(site))} · ${esc(t(site.en,site.name))}</strong>
    <p class="fine">${t('Model location · relative height ','模型定位 · 相对高度 ')}${v.point[2].toFixed(1)} m · ${esc(v.finish)}</p>
    <form id="visitForm" novalidate>
      <label for="observer">${t('Observer or team code','观察者或小组代号')}</label>
      <input id="observer" maxlength="100" autocomplete="off" value="${esc(v.observer)}">
      <label for="start">${t('Start · Zhuhai (UTC+8)','开始时间 · 珠海 (UTC+8)')}</label>
      <input id="start" type="datetime-local" required value="${v.start.slice(0,16)}">
      <label for="end">${t('End · Zhuhai (UTC+8)','结束时间 · 珠海 (UTC+8)')}</label>
      <input id="end" type="datetime-local" required value="${v.end.slice(0,16)}">
      <label for="state">${t('Search status','巡查状态')}</label>
      <select id="state">${states.map(s=>`<option value="${s}" ${v.state===s?'selected':''}>${title(s)}</option>`).join('')}</select>
      <div class="form-grid" id="findings">
        <div><label for="effort">${t('Search minutes','有效分钟数')}</label>
         <input id="effort" type="number" inputmode="numeric" step="1" min="1" required value="${v.effortMinutes??''}"></div>
        <div><label for="count">${t('Carcasses found','发现鸟尸数')}</label>
         <input id="count" type="number" inputmode="numeric" step="1" min="0" required value="${v.count??''}"></div>
      </div>
      <p class="fine" id="countHint"></p>
      <label for="notesText">${t('Field notes','现场笔记')}</label>
      <textarea id="notesText" maxlength="3000">${esc(v.notes)}</textarea>
      <div role="alert" id="visitError"></div>
      <div class="actions">
        ${action('back','',t('Cancel','取消'))}
        <button class="action primary" type="submit">${icon('check',18)}${t('Save visit','保存记录')}</button>
      </div>
     </form></div>`
   el.scrollTop=0
   const toggle=()=>{
     const off=$('state').value!=='completed'
     $('findings').hidden=off
     $('countHint').textContent=off?t('Count and effort will be blank. Put partial findings in your notes.','数量与有效时长将留空。中途发现可写入现场笔记。'):
       t('Enter 0 only if you finished searching and found none.','仅在完成巡查且没有发现时填写 0。')
   }
   toggle()
   $('state').onchange=toggle
   $('visitForm').oninput=()=>{dirty=true}
   $('visitForm').onsubmit=e=>{
     e.preventDefault()
     const state=$('state').value,done=state==='completed'
     try{
       book.upsert({...v,start:stamp($('start').value),end:stamp($('end').value),state,
         count:done?$('count').valueAsNumber:null,effortMinutes:done?$('effort').valueAsNumber:null,
         observer:$('observer').value.trim(),notes:$('notesText').value.trim()})
     }catch(e){$('visitError').textContent=error(e);return}
     list('',v.id)
     toast(book.problem?error({code:book.problem}):t('Visit saved on this device','记录已保存在本机'))
   }
   sync()
 }

 function close(){
   if(dirty&&!confirm(t('Discard the unsaved changes?','丢弃尚未保存的修改？')))return false
   dirty=false
   el.hidden=true
   active=editing=review=null
   el.replaceChildren()
   sync()
   return true
 }
 function replay(v,visible=false){
    if(!close())return
    active=v.id
    app.replay(v)
    if(visible)list('',v.id)
    else toast(short(data.sites[v.site])+' · '+displayTime(v.start))
    sync()
 }
 function download(){
    const url=URL.createObjectURL(new Blob([encode(book.items,true)],{type:'application/json'}))
    const a=document.createElement('a')
    a.href=url
    a.download='BNBU-visits-'+wallTime().replaceAll(':','-')+'.json'
    a.click()
    setTimeout(()=>URL.revokeObjectURL(url),30000)
 }
 upload.onchange=async()=>{
    const file=upload.files[0]
    upload.value=''
    if(!file)return
    try{
      if(file.size>maxBytes)throw {code:'size'}
      const raw=await file.text()
      if(el.hidden||editing)return
      review=book.review(raw)
      const {added,duplicates}=review
      el.innerHTML=head(t('Import notes','导入记录'),t,true)+`<div class="body">
       ${alertBox()}
       <p>${esc(file.name)}</p>
       <p>${t('Add '+added+' visits. Skip '+duplicates+' identical entries. Existing notes are kept.',
          '添加 '+added+' 条记录，跳过 '+duplicates+' 条重复记录。原有记录将保留。')}</p>
       <div class="actions">${action('back','',t('Cancel','取消'))}${action('confirm-import','import',t('Import','导入'),'primary')}</div>
      </div>`
      el.scrollTop=0
    }catch(e){
       if($('importError')){
         $('importError').textContent=error(e)
         $('importError').scrollIntoView({block:'nearest'})
       }else toast(error(e))
    }
 }
 el.addEventListener('click',e=>{
   const b=e.target.closest('[data-action]')
   if(!b)return
   const v=book.items.find(v=>v.id===b.closest('[data-id]')?.dataset.id)
   switch(b.dataset.action){
     case 'close':close();break
     case 'back':if(close())list();break
     case 'add':app.start();break
     case 'edit':form(null,v);break
     case 'delete':
       if(confirm(t('Delete this visit permanently?','永久删除这条巡查记录？'))){
          book.remove(v.id)
          list(book.items.some(r=>r.site===filter)?filter:'')
       }
       break
     case 'more':{
       const pos=el.scrollTop
       limit+=25
       list(filter,active)
       el.scrollTop=pos
       break
     }
     case 'repeat':{
       const {site,point,normal,finish,view,walk,mood}=v
       app.replay(v)
       form({site,point,normal,finish,view,walk,mood})
       break
     }
     case 'revisit':replay(v);break
     case 'save-file':download();break
     case 'read-file':upload.click();break
     case 'confirm-import':{
       book.commit(review.records)
       list()
       toast(book.problem?error({code:book.problem}):t('Notes imported','已导入记录'))
       break
     }
   }
 })
 window.addEventListener('beforeunload',e=>{
   if(dirty||book.problem&&book.items.length){e.preventDefault();e.returnValue=true}
 })
 return {
    get records(){return book.items},
    get active(){return active},
    get point(){return editing?.point},
    get editing(){return !!editing},
    get visible(){return !el.hidden},
    close,list,form,sync,
    show(id){const v=book.items.find(x=>x.id===id);if(v)replay(v,true)}
 }
}
