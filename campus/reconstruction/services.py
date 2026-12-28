"""Chunhui Yuan and Staff and Student Activities Centre beside T4.

The lower pair of terraces appear both from across the water and from
above. Their curved edges and the glazed court canopy are fitted within
the mapped wings. Heights, setbacks, the concealed walls and clearances
are estimates. The photographed shop names can change.
"""
from math import atan2,cos,sin,pi,dist
from random import Random
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from .facade import Elevation, WHITE, METAL
from .lake_wing import awning_light
from .land import outline,rail,lake_rail
from .circulation import add_walls
from .model import edges,parts,shift,shade,path_points
from .landmarks import stairs
from .grounds import bench

HIGH=(304.451,.714)
UPPER=(306.431,-2.121)
TURN=(306.942,-3.417)
LOW=(307.584,-6.667)
TREAD='b46b4f'
CORNICE='ece5dc'
RAIL='7c9293'

def centre(w,models):
    blocks={n:p for p,_,_,n,_ in models}
    office(w,blocks[4],blocks[3],blocks[2])
    court(w,blocks[3])
    dining(w,blocks[2],blocks[1],blocks[4])
    stair(w)
    square(w)

def upper(f,b):
    """White fins flank a narrow fixed pane and a wider opening pair.
    Nine repeats run along the long upper face toward the lake."""
    length=f.l
    n=max(1,round(length/3.397))
    step=length/n
    for k in range(4):
        z=k*3.6
        if z<b:continue
        if k<2 or length<2.5:
            f.glass(length/2,z+1.771,.177,length-.061,3.233,max(1,round(length/1.32)),'375567',.073,True)
        else:
            f.band(z+1.69,.076,3.503,.198,'816854','stone')
            for j in range(n):
                x=j*step
                panel='c9997b' if j%4 else 'd2a486'
                # The end of one office and the small light next to it
                # have separate frames and different mullion sizes.
                f.box(x+step*.841,z+1.711,.279,step*.311,3.251,.246,panel,'stone')
                for frac in (.014,.249,.726):
                    f.box(x+step*frac,z+1.743,.471,.187,3.44,.896,WHITE,'frame')
                f.glass(x+step*.131,z+1.735,.385,step*.164,3.011,1,'3d5e75',.057,True)
                f.glass(x+step*.486,z+1.735,.39,step*.411,3.011,2,'38566e',.057,True)
                f.box(x+step*.487,z+.979,.467,step*.412,.053,.106,METAL,'metal')
                for h in (1.024,2.403):
                    f.box(x+step*.865,z+h,.412,step*.202,.034,.049,'775d52','metal',1)
                if (j,k) not in ((3,2),(1,3),(6,2)):
                    awning_light(f,x+step*(.391 if j%3 else .581),z+1.715,.483,step*.193,1.373)
                f.box(x+step*.481,z+.56,.489,step*.407,.735,.056,'48525d','screen')
                for i in range(11):
                    f.box(x+step*(.295+i*.0376),z+.591,.538,.021,.741,.037,'786e67','metal',1)
                f.box(x+step*.131,z+.742,.471,step*.159,.045,.048,METAL,'metal',1)
        f.band(z+3.436,.469,.477,1.188,CORNICE,'frame')
        f.band(z+3.192,.413,.054,.744,'716f6a','metal')
    if length>30:
        f.box(length*.307,10.002,.968,3.826,.903,.133,'197da1','metal')
        f.sign('SCHOOL OF GENERAL EDUCATION',10.217,1.059,3.521,.148,WHITE,length*.307)
        f.sign('通识教育学院',9.841,1.06,2.119,.3,WHITE,length*.307)
    f.band(14.615,.167,.434,.886,'d6c8ad','stone')
    rail(f.w,f.at(0,.16),f.a,length,14.853,.979,True)

