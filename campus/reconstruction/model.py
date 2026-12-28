"""Small metric scene builder. Local coordinates throughout are east, north, up."""
from collections import defaultdict
from functools import lru_cache
import json
import math
import random
import struct

import numpy as np
import shapely
from shapely.geometry import Point, Polygon
from .catalogue import parts, VERSION, OSM, SOURCES, BASE, site_data

TAU = math.tau
sin,cos,atan2,hypot = math.sin,math.cos,math.atan2,math.hypot

def shift(p, a, u, v=0):
    return (p[0]+cos(a)*u-sin(a)*v,p[1]+sin(a)*u+cos(a)*v)

def edges(p):
    # CCW perimeter, CW holes. The outward direction is always local -Y.
    for r in (p.exterior,*p.interiors):
        coords = list(r.coords)
        for q,b in zip(coords,coords[1:]):
            x,y=b[0]-q[0],b[1]-q[1]
            if hypot(x,y)>.005:
                yield q,atan2(y,x),hypot(x,y)

def rectangle(p):
    coords = list(p.minimum_rotated_rectangle.exterior.coords)
    x,y = p.minimum_rotated_rectangle.centroid.coords[0]
    pair = max(zip(coords,coords[1:]),key=lambda v:math.dist(*v))
    a=atan2(pair[1][1]-pair[0][1],pair[1][0]-pair[0][0])%math.pi
    length=math.dist(*pair)
    return (x,y),a,length,p.minimum_rotated_rectangle.area/length

def path_points(line, pitch, inset=0):
    available=line.length-2*inset
    if available<=0: return
    n=max(1,round(available/pitch))
    for j in range(n+1):
        d=inset+available*j/n
        p=line.interpolate(d)
        q=line.interpolate(min(d+.15,line.length))
        r=line.interpolate(max(d-.15,0))
        yield (p.x,p.y),atan2(q.y-r.y,q.x-r.x)

@lru_cache(None)
def linear(color):
    return tuple(round((v/255/12.92 if v<11 else ((v/255+.055)/1.055)**2.4),5) for v in bytes.fromhex(color))

def shade(color,ratio):
    return ''.join('%02x'%min(255,max(0,round(i*ratio))) for i in bytes.fromhex(color))

def quat(a, pitch=0):
    c,s=cos(a*.5),sin(a*.5)
    k,t=cos(.5*pitch),sin(.5*pitch)
    return (s*t,-c*t,s*k,c*k)

