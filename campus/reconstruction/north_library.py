"""Proposed second learning centre and the mapped, curved east entrance.

The Aedas elevations show cuts through the fin screen rather than a gap on
every side. The circular drum on the front coincides with the arc in the
mapped plan. The drawings do not establish an as-built facade or access.
"""
from math import cos, sin, atan2, pi, dist
import random

import shapely
from shapely.geometry import LineString, Point, Polygon

from .model import parts, shift, edges, shade
from .facade import Elevation, METAL, TRIM, WHITE
from .land import outline, rail
from .circulation import add_walls,flight
from .landmarks import stairs,drum
from .grounds import grade

O=(-230.60,1590.64)
A=.3691

def pos(u,v):
    return shift(O,A,u,v)

def poly(*xy):
    return Polygon([pos(x,y) for x,y in xy])

def prism(w,p,b,t,n):
    # Recess the tinted curtain wall from the edge of the terraces. Divide
    # at actual storey heights and keep the glass out of the stair opening.
    w.slab(p,b,t,'3f444a','stone')
    add_walls(w,[(p,b,t)])
    for face in parts(p):
        for q,a,l in edges(face.simplify(.17)):
            if l<.64:continue
            f=Elevation(w,q,a,l)
            pitch=(t-b)/n
            for i in range(n):
                z=b+(i+.5)*pitch
                f.glass(l*.5,z,.12,l,pitch-.12,max(1,round(l/1.57)),'425a68',.077,True)
                f.band(z+.41*pitch,.26,.14,.52,'6e767c','metal',1)
                f.band(z+.5*pitch,.32,.38,.85,'545e67','metal')

def entrance(w,p,b,t):
    # Leave a walkable strip between the room and the top of the stair.
    a,end=flight(1459105117)
    run=atan2(end[1]-a[1],end[0]-a[0])
    landing=shift(end,run,1.35)
    width=17.2
    sill=LineString((end,shift(end,run,7.2))).buffer(width*.5,cap_style=2)
    stair_cut=LineString((a,end)).buffer(width*.5+.2,cap_style=2)
    p=shapely.union_all((p,sill)).difference(stair_cut)
    prism(w,p,b,t,1)
    w.slab(p,t,t+.13,'b6b2a9','paving')
    for g in parts(p):
        w.access.setdefault('high',[]).append([outline(g),t+.13,'N-LRC'])
    stairs(w,a,end,.104,t+.12,width,False,'c29d62')
    w.access.setdefault('designStairs',[]).append(len(w.access['stairs'])-1)
    length=dist(a,end)
    for side in (-1,1):
        inner=side*(.5*width+.33)
        top=shift(a,run,0,inner)
        high=shift(end,run,0,inner)
        for dv in [0,side*8.5]:
            x,y=shift(top,run,0,dv),shift(high,run,0,dv)
            w.bar((*x,.43),(*y,t+.46),.68,.77,WHITE,'frame')
        # Turf banks either side of the broad entrance stair.
        bank=Polygon([top,high,shift(high,run,0,side*8.5),shift(top,run,0,side*8.5)])
        def banklevel(x,y):
            return .133+t*((x-a[0])*cos(run)+(y-a[1])*sin(run))/length
        grade(w,bank,banklevel,.18,'83a153','turf',True)
        w.exclusion.append(bank)
        for j in range(7):
            pt=shift(top,run,(j+.35)*length/7)
            w.box(pt,banklevel(*pt)+.53,.29,.75,.05,'f8edc2',run,'lamp',2)
    w.exclusion.append(poly((-36,-36),(49,-38),(45,3),(-26,3)))
    # These short aprons meet the irregular glass perimeter away from the steps.
    for g in parts(p):
        for q,angle,l in edges(g):
            if l<4.31 or LineString([q,shift(q,angle,l)]).distance(stair_cut)<.34:continue
            f=Elevation(w,q,angle,l)
            f.band(t-.34,.69,.97,1.53,WHITE,'frame')
            f.band(t-.89,.48,.24,1.2,'73726c','metal')
            if l>30:f.door(l*.5,.1,.48,4.1)

