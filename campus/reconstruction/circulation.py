"""Keep visible stairways, walls and the walking surface in agreement.

OSM sometimes draws a stair through an upper floor's plan. The plan is
retained above a passage, with separate lower footprints at the stair. The
size and clearance of each opening is a visual inference.
"""
from math import atan2, dist
import shapely
from shapely.geometry import LineString, Point
from .catalogue import WAYS
from .model import shift, parts, edges
from .land import outline

NORTH_STEPS = (1384101155,1384101156,1459105122, 1459105123, 1459105124, 1459105125, 1459105126, 1459105127)

# Measured plan endpoints are extended to open landing space in the scene.
# A raised entry level on one wing may be several metres above a nearby road.
APPROACH = [
    (1202694749, (83.63,-74.75), (88.11,-61.25), .11,3.69,4.6),
    (1255487969, (276.15,-15.47), (256.74,-2.11), .11,6.42,4.5),
    # Stair centrelines on the map include the approaches. Keep the rises
    # inside the openings so that their upper landings meet the gallery.
    (1256778266,(17.81,-65.98),(22.701,-49.275),.11,3.675,4.25),
    (None,(20.007,-32.846),(17.63,-42.323),.11,3.675,3.017),
    (1091010373,(-14.74,-11.39),(1.266,-18.97),.11,3.675,4.25),
    (1204106345, (58.302,-92.62), (55.67,-109.62), .11,3.675,3.1),
    (1204106344, (60.83,-110.08), (63.273,-93.096), .11,3.675,3.1),
    (1091010414, (341.39,26.73), (352.12,36.41), .11,2.05,4.8),
    (None, (256.2,49), (256.04,39.55), .11,3.61,5.5),
    (1204385168, (-97.92,55.12), (-78.6,44.34), .11,7.31,4.2),
    (1091010374, (-41.14,109.31), (-40.38,79.98), .11,7.31,5.42)
]

PORTALS = {
    'T4': ([1255487969], 9.37),
    'T7': ([],6.31),
    'T2': ([1204106344,1204106345], 7.15),
    'T3': ([1256778266],7.15),
    'V26': ([1204385168], 9.87),
    'T29': ([1091010374], 7.21),
    'T29_SSAC_PODIUM': ([1204385168,1091010374], 7.2),
    'N-BASE': (NORTH_STEPS, 4.6),
    'N-OFFICE': ([1446422778],4.5),
}


def flight(way):
    record = WAYS[way]
    pts = record['xy']
    if record['tags'].get('incline')=='down':
        pts=pts[::-1]
    return pts[0],pts[-1]


def openings():
    openings={}
    for key,(ids,height) in PORTALS.items():
        cuts=[]
        for way in ids:
            if way in NORTH_STEPS or way==1446422778:
                a,b=flight(way)
                width=7.8
            else:
                _,a,b,_,_,width=next(q for q in APPROACH if q[0]==way)
            angle=atan2(b[1]-a[1],b[0]-a[0])
            # Cut back the side walls, leaving the full-width landing at the top.
            start=shift(a,angle,-1.64)
            end=shift(b,angle,-.06 if key in ('N-BASE','N-OFFICE','T29_SSAC_PODIUM') else 1.27)
            cuts.append(LineString((start,end)).buffer(width*.5+.32,cap_style=2))
        if key=='T7':
            cuts.append(LineString([(88.936,24.241),(85.314,39.284)]).buffer(2.405,cap_style=3))
        if key=='T3':
            cuts.append(LineString([(35.644,-44.197),(29.276,-65.94)]).buffer(2.08,cap_style=2))
        if key=='T2':
            cuts.append(LineString([(71.04,-86),(68.23,-110.8)]).buffer(2.04,cap_style=2))
        opening=shapely.union_all(cuts)
        shapely.prepare(opening)
        openings[key]=(opening,height)
    return openings


def volumes(w,p,b,t,role):
    # These lower outlines are the ones the visitor must actually avoid.
    if role in ('dining','institute'):
        p=p.buffer(-(.95 if role=='dining' else 4.28),quad_segs=4)
    if role=='overhang_wing':
        if w.key=='T7':return
        core=p.centroid.buffer(2.01,quad_segs=1).envelope
        yield core,0.,t-.98
        return
    if w.key not in w.portals:
        yield p,b,t
        return
    cut,h=w.portals[w.key]
    if h<=b or not cut.intersects(p):
        yield p,b,t
        return
    yield p.difference(cut),b,min(t,h)
    if h<t:
        yield p,h,t


def add_walls(w,volumes):
    for shape,b,t in volumes:
        for part in parts(shape):
            holes=[[[round(x,3), round(y,3)] for x,y in r.coords] for r in part.interiors]
            w.solids.append([w.key,round(b,3),round(t,3),outline(part),holes])


def trim(f,x,z,d,length,height,depth,col,mat,lod):
    if f.w.key not in f.w.portals:
        return False
    cut,h=f.w.portals[f.w.key]
    if z-height/2 >= h:
        return False
    a=f.at(x-length/2,d)
    b=f.at(x+length/2,d)
    wall=LineString([a,b])
    if not cut.intersects(wall):
        return False
    # Clip window mullions, balustrades and trim as well as the structural wall.
    over=z+height/2-h
    if over>0:
        f.w.box(f.at(x,d),h+over/2,length,depth,over,col,f.a,mat,lod)
    short=min(h,z+height/2)-(z-height/2)
    for edge in shapely.get_parts(wall.difference(cut)):
        if edge.length<.01:continue
        pt=edge.interpolate(.5,normalized=True)
        f.w.box((pt.x,pt.y),z-height/2+short/2,edge.length,depth,short,col,f.a,mat,lod)
    return True


def podium(w,p,t):
    """A walkable podium has no rooftop plant or parapet across a stair head."""
    cut,_=w.portals[w.key]
    deck=p.difference(cut)
    w.slab(deck,t,t+.108,'c0bcb3','paving')
    for part in parts(deck):
        w.access.setdefault('high',[]).append([outline(part),t+.108])
        for q,a,l in edges(part):
            if l<.25:continue
            midpoint=Point(shift(q,a,l/2))
            if cut.distance(midpoint)<.07:
                if abs(l-8.44)<.18 or abs(l-4.84)<.18 or abs(l-6.06)<.18:continue
                w.box(shift(q,a,l/2,.16),t+.232,l,.29,.36,'ebe5d9',a,'stone')
                w.box(shift(q,a,l/2,.16),t+.874,l,.05,.87,'628797',a,'balustrade')
                w.box(shift(q,a,l/2,.16),t+1.29,l,.079,.07,'667376',a,'metal')