def office(w,p,wing,terrace):
    w.slab(p,.015,14.393,'978978','stone')
    add_walls(w,[(p,0,14.4)])
    for q,a,l in edges(next(parts(p))):
        left=Point(shift(q,a,l*.5,-.4))
        b=7.2 if terrace.contains(left) else 10.8 if wing.contains(left) else 0
        f=Elevation(w,q,a,l)
        if cos(a)>.78:
            upper(f,b)
        elif b>10:
            f.glass(l/2,b+1.82,.138,l-.33,3.13,round(l/1.39),'405667',.058,True)
            f.band(14.276,.367,.379,.998,WHITE,'frame')
        else:
            n=max(1,round(l/3.796))
            for row in range(4):
                z=row*3.6
                f.band(z+1.761,.076,3.411,.161,'d5d0c2','frame')
                for i in range(n):
                    u=(i+.5)*l/n
                    f.glass(u,z+1.747,.192,l/n-.457,2.846,3,'425b6b',.08,True)
                    f.box(u-l/n*.5+.14,z+1.782,.436,.301,3.61,.923,'e4dfd1','frame')
                f.band(z+3.407,.476,.401,1.109,CORNICE,'frame')
    roof=p.buffer(-.19)
    w.slab(roof,14.4,14.457,'a09b92','roof')
    w.rim(p,14.37,14.82,.257,'d6d0c1','frame')
    w.rim(p.buffer(.03),14.82,14.889,.337,'d4d1c9','metal')
    # The red standpipe branches are clear in the aerial photograph.
    for a,b in [((285,31),(303,25)),((303,25),(329,25)),((329,25),(329,34)),((316,25),(316,16.1))]:
        h=atan2(b[1]-a[1],b[0]-a[0])
        for sign in (-1,1):
            start,end=(shift(q,h,0,.146*sign) for q in (a,b))
            w.bar((*start,14.864),(*end,14.864),.118,.119,'a14f4d','metal')
        for pos,angle in path_points(LineString((a,b)),3.5,.31):
            w.box(pos,14.64,.113,.637,.371,'8c8e8a',angle,'metal',1)
    # Drain covers and expansion joints on the flat roof.
    for x in range(282,337,4):
        line=LineString([(x,13),(x,42)]).intersection(roof)
        if line.length:
            w.slab(line.buffer(.017),14.457,14.476,'827c73','roof',1)
    for x,y,a in ((283,38,-.24),(285.25,37.45,-.24),(334.6,31.918,.019)):
        w.box((x,y),14.822,1.63,.92,.77,'a4a59f',a,'metal')
        w.box((x,y),15.236,1.82,1.02,.08,'cbc9bc',a,'frame')
        w.box(shift((x,y),a,0,-.476),14.81,1.186,.083,.463,'545953',a,'screen')