def base(w,p,b,t):
    # A dark lobby sits well behind the V-shaped supports. A continuous
    # rounded fascia wraps over the lower roof, interrupted at the front.
    clip=poly((-40,-.05),(52,-.05),(52,63),(-40,63))
    lobby=shapely.intersection(p.buffer(-1.32),clip)
    lobby=lobby.difference(poly((-6,-3),(13,-3),(13,8),(-6,8)))
    prism(w,lobby,b+.13,t-.45,1)
    lip=lobby.buffer(1.42,quad_segs=5)
    w.slab(lip,t-.72,t+.42,'dfded8','frame')
    w.slab(lip.buffer(-.27),t+.42,t+.57,'91a452','turf')
    w.rim(lip,t+.4,t+.66,.31,WHITE,'frame')
    for side in (0,6.2):
        for u in (.64,11.74):
            w.bar((*pos(6.2,side),5.42),(*pos(u,side+1.05),12.85),1.06,1.13,'adada8','metal')
    front=Elevation(w,pos(13,.0),A,38.1)
    front.door(6.2,5.64,.58,6.32)
    for x in (4.,11.68,22.3,34.2):
        front.box(x,8.06,.813,.48,5.32,.92,'aeb1b3','metal')
    w.slab(poly((12,-6.7),(52,-6.7),(52,4),(12,4)),b-.24,b+.12,'b9b4ad','paving')

def cylinder(w,p,r,b,t):
    drum(w,p,r,b,t,'bec2c3','metal')
    for level in (b+.24,t-.37,(b+t)/2):
        drum(w,p,r+.146,level-.13,level+.17,'717478','metal')
    for i in range(48):
        a=pi*i/24
        pt=shift(p,a,r)
        w.box(pt,(b+t)/2,.053,.082,t-b-.21,'e0dedc',a,'metal',1)

def fins(f,start,end,b,t,rng):
    width=end-start
    if width<=0:return
    # Unequal groups of narrow and broad blades, set forward of the glass.
    density=(.48,.29,.24,.66,.33,.52,.27,.43,.32,.61)
    for y in (b,t):
        f.box((start+end)/2,y,.01,width,.26,1.092,'bdbdb7','metal')
    x=start
    j=0
    while x<end-.045:
        pitch=min(end-x,density[j%len(density)]*1.55)
        d=.47+rng.uniform(-.09,.31)
        color=shade(rng.choice(('cecfcf','dddede','c1c1be','d6d6d2')),rng.uniform(.93,1.05))
        f.box(x+pitch*.52,(t+b)/2,.02,pitch*rng.uniform(.55,.83),t-b,d,color,'metal')
        if j%4==2:
            f.box(x+pitch*.77,(t+b)/2,.02+d*.51,.046,t-b,.06,'ededeb','frame',1)
        x+=pitch
        j+=1

