"""Huitong stadium and ball courts.

Use the mapped plan for the centre and angle of the playing surfaces.
The 400 m layout, colours, infield sports, timing marks and the stand
along the west side are interpreted from the university's facility views.
"""
from math import pi,sin,cos,radians,sqrt
from shapely.geometry import Polygon,Point,LineString
from .model import rectangle,shift,TAU
from .catalogue import way,shape,BASE
from .facade import WHITE
from .land import rail,outline

CHALK='f3f3e8'
RED='b65345'
BLUE='296fae'
YELLOW='dbb73f'
STEEL='395962'
RADIUS=36.50
LANE=1.22
STRAIGHT=(400-TAU*(RADIUS+.30))/2


def lamp(w,p,a,height=11.02,stadium=False,base=0):
    w.pole(p,base+.06,height,.194 if stadium else .103,'a7aeb2' if stadium else '456060','metal')
    w.pole(p,base+.081,base+.892,.294 if stadium else .184,'808787','metal')
    if stadium:
        w.box(p,height+.849,3.842,.316,2.226,'747c82',a,'metal')
        for i in range(5):
            for j in range(3):
                q=shift(p,a,(i-2)*.742,-.218)
                w.box(q,height+.18+j*.71,.691,.43,.625,'a9acad',a,'metal')
                w.box(shift(q,a,0,-.235),height+.165+j*.71,.603,.082,.562,'ece3cc',a,'lamp')
        for i in range(13):
            w.pole(p,height*.083*(i+1),height*.083*(i+1)+.063,.233,'c4c4be','metal',1)
        w.box(shift(p,a,0,.386),height-.324,4.093,.84,.11,'828486',a,'metal')
        rail(w,shift(p,a,-2.027,.764),a,4.047,height-.267,.867)
    else:
        w.box(p,height+.037,1.38,.144,.152,STEEL,a,'metal')
        for s in (-1,1):
            q=shift(p,a,s*.52,-.32)
            w.box(q,height-.047,.39,.694,.128,'dde2dd',a,'metal')
            w.box(q,height-.119,.334,.635,.052,'fff0cf',a,'lamp')


def mark(w,p,q,z,h=.026,d=.083,c=CHALK,lod=0):
    w.bar((*p,z),(*q,z),d,h,c,'mark',lod)


def lane_mark(w,c,a,lane,z):
    """Paint the lane number in straight white strokes."""
    digits=['bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg']
    for seg in digits[lane-1]:
        x,y,X,Y={'a':(.664,-.283,.664,.283),'b':(.652,.288,0,.288),
                  'c':(0,.288,-.663,.288),'d':(-.664,.283,-.664,-.283),
                  'e':(-.661,-.288,0,-.288),'f':(0,-.288,.655,-.288),
                  'g':(0,-.288,0,.288)}[seg]
        mark(w,shift(c,a,x,y),shift(c,a,X,Y),z,.021,.096)