def court(w,p):
    """West service wing and the covered crossing. The L in the map
    outlines a roof overhang and a sheltered path alongside T4."""
    mass=p.intersection(box(250,18.07,281,48))
    overhang=mass.intersection(box(258.8,18.05,266.74,26.24))
    floor=mass.difference(overhang)
    w.slab(floor,.028,10.794,'d2c2a7','stone')
    w.slab(overhang,7.191,10.798,'c5b9ab','stone')
    add_walls(w,[(floor,.0,10.8),(overhang,7.191,10.8)])
    for q,a,l in edges(next(parts(mass))):
        if l<1.35 or 1.17<a<1.43:continue
        f=Elevation(w,q,a,l)
        for i in range(max(1,round(l/3.71))):
            pitch=l/max(1,round(l/3.71))
            x=pitch*(i+.5)
            blocked=overhang.buffer(.15).contains(Point(f.at(x)))
            for k in range(2 if blocked else 0,3):
                z=k*3.6
                f.box(x,z+1.783,.122,pitch,3.591,.285,'c3a98d' if k==2 else '8f8476','stone')
                f.glass(x,z+1.766,.319,pitch-.424,2.972,3,'3d5862',.062,True)
                f.box(x-pitch*.5+.09,z+1.723,.521,.216,3.582,1.097,WHITE,'frame')
                f.box(x,z+3.464,.748,pitch+.016,.289,1.651,'ddd8cb','frame')
    # Green roof and the narrow roof walk next to the taller block.
    w.slab(mass,10.781,10.897,'3ba77d','roof')
    w.rim(mass,10.816,11.364,.178,WHITE,'frame')
    w.rim(mass.buffer(.026),11.355,11.408,.215,'e1ded2','metal')
    gutter=LineString(((264.17,27.3),(276,24.617))).buffer(.846,cap_style=2)
    w.slab(gutter,10.902,10.972,'af7158','paving')
    w.rim(gutter,10.961,11.395,.139,'dfded8','frame')
    for q,r in [((259.32,35.822),(278.1,31.35)),((263.487,39.42),(279.22,35.61))]:
        w.bar((*q,11.003),(*r,11.003),.146,.197,'d7ded1','stone')
    # Two apron levels connect into an open stair at the corner.
    z1=3.737
    landing=Polygon([(259.59,25.809),(259.641,21.647),(265.223,21.755),(265.6,25.612)])
    w.slab(landing,z1-.389,z1,'c5beb2','paving')
    w.access.setdefault('high',[]).append([outline(landing),z1])
    rail(w,(259.89,21.752),1.58,4.079,z1,1.026,True)
    stairs(w,(261.436,13.638),(261.247,21.933),.164,z1,2.829,stone='b6aea2')
    f=Elevation(w,(259.61,26.038),-.015,6.248)
    f.door(2.397,z1,.278,3.126)
    # A steel edge, planted strip and gridded skylight reach the
    # diagonal T4 flank. Their footprints are intentionally open below.
    upper=Polygon([(262.357,-1.12),(281.233,21.201),(275.717,22.519),
                   (262.219,25.663),(262.456,21.161)])
    light=Polygon([(265.629,5.891),(277.312,20.415),(265.381,23.121)])
    border=upper.difference(light)
    w.slab(border,7.04,7.373,'dedad0','frame')
    w.slab(border.buffer(-.117),7.372,7.462,'3c5b3d','meadow')
    w.rim(upper,7.308,7.533,.138,'f1eee4','frame')
    w.slab(light,7.305,7.431,'547881','glass')
    w.rim(light,7.39,7.535,.176,'d5d6cf','metal')
    for i in range(13):
        y=6.32+i*1.379
        x=265.577+i*1.215
        for line in [LineString(((264,y),(280,y-.24*(280-264)))),LineString(((x,3),(x-.173,26)))]:
            cut=light.intersection(line)
            if cut.length>.17:
                q,r=cut.coords
                w.bar((*q,7.47),(*r,7.47),.092,.101,'b2baba','metal')
                w.bar((*q,7.276),(*r,7.276),.101,.145,'8b9494','metal',1)
    for p in ((262.928,2.11),(262.83,8.722),(262.868,14.313),(264.86,21.017),(270.172,19.891)):
        w.box(p,3.561,.426,.492,7.018,WHITE,.012,'frame')
        w.box(p,.299,.54,.61,.397,'918b81',.012,'stone')
        add_walls(w,[(Point(p).buffer(.332),0,7.182)])
    path=Polygon([(256.331,1.334),(262.147,-1.587),(280.979,21.196),(258.706,26.462)])
    w.slab(path,.082,.157,'bab9b7','paving')
    w.exclusion.append(path)
    for j in range(6):
        outline_pts=[(259.237+.62*j,12.17-.582*j),(264.13+.62*j,16.373-.582*j),(270.743,18.937-.69*j)]
        w.slab(LineString(outline_pts).buffer(.103,join_style=2),.157,.172,'666c73','stone')
    for i in range(4):
        w.box((264.63,4.92+4.215*i),7.013,1.454,.307,.076,'ffedc7',.024,'lamp',1)

def softened(p,r):
    # Only round the projecting corners. The shared office wall is still
    # straight. The narrow waist on the west side retains its indentation.
    convex=p.buffer(-r,quad_segs=6).buffer(r,quad_segs=6)
    return convex.buffer(r*.72,quad_segs=6).buffer(-r*.72,quad_segs=6).simplify(.042)

def edge_runs(shape,mask):
    boundary=shape.boundary.difference(mask)
    for edge in getattr(boundary,'geoms',[boundary]):
        if edge.length<.036:continue
        for q,r in zip(edge.coords,list(edge.coords)[1:]):
            if dist(q,r)>.036:yield q,atan2(r[1]-q[1],r[0]-q[0]),dist(q,r)

