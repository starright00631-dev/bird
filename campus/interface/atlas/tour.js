// Destinations offered by the university's original UIC tour. Keep
// third-party panoramas outside the offline package. No network requests
// are made to the tour until a visitor opens a link.
import {external} from './text.js'
const scene = code => 'https://www.4dmodel.com/UICcode/code/#/list?ifr=' +
   encodeURIComponent('https://houseoss.4dkankan.com/uic/UICcode/'+code+'/tour.html')
export const venues={
  campus:[scene('hp1'),'Campus aerial view','北师港浸大校园'],
  park:[scene('hp2'),'Sports Park','体育公园'],
  library:[scene('zyzx'),'Learning Resource Centre','学习资源中心'],
  lecture:[scene('hyt'),'Lecture theatre','演讲厅'],
  classroom:[scene('jiaoshi'),'Classroom','教室'],
  pool:[scene('yyc'),'Swimming pool','游泳馆'],
  sports:[scene('gym'),'Multi-purpose gym','多功能馆'],
  dance:[scene('wds'),'Dance studio','舞蹈室'],
  triple:[scene('sanrenjian'),'Triple room','宿舍（三人间）'],
  quad:[scene('sirenjian'),'Quad room','宿舍（四人间）'],
}
const groups=[
 ['Around campus','校园全景',['campus','park','library']],
 ['Teaching and research','教学与研究',['classroom','lecture']],
 ['Sports','体育设施',['pool','sports','dance']],
 ['Living on campus','住宿',['triple','quad']]
]
const links=(keys,t)=>keys.map(key=>{
   const [url,en,zh]=venues[key]
   return external(url,t(en,zh))
}).join('')
export function tourList(t){
 return `<div class="tour-list">
   <p>${t('Online panoramas from BNBU’s earlier UIC tour. Drag to turn and pinch to see details. Some rooms require a compatible browser.','来自学校早期 UIC 在线全景导览。拖动转向，双指放大查看细节。部分场景需要兼容的浏览器。')}</p>
   ${groups.map(([en,zh,keys])=>`<h3>${t(en,zh)}</h3><div>${links(keys,t)}</div>`).join('')}
 </div>`
}
export function nearbyTour(id,t){
 const examples=/^V\d+$/.test(id)?groups[3][2]
  :/^T\d+$/.test(id)?groups[1][2]
  :id==='SPORT'?groups[2][2]:null
 const exact=({TENNIS:'park',LRC:'library'})[id]
 if(!exact&&!examples&&!['ADMIN','PLAZA','QUAY','ART','ART-S','HALL','CC','THEATRE','T4_SSAC','T29_SSAC_PODIUM'].includes(id))return ''
 return `<details class="tour-room"><summary>${t('360° photo tour','360° 实景导览')}</summary>
    ${links([exact||'campus'],t)}
    ${examples?`<p>${t('Related rooms from the original online tour. They may be in other buildings.','早期在线导览中的同类房间，所在楼宇可能不同。')}</p>${links(examples,t)}`:''}
    </details>`
}