def track(w,p):
    center,a,_,_=rectangle(p)
    # One continuous oval and the straight sprint extension in front
    # of the stands. The mapped finish area widens on the west side.
    a=1.59213
    end=STRAIGHT*.5
    def pt(x,y=0):return shift(center,a,x,y)
    spine=LineString([pt(-end),pt(end)])
    outer=RADIUS+8*LANE
    sprint=Polygon([pt(x,y) for x,y in ((-56.774,RADIUS),(-56.774,outer),(62.61,outer),(62.61,RADIUS))])
    shape=spine.buffer(outer,quad_segs=38).union(sprint)
    w.slab(shape.buffer(.582),.01,.139,'d5cac1','stone')
    w.slab(shape,.137,.179,RED,'turf')
    w.exclusion.append(shape.buffer(2.6))
    z=.192
    for j in range(9):
        r=RADIUS+j*LANE
        ring=spine.buffer(r,quad_segs=34)
        w.rim(ring,z,z+.017,.059,'eadacf','mark')
        for x,X in [(-56.73,-end),(end,62.61)]:
            mark(w,pt(x,r),pt(X,r),z,.022,.064,'eaddd8')
        if j==8:break
        y=r+LANE/2
        lane_mark(w,pt(-42.11,y),a+pi,j+1,z+.004)
        for x in (-52.08,-39.87,50.13):
            mark(w,pt(x,r),pt(x,r+LANE),z,.022,.088)
        # Staggered starts and relay marks around the end curves.
        stagger=0 if j==0 else TAU*(j*LANE-.1)/(r+.2)
        for t,c in ((stagger,CHALK),(stagger*.5+1.193,'efb240'),(2.437,'90afd6')):
            mark(w,pt(end+r*sin(t),r*cos(t)),pt(end+(r+LANE)*sin(t),(r+LANE)*cos(t)),z,.022,.106,c)
        for u in (-33.7,-12.18,16.44,33.79):
            mark(w,pt(u,-r),pt(u,-r-.38),z,.024,.09,'f1c660',1)
    w.pole(pt(0,-2),.187,.199,.083,'e7ebd7','mark')
    shot=way(1191862760)
    w.slab(shot,.184,.206,'709346','meadow')
    w.rim(shot,.205,.219,.119,CHALK,'mark')
    w.pole((-105.62,666.423),.197,.248,1.167,'babbb3','stone')
    w.pole((-105.62,666.423),.247,.256,1.042,'898d83','stone')
    # Parallel run-ups and sand pits beyond the north goal.
    for u in (62.77,70.34):
        for offset in (-.661,.661):
            mark(w,pt(u+offset,-20.1),pt(u+offset,12.4),z)
        mark(w,pt(u-.661,-20.1),pt(u+.661,-20.1),z)
        w.box(pt(u,16.641),.208,2.692,8.744,.052,'dec194',a,'stone')
        w.box(pt(u,11.783),.212,1.265,.263,.048,'f7ece4',a,'mark')
    for u in (-56.86,55.44):
        lamp(w,pt(u,-40.18),a+pi,22.266,True)
        lamp(w,pt(u,49.481),a,22.266,True)
    # One west stand, with stepped seating broken by short public aisles.
    for j in range(5):
        y=49.783+j*.918
        top=.411+j*.393
        w.box(pt(0,y),top/2,61.76,.944,top,'acaaa3',a,'stone')
        w.box(pt(0,y-.446),top-.047,61.872,.099,.115,'ebe9db',a,'frame')
        for i in (-1,0,1):
            q=pt(i*20.04,y)
            w.box(q,top+.103,17.968,.569,.211,'d9d8ce',a,'frame')
            for k in range(36):
                r=shift(q,a,(k-17.5)*.49)
                w.box(r,top+.231,.469,.461,.062,'f0efe1' if j!=2 else 'bfc5c8',a,'frame',1)
        for i in (-1,1):
            w.box(pt(i*10.033,y-.238),top-.047,1.843,.496,.105,'dbd7c5',a,'stone')
    rail(w,pt(-30.4,53.884),a,60.8,2.037,1.036)
    w.exclusion.append(LineString([pt(-32,51.1),pt(32,51.1)]).buffer(3.81))
    for x in (-29.81,-10.04,10.04,29.81):
        w.access.setdefault('stairs',[]).append([list(pt(x,49.334)),list(pt(x,53.052)),.131,1.986,1.679])
    w.access.setdefault('decks',[]).append([outline(Polygon([pt(x,y) for x,y in
                  ((-30.87,53.032),(-30.87,53.856),(30.87,53.856),(30.87,53.032))])),1.987])
    for j in range(4):
        walk=Polygon([pt(x,y) for x,y in [(-30.84,49.311+j*.918),(30.84,49.311+j*.918),
                    (30.84,50.23+j*.918),(-30.84,50.23+j*.918)]])
        w.access.setdefault('decks',[]).append([outline(walk),.411+j*.393])


