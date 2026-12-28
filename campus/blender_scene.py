"""Open the core glTF in Blender 4.5 and make a lit, self-contained .blend.

Use the optional bpy wheel in a separate Python 3.11 environment or run this
script with Blender in background mode. Nothing depends on the open UI file.
"""
import argparse
import json
import math
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

CAMPUS=Path(__file__).resolve().parent
DIST=CAMPUS.parent/'dist'
MATERIALS=CAMPUS/'interface/atlas/materials'


def shader(tree,kind,x,y,**values):
    node=tree.nodes.new('ShaderNode'+kind)
    node.location=x,y
    for k,v in values.items():
        if isinstance(v,bpy.types.NodeSocket):
            tree.links.new(v,node.inputs[k])
        else:node.inputs[k].default_value=v
    return node


def multiply(tree,a,b,x,y,factor=1.):
    mix=shader(tree,'MixRGB',x,y,Fac=factor)
    mix.blend_type='MULTIPLY'
    for slot,v in enumerate((a,b),1):
        if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,mix.inputs[slot])
        else:mix.inputs[slot].default_value=v
    return mix.outputs[0]


def tile_detail(mat,surface,brick):
    tree=mat.node_tree
    geo=shader(tree,'NewGeometry',-1630,-620)
    cross=shader(tree,'VectorMath',-1430,-570)
    cross.operation='CROSS_PRODUCT'
    tree.links.new(geo.outputs['Position'],cross.inputs[0])
    tree.links.new(geo.outputs['Normal'],cross.inputs[1])
    along=shader(tree,'SeparateXYZ',-1240,-570,Vector=cross.outputs[0])
    up=shader(tree,'SeparateXYZ',-1240,-750,Vector=geo.outputs['Position'])
    vec=shader(tree,'CombineXYZ',-1020,-570,X=along.outputs['Z'],Y=up.outputs['Z'])
    tile=shader(tree,'TexBrick',-805,-520,Vector=vec.outputs[0])
    tile.inputs['Color1'].default_value=(.807,.793,.752,1)
    tile.inputs['Color2'].default_value=(1,.986,.97,1)
    tile.inputs['Mortar'].default_value=(.318,.292,.227,1)
    tile.inputs['Scale'].default_value=1
    tile.inputs['Mortar Size'].default_value=.0026 if brick else .0036
    tile.inputs['Mortar Smooth'].default_value=.42
    tile.inputs['Brick Width'].default_value=.212 if brick else 1.18
    tile.inputs['Row Height'].default_value=.106 if brick else .736
    if not brick:tile.offset=0
    sock=surface.inputs['Base Color']
    if sock.links:
        color=multiply(tree,sock.links[0].from_socket,tile.outputs[0],-421,-238,.724)
        tree.links.new(color,sock)
    bump=shader(tree,'Bump',-362,-650,Height=tile.outputs['Fac'],Strength=.26,Distance=.005)
    bump.invert=True
    tree.links.new(bump.outputs['Normal'],surface.inputs['Normal'])


def finish():
    for material in bpy.data.materials:
        tree=material.node_tree
        if tree is None:continue
        name=material.name
        surface=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not surface:continue
        props=surface.inputs
        if name in ('brick','stone'):tile_detail(material,surface,name=='brick')
        if name=='water':
            # Glossy reflections across the modeled bank and a subtle
            # disturbance in world coordinates. No reflection photograph.
            props['Metallic'].default_value=.072
            props['Roughness'].default_value=.029
            props['IOR'].default_value=1.335
            props['Specular IOR Level'].default_value=.624
            geo=shader(tree,'NewGeometry',-1120,-412)
            noise=shader(tree,'TexNoise',-851,-385,Vector=geo.outputs['Position'],Scale=3.6,Detail=2.3)
            bump=shader(tree,'Bump',-477,-313,Height=noise.outputs['Fac'],Strength=.067,Distance=.022)
            tree.links.new(bump.outputs['Normal'],props['Normal'])
            color=props['Base Color']
            if color.links:
                c=multiply(tree,color.links[0].from_socket,(.121,.194,.219,1),-450,151)
                tree.links.new(c,color)
        if name=='glass':
            props['IOR'].default_value=1.49
            props['Metallic'].default_value=.47
            props['Roughness'].default_value=.093
            props['Coat Weight'].default_value=.69
            props['Coat Roughness'].default_value=.057
        if name=='balustrade':
            props['Roughness'].default_value=.089
            props['Metallic'].default_value=.21
        if name in ('leaves','forest','sprays','foliage','palm'):
            props['Roughness'].default_value=.836
            props['Specular IOR Level'].default_value=.16
            tint=props['Base Color']
            if tint.links:
                tree.links.new(tint.links[0].from_socket,props['Emission Color'])
                props['Emission Strength'].default_value=.27
        if name in ('asphalt','paving','timber','meadow'):
            tex=next((n for n in tree.nodes if n.type=='TEX_IMAGE'),None)
            if tex:
                bump=shader(tree,'Bump',-273,-687,Height=tex.outputs[0],Strength=.26,Distance=.009)
                tree.links.new(bump.outputs['Normal'],props['Normal'])


