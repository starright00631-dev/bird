"""Lake elevations of the cultural cluster, arts gallery and student centre.

See the three quarter views in the university CC gallery and the oblique
island photograph. Midpoints of the curtain wall, offsets, fins and folded
roof heights are estimated. Keep the paths between the separate volumes.
"""
import math
from shapely.geometry import Polygon, Point
from .facade import Elevation, WHITE, TRIM, METAL
from .model import shift, edges, sin, cos
from .land import rail, outline
from .grounds import bed, bench
from .landmarks import stairs

GREY='6e797e'
CHALK='eeece6'

def screen(f,l,b,t,spacing,depth):
    # Tall narrow slit lights set between pairs of solid metal panels.
    n=max(1,round(l/spacing))
    d=l/n
    f.band((b+t)/2,depth-.25,t-b,.31,'363d43','screen')
    for j in range(n):
        x=(j+.5)*d
        span=d*(.47 if j%4==2 else .249 if j%4==1 else .16)
        f.glass(x,(b+t)/2,depth,d*.64,t-b-.36,2,'345260',.066,True)
        for s in (-1,1):
            w=(d-span)/2
            f.box(x+s*(span+w)*.5,(b+t)/2,depth+.16,w-.028,t-b,.248,WHITE,'frame')
            f.box(x+s*(span+w)*.5,(b+t)/2,depth+.305,.021,t-b,.052,'b2ad9f','metal',1)
    for z in (b,t):
        f.band(z,depth+.07,.118,.521,'c6cccb','metal')

def gallery(f,t):
    # The night image resolves seventeen glazed bays and nine bright fins
    # in the large oriel. The lettering is read looking sideways.
    l=f.l
    f.glass(l/2,3.94,.18,l,7.82,round(l/1.64),'365261',.072,True)
    for j in range(3):
        x=.83+j*8.186
        f.w.pole(f.at(x,1.85),.03,7.89,.346,CHALK,'stone')
        f.w.pole(f.at(x,1.85),7.62,7.905,.457,WHITE,'frame')
    for z in (3.92,7.91):
        f.band(z,.91,.32,2.28,'c5c5bb','stone')
        f.band(z+.07,1.84,.079,.77,'adb0ab','metal')
    f.door(l*.676,.16,.41,5.78)
    f.sign('文化创意群落',6.072,2.291,.493,2.788,'3d454f',.79)
    for j in range(18):
        f.box(l*(j+.5)/18,7.681,1.136,.082,.13,2.363,'a5a6a1','metal',1)
        if j%4==1:f.box(l*(j+.5)/18,7.572,1.364,1.199,.083,.167,'d5eeff','lamp')
    d=2.42
    lo,hi=8.113,t+.21
    h=hi-lo
    f.band(lo-.19,d/2,.513,d+.68,'4d525e','metal')
    f.band(hi+.1,d/2,.389,d+.62,'555863','metal')
    for u in (.021,l-.021):
        f.box(u,(hi+lo)/2,d/2,.28,h,d+.4,'565e62','metal')
    left=.31
    right=l-3.51
    step=(right-left)/17
    for j in range(17):
        x=left+step*(j+.5)
        for b,u,c in [(0,.393,'315665'),(.393,.791,'688699'),(.791,1,'4d85a4')]:
            f.glass(x,lo+.5*h*(b+u),d,step-.023,h*(u-b)-.027,1,c,.029)
        f.box(x,lo+.383*h,d+.061,step,.061,.082,'375060','metal')
        f.box(x,hi+.086,d+.271,step-.024,.351,.063,'59626b','metal')
        if j>7:f.box(x-step*.5,(hi+lo)/2,d+.44,.103,h+.182,.79,'dadcd5','frame')
        f.box(x-step*.5,(hi+lo)/2,d+.123,.065,h,.176,'30414a','metal')
    for r in (0,.393,.791,1):
        f.box((left+right)/2,lo+r*h,d+.109,right-left,.094,.213,'284250','metal')
    # Facing panels and corner return of the grey sign blade.
    for j in range(2):
        for k in range(5):
            f.box(right+.83+1.642*j,lo+h*(k+.5)/5,d+.11,1.615,h*.2-.022,.648,'555866','metal')
    f.box(l-.11,(hi+lo)*.5,d+.187,.366,h+.272,.89,'424858','metal')
    f.sign('GALLERY',hi-4.31,d+.491,1.744,8.28,WHITE,right+.91)
    f.box(l*.25,hi+.918,-.83,7.94,1.93,4.84,'595c61','screen')
    for j in range(29):
        f.box(l*.25-3.84+j*.276,hi+.92,1.614,.077,1.92,.22,'797a77','metal',1)

