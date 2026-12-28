"""Detail the Learning Resource Centre from roof, stair and waterfront views.

The three facade orientations are distinct. The west-facing braces look
onto the roof garden. The east face looks straight across the water. The
service wall, with small windows, returns on the north side.
"""
from math import cos, sin, pi, atan2, hypot, sqrt
from random import Random
from shapely.geometry import Point,Polygon,LineString
from .model import shift, shade, edges, parts
from .land import outline, rail
from .facade import WHITE, METAL, Elevation

def funnel_lamp(w,p,b):
    w.pole(p,b,b+.278,.073,'565d5d','metal')
    w.pole(p,b,b+2.538,.047,'7a7871','metal')
    w.pole(p,b+2.842,b+2.897,.326,'aaada6','metal')
    for i in range(16):
        def edge(j,h):return *shift(p,j*pi/8,.064+.243*h),b+2.47+.375*h
        w.face([edge(i,0),edge(i+1,0),edge(i+1,1),edge(i,1)],'ffdc95','lamp',1)
        if i%4==0:w.bar(edge(i,0),edge(i,1),.033,.037,'807c72','metal')

def canopy_lights(w,p,t):
    """Exposed tapering steel brackets and soffit lighting along the canopy."""
    for q,a,l in edges(p):
        if not (.55<a<1.13 or 2.34<a<2.65 or 2.66<a<2.94):continue
        f=Elevation(w,q,a,l)
        count=max(2,round(l/3.56))
        for i in range(count+1):
            u=l*i/count
            depth=4.23 if l>30 else 3.09
            mid=f.at(u,-depth*.5+.15)
            w.box(mid,t-.388,.145,depth,.164,'dfdfd6',a,'frame')
            w.bar((*f.at(u,-depth),t-1.011),(*f.at(u,.118),t-.453),.118,.101,'dedfdc','frame')
            w.face([(*f.at(u,-depth),t-.399),(*f.at(u,-depth),t-1.013),(*f.at(u,.12),t-.443)],'dadbd5','frame')
            if i<count:
                w.box(f.at(u+l/count*.5,-2.24),t-.376,.79,.157,.071,'ffedc7',a,'lamp',1)
            f.box(u,t-.145,.028,.017,.334,.043,'888984','metal',1)
        f.band(t-.186,.146,.342,.267,'f7f6f2','frame')

