"""Arts Hill, based on the opening photographs and four separate OSM ways.

The hall's gable and the open steel pavilion are clearly visible in the
photographs. The side doors, canopy spacing and terrace height are estimates.
The pond, archery pitch and roofs each retain their own plan.
"""
from math import atan2, cos, sin, pi, dist
from random import Random
from shapely.geometry import Polygon,Point,LineString
from .model import shift,edges,shade,parts,path_points
from .facade import Elevation,WHITE
from .catalogue import way
from .land import outline,rail
from .trees import shrub,tree
from .circulation import add_walls

DECK=2.05
PINE='273b38'
STEEL='302e30'
CEDAR='764631'
GOLD='bf8a47'
CHALK='ebe7dc'

def pavilion(w,p):
    """Use end midpoints for a ridge. The long hall tapers in plan."""
    studio=w.key=='ART'
    if studio:
        start=(353.35,42.03)
        end=(379.715,102.32)
    else:
        start=(362.35,43.3)
        end=(384.065,31.925)
    length=dist(start,end)
    a=atan2(end[1]-start[1],end[0]-start[0])
    yaw=a-pi*.5
    def pos(u,v):return shift(start,yaw,u,v)
    def pt(u,v,h):return (*pos(u,v),h)
    def edge(y):
        return 6.23+1.17*y/length if studio else 6.03
    eave=6.154 if studio else 5.898
    ridge=7.885 if studio else 7.386
    def z(x,y):return ridge-abs(x)*(ridge-eave)/edge(y)
    w.slab(p,.026,DECK-.22,'686057','slate')
    w.slab(p.buffer(.357,join_style=2),DECK-.229,DECK+.048,'cccac1','paving')
    metal=CEDAR if studio else STEEL
    n=14 if studio else 5
    # Two broad slopes, visible roof underside, a dark rounded ridge,
    # closely spaced cap courses, purlins, gutters and exposed truss ends.
    for side in (-1,1):
        lo=-.71
        hi=length+.77
        u=side*edge(lo)
        v=side*edge(hi)
        slope=[pt(0,lo,ridge),pt(u,lo,eave),pt(v,hi,eave),pt(0,hi,ridge)]
        if side<0:slope.reverse()
        w.face(slope,'224744' if studio else '344846','roof')
        w.face([(x,y,b-.145) for x,y,b in reversed(slope)],'7e583e' if studio else '8f8882','timber' if studio else 'roof')
        for j in range(29):
            x1,x2=u*(j+.5)/29,v*(j+.5)/29
            h=ridge-(ridge-eave)*(j+.5)/29
            w.bar(pt(x1,lo,h-.178),pt(x2,hi,h-.178),.083,.076,metal,'frame',1)
        for j in range(round(length/.176)+8):
            y=lo+.176*j
            roof=side*edge(y)
            w.bar(pt(0,y,ridge+.041),pt(roof,y,eave+.036),.087,.068,'2d504c' if j%3 else '3a5753','roof',1)
        for k in range(8):
            t=(k+.85)/8
            h=ridge-(ridge-eave)*t
            w.bar(pt(u*t,lo,h+.012),pt(v*t,hi,h+.012),.028,.034,'212e2e','metal',1)
        for y in (lo,hi):
            w.bar(pt(0,y,ridge-.06),pt(side*edge(y),y,eave-.073),.17,.264,PINE,'metal')
            for i in range(7):
                x=side*edge(y)*i/7
                w.pole(pos(x,y),z(x,y)+.085,z(x,y)+.294,.011,'787971','metal',2)
            w.bar(pt(0,y,ridge+.296),pt(side*edge(y),y,eave+.295),.016,.016,'989995','metal',1)
        w.bar(pt(u,lo,eave-.087),pt(v,hi,eave-.087),.183,.249,'343131','metal')
        for j in range(n+1):
            y=.41+j*(length-.82)/n
            col=side*(edge(y)-1.01)
            if studio:
                w.pole(pos(col,y),DECK+.01,eave+.078,.184,GOLD,'metal')
                w.pole(pos(col,y),DECK,DECK+.182,.22,'6e6250','stone')
            else:
                w.box(pos(col,y),(DECK+eave)*.5,.146,.146,eave-DECK+.1,STEEL,yaw,'metal')
                w.box(pos(col,y),DECK+.096,.281,.284,.158,STEEL,yaw,'metal')
                # Horizontal ties and diagonal supports around a completely
                # open shooting apron, including the brown rolled screens.
                w.bar(pt(0,y,eave-.145),pt(col,y,eave-.145),.154,.132,STEEL,'metal')
                w.bar(pt(col*.24,y,eave-.143),pt(col*.62,y,z(col*.62,y)-.27),.129,.117,STEEL,'metal')
                w.bar(pt(col*.62,y,z(col*.62,y)-.27),pt(col*.998,y,eave-.147),.097,.112,STEEL,'metal')
                if j<n:
                    q=pos(col,y+(length-.82)*.5/n)
                    w.box(q,eave-.394,.067,(length-.82)/n-.082,.579,'936a37',yaw,'timber')
            w.bar(pt(0,y,ridge-.286),pt(side*edge(y),y,eave-.266),.167,.216,metal,'frame')
            if j%4==0:
                drain=pos(side*(edge(y)-.201),y)
                w.pole(drain,DECK,eave,.053,'55463c','metal')
                w.bar(pt(side*edge(y),y,eave-.13),(*drain,eave-.439),.123,.123,'645f58','metal')
    w.box(pos(0,length*.5),ridge+.042,.293,length+1.74,.196,'203d39',yaw,'roof')
    for j in range(n):
        y=.41+(j+.5)*(length-.82)/n
        for x in (-2.26,2.26):
            h=z(x,y)
            w.pole(pos(x,y),h-.801,h-.101,.024,STEEL,'metal',1)
            w.pole(pos(x,y),h-.891,h-.732,.227,'95948d','metal')
            w.pole(pos(x,y),h-.924,h-.883,.21,'fff4cc','lamp')
    if studio:
        chamber(w,start,a,length,pos,pt,z)
    else:
        w.exclusion.append(p)
        for j in range(n+1):
            y=.41+j*(length-.82)/n
            add_walls(w,[(Point(pos(0,y)).buffer(.139,quad_segs=1),DECK,eave)])
            w.box(pos(0,y),(DECK+ridge)*.5,.158,.161,ridge-DECK-.31,STEEL,yaw,'metal')
        for j in range(8):
            y=(j+.5)*length/8
            w.box(pos(-3.417,y),DECK+.056,.418,.097,.015,'a6382a',yaw,'mark')

