import {esc,icon} from './icons.js'

export const $=id=>document.getElementById(id)
export const label=(el,name)=>{el.title=name;el.setAttribute('aria-label',name)}
export const external=(url,text)=>`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(text)} ${icon('link',14)}</a>`
export const head=(title,t,back=false)=>`<div class="head">
  ${back?`<button data-action="back" aria-label="${t('Back','返回')}">${icon('back')}</button>`:''}
  <h2>${esc(title)}</h2>
  <button data-action="close" aria-label="${t('Close','关闭')}">${icon('close')}</button></div>`
export const action=(key,svg,title,cls='')=>`<button type="button" class="action ${cls}" data-action="${key}">${svg?icon(svg,18):''}${esc(title)}</button>`
export function district(name,t){
  return t(name,{'Bo Ya Town':'博雅小镇',Lake:'湖畔',Academic:'教学区','South gate':'南门','Sports Park':'体育公园','Phase II':'二期','North campus':'北区'}[name]||name)
}
export const status=(s,t)=>({
  design:t('Proposed design','设计方案'),
  developing:t('Completion unconfirmed','完工情况待核'),
  inferred:t('Footprint estimated from photos','轮廓据照片估算'),
  mapped:t('Mapped outline','据地图重建')
})[s.status]
export function sourceList(data,keys,t){
  return '<ul>'+keys.map(k=>{
    const [name,url,date,note]=data.sources[k]
    return `<li>${external(url,name)}<br><small>${esc(date||t('Undated','日期不详'))} · ${esc(note)}</small></li>`
  }).join('')+'</ul>'
}

const chineseNotes=[
 ['T4','朝向湖心岛的四排带窗各按 67 格绘制。窗距和白色挑框参考 2023 年照片中的排列，实际玻璃分块与尺寸仍待核实。'],
 ['T1 T2 T3','三排带窗、白色挑框、通高玻璃窗和底层连廊。背立面、架空部位和窗距根据照片估算。'],
 ['T5 T6','阶梯教室外设倾斜格栅与敞廊。门窗和格栅的间距参考相邻的 T7 教学楼。'],
 ['T7','教学楼北侧的两组斜向格栅、折线窗楣、橙色走廊与外楼梯参考校方照片。门的位置、铺地和通风口为推测。'],
 ['T8','暖色面砖、通长带窗、白色挑框和朝向 T7 的窄高窗。窗格间距及出入口位置为估算。'],
 ['T29','四层教学空间面向平台花园。深灰楼梯间、浅色走廊与玻璃转角参考校方照片。梯段尺寸为估算。'],
 ['T4_SSAC','师生活动中心（T4-203）旁的临湖露台、棕色楼梯和成对的上悬窗。店招参考历史照片，商户或已更换。仅重建外观。'],
 ['CC','弧形滨水空间和玻璃立面。遮阳板间距、内部分隔与台阶待核实。'],
 ['QUAY','商铺位置参考地图。圆形平台、临湖玻璃与店铺进深据照片推测，店名可能已有变化。'],
 ['LRC','玻璃阅览室、白色斜撑、采光顶、宽台阶与绿化平台。窗格尺寸与构造根据照片估算。'],
 ['T29_SSAC_PODIUM','平台花园连接 V25、V26 和 T29，红色步桥通往钟楼旁的草坪。平台高度、商铺开口和园路位置为估算。'],
 ['YUZHAN','宿舍区配套建筑。轮廓来自地图，门窗与饰面为推测。'],
 ['ADMIN','会堂旁的竖向窗翼。尺寸与设备为估算。'],
 ['HALL','白色宽檐、圆形采光顶与格栅墙。尺寸与设备为估算。'],
 ['TENNIS','六片硬地网球场旁的会所。坡顶和门窗分布参考照片，轮廓、位置及高度为估计。'],
 ['SPORT','屋顶球场、围网和白色挑檐。尺寸与设备为估算。'],
 ['THEATRE','入口广场和湖畔台阶后的演艺厅。尺寸与设备为估算。'],
 ['V25','钟楼对面的平台上设六层宿舍，白色和赭色窗框按书院照片排列。每个开口的位置和尺寸为估算。'],
 ['V26','平台上设五层宿舍，窗框和屋顶水箱参考书院照片。门窗间距与楼梯结构为估算。'],
 ['V15 V16 V17 V18 V19 V20 V21 V22 V23 V24 V27 V28 V29','错落的阳台边框与遮阴廊道。配色顺序和每处进深根据宿舍照片估算。'],
 ['D1 D2 D3 D5 D6','退台式楼翼、连廊和彩色层带。照片可见楼号与颜色。'],
 ['D4','退台式楼翼、连廊和彩色层带。配色和楼号位置待核实。'],
 ['P2_CIRCULAR_COMMONS','木色架空圆厅，饰以深色横向带窗。名称见校园地图，高度据 OSM 1191618603。'],
 ['IAS','据校园地图，此处为高等研究院和餐厅。双层玻璃立面与白色环顶参考校方照片。平台高度与内部楼层仍需核实。'],
 ['ART ART-S','艺峯的白墙、坡瓦屋顶、金色立柱、射艺场及水池参考开幕照片。梁柱间距和池岸高度为推测。'],
 ['PLAZA','平面轮廓据 OSM，屋顶和支撑细节为推测。'],
 ['N1 N2 N3 N4 N5','N 为本模型编号。含裙房共六层，完工和通行情况待核实。'],
 ['V24-S V28-S','商铺参考地图所示的单层建筑与餐饮店。门面分隔、招牌顺序与雨篷据此推测，店名可能已变动。'],
 ['D-WEST','二期外围的附楼，见校园地图。用途、层数及门窗仍待核实。'],
 ['E-HOUSE','东侧山坡的住宅。轮廓据地图，两层外观与窗格为推测。请勿据此判断可否进入。'],
 ['N-TOWER','设计方将庭院塔楼列为地标。高度按地图记录取 40.2 米，立面细节为推测。'],
 ['N-WEST','地图显示为北侧边界旁的单层附楼。用途与通行情况待核实。'],
 ['N-BASE','据地图还原平台和连廊。立面分隔为暂定。'],
 ['N-OFFICE','两翼与空中连廊。用途与模型尺寸为暂定。'],
 ['N-LRC','设计方案。地图将 61.1 米高楼标为在建。与湖边椭圆形高等研究院分属不同建筑。'],
 ['N-GATE','根据在建轮廓推测的设计方案。通行情况待核实。']
]
export function siteNote(s,t){
  const row=chineseNotes.find(([keys])=>keys.split(' ').includes(s.id))
  return t(s.note,row?.[1]||s.note)
}