class World:
    def __init__(self):
        self.sites=site_data()
        self.key="Site"
        self.instances=defaultdict(list)
        self.faces=defaultdict(list)
        self.rng=random.Random(20261227)
        self.labels=[]
        self.stats=defaultdict(lambda:defaultdict(int))
        self.ground=[]
        self.trees=[]
        self.solids=[]
        self.water=[]
        self.heights=[]
        self.cameras={}
        self.access={}
        self.portals={}
        self.ambient=[]
        self.paths=[]
        self.meta={k:v for k,(_,v,_) in self.sites.items()}
        for key,(models,info,p) in self.sites.items():
            for poly,b,t,n,role in models:
                assert poly.is_valid and poly.area>.001 and n>0 and t>b>=0,(key,role)
            assert all(i in SOURCES for i in info["sources"])
        assert {r['id'] for r in BASE['buildings']} <= {v['alias'] or k for k,v in self.meta.items()}
        assert OSM['epsg']==32649 and OSM['origin']==BASE['crs']['local_origin_utm49n']
        assert abs(self.meta['T1']['area']-2012.4)<1
        assert self.meta['IAS']['xyz'][1]+500<self.meta['N-LRC']['xyz'][1]

    def use(self,key):
        self.key=key

    def item(self,form,p,z,w,d,h,color,a=0,kind='surface',lod=0,pitch=0):
        if min(w,d,h)<.001:return
        self.instances[self.key,kind,lod,form].append((p[0],p[1],z,*quat(a,pitch),w,d,h,*linear(color)))
        self.stats[self.key][kind]+=1

    def box(self,p,z,w,d,h,color,a=0,kind='surface',lod=0):
        self.item('box',p,z,w,d,h,color,a,kind,lod)

    def pole(self,p,b,t,r,color,kind='surface',lod=0):
        self.item('round',p,(b+t)/2,2*r,2*r,t-b,color,0,kind,lod)

    def bar(self,p,q,w,h,color,kind='surface',lod=0):
        x,y,z=(q[i]-p[i] for i in range(3))
        self.item('box',((p[0]+q[0])/2,(p[1]+q[1])/2),(p[2]+q[2])/2,hypot(x,y,z),w,h,
                  color,atan2(y,x),kind,lod,atan2(z,hypot(x,y)))

    def face(self,vertices,color,kind='surface',lod=0):
        if len(vertices)==4:
            vertices=[vertices[i] for i in (0,1,2,2,3,0)]
        self.faces[self.key,kind,lod].append((vertices,linear(color)))
        self.stats[self.key][kind]+=1

    def gradient(self,vertices,colors,kind):
        """Different linear RGB values at each vertex, e.g. continuous ground cover."""
        positions=np.asarray(vertices,dtype=float).reshape(-1,3)
        rgb=np.asarray(colors,dtype=float).reshape(-1,3)
        if positions.shape!=rgb.shape:raise ValueError('A color is required at each vertex')
        self.faces[self.key,kind,0].append((positions,rgb))
        self.stats[self.key][kind]+=len(positions)//3

    def slab(self,geom,b,t,color,kind='surface',lod=0,bottom=True):
        for p in parts(geom):
            triangles = shapely.constrained_delaunay_triangles(p)
            points=shapely.get_coordinates(shapely.orient_polygons(triangles))
            if len(points)==0:continue
            pts=points.reshape((-1,4,2))[:,:3].reshape((-1,2))
            self.face(np.column_stack((pts,np.full(len(pts),t))),color,kind,lod)
            if t<=b: continue
            if bottom:
                self.face(np.column_stack((pts[::-1],np.full(len(pts),b))),color,kind,lod)
            for ring in [p.exterior,*p.interiors]:
                coords=np.asarray(ring.coords)
                v=np.empty((len(coords)-1,6,3))
                v[:,[0,4,5],:2]=coords[:-1,None,:]
                v[:,[1,2,3],:2]=coords[1:,None,:]
                v[:,:,2]=[b,b,t,t,t,b]
                self.face(v.reshape((-1,3)),color,kind,lod)

    def rim(self,g,b,t,w,color,kind='surface',lod=0):
        if g.is_empty:return
        inner=g.buffer(-w,join_style=2,mitre_limit=2)
        self.slab(g.difference(inner),b,t,color,kind,lod)

    def sign(self,p,z,a,text,w,h,color='f5f4eb',bg=None):
        self.labels.append([self.key,*[round(v,4) for v in (*p,z,a,w,h)],text,color,bg])

    def document(self):
        return dict(version=VERSION, trees=self.trees, sites=self.meta, sources=SOURCES, places=OSM['places'], labels=self.labels, stats=self.stats,
                    cameras=self.cameras, ground=self.ground, paths=self.paths, water=self.water,
                    solids=self.solids, credit=OSM['credit'], license=OSM['attribution'],
                    spatialReference=dict(epsg=32649,origin=OSM['origin'],axes="east north up",heights="relative"),
                    coverage=dict(legacy=41,sites=len(self.sites),measuredPanes=0,
                                  status={s:sum(i["status"]==s for i in self.meta.values())
                                          for s in ("design","developing","inferred","mapped")}))

