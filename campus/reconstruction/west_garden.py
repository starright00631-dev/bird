"""The planted upper walk connecting V25, V26 and T29.

The house clock is on the lower teaching green in front of the podium.
Two different viewpoints constrain the same arrangement of the two
housing wings, the dark stair tower and the gap above the garden.
"""
from math import atan2,cos,pi,sin
from random import Random
import shapely
from shapely.geometry import Point,LineString,Polygon
from .facade import WHITE,Elevation
from .landmarks import stairs
from .land import outline,rail
from .model import edges,parts,shift
from .trees import shrub
from .catalogue import WAYS

GREY='595959'
STRIPE='cfb184'
CREAM='e4cc9f'
DARK='414449'
BASE=7.308
CLOCK=(5.26,38.67)


def stairwell(f,b,t,x,width=4.03,reverse=False):
    w=f.w
    h=(t-b)/4
    left,right=x-width/2,x+width/2
    f.box(x,(b+t)*.5,1.802,width+.42,t-b,3.592,'454446','slate')
    # Leave the main stair shaft open between the columns.
    for side in (-1,1):
        f.box(x+side*width*.5,(t+b)/2,3.879,.439,t-b+.18,1.637,GREY,'slate')
        f.box(x+side*width*.5,(t+b)/2,4.747,.126,t-b+.06,.19,'76736e','metal')
    run=width-.394
    def tread(u,d):
        return f.at((right-u-.197 if reverse else left+u+.197),d)
    for k in range(3):
        z=b+k*h
        # Two flights are visible through the cut-out. These turn inside
        # the building and are not a traversable entrance in the model.
        for side in (-1,1):
            for i in range(11):
                u=run*(i+.5)/11
                v=u if side==1 else run-u
                height=z+((i+1)/11+(side==1))*h*.5
                pos=tread(v,3.738+side*.541)
                w.box(pos,height-.071,run/11+.009,1.005,.149,'bcb7af',f.a,'stone')
                if i%2==1:
                    w.pole(tread(v,3.738+side*1.031),height,height+.934,.022,'919693','metal',1)
            x0,x1=(0,run) if side==1 else (run,0)
            start=z+(side==1)*h*.5
            w.bar((*tread(x0,3.738+side*.54),start-.151),(*tread(x1,3.738+side*.54),start+h*.5-.151),1.126,.226,'b8b4aa','stone')
            w.bar((*tread(x0,3.738+side*1.044),start+.989),(*tread(x1,3.738+side*1.044),start+.989),.059,.071,'646c73','metal')
            if side==1:
                w.bar((*tread(x0,4.764),start+.407),(*tread(x1,4.764),start+h*.5+.407),.197,1.171,STRIPE,'brick')
        for v,z1 in ((0,z+h*.5),(run,z+h)):
            pos=tread(v,3.741)
            w.box(pos,z1-.105,.751,2.224,.231,'ddd7c9',f.a,'frame')
        f.box(x,z-.006,4.626,width,.314,.385,GREY,'slate')
    f.box(x,t-.254,3.71,width+.44,.634,2.337,GREY,'slate')