def veranda(f,t):
    """Curving corridor and projecting roof over the paired roof peaks."""
    l=f.l
    n=15
    # The joint between the two blocks opens onto the stair landing.
    f.band(3.99,.037,7.88,.18,'514f54','slate')
    f.band(8.003,1.26,.447,3.24,'dbd8cf','stone')
    for x in (.19,.37,.55,.74,.87):
        f.glass(l*x,3.84,.24,l*.096,7.28,4,'335363',.085,True)
    for j in range(n):
        s=j/n
        def outer(x):return f.at(l*x,2.77+2.33*sin(math.pi*x))
        p,q=outer(s),outer(s+1/n)
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        d=math.dist(p,q)
        g=Elevation(f.w,p,a,d)
        span=Elevation(f.w,f.at(l*s),f.a,l/n)
        for i in range(2):
            z=8.31+3.51*i
            span.band(z+1.71,.109,3.56,.21,'e5d9c1','stone')
            if j%3==1:
                span.box(d*.48,z+1.543,.277,1.195,2.44,.144,'866148','timber')
                span.box(d*.48-.45,z+1.353,.384,.049,.562,.117,'969893','metal',1)
                span.box(d*.62,z+2.51,.407,.753,.339,.074,'3a6284','metal',1)
            elif j%3==2:
                span.glass(span.l*.58,z+1.66,.232,span.l*.76,2.47,2,'425966',.074)
            g.box(d*.526,z+3.443,-1.401,d*.387,.098,.243,'d3eaff','lamp')
            g.band(z+.24,-2.34,.436,5.38,CHALK,'stone')
            g.band(z+.56,.243,.19,.26,'cebd96','frame')
            if j in (0,3,4,6,10,11):
                g.band(z+.918,.159,.738,.048,'899795','balustrade')
            else:
                g.band(z+.923,.159,.762,.12,'c9b58e','brick')
            g.band(z+1.21,.178,.067,.072,'777773','metal')
            for k in range(2):
                g.box(k*d/2,z+.88,.154,.047,.68,.071,GREY,'metal')
            if j in (1,3,6,9,14):
                g.box(.108,z+1.76,-.54,.26,3.56,.26,WHITE,'frame')
        if j>=9:
            for k in range(3):
                g.box((k+.5)*d/3,11.91,.41,.245,6.94,.45,'f4f3ec','frame')
            if j==12:
                g.brace(.08,8.37,2.01,15.38,.69,.115,.23,'b5bcb9')
                g.brace(2.01,8.37,.08,15.38,.69,.115,.23,'b5bcb9')
        g.band(15.46,-2.36,.31,5.82,'595a5a','metal')
        # One narrow slot per panel between the dark horizontal cappings.
        g.glass(d*.42,17.818,.021,d*.52,4.08,2,'355468',.062,True)
        for frac,mid in ((.334,.166),(.499,.751)):
            g.box(mid*d,17.786,.241,frac*d-.028,4.011,.439,'efedf0','frame')
        for h in (15.716,19.811):g.band(h,.235,.149,.599,'87888b','metal')
        for h in (8.12,11.819,15.34):
            for k in range(9):
                g.box(d*(k+.5)/9,h,-.15,.051,.272,1.01,'7c8083','metal',1)
        g.band(t-.25,-2.08,.34,5.28,WHITE,'frame')
        g.band(t+.36,-1.12,.94,.063,'708b99','balustrade')
        g.band(t+.856,-1.12,.069,.077,'83878c','metal')
        g.band(t+1.11,-1.48,.179,4.76,WHITE,'frame')
        g.box(.123,t+.33,-.66,.124,1.66,.118,WHITE,'frame')
        if j%3==1:
            g.box(.23,4.14,-.7,.58,8.21,.64,'b5b6b0','stone')