def chamber(w,start,a,length,pos,pt,z):
    # A central enclosed room leaves shaded, covered walks on both sides.
    size=3.694
    core=Polygon([pos(x,y) for x,y in [(-size,0),(size,0),(size,length),(-size,length)]])
    add_walls(w,[(core,.012,7.73)])
    w.slab(core,DECK,6.37,CHALK,'stone')
    for y in (0,length):
        wall=[pt(-size,y,6.361),pt(size,y,6.361),pt(size,y,z(size,y)-.141),
              pt(0,y,z(0,y)-.149),pt(-size,y,z(size,y)-.141)]
        if y>0:wall.reverse()
        for j in range(1,4):
            w.face([wall[0],wall[j],wall[j+1]],CHALK,'stone')
    f=Elevation(w,pos(-size,0),a-pi*.5,2*size)
    f.sign('艺峯',5.692,.066,1.747,3.196,'202025')
    f.sign('ARTS HILL',3.759,.069,3.206,.482,'252326')
    w.pole(pos(0,-.45),7.869,9.485,.017,'888a8e','metal',1)
    # Red groundcover under the wall in the opening photograph.
    f.box(size,2.167,.572,8.751,.209,1.05,'d2cabe','stone')
    f.box(size,2.313,.559,8.481,.186,.886,'744035','meadow')
    rng=Random(633)
    for i in range(104):
        q=f.at(rng.uniform(-.44,7.84),rng.uniform(.146,.923))
        shrub(w,q,rng.uniform(.177,.334),2.341,rng.choice(('874739','863a34','5e722a','c64e48')),'bush',.355,1)
    for side in (-1,1):
        wall=Elevation(w,pos(size*side,0 if side>0 else length),a if side>0 else a+pi,length)
        wall.band(2.339,.113,.466,.231,'5b5854','slate')
        pitch=length/14
        for j in range(14):
            x=pitch*(j+.5)
            wall.box(x,6.382,.159,pitch,.294,.337,'74503c','timber')
            wall.box(x-pitch*.5,4.337,.129,.122,4.13,.284,'826043','timber')
            if j in (2,8,12):
                wall.box(x,3.583,.197,2.472,2.9,.362,'593225','timber')
                for sign in (-1,1):
                    u=x+sign*.591
                    wall.box(u,3.608,.396,1.111,2.804,.131,'7d4930','timber')
                    wall.glass(u,4.084,.471,.897,1.487,1,'3d5554',.081)
                    for k in range(3):
                        wall.box(u,3.61+.47*k,.555,.892,.041,.055,'6c422e','timber',1)
                    wall.box(u,4.077,.547,.046,1.461,.065,'724b32','timber',1)
                    wall.box(x+sign*.133,3.479,.557,.031,.339,.076,GOLD,'metal')
                wall.box(x,2.18,.608,2.687,.165,1.177,'a39077','stone')
            elif j%5!=1:
                wall.box(x,4.354,.158,2.564,2.147,.346,'74462e','timber')
                wall.glass(x,4.354,.364,2.376,1.936,3,'566158',.067,True)
                for k in range(12):
                    h=.184 if j%4==0 else .073
                    wall.box(x,5.274-h*k,.468,2.342,.047 if h>.1 else .053,.044,'c29c5b','timber',1)
                wall.box(x,3.243,.302,2.785,.147,.63,'88725c','stone')
    return core

