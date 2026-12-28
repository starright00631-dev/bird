"""Multi-wing structures with distinct street, lake and courtyard faces."""
import math
import shapely
from shapely.geometry import LineString, Point, Polygon
from .model import shade,shift,rectangle,edges,parts,TAU,cos,sin
from .circulation import volumes, add_walls, openings, podium
from .academic import academic_face, stepped_links, FAN
from . import court_wings, lecture
from .facade import Elevation, teaching,housing,WHITE,TRIM,METAL,GLASS
from .land import outline,rail

def curtain(f,b,t,n,kind,role):
    l=f.l
    if l<.78:return
    from .civic import theatre, offices
    from .university_hall import hall
    if kind=='THEATRE':return theatre(f,t)
    if kind=='HALL':return hall(f,t)
    if kind=='ADMIN':return offices(f,t,n)
    if kind in ('LRC','ias'):
        for k in range(n):
            z=b+(k+.5)*(t-b)/n
            f.glass(l/2,z,.13,l,(t-b)/n-.06,max(1,round(l/1.55)),'377d8f',.084,True)
            f.band(b+(k+1)*(t-b)/n,.52,.43,1.21,WHITE)
        return
    if kind=='CC':
        from .cultural import cultural_face
        if cultural_face(f,b,t,n):return
    h=(t-b)/n
    fin=kind in ('north','CC')
    step=2.92 if fin else 3.7
    count=max(1,round(l/step));step=l/count
    for k in range(n):
        center=b+(k+.5)*h
        f.band(center,.08,h-.024,.17,'acb5b8','stone')
        for j in range(count):
            x=step*(j+.5)
            f.glass(x,center,.26,step*(.73 if fin else .82),h*.79,2,'507485',.068,True)
            if fin:
                f.box(x-step*.46,center,.52,.273,h,.83,WHITE,'frame')
        f.band(center+.46*h,.5,h*.094,1.07,WHITE,'frame')
    if b==0 and l>24:f.door(l*.5,0,.79,4.48)

def roof(w,p,b,t,kind,role):
    if kind=='V':
        from .bo_ya import roof as village_roof
        return village_roof(w,p,t)
    if w.key in ('T1','T2','T3') and t>21:
        from .teaching_roofs import plant
        return plant(w,p,t)
    if role=='bridge_link':return
    # Inside parapet and coping, thermal surface and shadowed mechanical wells.
    roof_p=p.buffer(-.28,join_style=2)
    if roof_p.is_empty:return
    shade_color='a9a69a' if kind not in ('D','north') else 'b1b4ab'
    green=role in ('dorm_terrace_wing','lrc_terrace_wing') or (w.key in ('T1','T2') and 7<t<7.3)
    w.slab(roof_p,t,t+.055,'88a750' if green else shade_color,'turf' if green else 'roof')
    w.rim(p,t,t+.64,.24,TRIM,'frame')
    w.rim(p.buffer(.038,join_style=2),t+.64,t+.7,.32,WHITE,'frame')
    if kind in ('LRC','ias','hub','SPORT','HALL','ADMIN','newlibrary') or p.area<185:return
    if kind in ('T','D','CC') and t>=16:
        q,a,length,width=rectangle(p)
        zone=p.buffer(-1.05)
        for y in ([-2.6, .1, 2.8] if width<20 else [*range(-int(width*.41),int(width*.4)+1,5)]):
            for j in range(int((length-1.1)/3.8)):
                pt=shift(q,a,3.8*(j+.5)-(length-1.1)/2,y)
                if not zone.contains(Point(pt)) or not zone.contains(Point(shift(pt,a,-1.76,-1.12))) or not zone.contains(Point(shift(pt,a,1.76,1.12))):continue
                if green:
                    if j%4==0:w.box(pt,t+.27,2.92,.82,.46,'748843',a,'turf')
                elif kind=='T' and (j<max(3,int(length*.092)) or j>=int(length*.173)) and abs(y)<9:
                    w.box(pt,t+.79,3.72,2.34,.125,'9babb0',a,'metal')
                    w.box(pt,t+.87,3.61,2.25,.08,'354e70',a,'solar')
                    for m in (-1,0,1):w.box(shift(pt,a,m*.91),t+.92,.035,2.31,.02,'9daeb6',a,'metal',1)
                    for s in (-1,1):w.box(shift(pt,a,1.36*s),t+.43,.12,2.01,.69,'858888',a,'metal',1)
                elif j%3==0 or kind=='T':
                    w.box(pt,t+.46,2.4,1.7,.91,'d5d8d4',a,'hvac')
                    w.box(pt,t+.94,1.73,1.22,.075,'697479',a,'screen')
                    for s in (-1,1):
                        w.pole(shift(pt,a,.46*s),t+.964,t+1.04,.36,'929695','metal',1)
                    if kind in ('D','CC'):
                        w.box(shift(pt,a,0,-1.19),t+.26,3.78,.24,.33,'b5b5ab',a,'metal')
        if kind in ('D','CC'):
            w.rim(p.buffer(-1.39,join_style=2),t+.09,t+.38,.18,'c7c5bb','metal')
            w.rim(p.buffer(-1.72,join_style=2),t+.09,t+.23,.14,'858a8d','metal')
    if p.area>420 and not green and t>11:
        pt=p.representative_point()
        if pt.distance(p.boundary)<2.4:return
        center=(pt.x,pt.y)
        a=rectangle(p)[1]
        w.box(center,t+.96,4.56,3.9,1.91,'b3b3ad',a)
        w.box(center,t+1.97,4.93,4.31,.18,TRIM,a)
        for j in range(4):
            w.box(shift(center,a,0,-1.98),t+.77+j*.23,3.29,.1,.15,METAL,a,'metal',1)