def glass_face(w,p,b,t,behind):
    w.slab(p,b,t,'393e43','metal')
    add_walls(w,[(p,b,t)])
    for poly in parts(p):
        for q,a,l in edges(poly):
            if l<.089 or behind.contains(Point(shift(q,a,.5*l,-.15))): continue
            f=Elevation(w,q,a,l)
            n=max(1,round(l/1.305))
            h=t-b
            pitch=l/n
            f.glass(l*.5,b+h*.5,.117,l-.009,h-.036,n,'334e5d',.069,False)
            f.band(b+.096,.186,.156,.141,'696868','metal')
            for j in range(n):
                x=pitch*(j+.5)
                f.box(x-pitch*.5,b+h*.5,.181,.069,h,.111,'596268','metal')
                if j%3==0 and l>4:
                    f.box(x-pitch*.5,b+h*.5,.225,.103,h,.177,'abb2b2','metal')
                if b<1:
                    f.box(x,b+h*.715,.177,pitch,.086,.114,'565b5d','metal')
                    f.box(x,b+.307,.199,pitch-.092,.318,.029,'747670','metal',1)
                else:
                    f.box(x,b+h*.645,.183,pitch,.036,.082,'525854','metal',1)
                    if (j+round(q[0]))%5==1:
                        f.box(x,b+h*.423,.186,pitch-.143,.668,.037,'586367','metal',1)
            if l>12 and b==0:
                f.door(l*.843,.185,.214,2.391)
    w.rim(p,b,b+.072,.28,'616460','metal')

def balcony(w,p,z,behind,gap=None):
    deck=p.buffer(.782,quad_segs=5).difference(behind)
    w.slab(deck,z-.346,z+.052,CORNICE,'frame')
    w.slab(deck.buffer(-.058),z+.051,z+.143,TREAD,'timber')
    w.rim(deck,z-.4,z-.294,.492,'c1c1bb','metal')
    w.rim(deck,z+.134,z+.193,.154,'cfb59d','stone')
    # The projecting nose, lower strip and cap follow the same curve.
    for piece in parts(deck):
        w.access.setdefault('high',[]).append([outline(piece),z+.143])
    guard=deck.buffer(-.241)
    hide=behind.buffer(.32)
    if gap is not None:hide=hide.union(gap)
    for q,a,l in edge_runs(guard,hide):
        rail(w,q,a,l,z+.151,1.023,True)
        w.box(shift(q,a,l/2),z+.253,l,.106,.108,'9e978e',a,'metal')
    # Thin joints running along the timber deck.
    x0,y0,x1,y1=deck.bounds
    for j in range(int((y1-y0)/.317)):
        y=y0+j*.317
        line=LineString(((x0,y),(x1,y))).intersection(deck.buffer(-.134))
        for s in getattr(line,'geoms',[line]):
            if s.length>.139:
                w.bar((*s.coords[0],z+.144),(*s.coords[-1],z+.144),.012,.013,'824739','timber',1)

