// The same build can be opened via file:// and under a Pages subdirectory.
// Decode the larger assets once and release each encoded copy as we go.
function take(id){
  const el=document.getElementById('asset-'+id)
  if(!el)throw new Error('Missing asset '+id)
  const txt=el.textContent.trim()
  el.remove()
  return txt
}

async function inflate(id){
  const encoded=take(id)
  const binary=Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) :
    Uint8Array.from(atob(encoded), s=>s.charCodeAt(0))
  const stream=new Blob([binary]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).arrayBuffer()
}

export function galleryAssets(){
  return {directory:JSON.parse(take('directory')),preview:JSON.parse(take('views'))}
}

export async function unpack(){
  if(!globalThis.DecompressionStream)throw new Error('gzip')
  const [meta,model]=await Promise.all([inflate('campus'),inflate('exterior')])
  const data=JSON.parse(new TextDecoder().decode(meta))
  if(model.byteLength!==data.model.bytes)throw new Error('Damaged GLB')
  const urlFor=key=>'data:image/jpeg;base64,'+take(key)
  const photos=JSON.parse(take('photographs'))
  for(const [id,photo] of Object.entries(photos))photo.src=urlFor('photo-'+id)
  return {data,model,urlFor,photos}
}
