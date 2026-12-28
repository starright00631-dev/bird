"""The stepped lakeside stage and Zhonghe Square.

Plaza geometry interpreted from the campus views, stage-side photo and
gate photograph. The public art is a visual study of Van Lau's Zhonghe.
The fitted silhouettes do not represent structural or fabrication drawings.
"""
import math
from math import cos, sin, pi, tau
import shapely
from shapely.geometry import Polygon, Point, LineString, box
from .model import shift
from .facade import WHITE
from .land import outline
from .circulation import add_walls
from .landmarks import stairs

A=-.747
GOLD='d6a046'
SILVER='aaaead'


def relief(w,point,a,base,shape,depth,color,kind='frame'):
    """Extrude a cut-out or raised character in a vertical plane."""
    def pos(p,v):return (*shift(point,a,p[0],v),base+p[1])
    for poly in shapely.get_parts(shapely.orient_polygons(shape)):
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
            coords=list(shapely.orient_polygons(tri).exterior.coords)[:3]
            w.face([pos(q,-depth/2) for q in coords],color,kind)
            w.face([pos(q,depth/2) for q in coords[::-1]],color,kind)
        for ring in [poly.exterior,*poly.interiors]:
            v=list(ring.coords)
            for p,q in zip(v,v[1:]):
                w.face([pos(p,-depth/2),pos(p,depth/2),pos(q,depth/2),pos(q,-depth/2)],color,kind)


def inscription(w,q):
    """Freestanding letters. The counters in each B are open through both sides."""
    from shapely.affinity import scale
    def oval(cx,z,xr,r):
        return scale(Point(cx,z).buffer(r,quad_segs=10),xfact=xr/r)
    b=shapely.union_all([box(0,0,.42,1),oval(.399,.749,.31,.251),oval(.395,.263,.346,.263)])
    for z,rx in ((.742,.117),(.27,.142)):
        hole=box(.182,z-.081,.409,z+.081).union(oval(.404,z,rx,.081))
        b=b.difference(hole)
    n=LineString([(.09,0),(.09,.925),(.68,.077),(.68,1)]).buffer(.096,cap_style=2,join_style=2)
    n=n.intersection(box(-.033,0,.811,1))
    u=LineString([(.092,1)]+[(.391-.3*cos(i*pi/20),.388-.3*sin(i*pi/20)) for i in range(21)]+[(.691,1)]).buffer(.095,cap_style=2)
    heart=[]
    for i in range(86):
        t=tau*i/86
        heart.append((.494+.491*sin(t)**3,(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)+17)*.03454))
    shapes=[box(0,0,.19,1),Polygon(heart),b,n,b,u]
    height=1.21
    x=-2.956
    for j,shape in enumerate(shapes):
        g=scale(shape,height,height,origin=(0,0))
        relief(w,shift(q,A,x),A,2.609,g,.284,'dc172c' if j==1 else 'f8f8f7')
        x+=g.bounds[2]+.159
    w.box(q,2.447,6.29,.674,.334,'0a51b2',A,'surface')
    w.box(q,2.257,6.72,.88,.114,'898676',A,'stone')