def environment(scene):
    world=bpy.data.worlds.new('Zhuhai daylight')
    world.use_nodes=True
    scene.world=world
    nodes=world.node_tree
    sky=bpy.data.images.load(str(MATERIALS/'cloud_layers.jpg'))
    sky.pack()
    env=shader(nodes,'TexEnvironment',-811,89)
    env.image=sky
    # Keep the outdoor fill soft and mildly cool even on shadowed facades.
    tint=shader(nodes,'MixRGB',-507,74,Fac=.32)
    tint.blend_type='MIX'
    nodes.links.new(env.outputs[0],tint.inputs[1])
    tint.inputs[2].default_value=(.24,.49,.93,1)
    bg=nodes.nodes.get('Background')
    nodes.links.new(tint.outputs[0],bg.inputs['Color'])
    bg.inputs['Strength'].default_value=1.07
    sun=bpy.data.lights.new('Afternoon sun','SUN')
    sun.energy=2.94
    sun.angle=math.radians(3.2)
    sun.color=(1.,.925,.792)
    obj=bpy.data.objects.new(sun.name,sun)
    obj.rotation_euler=Vector((-.56,.62,-.67)).to_track_quat('-Z','Y').to_euler()
    obj.location=(498,-371,432)
    scene.collection.objects.link(obj)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.28


def organize(scene,meta):
    collections={}
    def collection(key):
        if key not in collections:
            c=bpy.data.collections.new(key)
            scene.collection.children.link(c)
            collections[key]=c
        return collections[key]
    for obj in list(scene.objects):
        if obj.type=='EMPTY':
            obj.empty_display_size=.05
            obj.hide_select=True
        if obj.type=='CAMERA':
            key='Camera stations'
            station=obj.name.split(' · ')[-1]
            camera=meta['cameras'][station]
            obj.data.sensor_fit='VERTICAL'
            obj.data.lens=obj.data.sensor_height/(2*math.tan(math.radians(camera['view'][6])/2))
            obj.data.display_size=.28
            obj.data.passepartout_alpha=1
            obj['view_key']=station
        else:
            site=obj.get('site','')
            current=meta['sites'].get(site)
            if current:key=('Design · ' if current['status']=='design' else '')+current['district']
            elif site.startswith(('Grove_','Wood_','Borders')):key='Vegetation'
            elif site.startswith(('Lighting','Street','Furniture','Cycle_')):key='Street furniture'
            else:key='Ground and connections'
        for original in list(obj.users_collection):original.objects.unlink(obj)
        collection(key).objects.link(obj)
    authors=scene.get('source_sha256')
    if authors and authors!=meta['model']['sha256']:raise ValueError('Wrong release')
    scene['source_sha256']=meta['model']['sha256']
    scene['is_surveyed']=False
    scene['credit']='© OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright'
    scene['coordinates']='Local metres east and north of E758940 N2474080 in EPSG:32649. Z is model-relative.'
    intro=bpy.data.texts.new('Read me · BNBU')
    intro.write('BNBU Campus | Zhuhai\n\n')
    intro.write('Press Numpad 0 to see the current camera. F12 renders the selected camera.\n')
    intro.write('Use the Camera stations collection to choose another view. Select a camera and press Ctrl+Numpad 0.\n')
    intro.write('Use the Outliner to hide districts or find a site code. Meshes group parts by site and finish.\n')
    intro.write('The collection marked Design contains the proposed east gate and the separate new library.\n')
    intro.write('The older oval building beside the pond is IAS.\n\n')
    intro.write('Approximate exterior reconstruction. Windows and access points are visual estimates.\n')
    intro.write('No modelled face constitutes a surveyed pane. Do not rely on the model for site access.\n\n')
    intro.write(scene['coordinates']+'\n'+scene['credit']+'\n')
    intro.write('Terrain context from the ALOS-derived N22E113 elevation tile.\n')
    intro.write('Materials and sky from Poly Haven, CC0, https://polyhaven.com/license\n\n')
    for label,url,date,note in meta['sources'].values():
        intro.write(label+'\n'+url+'\n'+note+'\n\n')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active
            view.clip_end=9600
            view.overlay.show_overlays=False
            view.shading.color_type='VERTEX'
            view.shading.show_cavity=True
            view.shading.cavity_type='WORLD'
            view.region_3d.view_perspective='CAMERA'
            view.region_3d.view_camera_zoom=12
    bpy.ops.object.select_all(action='DESELECT')