def football(w,p,a,l,d,h):
    def pt(x,y=0):return shift(p,a,x,y)
    def line(x,y,u,v,tone=CHALK,width=.102,delta=0):
        mark(w,pt(x,y),pt(u,v),h+.031+delta,.021,width,tone)
    def arc(x,y,r,t0,t1,n):
        for j in range(n):
            t=t0+j*(t1-t0)/n
            u=t+(t1-t0)/n
            line(x+r*cos(t),y+r*sin(t),x+r*cos(u),y+r*sin(u))
    for j in range(14):
        w.box(pt((j-6.5)*l/14),h-.033,l/14,d,.066,'285c3d' if j%2==0 else '2d6141',a,'turf')
    # The goals sit in small green returns beyond the rectangular pitch.
    x=l*.478
    y=d*.475
    for s in (-1,1):
        w.box(pt(s*(l/2+.65)),h-.032,1.378,13.46,.065,'285838',a,'turf')
        line(-x,y*s,x,y*s)
        line(x*s,-y,x*s,y)
        for depth,width in ((16.5,20.16),(5.5,9.166)):
            line(s*(x-depth),-width,s*(x-depth),width)
            for sign in (-1,1):line(s*(x-depth),width*sign,s*x,width*sign)
        angle=0 if s<0 else pi
        arc(s*(x-11),0,9.15,angle-.921,angle+.921,15)
        w.pole(pt(s*(x-11)),h+.025,h+.052,.166,CHALK,'mark')
        for j in (-1,1):
            v=j*3.66
            w.pole(pt(s*x,v),h,h+2.44,.065,WHITE,'frame')
            w.pole(pt(s*(x+1.935),v),h,h+1.96,.052,WHITE,'frame')
            w.bar((*pt(s*x,v),h+2.44),(*pt(s*(x+1.933),v),h+1.925),.084,.084,WHITE,'metal')
            for k in range(13):
                start=h+.14+k*.183
                w.bar((*pt(s*x,v),start),(*pt(s*(x+1.938),v),start*.787),.015,.015,CHALK,'metal',1)
            for k in range(9):
                x0=s*(x+k*.219)
                w.bar((*pt(x0,v),h),(*pt(x0,v),h+2.44-.059*k),.014,.014,CHALK,'metal',1)
            w.pole(pt(s*x,j*y),h,h+1.66,.033,WHITE,'frame',1)
            w.face([(*pt(s*x,j*y),h+1.625),(*pt(s*x,j*y),h+1.208),
                    (*pt(s*x-.464,j*y+.163),h+1.381)],'e4a21f','fabric')
        w.box(pt(s*x),h+2.44,.124,7.459,.124,WHITE,a,'frame')
        w.box(pt(s*(x+1.932)),h+1.945,.078,7.376,.074,WHITE,a,'frame')
        for j in range(12):
            w.box(pt(s*(x+1.93)),h+j*.169+.066,.014,7.332,.013,CHALK,a,'metal',1)
        for j in range(40):
            v=(j-19.5)*.183
            w.box(pt(s*(x+1.93),v),h+.974,.017,.018,1.925,CHALK,a,'metal',1)
            w.bar((*pt(s*x,v),h+2.44),(*pt(s*(x+1.93),v),h+1.953),.017,.019,CHALK,'metal',1)
    arc(0,0,9.15,0,TAU,55)
    line(0,-y,0,y)
    # Rugby uses yellow marks on top of the same turf.
    for v in (-27.1,27.1):
        line(-45.08,v,45.08,v,YELLOW,.082,.012)
    for u in (-45.08,-23.09,23.09,45.08):
        line(u,-27.1,u,27.1,YELLOW,.083,.012)
    for u in (-9.981,9.981):
        for j in range(11):line(u,j*5.11-26.02,u,j*5.11-23.98,YELLOW,.09,.012)
    for y in (-22.1,-12.1,12.1,22.1):
        for x in (-42.6,-22.9,-10.01,0,10.01,22.9,42.6):
            line(x-1.751,y,x+1.751,y,YELLOW,.082,.014)
    w.pole(p,h+.049,h+.066,.18,CHALK,'mark')


