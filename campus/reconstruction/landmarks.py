"""Assemblies drawn from the campus photographs. Metric dimensions are estimates."""
import math
import shapely
from shapely.geometry import LineString, Polygon, Point
from .model import TAU, shift, sin, cos, edges, parts, rectangle, path_points
from .land import rail, outline
from .facade import Elevation, WHITE, TRIM, GLASS, METAL
from . import library

def stairs(w, start, end, b, t, width, handrails=True, stone='c6c5bd', riser=.15, floating=False):
    length=math.dist(start,end)
    angle=math.atan2(end[1]-start[1],end[0]-start[0])
    n=max(1,round(abs(t-b)/riser))
    step=length/n
    for k in range(n):
        q=shift(start,angle,(k+.5)*step)
        z=b+(t-b)*(k+1)/n
        base=z-.35 if floating else min(b,t)-.03
        w.box(q,(base+z)/2,step+.005,width,z-base,stone,angle,'paving')
        w.box(shift(q,angle,-step*.5),z-.018,.063,width,.04,'e6e1d4',angle,'frame',1)
    if handrails:
        for s in (-1,1):
            edge=s*(width*.5-.15)
            x=shift(start,angle,0,edge)
            y=shift(end,angle,0,edge)
            for h in (.94,.5):
                w.bar((*x,b+h),(*y,t+h),.076,.065,'808483','metal')
            for j in range(math.ceil(length/1.62)+1):
                f=j/math.ceil(length/1.62)
                z=b+(t-b)*f
                w.pole(shift(x,angle,length*f),z-.15,z+.94,.033,'727579','metal')
    w.exclusion.append(LineString([start,end]).buffer(width/2+.51,cap_style=3))
    w.access.setdefault('stairs',[]).append([list(start),list(end),b,t,width])

def drum(w,center,r,b,t,col,kind='stone'):
    w.slab(Point(center).buffer(r,quad_segs=28),b,t,col,kind)

def skylight(w,center,r,b):
    drum(w,center,r,b,b+.86,'d3d4cc')
    drum(w,center,r+.18,b+.86,b+1.03,'dedfd6','metal')
    drum(w,center,r-.24,b+1.03,b+1.13,'243c54','solar')
    for i in range(-5,6):
        d=i*r/6
        x=math.sqrt((r-.24)**2-d*d)
        for a in (.18,.18+math.pi/2):
            w.box(shift(center,a,0,d),b+1.15,x*2,.044,.048,'b9bdb6',a,'metal',1)