def reading_tower(w,p,b,t):
    rng=random.Random(18683)
    well=Point(pos(25,25)).buffer(9.66,quad_segs=18)
    inner=poly((2,2),(48,2),(48,48),(2,48)).difference(well)
    # The wrapped reading floors open onto shaded winter gardens. Cut back
    # the solid floor at the same corners as the alternating screen.
    lower=inner.difference(poly((0,0),(29,0),(29,6),(0,6)))
    levels=[(lower,b,31.94,3),(inner.buffer(-2.13),31.94,39.4,1),(inner,39.4,t,3)]
    for g,bottom,top,n in levels:
        prism(w,g,bottom,top,n)
    origin=[(0,0),(50,0),(50,50),(0,50)]
    faces=[Elevation(w,pos(*q),A+i*pi/2,50) for i,q in enumerate(origin)]
    layout=[
        [(0,13.46,13.1,31.8),(5.31,13.46,31.8,39.44),(0,50,39.44,t),(28.51,50,13.1,31.8)],
        [(0,26.64,13.1,31.8),(26.64,50,13.1,20.03),(0,50,39.4,t),(26.64,50,31.8,39.4)],
        [(0,12.49,13.1,20.03),(0,50,31.8,t),(24.21,50,13.1,31.8)],
        [(0,28.63,13.1,31.8),(0,33.91,39.4,t),(38.1,50,13.1,t),(27.33,33.91,31.8,39.4)]]
    for i,(f,runs) in enumerate(zip(faces,layout)):
        for run in runs:fins(f,*run,rng)
        for y in (13.,31.55,39.35,60.81):
            f.band(y,-1.43,.34,2.82,'616367','metal')
        if i in (0,1,3):
            start,end=((13.6,49.9),(0,26.5),(0,27.3))[(0,1,3).index(i)]
            length=end-start
            rail(w,f.at(start,-.78),f.a,length,31.91,1.08,True)
            f.box(start+length/2,32.26,-1.62,length,.86,1.86,'676962','stone')
            from .trees import shrub
            for k in range(round(length*1.82)):
                u=start+.27+k*.536
                loc=f.at(u,-1.62+rng.uniform(-.38,.38))
                shrub(w,loc,rng.uniform(.68,1.54),32.59,rng.choice(('769440','476839','80a440')),lod=1)
                if k%16==7:
                    w.pole(loc,32.69,34.7,.083,'827259','bark',1)
                    w.item('oak',loc,34.97,3.1,3.1,3.86,'58783d',0.,'leaves',1)
    # Two smooth drums read through the deep cuts in the elevation.
    column=pos(23.92,1.66)
    cylinder(w,column,5.86,12.72,22.12)
    cylinder(w,column,5.53,23.52,31.6)
    drum(w,column,5.28,22.1,23.52,'2b4151','glass')
    cylinder(w,pos(39,3.46),5.1,36.43,39.27)
    cylinder(w,pos(45.14,38.47),5.59,11.49,28.96)
    for x in (5.14,14.86):
        w.bar((*pos(x,5.6),13.4),(*pos(x-4.31,.41),30.85),1.08,1.1,'aba9a1','metal')
    # The circular skylight can also be read from the aerial overview.
    roof=poly((0,0),(50,0),(50,50),(0,50)).difference(well)
    w.slab(roof,t-.54,t,'d3d2ce','roof')
    w.rim(roof,t,t+.56,.36,'e1e1df','frame')
    drum(w,pos(25,25),9.57,36.22,36.39,'354f66','solar')
    for side in (1,3):
        f=faces[side]
        for j in range(9):
            f.box(4.82+j*5.01,t+.48,-2.5,3.81,.72,2.13,'b8b7b2','metal')
            f.box(4.82+j*5.01,t+.87,-2.5,3.37,.12,1.92,'545e61','screen')

def new_library(w,p,b,t,role):
    if role=='deck':entrance(w,p,b,t)
    elif role=='plinth':base(w,p,b,t)
    elif role=='library':reading_tower(w,p,b,t)

def gate(w,p,t):
    # The map has an hourglass-shaped canopy, wider at either end.
    w.slab(p,t-1.04,t,'efeee8','frame')
    w.slab(p.buffer(-.33),t,t+.063,'bcbab4','roof')
    w.slab(p.buffer(-.22),t-1.35,t-1.04,'9c7756','timber')
    for q,a,length in edges(p):
        if length<.81:continue
        f=Elevation(w,q,a,length)
        f.band(t-.428,.14,.88,.318,WHITE,'frame')
        f.band(t-.953,.041,.115,.28,'5c6266','metal')
        if abs(sin(a))>.8:
            f.box(length/2,(t-1.01)*.5,-1.33,length-1.46,t-1.01,2.25,'8c8783','stone')
            for j in range(16):
                f.box(length/2,.72+.472*j,-.152,length-1.46,.042,.1,'67686c','metal',1)
            continue
        for j in range(max(1,round(length/2.3))):
            f.box(length*(j+.5)/max(1,round(length/2.3)),t-1.38,-.76,.21,.081,.21,'f5e8c5','lamp',2)
    q=p.centroid.coords[0]
    axis=.382
    for x in (-25,-13,13,25):
        q0=shift(q,axis,x)
        for s in (-1,1):
            p0=shift(q0,axis,0,s*3.45)
            w.bar((*p0,.13),(*shift(p0,axis,s*2.65),t-1.26),.75,.89,'bebdb6','metal')
    for x in (-17,17):
        mid=shift(q,axis,x)
        w.box(mid,1.82,5.56,8.46,3.72,'657e87',axis,'glass')
        w.box(mid,3.84,6.21,9.16,.38,'d3d3ce',axis,'frame')
        for j in range(7):
            w.box(shift(mid,axis,(j-3)*.84,-4.23),1.88,.09,.14,3.63,METAL,axis,'metal')
