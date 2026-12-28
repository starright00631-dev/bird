"""Recreation lawns, hard court surroundings and the end of the lake.

The two play surfaces have separate mapped outlines. Equipment, the
clubhouse footprint, stairs, plants and smaller paths are visual estimates.
"""
from math import cos,sin,pi,atan2,dist
from random import Random
import shapely
from shapely.geometry import Point,Polygon,LineString
from .model import shift,rectangle,TAU,edges,parts,path_points
from .land import rail,outline
from .facade import Elevation,WHITE
from .catalogue import way
from .trees import shrub,tree



def clubhouse(w,p,t):
    q,a,l,d=rectangle(p)
    def pt(x,y):return shift(q,a,x,y)
    w.slab(p,.071,3.548,'e1e1d7','stone')
    w.slab(p.buffer(.994,join_style=2),.07,.287,'b2b1a9','paving')
    # A low grey gable above white piers with a darker recessed terrace.
    for sign in (-1,1):
        x=sign*l*.5
        w.face([(*pt(x,sign*d/2),3.508),(*pt(x,0),t),(*pt(x,-sign*d/2),3.508)],'dfded7','stone')
        w.bar((*pt(0,0),t),(*pt(0,sign*(d/2+.81)),3.411),l+1.341,.201,'515967','roof')
        for j in range(76):
            u=(j-37.5)*(l+1.23)/76
            w.bar((*pt(u,0),t+.11),(*pt(u,sign*(d/2+.77)),3.536),.045,.043,'6b7179','metal',1)
        w.box(pt(0,sign*(d/2+.78)),3.379,l+1.42,.171,.174,'d8dbd3',a,'frame')
        f=Elevation(w,pt(sign*l*.5,sign*d*.5),a+pi/2+pi*(sign==1),d)
        f.glass(.5*d,1.839,.147,d*.51,1.817,5,'456169',.077,True)
        f.box(d*.76,2.317,.21,1.066,1.168,.284,'bac1bd','hvac')
        f.box(d*.76,2.353,.372,.901,.851,.058,'34434a','screen')
    w.box(q,t+.123,l+1.49,.227,.169,'72787c',a,'metal')
    for s in (-1,1):
        f=Elevation(w,pt(l*s/2,d*s/2),a+(pi if s==1 else 0),l)
        n=7
        step=l/n
        for j in range(n):
            u=(j+.5)*step
            if j==3:
                f.box(u,1.892,.163,step,3.29,.328,'ba895d','timber')
                f.sign('乡村网球俱乐部',1.976,.359,step*.873,.441,'24528a',u)
                f.sign('TENNIS COUNTRY CLUB',2.456,.359,step*.793,.196,'338166',u)
            elif j in (1,4) and s==1:
                f.door(u,.271,.156,step*.701)
            else:
                f.glass(u,1.744,.162,step*.77,2.717,3,'34535b',.103,True)
            f.box(u-step*.471,1.919,.452,.326,3.475,1.096,WHITE,'frame')
            if s==1 and j not in (1,4):
                f.box(u,3.038,.41,step*.58,.128,.382,'e6e2cd','frame')
        if s==1:
            for j in (1,3,5):
                r=f.at(step*(j+.36),3.448)
                w.pole(r,.084,2.451,.033,'65463c','metal')
                w.pole(r,.111,.243,.334,'757778','stone')
                for i in range(8):
                    left=(*shift(r,i*TAU/8,.362),.736)
                    right=(*shift(r,(i+1)*TAU/8,.362),.736)
                    w.face([left,right,(*r,2.538)],'9d2831' if i%2==0 else 'b6393b','fabric')


