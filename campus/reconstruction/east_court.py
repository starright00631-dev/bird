"""The upper residential square, crossed by mapped footways 1091010389
and 1201597832. Limits of the raised area and planting are inferences from
the public aerial tour and Arts Hill pool photo.
"""
from math import pi,sin,cos
from random import Random

import shapely
from shapely.geometry import Polygon,Point,LineString
from .residence_fronts import front
from .court_wings import rect
from .catalogue import WAYS
from .model import edges,parts,shift
from .land import outline,rail
from .landmarks import stairs
from .grounds import grade,bench
from .trees import shrub,tree

Z=2.416

def court(w):
    w.use('Residence_square')
    f=front(w,w.sites['V16'][2])
    at=f.at
    # Faces towards Excellent Road, from the stepped entrance to the grass
    # slope. Keep the service road around the hill on the lower grade.
    fbase=Polygon([at(x,d) for x,d in ((-33.117,-11.742),(-25.157,-3.409),(-11.7,3.487),(61.376,3.487),
                    (69.321,-9.969),(69.321,-65.839),(59.807,-67.427),(38.554,-81.521),
                    (25.73,-84.296),(-27.514,-84.461),(-33.117,-43.133))])
    houses=shapely.union_all([w.sites[k][2] for k in ('V15','V16')])
    assert fbase.buffer(.1).contains(houses)
    w.slab(fbase,.039,Z-.195,'b3aca1','stone')
    w.slab(fbase,Z-.195,Z,'bcb9b1','paving')
    w.access.setdefault('decks',[]).append([outline(fbase),Z])
    w.exclusion.append(fbase)
    # Planting islands and diagonal strips of red brick in front of V15.
    square=rect(f,-31.36,2.61,-40.419,-3.643).intersection(fbase).difference(houses)
    accent=Polygon([at(*pt) for pt in [(-13.47,-9.781),(-4.299,-1.33),(-1.512,-26.49)]])
    w.slab(accent.intersection(square),Z,Z+.037,'b36e54','paving')
    w.slab(Polygon([at(*pt) for pt in ((-33,-15),(-26,-40),(-7,-37),(-13,-24))]).intersection(square),
           Z,Z+.046,'b88a75','paving')
    # Leading path, small strips of paving and the walk between buildings.
    route=LineString(WAYS[1091010389]['xy']).buffer(2.343,join_style=2)
    route=route.union(LineString(WAYS[1201597832]['xy']).buffer(1.91))
    apron=route.intersection(fbase).difference(houses)
    w.slab(apron,Z+.008,Z+.059,'cfcabc','paving')
    open_area=fbase.difference(square).difference(houses.buffer(2.142,join_style=2)).difference(route.buffer(.121))
    w.slab(open_area,Z,Z+.074,'88a34e','meadow')
    w.rim(open_area,Z+.033,Z+.095,.153,'d3c9b0','stone')
    w.slab(rect(f,.9,55.96,2.192,3.299),Z+.02,Z+.098,'696e6d','paving')
    for k in range(8):
        x=-28.68+k*3.73
        f.box(x,Z+.059,-12.414,.108,.029,12.369,'d8d3c7','stone',1)
    # Stone retaining edge and pale grid on the incline beneath the rail.
    left,right=-5.784,56.523
    lip=3.487
    bottom=8.254
    def slope(x,y):
        d=(x-f.start[0])*sin(f.a)-(y-f.start[1])*cos(f.a)
        return .168+(Z-.168)*(bottom-d)/(bottom-lip)
    belt=rect(f,left,right,bottom,lip)
    grade(w,belt,slope,.172,'798d41','meadow',True)
    w.exclusion.append(belt.buffer(1.55))
    w.access['ramps'].append([at((left+right)/2,bottom),at((left+right)/2,lip),.168,Z,right-left])
    # The light stone ribs partition two rows of low ground cover. No
    # mature trees are visible between this edge and the building.
    for i in range(29):
        x=left+.152+(right-left-.304)*(i+.5)/29
        for j in range(2):
            d=lip+(bottom-lip)*(j+.5)*.5
            p=at(x,d)
            shrub(w,p,.232,slope(*p)-.028,('768445','788243','889050','746d3d')[(i+3*j)%4],'tuft',.422)
    w.slab(rect(f,left,right,bottom+.112,bottom-.074),.082,.286,'ebe8db','frame')
    rail(w,at(left,lip-.146),f.a,right-left,Z+.071,.952)
    for i in range(30):
        x=left+.152+(right-left-.304)*i/29
        p,q=at(x,lip),at(x,bottom)
        w.bar((*p,Z+.026),(*q,.208),.173,.154,'d6be9e','stone')
    f.box((left+right)*.5,(Z+.168)/2+.038,(lip+bottom)*.5,right-left,.14,.201,'dcc5a9','stone')
    # There are two flights flanking the grid and a wider west-side flight.
    for x in (-8.,58.61):
        stairs(w,at(x,9.603),at(x,3.402),.112,Z,2.923,stone='c5baa8')
        for side in (-1,1):
            p,q=at(x+1.494*side,9.603),at(x+1.494*side,3.402)
            w.bar((*p,.211),(*q,Z+.108),.248,.371,'dfdbd3','frame')
    stairs(w,at(-39.561,-18.44),at(-32.986,-18.44),.126,Z,6.01)
    stairs(w,at(2.829,-90.161),at(2.829,-84.291),.076,Z,3.94)
    # The east landing meets the inclined path in Arts Hill.
    stairs(w,at(76.121,-29.49),at(68.955,-29.49),1.636,Z,3.15,riser=.109)
    grade(w,rect(f,68.995,76.11,-27.91,-31.065),
          lambda x,y:1.636+(Z-1.636)*(76.121-((x-f.start[0])*cos(f.a)+(y-f.start[1])*sin(f.a)))/7.166-.08,
          .092,'beb6ae','stone',True)
    side=LineString([at(69.32,-14.81),at(69.32,-65.852)])
    for t in [(-13.152,-27.783),(-31.121,-65.8)]:
        a,b=t
        rail(w,at(69.293,a),f.a+pi*.5,abs(b-a),Z,.997)
    # Trees are planted on the higher level, leaving the steps in view.
    rng=Random(736)
    for x,d,h in ((-28,-30,7.73),(-4,-22,5.9),(-31,-46,6.55),(-13,-64,7.64),(-18,-56,5.86),
                  (-26.72,-20.91,7.411),(18,-50.35,6.4),(6,-46,5.188),(18,-39,6.4),(32,-30,6.2),(61,-9.6,4.166)):
        pos=at(x,d)
        if houses.distance(Point(pos))<2.043 or route.contains(Point(pos)):continue
        tree(w,pos,h,Z+.038,'blossom' if x==-28 else 'broad','Residence_square')
        w.slab(Point(pos).buffer(1.083),Z+.058,Z+.267,'cbbba9','paving')
        w.slab(Point(pos).buffer(.962),Z+.249,Z+.301,'778441','turf')
        for j in range(13):
            shrub(w,shift(pos,j*2.4,.701),rng.uniform(.301,.513),Z+.256,'7a9844','tuft',.563)
    bench(w,at(-26,-28.03),f.a,Z+.087)
    bench(w,at(-26,-24.19),f.a,Z+.093)