def folded_studio(w,f):
    """Glazed two-peak hall below the external gallery access."""
    # The shed extends towards the lake and is connected to the main block
    # at its rear. Each inclined beam shares the rake of the glass below it.
    d=15.54
    start,end=3.36,32.19
    pitch=(end-start)/4
    corners=[(start+j*pitch,7.71 if j%2 else 5.03) for j in range(5)]
    poly=Polygon([f.at(u,v) for u,v in ((start,0),(start,d),(end,d),(end,0))])
    w.exclusion.append(poly)
    w.solids.append(['CC',.01,5.1,outline(poly),[]])
    w.slab(poly,.02,.38,'b4b6aa','stone')
    # Transom, projecting sills, doubled vertical fins and raked fascia.
    for j,((x,h),(X,H)) in enumerate(zip(corners,corners[1:])):
        f.brace(x,h,X,H,d+.58,.77,1.59,'e3e3df')
        f.brace(x,h-.42,X,H-.42,d+.49,.094,.94,'808990')
        f.brace(x,h+.36,X,H+.36,d+.12,.127,1.13,'f5f4ee')
        # Inclined roof plane spans from the front to the rear.
        f.brace(x,h,X,H,d*.5,.265,d,'c8cab9')
        f.brace(x,h+.23,X,H+.23,d*.584,.254,d*.72,'7b9444')
        f.w.bar((*f.at(x,d-.633),h+1.329),(*f.at(X,d-.633),H+1.329),.058,.058,'858685','metal')
        for i in range(5):
            left=x+i*pitch/5
            right=left+pitch/5
            b=h+(H-h)*i/5
            t=h+(H-h)*(i+1)/5
            f.w.face([(*f.at(left,d-.625),b+.34),(*f.at(right,d-.625),t+.34),
                      (*f.at(right,d-.625),t+1.298),(*f.at(left,d-.625),b+1.298)],'7d9593','balustrade')
            f.box(left,b+.751,d-.617,.036,1.141,.044,'6c7d81','metal')
        for i in range(5):
            u=x+(i+.5)*pitch/5
            top=h+(H-h)*(i+.5)/5
            f.glass(u,(top+.02)/2,d,pitch/5,top-.71,1,'25485a',.106,True)
            if j in (0,3) or i in (0,4):
                f.box(u-pitch/10,top/2,d+.47,.26,top,.99,WHITE,'frame')
        f.box(x+pitch/2,.54,d+.29,pitch,.39,.91,'a4a69f','stone')
        f.box(x+pitch/2,3.91,d+.126,pitch,.097,.188,'40565d','metal')
    for x in (start,end):
        f.box(x,2.66,d*.5,.38,5.11,d,'e2e3de','stone')
        f.box(x,5.03,d*.5,.46,.77,d+.86,WHITE,'frame')
    for j in (1,3):
        x,h=corners[j]
        for i in range(4):
            f.box(x,h+.27,d*(.34+i*.154),.31,.15,.37,WHITE,'frame',1)
    for x in (start-1.67,end+1.18):
        p=f.at(x,16.94)
        bed(w,p,f.a,2.34,1.59,.27,.33,'477331')
        w.streetProps.append(('tree',p,.88,5.79))