def basin(w,p,b):
    """Glazed lower floor with its white inset return, under the planted edge."""
    from .grounds import bed
    front=next((q,a,l) for q,a,l in edges(p) if .67<a<1.14 and l>36)
    f=Elevation(w,*front)
    # Keep the setback behind the terrace lip. The far six bays project
    # beyond the blank return, following the turn in the edge of the lake.
    points=[f.at(u,d) for u,d in ((.1,-1.02),(4.26,-1.02),(4.26,-3.42),
             (23.91,-3.42),(23.91,-.986),(f.l-.31,-.986))]
    inner=Polygon([*points,(198.42,-49.99),(160.3,-36.16),(160.1,-40.4),(182.9,-88.62)])
    for g in parts(inner.buffer(0)):
        w.slab(g,-.17,.49,'b2ada1','stone')
        w.slab(g.buffer(-.081,join_style=2),.43,b-.344,'405759','stone')
        w.solids.append(['LRC',0,b-.18,outline(g),[]])
    for i,(q,r) in enumerate(zip(points,points[1:])):
        a=atan2(r[1]-q[1],r[0]-q[0])
        l=hypot(r[0]-q[0],r[1]-q[1])
        wall=Elevation(w,q,a,l)
        if i in (2,3):
            wall.band(2.61,.163,4.46,.49,'f2f1ee','frame')
            wall.band(.393,.176,.487,.541,'cec6b6','stone')
            wall.band(.101,.176,.111,.578,'56544a','stone')
            for j in range(1,round(l/1.06)):
                wall.box(j*1.06,.433,.465,.012,.533,.014,'99887a','metal',1)
            continue
        n=7 if i==4 else max(1,round(l/1.55))
        for j in range(n):
            u=(j+.5)*l/n
            wall.glass(u,2.645,.139,l/n,4.216,1,'426c73',.101)
            wall.box(u,3.754,.227,l/n,.062,.095,'2d4344','metal')
            wall.box(u,1.56,.213,l/n,.035,.082,'799492','metal',1)
            if j%3==1:
                wall.box(u,2.979,.224,l/n-.075,1.193,.047,'9caeac','metal',1)
                for k in range(6):
                    wall.box(u,2.44+.189*k,.254,l/n-.07,.022,.028,'73908f','metal',1)
        wall.band(.279,.257,.568,.672,'c2b8a7','stone')
        wall.band(.097,.283,.147,.719,'666253','stone')
        for j in range(n+1):
            wall.box(j*l/n,2.635,.243,.063,4.42,.21,'3c4850','metal')
    for q,a,l in edges(p):
        if a>2.67:
            side=Elevation(w,shift(q,a,.468,1.17),a,l-.961)
            side.glass(side.l/2,2.659,.019,side.l,4.24,max(1,round(side.l/1.49)),'496c76',.092,True)
            side.band(.352,.191,.543,.58,'aca698','stone')
    for u in (6.11,21.739,34.5):
        funnel_lamp(w,f.at(u,-1.811),b)
    # A bevelled gutter with a second, darker line above the high-water mark.
    f.band(b-.226,.023,.398,.342,WHITE,'frame')
    f.band(b-.458,-.239,.062,.144,'575d60','metal')
    for j in range(17):
        f.box(j*f.l/17,b-.196,.206,.014,.431,.028,'928b7c','metal',1)
    bed(w,f.at(15.71,-1.968),f.a,7.68,1.42,b,.073,'648832')
    # Triangular patch at the widening end of the terrace.
    planter=Polygon([f.at(u,d) for u,d in ((24,-1.9),(36.68,-4.675),(40.32,-2.24),(40.15,-1.47))])
    w.slab(planter,b+.014,b+.324,'d9dbcc','stone')
    w.slab(planter.buffer(-.13),b+.324,b+.529,'82a537','turf')

def lobby(w,f,b,t):
    # Two vestibules behind the wide glass terrace. At the left the glazing
    # terminates at the stair wall. The automatic doors have fixed side lights.
    for j in (0,1):
        u=f.l*(.585+.237*j)
        portal=Elevation(w,f.at(u-3.741),f.a,7.482)
        portal.box(3.74,7.56,.433,7.294,4.686,.404,'294650','metal')
        portal.glass(3.74,7.544,.694,7.211,4.36,6,'2c4953',.084)
        portal.band(8.175,.785,.328,.198,'99a2a1','metal')
        for i in range(7):
            portal.box(.144+1.194*i,6.675,.819,.078,2.972,.071,'bec2bc','metal')
        portal.box(3.741,6.814,.834,6.88,.055,.029,'bec5bf','frame',1)
        for x in (3.559,3.92):
            portal.box(x,6.53,.92,.034,.649,.039,'d1d4d1','metal',1)
        portal.box(3.741,8.275,.947,.414,.128,.212,'22232a','metal',1)
        portal.box(3.741,8.261,1.071,.122,.042,.036,'4c9971','lamp',1)
        portal.sign('学习资源中心' if not j else 'LRC',8.64,.86,3.66,.38)
        portal.box(3.741,5.159,1.498,5.23,.041,1.784,'646766','stone')
    f.band(9.591,2.091,.384,4.93,WHITE,'frame')
    for j in range(12):
        x=(j+.5)*f.l/12
        f.box(x,9.487,2.016,.126,.403,4.356,'d8d9d3','frame')
        f.box(x,9.264,1.839,.09,.051,1.376,'eedbc3','lamp',1)
    # Low information stand set to one side of the entrance.
    x=f.l*.682
    f.box(x,5.693,1.89,1.173,1.074,.322,'757978','metal',1)
    f.box(x,6.239,1.803,1.326,.078,.611,'a6aaa8','metal',1)
    f.sign('LRC',5.884,2.094,.677,.18,WHITE,x)

