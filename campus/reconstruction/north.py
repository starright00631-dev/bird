"""Phase II academic cluster. Dimensions follow the mapped wings.

The architects' north-east design view shows a broad opening on each teaching
block between two screened bays, deep office ribbons and framed roof arrays.
All counts below are interpretations of design views. Completion is uncertain.
"""
import math
import shapely
from shapely.geometry import Point,LineString,Polygon
from .model import parts,edges,shift,rectangle,sin,cos,TAU,path_points
from .facade import Elevation, WHITE, TRIM, METAL
from .land import outline,rail
from .circulation import podium

def solar(w,q,a,l,d,t):
    """A small bank of collectors with a frame and a separate service aisle."""
    w.box(q,t+.184,l+.16,d+.14,.32,'a9aaa8',a,'metal')
    rows=max(1,round(d/2.46))
    for k in range(rows):
        pt=shift(q,a,0,(k+.5-rows/2)*d/rows)
        w.box(pt,t+.49,l,d/rows-.09,.22,'374e67',a,'solar')
        w.box(shift(pt,a,0,d/rows*.5),t+.62,l,.085,.14,TRIM,a,'frame')
    count=max(1,round(l/1.54))
    for i in range(count+1):
        w.box(shift(q,a,(i/count-.5)*l),t+.607,.056,d,.084,'a0afb6',a,'metal',1)

def lab_end(f,b,t,h,east):
    l=f.l
    for floor in range(5):
        z=b+(floor+.5)*h
        f.glass(l*.5,z,.09,l-.4,h-.07,14,'456070',.083)
        f.band(z+.49*h,.22,.39,.56,'626969','metal')
        f.band(z+.22*h,.218,.094,.48,'323940','frame',1)
    f.band(t,.81,.82,1.89,WHITE,'stone')
    for s in (-1,1):
        f.box(l*.5+s*(l*.5-.4),(b+t)/2,.49,.74,t-b,1.27,WHITE,'frame')
    # Side of the core is wrapped with an aluminium veil. Depth and spacing
    # stay distinct from the mullions just behind it.
    center=l*(.695 if east else .31)
    f.box(center,(b+t)*.5,.36,l*.426,t-b-.72,.29,'737780','metal')
    for j in range(33):
        f.box(center+(j-16)*l*.01279,(b+t)*.5,.63,.133,t-b-.81,.54,'aaaba7','metal',1)
    for x in (center-l*.214,center+l*.214):
        f.box(x,(b+t)*.5,.532,.158,t-b,.65,'e6e6e4','frame')
    if east:f.door(l*.273,b,.29,4.82)

def lab_side(f,b,t,h,x,l,core):
    dark='505a69'
    top=b+h
    f.box(x,b+.5*h,.15,l,h,.34,dark,'stone')
    if l>5.1:
        f.glass(x,b+h*.482,.391,l-.83,2.75,max(2,round(l/1.62)),'476377',.061,True)
    if core:
        f.box(x,(t+top)*.5,.17,l,t-top,.39,dark,'stone')
        width=l-.74
    else:
        # The white outer frame stands proud of the glass, leaving the
        # double shadow line characteristic of the long elevations.
        width=l-min(5.68,l*.31)
        for s in (-1,1):
            f.box(x+s*(l+width)/4,(top+t)/2,.752,(l-width)/2,t-top,1.58,WHITE,'stone')
        f.box(x,top+.65,.75,l,1.3,1.55,WHITE,'stone')
    for j in range(4):
        z=top+h*(j+.5)
        f.glass(x,z,.49,width,h-.62,max(2,round(width/1.54)),'405d6c',.081)
        f.box(x,z+.5*h,.82,width,1.78 if not core else 1.05,1.41,WHITE if not core else dark,'frame')
        f.box(x,z-.16,.94,width,.107,.79,'b8c3ca','metal')
        if not core:
            f.box(x,z+.41,1.05,width,.147,.95,'858e96','metal',1)
            f.box(x,z-.99,.751,width,.098,.55,'495a66','metal',1)

