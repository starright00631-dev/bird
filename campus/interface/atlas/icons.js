const strokes = {
  compare:'M12 2v20M9 4H3v16h6M15 4h6v16h-6M3 16l5-6 2 2M15 14l2-2 4 5M17 8v.1',
  camera:'M2 8h4l2-4h8l2 4h4v12H2ZM16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  menu:'M3 5h18M3 12h18M3 19h18',
  search:'M17.5 10.5a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM16 16l5 5',
  note:'M6 3h13a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM3 7h4M3 12h4M3 17h4M11 8h5M11 12h4',
  home:'m3 11 9-8 9 8M5 10v10h5v-6h4v6h5V10',
  help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM9 9a3 3 0 1 1 4.8 2.4Q12 12.7 12 14m0 3v.15',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  sunset:'M3 17h18m-15 3h12M7 14a5 5 0 0 1 10 0M2 13h2m16 0h2M5 6l1.5 1.5m11 0L19 6M12 3v3',
  moon:'M20.8 14a9 9 0 0 1-11-11 9.1 9.1 0 1 0 11 11Z',
  plus:'M5 12h14M12 5v14',
  minus:'M5 12h14',
  close:'m6 6 12 12M6 18 18 6',
  prev:'m14.5 5-7 7 7 7',
  next:'m9.5 5 7 7-7 7',
  up:'m6 14 6-6 6 6',
  down:'m6 10 6 6 6-6',
  layers:'m2 8 10-5 10 5-10 5L2 8Zm1 5 9 4 9-4M3 17l9 4 9-4',
  expand:'M4 9V4h5m6 0h5v5m0 6v5h-5M4 15v5h5',
  shrink:'M4 9h5V4m6 0v5h5m0 6h-5v5M4 15h5v5',
  walk:'M15.5 4a1.85 1.85 0 1 1-3.7 0 1.85 1.85 0 0 1 3.7 0ZM5 12l2.5-3L12 7l2.6 4 4.4 1m-7-5-1.4 7 4.3 3.1L16 22m-5.4-8L9 18l-4 3',
  orbit:'m12 2 8 4.5v10L12 21l-8-4.5v-10L12 2Zm-8 4.5 8 4.6 8-4.6M12 11v10',
  map:'M2 6l7-3 6 3 7-3v15l-7 3-6-3-7 3V6Zm7-3v15m6-12v15',
  building:'M5 21V3h11v18M2 21h20m-6-11h4v11M9 7h3m-3 4h3m-3 4h3m-2 6v-2',
  gallery:'M4 5h16v14H4V5Zm0 11 5-5 4 4 3-3 4 4M17 9a1 1 0 1 1-2 0 1 1 0 1 1 2 0',
  pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 0 1 16 0Zm-5 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  cross:'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0ZM12 2v5m0 10v5M2 12h5m10 0h5',
  export:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  import:'M12 15V3m-5 5 5-5 5 5M4 15v5h16v-5',
  link:'M10 5H5v14h14v-5M14 4h6v6m0-6L10 14',
  edit:'m15 5 4 4M4 20l4.4-1.2L21 6.2 17.8 3 5.2 15.6 4 20Z',
  delete:'M4 6h16M6 6l1 15h10l1-15m-8 4v7m4-7v7M9 6V3h6v3',
  check:'m4 12 5 5L20 6',
  back:'M4 12h16M10 6l-6 6 6 6',
  copy:'M8 7h12v14H8zM4 16V3h12',
  flag:'M5 22V4c5-4 9 4 15 0v10c-6 4-10-4-15 0',
  eye:'M2 12C7 3 17 3 22 12 17 21 7 21 2 12Zm13 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0'
}

export function icon(key,size=20){
  return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${strokes[key]||''}"/></svg>`
}

export const brand = `<svg viewBox="0 0 48 42" aria-hidden="true" width="38" height="35">
  <path d="M2 7C15 7 23 11 29 21 30.5 12.4 36 7 46 3 39 8 35 14 34 21L43 20C35 22 33.6 26 29.8 30 20 16 12 12 2 7Z" fill="#165287"/>
  <path d="M4 22q7 0 10-2l5 5-10 2-5 0ZM3 32l17-4 4 5-11 2zM26 37l4-4 15-2-7 5Z" fill="#389793"/>
</svg>`

export const esc=value=>String(value??'').replace(/[&<>"']/g,a=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[a]))