def reading_room(w,p,b,t):
    # Lower reading rooms face the water. The braced volume cantilevers
    # beyond them. A third, solid wall faces the circulation core.
    inside=next(parts(p.buffer(-1.87,join_style=2)))
    w.solids.append(['LRC',0,b,outline(inside),[]])
    w.slab(inside,0,b,'444d4c','stone')
    for q,a,l in edges(inside):
        f=Elevation(w,q,a,l)
        for low, high in ((.12,5.14),(5.14,b)):
            floor=high-low
            f.glass(l/2,(high+low)/2,.23,l,floor-.13,round(l/1.62),'407481',.097,True)
            f.band(high-.11,.52,.27,1.26,WHITE,'frame')
            f.band(low+.49,.32,.073,.16,'708488','metal')
        if cos(a)>.7:
            library.lobby(w,f,b,t)
        for i in range(6):
            u=(.049,.197,.358,.463,.702,.948)[i]*l if cos(a)>.7 else 1.66+i*(l-3)/5
            f.box(u,b/2,.64,.41,b,.49,WHITE)
    w.slab(p,b,t,'315364','stone')
    w.slab(p.buffer(.94,join_style=2),b-.22,b+.28,'eeece1','frame')
    w.slab(p.buffer(1.04,join_style=2),t-.19,t+.43,WHITE,'frame')
    for q,a,l in edges(p):
        f=Elevation(w,q,a,l)
        front=cos(a)>.7
        back=sin(a)<-.7
        if cos(a)<-.7:
            library.wall(w,f,b,t)
            continue
        start=0 if not back else 5.88
        if start:f.box(start/2,(b+t)/2,.19,start,t-b,.4,WHITE,'stone')
        n=19 if front else 17 if back else 21
        # Two upper floors. The transoms bracket the internal floor plate.
        for j in range(2):
            z=b+(j+.5)*(t-b)/2
            f.glass((l+start)*.5,z,.16,l-start,(t-b)/2-.025,n,'4c7a86',.068)
            for h in (-1.39,-.69,2.35):
                f.box((l+start)*.5,z+h,.27,l-start,.086,.15,'284151','metal')
            f.box((l+start)*.5,z+(t-b)/4,.27,l-start,.114,.19,'304855','metal')
        for i in range(n+1):
            f.box(start+(l-start)*i/n,(t+b)/2,.26,.067,t-b,.175,'354b54','metal')
        for i in range(2):
            f.box((l+start)/2,b+.592+i*6.35,.222,l-start,.034,.039,'7b8686','metal',1)
        if not(front or back):continue
        # Wide and narrow members are independent. Two of them carry the
        # diagonal letters, with the names offset along the crossing.
        seq=[(.016,.016,.28),(.012,.073,.71),(.144,.074,.63),(.168,.168,.93),
             (.212,.254,.32),(.271,.365,.93),(.378,.301,.26),(.411,.411,.43),
             (.454,.547,.92),(.676,.448,.32),(.548,.684,.84),(.772,.733,.42),
             (.807,.861,.23),(.969,.906,.48)]
        for lo,hi,width in seq:
            x=start+(l-start)*lo
            X=start+(l-start)*hi
            f.brace(x,b+.14,X,t-.11,.72,width,1.03)
        if front:
            for j,(text,k,pos,length) in enumerate([('LEARNING',9,.728,7.23),('RESOURCE',10,.366,8.62)]):
                u,v,_=seq[k]
                tilt=math.atan2(t-b-.25,(v-u)*l)
                if tilt>math.pi*.5:tilt-=math.pi
                f.sign(text,b+.14+(t-b-.25)*pos,1.42,length,1.34,'fffefa',l*(u+pos*(v-u)))
                w.labels[-1].append(round(tilt,4))
            f.sign('CENTRE',b+1.061,1.456,5.61,1.685,'fffefa',l*.881)
    library.atrium_roof(w,p,t)

def lrc(w,p,b,t,role):
    if role=='lrc_main_cube':
        reading_room(w,p,b,t)
    elif role=='lrc_steps_plinth':
        from .grounds import bed
        # A continuous balcony reaches the lobby. Its water-facing side has
        # a glass room below and a broad open stair up to the entrance.
        w.slab(p.buffer(-.93,join_style=2),0,t-.25,'535a57','stone')
        w.slab(p,t-.28,t,WHITE,'frame')
        w.slab(p.buffer(-.28),t,t+.016,'bdbfbd','paving')
        w.access.setdefault('decks',[]).append([outline(p),t])
        for q,a,l in edges(p):
            if not .43<a<1.15:continue
            f=Elevation(w,q,a,l)
            for i,(start,length) in enumerate(((0,6.54),(17.61,l-17.61))):
                if length < .1:continue
                rail(w,f.at(start,.01),a,length,t,1.14,True)
                f.glass(start+length/2,t*.48,-.62,length,t-.54,round(length/1.5),'467888',.1,True)
                bed(w,f.at(start+length/2,-.94),a,length-.19,1.12,t,.19)
                lamp=f.at(start+.43,-1.62)
                library.funnel_lamp(w,lamp,t)
            stairs(w,f.at(12.1,14.7),f.at(12.1),.47,t+.015,10.94,True,'c6beb3')
        stairs(w,(163.14,-85.74),(147.24,-91.52),t,10.74,8.6)
        # Stone seating with timber strips alongside the upper stairs.
        a=math.atan2(-5.78,-15.9)
        for j in range(11):
            pt=shift((163.14,-85.74),a,(j+.53)*1.54,7.6)
            h=(j+1)*(10.74-t)/11
            w.box(pt,t+h*.5,1.55,6.41,h,'bebbb5',a,'stone')
            w.box(shift(pt,a,-.45),t+h+.04,.43,6.21,.09,'94613a',a,'timber')
            w.box(shift(pt,a,.16),t+h+.04,.59,6.21,.07,'97ad5e',a,'turf')
    elif role=='lrc_lakeside_canopy':
        from .grounds import bed
        w.slab(p,b-.33,b,'efede5','frame')
        w.slab(p.buffer(-.17),b,b+.016,'c3c2bd','paving')
        w.access.setdefault('high',[]).append([outline(p),b])
        w.slab(p,t-.32,t,WHITE,'frame')
        for q,a,l in edges(p):
            if sin(a)<-.69 or cos(a)>.72:continue
            # Glass rails and the green edge appear in the close entrance view.
            if a<2.6 or l<17:
                rail(w,q,a,l,b,1.12,True)
            elif l>50:
                # Clear the return from the north stair at the eastern end.
                rail(w,shift(q,a,10.08),a,l-10.08,b,1.12,True)
            if .5<a<1.12 or 2.32<a<2.57:
                n=max(1,round(l/9.27))
                for j in range(n):
                    length=l/n
                    bed(w,shift(q,a,(j+.5)*length,1.02),a,length-.13,1.11,b,.18)
            for pt,d in path_points(LineString([q,shift(q,a,l)]),6.7,1):
                pos=shift(pt,d,0,1.31)
                w.pole(pos,b+.026,t-.28,.119,'ccd0cd','metal')
                w.box(pos,t-.43,.21,2.79,.23,WHITE,a)
                w.box(pos,b-.46,.22,2.81,.34,WHITE,a)
        library.basin(w,p,b)
        library.canopy_lights(w,p,t)
    else:
        w.slab(p,b,t,'9b998f','stone')
        for q,a,l in edges(p):
            f=Elevation(w,q,a,l)
            if l<7:continue
            if abs(a-.896)<.05:
                f.band((t+5.14)/2,.035,t-5.14,.32,'525357','brick')
                f.glass(l*.43,7.33,.26,6.28,4.22,4,'497783',.1,True)
            for j in range(2):
                if j and abs(a-.896)<.05:continue
                f.glass(l/2,(j+.5)*t/2,.13,l,t/2-.23,round(l/1.51),'497783',.084,True)
                f.band((j+1)*t/2-.14,.35,.34,.82,WHITE,'frame')
            for j in range(round(l/5)):
                f.box(j*l/round(l/5)+.46,t/2,.31,.35,t,.58,TRIM)
            if cos(a)>.42 and l>20:f.door(l*.52,0,.44,6)
            library.edging(w,q,a,l,t)
        library.garden(w,p,t)