def tennis(w,p,a,h,color):
    def pt(x,y=0):return shift(p,a,x,y)
    def line(x,y,u,v):
        mark(w,pt(x,y),pt(u,v),h+.044,.014,.069)
    w.box(p,h+.016,23.831,11.028,.033,color,a,'turf')
    for s in (-1,1):
        line(-11.885,s*5.485,11.885,s*5.485)
        line(-11.885,s*4.115,11.885,s*4.115)
        line(s*11.885,-5.485,s*11.885,5.485)
        line(s*6.4,-4.115,s*6.4,4.115)
        line(s*11.885,0,s*11.59,0)
        w.pole(pt(0,s*6.34),h,h+1.125,.049,STEEL,'metal')
    line(-6.4,0,6.4,0)
    # The tape drops from the post to the strap at the net centre.
    for i in range(16):
        def top(j):return h+.914+.158*((j-8)/8)**2
        p0=pt(0,(i-8)*.791)
        p1=pt(0,(i-7)*.791)
        w.bar((*p0,top(i)),(*p1,top(i+1)),.047,.069,WHITE,'frame')
        for j in range(9):
            w.bar((*p0,top(i)-.081-j*.096),(*p1,top(i+1)-.081-j*.096),.012,.012,'1e2b2d','metal',1)
        for j in range(7):
            q=pt(0,(i-8+j/7)*.791)
            w.pole(q,h+.036,top(i),.007,'22373b','metal',1)
    w.pole(p,h,h+.92,.029,WHITE,'frame')

def basketball(w,p,a,l,d,h):
    half=l<21
    x=7.013 if half else 13.768
    width=min(d/2-.319,7.424)
    def pt(u,v=0):return shift(p,a,u,v)
    def line(x,y,u,v):mark(w,pt(x,y),pt(u,v),h+.036,.021,.074)
    def arc(cx,r,t0,t1,count=31):
        for i in range(count):
            u=t0+(t1-t0)*i/count
            v=t0+(t1-t0)*(i+1)/count
            line(cx+r*cos(u),r*sin(u),cx+r*cos(v),r*sin(v))
    for s in (-1,1):
        line(-x,s*width,x,s*width)
        line(s*x,-width,s*x,width)
    if not half:
        line(0,-width,0,width)
        w.pole(p,h,h+.018,1.798,'b46657','turf')
        arc(0,1.8,0,TAU)
    for s in ((1,) if half else (-1,1)):
        w.box(pt(s*(x-2.895)),h+.008,5.78,4.87,.019,'b05d52',a,'turf')
        line(s*(x-5.802),-2.455,s*(x-5.802),2.455)
        u=s*(x-1.471)
        center=pi if s==1 else 0
        for t in (-1,1):
            line(s*x,2.456*t,s*(x-5.802),2.456*t)
            line(s*x,6.557*t,u-1.603*s,6.557*t)
        arc(s*(x-5.802),1.812,0,TAU)
        arc(u,6.75,center-1.329,center+1.329)
        # Blue cantilever, transparent backboard and a wire rim with knotted net.
        blue='314f97'
        post=pt(s*(x+.801))
        w.box(post,h+1.094,.31,.332,2.221,blue,a,'metal')
        w.bar((*post,h+2.051),(*pt(u+s*.539),h+3.536),.244,.289,blue,'metal')
        w.box(pt(s*(x-.251)),h+3.53,1.821,.251,.151,blue,a,'metal')
        w.bar((*post,h+1.19),(*pt(u+s*.48),h+3.516),.071,.071,blue,'metal')
        for side in (-1,1):
            w.bar((*post,h+2.132),(*pt(u+s*.421,side*.75),h+3.631),.054,.074,blue,'metal',1)
        back=pt(u+.327*s)
        w.box(back,h+3.448,.057,1.818,1.09,'b2cacc',a,'balustrade')
        for v in (-1,1):
            w.box(shift(back,a,0,.906*v),h+3.448,.089,.047,1.121,STEEL,a,'metal')
            w.box(back,h+3.448+v*.539,.088,1.812,.041,STEEL,a,'metal')
            w.box(shift(back,a,-.055*s,v*.283),h+3.299,.018,.046,.452,WHITE,a,'frame')
            w.box(shift(back,a,-.055*s),h+3.299+v*.212,.018,.596,.044,WHITE,a,'frame')
        def rim(j,r):return shift(pt(u),TAU*j/16,r)
        for j in range(16):
            w.bar((*rim(j,.229),h+3.041),(*rim(j+1,.229),h+3.041),.028,.028,'d9502b','metal')
            for side in (-1,1):
                w.bar((*rim(j,.224),h+3.024),(*rim(j+side,.143),h+2.639),.009,.009,WHITE,'metal',1)