def play_tower(w,q,a,h,lid,col):
    def pt(x,y=0):return shift(q,a,x,y)
    for s in (-1,1):
        for u in (-1,1):
            v=pt(s*.962,u*.962)
            w.pole(v,.156,h+(2.63 if lid else 1.039),.064,'e8d8ae','metal')
            if not lid:w.pole(v,h+1.043,h+1.133,.102,'d9a236','metal')
        for i in range(9):
            r=pt((i-4)*.204,s*.938)
            w.pole(r,h,h+.943,.024,'eee6d2','metal',1)
        w.box(pt(0,s*.938),h+.953,1.936,.085,.092,'e2d39b',a,'metal')
    w.box(q,h-.101,2.034,2.034,.202,'a66232',a,'timber')
    if lid:
        for i in range(12):
            u=i*TAU/12
            v=(i+1)*TAU/12
            for j in range(4):
                r=1.573*cos(pi*.125*j)
                r1=1.573*cos(pi*.125*(j+1))
                z=h+2.301+.941*sin(pi*.125*j)
                t=h+2.301+.941*sin(pi*.125*(j+1))
                w.face([(*shift(q,u,r),z),(*shift(q,v,r),z),(*shift(q,v,r1),t),
                        (*shift(q,u,r1),t)],col if j>=2 else 'a95931','fabric')
        w.pole(q,h+3.224,h+3.767,.031,'b19e66','metal')
        w.face([(*q,h+3.736),(*q,h+3.413),(*pt(.531),h+3.624)],'278954','fabric')
    else:
        for j in range(4):
            p=pt(-.868,.685)
            u=TAU*j/4
            w.pole(p,h+.67,h+2.148,.047,'8e6a32','metal')
            w.item('bush',shift(p,u,.391),h+2.147,.983,.427,.311,'f6a222',u,'surface')
    # Curved chute, with separated side rails and a flattened landing.
    for j in range(17):
        def vertex(i,off=0):
            f=i/17
            return *pt(1.009+f*3.644,off+.841*f*f),.489+(h-.506)*(1-(3*f*f-2*f**3))
        w.bar(vertex(j),vertex(j+1),.907,.125,col,'surface')
        for sign in (-1,1):
            lo,hi=vertex(j,sign*.429),vertex(j+1,sign*.429)
            w.bar((*lo[:2],lo[2]+.118),(*hi[:2],hi[2]+.118),.124,.329,col,'surface')
    for s in (-1,1):w.pole(pt(3.975,.6+s*.292),.18,.527,.042,'856859','metal')


def playground(w):
    # Separate yellow and green fall zones match the angled outline in the tour.
    for way_id,outer,inner in [(1201611758,'e5bc20','55bc70'),(1201611762,'e47c32','f4c43b')]:
        g=way(way_id)
        w.slab(g,.08,.172,outer,'turf')
        w.slab(g.buffer(-1.602),.174,.188,inner,'turf')
        w.exclusion.append(g.buffer(1.19))
    strip=LineString([(-210.48,661.413),(-206.913,637.794)]).buffer(3.37)
    w.slab(strip.intersection(way(1201611758).buffer(-2.66)),.184,.198,'3996ae','turf')
    for i,(x,y,angle,tone) in enumerate([
        (-209.682,658.053,1.86,'ef7929'),(-207.232,653.029,.024,'53a144'),
        (-210.682,647.144,3.141,'dda021'),(-207.782,642.67,-1.141,'de6931'),
        (-211.628,678.63,2.831,'4e9432'),(-207.418,676.023,-1.132,'b64c2c')]):
        p=(x,y)
        h=1.711 if i<4 else 1.32
        play_tower(w,p,angle,h,i!=1,tone)
        if i in (0,2,4):
            for k in range(8):
                q=shift(p,angle,-2.94+(k+.5)*.238)
                w.box(q,.192+(k+.54)*(h-.192)/8,.244,1.073,.146,'6f5442',angle,'timber')
                if k%2==0:
                    for s in (-1,1):
                        w.pole(shift(q,angle,0,s*.514),.14,.98+(k+.52)*(h-.192)/8,.026,WHITE,'metal')
            for s in (-1,1):
                w.bar((*shift(p,angle,-3.062,.52*s),.978),(*shift(p,angle,-1.014,.52*s),h+.819),
                      .045,.045,WHITE,'metal')
    for q,r,h in [((-209.682,658.053),(-207.232,653.029),1.71),
                  ((-207.232,653.029),(-210.682,647.144),1.71),
                  ((-210.682,647.144),(-207.782,642.67),1.71),
                  ((-211.628,678.63),(-207.418,676.023),1.33)]:
        w.bar((*q,h-.107),(*r,h-.107),1.154,.149,'a3794e','timber')
        a=atan2(r[1]-q[1],r[0]-q[0])
        for s in (-1,1):
            rail(w,shift(q,a,.937,s*.566),a,dist(q,r)-1.874,h,.831,False,True)
    for s in (-1,1):
        for k in range(4):
            q=(-217.26+k*2.403,674.69+s*1.135)
            w.bar((*q,.2),(q[0],q[1]-s*1.135,2.862),.095,.095,'527979','metal')
    w.box((-213.62,674.69),2.86,7.868,.145,.134,'556c68',0,'metal')
    for k in range(3):
        q=(-216.07+2.42*k,674.69)
        for s in (-1,1):w.pole(shift(q,0,s*.296),.577,2.86,.016,'777d7f','metal')
        w.box(q,.523,.668,.439,.132,'e77f39',0,'surface')