def alumni(w,p,t):
    q=p.centroid.coords[0]
    drum(w,q,16.7,.055,.16,'c0bdad','paving')
    for r in (15.7,14.1,12.6):
        w.rim(Point(q).buffer(r,quad_segs=28),.16,.175,.065,'eeebdb','mark')
    drum(w,q,9.57,.16,2.63,'2b3031')
    for i in range(54):
        a=TAU*i/54
        w.box(shift(q,a,0,-9.57),1.25,1.12,.14,2.11,'304042',a,'glass')
        w.box(shift(q,a,.556,-9.64),1.25,.068,.071,2.14,'514945',a,'frame')
    # Flared undercut and horizontal battens around the two wood bands.
    for k in range(15):
        z=1.18+.118*k
        drum(w,q,9.44+4.18*(k/14)**1.42,z,z+.086,'674330','timber')
    drum(w,q,13.12,2.6,t-.35,'634332','timber')
    for b,top in ((2.76,4.59),(6.49,8.46)):
        drum(w,q,13.78,b,top,'926643','timber')
    for k in range(32):
        z=2.76+k*.125+(1.74 if k>=15 else 0)
        if z<t:
            w.rim(Point(q).buffer(13.84,quad_segs=24),z,z+.082,.733,
                  ('c08a5c','c79562','c69266')[k%3],'timber')
    drum(w,q,13.27,4.55,4.645,'4f413b','stone')
    drum(w,q,13.27,6.282,6.393,'493d37','stone')
    for i in range(63):
        a=TAU*i/63
        pt=shift(q,a,0,-13.21)
        w.box(pt,5.44,1.311,.18,1.72,'334c52' if i%3 else '435b66',a,'glass')
        w.box(shift(pt,a,-.65,-.095),5.44,.056,.087,1.73,'292e31',a,'metal')
    drum(w,q,13.70,t-.46,t-.221,'e4d9c3','stone')
    w.rim(Point(q).buffer(13.82,quad_segs=28),t-.33,t,.23,'bd8651','timber')
    drum(w,q,2.61,t-.224,t+.12,'bd895f','timber')
    drum(w,q,2.57,t+.118,t+.179,'ded9ca','stone')
    for k in range(-4,5):
        length=2*math.sqrt(13.45**2-(k*2.84)**2)
        for a in (.42,.42+TAU/4):
            w.box(shift(q,a,0,k*2.84),t-.208,length,.064,.034,'9c9485',a,'metal')
    for a in (0,.86,2.45,4.14):
        xy=shift(q,a,-1.82,-9.48)
        Elevation(w,xy,a,3.64).door(1.82,.15,.1,3.52)

