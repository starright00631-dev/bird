// Export the same generated lettering and cut-out materials that the
// real-time viewer uses, without depending on GPU support or a web server.
import {branch,crown,signTextures} from './textures.js'

window.bakeCampusSheets=async ({labels,leaves,opacity})=>{
  const load=async src=>{
    const image=new Image()
    image.src=src
    await image.decode()
    return image
  }
  const lettering=signTextures({labels})
  const canvas=lettering.material.uniforms.lettering.value.image
  const jpgs=await Promise.all([load(leaves),load(opacity)])
  const attr=k=>Array.from(lettering.geometry.getAttribute(k).array)
  return {
    sheets:{letters:canvas.toDataURL(),crown:crown().toDataURL(),branch:branch(...jpgs).toDataURL()},
    position:attr('position'),uv:attr('uv'),color:attr('color')
  }
}
