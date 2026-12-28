"""South gate court. Dimensions estimated from the front view in the BNBU gallery."""
import math
import random

from shapely.geometry import Point, Polygon, LineString
from .model import shift, shade, TAU, sin, cos
from .facade import WHITE, METAL
from .trees import shrub, tree


def entrance(w, p):
    w.use('Gate')
    a=-.75
    rng=random.Random(1981)
    def at(x,y):
        return shift(p,a,x,y)
    def block(x,y,z,l,d,h,c,m='stone',lod=0):
        w.box(at(x,y),z,l,d,h,c,a,m,lod)
    def rect(left,right,start,end):
        return Polygon([at(x,y) for x,y in [(left,start),(right,start),(right,end),(left,end)]])

    def edge(side,y):
        return 8.838+y*(.094 if side>0 else .124)
    apron=Polygon([at(-18.9,-19.876),at(18.69,-19.876),at(23.88,95.24),at(-23.763,95.24)])
    apron=apron.difference(w.base.buffer(.52))
    w.slab(apron,.088,.11,'a29c91','paving')
    w.exclusion.append(apron)
    w.exclusion.append(Point(at(0,-15)).buffer(11.32))
    block(.08,-10.774,.128,18.004,13.851,.035,'a8a79f','paving')
    for side in [-1,1]:
        def strip(u,v,b,t,c,kind,y0=-4.3,y1=90.31):
            g=Polygon([at(side*(edge(side,y)+d),y) for d,y in ((u,y0),(v,y0),(v,y1),(u,y1))])
            w.slab(g.difference(w.base.buffer(.251)),b,t,c,kind)
        strip(0,3.78,.088,.214,'dbd4c7','paving')
        strip(-.075,.082,.116,.237,'d7d6d3','stone')
        strip(-.239,-.075,.111,.137,'575961','screen')
        strip(-5.938,-.251,.111,.127,'877e74','paving',.37)
        for i in range(8):
            y=6.345+i*10.496
            x=side*(edge(side,y)+5.092)
            pt=at(x,y)
            if w.base.distance(Point(pt))<3.1:continue
            if side<0 and (50<y<62 or y>72):continue
            h=rng.uniform(6.31,8.32) if side<0 else rng.uniform(8.316,10.431)
            tree(w,pt,h,.195,'broad')
            w.use('Gate')
            # Whitewashed base and green tripod supports under the canopy.
            for t in [0,2.094,4.188]:
                end=(*shift(pt,t,.978),.17)
                w.bar(end,(*pt,2.676),.074,.074,'1d7453','metal',2)
            w.pole(pt,.29,1.23,.158,'e2e2dc','stone',2)
        # Low curb planting behind the double-arm street lamps.
        for y in [7.314,19.121,31.233,43.406,56.28,69.37]:
            if side<0 and y>=50:continue
            x=side*(edge(side,y)+5.16)
            block(x,y,.334,2.788,11.81,.421,'85a23f','turf')
            for i in range(54):
                pt=at(x+rng.uniform(-.79,.79),y+rng.uniform(-5.91,5.91))
                shrub(w,pt,rng.uniform(.545,.84),.299,rng.choice(('75962e','aacc37','829c36','77a14d')),width=1.45,lod=0)
        for idx,y in enumerate([4.57,17.54,30.517,43.49,56.46,69.43,82.39]):
            if y>74 and side<0:continue
            x=side*(edge(side,y)+.399)
            w.pole(at(x,y),.18,5.77,.048,'edeee9','metal')
            w.pole(at(x,y),.18,.63,.075,'e1e1df','metal')
            for s in (-1,1):
                for i in range(9):
                    def end(k):
                        t=k/9
                        return (*at(x+s*(1.28*t**1.37),y),4.74+1.02*(1-(1-t)**1.58))
                    w.bar(end(i),end(i+1),.052,.061,'edeae3','metal',2)
                block(x+s*1.06,y,5.711,.46,.186,.056,'fffadb','lamp')
                if idx:
                    pale=(side>0 and idx>2) or idx==4
                    color='dbddda' if pale else '1064ac'
                    ink='205d8e' if pale else 'eef9ff'
                    block(x+s*.427,y,3.72,.73,.043,1.36,color,'surface')
                    block(x+s*.427,y-.03,3.19,.73,.022,.318,'397598' if pale else '1767b7','surface')
                    for z in (2.99,4.44):
                        block(x+s*.41,y,z,.837,.04,.045,'eaece8','metal')
                    w.sign(at(x+s*.427,y-.042),3.884,a,'BNBU',.581,.176,ink)
                    block(x+s*.427,y-.034,3.717,.451,.025,.02,ink,'surface',1)
                    block(x+s*.427,y-.034,3.629,.319,.025,.02,ink,'surface',1)
            for dx in [-.49,.45]:
                block(x+dx,y,.584,.71,.76,.71,'e9e9dd')
                for k in range(4):
                    block(x+dx,y,.352+k*.153,.735,.772,.018,'c8c9be')
                for i in range(12):
                    shrub(w,at(x+dx+rng.uniform(-.24,.24),y+rng.uniform(-.27,.27)),
                          rng.uniform(.17,.46),.887,rng.choice(('639540','47732a','648536','7da046','eb564e')))
        # The university road sign on the pedestrian island.
        x=side*9.624
        for s in (-.169,.169):
            w.pole(at(x+s,2.76),.19,1.94,.032,'eeeeeb','metal')
        block(x,2.76,1.89,.904,.081,.428,'2059a9','frame')
        w.sign(at(x,2.713),1.949,a,'大学道',.729,.217,WHITE)
        w.sign(at(x,2.71),1.78,a,'University Avenue',.739,.101,WHITE)
    # The front is a tapering slab with shallow overlapping ashlar slips.
    front=-.761
    for j in range(11):
        z=.198+(j+.5)*.177
        ox=4.48-j*.011
        block(0,0,z,ox*2,1.12,.176,'eeebe4')
        cur=-ox
        while cur<ox-.001:
            l=min(ox-cur,rng.uniform(1.5,2.61))
            relief=0 if j in (3,4,5,6,7) else (.087 if rng.random()<.445 else .011)
            block(cur+l/2,front+.133+j*.011-relief,z,l-.006,.251,.176,
                  shade('eeeae2',rng.uniform(.965,1.029)))
            cur+=l
    w.sign(at(0,front-.077),1.395,a,'北师香港浸会大学',4.85,.736,'0952b0')
    w.sign(at(0,front-.074),.879,a,'BEIJING NORMAL-HONG KONG BAPTIST UNIVERSITY',5.88,.268,'124f9d')
    # Curved curb, drainage and a shallow reflecting basin between flower beds.
    rim=rect(-4.13,4.13,-4.37,.62).buffer(.385,quad_segs=9)
    w.slab(rim,.108,.213,'d6d3c9','stone')
    w.slab(rim.buffer(-.1),.207,.235,'919aa1','stone')
    basin=rect(-3.43,3.43,-1.68,-.75)
    w.slab(basin,.225,.412,'414849','stone')
    w.slab(basin.buffer(-.089),.411,.441,'4f6771','glass')
    for x in (-4.065,4.065):
        block(x,-1.79,.282,1.16,2.16,.101,'594332')
    block(0,-2.52,.292,8.37,1.59,.122,'594332')
    for i in range(259):
        x=(i%31)*.269-4.061
        y=rng.uniform(-3.31,-1.844) if abs(x)<3.53 else rng.uniform(-3.34,-.93)
        pt=at(x,y)
        h=rng.uniform(.245,.395)
        shrub(w,pt,h,.29,rng.choice(('578535','71912a','8cae38','517323')),width=.52,lod=0)
        blossoms=rng.choice(('cf5a90','eba2c8','6d7cc9','fff3e5','efb536','fa8eac','c24a71'))
        for j in range(6):
            q=shift(pt,rng.uniform(0,TAU),rng.uniform(.021,.18))
            w.item('blossoms',q,h+.26+rng.uniform(-.041,.068),.176,.17,.153,blossoms,rng.uniform(0,TAU),'leaves',2)
    # Glazed lodge with green roof and low palms, just visible above the letters.
    block(0,5.91,1.534,5.52,5.31,2.72,'548192','glass')
    block(0,5.91,2.852,7.21,6.51,.234,WHITE)
    block(0,5.91,3.041,6.94,6.31,.163,'a4ae49','turf')
    for k in range(-3,4):
        block(k*.846,3.214,1.63,.065,.11,2.34,'619298','frame')
    from .boulevard import median
    median(w,p,a)
    for s in (-1,1):
        block(s*2.81,5.91,1.47,.19,5.36,2.77,WHITE)
        for k in range(3):
            pt=at((3.2+.46*k)*s,1.37+1.32*k)
            for i in range(4):
                d=i*2.4
                q=shift(pt,d,.376)
                z=rng.uniform(1.98,2.61)
                w.bar((*pt,.11),(*q,z),.075,.079,'847441','bark')
                for form,lod in (('palm',0),('pinne',2)):
                    w.item(form,q,z,2.21,2.32,2.231,rng.choice(('aabe48','88a72a','6d8d2b','8dad3a')),d,'palm',lod)
        # Vehicle barriers are behind the lodge in the comparison view.
        for y in (10.78,26.21):
            block(5.31*s,y,.773,.53,.51,1.29,'dbdace')
            block(6.37*s,y,1.196,2.25,.073,.106,WHITE)
            for k in range(4):
                block((5.59+.49*k)*s,y,1.194,.25,.083,.119,'cb4942')

    # Street-side view of the entrance. The crossing and yellow rails are
    # visible from Jin Tong Road. Retractable gates leave openings at the
    # two pedestrian lanes. Their positions vary during the day.
    w.exclusion.append(rect(-26,29,-25,2.3))
    yellow='e9b742'
    steel='c4c3b9'
    block(13.79,-13.93,.162,18.21,11.47,.081,'737473','asphalt')
    block(15.331,-5.81,.184,13.39,5.16,.132,'9f8c80','paving')
    for x in (5.84,6.047,13.685):
        block(x,-13.95,.211,.107,11.44,.018,'eee0a2','mark')
    for k in range(9):
        block(15.97,-9.11-k*.682,.217,4.52,.39,.027,'ebe9df','mark')
    for x in (15.91,):
        for j in range(-3,4):
            q=at(x+j*1.37,-6.96)
            w.pole(q,.116,.662,.161,'a3a29c','stone')
            for h in (.301,.53):w.pole(q,h,h+.046,.171,'d6d6cb','metal',1)
    # Rounded pedestrian barriers are modeled with two short return bends.
    for x in (5.69,8.23,20.09,22.58):
        for s in (-1,1):
            q=at(x+1.073*s,-15.17)
            w.pole(q,.26,1.12,.031,yellow,'metal')
            block(x+1.073*s,-15.17,.273,.12,.687,.093,yellow,'metal')
            w.bar((*q,1.114),(*at(x+.966*s,-15.17),1.224),.061,.061,yellow,'metal')
        for h in (.344,1.224):block(x,-15.17,h,2.04,.061,.061,yellow,'metal')
        for k in range(-6,7):
            w.pole(at(x+.154*k,-15.17),.34,1.217,.017,yellow,'metal',1)
    for x in (13.68,17.71):
        block(x,-15.46,.246,.372,.372,.066,'364b55','metal')
        for k in range(8):
            w.pole(at(x,-15.46),.27+.099*k,.377+.099*k,.163-.0177*k,
                   ('1a5599','e6ede4','1d559f','e9eeee','255198','d74634','d74b33','d94627')[k],'surface')
    for left,n in [(8.45,5),(12.14,11),(20.08,7),(-15.78,14),(-9.71,5)]:
        gap=.221 if n==5 else .441
        for j in range(n+1):
            x=left+j*gap
            w.pole(at(x,-2.071),.153,2.04,.027,'bebeb3','metal')
            if j%2==0:w.pole(at(x,-2.071),.144,.296,.087,'393939','metal')
            if j==n:continue
            for s in (-1,1):
                w.bar((*at(x,-2.081+s*.029),1.13+s*.81),(*at(x+gap,-2.081+s*.029),1.13-s*.81),
                      .034,.043,steel,'metal')
        for z in (.27,2.04):
            block(left+n*gap/2,-2.071,z,n*gap,.094,.068,'888f90','metal')
        block(left,-2.078,1.16,.47,.573,2.02,'858b8c','metal')
        block(left,-2.381,1.57,.408,.072,.638,'2b4159','screen')
    for x in (11.516,19.16):
        w.pole(at(x,-2.19),.14,3.87,.034,'8b9193','metal')
        block(x,-2.19,3.38,.982,.053,.371,'175a97','metal')
        w.sign(at(x,-2.227),3.38,a,'南二门',.747,.26,'eef4f7')
    # Green pedestrian signs, tall diagonal streetlight and shrub strip
    # beyond the university hall's front corner.
    x=22.172
    w.pole(at(x,-4.62),.169,8.41,.074,'9da2a2','metal')
    w.bar((*at(x,-4.62),8.39),(*at(x,-5.71),8.84),.092,.108,'aeb0ac','metal')
    block(x,-5.79,8.85,.563,1.14,.122,'5e666c','metal')
    block(x,-5.79,8.767,.446,1.03,.064,'fcf6da','lamp')
    for y in (-5.13,-7.68):
        block(24.72,y,.318,6.34,2.51,.24,'adab9e')
        for k in range(85):
            q=at(24.7+rng.uniform(-3,3),y+rng.uniform(-1.148,1.14))
            shrub(w,q,rng.uniform(.62,.99),.355,rng.choice(('51813e','567434','718f3b','b5362f')),width=1.056,lod=0)