def small(w,p,t,role):
    q,a,l,d=rectangle(p)
    if role=='roof':
        # The plaza frame is modeled as an open-sided aperture.
        if w.key=='PLAZA':
            from .plaza import pavilion
            pavilion(w,q,t)
            return
        w.box(q,t,l,d,.62,WHITE,a)
        w.box(q,t-.36,l-.22,d-.18,.14,'a95a39',a,'timber')
        for s in (-1,1):
            w.box(shift(q,a,s*(l/2-.42)),t/2,.84,d,t,WHITE,a)
            w.box(shift(q,a,s*(l/2-.92)),t/2,.2,d-.13,t-.82,'9e5534',a,'timber')
            for j in range(17):
                w.box(shift(q,a,s*l/2),t*j/17+.23,.34,d+.12,.087,'dedad1',a,'frame')
        return

def buildings(w):
    from .landmarks import special, finish
    w.portals=openings()
    for key,(models,info,fp) in w.sites.items():
        w.use(key)
        kind=info["kind"]
        if key=='T4_SSAC':
            from .services import centre
            centre(w,models)
            continue
        for index,(geom,b,t,n,role) in enumerate(models):
            if role=='bridge_link' and b==0:b=3.6;n=2
            for p in parts(geom):
                if kind=='SPORT':
                    from .gymnasium import gymnasium
                    gymnasium(w,p,t)
                    continue
                if role=='arts':
                    from .arts_hill import pavilion
                    pavilion(w,p)
                    continue
                if kind=='newlibrary':
                    from .north_library import new_library
                    new_library(w,p,b,t,role)
                    continue
                if key=='N-GATE':
                    from .north_library import gate
                    gate(w,p,t)
                    continue
                if key in FAN and role=='bridge_link':
                    # Joined into the adjoining deck for this wing.
                    continue
                if key=='T1' and role=='main_wing' and 3.5<t<3.71:
                    from .management import terrace
                    terrace(w,p,t)
                    add_walls(w,[(p,0,t-.17)])
                    continue
                if key in ('T1','T2') and role=='main_wing' and 7<t<7.3:
                    from .school_arcades import seminar_wing
                    seminar_wing(w,p,t)
                    continue
                shapes=list(volumes(w,p,b,t,role))
                if kind=='V':
                    from .residence_fronts import undercroft, FRONTS
                    if key in FRONTS:shapes=undercroft(w,p,b,t,n)
                roof_shape=p
                if key in court_wings.NORTH and t>=21:
                    shapes,roof_shape=court_wings.solid(w,p,shapes,t)
                if role not in ('roof','lrc_lakeside_canopy','lrc_steps_plinth','plaza','gallery','bridge_link'):
                    add_walls(w,shapes)
                if key in lecture.WINGS and role=='main_wing' and 9<t<10:
                    lecture.hall(w,p,t)
                    continue
                if kind in ('north','northBase') and role!='deck':
                    from .north import laboratory,office,academic_link
                    if role=='teaching':laboratory(w,p,b,t)
                    elif role=='office':office(w,p,b,t,n)
                    else:academic_link(w,p,b,t,n)
                    continue
                if role=='infill':
                    w.slab(p,b,t,'c3c0b7','stone')
                    continue
                if kind in ('shops','annex') or role=='shaft':
                    from .annex import auxiliary
                    auxiliary(w,p,t,n,role)
                    continue
                if kind=='small':
                    small(w,p,t,role);continue
                if key in FAN and role=='overhang_wing':
                    stepped_links(w,p,b,t)
                    continue
                if special(w,p,b,t,n,kind,role):continue
                col={'T':'c8a974','V':'b6b5a9','D':'e1e4df','LRC':'53808b',
                     'north':'d7d5c9'}.get(kind,'dbdad3')
                for section,base,height in shapes:
                    w.slab(section,base,height,col,'brick' if kind=='T' else 'stone')
                if b>2 and role=='overhang_wing':
                    for v in list(p.buffer(-1.1,join_style=2).convex_hull.exterior.coords)[:-1]:
                        w.pole(v,0,b,.32,WHITE)
                if t-b<1.8:continue
                # The long side facing the clock is a single bank of rooms
                # across two small plan jogs. Preserve the mapped base
                # and bridge the recess in the elevation only.
                front=p
                if key=='V25':
                    front=Polygon([q for q in p.exterior.coords if not
                        (-42<q[0]<-26 and 11.6<q[1]<24)])
                    w.slab(front.difference(p),b,t,col,'stone')
                    roof_shape=front
                for other in parts(front.simplify(.15)):
                    for idx,(q,a,l) in enumerate(edges(other)):
                        if l<.65:continue
                        if key in lecture.WINGS and role=='main_wing' and t>20 and cos(a)<-.63 and l>58:
                            lecture.back(Elevation(w,q,a,l),t)
                            continue
                        if key=='T8' and 1.48<a<1.68 and 20<l<25:
                            lecture.t8_end(Elevation(w,q,a,l),t)
                            continue
                        # Hide facade spans behind adjacent wings. A low linking
                        # volume is allowed to mask only the lower storeys.
                        point=Point(shift(q,a,l*.5,-.43))
                        z=max([g[2] for num,g in enumerate(models)
                               if num!=index and g[1]<=b+.3 and g[0].contains(point)]+[b])
                        if z>t-.9:continue
                        offset=max(0,round((z-b)*n/(t-b)))
                        bottom=b+(t-b)*offset/n
                        if offset>=n:continue
                        f=Elevation(w,q,a,l)
                        if key=='T29':
                            from .west_garden import facade
                            facade(f,b,t)
                        elif kind=='T':
                            if not academic_face(f,bottom,t,role) and not court_wings.court(f,bottom,t):
                                teaching(f,bottom,t,n-offset,role,idx)
                        elif kind=='V':
                            from .bo_ya import facade as village_face
                            village_face(f,bottom,t,n-offset,idx)
                        elif kind=='D':housing(f,bottom,t,n-offset,role,idx)
                        else:curtain(f,bottom,t,n-offset,kind,role)
                if key=='T29_SSAC_PODIUM' or key in ('N-BASE','N-OFFICE') and role=='deck':
                    podium(w,p,t)
                else:roof(w,roof_shape,b,t,kind,role)
        finish(w,info,fp)
        if key=='T1':
            from .management import garden
            garden(w)