def end_screen(f,t):
    """The western white block seen across the plaza above the shops."""
    l=f.l
    f.band(3.996,.029,8.05,.13,'45474b','slate')
    for row in range(2):
        for j in range(5):
            f.glass(l*(j+.5)/5,2.04+row*4.04,.175,l*.163,3.53,4,'3a5b68',.073,True)
    for j in range(7):
        f.box((.344+j)*l/6.8,4.103,2.29,.413,8.11,.472,WHITE,'frame')
    for z in (4.1,8.12):
        f.band(z-.167,1.29,.386,2.976,'d6d5cd','stone')
    f.band(8.264,1.46,.19,3.4,'8c8a89','metal')
    left=l*.235
    # A small stack of open landings next to a full-height diagonal brace.
    for k in range(3):
        z=8.32+k*3.84
        f.box(left*.5,z+1.692,.23,left,3.77,.489,'b5aa96','stone')
        f.glass(left*.45,z+1.81,.533,left*.64,3.15,4,'2f4553',.072,True)
        f.box(left*.5,z,1.242,left,.273,3.157,WHITE,'frame')
        rail(f.w,f.at(.018,2.593),f.a,left-.032,z+.12,.941,True)
        f.box(left+2.88,z+1.732,1.06,5.46,3.64,2.1,'515359','screen')
        f.box(left+2.87,z-.081,1.82,5.661,.297,1.515,WHITE,'frame')
        u=left+5.48
        n=(4,4,4)[k]
        dx=(l-u)/n
        for j in range(n):
            x=u+dx*j
            light=dx*(.34 if k==1 else .22 if k else .47)
            offset=dx*(.24 if k==1 else .58 if k else .018)
            if k==0 and j>1:offset=.43*dx
            f.glass(x+offset+light/2,z+1.782,2.216,light+.08,3.457,1,'334c54',.044,True)
            for s,tile in [(0,offset),(light+offset,dx-light-offset)]:
                f.box(x+s+tile/2,z+1.862,1.185,tile-.018,3.773,2.673,CHALK,'frame')
            for h in (z+.07,z+3.574):
                f.box(x+offset+light/2,h,1.185,light,.445,2.663,CHALK,'frame')
        f.box(u+(l-u)/2,z+3.712,2.544,l-u,.069,.052,'b2b5b7','metal',1)
    for j in range(6):
        f.box(left+j*1.112,14.029,2.617,.218,11.533,.565,WHITE,'frame')
    f.brace(left+.876,8.263,left+3.779,19.73,2.722,.229,.386)
    f.brace(left+3.779,8.263,left+.876,19.73,2.722,.229,.386)
    f.band(t-.129,1.31,.246,3.028,'e5e4df','stone')
    rail(f.w,f.at(.1,2.31),f.a,l-.22,t+.023,1.232,True)
    f.band(t+1.698,1.06,.339,3.91,CHALK,'frame')
    for j in range(6):
        f.box(.05+j*(l-.1)/5,t+.796,1.726,.198,1.661,.211,WHITE,'frame')
    f.box(left+1.742,5.778,2.365,1.495,4.204,.778,'d9d7d0','stone')
    f.sign('文化创意群落',5.973,2.79,.496,2.677,'43464e',left+1.791)

def cultural_face(f,b,t,n):
    l=f.l
    x,y=f.start
    if 319<x<320.5 and -2.39<f.a<-2.21:
        gallery(f,t)
    elif 362<x<365 and -2.39<f.a<-2.11:
        veranda(f,t)
        folded_studio(f.w,f)
    elif 263<x<266 and f.a<-2.20 and l>30:
        end_screen(f,t)
    elif 264<x<274 and f.a<-2.1 and 2<l<4:
        f.band(4.019,.279,8.071,.61,'48464b','slate')
        f.box(.37,4.02,1.684,.484,8.033,.427,CHALK,'frame')
        f.gallery(8.03,19.93,3,'c9b6a1',2.661)
        for z in (8.23,12.06,15.9):
            f.band(z+.734,2.687,.892,.169,'c8b697','brick')
        f.band(21.691,1.216,.267,3.84,WHITE,'frame')
        f.box(.28,20.792,1.793,.208,1.727,.211,WHITE,'frame')
    elif l>18 and t>11 and cos(f.a)<.33:
        if x<306 and f.a>2.57:
            # Rounded return facing the plaza. White fascia above two open
            # corridors, with staggered groups of narrow vertical lights.
            f.gallery(b,t-4,n-1,'c9b597',2.6)
            screen(f,l,t-4,t,l/8,2.41)
            for i in range(7):
                f.box(l*.235+i*.86,12.61,2.76,.248,7.18,.36,WHITE,'frame')
        elif x<267 or x>397:
            f.glass(l/2,t*.47,.16,l,t*.92,round(l/1.62),'496c78',.12,True)
            for z in (4.16,8.27,12.13,16.01,t):
                f.band(z,1,.32,2.46,WHITE,'frame')
            for j in range(round(l/1.54)):
                x=(j+.5)*1.54
                if j%5 in (2,3,4):
                    f.box(x,14,.68,.98,11.82,1.07,WHITE,'frame')
                if j%4==0:f.box(x,4.18,1.4,.64,8.36,.72,WHITE,'frame')
        else:f.gallery(b,t,n,'bda37a',2.17)
    elif l>11 and t>11:
        f.gallery(b,t,n,'bda77d',1.39)
        for j in range(round(l/1.35)):
            f.box(j*1.35+.4,t-3.95,1.62,.14,7.89,.36,WHITE,'frame')
    else:return False
    return True