def fence(w,p,a,length,b,h,gate=False,mesh=True):
    def pt(x):return shift(p,a,x)
    count=max(2,round(length/3.217))
    for i in range(count+1):
        w.pole(pt(i*length/count),b,b+h,.052,'33585b','metal')
    for z in (h,h*.58,.121):
        for s in (-1,1):
            r=1.217 if gate and z<2.45 else 0
            q=pt(length/2+s*(length*.5+r)*.5)
            w.box(q,b+z,length*.5-r,.083,.076,'385b5a',a,'metal')
    if gate:
        for s in (-1,1):
            w.pole(pt(length/2+s*1.211),b,b+2.467,.082,'283f3b','metal')
        w.box(pt(length/2),b+2.432,2.48,.148,.131,STEEL,a,'metal')
    # Fine chain link resolves in the close representation, leaving a
    # clear gate in both diagonals.
    if mesh:
        samples=round(length/.282)
        for i in range(samples):
            u=length*(i+.5)/samples
            if gate and abs(u-length/2)<1.27:continue
            for side in (-1,1):
                du=side*min(h*.61,u,length-u,max(.05,abs(u-length/2)-1.204) if gate else h)
                w.bar((*pt(u),b+.116),(*pt(u+du),b+h-.041),.011,.012,'4d6e6a','metal',1)


def hardcourts(w):
    from .grounds import bench
    # Fences around pairs, shared centre net and white lighting mast.
    for x,y,a in [(-66.72,710.91,1.589),(-27.066,711.68,1.584),(-27.57,753.14,1.587)]:
        q=(x,y)
        for s in (-1,1):
            fence(w,shift(q,a,s*19.41,-17.923),a+pi/2,35.846,.16,4.5)
            fence(w,shift(q,a,-19.42,s*17.923),a,38.84,.16,4.5,True)
        for u in (-12.1,0,12.1):
            for s in (-1,1):
                lamp(w,shift(q,a,u,s*17.73),a if s==1 else a+pi,9.521)
        for u in (-2.293,2.291):
            bench(w,shift(q,a,u),a,.166)
        lamp(w,q,a,11.341)
        for u in (-8.252,8.252):
            r=shift(q,a,u,0)
            w.box(r,.786,.635,.413,1.266,'bcb9af',a,'metal')
            w.box(r,1.434,.731,.518,.114,WHITE,a,'frame')
    for s in (-1,1):
        a=1.596
        q=shift((-67.411,757.866),a,-23.386,18.335*s)
        fence(w,q,a,46.77,.18,3.96,True,False)
        for i in range(4):
            lamp(w,shift(q,a,2.868+13.84*i),a if s>0 else a+pi,9.612)
    # The row of paired poles behind the basketball courts appears in
    # the facility aerial. The exact division of activities is uncertain.
    for i in range(5):
        x=-81.221+6.71*i
        for sign in (-1,1):
            q=(x,788.13+4.74*sign)
            w.pole(q,.132,2.52,.053,STEEL,'metal')
        w.box((x,788.13),2.458,.046,9.482,.052,WHITE,0,'metal')
        for k in range(9):
            w.box((x,788.13),2.42-k*.101,.021,9.48,.014,STEEL,0,'metal',1)
    apron=Polygon([(-85.53,779.35),(-48.82,780.21),(-49.09,796.221),(-85.99,795.141)])
    w.slab(apron,.055,.142,'368675','turf')
    w.exclusion.append(apron.buffer(1.46))
    # Canopied benches in the gaps between the green courts.
    for x,y in [(-10.391,746.693),(-10.391,757.821),(-10.57,719.21),(-10.72,703.11)]:
        for dy in (-1.212,1.212):bench(w,(x,y+dy),-pi/2,.16)
        for s in (-1,1):
            w.pole((x+.201,y+s*2.38),.14,2.103,.047,STEEL,'metal')
        w.box((x,y),2.149,1.38,5.21,.117,WHITE,0,'metal')