def dining(w,two,one,upper):
    levels=softened(two,1.692)
    lower=softened(one.union(two),1.448)
    # The windows are set back behind the continuous curved eyebrows,
    # with the corner glazing and terrace guard on independent planes.
    lower_glass=lower.buffer(-.753,quad_segs=6).union(lower.intersection(upper.buffer(.82)))
    upper_glass=levels.buffer(-.334,quad_segs=6).union(levels.intersection(upper.buffer(.416)))
    inner=upper.buffer(.314)
    glass_face(w,lower_glass,.117,3.352,inner)
    glass_face(w,upper_glass,3.749,6.898,inner)
    gap=LineString([TURN,UPPER,HIGH,(303.939,1.678)]).buffer(1.669)
    balcony(w,levels,7.2,upper)
    # Continuous white sill below the upper room. Only the part above
    # the flat shop roof has a public balustrade.
    w.slab(lower.buffer(.652),3.28,3.741,CORNICE,'frame')
    w.rim(lower.buffer(.672),3.269,3.363,.578,'b8b4ad','metal')
    balcony(w,one,3.6,levels,gap)
    f=Elevation(w,(292.822,5.148),-.404,12.723)
    f.box(5.986,1.725,-.396,6.247,3.407,.617,'747879','metal')
    f.glass(5.923,1.364,-.016,4.226,2.491,4,'202d35',.078)
    f.box(5.932,2.886,.023,4.829,.661,.188,'555e64','metal')
    f.sign('快乐食间   Happy Meal Time',2.912,.14,3.871,.312,'eeebdf',5.944)
    for x in (4.835,6.979):
        for sign in (-1,1):
            f.box(x+.137*sign,1.238,.114,.038,.694,.068,'d0d0ca','metal',1)
    f.box(1.856,1.658,-.344,1.819,3.147,.601,'36749c','metal')
    f.sign('春晖园',1.813,.009,1.583,.366,WHITE,1.856)
    # Lettering sits just outside the white edge of the rounded terrace.
    f.sign('KFC',3.531,.869,2.221,.489,'b61c22',10.114)
    f2=Elevation(w,(317.821,-.458),.528,17.801)
    f2.sign('KFC',3.546,.733,1.923,.439,'ac1f25',12.631)
    f2.box(12.63,3.477,.671,2.23,.521,.093,CORNICE,'frame')
    glazing=Elevation(w,(294.452,10.493),.278,6.479)
    glazing.door(3.146,3.746,-.038,2.274)
    for i in range(4):
        p=f.at(1.128+i*2.83,-.346)
        bench(w,p,f.a,3.761)
    for i in range(3):
        p=shift((315.577,14.476),.009,5.943*i,-1.893)
        bench(w,p,.012,7.367)
    # Loose tables, four-legged chairs and an inset roof light on the
    # upper deck, visible in the university's aerial panorama.
    for i,(x,y) in enumerate(((314.55,2.56),(318.014,3.07),(313.31,6.277),(318.75,7.321),(323.63,8.415))):
        q=(x,y)
        w.pole(q,7.337,8.025,.049,'433d3b','metal')
        w.pole(q,7.377,7.439,.262,'534845','metal',1)
        w.pole(q,8.024,8.099,.607,'6b4940','timber')
        for j in range(4):
            a=i*2.29+j*pi*.5
            if j==0 and i in (1,4):continue
            seat=shift(q,a,.912)
            w.box(seat,7.806,.388,.421,.062,'60453a',a,'timber')
            w.box(shift(seat,a,.192),8.039,.04,.416,.418,'63453f',a,'timber')
            for m in (-.165,.165):
                for n in (-.165,.165):
                    w.box(shift(seat,a,m,n),7.582,.044,.044,.437,'483f3b',a,'metal',1)
    w.box((328.62,11.682),7.446,3.651,2.341,.223,'d9cdc4',.04,'stone')
    w.box((328.62,11.682),7.583,3.4,2.15,.06,'93a6a6',.04,'glass')
    for j in range(3):
        w.box(shift((328.62,11.682),.04,(j-1)*.858),7.618,.045,2.187,.041,'d9d7cd',.04,'metal')

