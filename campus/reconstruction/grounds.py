"""Graded connections, pedestrian approaches and gardens on both campuses."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, Point
from .catalogue import WAYS, BASE, shape, parts
from .land import rail, outline
from .landmarks import stairs, drum
from .model import shift, TAU, sin, cos, edges, path_points
from .facade import WHITE

def grade(w,p,level,depth,col,finish,solid=False):
    """Triangulate both the sloping top and its visible edge."""
    for part in parts(p):
        triangles=shapely.constrained_delaunay_triangles(part)
        pts=shapely.get_coordinates(shapely.orient_polygons(triangles)).reshape(-1,4,2)[:,:3].reshape(-1,2)
        w.face([(x,y,level(x,y)) for x,y in pts],col,finish)
        if not solid:
            w.face([(x,y,level(x,y)-depth) for x,y in pts[::-1]],'c3c0b8','stone')
        for q,a,l in edges(part):
            r=shift(q,a,l)
            z,h=level(*q),level(*r)
            w.face([(*q,0 if solid else z-depth),(*r,0 if solid else h-depth),
                    (*r,h),(*q,z)],'c6c2b8' if solid else 'e4e1d5','stone')

def span(w,points,width,level,balustrade=True,paved=True,pillars=True):
    line=LineString(points)
    walk=line.buffer(width/2,cap_style=2,join_style=2)
    grade(w,walk,level,.36,'cbc7bf' if paved else 'b37757','paving' if paved else 'timber')
    w.exclusion.append(walk)
    for p,q in zip(points,points[1:]):
        w.access.setdefault('ramps',[]).append([list(p),list(q),level(*p),level(*q),width])
        l=math.dist(p,q)
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        for s in (-1,1):
            def pt(u,h):
                z=shift(p,a,u,s*(width/2-.08))
                return (*z,level(*z)+h)
            if balustrade:
                w.bar(pt(0,1.08),pt(l,1.08),.082,.067,'82888b','metal')
                w.bar(pt(0,.53),pt(l,.53),.037,.94,'6c929b','balustrade')
                count=max(1,math.ceil(l/1.85))
                for j in range(count+1):
                    r=pt(j*l/count,0)
                    w.pole(r,r[2],r[2]+1.08,.033,'6d7e86','metal',1)
            w.bar(pt(0,-.21),pt(l,-.21),.24,.47,'ebebe5','frame')
    if pillars:
        for q,a in path_points(line,6,.73):
            for s in (-1,1):
                r=shift(q,a,0,s*width*.31)
                if level(*r)>.64:w.pole(r,-.06,level(*r)-.27,.16,'c5c1b9')
    return walk

def bench(w,p,a,b=.1,back=True):
    for s in (-1,1):
        q=shift(p,a,s*.84)
        w.box(q,b+.213,.115,.57,.398,'566362',a,'metal')
        if back:w.box(shift(q,a,0,.226),b+.47,.064,.068,.84,'495453',a,'metal',1)
    for j in range(5):
        w.box(shift(p,a,0,(j-2)*.111),b+.436,2.26,.098,.066,'ab7451',a,'timber')
    if back:
        for h in (.68,.832):
            w.box(shift(p,a,0,.23),b+h,2.27,.055,.128,'ac734a',a,'timber')

def bed(w,p,a,l,d,b=.11,high=.39,color='69883c',flowers=False):
    coords=[shift(p,a,s*l/2,t*d/2) for s,t in ((1,1),(-1,1),(-1,-1),(1,-1))]
    w.exclusion.append(Polygon(coords))
    w.box(p,b+high/2,l,d,high,'b9b5a8',a,'stone')
    w.box(p,b+high+.034,l+.12,d+.12,.071,'e6dfd0',a,'stone')
    w.box(p,b+high+.19,l-.23,d-.23,.32,color,a,'turf')
    w.beds.append((p,a,l,d,b+high+.18,color,flowers))

def academy(w):
    from .green import roof,top,precinct
    roof(w)
    from .connections import library_links
    library_links(w,top)
    span(w,WAYS[1091010375]['xy'],4.45,lambda x,y:7.33)
    from .west_garden import planted_roof
    planted_roof(w)
    w.use('Academic_walk')
    stairs(w,(14.65,49.51),(2.52,49.22),.08,7.33,4.39,True,floating=True)
    stairs(w,(215.16,-46.63),(197.27,-40.51),.17,5.14,7.8)
    # Campus footbridges and lecture-room flights.
    from .circulation import APPROACH, NORTH_STEPS, flight
    for way,start,end,b,t,d in APPROACH:
        if way==1202694749:t=top(*end)+.065
        stairs(w,start,end,b,t,d, floating=way is None and start[0]<25)
        w.exclusion.append(LineString([start,end]).buffer(d*.55))
        if way not in (1204385168,1091010374):
            axis=math.atan2(end[1]-start[1],end[0]-start[0])
            landing=LineString([end,shift(end,axis,2.08)]).buffer(d*.5,cap_style=2)
            w.slab(landing,t-.28,t,'d3ccc2','paving')
            w.access.setdefault('high',[]).append([outline(landing),t])
    # The second way crosses the walk beside T3. It meets a sheltered
    # landing, with no raised retaining wall across the open gallery.
    span(w,[(1.266,-18.97),(13.103,-26.206)],4.25,lambda x,y:3.675)
    precinct(w)
    from .lecture import courts
    courts(w)
    from .north import court
    court(w)
    from .east_court import court as east_square
    east_square(w)

def lakeside(w):
    w.use("Waterfront")
    # Open-air seating leading down to the platform at the lake. Broad
    # green risers flank two narrower flights.
    a=-.747
    center=w.sites['PLAZA'][2].centroid.coords[0]
    def pt(x,y):return shift(center,a,x,y)
    def terrace(x1,x2,y1,y2,z,col):
        p=Polygon([pt(x,y) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]])
        w.slab(p,.072,z,col,'paving')
        w.exclusion.append(p)
        w.access.setdefault('decks',[]).append([outline(p),z])
    terrace(-19.8,19.8,21.2,32.97,.47,'c2c1b7')
    # Water-side terrace in the campus gallery. The front follows the two
    # mapped shoreline segments. A recessed dark base is visible at low water.
    corner=(209.77,-119.24)
    rim=[(185.93,-100.53),corner,(199.71,-132.86)]
    deck=Polygon(rim+[pt(-18.92,32.26)])
    w.slab(deck.buffer(-.19,join_style=2),-.28,.72,'686b61','stone')
    w.slab(deck,.64,.984,'c6c3b5','stone')
    w.slab(deck.buffer(.04,join_style=2),.98,1.081,'dcd7c9','paving')
    w.exclusion.append(deck)
    w.access.setdefault('decks',[]).append([outline(deck),1.081])
    for j in range(4):
        terrace(-18.85,12.28,30.57+j*.443,31.02+j*.443,.47+(j+1)*.152,'d4cfc4')
    for u,v in zip(rim,rim[1:]):
        d=math.dist(u,v)
        axis=math.atan2(v[1]-u[1],v[0]-u[0])
        mid=shift(u,axis,d*.5,-.054)
        w.box(mid,1.105,d,.127,.128,'3f484c',axis,'metal')
        w.box(mid,2.153,d,.052,.031,'476062',axis,'metal')
        count=math.ceil(d/1.41)
        for j in range(count):
            p=shift(u,axis,(j+.5)*d/count,-.054)
            w.box(p,1.646,d/count-.014,.027,1.012,'81a7a5',axis,'balustrade')
            w.box(shift(p,axis,d/count*.5),1.648,.013,.031,1.025,'5c7575',axis,'metal')
            for s in (-1,1):
                w.box(shift(p,axis,s*.46,.05),1.124,.113,.055,.135,'616e72',axis,'metal',1)
            w.box(shift(p,axis,d/count*.5,.087),.84,.068,.09,.28,'aba99c',axis,'stone')
        for j in range(math.ceil(d/2.55)):
            p=shift(u,axis,(j+.55)*2.51,.01)
            w.box(p,.392,.192,.205,.82,'b0b0a7',axis,'stone')
    terrace(-19.8,19.8,-11.3,5.18,2.24,'d5cfc2')
    def grade_level(x,y):
        return .126+2.114*((x-center[0])*(-sin(a))+(y-center[1])*cos(a)+30.6)/19.3
    grade(w,Polygon([pt(x,y) for x,y in [(-19.8,-30.6),(19.8,-30.6),(19.8,-11.3),(-19.8,-11.3)]]),
          grade_level,.2,'cdc9c3','paving',True)
    # The statue plinth interrupts the former centreline. Two lanes share
    # the same paving and slope with a clear route on either side.
    for centre in (-9.9,9.9):
        w.access.setdefault('ramps',[]).append([pt(centre,-30.6),pt(centre,-11.3),.126,2.24,19.81])
    for side in (-1,1):
        stairs(w,pt(side*24.1,-.6),pt(side*19.8,-.6),.098,2.24,8.99)
        # Slim ribbed seating edges and flush drainage strips.
        rail(w,pt(19.73*side,-11.27),a+math.pi/2,6.16,2.24,1.05,True)
        rail(w,pt(19.73*side,3.92),a+math.pi/2,1.29,2.24,1.05,True)
    for y in (-10.71,-6.73,4.84):
        w.box(pt(0,y),2.245,39.52,.157,.02,'807c75',a,'stone')
    for x in (-18.16,0,18.16):
        stairs(w,pt(x,21.22),pt(x,5.14),.47,2.24,3.28,True)
    for s in (-1,1):
        for i in range(6):
            pos=pt(s*9.08,21.2-(i+.5)*2.67)
            h=.47+.295*(i+1)
            w.box(pos,h*.5,14.88,2.67,h,'bab8b0',a,'stone')
            w.box(pos,h+.043,14.88,2.67,.086,'ece5d6',a,'stone')
            w.box(shift(pos,a,0,-.329),h+.134,14.65,1.56,.23,'879348' if i%3 else '977555',a,'turf')
            for j in range(5):
                w.box(shift(pos,a,0,.721+j*.119),h+.153,14.63,.112,.127,'9f654b',a,'timber')
            w.access['decks'].append([outline(Polygon([shift(pos,a,x,y) for x,y in
                                ((-7.44,-1.34),(7.44,-1.34),(7.44,1.34),(-7.44,1.34))])),h+.215])
    # Stepped lot with shallow tidal ledges, alternate planted strips and
    # a small timber dock below the glazed reading room.
    p=Polygon([(166,-17),(222,-63),(230,-66),(251,-45),(270,-26),(277,-30),(284,-21),(303,-11),
               (304,13),(262,17),(228,-6),(182,-13)])
    p=p.difference(w.lakes).difference(w.base)
    w.slab(p,.075,.154,'c7c4bc','paving')
    w.exclusion.append(p)
    for j in range(4):
        q=shift((202,-43),.832,j*7.1,-3.1)
        bed(w,q,.83,5.4,2.87,.16,.46)
        w.streetProps.append(('tree',q,.84,6.9))
        bench(w,shift(q,.83,0,-2.11),.83,.16,False)
    for p,a,l,d in [((205.7,-79.4),1.21,18.5,4.9),((242.23,-53.48),.789,6.9,2.82),
                    ((266.36,-34.27),.82,8.76,2.76),((282.5,-22.19),.52,6.71,2.58),
                    ((296.62,-98.75),-.75,7.7,10.9),((298.62,-43.09),.19,9.16,7.18)]:
        w.box(p,.37,l,d,.46,'a56f50',a,'timber')
        for j in range(round(l/.23)):
            w.box(shift(p,a,j*.23-l*.5),.601,.014,d,.011,'634e44',a,'timber',1)
        w.exclusion.append(Point(p).buffer(d/2))
    # The shop roof at the rounded landing connects to the upper gallery.
    stairs(w,(321.55,-125.67),(329.3,-138.47),.18,4.1,5.25)
    stairs(w,(286.57,-133.04),(282.58,-145.11),.18,4.15,4.78)
    span(w,[(246.17,-142.13),(262.8,-148.13),(278.1,-145.1),(307,-145.3)],4.62,
         lambda x,y:min(4.1,4.066+max(0,x-246.2)*.001),True)
    # Main gateway between the gallery and upper teaching wing.
    w.use('CC')
    span(w,[(307,-145.3),(316.16,-135.02),(329.3,-138.47),(332.14,-144.62)],5.47,lambda x,y:4.11,True)
    for q,a in path_points(LineString([(307,-145.3),(316.16,-135.02),(329.3,-138.47),(332.14,-144.62)]),3.23,.64):
        w.pole(q,4.11,8.11,.14,WHITE)
        w.box(q,8.21,3.6,5.76,.25,WHITE,a)
    from .connections import landing
    landing(w,(332.14,-144.62),(330.15,-146.88),5.31,4.11)
    from .cultural import theatre_square
    theatre_square(w)
    w.use('Lake_walk')
    for start,end in [((315.99,-125.43),(318,-128)),((290.85,-8.7),(288.7,-6)),((350.61,-4.94),(352.4,-2))]:
        stairs(w,end,start,.15,.72,4.54,False,'ae7757')
    for p,a in [((297,-93),1.12),((302,-46),.52),((331,-37),1.11)]:
        bench(w,p,a,.18,False)
    # North-west pond path under the institute and upper residence forecourts.
    w.use('Pond_path')
    p=shape(BASE['waters'][-1]['rings'])
    path=p.buffer(5.5).difference(p.buffer(.57)).difference(w.base)
    w.slab(path,.085,.27,'c8c5b7','paving')
    w.exclusion.append(path)
    for j in range(4):
        ring=p.buffer(1.18+j*1.18).difference(p.buffer(.61+j*1.18)).difference(w.base)
        ring=ring.intersection(Polygon([(-353,1030),(-321,1134),(-252,1122),(-256,1040)]))
        w.slab(ring,.27,.28+j*.064,'e4ddd2','stone')

def grounds(w):
    academy(w)
    lakeside(w)
    from .arts_hill import courtyard
    courtyard(w)
    from .residences import courtyard
    courtyard(w)