def ponds(w):
    """Lake promenade, boardwalk turn and planted entry on the south path."""
    from .grounds import bench
    rng=Random(11227)
    lake=way(1191862763)
    ring=lake.buffer(4.13,quad_segs=4).difference(lake.buffer(.563,quad_segs=3))
    w.slab(ring,.082,.188,'b9b4a4','paving')
    w.exclusion.append(ring)
    route=LineString([(-324.34,602.93),(-295.61,615.89),(-277.14,624.71),(-267.05,614.35)])
    deck=route.buffer(2.384,cap_style=2,join_style=2)
    w.slab(deck,.19,.43,'926343','timber')
    for g in parts(deck):w.access.setdefault('decks',[]).append([outline(g),.431])
    for q,a in path_points(route,.317):
        w.box(q,.438,.022,4.729,.031,'724937',a,'timber',1)
    side=route.offset_curve(-2.329,join_style=2)
    for q,r in zip(side.coords,list(side.coords)[1:]):
        rail(w,q,atan2(r[1]-q[1],r[0]-q[0]),dist(q,r),.423,.91)
    for p,a in path_points(lake.exterior,11.247):
        q=shift(p,a,0,5.362)
        if lake.distance(Point(q))>4.7:bench(w,q,a,.093)
    for center,a in [((-345.887,590.411),.394),((-274.133,567.192),-.163),((-224.23,577.007),.346)]:
        for j in range(33):
            p=shift(center,a,rng.uniform(-6.15,6.18),rng.uniform(-1.81,1.19))
            if lake.contains(Point(p)):
                shrub(w,p,rng.uniform(.26,.96),.113,'718737','lily',.524,1)
    # The sign, flowers and paths are shown in opening photographs. Its
    # location near the southern entrance is approximate.
    p=(-214.938,609.184)
    a=.393
    f=Elevation(w,shift(p,a,-6.16),a,12.32)
    island=LineString([f.at(-.533),f.at(12.852)]).buffer(3.183,quad_segs=9)
    w.slab(island,.127,.247,'608441','meadow')
    for j in range(19):
        for i in range(43):
            pos=f.at(-3.03+.442*i+rng.uniform(-.126,.144),(j-9)*.323+rng.uniform(-.091,.11))
            if not island.contains(Point(pos)):continue
            h=rng.uniform(.284,.446)
            shrub(w,pos,h,.199,'557731','bush',.566,1)
            shrub(w,pos,.238,.219+h*.767,rng.choice(('b82d26','de482f','a83129','d7402d')),'flower',.438,1)
    f.sign('会同体育公园',1.329,.173,7.327,1.294,'fff9de',3.73)
    f.sign('SPORT PARK',1.027,.173,4.732,.852,'f3efde',9.925)
    f.band(.684,-.238,.154,.31,'d6d2bb','frame')
    for k in range(9):
        f.box(.712+1.354*k,.72,-.201,.074,.9,.137,'9f9d88','metal',1)