def theatre_square(w):
    # Tiered walk between the water and the gallery. The two banks of
    # seating climb back to the raised walk on either side of the bridge.
    f=Elevation(w,(319.97,-137.60),-2.30,27.36)
    p=Polygon([f.at(u,v) for u,v in ((0,.37),(27.3,.37),(27.3,7.16),(0,7.16))])
    w.slab(p,3.64,4.078,'cac6bc','paving')
    w.access.setdefault('high',[]).append([outline(p),4.078])
    w.exclusion.append(p)
    for j in range(5):
        for v in (3.18,6.83):
            f.box(j*5.62+1.78,1.84,v,.69,3.72,.67,'b3b3ab','stone')
    from .library import funnel_lamp
    from .trees import shrub
    from .circulation import add_walls
    # The small glazed room below the garden has a single gable. Its white
    # side faces the island, a clerestory separates the two tiled bands.
    a,b,middle=4.62,12.87,8.735
    front=17.06
    room=Polygon([f.at(x,y) for x,y in [(a,8.11),(a,front),(17.41,front),(17.41,8.11)]])
    w.slab(room,.061,.323,'b6b6a7','paving')
    add_walls(w,[(room,.08,4.835)])
    w.exclusion.append(room.buffer(1.12))
    for x0,z0,x1,z1 in [(a,4.86,middle,6.276),(middle,6.276,b,4.86)]:
        f.brace(x0,z0,x1,z1,front*.5+3.95,.35,front-7.64,WHITE)
        f.brace(x0,z0,x1,z1,front*.5+3.95+.53,.187,front-8.83,'7c9541')
        f.brace(x0,z0,x1,z1,front+.199,.624,.73,'e0dfd9')
        f.w.bar((*f.at(x0,front-.454),z0+1.23),(*f.at(x1,front-.454),z1+1.23),.049,.064,'72787d','metal')
        for j in range(4):
            x=x0+(x1-x0)*(j+.5)/4
            z=z0+(z1-z0)*(j+.5)/4
            width=(x1-x0)/4
            f.glass(x,z*.5,front,width,z-.61,1,'618a8e',.061)
            f.box(x-width*.5,z*.5,front+.133,.095,z-.335,.19,'334353','metal')
            f.box(x,z+.705,front-.458,width-.02,.97,.047,'8a9792','balustrade')
            f.box(x-width*.5,z+.702,front-.428,.031,1.092,.042,'5d787c','metal')
        f.box(.5*(x0+x1),3.469,front+.105,x1-x0,.084,.15,METAL,'metal')
    for j in range(6):
        f.box(a,2.548,8.824+j*1.466,.106,4.554,1.455,'3a6a7a','glass')
        f.box(a-.038,2.536,8.11+j*1.466,.234,4.72,.119,METAL,'metal')
    f.box(b,2.533,12.792,.285,4.824,8.77,WHITE,'frame')
    f.box(a,4.883,12.792,.338,.443,8.77,WHITE,'frame')
    right=17.41
    f.box((right+b)/2,2.632,12.641,right-b,4.839,8.88,'e2e2dd','stone')
    f.glass((b+right)/2,3.964,front+.175,right-b,.932,5,'3b5a61',.056)
    f.box((right+b)/2,4.953,front+.194,right-b,.757,.412,'efede8','stone')
    f.box((right+b)/2,5.253,12.613,right-b,.372,8.781,'7b8639','turf')
    for k in range(3):
        y=front-.44-k*.92
        for j in range(9):
            x=b+.19+j*.51
            shrub(w,f.at(x,y),.557,5.298,'743846' if k==2 else '879448','bush',.62,1)
    rail(w,f.at(b,front+.153),f.a,right-b,5.317,1.026,True)
    # Wrap the water around the small viewing platforms and the tree grates.
    edge=Polygon([f.at(x,y) for x,y in [(-3.54,4.12),(24.47,3.72),(28.14,30.15),
                 (8.73,24.69),(-4.45,16.89)]])
    pad=edge.difference(w.lakes.buffer(.021)).difference(room)
    w.slab(pad,.032,.186,'b6b4aa','paving')
    w.exclusion.append(edge)
    for i in range(5):
        lo=12.57+i*2.312
        d=20.62+1.12*i
        f.box(lo,.378,d,2.187,.628,3.998,'b5afa5','stone')
        f.box(lo,.697,d,2.248,.088,4.023,'d7d5c9','stone')
        f.box(lo,.725,d-.98,2.123,.093,.773,'a77652','timber')
        if i%2==0:
            bed(w,f.at(lo,d+.62),f.a,1.68,1.41,.747,.18,'638238',True)
        else:bench(w,f.at(lo,d+.612),f.a,.749,False)
    # At the front of the covered passage the roof is a planted viewing deck.
    outer=Polygon([f.at(x,y) for x,y in [(-.07,5.25),(4.54,5.25),(4.54,11.03),(1.2,10.73),(-.19,8.77)]])
    w.slab(outer,3.514,4.073,'d9d8d3','paving')
    w.access['high'].append([outline(outer),4.073])
    for u,axis,l in edges(outer):
        if l>4.21:continue
        rail(w,u,axis,l,4.086,1.046,True)
    for u in (1.37,3.84):
        w.pole(f.at(u,9.664),0,3.674,.239,WHITE,'frame')
    for u,v,light in [(-3.07,11.61,True),(.27,15.45,False),(3.06,16.53,False),(20.4,16.41,True),(23.48,19.33,False)]:
        pos=f.at(u,v)
        if light:
            funnel_lamp(w,pos,.186)
        else:
            bed(w,pos,f.a,1.913,1.807,.186,.298,'769433')
            w.streetProps.append(('tree',pos,.678,6.553 if u<15 else 8.123))
    # Narrow bank in front of the roofed walkway, shallow steps in the middle.
    for u in (-2.26,.77,3.91):
        q=f.at(u,14.539 if u<1 else 18.553)
        w.box(q,.25,2.012,2.953,.45,'96988e',f.a,'stone')
        w.box(q,.494,2.015,2.969,.061,'c3c3ba',f.a,'stone')
        for i in range(33):
            q1=shift(q,f.a,w.rng.uniform(-.86,.86),w.rng.uniform(-1.261,1.26))
            shrub(w,q1,w.rng.uniform(.32,.62),.462,'799932','tuft',.518,1)
    for s in (0,1):
        p=(331+6.1*s,-123+4.87*s)
        bed(w,p,-2.32,5.31,1.01,.161,.494,'709744')
        bench(w,shift(p,-2.32,0,1.01),-2.32,.16,False)