def corridor(f,b,t):
    h=(t-b)/4
    l=f.l
    along=l>30
    count=round(l/5.57)
    step=l/count
    depth=3.076
    stair=l-5.85 if along else 4.511
    f.band((b+t)*.5,.018,t-b,.162,'dbcbb3','stone')
    for k in range(4):
        z=b+h*k
        f.band(z-.106,depth*.5,.307,depth+.18,'c7c3b4','stone')
        f.band(z+.111,depth,.786,.251,GREY,'slate')
        f.band(z+.837,depth,.705,.252,CREAM,'brick')
        f.band(z+1.22,depth,.081,.261,'999285','metal')
        f.band(z+h-.421,depth*.5,.106,depth+.05,'a9a498','metal')
        for j in range(15):f.band(z+h-.497,.151+j*.19,.146,.062,'e6e3d9','metal',1)
        if along:
            q=stair+2.39
            f.box((q+l)*.5,z-.09,3.762,l-q,.463,2.201,GREY,'slate')
            rail(f.w,f.at(l-.131,4.704),f.a+pi*.5,4.37,z+.147,1.074,True)
            f.box(l-.054,z-.033,2.414,.129,.855,4.773,GREY,'slate')
        for j in range(count):
            x=(j+.5)*step
            # A high row of four small lights and an inset green door.
            f.glass(x-.47,z+2.419,.183,step*.477,.598,4,'394850',.048)
            f.box(x+step*.369,z+1.221,.129,1.061,2.441,.261,'89847b','frame')
            f.box(x+step*.369,z+1.187,.277,.962,2.347,.079,'438366','metal')
            f.box(x+step*.424,z+1.038,.339,.027,.261,.052,'c9c5b8','metal',1)
            f.box(x+step*.228,z+2.004,.239,.34,.183,.128,'7a4938','metal',1)
        for i in range(4 if along else 2):
            x=2.032+i*(l-4.167)/(3 if along else 1)
            if abs(x-stair)<3:continue
            f.w.pole(f.at(x,1.39),z,z+h,.198,'dedbd3','frame')
        if k:f.band(z-.478,1.788,.066,.082,'ffdfb3','lamp',2)
        if k==0 and along:
            f.box(2.451,z+1.61,.397,4.446,3.212,.726,'333537','slate')
            f.glass(2.451,z+1.5,.819,3.671,2.844,3,'355365',.084,True)
    f.band(t-.192,1.443,.452,3.711,GREY,'slate')
    f.band(t-.271,3.076,.711,.72,GREY,'slate')
    stairwell(f,b,t,stair,4.024,not along)


def fins(f,b,t,number=False):
    """Pale perforated vertical fins grouped on the dark tiled end wall."""
    f.band((b+t)/2,.223,t-b+.497,.538,GREY,'slate')
    x=f.l*.601
    width=min(9.5,f.l*.51)
    for j in range(4):
        z=b+(t-b)*(j+.474)/4
        f.glass(x,z,.572,width,2.181,8,'263e4b',.081)
        for i in range(8):
            u=x+width*((i+.5)/8-.5)
            f.box(u,z,.822,.197,2.407,.63,'888888','metal')
            f.box(u,z,1.04,.146,2.391,.46,'bebfb9','screen')
            for s in (-1,1):
                f.box(u+.094*s,z,1.19,.029,2.404,.158,'ccccc4','metal',1)
    if number:
        f.sign('T29',b+2.608,.601,2.06,.824,'ecedea',1.52)
    f.band(t+.27,.227,.126,.763,'b2b2ab','metal')


def facade(f,b,t):
    if f.l<1:return
    if (-1.6<f.a<-1.47 and f.l>34) or (abs(f.a)<.15 and f.l>19):
        corridor(f,b,t)
    elif abs(f.a)<.071 and f.l<14:
        f.band((b+t)*.5,.143,t-b,.382,'e4ded5','stone')
        for k in range(4):
            z=b+(t-b)*k/4
            f.glass(f.l*.5,z+1.758,.332,f.l*.78,2.728,7,'466477',.066,True)
            f.band(z-.045,1.364,.421,3.353,'e7dfd0','stone')
            f.band(z+.016,2.984,.813,.237,GREY,'slate')
            rail(f.w,f.at(0,2.966),f.a,f.l,z+.438,.864,True)
            f.box(f.l-.412,z+1.77,1.119,.716,3.651,2.41,STRIPE,'brick')
        f.band(t-.149,1.551,.59,3.767,GREY,'slate')
    elif .75<f.a<1.1 or -.85<f.a<-.6:
        fins(f,b,t,True)
    elif -2.45<f.a<-2.1 or f.l<13:
        fins(f,b,t)
    else:
        n=max(3,round(f.l/3.873))
        step=f.l/n
        f.band((b+t)*.5,.061,t-b,.144,'9c8d80','stone')
        for k in range(4):
            z=b+(k+.5)*(t-b)/4
            for j in range(n):
                x=(j+.5)*step
                f.glass(x,z,.237,step-.276,2.34,3,'456e7b',.062,True)
                f.box(x-step*.5,z,.471,.312,3.71,.933,GREY,'slate')
            f.band(z+1.464,.5,.598,1.108,STRIPE,'brick')
            f.band(z-1.459,.311,.63,.672,GREY,'slate')
            f.band(z+1.815,.53,.1,1.33,'d2cabe','metal')