def courtyard(w):
    from .grounds import grade,bench
    from .landmarks import stairs
    w.use('Arts_path')
    # Fit a raised pad to the two structures and the top landing reached by
    # the mapped steps. Its apron receives a return flight towards the pond.
    court=next(parts(way(1201625881)))
    hall=w.sites['ART'][2]
    gallery=w.sites['ART-S'][2]
    pad=Polygon([(344.7,42.17),(351.52,34.793),(380.98,24.469),(397.45,61.84),
                 (400.2,83.2),(391.81,99.31),(374.61,108.65),(368.66,100.74)])
    pad=pad.union(hall.buffer(.63)).union(gallery.buffer(.63)).union(court.buffer(.468))
    wing_stairs=[((349.32,62.471),(353.817,60.442),3.341),
                 ((364.04,96.89),(368.593,94.921),3.338)]
    for foot,head,width in [*wing_stairs,((341.39,26.73),(352.12,36.41),4.8)]:
        pad=pad.difference(LineString([foot,head]).buffer(width/2+.027,cap_style=2))
    w.exclusion.append(pad.buffer(.87))
    for p in parts(pad):
        w.slab(p,.034,DECK-.126,'8d7862','slate')
        w.slab(p,DECK-.131,DECK,'c9c5bd','paving')
        w.access['decks'].append([outline(p),DECK])
    for foot,head,width in wing_stairs:
        stairs(w,foot,head,.129,DECK+.012,width)
    # Archery lawn and its low back wall. Entries from the side are open.
    w.use('ART-S')
    w.slab(court,DECK,DECK+.028,'899444','meadow')
    w.exclusion.append(court)
    q,a,l=next((p,a,l) for p,a,l in edges(court) if a>2.51)
    f=Elevation(w,q,a,l)
    f.band(DECK+1.153,.145,2.341,.389,'e0d9ca','stone')
    f.band(DECK+2.275,.062,.14,.976,PINE,'roof')
    f.box(l*.5,DECK+1.221,-.106,l-2.073,1.396,.26,'534435','timber')
    for j in range(7):
        x=1.98+j*(l-3.96)/6
        f.box(x,DECK+1.201,-.276,1.326,1.177,.19,'ac8e5b','timber')
        for k,(diam,col) in enumerate([(1.02,'eee9da'),(.815,'2c3139'),(.643,'3873aa'),(.409,'b63032'),(.179,'f7c735')]):
            # A laminated target is a flat disk in the vertical plane.
            for m in range(42):
                def v(angle):
                    return (*f.at(x+cos(angle)*diam/2,-.375-.009*k),DECK+1.21+sin(angle)*diam/2)
                w.face([(*f.at(x,-.375-.009*k),DECK+1.21),v((m+1)*pi/21),v(m*pi/21)],col,'mark')
    # Behind the field the hill side is held back by a dark wall and fence.
    q=(388.65,37.86)
    a=1.196
    w.box(shift(q,a,22.14),3.782,44.29,.354,3.71,'787a6f',a,'slate')
    rail(w,q,a,44.29,5.625,1.103,False,True)
    for i in range(8):
        pos=shift(q,a,3.19+i*5.38,1.57)
        tree(w,pos,5.5+i%3*.83,DECK,'slim','Arts_grove')
    w.use('Arts_path')
    pond(w)
    bench(w,(351.49,72.239),1.201,.22)
    bench(w,(356.71,87.55),1.201,.174)
    w.exclusion.append(Polygon([(334,57.3),(350,53),(369,103),(352,111),(342,104)]))