def pavilion(w,q,t):
    def pt(x,y):return shift(q,A,x,y)
    def rect(x,X,y,Y):return Polygon([pt(x,y),pt(X,y),pt(X,Y),pt(x,Y)])
    deck=3.116
    w.box(q,2.549,20.83,7.33,.872,'715754',A,'stone')
    w.box(q,2.834,20.967,7.836,.469,'f2eee7',A,'frame')
    w.box(q,3.054,20.94,7.743,.124,'bc714f',A,'timber')
    for i in range(63):
        w.box(pt((i-31)*.327,0),3.119,.011,7.687,.011,'673923',A,'timber',1)
    w.box(q,t-.357,21.04,7.768,.721,WHITE,A,'frame')
    w.box(q,t-.754,20.521,7.71,.156,'a55d38',A,'timber')
    for j in range(39):
        w.box(pt((j-19)*.531,0),t-.835,.013,7.646,.022,'77422d',A,'metal',1)
        for y in (-2.423,2.422):
            if j%4==2:w.pole(pt((j-19)*.531,y),t-.846,t-.815,.077,'ede3d4','lamp')
    for s in (-1,1):
        # Opening tapers towards the lake. The outer perforated sheet and
        # the reddish timber face are separate, with a shadow space between.
        h=t-deck
        plank=Polygon([pt(x*s,y) for x,y in ((10.141,-3.863),(10.141,3.863),(9.371,3.863),(9.371,-3.863))])
        add_walls(w,[(plank,deck,t)])
        for j in range(33):
            z=deck+h*(j+.5)/33
            w.box(pt(9.914*s,0),z,.621,7.738,h/33+.005,WHITE,A,'frame')
            w.box(pt(s*9.574,0),z,.133,7.48,h/33-.012,'a45b39',A,'timber')
        w.box(pt(s*10.235,0),deck+h*.5,.086,7.517,h-.086,'777575',A,'metal')
        for j in range(19):
            y=-3.691+j*.411
            x=10.376*s
            w.box(pt(x,y),deck+h*.5,.219,.124,h-.034,'f2ede4',A,'frame')
        for j in range(25):
            z=deck+h*j/24
            w.box(pt(10.352*s,0),z,.219,7.726,.085,'f2ede4',A,'frame')
        for j in range(18):
            for i in range(24):
                # Alternate large and small square perforations.
                if (i*37+j**2*19+i*j*7)%11<5:
                    w.box(pt(10.388*s,-3.486+j*.411),deck+h*(i+.5)/24,.112,.327,.144,'e6e7e1',A,'frame',1)
        w.box(pt(s*9.99,-3.874),deck+h*.5,.93,.084,h+.036,WHITE,A,'frame')
    w.access.setdefault('decks',[]).append([outline(rect(-10.55,10.55,-3.994,3.94)),deck])
    stairs(w,pt(-6.489,-6.375),pt(-6.489,-3.871),2.24,deck,3.981,False,'b36042')
    for s in (-1,1):
        x=-6.489+2.091*s
        w.bar((*pt(x,-6.46),2.319),(*pt(x,-3.841),3.119),.231,.185,'a75838','timber')
    field=rect(-11.21,11.21,-6.448,4.15).difference(rect(-8.763,-4.19,-6.532,-3.714))
    w.slab(field,2.227,2.286,'859351','meadow')
    inscription(w,pt(6.143,-6.039))
    add_walls(w,[(rect(3.028,9.288,-6.341,-5.679),2.24,3.792)])
    # Long light and dark bands across Zhonghe Square.
    for i in range(5):
        y=-29.639+i*3.576
        Y=y+1.59
        def z(k):return .154+(k+30.6)*2.114/19.3
        w.face([(*pt(-19.6,y),z(y)),(*pt(19.6,y),z(y)),(*pt(19.6,Y),z(Y)),(*pt(-19.6,Y),z(Y))],
               '898886','paving')


def plinth(w,p):
    w.exclusion.append(Point(p).buffer(3.31))
    w.box(p,1.268,4.174,3.384,.875,'463d36',A,'stone')
    w.box(p,1.698,4.233,3.457,.084,'5b5149',A,'metal')
    disk=LineString([shift(p,A,-.52),shift(p,A,.52)]).buffer(1.088,quad_segs=16)
    w.slab(disk,1.722,1.984,'3b3936','metal')
    w.sign(shift(p,A,0,-1.733),1.522,A,'中  和',.72,.186,'d7b17a')
    add_walls(w,[(disk.buffer(.254),1.06,9.863)])


def zhonghe(w,p):
    w.use('Harmony')
    w.exclusion.append(Polygon([(124,-161),(129,-168),(136,-160),(130,-153)]))
    plinth(w,p)
    def pt(u,v,z):return (*shift(p,A,u,v),z)
    def ring(q,ro,ri,b,t):
        w.slab(Point(q).buffer(ro,quad_segs=27).difference(Point(q).buffer(ri,quad_segs=27)),b,t,GOLD,'bronze')
    # Two partially mirrored, tapering uprights around the tall central gap.
    for s in (-1,1):
        # The broad faces are polished silver sheets. Narrower gold
        # triangles cross them diagonally, with one continuous fold.
        def outline_at(k):
            return [pt(s*u,s*v,z) for u,v,z in (
                (.289+.018*k,-.778+.068*k,1.963+k*7.815),
                (.668+.304*k,-1.029+.414*k,1.963+k*7.815),
                (1.029-.086*k,-.278+.467*k,1.963+k*7.815),
                (.888-.397*k,.746+.031*k,1.963+k*7.815),
                (.266+.019*k,.941-.187*k,1.963+k*7.815))]
        lower=outline_at(0)
        upper=outline_at(1)
        for j,(bottom,top) in enumerate([(SILVER,GOLD),(SILVER,SILVER),(SILVER,GOLD),(GOLD,SILVER),(GOLD,GOLD)]):
            w.face([lower[j-1],lower[j],upper[j]],bottom,'bronze')
            w.face([lower[j-1],upper[j],upper[j-1]],top,'bronze')
        # Central cutouts, hanging gold tongues and the pair of tapered fins.
        tongue=Polygon([(s*.113,8.243),(s*.314,8.243),(s*.427,9.747),(s*.082,9.747)])
        relief(w,p,A,0,tongue,.425,'c08a33','bronze')
        w.box(shift(p,A,s*.244),10.365,.382,.861,1.286,'c18c42',A,'bronze')
        blade=Polygon([(s*.126,10.74),(s*.956,10.74),(s*.543,15.27),(s*.343,15.27)])
        relief(w,p,A,0,blade,.342,'cf9a3f','bronze')
        # Flattened scrolls form the two circular ears seen from the gate.
        arc=[(.548*s,9.888)]
        for j in range(50):
            t=-1.192+j*2.8/49
            arc.append((s*(.617+1.122*cos(t)),11.301+1.294*sin(t)))
        relief(w,p,A,0,LineString(arc).buffer(.253,cap_style=2,quad_segs=6),.694,'db9f41','bronze')
        # The small curls project on opposite sides of the plane of the
        # uprights and are visible from the sides of the plaza.
        curve=[]
        for j in range(90):
            a=pi*.844-2*pi*1.273*j/89
            r=.917-.776*j/89
            curve.append((r*cos(a)+.61,12.439+r*sin(a)))
        profile=LineString(curve).buffer(.151,quad_segs=7,cap_style=2)
        relief(w,shift(p,A,s*.033),A+s*pi*.5,0,profile,.573,'e4ad57','bronze')
        for j in range(24):
            def node(t,v):
                return pt(s*(.268+.364*sin(t)),s*(.128+v*.462+.43*cos(t)),10.591-.591*cos(t))
            a=j*tau/24
            b=(j+1)*tau/24
            w.face([node(a,0),node(b,0),node(b,1),node(a,1)],'c48835','bronze')
    ring(p,1.481,.776,9.612,10.154)
    ring(p,1.489,1.441,9.631,9.737)
    for j in range(8):
        q=shift(p,A+j*pi/4,1.312)
        w.pole(q,9.554,9.626,.037,'5b4a31','metal',1)