def planted_roof(w):
    """Terrace with grass, curved paving, concrete seats and planted courts."""
    from .grounds import bench
    from scipy.interpolate import CubicSpline
    rng=Random(2631)
    w.use('Podium_garden')
    podium=w.sites['T29_SSAC_PODIUM'][2]
    cut=w.portals['T29_SSAC_PODIUM'][0]
    blocks=shapely.union_all([w.sites[k][2] for k in ('V25','V26','T29')])
    remaining=podium.buffer(-.412).difference(blocks.buffer(2.43)).difference(cut.buffer(.89))
    court=remaining.intersection(Polygon([(-103,28),(-73,-2),(-36,16),(-18,13),(-14,64),(-37,108),(-92,92)]))
    route=shapely.union_all([LineString(WAYS[k]['xy']).buffer(1.918,join_style=1,cap_style=3)
                  for k in (1091010375,1091010377,1191589268,1191589269)])
    ground=BASE+.053
    w.slab(route.intersection(remaining),BASE,ground,'aa7355','paving')
    for path in [
        [(-98.2,57.04),(-72.3,59.6),(-64.5,51.601),(-59,51.8),(-56.826,45.44),(-51.1,37.53)],
        [(-72.315,60.3),(-68.247,69.228),(-60.3,69.288),(-47.8,63.41),(-40.57,60.633)],
        [(-68.51,68.381),(-78.05,75.91),(-71.16,83.186),(-59.24,78.28),(-40.664,78.14)],
        [(-75.46,52.33),(-70.436,42.16),(-57.772,36.66),(-55.46,34.412),(-48.14,32.116)],
        [(-81.02,51.346),(-82.871,61.11),(-91.297,69.871),(-97.281,66.163)]]:
        s=CubicSpline(range(len(path)),path,bc_type='natural')
        shape=LineString([s(i*(len(path)-1)/48) for i in range(49)]).buffer(1.24)
        route=route.union(shape)
        w.slab(shape.simplify(.061).intersection(remaining),BASE,ground-.016,'b78166','paving')
    for p,r in [((-68.67,58.448),6.818),((-57.972,50.41),4.568),((-86.342,71.681),5.173)]:
        g=Point(p).buffer(r,quad_segs=17).intersection(remaining)
        route=route.union(g)
        w.slab(g,BASE,ground+.055,'beb6a6','paving')
        w.rim(g,ground+.05,ground+.079,.254,'e4e1d6','stone')
    grass=court.difference(route.buffer(.09)).simplify(.056)
    w.slab(grass,BASE+.001,ground-.002,'92a449','meadow')
    w.rim(grass,ground-.01,ground+.022,.172,'cfccc1','stone')
    # The saplings stand in roof planters above an occupied building.
    # They have their own shallow raised beds, separate from the terrain trees.
    for x,y in [(-79,58.21),(-81.825,68.67),(-82.127,75.699),(-57.2,65.178),
                (-66.4,78.91),(-53.118,71.379),(-42.905,80.187),(-46.66,64.305),
                (-71.085,50.11),(-61.29,42.257),(-60.955,58.16),(-47.911,44.83),
                (-44.636,40.712),(-29.033,42.186),(-35.183,32.415),(-30.684,62.46)]:
        point=Point(x,y)
        if not grass.contains(point):continue
        h=rng.uniform(2.09,3.312)
        q=(x,y)
        w.pole(q,ground,ground+h*.666,.072,'68543f','bark')
        for j in range(6):
            angle=j*2.399
            r=shift(q,angle,h*rng.uniform(.22,.412))
            mid=shift(q,angle,.284)
            w.bar((*q,ground+h*.312),(*mid,ground+h*.658),.052,.062,'69513b','bark')
            w.bar((*mid,ground+h*.658),(*r,ground+h*.841),.042,.046,'806b52','bark')
            w.item('blossoms',r,ground+h*.91,h*.53,h*.53,h*.487,rng.choice(('719144','628141','70924d')),angle,'leaves')
            for m in range(3):
                branch=shift(r,angle+m*2.08,.347)
                w.bar((*r,ground+h*.84),(*branch,ground+h*.927),.028,.03,'756453','bark',1)
    # Bare twisting frangipani and low shrubs on the smaller T29 lawn.
    for q in ((-51.325,70.692),(-49,71.54),(-44,68.72),(-45.77,68.92),
              (-53.55,73.25),(-38.3,72.14),(-40.293,73.465),(-45.134,82.1)):
        if not grass.contains(Point(q)):continue
        height=rng.uniform(1.29,2.09)
        w.pole(q,ground,ground+.51,.062,'625547','bark')
        for k in range(4):
            a=k*2.399+rng.uniform(-.34,.31)
            r=shift(q,a,rng.uniform(.433,.716))
            stem=(*r,ground+height*rng.uniform(.58,.91))
            w.bar((*q,ground+.407),stem,.067,.069,'756557','bark')
            for j in range(4):
                angle=j*1.82+a
                v=shift(r,angle,rng.uniform(.248,.42))
                tip=(*v,stem[2]+rng.uniform(.159,.446))
                w.bar(stem,tip,.031,.035,'625547','bark')
                for s in (-1,1):
                    off=shift(v,angle+s*.826,.156)
                    w.bar(tip,(*off,tip[2]+.24),.017,.018,'7a6b58','bark',1)
        if q[0]>-46:shrub(w,q,.55,ground,'887d3c','bush',.97,1)
    for q in ((-56,75.171),(-50.541,67.597),(-45.719,71.436),(-38.543,76.312)):
        if not grass.contains(Point(q)):continue
        w.box(q,ground+.215,1.257,1.197,.434,'b6b5ac',.021,'frame')
        w.box(q,ground+.452,1.38,1.344,.105,'d5d4cd',.021,'stone')
        w.box(q,ground+.517,.681,.67,.038,'747e80',.021,'screen')
        shrub(w,shift(q,1.48,-1.07),.686,ground,'657537','bush',1.26,1)
    for j in range(45):
        x,y=rng.uniform(-91,-27),rng.uniform(32,84)
        if not grass.contains(Point(x,y).buffer(.922)):continue
        for i in range(rng.randint(2,5)):
            shrub(w,shift((x,y),2.399*i,rng.uniform(.3,.836)),rng.uniform(.63,1.14),ground,
                  rng.choice(('617121','73853b','84982f','596c39','753344')),'bush',1.27,1)
    for p,a in (((-60.02,57.465),1.134),((-50.41,51.763),-.352),((-84.08,65.19),.22),
                ((-48.14,79.794),.011),((-30.13,51.78),.21),((-24.19,54.11),.123)):
        if not remaining.contains(Point(p).buffer(1.482)):continue
        bench(w,p,a,BASE+.063,False)
        w.box(p,ground+.178,2.014,.647,.334,'cccac1',a,'stone')
    # Keep the balustrade open at both stair heads and the bridge.
    rim=podium.boundary.difference(blocks.buffer(.14)).difference(cut.buffer(.864))
    rim=rim.difference(LineString(WAYS[1091010375]['xy']).buffer(2.58))
    for g in shapely.get_parts(rim):
        for p,q in zip(g.coords,list(g.coords)[1:]):
            a=atan2(q[1]-p[1],q[0]-p[0])
            length=LineString([p,q]).length
            rail(w,p,a,length,BASE,1.235,True)
    # Red deck to the stairs. This lies on the same span used by the walker.
    red=LineString(WAYS[1091010375]['xy']).buffer(2.12,join_style=2,cap_style=2)
    w.slab(red,7.337,7.382,'b56147','paving')
    for i in range(14):
        q=shift((-15.573,40.265),1.607,(i-6.5)*.985)
        w.box(q,7.827,.914,.688,.993,'bcb9af',1.607,'stone')
        shrub(w,q,.731,8.293,'66873c','bush',1.224,1)
