"""Business and Management Building.

The old plaza photo and the view across the water show the stair shaft at
the end of the road-facing ribbon, followed by a three-storey glazed bay
on posts. The first campus plan supplies the two different angles at this
corner. The veranda and pavilion doors are approximate.
"""
from math import pi,dist
from random import Random
from shapely.geometry import Point,Polygon
from .model import parts,edges,shift,shade
from .circulation import add_walls
from .land import outline,rail
from .facade import Elevation,WHITE,TRIM
from .court_wings import portion,rect,FLOOR,CAP

SHAFT=6.217

def setback(w,p):
    """Keep the recess below all three classrooms, wrapping the corner."""
    q,a,l=next((q,a,l) for q,a,l in edges(next(parts(p.simplify(.15)))) if a>1.6 and l>14)
    f=Elevation(w,q,a,l)
    opening=rect(f,SHAFT,16.39,.48,-8.377)
    # The tiled end wall also finishes above grade. A single foot at its
    # outer edge leaves a view below the shaft from the plaza.
    w.management_void=rect(f,-.25,SHAFT+.111,1.65,-3.21)
    w.slab(w.management_void.intersection(p),3.406,3.637,'d8d9cf','frame')
    w.box(f.at(.339,-.253),1.767,.64,.638,3.492,'d4d6ce',a,'frame')
    add_walls(w,[(rect(f,.021,.67,.062,-.573),0.,3.46)])
    w.slab(rect(f,SHAFT,SHAFT+2.643,-8.23,.181),3.347,3.761,WHITE,'frame')
    f.box(SHAFT+1.229,5.231,-.199,2.384,3.125,.429,'39393a','stone')
    f.glass(SHAFT+.689,5.222,.036,1.276,2.994,1,'344856',.076,True)
    f.box(SHAFT+1.777,5.189,.347,.847,3.167,.758,'c18952','surface')
    # The fins stand on a deep white soffit with a recessed light at
    # each corner. Individual columns are present in the walking model.
    cover=rect(f,SHAFT,l+.692,1.027,-8.397)
    w.slab(cover,6.786,7.185,'ebe9e3','frame')
    w.slab(opening,.071,.123,'c0bfbb','paving')
    for i,u in enumerate((SHAFT+.639,l-.557)):
        for d in (-.717,-7.489):
            # The shaft is the support at the inner corner.
            if i==0 and d < -6:continue
            pt=f.at(u,d)
            w.pole(pt,.119,6.82,.358,'f4f4ec','frame')
            w.pole(pt,.123,.287,.399,'acaaa3','stone')
            w.pole(pt,6.592,6.828,.39,'dbdcd6','frame')
            add_walls(w,[(Point(pt).buffer(.433,quad_segs=3),0.,6.846)])
    for z in (6.724,):
        for x in (7.836,10.643,13.419):
            for d in (-1.802,-4.269,-6.32):
                w.box(f.at(x,d),z,.532,.519,.131,'c3c1bd',a,'metal',1)
                w.box(f.at(x,d),z-.075,.449,.446,.041,'ffeac7',a,'lamp',1)
    for i in range(11):
        f.box((SHAFT+l)/2,6.775,-.243-i*.687,l-SHAFT,.024,.025,'96958f','metal',1)
    # The grey service stair turns into the undercroft, opposite the
    # glazed lobby wall. A pair of doors sits within the deeper return.
    back=Elevation(w,f.at(SHAFT,-8.377),a,l-SHAFT)
    side=Elevation(w,f.at(SHAFT,-.02),a+pi/2,8.38)
    side.band(3.468,.068,6.855,.145,'7a797b','slate')
    side.box(3.824,1.524,.167,1.791,2.831,.127,'a29e96','metal')
    side.box(3.824,1.52,.239,.018,2.751,.04,'49494c','metal')
    for i in range(4):
        side.box(1.04+i*1.71,5.106,.211,.789,.824,.317,'464645','screen',1)
    for x in (-.106,.106):
        side.box(3.824+x,1.37,.352,.043,.49,.132,'dbdfd8','metal',1)
    back.band(3.458,.04,6.756,.128,'575456','slate')
    back.glass(back.l*.5,1.778,.16,back.l-.325,3.189,8,'365567',.082,True)
    back.glass(back.l*.5,5.29,.172,back.l-.328,2.782,8,'435d64',.083,True)
    back.band(3.599,.173,.442,.43,'d6d8d0','frame')
    back.box(back.l*.5,1.433,.242,back.l-.275,.055,.067,'a9b1ac','metal',1)
    for i in (-1,1):
        back.box(back.l*.5+.094*i,1.251,.282,.043,.576,.031,'babbb6','metal',1)
    # Set the rooftop air-conditioning line back too. No shaft passes
    # through the observation terrace.
    roof=rect(f,SHAFT,l+.15,.16,-7.991)
    return opening,roof