def pond(w):
    from .grounds import grade
    # The long, narrow arms in the map are continuous with the rectangular pool.
    p=way(1378319853)
    margin=p.buffer(1.064,join_style=2).difference(w.roads).difference(p)
    w.slab(margin,.047,.219,'d6d2c6','paving')
    w.slab(p.buffer(.176,join_style=2).difference(p),.087,.258,'e8e4da','stone')
    w.slab(p,.138,.138,'578a70','water')
    w.water.append([outline(p),[]])
    q=(343.33,80.42)
    a=atan2(5.08,1.97)
    f=Elevation(w,q,a,dist(q,(345.3,85.5)))
    for k in range(19):
        d=-.0021*k*k
        f.box(f.l/2,.168+k*.109,d,f.l,.127,.396,'343f3b' if k%3 else '394745','slate')
        f.box(f.l/2,.211+k*.109,d+.194,f.l,.013,.064,'799485','metal',1)
    f.band(2.229,-.736,.124,.438,'45574c','metal')
    for x in (0,f.l):
        w.bar((*f.at(x,.149),.16),(*f.at(x,-.58),2.32),.246,.271,'374043','slate')
    # Water lilies at the near edge. The clumps around the cascade are bamboo.
    rng=Random(985)
    for x in (.74,4.26):
        for i in range(28):
            center=f.at(x+rng.uniform(-.47,.42),rng.uniform(7.24,8.46))
            if not p.contains(Point(center)):continue
            w.item('round',center,.164+i*.001,rng.uniform(.131,.264),.165,.024,
                   rng.choice(('486229','638343','6e892f')),rng.uniform(0,pi),'turf',1,rng.uniform(-.21,.21))
    for x in (-.97,6.6):
        for i in range(22):
            h=rng.uniform(1.589,3.851)
            pos=f.at(rng.uniform(-.93,.93)+x,rng.uniform(-1.216,-.467))
            w.pole(pos,.064,h,.016,'79753b','bark',1)
            for j in range(9):
                b=rng.uniform(.356,.96)*h
                end=shift(pos,rng.uniform(0,pi*2),rng.uniform(.137,.372))
                w.bar((*pos,b),(*end,b+.097),.015,.016,'705d39','bark',1)
                shrub(w,end,.376,b,shade('659442',rng.uniform(.66,1.07)),'tuft',.241,1)
    # Planted incline and ochre retaining wall below the dormitory.
    edge=LineString([(326.04,113.79),(313.04,56.62)])
    for v,yaw in path_points(edge,6.72,2.051):
        if w.base.distance(Point(v))<1.61:continue
        tree(w,v,6.112,1.694,'broad','Arts_grove')
    w.use('Arts_path')
    a=atan2(57.17,13)
    q=(313.04,56.62)
    l=58.62
    belt=Polygon([shift(q,a,x,y) for x,y in ((0,-1.02),(l,-1.02),(l,-17.19),(0,-17.19))])
    def height(x,y):
        d=(x-q[0])*sin(a)-(y-q[1])*cos(a)
        return max(.121,1.792-(d-1.02)*.102)
    grade(w,belt,height,.061,'92a35d','meadow',True)
    # A short level shoulder lets the visitor turn along the wall.
    shoulder=LineString([shift(q,a,x,-.61) for x in (0,l)]).buffer(.446,cap_style=2)
    w.slab(shoulder,.06,1.792,'8ea054','meadow')
    w.access['decks'].append([outline(shoulder),1.792])
    w.access['ramps'].append([shift(q,a,l*.5,-17.18),shift(q,a,l*.5,-1.02),.144,1.792,l])
    w.exclusion.append(belt)
    for start,stop in ((0,17.176),(21.142,l)):
        w.box(shift(q,a,(start+stop)/2),1.198,stop-start,.466,2.41,'c79559',a,'stone')
        rail(w,shift(q,a,start),a,stop-start,2.38,.887)
    for q,ht in [((340.767,72.431),5.16),((343.667,93.513),5.49),((333.375,64.56),4.79)]:
        tree(w,q,ht,.151,'broad','Arts_grove')
        for angle in (0,2.094,4.189):w.bar((*shift(q,angle,.984),.112),(*q,2.372),.066,.058,'74563f','timber')