def quay(w,p,t):
    """Glass-fronted units below the terrace by the performance theatre."""
    from .landmarks import drum
    # The directory points and raised terrace in the CC photograph constrain
    # the frontage. The depth and rear wall of the shop are inferred.
    q=(234.5,-143.9)
    w.slab(p,.056,t-.13,'40515a','stone')
    for start,a,length in edges(p):
        f=Elevation(w,start,a,length)
        f.glass(length*.5,1.572,.152,length-.017,2.941,max(1,round(length/1.31)),'33545e',.068,True)
        f.band(3.43,.231,.94,.47,'665b53','timber')
        f.box(.033,1.79,.26,.079,3.42,.137,'524e4b','metal')
        if length>4:f.door(length/2,.17,.26,min(3.6,length*.75))
    # Bright horizontal bands above the storefront facing the lake. These
    # record the historic photo, not an assertion of opening hours.
    f=Elevation(w,(230.48,-136.245),-2.158,8.32)
    f.band(3.31,.324,.842,.87,'ede3cd','lamp')
    for z,c in [(3.562,'e28530'),(3.459,'ba4131'),(3.064,'287455')]:
        f.band(z,.772,.083,.062,c,'surface')
    f.box(f.l*.5,3.301,.819,3.41,.711,.16,'f3eee0','frame')
    f.sign('7-ELEVEN',3.314,.92,3.11,.539,'196044')
    for j in range(4):
        pt=f.at(1.01+1.94*j,1.03)
        w.pole(pt,.19,3.825,.088,'665c56','metal')
        w.box(pt,2.9,.41,.41,.075,'fbcb8c',f.a,'lamp')
    apron=Point(q).buffer(10.73,quad_segs=24)
    w.slab(apron.buffer(-.137),-.76,.225,'635d59','slate')
    w.slab(apron,.192,.274,'c6c3b7','paving')
    for j in range(4):
        v=shift(q,1.68+.265*j,10.13)
        w.pole(v,.239,3.909,.148,CHALK,'frame')
    roof=Point(q).buffer(10.26,quad_segs=20)
    w.slab(roof,t-.26,t,'e7e4d9','stone')
    w.slab(roof.buffer(-.33),t,t+.054,'b58364','timber')
    w.access.setdefault('high',[]).append([outline(roof),t+.05])
    for u,a,l in edges(roof):
        if u[0]>242.12 and -150<u[1]<-139:continue
        rail(w,u,a,l,t+.013,1.064,True)
    for angle in (1.46,2.49,3.346,4.36):
        bench(w,shift(q,angle,8.65),angle-math.pi/2,t+.05)
        bed(w,shift(q,angle,9.59),angle-math.pi/2,3.64,.79,t+.025,.39,'78974b')
    for r in (4.16,5.14):
        w.rim(Point(q).buffer(r),t+.054,t+.068,.128,'8f674e','timber')
    drum(w,q,3.16,t+.05,t+.53,'b6afa1')
    drum(w,q,3.21,t+.53,t+.67,'ab7352','timber')
    drum(w,q,2.68,t+.67,t+.77,'67873e','turf')
    # Leave the terrace stair outside the shop walls and provide a landing
    # connecting the top tread with the elevated pedestrian gallery.
    stairs(w,(244.73,-156.17),(244.51,-145.14),.14,t+.035,3.62,True)
    top=Polygon([(240.74,-145.41),(246.37,-145.41),(248.16,-144.39),(248.78,-139.19),(243.16,-139.51)])
    w.slab(top,t-.279,t+.044,'d5d0c8','paving')
    w.access.setdefault('high',[]).append([outline(top),t+.044])
    w.exclusion.extend((apron,top))
    # Curved seating and low guardrails follow the lake frontage.
    for j in range(5):
        arc=Point(q).buffer(10.89+j*.747,quad_segs=27)
        ring=arc.difference(arc.buffer(-.766)).intersection(Polygon([
            (222.19,-142.36),(228.61,-148.32),(231.36,-140.67),
            (237.12,-135.7),(236.46,-128.42),(219,-132.15)])).difference(w.lakes)
        w.slab(ring,-.578,.98-j*.167,'c4c0b8' if j%2 else 'dedacb','paving')
        for part in getattr(ring,'geoms',[ring]):
            if part.geom_type=='Polygon' and part.area>.01:
                w.access.setdefault('decks',[]).append([outline(part),.98-j*.167])