def shaft(f):
    """Cool grey mosaic, thin slot, straight expansion joints and cap."""
    l=f.l
    f.band(12.751,.114,18.665,.27,'918e92','slate')
    f.band(22.071,.196,.177,.509,'96979a','metal')
    f.band(22.155,.14,.049,.625,'ddd9cf','metal')
    for z in (3.538,7.153,11.514,15.73,20.03):
        f.band(z,.259,.022,.028,'504c4e','metal',1)
    x=1.702
    f.box(x,12.303,.29,.903,12.385,.234,'424244','metal')
    for k in range(3):
        z=8.342+k*4.032
        f.glass(x,z,.397,.729,3.317,1,'425866',.066,True)
        f.box(x,z-.762,.487,.713,.087,.079,'404547','metal')
        f.box(x,z+1.928,.411,.788,.604,.13,'c7c6bf','frame')
    for x in (.461,l-.377):
        f.box(x,11.031,.255,.021,22.064,.044,'655e5b','metal',1)

def east_face(f):
    from .classroom_windows import bays
    shaft(portion(f,0,SHAFT))
    box=portion(f,SHAFT,f.l)
    bays(box,FLOOR,CAP,3,6)
    # Switch from solid concrete to the lightweight canopy visible above
    # the tall bays on the lakeward side.
    box.band(6.943,.144,.446,1.809,'e9e9e4','frame')
    rail(f.w,box.at(0,.769),box.a,box.l,CAP+.169,1.077,True)

def west_face(f):
    from .court_wings import fins
    fins(f,3.572,CAP,4,5,True)
    f.band(1.743,.127,3.457,.281,'716a6b','slate')
    f.glass(f.l/2,1.793,.249,f.l-.485,3.215,6,'45656a',.065,True)


def footbridge(w,p):
    """Covered bridge outside T1. The stair opening continues above it."""
    z=3.675
    levels=(z,7.19)
    f=next(Elevation(w,q,a,l) for q,a,l in edges(next(parts(p))) if l>14 and a>1.35)
    width=p.area/f.l
    w.slab(p,.021,.121,'babdb6','paving')
    for i,h in enumerate(levels):
        top=i==len(levels)-1
        w.slab(p,h-.447,h-.064,'dedbd4','frame')
        w.slab(p,h-.064,h,'bcb8ae','roof' if top else 'paving')
        for q,a,l in edges(next(parts(p))):
            if l<12: continue
            s=Elevation(w,q,a,l)
            s.band(h-.11,.067,.439 if top else .597,.292,WHITE,'frame')
            s.band(h+.096,.139,.053,.238,'cdcdc6','frame')
            if top:continue
            rail(w,s.at(0,-.041),a,l,h+.148,1.093,True)
            for pos in (1.53,7.64,13.744):
                pt=s.at(pos,-.541)
                w.pole(pt,h-.031,levels[i+1]-.328,.224,'e5e5df','frame')
                if i==0:
                    w.pole(pt,.12,h-.39,.231,'d2d3cd','stone')
                    add_walls(w,[(Point(pt).buffer(.283,quad_segs=3),.091,h-.29)])
        # Keep the light slots and slim slats separate, even seen from below.
        n=round((width-.43)/.116)
        for j in range(n):
            d=-width*(j+.5)/n
            f.box(f.l/2,h-.492,d,f.l-.52,.094,.048,'b2a99d', 'metal',1)
        for u in (2.14,6.29,10.49,14.61):
            f.box(u,h-.552,-width*.5,.37,.031,.37,'fff0d6','lamp',1)
        if not top:w.access.setdefault('high',[]).append([outline(p),h])
    w.exclusion.append(p.buffer(1.406))