def geometry(form):
    if form=='box':
        cube=np.array([[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],
                       [-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]])
        return cube[np.array([[f[i] for i in (0,1,2,2,3,0)] for f in
                          [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])].reshape((-1,3))
    if form=='round':
        v=[]
        for i in range(10):
            p,q=[(.5*cos(a*TAU/10),.5*sin(a*TAU/10)) for a in (i,i+1)]
            l,h=(*p,-.5),(*p,.5)
            m,n=(*q,-.5),(*q,.5)
            v.extend([l,m,n,n,h,l,h,n,(0,0,.5),m,l,(0,0,-.5)])
        return np.asarray(v)
    from .trees import specimen
    return specimen(form)

def normals(vertices):
    tri=np.asarray(vertices,dtype=np.float32).reshape(-1,3,3)
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    lengths=np.linalg.norm(n,axis=1)
    ok=lengths>1e-8
    return tri[ok].reshape(-1,3),np.repeat(n[ok]/lengths[ok,None],3,axis=0),np.repeat(ok,3)

class BinaryScene:
    """glTF 2.0. GPU instancing keeps each railing or mullion independently dimensioned."""
    def __init__(self):
        self.data=bytearray()
        self.doc=dict(asset=dict(version='2.0',generator='BNBU campus exterior',
                                 copyright='Outdoor map data © OpenStreetMap contributors · ODbL'),
                      scene=0,scenes=[dict(nodes=[0])],
                      nodes=[dict(name='BNBU',rotation=[-math.sqrt(.5),0,0,math.sqrt(.5)],children=[])],
                      meshes=[],materials=[],accessors=[],bufferViews=[],
                      extensionsUsed=['EXT_mesh_gpu_instancing'],extensionsRequired=['EXT_mesh_gpu_instancing'])
        self.templates={}
        self.materials={}

    def add(self,table,obj):
        i=len(self.doc[table])
        self.doc[table].append(obj)
        return i

    def attr(self,array):
        a=np.ascontiguousarray(array,dtype='<f4')
        if not len(a) or not np.isfinite(a).all(): raise ValueError("Empty or non-finite accessor")
        view=self.add('bufferViews',dict(buffer=0,byteOffset=len(self.data),byteLength=a.nbytes,target=34962))
        self.data.extend(a.tobytes())
        return self.add('accessors',dict(bufferView=view,componentType=5126,count=len(a),
                                         type='VEC'+str(a.shape[1]),min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist()))

    def mesh(self,kind,vertices,colors=None,smooth=False):
        p,n,ok=normals(vertices)
        if not len(p): return None
        if smooth:
            # Keep the lighting continuous across adjacent elevation cells.
            indices=np.unique(p,axis=0,return_inverse=True)[1].ravel()
            means=np.zeros((indices.max()+1,3),dtype=np.float64)
            np.add.at(means,indices,n)
            means/=np.maximum(1e-9,np.linalg.norm(means,axis=1,keepdims=True))
            n=means[indices]
        attrs=dict(POSITION=self.attr(p),NORMAL=self.attr(n))
        if colors is not None: attrs['COLOR_0']=self.attr(colors[ok])
        if kind not in self.materials:
            shiny=kind in ('glass','water','solar')
            mat=dict(name=kind,doubleSided=kind in ('leaves','palm','sprays','foliage','fabric','forest'),
                     pbrMetallicRoughness=dict(roughnessFactor=.2 if shiny else .84,
                                                metallicFactor=.24 if shiny else .0))
            self.materials[kind]=self.add('materials',mat)
        return self.add('meshes',dict(primitives=[dict(attributes=attrs,material=self.materials[kind])]))

    def node(self,key,kind,lod,mesh,**kw):
        if mesh is None:return
        node=dict(mesh=mesh,name=f"{key}_{kind}_{len(self.doc['nodes'])}",
                  extras=dict(site=key,finish=kind,lod=lod,scene_version=VERSION,
                              is_surveyed=False,bird_glass_denominator=False),**kw)
        self.doc['nodes'][0]['children'].append(self.add('nodes',node))

    def write(self,world,path):
        for (key,kind,lod),pieces in world.faces.items():
            points=np.vstack([p for p,_ in pieces])
            if len(pieces)==1 and isinstance(pieces[0][1],np.ndarray):
                colors=pieces[0][1]
            else:
                colors=np.vstack([np.broadcast_to(c,(len(p),3)) for p,c in pieces])
            self.node(key,kind,lod,self.mesh(kind,points,colors,key in ('Landscape','Horizon') and kind=='meadow'))
        for (key,kind,lod,form),entries in world.instances.items():
            if (form,kind) not in self.templates:
                self.templates[form,kind]=self.mesh(kind,geometry(form))
            a=np.asarray(entries)
            attrs=dict(TRANSLATION=self.attr(a[:,:3]),ROTATION=self.attr(a[:,3:7]),
                       SCALE=self.attr(a[:,7:10]),_COLOR_0=self.attr(a[:,10:13]))
            self.node(key,kind,lod,self.templates[form,kind],extensions=dict(EXT_mesh_gpu_instancing=dict(attributes=attrs)))
        self.doc['buffers']=[dict(byteLength=len(self.data))]
        head=json.dumps(self.doc,ensure_ascii=False,separators=(',',':')).encode()
        head+=b' '*(-len(head)%4)
        with path.open('wb') as f:
            f.write(struct.pack('<4sIIII',b'glTF',2,28+len(head)+len(self.data),len(head),0x4e4f534a))
            f.write(head)
            f.write(struct.pack('<II',len(self.data),0x004e4942))
            f.write(self.data)
