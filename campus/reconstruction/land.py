"""Outdoor surface, water, street and pedestrian geometry in local metres."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import math

import numpy as np
from pyproj import Transformer
import shapely
from shapely.geometry import Polygon, Point, LineString, box
from .catalogue import BASE, WAYS, shape, way, parts
from .trails import TRAILS, paths
from .model import shift, path_points, edges, rectangle, sin, cos, atan2, TAU, shade

def outline(p):
    return [[round(x,2),round(y,2)] for x,y in p.exterior.coords]

def terrain(w,tile):
    # Use the same ALOS-derived reference as v67. Flatten building and road
    # approaches so tree crowns and roofs in the DSM do not become hills.
    with ZipFile(tile) as z:
        grid=np.frombuffer(z.read('N22E113.hgt'),dtype='>i2').reshape(3601,3601)
    u,v=np.meshgrid(np.arange(-3100,3101,32),np.arange(-2550,3751,32))
    lon,lat=Transformer.from_crs(32649,4326,always_xy=True).transform(u+758940,v+2474080)
    heights=grid[np.rint((23-lat)*3600).astype(int),np.rint((lon-113)*3600).astype(int)].astype(float)
    heights[heights<0]=0
    # A smoothed hillside backdrop is distinct from the untouched v67 observation.
    height=(4*heights+sum(np.roll(heights,s,axis=a) for a in (0,1) for s in (-1,1)))/8
    # Preserve relief between the two districts and immediately behind Arts
    # Hill instead of flattening a convex envelope around the outer roads.
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    area=shapely.union_all([w.base,w.lakes,w.courts,w.roads,w.paving,w.villas,
                             box(-196,-237,360,167),box(-497,729,-229,1010),way(1203055396)])
    mask=area.simplify(1.6).buffer(28,quad_segs=2)
    shapely.prepare(mask)
    dist=distance_transform_edt(~shapely.contains_xy(mask,u,v))*32
    fade=np.clip((dist-11)/54,0,1)
    z=np.maximum(0,gaussian_filter(height,.69)-26)*fade**1.5-.065
    w.surface=(u,v,z)
    w.metaTerrain=dict(source="https://terrain.ardupilot.org/SRTM1/N22E113.hgt.zip",
                       sha256=hashlib.sha256(Path(tile).read_bytes()).hexdigest(),
                       cell=32,range_m=[round(z.min(),2),round(z.max(),2)],
                       interpretation="ALOS DSM smoothed outside the campus. Interior grade modeled on a shared relative base.")
    w.use('Landscape')
    def faces(p):
        return np.stack((p[:-1,:-1],p[:-1,1:],p[1:,1:],p[1:,1:],p[1:,:-1],p[:-1,:-1]),axis=2)
    # Smooth the transition between lawns and wooded hills at vertices, so
    # oblique views never show the source DEM as square tiles on the ground.
    from .model import linear
    near=gaussian_filter(np.clip((dist+z*.32)/101.,0,1),.86)[...,None]
    h=np.clip(z/84,0,1)[...,None]
    town=np.array(linear('98ac6d'))
    hill=np.array(linear('436d42'))*(1-h)+np.array(linear('365f3b'))*h
    shade=np.random.default_rng(64582).uniform(.863,1.092,near.shape)
    field=(town*(1-near)+hill*near)*shade
    w.gradient(faces(np.stack((u,v,z),axis=-1)),faces(field),'meadow')
    from .horizon import horizon
    horizon(w,grid,field)
    w.use('Landscape')
    w.ground=[int(u.min()),int(v.min()),32,z.round(2).tolist()]
    paths(w)

def prepare(w):
    w.base=shapely.union_all([p for _,_,p in w.sites.values()])
    w.lakes=shapely.union_all([shape(p["rings"]) for p in BASE["waters"]]+[way(1378319853)])
    w.grass=shape(BASE["campus_grass_rings"])
    w.villas=shapely.union_all([shape(p["rings"]) for p in BASE["village_villas"]])
    w.courts=shapely.union_all([shape(p["rings"]).convex_hull for p in BASE["sports_park"]])
    w.bridges=[]
    w.trails=[]
    w.exclusion=[]
    w.beds=[]
    w.streetProps=[]
    w.canopy=shapely.union_all([shape(c['rings']) for c in BASE['canopies']])
    road=[];walk=[];w.streets=[];w.walks=[]
    crop=box(-830,-535,630,1930)
    for i,o in WAYS.items():
        tags=o['tags']
        kind=tags.get('highway')
        # This path is made of individual stepping stones over the island lawn.
        if i==1091010417:continue
        if not kind or kind in ('proposed','construction') or tags.get('location')=='underground': continue
        line=LineString(o['xy'])
        if line.length<.2:continue
        if i in TRAILS:
            steps=kind=='steps'
            w.trails.append((i,line,2.51 if steps else 1.68,steps))
            continue
        if tags.get('bridge') and kind=='footway':
            w.bridges.append((i,line))
            continue
        if tags.get('area')=='yes' and line.is_ring:
            walk.append(Polygon(line).buffer(0))
            continue
        width={'footway':2.7,'path':1.7,'steps':3.5,'pedestrian':5.2,'cycleway':2.4,
               'track':3,'service':5.3,'unclassified':6,'residential':6,'primary':11,
               'primary_link':7,'tertiary':11,'tertiary_link':6}.get(kind,4.8)
        if tags.get('name')=='金同路':width=15.4
        try:width=float(tags.get("width",width))
        except ValueError:pass
        if width<4.1 or kind in ('footway','pedestrian','steps','path','cycleway'):
            if tags.get('level')=='2' and i==1091010428:continue
            walk.append(line.buffer(width*.5,quad_segs=3))
            w.walks.append((i,line,width))
        else:
            road.append(line.buffer(width*.5,quad_segs=3))
            w.streets.append((i,line,width))
    # Broad apron and arcades. The route graph is incomplete at the front gate.
    walk += [Polygon([(76,-272),(102,-288),(190,-184),(149,-160),(123,-182)]),
             Polygon([(120,-179),(156,-128),(186,-108),(223,-153),(201,-185),(181,-199)]),
             Polygon([(186,-146),(264,-143),(263,-185),(226,-194)]),
             LineString([(-368,742),(-362,805)]).buffer(5),
             LineString([(-305,1128),(-298,1222),(-295,1430),(-228,1508),(-225,1575)]).buffer(5.2),
             Point(-360,871).buffer(71).difference(Point(-360,871).buffer(63))]
    w.roads=shapely.union_all(road+[shape(BASE['campus_roads_rings'])]).intersection(crop).difference(w.lakes)
    apron=shapely.union_all([w.base.buffer(3.6,quad_segs=2),w.villas.buffer(1.1),w.courts.buffer(2)])
    w.paving=shapely.union_all(walk+[shape(BASE['campus_walkways_rings']),apron]).intersection(crop)
    w.paving=w.paving.difference(w.roads.buffer(.2)).difference(w.lakes.buffer(.3))
    w.gardens=w.grass.difference(w.base).difference(w.roads).difference(w.lakes).difference(w.paving)

def streets(w):
    w.use('Paving')
    w.slab(w.paving.simplify(.065),0,0,'c7c4b6','paving')
    w.slab(w.roads.buffer(.38,quad_segs=2).simplify(.06),.012,.012,'b2aea1','paving')
    w.slab(w.roads.simplify(.04),.03,.03,'65686a','asphalt')
    w.slab(w.gardens.simplify(.07),.068,.068,'90ac5e','meadow')
    for i,line,width in w.streets:
        if line.length<6:continue
        if line.bounds[0]<-880 or line.bounds[2]>670 or line.bounds[1]<-560 or line.bounds[3]>1940:continue
        w.paths.append([[round(x,1),round(y,1)] for x,y in line.coords])
        if width<5:continue
        if width>9:
            for s in (-1,1):
                side=line.offset_curve(s*(width/2+2))
                if WAYS[i]['tags'].get('name')=='金同路':
                    w.slab(side.buffer(1.7),.042,.042,'b06d5b','paving')
                for a,b in zip(line.coords,list(line.coords)[1:]):
                    ang=atan2(b[1]-a[1],b[0]-a[0])
                    for off in (.12,width/2-.3):
                        w.box(shift(a,ang,math.dist(a,b)/2,s*off),.053,math.dist(a,b),.115,.012,
                              'f2b941' if off<1 else 'f2eee3',ang,'mark')
        for p,a in path_points(line,7,3):
            if width>=9:
                for s in (-1,1):w.box(shift(p,a,0,s*width*.25),.048,3,.13,.012,'e8e6d9',a,'mark')
            else:w.box(p,.048,2.4,.095,.012,'e7e4d7',a,'mark',1)
    for p,a in [((57,-259),-.713),((98,-296),-.713),((-60,-157),-.713),((110,-191),-.713)]:
        for j in range(-7,8):
            w.box(shift(p,a,0,j*.89),.078,3.8,.46,.018,'eae9df',a,'mark')
    # The forecourt planting and crossing geometry share the gate datum.
    # Lake promenade. Preserve the mapped island as dry ground.
    w.use("Waterside")
    for j,body in enumerate(BASE["waters"]):
        p=shape(body['rings'])
        w.slab(p,.138,.138,'478b87' if j==0 else '54999a','water')
        w.water += [[outline(g),[[list(q) for q in r.coords] for r in g.interiors]] for g in parts(p)]
        rim=p.buffer(.48,quad_segs=2).difference(p)
        w.slab(rim,.01,.32,'918b7b','stone')
        if j==0:
            path=p.buffer(2.6,quad_segs=3).difference(p.buffer(.4)).difference(w.base.buffer(.15))
            for poly in parts(p):
                for island in poly.interiors:path=path.difference(Polygon(island))
            w.slab(path,.02,.23,'c2b6a2','paving')
            w.slab(p.buffer(.54).difference(p.buffer(.04)),.32,.39,'d6ccb9','stone')

def rail(w,p,a,length,b,height=1.05,glass=False,fine=False):
    if length<.1:return
    w.box(shift(p,a,length/2),b+height,length,.067,.072,'9b9a8e',a,'metal')
    if glass:
        w.box(shift(p,a,length/2),b+height*.48,length,.045,height*.85,'72959a',a,'balustrade')
    else:
        for z in (.18,.56):
            w.box(shift(p,a,length/2),b+height*z,length,.031,.032,'687279',a,'metal',1)
    n=max(1,math.ceil(length/(.22 if fine else 1.7)))
    for k in range(n+1):
        w.box(shift(p,a,k*length/n),b+height/2,.056,.06,height,'586268',a,'metal',int(fine))

def lake_rail(w,p,a,length,b,h):
    if length<.03:return
    n=max(1,math.ceil(length/1.84))
    for i in range(n+1):
        q=shift(p,a,i*length/n)
        w.pole(q,b,b+h,.018,'c4c5bf','metal')
        w.pole(q,b,b+.028,.054,'939995','metal',1)
    for f in (.185,.425,.746,1.):
        d=.022 if f==1 else .012
        w.box(shift(p,a,length/2),b+h*f,length+.015,d,d,'c7c8c3',a,'metal')

def bridges(w):
    from .island import meadow, arch
    w.use("Lake_walk")
    for i,line in w.bridges:
        center=line.centroid
        if not (-130<center.x<405 and -140<center.y<150):continue
        lake=center.x>235
        if not lake:continue
        if i==1091010408:
            arch(w,line,4.25)
            continue
        if i in (1255487972,1091010419):
            coords=list(line.coords)
            for _ in range(2):
                coords=[coords[0]]+[(x[0]*f+y[0]*(1-f),x[1]*f+y[1]*(1-f)) for x,y in zip(coords,coords[1:]) for f in (.75,.25)]+[coords[-1]]
            line=LineString(coords)
        top=.71
        width=4.2 if lake else 3.7
        if i==1091010419:
            width=4.21
            w.island_walk=line.buffer(width/2,quad_segs=5)
        if i==1091010409:width=4.25
        w.use("Lake_walk")
        w.exclusion.append(line.buffer(width/2))
        w.access.setdefault('decks',[]).append([outline(line.buffer(width*.54)),top])
        w.slab(line.buffer(width/2,cap_style=2,quad_segs=4),top-.41,top,'aa6756' if lake else 'dbd4c4','timber' if lake else 'paving')
        for p,q in zip(line.coords,list(line.coords)[1:]):
            a=atan2(q[1]-p[1],q[0]-p[0])
            length=math.dist(p,q)
            for side in (-1,1):
                outside=shift(p,a,0,side*(width/2-.08))
                # The island side opens onto the lawn. Keep railings at
                # the outer water edge and around the gap for the stone path.
                if i==1091010419 and side==1:
                    if p[1]>-82.8 or q[1]>-82.8 or cos(a)<.25:continue
                    for left,right in ((263.6,278.76),(280.31,289.16)):
                        first=max(0.,(left-outside[0])/cos(a))
                        last=min(length,(right-outside[0])/cos(a))
                        lake_rail(w,shift(outside,a,first),a,last-first,top,.864)
                elif i==1091010419:
                    lake_rail(w,outside,a,length,top,1.05)
                else:rail(w,outside,a,length,top,1.08)
                w.box(shift(outside,a,length/2),top-.33,length+.075,.17,.33,'adaba1',a,'stone')
            if lake:
                n=math.ceil(length/.214)
                for k in range(n):
                    w.box(shift(p,a,k*length/n),top+.003, .007,width-.04,.009,'69443b',a,'timber',1)
        for p,a in path_points(line,5.7,1):
            for s in (-1,1):
                w.pole(shift(p,a,0,s*width*.32),-.15,top-.3,.125 if lake else .225,'b5b1a5')
        if lake:
            for p in (line.coords[0],line.coords[-1]):
                if w.lakes.distance(Point(p))<.25 and w.lakes.boundary.distance(Point(p))>1:continue
                w.slab(Point(p).buffer(3.5,quad_segs=4),.16,top-.01,'b88765','timber')
    w.use("Canopies")
    for c in BASE["canopies"]:
        p=shape(c['rings'])
        h=c["z_min"]
        # Covered paths include the entire Phase II ring and its two arms.
        w.slab(p,.074,.11,'c8c2b6','paving')
        w.slab(p,h,h+.26,'eee8df')
        w.rim(p,h+.26,h+.38,.12,'c8c7bf')
        for g in parts(p):
            for q,a in path_points(g.exterior,5,1):
                xy=shift(q,a,0,.42)
                w.pole(xy,.03,h,.112,'e6e2d5')
                w.box(xy,h-.13,.23,1.45,.23,'c5c1b6',a)
    # Glass shelter at the west turn, with a slatted sun screen and two
    # backed benches. The island photo leaves the view of T4 open.
    from .grounds import bench
    for p,a in [((250.01,-79.65),-1.257),((296.63,-91.67),-.69)]:
        w.exclusion.append(Point(p).buffer(3.8))
        w.box(p,.371,6.53,3.94,.676,'ac7662',a,'timber')
        w.access['decks'].append([outline(Polygon([shift(p,a,x,y) for x,y in
                                    [(-3.26,-1.97),(3.26,-1.97),(3.26,1.97),(-3.26,1.97)]])),.71])
        for s in (-1,1):
            q=shift(p,a,2.47*s,.73)
            w.box(q,2.43,.28,.41,3.39,'969c9c',a,'metal')
            w.box(shift(q,a,0,-1.24),4.036,.28,3.69,.21,'646c71',a,'metal')
            w.bar((*shift(q,a,0,-.01),3.78),(*shift(q,a,0,-1.61),4.02),.181,.196,'848c89','metal')
            bench(w,shift(p,a,s*1.2,.396),a,.711)
        w.box(shift(p,a,0,-.48),4.22,6.07,3.75,.084,'8daba8',a,'balustrade')
        for j in range(-14,15):w.box(shift(p,a,.209*j,-.48),4.29,.043,3.75,.097,'707773',a,'metal')
        for v in (-2.34,1.34,-.49):w.box(shift(p,a,0,v),4.129,6.06,.083,.121,'555e5b',a,'metal')
    meadow(w)