def wall(w,f,b,t):
    l=f.l
    f.band((b+t)/2,.092,t-b,.227,'deded4','stone')
    for k in range(3):
        z=b+1.822+4.071*k
        f.band(z+.998,.224,.041,.028,'a5a29a','metal',1)
        for i in range(11):
            x=(i+.5)*l/11
            if (i+k)%5==0:continue
            width=2.72 if (i+2*k)%4==2 else 1.32
            f.box(x,z,.233,width+.264,1.228,.213,'c7c7bd','frame')
            f.glass(x,z,.391,width,1.01,2 if width>1.34 else 1,'416575',.056)
    for i in range(1,14):
        f.box(i*l/14,(b+t)*.5,.216,.026,t-b,.018,'b6b3a9','metal',1)

def atrium_roof(w,p,t):
    """Roof tiles, circular light, vents, hatches and the three duct runs."""
    from .landmarks import drum
    q,a,l=next(v for v in edges(p) if cos(v[1])>.76)
    c=p.centroid.coords[0]
    def pt(x,y):return shift(c,a,x,y)
    z=t+.494
    w.slab(p,t+.42,z,'acaba2','roof')
    w.rim(p,z,z+.943,.28,'f2f0e6','frame')
    # Square concrete paving, stained edges and narrower bands by the gutters.
    rng=Random(205)
    for j in range(44):
        y=-19.35+j*.9
        for i in range(22):
            x=-18.9+i*1.8
            if x*x+y*y<7.34**2:continue
            fade=1.-.124*abs(x/20)**5-.128*abs(y/20)**4+.05*sin(x*.39+y*.31)
            color=shade('b9b6aa',rng.uniform(.91,1.065)*fade)
            w.box(pt(x,y),z+.015,1.783,.886,.032,color,a,'roof',1)
    # White deep returns at the east and west edges and the clipped north
    # corner are separate members rather than repeated air-conditioner boxes.
    for s in (-1,1):
        w.box(pt(s*19.89,.0),z+1.077,1.88,41.83,.224,'eceae3',a,'frame')
        for y in (-18.61,-13.48,-7.65,-1.27,6.04,12.57,18.64):
            w.box(pt(s*18.718,y),z+.594,3.42,.449,1.184,'eeeae3',a,'frame')
    w.box(pt(-.261,19.429),z+.069,38.91,2.17,.116,'727477',a,'roof')
    for x in (-16,-10,-4,2,8,14):
        w.box(pt(x,19.443),z+.433,.295,2.416,.964,WHITE,a,'frame')
    for i in range(3):
        x=-15.661+i*2.62
        w.box(pt(x,17.86),z+.35,2.315,2.91,.72,'c6c6c2',a,'metal')
        for d in (-.529,.529):
            w.pole(pt(x,17.86+d),z+.719,z+.763,.491,'51585c','screen')
    drum(w,c,8.33,z,z+.761,'e0e1da')
    drum(w,c,8.43,z+.761,z+.869,'c0c4bf','metal')
    drum(w,c,8.257,z+.87,z+.923,'223946','glass')
    for j in range(-5,6):
        y=1.421*j
        length=2*sqrt(8.256**2-y*y)
        w.box(pt(0,y),z+.969,length,.044,.068,'869191',a,'metal')
        w.box(pt(y,0),z+.965,.044,length,.058,'7e8787',a,'metal')
    w.rim(Point(c).buffer(1.09,quad_segs=18),z+.934,z+.991,.055,'adaba3','metal')
    for line in [[(-16,15),(-13,13),(-6.14,5.6)],[(6.24,5.55),(13.68,12.35),(18.35,12.35)],
                 [(-.11,-8.12),(-.11,-15.17),(-13.75,-15.17),(-17.31,-16.6)]]:
        for u,v in zip(line,line[1:]):
            w.bar((*pt(*u),z+.371),(*pt(*v),z+.371),1.123,.497,'9fa5a4','metal')
    for q,a,l in edges(p):
        # Fasteners and the gaps between cladding panels in the white fascia.
        f=Elevation(w,q,a,l)
        for j in range(round(l/2.47)+1):
            f.box(j*l/round(l/2.47),t+.144,1.049,.024,.562,.026,'7f8c8d','metal',1)

