"""Build a core glTF 2.0 asset for Blender, DCC tools and general viewers.

Read the release GLB, so a different build cannot silently move authored
bays. Flatten instancing into indexed, colored triangles in bounded batches.
Preserve site and material identities, signage, model coordinates and views.
No glTF extension is needed. GPU reflection passes remain in the viewer.
"""
from __future__ import annotations

import argparse
import base64
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import time

import numpy as np
from scipy.spatial.transform import Rotation
from playwright.sync_api import sync_playwright

from reconstruction.catalogue import CAMPUS

ATLAS=CAMPUS/'interface/atlas'
MATERIALS=ATLAS/'materials'
DEFAULT=CAMPUS.parent/'dist/BNBU_Editable.glb'
INST='EXT_mesh_gpu_instancing'


def sheets(doc,channel):
    script=subprocess.run(['node','-e',
        "require('esbuild').buildSync({entryPoints:['atlas/exchange.js'],bundle:true,"
        "format:'iife',platform:'browser',minify:true,target:'es2020',write:false})"
        ".outputFiles.forEach(x=>process.stdout.write(x.contents))"],
        cwd=ATLAS.parent,check=True,stdout=subprocess.PIPE).stdout.decode('utf8')
    def url(name):
        return 'data:image/jpeg;base64,'+base64.b64encode((MATERIALS/name).read_bytes()).decode()
    with sync_playwright() as pw:
        app=pw.chromium.launch(channel=channel,headless=True)
        page=app.new_page(offline=True)
        page.add_script_tag(content=script)
        result=page.evaluate('input=>window.bakeCampusSheets(input)',dict(
            labels=doc["labels"],leaves=url('island_tree_01_leaves_diff_1k.jpg'),
            opacity=url('island_tree_01_leaves_alpha_1k.jpg')))
        app.close()
    return result


class Source:
    def __init__(self,root):
        self.meta=json.loads((root/'campus.json').read_bytes())
        self.data=(root/self.meta['model']['file']).read_bytes()
        if hashlib.sha256(self.data).hexdigest()!=self.meta['model']['sha256']:
            raise ValueError('Release GLB and site catalogue are out of sync')
        length=struct.unpack_from('<I',self.data,12)[0]
        self.doc=json.loads(self.data[20:20+length])
        self.start=28+length

    def array(self,i):
        a=self.doc['accessors'][i]
        view=self.doc['bufferViews'][a['bufferView']]
        size=int(a['type'][-1])
        return np.frombuffer(self.data,offset=self.start+view.get('byteOffset',0),
                    count=a['count']*size,dtype='<f4').reshape(-1,size)


def cards():
    # A compact, crossed crown with an upward face for the distant hills.
    result=[]
    for i in range(6):
        a=i*math.pi/5
        tilt=(.08 if i==5 else 1.28+.57*(i%2))
        dx=np.array([math.cos(a),math.sin(a),0])*.649
        dy=np.array([-math.sin(a)*math.cos(tilt),math.cos(a)*math.cos(tilt),
                     math.sin(tilt)])*.636
        result.extend([-dx-dy,dx-dy,dx+dy,dx+dy,-dx+dy,-dx-dy])
    return np.array(result,dtype=np.float32)


TEXTURES={'meadow':('leafy_grass_diff_1k.jpg',3.45,3.4),
          'paving':('pavement_04_diff_1k.jpg',4.278,3.53),
          'asphalt':('clean_asphalt_diff_1k.jpg',5.26,3.8),
          'timber':('brown_planks_08_diff_1k.jpg',3.64,2.88),
          'stone':('concrete_wall_007_diff_1k.jpg',5.,2.43)}
PLANTS={'leaves':'crown','forest':'crown','sprays':'branch'}
CORNERS=np.array([[0,1],[1,1],[1,0],[1,0],[0,0],[0,1]],dtype=np.float32)