def flagcourt(w,marker):
    # The east pole is mapped. In the photograph through the gate the
    # middle one shares the centreline of the sculpture, 2.55 m west.
    q=shift(marker,A,-2.564)
    w.box(q,.343,8.177,2.494,.473,'ada698',A,'stone')
    w.box(q,.612,7.674,2.067,.124,'d5d2c2',A,'stone')
    for j in (-1,0,1):
        foot=shift(q,A,j*2.568)
        top=18.483-abs(j)*1.201
        w.pole(foot,.163,top,.063,'cdd3cf','metal')
        w.pole(foot,.615,.819,.174,'958d83','metal')
        w.pole(foot,top-.049,top+.064,.084,'af9878','bronze')
        w.item('cluster',foot,top+.142,.203,.202,.217,'d0bb8e',0,'bronze')
        w.pole(shift(foot,A,-.112),.73,top-.08,.011,'908c87','metal',1)
        for dy in (-.12,.12):
            w.box(shift(foot,A,0,dy),1.623,.097,.16,.047,'a79e88',A,'metal',1)
        def cloth(x,z,d=0):
            # Slightly varying folds keep the flag tethered at the halyard.
            v=x/2.168
            sag=top-.072-z-.423*v*v-.097*v*sin(z+5.13*x+j)
            y=.306*v*sin(5.48*x-.62*z+1.416*j)+.41*v*v+d
            return (*shift(foot,A,-.107-x*(.836 if j!=0 else .789)+v*.137*sin(1.889*z),y),sag)
        dx=2.16/32
        dh=1.44/18
        for i in range(32):
            x=i*dx
            for k in range(18):
                z=k*dh
                color='ce1d2b' if j==0 else 'f8f8f5'
                w.face([cloth(x,z),cloth(x+dx,z),cloth(x+dx,z+dh),cloth(x,z+dh)],color,'fabric')
        if j==0:
            for cx,cy,r in ((.36,.36,.213),(.72,.144,.069),(.868,.289,.069),(.868,.505,.069),(.72,.651,.069)):
                angle=0 if r>.1 else math.atan2(.36-cx,cy-.36)
                for s in (-.023,.023):
                    for m in range(10):
                        def arm(k):
                            t=tau*k/10+angle
                            radius=r if k%2==0 else r*.399
                            return cloth(cx+radius*sin(t),cy-radius*cos(t),s)
                        w.face([cloth(cx,cy,s),arm(m),arm(m+1)],'ffce39','fabric')
        else:
            # Simplified blue graphic visible through the folds on white.
            for sign in (-.026,.026):
                for i in range(19):
                    x=.69+i*.042
                    v=.633+.23*sin(5*x+.24*j)
                    w.face([cloth(x,v,sign),cloth(x+.042,v-.013,sign),
                            cloth(x+.042,v+.071,sign),cloth(x,v+.103,sign)],'528abc','fabric')
                    w.face([cloth(x,.94,sign),cloth(x+.042,.94,sign),
                            cloth(x+.042,1.007,sign),cloth(x,1.007,sign)],'4973a2','fabric')