def stair(w):
    """The orange stair turns at a landing. Both halves use the same
    centreline for the timber steps, stringers, railings and walking."""
    width=2.932
    up=atan2(HIGH[1]-UPPER[1],HIGH[0]-UPPER[0])
    base=atan2(TURN[1]-LOW[1],TURN[0]-LOW[0])
    z=1.979
    corners=[]
    for pos,a in [(TURN,base),(UPPER,up)]:
        for s in (-1,1):corners.append(shift(pos,a,0,s*width*.5))
    landing=Polygon(corners).convex_hull
    w.slab(landing,z-.222,z-.036,'726869','metal')
    w.slab(landing,z-.036,z,TREAD,'timber')
    w.access['high'].append([outline(landing),z])
    for sign in (-1,1):
        a,b=(shift(q,angle,0,sign*width*.48) for q,angle in ((TURN,base),(UPPER,up)))
        rail(w,a,atan2(b[1]-a[1],b[0]-a[0]),dist(a,b),z,1.023,True)
    for start,end,b,t,a in ((LOW,TURN,.246,z,base),(UPPER,HIGH,z,3.743,up)):
        stairs(w,start,end,b,t,width,False,TREAD,.162,True)
        line=LineString([start,end])
        for side in (-1,0,1):
            u,v=(shift(q,a,0,width*side*.48) for q in (start,end))
            w.bar((*u,b-.144),(*v,t-.145),.141,.317,'514844','metal')
            if not side:continue
            w.face([(*u,b+.069),(*v,t+.069),(*v,t+.948),(*u,b+.951)],'698281','balustrade')
            w.bar((*u,b+1.025),(*v,t+1.024),.081,.064,'b6b7af','metal')
            for j in range(4):
                p=shift(line.interpolate(j/3,normalized=True).coords[0],a,0,width*side*.48)
                h=b+(t-b)*j/3
                w.pole(p,h-.094,h+1.018,.029,'a6aaa4','metal')
        n=round((t-b)/.162)
        for i in range(n):
            q=line.interpolate((i+.5)/n,normalized=True).coords[0]
            w.box(q,b+(i+1)*(t-b)/n+.016,line.length/n-.038,width,.037,
                  shade(TREAD,.991+.032*(i%3)),a,'timber')
    w.exclusion.append(LineString([LOW,TURN,UPPER,HIGH]).buffer(width*.65))

def tent(w,q,a):
    # Small square blue sun shelters by the shop and island bridge.
    corners=[shift(q,a,x,y) for x,y in [(-1.3,-1.3),(1.3,-1.3),(1.3,1.3),(-1.3,1.3)]]
    for u,v in zip(corners,corners[1:]+corners[:1]):
        w.box(u,1.348,.047,.047,2.459,'7c8284',a,'metal')
        w.face([(*u,2.592),(*v,2.592),(*q,3.271)],'3d69a4','fabric')
        w.face([(*u,2.471),(*v,2.471),(*v,2.595),(*u,2.595)],'2b4b80','fabric')
        w.bar((*u,2.551),(*q,3.234),.037,.052,'666f7d','metal',1)
    w.box(q,.981,1.917,.684,.069,'a78a6b',a,'timber')
    for side in (-1,1):
        w.box(shift(q,a,.832*side),.604,.057,.586,.727,'645b55',a,'metal',1)

def square(w):
    # Circular paving motif in front of the shops. The arc of the
    # promenade is shared by the stair landing and the bridge approach.
    centre=Point(291.329,-3.348)
    apron=centre.buffer(14.443,quad_segs=30).union(LineString([(298.21,-4.817),(310,-3.8),(326,2.72),(335,9.844),(339.01,15.613)]).buffer(4.18))
    apron=apron.difference(w.base.buffer(-.36)).difference(w.lakes.buffer(.404))
    w.slab(apron,.06,.207,'c5c1b6','paving')
    w.exclusion.append(apron)
    for i,r in enumerate([2.252,5.18,8.402,11.442,14.107]):
        p=centre.buffer(r,quad_segs=40).difference(centre.buffer(r-.21,quad_segs=40))
        w.slab(p.intersection(apron),.207,.236,'9c9a94' if i<3 else 'b2ada2','paving')
        if i==3:
            for j in range(12):
                a=j*pi/6
                q=shift(centre.coords[0],a,r-.115)
                if apron.contains(Point(q)):
                    w.pole(q,.223,.249,.184,'675e58','metal',1)
                    w.pole(q,.247,.252,.122,'e9d5af','lamp',1)
    tent(w,(291.293,5.217),-.412)
    tent(w,(293.99,4.033),-.412)
    tent(w,(287.018,-10.012),-.419)
    walk=LineString([(309.153,-5.571),(319.733,-1.247),(329.056,2.661),(332.344,4.659),(336.117,8.181),(337.981,13.377)])
    for p,r in zip(walk.coords,list(walk.coords)[1:]):
        lake_rail(w,p,atan2(r[1]-p[1],r[0]-p[0]),dist(p,r),.246,1.031)