def laboratory(w,p,b,t):
    w.slab(p,b,t,'68727c','stone')
    h=(t-b)/5
    for q,a,l in edges(p):
        f=Elevation(w,q,a,l)
        if 22<l<25:
            lab_end(f,b,t,h,sin(a)>0)
        elif l>44:
            spans=[33.46,9.31,l-42.77]
            if cos(a)<0:spans.reverse()
            x=0
            for j,span in enumerate(spans):
                lab_side(f,b,t,h,x+.5*span,span,j==1)
                x+=span
        elif l>4:
            if l<11:
                f.band((b+t)/2,.12,t-b,.27,'666e75','stone')
                f.glass(l/2,t-.54*h,.34,l-.8,h*.65,5,'506879',.07)
            else:
                lab_side(f,b,t,h,l/2,l,False)
    w.slab(p.buffer(.94,join_style=2),t-.44,t+.05,WHITE,'stone')
    w.slab(p,t+.04,t+.08,'aeb2af','roof')
    w.rim(p.buffer(.77,join_style=2),t-.03,t+.93,1.04,WHITE,'frame')
    q,a,l,d=rectangle(p)
    # The continuous perimeter and the central maintenance path read
    # separately in aerial photographs. Keep the side strip unobstructed.
    for k in range(7):
        x=(k-3)*(l-5.62)/7
        for s in (-1,1):
            pt=shift(q,a,x,s*(d*.208))
            solar(w,pt,a,(l-6.7)/7-.3,d*.351,t+.08)
        w.box(shift(q,a,x+(l-5.62)/14),t+.64,.25,d-.81,.58,'e3e3da',a,'surface')
    for s in (-1,1):
        pt=shift(q,a,s*l*.47)
        for j in range(3):
            pos=shift(pt,a,0,(j-1)*3.63)
            w.box(pos,t+.819,1.73,2.91,1.49,'e5e7e4',a,'hvac')
            w.box(pos,t+1.59,1.26,2.33,.137,'6f7e83',a,'screen')

def office(w,p,b,t,n):
    h=(t-b)/n
    w.slab(p,b,t,'56636a','stone')
    # Horizontal ribbons follow every segment of the two curved wings.
    for j in range(n+1):
        z=b+j*h
        w.rim(p.buffer(1.21,join_style=2),z-.44,z+.74,1.52,WHITE,'frame')
        w.rim(p.buffer(.95,join_style=2),z-.61,z-.44,1.17,'898e8f','metal',1)
    for q,a,l in edges(p):
        f=Elevation(w,q,a,l)
        end=abs(cos(a))>.79
        if end:
            f.band((t+b)/2,.87,t-b,1.84,TRIM,'stone')
            for j in range(n):
                f.glass(l*.2,b+h*(j+.56),1.83,min(l*.17,4.22),h*.77,3,'425565',.095)
            for j in range(max(1,int(l*.224))):
                f.box(l-j*2.2-.98,(b+t)/2,1.82,.037,t-b,.057,'9fa4a3','metal',1)
            continue
        count=max(1,round(l/1.52))
        for j in range(n):
            z=b+h*(j+.52)
            f.glass(l/2,z,.28,l,h-.46,count,'3f6171',.086)
            f.band(z+.79,.79,.148,1.36,'deded6','metal')
            f.band(z-.18,.52,.087,.58,'b2bec6','metal',1)
            if sin(a)>0 and j in (2,4) and l>11:
                f.box(l*.72,z-.977,.92,3.18,.65,.66,'82a143','turf')
        if sin(a)>.69:
            nbank=max(1,round(l/5.16))
            for i in range(nbank):
                mid=shift(q,a,(i+.5)*l/nbank,9)
                if p.contains(Point(mid)):
                    solar(w,mid,a,max(.68,l/nbank-.21),11.83,t+.12)
    w.slab(p,t,t+.09,'b5b6ae','roof')
    w.rim(p,t+.09,t+.92,.6,WHITE,'frame')
    w.rim(p.buffer(-1.14,join_style=2),t+.1,t+.64,.35,TRIM,'metal')

def academic_link(w,p,b,t,n):
    w.slab(p,b,t,'9da4a9','stone')
    h=(t-b)/n
    for q,a,l in edges(p):
        f=Elevation(w,q,a,l)
        if l<7:continue
        f.band(t,.18,.48,.56,TRIM,'frame')
        for j in range(n):
            z=b+h*(j+.5)
            f.glass(l/2,z,.13,l-.12,h*.61,max(1,round(l/1.46)),'465d68',.056,True)
            f.band(z-.47*h,.21,h*.43,.47,'989ba0','metal')
            f.band(z+.27*h,.39,.11,.82,'d7d6d0','frame')
    w.rim(p,t,t+.54,.22,TRIM,'stone')
    w.slab(p.buffer(-.23,join_style=2),t,t+.05,'aaaca7','roof')