def sports(w):
    w.use('Sports_park')
    for record in BASE['sports_park']:
        p=shape(record["rings"])
        q,a,l,d=rectangle(p)
        role=record["role"]
        if role=='track':track(w,p)
        elif role=='pitch':football(w,q,a,l,d,.231)
        elif role=='tennis':
            w.slab(p,.064,.162,'568d78' if q[1]>732 else '498e83','turf')
            tennis(w,q,a,.162,'416aae' if q[1]>732 else '408fca')
        elif role=='basketball':
            w.slab(p.buffer(.61,join_style=2),.062,.153,'428f7c','turf')
            basketball(w,q,a,l,d,.154)
    hardcourts(w)
    from .park_gardens import grounds
    grounds(w)


def gym_roof(w,q,a,l,d,t):
    """One blue and two pale courts turned across the gym roof."""
    def pt(x,y=0):return shift(q,a,x,y)
    w.box(q,t+.122,l-.75,d-1.17,.179,'a3ab6c',a,'turf')
    for i,x in enumerate((29.32,10.77,-7.78)):
        y=2.217
        w.box(pt(x,y),t+.226,18.51,39.516,.051,'378579' if not i else 'a2ae6e',a,'turf')
        tennis(w,pt(x,y),a+pi/2,t+.261,'467fad' if not i else '9cbbb6')
    for s in (-1,1):
        fence(w,pt(-17.022,23.94*s),a,60.721,t+.216,3.455,False)
        fence(w,pt(13.34+s*30.361,-23.94),a+pi/2,47.88,t+.216,3.455)
    for x in (-13.624,8.41,32.223):
        lamp(w,pt(x,23.415),a,t+4.31,base=t+.18)
    # The service area disappears behind the tall double blade at the gate.
    w.box(pt(-31.197),t+.19,27.212,d-.68,.183,'bab6ab',a,'roof')
    w.box(pt(-43.83),t+.83,2.316,d+.169,1.594,WHITE,a,'frame')
    for s in (-1,1):
        w.box(pt(-30.969,s*25.33),t+.83,27.947,.612,1.593,WHITE,a,'frame')
        r=pt(-28.944,s*19.21)
        w.box(r,t+.831,18.233,5.359,1.067,'dfddd1',a,'stone')
        w.box(r,t+1.445,18.451,5.374,.21,WHITE,a,'frame')
        for j in range(3):
            w.box(pt(-35.016+j*6.066,s*16.502),t+.867,4.914,.154,.869,'596264',a,'screen')
    for x in (-37.93,-31.03,-24.13):
        for i in range(5):
            if x>-32 and i in [0,4]:continue
            q0=pt(x,(i-2)*6.085)
            w.box(q0,t+.768,4.804,4.269,.998,'bcbdb4',a,'hvac')
            w.box(q0,t+1.29,4.909,4.373,.179,'e3e5e1',a,'metal')
            for s in (-1,1):
                v=shift(q0,a,s*1.16)
                w.pole(v,t+1.377,t+1.502,.965,'696e70','metal')
                w.pole(v,t+1.499,t+1.566,.241,'9b9c96','metal',1)
    for x,y in ((39.982,-21.831),(-12.436,-23.23)):
        r=pt(x,y)
        w.box(r,t+1.638,5.11,3.662,2.873,'eee5db',a,'stone')
        w.box(r,t+3.116,5.627,4.08,.258,WHITE,a,'frame')
        w.box(shift(r,a,0,1.86),t+1.38,1.83,.132,2.378,'a07554',a,'timber')
        for j in (-1,1):
            w.box(shift(r,a,j*.183,1.94),t+1.38,.078,.086,.59,'604f40',a,'metal',1)