def garden(w,p,t):
    """The wing facing the west braces has Y benches and an angled timber path.

    Long wing openings and white low walls are drawn separately. The
    accessible roof edges keep a gap where the upper route arrives.
    """
    from .catalogue import WAYS
    west=p.centroid.y>-65
    z=t+.116
    w.slab(p,t,z,'879242' if west else '859445','meadow')
    w.rim(p,z,z+.146,.337,'edecdd','frame')
    # The two arms seen from above give the seating bed an open centre.
    if west:
        for x,y,a in [(149.43,-40.16,-1.799),(146.84,-48.66,-1.953)]:
            def point(u,v):return shift((x,y),a,u,v)
            for u,v in [((-2.29,-.473),(2.31,.53)),((-2.29,-.473),(-3.54,-2.176)),
                       ((-2.29,-.473),(-4.42,.71)),((2.31,.53),(4.38,-.492)),((2.31,.53),(3.588,2.11))]:
                w.bar((*point(*u),z+.242),(*point(*v),z+.242),.625,.437,'d9d8cd','stone')
            for j in (-1,1):
                w.box(point(j*1.151,j*.25),z+.469,2.262,.522,.044,'c3b59e',a+.206,'timber',1)
        # Red route on the high lawn from the doorway along the north screen.
        q=LineString(WAYS[1202694752]['xy']).buffer(2.275,join_style=2,mitre_limit=4)
        w.slab(q.intersection(p),z,z+.057,'b97858','timber')
        for line in [((149.71,-34.26),(157.82,-37.2)),((150.18,-35.23),(153.3,-36.35))]:
            w.bar((*line[0],z+.122),(*line[1],z+.122),.416,.241,'d4d2c5','stone')
        return
    # Two clipped roof lights, the central sloping walk and diverging
    # balustrades seen above the lecture wing in the university tour.
    for g in ([(110.1,-77.3),(115.5,-81.31),(119.08,-77.15),(113.16,-72.54)],
              [(118.94,-86.131),(125.93,-91.71),(130.35,-86.23),(123.53,-80.76)],
              [(130.62,-97.38),(138.22,-102.17),(140.24,-99.55),(134.34,-93.45)]):
        unit=Polygon(g).intersection(p.buffer(-.6))
        if unit.area<.1:continue
        w.slab(unit,z,z+.323,'efede5','frame')
        inset=unit.buffer(-.237,join_style=2)
        w.slab(inset,z+.313,z+.363,'44596b','glass')
        for x in range(1,5):
            q=LineString([tuple(u+(v-u)*x/5 for u,v in zip(g[i],g[j])) for i,j in ((0,1),(3,2))])
            line=q.intersection(inset)
            if line.length>.4:
                w.bar((*line.coords[0],z+.381),(*line.coords[-1],z+.381),.055,.057,'94a0a0','metal')
    path=[(104.82,-83.57),(117.39,-92.83),(127.22,-100.8),(143.47,-114.56),(149.238,-109.42)]
    line=LineString(path).buffer(1.72,join_style=2).intersection(p)
    w.slab(line,z+.002,z+.051,'c3c1b6','paving')
    for line in [[(104.39,-79.883),(109.01,-84.9),(111.48,-79.14)],
                 [(115.14,-88.344),(122.06,-94.17),(124.07,-90.45)],
                 [(126.92,-97.52),(130.14,-101.25),(140.45,-109.71)],
                 [(138.13,-107.58),(144.54,-101.39)]]:
        wall=LineString(line).buffer(.182,join_style=2).intersection(p)
        w.slab(wall,z,z+.625,'f3f0df','frame')

def edging(w,q,a,l,t):
    from .catalogue import WAYS
    route=LineString(WAYS[1202694752]['xy']).buffer(2.33)
    lobby=LineString([(129.11,-72.36),(132.83,-76.73)]).buffer(2.77)
    stairs=LineString([(163.14,-85.74),(145.94,-91.99)]).buffer(5.26)
    edge=LineString([q,shift(q,a,l)]).difference(route.union(lobby).union(stairs))
    for run in getattr(edge,'geoms',[edge]):
        if run.length>.201:rail(w,run.coords[0],a,run.length,t+.211,1.039,True)