def garden(w):
    """Lower beds seen directly below the bronze T1 lettering."""
    from .trees import shrub
    from .grounds import bench
    w.use('T1_garden')
    rng=Random(9253)
    w.exclusion.append(Polygon([(85,-131),(132,-128),(131,-111),(116,-99),(86,-111)]))
    # Leave the covered thresholds and the diagonal bridge to LRC free.
    corners=[(91.944,-122.446),(108.759,-121.328),(106.41,-115.73),(92.41,-116.56)]
    garden=Polygon(corners)
    w.slab(garden,.026,.259,'bebbb3','stone')
    w.rim(garden,.252,.301,.127,'cdccc5','frame')
    w.slab(garden.buffer(-.158,join_style=2),.26,.271,'443029','bark')
    w.exclusion.append(garden)
    # The road camera and the courtyard camera see separate beds.
    for i in range(4):
        for j in range(67):
            u=j*.249+rng.uniform(-.056,.056)
            d=i*.34+rng.uniform(-.064,.073)
            point=shift(corners[0],.066,u+.203,.234+d)
            if not garden.contains(Point(point)):continue
            shrub(w,point,rng.uniform(.877,1.41),.252,rng.choice(('557d26','416822','75a238','3d6d1b','659625')),
                  'lily',rng.uniform(.817,1.16),1)
    for i in range(4):
        for j in range(32):
            point=shift(corners[0],.066,.547+j*.474+rng.uniform(-.23,.22),2.016+i*.814+rng.uniform(-.32,.263))
            if garden.buffer(-.131).contains(Point(point)):
                shrub(w,point,rng.uniform(.83,1.251),.264,rng.choice(('537522','6f962b','5e8838','4c7a2b')),
                      'lily',rng.uniform(.927,1.324),2)
    for j in range(56):
        pt=shift(corners[0],.066,.519+j*.247,5.154)
        shrub(w,pt,rng.uniform(.76,1.041),.248,rng.choice(('59863b','4a672b','799534')),'bush',.841,1)
    bench(w,(94.411,-115.259),.072,.11,True)
    bench(w,(104.644,-114.622),.072,.11,True)

def terrace(w,p,t):
    """Striped walk above the retaining wall at the southeast corner."""
    from .landmarks import stairs
    z=t+.073
    face=next(Elevation(w,q,a,l) for q,a,l in edges(p) if .84<a<.91)
    west=next(Elevation(w,q,a,l) for q,a,l in edges(p) if -1.60<a<-1.5)
    w.slab(p,.044,t-.079,'626066','slate')
    w.slab(p,t-.079,z,'c6c4ba','paving')
    w.access.setdefault('high',[]).append([outline(p),z])
    # Pale crossbands on a triangular apron. Every strip terminates on
    # the actual sloping perimeter of the terrace.
    for i in range(13):
        d=2.33*i+.29
        band=rect(face,d,d+.857,-23.9,-.212).intersection(p)
        if band.area>.06:
            w.slab(band,z,z+.009,'eee8d8','stone')
    face.band(z-.008,.022,.242,.496,'aeaba7','stone')
    face.band(z-.146,.225,.084,.156,'666565','metal')
    rail(w,face.at(.156,-.091),face.a,face.l-.368,z+.061,1.041,True)
    # Join the grade at the western edge. A flat top landing remains
    # under the sunshade of the second-storey classrooms.
    stairs(w,(95.543,-152.825),(106.535,-152.589),.11,z,10.761,True,'c5c3bb')
    for x in (.196,13.36):
        length=1.889
        rail(w,west.at(x,-.149),west.a,length,z,1.059,True)
    for i in range(2):
        u=1.611+i*2.16
        face.box(u,1.789,.171,1.469,2.914,.314,'55585a','screen')
    for q,a,l in edges(p):
        if -.65<a<-.59:
            rail(w,shift(q,a,.124,.13),a,l-.26,z,1.058,True)
    w.exclusion.append(p.buffer(.624))
    # Ramp side cheek walls alongside the running surface.
    for x in (2.024,13.166):
        for i in range(23):
            h=.372+(i+1)*(z-.11)/23
            west.box(x,h/2,10.754-(i+.5)*11/23,.263,h,.486,'797978','slate')