def indexed(vertices,normal,finish,custom_uv=None):
    """Weld shared corners within one template. Different UV seams stay split."""
    if custom_uv is not None:uv=custom_uv
    elif finish in PLANTS:
        uv=np.tile(CORNERS,(len(vertices)//6,1))
    elif finish in TEXTURES and finish in ('stone','timber'):
        # Only split corners if the projection actually changes.
        uv=np.eye(3,dtype=np.float32)[np.argmax(np.abs(normal),axis=1)]
    else:uv=None
    combined=np.column_stack((vertices,uv)) if uv is not None else vertices
    _,unique,inverse=np.unique(combined,axis=0,return_index=True,return_inverse=True)
    return vertices[unique],normal[unique],uv[unique] if uv is not None else None,inverse.reshape(-1)


def local_uv(points,normals,finish):
    # Keep the projection coherent across contiguous triangles.
    u,v=points[:,0],points[:,1]
    if finish in ('stone','timber'):
        top=np.abs(normals[:,2])>.7
        a=points[:,0]*normals[:,1]-points[:,1]*normals[:,0]
        u,v=np.where(top,u,a),np.where(top,v,points[:,2])
    return np.column_stack((u,-v))/TEXTURES[finish][1]


def encode_rgb(a):
    color=np.clip(a,0,1)
    unorm=np.full((len(a),4),255,np.uint8)
    unorm[:,:3]=np.round(color*255).astype(np.uint8)
    return unorm


class Exchange:
    def __init__(self,source,baked,full):
        self.source,self.full=source,full
        self.payload=bytearray()
        self.meta=source.meta
        root=source.doc['nodes'][0]
        self.doc=dict(asset=dict(version='2.0',generator='BNBU exterior · editable',
                       copyright=source.doc['asset']['copyright'],
                       extras=dict(source_sha256=self.meta['model']['sha256'],
                           reference=self.meta['spatialReference'],fullVegetation=full,
                           is_surveyed=False,bird_glass_denominator=False,
                           attribution='https://www.openstreetmap.org/copyright')),
                       scene=0,scenes=[dict(name='BNBU · Zhuhai',nodes=[0])],
                       nodes=[dict(name='BNBU',rotation=root['rotation'],children=[])],
                       meshes=[],materials=[],accessors=[],bufferViews=[],cameras=[],
                       textures=[],images=[])
        self.groups={}
        self.mats={}
        self.tex={}
        self.sheets={k:base64.b64decode(v.partition(',')[2]) for k,v in baked['sheets'].items()}
        self.baked=baked
        self.templates={}
        self.triangles=0
        self.vertices=0
        self.part_count=defaultdict(int)

    def add(self,table,obj):
        self.doc[table].append(obj)
        return len(self.doc[table])-1

    def view(self,raw,target=None):
        spec=dict(byteLength=len(raw),byteOffset=len(self.payload),buffer=0)
        if target:spec['target']=target
        self.payload.extend(raw)
        self.payload.extend(b'\0'*(-len(self.payload)%4))
        return self.add('bufferViews',spec)

    def accessor(self,array,kind):
        index=kind=='indices'
        if index:
            dtype='<u2' if array.max()<65535 else '<u4'
        elif kind=='COLOR_0':
            dtype='u1'
            array=encode_rgb(array)
        else:dtype='<f4'
        a=np.ascontiguousarray(array,dtype=dtype)
        if not index and not np.isfinite(a).all():raise ValueError('Non-finite vertices')
        view=self.view(a.tobytes(),34963 if index else 34962)
        spec=dict(bufferView=view,componentType={'<u2':5123,'<u4':5125,'<f4':5126,'u1':5121}[dtype],
                  count=len(a),type='SCALAR' if index else 'VEC'+str(a.shape[1]))
        if dtype=='u1':spec['normalized']=True
        if kind=='POSITION':spec.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        return self.add('accessors',spec)

    def image(self,key):
        if key not in self.tex:
            raw=self.sheets.get(key)
            if raw is None:raw=(MATERIALS/key).read_bytes()
            mime='image/png' if raw.startswith(b'\x89PNG') else 'image/jpeg'
            i=self.add('images',dict(bufferView=self.view(raw),mimeType=mime,name=key))
            self.tex[key]=self.add('textures',dict(source=i))
        return self.tex[key]

    def material(self,kind):
        if kind in self.mats:return self.mats[kind]
        if kind in PLANTS:key=PLANTS[kind]
        elif kind=='lettering':key='letters'
        elif kind in TEXTURES:key=TEXTURES[kind][0]
        else:key=None
        rough,metal={
            'water':(.089,.31),'glass':(.131,.46),'metal':(.34,.38),'bronze':(.31,.58),
            'solar':(.19,.41),'balustrade':(.18,.18),'screen':(.55,.11)
        }.get(kind,(.86,0))
        pbr=dict(roughnessFactor=rough,metallicFactor=metal)
        if key:pbr['baseColorTexture']=dict(index=self.image(key))
        spec=dict(name=kind,pbrMetallicRoughness=pbr,
                  doubleSided=kind in ('leaves','sprays','palm','foliage','fabric','forest','water','balustrade'))
        if kind in PLANTS or kind=='lettering':
            spec.update(alphaMode='MASK',alphaCutoff=.23 if kind in PLANTS else .35)
        if kind=='balustrade':
            spec.update(alphaMode='BLEND')
            pbr['baseColorFactor']=[1,1,1,.48]
        if kind=='lamp':spec['emissiveFactor']=[.925,.642,.281]
        self.mats[kind]=self.add('materials',spec)
        return self.mats[kind]

    def group(self,site):
        if site not in self.groups:
            meta=self.meta['sites'].get(site)
            name=site+' · '+meta['en'] if meta else site
            e=dict(site=site,is_surveyed=False,bird_glass_denominator=False)
            if meta:e.update(status=meta['status'],name_zh=meta['name'],sources=meta['sources'])
            self.groups[site]=self.add('nodes',dict(name=name,extras=e,children=[]))
            self.doc['nodes'][0]['children'].append(self.groups[site])
        return self.doc['nodes'][self.groups[site]]['children']

    def primitive(self,extra,points,colors,idx=None,uv=None):
        site,kind=extra['site'],extra['finish']
        if kind in TEXTURES:
            colors=colors*TEXTURES[kind][2]
        elif kind in PLANTS:colors=colors*(2.87 if kind!='sprays' else 2.3)
        attrs={'POSITION':self.accessor(points,'POSITION'),'COLOR_0':self.accessor(colors,'COLOR_0')}
        if uv is not None:attrs['TEXCOORD_0']=self.accessor(uv,'TEXCOORD_0')
        primitive=dict(material=self.material(kind),attributes=attrs)
        if idx is not None:
            primitive['indices']=self.accessor(idx,'indices')
        self.triangles+=(len(idx) if idx is not None else len(points))//3
        self.vertices+=len(points)
        self.part_count[site,kind]+=1
        name=f'{site} · {kind} · {self.part_count[site,kind]:02d}'
        # glTF specifies flat, per-triangle normals for meshes without
        # NORMAL. A box can then have eight editable corners instead of 24.
        mesh=self.add('meshes',dict(name=name,primitives=[primitive]))
        self.group(site).append(self.add('nodes',dict(mesh=mesh,name=name,extras=extra)))

    def batch(self,node):
        extra=node['extras']
        kind=extra['finish']
        mesh_id=node['mesh']
        source=self.source
        m=source.doc['meshes'][mesh_id]['primitives'][0]['attributes']
        p,n=[source.array(m[key]) for key in ('POSITION','NORMAL')]
        if INST not in node.get('extensions',{}):
            uv=local_uv(p,n,kind) if kind in TEXTURES else None
            self.primitive(extra,p,source.array(m['COLOR_0']),uv=uv)
            return
        if not self.full:
            # Preserve buildings, paths, water, palm foliage and every trunk
            # position. Suppress individual twig sprites in the smaller file.
            if kind=='sprays' or kind=='bark' and len(p)>120:return
            if kind=='forest':
                p=cards()
                n=np.zeros_like(p)
            if kind=='leaves' and len(p)>200:
                p=p.reshape(-1,6,3)[::2].reshape(-1,3)
                n=np.zeros_like(p)
        if mesh_id not in self.templates:
            self.templates[mesh_id]=indexed(p,n,kind)
        positions,normals,coords,indices=self.templates[mesh_id]
        count=len(positions)
        spec=node['extensions'][INST]['attributes']
        tr,rotation,scale,tint=[source.array(spec[k]) for k in ('TRANSLATION','ROTATION','SCALE','_COLOR_0')]
        limit=max(1,65532//count)
        for first in range(0,len(tr),limit):
            sl=slice(first,first+limit)
            k=len(tr[sl])
            matrices=Rotation.from_quat(rotation[sl]).as_matrix().astype(np.float32)
            rotated=np.swapaxes(matrices,1,2)
            v=positions[None,:,:]*scale[sl,None,:]
            points=((v@rotated)+tr[sl,None,:]).reshape(-1,3)
            colors=np.repeat(tint[sl],count,axis=0)
            uv=None
            if kind in PLANTS:
                uv=np.tile(coords,(k,1))
            elif kind in TEXTURES:
                face=(normals@rotated).reshape(-1,3)
                uv=local_uv(points,face,kind)
            idx=(indices[None,:]+np.arange(k).reshape(-1,1)*count).reshape(-1)
            self.primitive({**extra,'components':k},points,colors,idx,uv)

    def signage(self):
        p=np.asarray(self.baked['position']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
        srgb=np.asarray(self.baked['color']).reshape(-1,3)
        c=np.where(srgb<.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
        uv=np.asarray(self.baked['uv']).reshape(-1,2)
        uv[:,1]=1-uv[:,1]
        # The browser draws the lettering with a depth offset. Push it a
        # centimetre in the outward direction to avoid coplanar triangles.
        entries=defaultdict(list)
        for i,(site,x,y,z,a,*_) in enumerate(self.meta['labels']):
            p[6*i:6*i+6]+=[.011*math.sin(a),-.011*math.cos(a),0.]
            entries[site].extend(range(i*6,i*6+6))
        for site,ix in entries.items():
            extra=dict(site=site,finish='lettering',is_surveyed=False,bird_glass_denominator=False)
            self.primitive(extra,p[ix],c[ix],uv=uv[ix])

    def camera(self,key,info):
        x,y,z,u,v,h,fov=info['view']
        forward=np.array([u-x,v-y,h-z],dtype=float)
        forward/=np.linalg.norm(forward)
        right=np.cross(forward,[0.,0.,1.])
        right/=np.linalg.norm(right)
        up=np.cross(right,forward)
        basis=np.column_stack([right,up,-forward])
        rot=Rotation.from_matrix(basis).as_quat().tolist()
        camera=self.add("cameras",dict(name=info['en'],type='perspective',
                   perspective=dict(yfov=math.radians(fov),znear=.14,zfar=9600.)))
        self.group('Camera stations').append(self.add("nodes",dict(name='View · '+key,
                  translation=[x,y,z],rotation=rot,camera=camera)))

    def write(self,path):
        for n in self.source.doc['nodes'][1:]:self.batch(n)
        self.signage()
        for k,c in self.meta['cameras'].items():self.camera(k,c)
        self.doc['buffers']=[dict(byteLength=len(self.payload))]
        header=json.dumps(self.doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
        header+=b' '*(-len(header)%4)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('wb') as f:
            f.write(struct.pack('<4sIIII',b'glTF',2,28+len(header)+len(self.payload),len(header),0x4e4f534a))
            f.write(header)
            f.write(struct.pack('<II',len(self.payload),0x004e4942))
            f.write(self.payload)
        print(f'{path.name} · {path.stat().st_size:,} bytes · {self.triangles:,} triangles · {len(self.doc["meshes"]):,} meshes')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=CAMPUS/'generated')
    parser.add_argument('--output',type=Path,default=DEFAULT)
    parser.add_argument('--channel',help='Use an installed Chrome or Edge channel for the label atlas.')
    parser.add_argument('--full-plants',action='store_true',help='Retain every twig and distant leaf card.')
    args=parser.parse_args()
    start=time.monotonic()
    source=Source(args.input)
    scene=Exchange(source,sheets(source.meta,args.channel),args.full_plants)
    scene.write(args.output)
    print(f'Elapsed {time.monotonic()-start:.1f}s')

if __name__=='__main__':main()
