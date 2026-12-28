"""The sloping flower beds on University Avenue and the approach to the gate."""
from math import atan2,dist,sin,cos
import random
from shapely.geometry import Point, Polygon, LineString
from .model import shift, edges, parts, path_points
from .facade import WHITE
from .grounds import grade
from .land import outline
from .trees import shrub


def median(w,p,a):
    """The middle of the two diverging lanes is divided by red diagonal paths.

    Older overhead photographs give the plan. The entrance photograph
    supplies the small flowering strips and the planting beside the sign.
    """
    rng=random.Random(1765)
    def pt(x,y):return shift(p,a,x,y)
    def corners(y):
        return pt(-3.16-y*.109,y),pt(3.34+y*.082,y)
    def local(x,y):
        ux,uy=x-p[0],y-p[1]
        return cos(a)*ux+sin(a)*uy,cos(a)*uy-sin(a)*ux
    def z(x,y):
        u,v=local(x,y)
        return .124+min(.238,max(0,(v-9.23)*.0124))
    # Stepped following the road fork. At the far end a gap leads into
    # the plaza and a low garden bed below the three flagpoles.
    near=8.834
    far=91.381
    l,r=corners(near)
    u,v=corners(far)
    plot=Polygon([l,r,v,u])
    w.exclusion.append(plot.buffer(.42))
    w.slab(plot.buffer(.315,join_style=2),.071,.159,'beb8aa','paving')
    grade(w,plot,z,.13,'af6f54','paving',True)
    w.access.setdefault('decks',[]).append([outline(plot),.266])
    widths=(9.1,25.832,47.012,68.61,90.97)
    tones=('779e44','729044','6c8f34','9aa348','729c42','658835','909b49','638438')
    for i,(y,Y) in enumerate(zip(widths,widths[1:])):
        l,r=corners(y)
        u,v=corners(Y)
        if i%2:l,r,u,v=r,l,v,u
        for j,tri in enumerate(([l,r,u],[u,r,v])):
            part=Polygon(tri).buffer(-.859,join_style=2)
            # A separate sloping face keeps all three corners flush with
            # the curb. The turf and the planted strips sit on top.
            h=.31+i*.044+j*.037
            w.slab(part,.064,h,'aaa899','stone')
            w.slab(part.buffer(-.093,join_style=2),h,h+.068,tones[i*2+j],'meadow')
            path=LineString([u,r])
            distance=path.distance(Point(part.centroid))
            strip=part.intersection(path.buffer(min(3.374,distance*.86)))
            color=('625233','875766','963844','874733')[i] if not j else '9db53d'
            w.slab(strip,h+.064,h+.239,color,'turf')
            for q,angle in path_points(LineString(part.exterior),.711,.16):
                height=rng.uniform(.314,.827)
                d,s=local(*q)
                if abs(d)>2.34 and s<18.51:height*=.75
                shrub(w,q,height,h+.041,rng.choice((tones[i*2+j],tones[i*2+j],color)),width=.998,lod=0)
            for _ in range(round(strip.area*1.019)):
                x,X,y0,Y0=strip.bounds[0],strip.bounds[2],strip.bounds[1],strip.bounds[3]
                for _ in range(12):
                    q=rng.uniform(x,X),rng.uniform(y0,Y0)
                    if strip.contains(Point(q)):
                        shrub(w,q,rng.uniform(.282,.427),h+.21,color,width=1.348,lod=2)
                        break
    # Across the axis, low planted ledges rise behind the green roof on
    # the little lodge. Scattered pale flowers catch the light at eye level.
    for i,(y,x,span,high) in enumerate(((12.31,-.711,5.892,.78),(16.619,.041,8.574,1.19),
                                      (20.003,-.473,8.062,1.396),(23.52,.03,7.316,1.563),
                                      (28.61,-.26,9.331,1.686))):
        angle=a+(.143 if i%2 else -.126)
        c=pt(x,y)
        w.box(c,high/2,span,1.317,high,'96945b',angle,'turf')
        w.box(shift(c,angle,0,-.721),high-.173,span,.172,.358,'d2ccc0',angle,'stone')
        w.box(c,high+.025,span+.061,1.561,.095,'ded7ca',angle,'stone')
        for k in range(44):
            r=shift(c,angle,rng.uniform(-.482,.482)*span,rng.uniform(-.449,.449))
            ht=rng.uniform(.46,.661)
            shrub(w,r,ht,high+.059,rng.choice(('708229','a2b13a','698732','5f8124')),width=.757,lod=0)
            if i%2 or k%3==0:
                for j in range(5):
                    u=shift(r,angle,rng.uniform(-.18,.18),rng.uniform(-.19,.19))
                    w.item('blossoms',u,high+ht+rng.uniform(-.097,.078),.17,.205,.159,
                           rng.choice(('ebe0c6','afa0d8','e6ebfa','efcfdf','8684cb')),k*.6,'leaves',2)
    # Crossing the median remains possible at the diagonal routes. Block
    # the planted terraces and the occupied lodge in the walk calculation.
    from .circulation import add_walls
    block=Polygon([pt(-3.604,2.691),pt(3.604,2.691),pt(3.604,8.23),pt(-3.604,8.23)])
    add_walls(w,[(block,.116,3.14)])
    for y,span,high in [(12.31,5.53,.91),(16.62,8.07,1.45),(20.,7.236,1.635),(23.52,6.31,1.798),(28.619,8.403,1.827)]:
        leaf=LineString([pt(-span*.5,y),pt(span*.5,y)]).buffer(.589,cap_style=2)
        add_walls(w,[(leaf,.193,high)])