def grounds(w):
    from .stadium import lamp
    from .grounds import bench
    from .green import hedge
    w.use('Sports_gardens')
    rng=Random(9928)
    park=way(1203055396)
    clip=park.difference(w.courts.buffer(.29)).difference(w.roads.buffer(.18)).difference(w.lakes.buffer(.436)).difference(w.base)
    w.exclusion.append(park)
    w.slab(clip,.015,.052,'8c9d52','meadow')
    lines=[([(-230,588),(-210.32,624),(-183.2,629.161),(-162.612,629.721),(-128.47,624.819),(-98.772,629.596),
            (-82.193,651.334),(-68.721,670.371),(-42.428,682.408),(-14.287,685.884),
            (-4.712,690.14),(-6.52,766.071),(-13.307,785.654),(-44.123,799.35),
            (-87.767,802.664),(-98.441,796.52)],2.993),
           ([(-198.36,616.91),(-200.11,649.42),(-200.51,689.691),(-185.19,713.71),(-187.62,769.21)],4.364),
           ([(-202.639,668.473),(-227.23,668.263),(-246.937,684.724),(-261.414,668.91),(-234.63,639.82)],3.18),
           ([(-305.251,660.583),(-271.612,653.71),(-233.778,621.324),(-217.13,595.37)],2.228),
           ([(-69.62,688.91),(-46.911,687.49),(-46.914,785.181),(-28.4,794.27)],2.752),
           ([(-87.611,666.71),(-86.953,716.872),(-88.447,797.56),(-69.941,807.53)],2.389),
           ([(-183.49,747.85),(-179.239,783.329),(-166.749,803.553),(-145.881,814.278),(-119.064,813.459),(-90.434,793.048)],2.184),
           ([(-195.12,687.921),(-177.578,688.228)],5.253),
           ([(-196.372,670.562),(-181.132,670.821)],3.554)]
    paths=shapely.union_all([LineString(line).buffer(d*.5,quad_segs=3) for line,d in lines]).intersection(clip)
    w.slab(paths,.079,.127,'c4bcad','paving')
    w.rim(paths,.126,.151,.155,'d7d3c4','stone')
    plaza=Polygon([(-230.133,667.41),(-221.16,633.177),(-200.111,620.978),(-180.297,630.015),
               (-182.493,691.936),(-222.228,695.216)])
    w.slab(plaza.intersection(clip),.074,.128,'cccbbe','paving')
    for q,a in [((-189.221,641.2),1.558),((-189.6,656.031),1.587),((-190.03,676.108),1.604)]:
        zone=LineString([shift(q,a,-3.36),shift(q,a,3.36)]).buffer(2.336,quad_segs=8)
        hedge(w,zone,'749236',.497,rng)
        for delta in (-2.34,2.34):tree(w,shift(q,a,delta),4.177,.38,'slim','Sports_gardens')
    for j in range(4):
        line=LineString([shift((-197.413-j*2.94,702.349+j*6.531),.63+i*.036,11.21)
                    for i in range(38)])
        hedge(w,line.buffer(.731,quad_segs=5),'552f3b' if j%2 else '789330',.582,rng)
    playground(w)
    for i in range(4):
        lamp(w,(-224.144+i*1.993,661.034-i*9.475),pi/2,6.011)
    for q,a in [((-216.24,618.252),.688),((-226.327,670.325),-.76),
                ((-187.871,697.566),1.351),((-227.779,682.433),-.35),
                ((-194.911,670.311),.07),((-205.188,692.221),-.34)]:
        bench(w,q,a,.135)
    # The green strip between playing surfaces has a different planting
    # density from the surrounding woodland.
    for center,a,n,step,height in [
        ((-47.27,695.64),1.59,12,7.02,4.05),((-86.49,683.384),1.592,15,7.763,5.458),
        ((-80.721,685.121),.017,10,7.16,4.87),((-192.938,628.463),1.592,11,5.59,5.47)]:
        for i in range(n):
            q=shift(center,a,i*step)
            if w.base.distance(Point(q))<1.46 or w.courts.distance(Point(q))<.414:continue
            tree(w,q,height*rng.uniform(.852,1.183),.131,'slim','Sports_gardens')
    avoid=shapely.union_all([w.base.buffer(4),w.courts.buffer(6.557),paths.buffer(2.347),w.paving.buffer(1.116),
             w.lakes.buffer(4.147),w.roads.buffer(3.417),plaza,way(1135807824),Point((-215,609)).buffer(9.25)])
    suitable=park.buffer(-2.141).difference(avoid)
    shapely.prepare(suitable)
    accepted=[]
    for i in range(480):
        q=rng.uniform(-398.243,22.432),rng.uniform(545.78,825.3)
        if not shapely.contains_xy(suitable,*q) or any(dist(q,other)<5.134 for other in accepted):continue
        accepted.append(q)
        tree(w,q,rng.uniform(3.726,7.91),.123,rng.choice(('slim','broad','slim','blossom')),'Sports_gardens')
    ponds(w)