def institute(w,p,b,t,role):
    if role in ('plaza','gallery'):
        w.slab(p,b,t,'cfccc2','paving')
        w.rim(p,t,t+.115,.32,'ebe6df','stone')
        if role=='plaza':
            w.access.setdefault('decks',[]).append([outline(p),t])
        return
    # Narrow, dark verticals alternate with inclined mullions. The top tier
    # pulls back from the generous foot of the building on the lake side.
    glass=p.buffer(-(.95 if role=='dining' else 4.28),quad_segs=4)
    w.slab(glass,b,t,'314955','stone')
    for piece in parts(glass):
        for q,a,l in edges(piece.simplify(.19)):
            if l<.45:continue
            f=Elevation(w,q,a,l)
            f.glass(l/2,(b+t)*.5,.12,l,t-b-.03,max(1,round(l/1.47)),'386078',.095,True)
            if l>6.9 and math.sin(a)<-.42 and role=='dining':f.door(l*.46,b,.21,3.65)
            if l>1.5:
                f.box(.41,(b+t)*.5,.51,.21,t-b,.39,'475961','metal')
                f.brace(.41,b+.15,1.63,t,.4,.11,.15,'e5e6e4')
    canopy=glass.buffer(3.63 if role=='institute' else 2.08)
    w.slab(canopy,t-.28,t+.13,WHITE,'frame')
    for contour in parts(canopy):
        for pt,a in path_points(LineString(contour.exterior.coords),6.2,.26):
            w.pole(shift(pt,a,0,1.4),b,t-.2,.114,'e0e7e6','metal')
    w.slab(canopy.buffer(-.3),t+.13,t+.153,'b9afa0','paving')
    w.rim(canopy,t+.13,t+.59,.24,'e9e7e3','stone')
    if role=='institute':
        for dist,z in [(4.52,.91),(6.45,.52)]:
            w.rim(canopy.buffer(-dist),t+.16,t+z,.69,'e9e5df','stone')
        for contour in parts(canopy):
            for r in contour.interiors:
                w.rim(Polygon(r).buffer(1.07),t+.15,t+.95,1.08,'b78259','timber')

def special(w,p,b,t,n,kind,role):
    if role=='clubhouse':
        from .park_gardens import clubhouse
        clubhouse(w,p,t)
    elif role=='bridge_link' and w.key in ('T1','T2'):
        from .management import footbridge
        footbridge(w,p)
    elif role=='bridge_link':
        # Elevated open decks connect the classroom bars. The piers go to
        # grade, leaving the walk below unobstructed.
        center,a,l,d=rectangle(p)
        for j in range(n+1):
            z=b+j*(t-b)/n
            w.slab(p,z-.28,z,WHITE,'frame')
            for q,ang,span in edges(p):
                if span<l*.67:continue
                if j<n:rail(w,q,ang,span,z,1.12,True)
                if j==0:
                    for end in (1.2,span-1.2):
                        w.pole(shift(q,ang,end,.48),-.05,t,.23,'e1e0d9')
        w.access.setdefault('high',[]).append([outline(p),b])
    elif kind=='LRC':lrc(w,p,b,t,role)
    elif kind=='quay':
        from .cultural import quay
        quay(w,p,t)
    elif kind=='hub':alumni(w,p,t)
    elif kind=='ias':institute(w,p,b,t,role)
    else:return False
    return True

def finish(w,info,fp):
    k=w.key
    q,a,l,d=rectangle(fp)
    t=info['xyz'][2]
    if k=='HALL':
        from .university_hall import roof as hall_roof
        hall_roof(w,fp,t)
    elif k=='ADMIN':
        from .civic import office_roof
        office_roof(w,fp,t)
    elif k=='IAS':
        stairs(w,(-338,1067),(-332.84,1067),.13,.61,10.2,False)
        stairs(w,(-298,1104),(-298,1097.72),.13,.61,12.6,False)
    elif k=='N-LRC':
        # Recessed slot visible in the architect's design study.
        p=w.sites[k][0][2][0]
        pt,ang,dx,dy=rectangle(p)
        w.box(shift(pt,ang,dx*.17),t+.52,dx*.17,dy-.67,.75,'698792',ang,'glass')