def court(w):
    """Approach stairs, raised paths and a sunken formal court."""
    from .catalogue import WAYS
    from .grounds import span,bed,bench
    from .circulation import NORTH_STEPS,flight
    from .landmarks import stairs
    w.use('N-BASE')
    cuts=[]
    for i in (1384101162,1384101163,*NORTH_STEPS,1446422778):
        start,end=flight(i)
        t=4.612 if i==1446422778 else 4.72
        w.use('N-OFFICE' if i==1446422778 else 'N-BASE')
        stairs(w,start,end,.13,t,7.8)
        direction=math.atan2(end[1]-start[1],end[0]-start[0])
        cuts.append(LineString((start,end)).buffer(4.42))
        if i in (1384101162,1459105127,1446422778):
            # The mapped flights stop beside, or short of, their landing.
            # Give each a wide top tread extending to the podium.
            distance=5.61 if i==1384101162 else 2.34
            slab=LineString((shift(end,direction,-.22),shift(end,direction,distance))).buffer(4.32,cap_style=2)
            w.slab(slab,t-.44,t,'bebdb6','paving')
            w.access.setdefault('high',[]).append([outline(slab),t])
            for x in (-3.63,3.63):
                pt=shift(end,direction,distance*.58,x)
                w.pole(pt,.09,t-.41,.24,WHITE)
            w.exclusion.append(slab)
    w.use('N-BASE')
    for i in (1459105129,1459105141):
        points=WAYS[i]['xy']
        cuts.append(LineString(points).buffer(3.48))
        span(w,points,6.21,lambda x,y:4.69)
    # Broad central stair and green bands between the two mapped flights.
    a=(-327.17,1359.2)
    b=(-346.27,1361.19)
    for j in range(13):
        d=(j+.5)/13
        q=(a[0]+d*(b[0]-a[0]),a[1]+d*(b[1]-a[1]))
        h=.1+(j+1)*4.6/13
        w.box(q,h/2,1.52,15.04,h,'bcb9b3',-.104,'stone')
        w.box(shift(q,-.104,.52),h+.04,.36,15.1,.086,'dad8ce',-.104,'frame')
        for s in (-1,1):
            w.box(shift(q,-.104,-.18,4.45*s),h+.061,.94,6.14,.17,'789646' if j%3 else '8e6041',-.104,'turf' if j%3 else 'timber')
    # The small courts and planting layout are illustrative, inside the
    # documented outline of the central court. No basement is represented.
    line=LineString([(-327,1292),(-321,1321),(-314,1347),(-313,1371),(-319,1397),(-317,1423)])
    plaza=Polygon([(-330,1343),(-314,1337),(-298,1346),(-297,1371),(-310,1386),(-325,1378)])
    path=shapely.union_all([line.buffer(3.1),plaza,
                LineString([(-303,1372),(-307,1390),(-313,1409)]).buffer(2.34)])
    path=path.difference(w.base)
    w.slab(path,.067,.171,'c3c0b5','paving')
    w.exclusion.append(path)
    w.exclusion.append(LineString([(-358,1346),(-307,1365)]).buffer(18.2))
    for side in (-1,1):
        for k in range(3):
            p=shift((-315.96,1359.53),-.12,6.35*(k-1),12.34*side)
            bed(w,p,-.12,5.62,2.09,.164,.47,'6a8e46',True)
            bench(w,shift(p,-.12,0,-1.61*side),-.12,.17)
    for j in range(-4,5):
        p=shift((-311.9,1359.37),-.12,j*2.47)
        w.box(p,.176,.136,18.75,.019,'817f77',-.12,'stone',1)
    rail_cuts=shapely.union_all(cuts+[LineString((a,b)).buffer(7.75)])
    for k in ('N-BASE','N-OFFICE'):
        w.use(k)
        items=w.sites[k][0]
        platform=items[0][0]
        upper=shapely.union_all([g for g,b,t,n,r in items[1:]]+
                              ([w.sites[f'N{i}'][2] for i in range(1,6)] if k=='N-BASE' else []))
        z=items[0][2]+.11
        for part in parts(platform):
            for p,a,l in edges(part):
                if l<.12:continue
                edge=LineString([shift(p,a,.029,.22),shift(p,a,l-.029,.22)])
                free=edge.difference(rail_cuts).difference(upper.buffer(1.45))
                for line in shapely.get_parts(free):
                    if line.length<.25:continue
                    rail(w,line.coords[0],a,line.length,z,1.07,True)
                    if line.length>12 and k=='N-BASE':
                        for pt,theta in path_points(line,9.73,2.41):
                            loc=shift(pt,theta,0,1.38)
                            if upper.distance(Point(loc))>3.45:
                                bed(w,loc,theta,3.65,1.47,z,.46,'739043')
                                bench(w,shift(loc,theta,0,1.15),theta,z,False)
    # Plan-only approach roads at the new gate. The toggle removes them
    # with the design, independent of the mapped open roads.
    w.use('N-GATE')
    roads=shapely.union_all([LineString(WAYS[i]['xy']).buffer(3.63,quad_segs=4)
                              for i in (1459105111,1459105112,1459105116,1384101154)])
    roads=roads.difference(w.base.difference(w.sites['N-GATE'][2])).difference(w.roads)
    w.slab(roads,.037,.145,'777879','asphalt')
    w.exclusion.append(roads)
    w.slab(w.sites['N-GATE'][2].buffer(7.26).difference(roads),.084,.132,'c7c4ba','paving')