def setup(scene,threads):
    scene.render.engine='CYCLES'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.threads_mode='FIXED'
    scene.render.threads=threads
    scene.cycles.samples=32
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=3
    scene.cycles.transparent_max_bounces=12
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.026
    scene.cycles.use_light_tree=False


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=DIST/'BNBU_Editable.glb')
    parser.add_argument('--output',type=Path,default=DIST/'BNBU.blend')
    parser.add_argument('--render',nargs='*',default=[])
    parser.add_argument('--size',default='1280x720')
    parser.add_argument('--samples',type=int,default=12)
    parser.add_argument('--threads',type=int,default=8)
    parser.add_argument('--reopen',action='store_true')
    options=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    meta=json.loads((CAMPUS/'generated/campus.json').read_bytes())
    start=time.monotonic()
    if options.reopen:
        bpy.ops.wm.open_mainfile(filepath=str(options.output.resolve()))
        scene=bpy.context.scene
        if scene['source_sha256']!=meta['model']['sha256']: raise ValueError('Outdated .blend. Regenerate from current glTF.')
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        prefs=bpy.context.preferences
        prefs.edit.use_global_undo=False
        prefs.filepaths.save_version=0
        with options.source.open('rb') as fh:
            head=fh.read(20)
            gltf=json.loads(fh.read(int.from_bytes(head[12:16],'little')))
        if gltf['asset']['extras']['source_sha256']!=meta['model']['sha256']:
            raise ValueError('Run export_editable.py to update the glTF first')
        if bpy.ops.import_scene.gltf(filepath=str(options.source.resolve()),import_shading='FLAT')!={'FINISHED'}:
            raise RuntimeError('glTF import failed')
        scene=bpy.context.scene
        setup(scene,options.threads)
        organize(scene,meta)
        finish()
        environment(scene)
        scene.camera=scene.objects['View · lake']
        scene.render.filepath='//renders/BNBU_'
        for im in bpy.data.images:
            if im.source=='FILE' and not im.packed_file:im.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(options.output.resolve()),check_existing=False,compress=True)
    meshes=[o for o in scene.objects if o.type=='MESH']
    groups={o.get('site') for o in meshes}
    if not set(meta['sites'])<=groups:raise ValueError('A site is missing from the edited model')
    if any(im.source=='FILE' and not im.packed_file for im in bpy.data.images):
        raise ValueError('Unpacked images')
    print('Reopened' if options.reopen else 'Created',len(meshes),'meshes in',round(time.monotonic()-start,2),'s',flush=True)
    if options.render:
        target=DIST/'qa/exterior/cycles'
        target.mkdir(parents=True,exist_ok=True)
        scene.cycles.samples=options.samples
        scene.render.threads=options.threads
        scene.render.resolution_x,scene.render.resolution_y=map(int,options.size.split('x'))
        for station in options.render:
            scene.camera=scene.objects['View · '+station]
            scene.render.filepath=str(target/(station+'.png'))
            bpy.ops.render.render(write_still=True)
            print('Rendered',station,round(time.monotonic()-start,2),'s',flush=True)

if __name__=='__main__':main()
