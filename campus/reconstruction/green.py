"""Teaching green and the sunken courts facing T1–T3.

Mapped paths define the cuts in the planted roof. The positions of the
light wells and the beds between paths are fitted visually to the BNBU
gallery and tour. No slope or elevation here is a surveyed measurement.
"""
import math
from random import Random
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import split
import shapely
from .model import edges, shift, path_points, parts, shade
from .facade import WHITE, METAL
from .catalogue import WAYS
from .land import outline
from .trees import shrub, tree

# Lowest point and plateau. Retain this plane in the viewer data so that
# eye height is computed from the same grade as the mesh.
PLANE=(.19,-.073,-15.64,.154,10.744)
ROUTES=(1091010423,1201716521,1202694752,1201716518,1201716519,1201716520)
def top(x,y):
    a,b,c,lo,hi=PLANE
    return max(lo,min(hi,a*x+b*y+c))

def divided(g):
    a,b,c,lo,hi=PLANE
    result=list(parts(g))
    for z in (lo,hi):
        seam=LineString([((z-b*y-c)/a,y) for y in (-160,40)])
        result=[small for p in result for small in (parts(split(p,seam)) if seam.intersects(p) else (p,))]
    return result

def surface(w,g,offset,depth,col,finish,solid=False):
    from .grounds import grade
    for part in divided(g):
        if part.area>.001:
            grade(w,part,lambda x,y:top(x,y)+offset,depth,col,finish,solid)

def rake(w,seg,dz=0,glass=True):
    """Coping and slender rails that follow each separate slope."""
    for p,q in zip(seg.coords,list(seg.coords)[1:]):
        length=math.dist(p,q)
        if length<.027:continue
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        count=math.ceil(length/1.694)
        for j in range(count):
            start=shift(p,a,length*j/count)
            end=shift(p,a,length*(j+1)/count)
            h=top(*start)+dz
            k=top(*end)+dz
            for d,wid,ht,c,mode in [(.105,.26,.21,'e8e4dd','stone'),(1.247,.054,.049,'8b8880','metal')]:
                w.bar((*start,h+d),(*end,k+d),wid,ht,c,mode)
            if glass:
                w.face([(*start,h+.212),(*end,k+.212),(*end,k+1.219),(*start,h+1.219)],'7d9c94','balustrade')
            else:
                w.bar((*start,h+.65),(*end,k+.65),.026,.026,'92918f','metal')
            for v,z in [(start,h),(end,k)]:
                w.pole(v,z+.08,z+1.247,.021,'666863','metal',1)

def lightwell(w,cut):
    # A dark tiled inner wall and a glazed classroom return are visible
    # down each opening, with an open centre and a glass floor guard.
    w.slab(cut,.019,.117,'c2baa9','paving')
    for q,a,l in edges(cut):
        end=shift(q,a,l)
        z=top(*q)
        h=top(*end)
        if l<.08:continue
        rake(w,LineString([q,end]),.028)
        w.face([(*q,.09),(*q,z+.022),(*end,h+.022),(*end,.09)],'706f6c','slate')
        if l>3:
            n=max(1,round((l-.44)/1.26))
            step=(l-.44)/n
            for j in range(n):
                x=.22+step*(j+.5)
                pos=shift(q,a,x,.081)
                height=min(3.01,top(*pos)-.48)
                if height<.45:continue
                w.box(pos,height*.5+.23,step-.019,.126,height,'366570',a,'glass')
                w.box(shift(q,a,x-step/2,.157),height*.5+.23,.066,.061,height+.123,'424e52',a,'metal')
                w.box(shift(q,a,x,.173),height*.79+.23,step,.062,.043,'424e52',a,'metal',1)
        w.bar((*q,z-.146),(*end,h-.146),.283,.291,WHITE,'frame')

def roof(w):
    w.use('Academic_walk')
    contour=Polygon([(72,-22),(82,-57),(87,-69),(96.61,-81.79),(116.12,-57.76),
             (128.06,-43.67),(134.2,-27.6),(151,-30),(135,-20),(81,-2),(69,-14)])
    approach=LineString([(83.63,-74.75),(88.11,-61.25)]).buffer(2.275,cap_style=2)
    lawn=contour.difference(w.base).difference(approach)
    traces=[]
    wood=1202694752
    # Each well occupies a patch of grass clear of every path, including
    # the two diagonal cross walks. The projected dimensions are estimates.
    for i in ROUTES:
        path=LineString(WAYS[i]['xy'])
        width=3.96 if i==wood else 3.08 if i in (1091010423,1201716521) else 2.31
        traces.append(path.buffer(width*.5,join_style=2,cap_style=2))
    ways=shapely.union_all(traces)
    free=lawn.buffer(-.61,join_style=2).difference(ways.buffer(.77))
    opened=[]
    for coords in [
        [(81.67,-48.24),(87.44,-54.67),(94.13,-48.95),(84.41,-38.47)],
        [(90.19,-60.5),(94.98,-66.33),(101.69,-60.85),(98.35,-56.28)],
        [(102.27,-33.01),(113.28,-36.81),(108.4,-41.32)],
        [(112.82,-26.26),(121.44,-29.54),(118.25,-36.18),(110.17,-32.89)]]:
        for cut in parts(Polygon(coords).intersection(free).simplify(.27)):
            if cut.area<9:continue
            opened.append(cut)
            lawn=lawn.difference(cut)
            lightwell(w,cut)
    assert len(opened)==4 and not ways.intersects(shapely.union_all(opened))
    surface(w,lawn,0,.2,'94ab51','meadow',True)
    w.access['lawns']=[[outline(p),[[list(q) for q in h.coords] for h in p.interiors]] for p in parts(lawn)]
    w.access['lawnPlane']=PLANE
    w.exclusion.append(contour)
    # Tiled paths are flush with the planted roof, with pale stone borders.
    # Split long routes at both gradient changes before testing walkability.
    plane=PLANE
    for i,trace in zip(ROUTES,traces):
        o=.094 if i==wood else .087 if i==1091010423 else .082 if i==1201716521 else .063
        if i==wood:
            trace=trace.intersection(contour.buffer(2.91))
        surface(w,trace,o,.172,'be7a51' if i==wood else 'cfc7b9','timber' if i==wood else 'paving')
        edge=trace.buffer(.107,join_style=2).difference(ways)
        surface(w,edge,o+.011,.18,'f1eadb','stone')
        pts=WAYS[i]['xy']
        width=3.96 if i==wood else 3.08 if i in (1091010423,1201716521) else 2.31
        for p,q in zip(pts,pts[1:]):
            a,b,c,lo,hi=plane
            z1=a*p[0]+b*p[1]+c
            z2=a*q[0]+b*q[1]+c
            mid=[]
            if abs(z2-z1)>.001:
                for z in (lo,hi):
                    t=(z-z1)/(z2-z1)
                    if .014<t<.986:mid.append((t,[(1-t)*p[j]+t*q[j] for j in (0,1)]))
            line=[p,*[v for t,v in sorted(mid)],q]
            for start,end in zip(line,line[1:]):
                w.access.setdefault('ramps',[]).append([start,end,top(*start)+o,top(*end)+o,width])
    # Perimeter coping ends at the foot of the slope. Extending it across
    # that entrance would leave a fence across the route to lecture rooms.
    for pts in [[(77.4,-40.91),(82,-57),(84.63,-63.32)],
            [(89.03,-71.7),(96.48,-81.65)],[(87.6,-4.34),(109.3,-11.8),(132.7,-19.4)]]:
        rake(w,LineString(pts),.019)
    # Separated bands of mondo grass and the lines of pale stone drainage.
    strips=ways.buffer(1.082,join_style=2).difference(ways.buffer(.24,join_style=2)).intersection(lawn.buffer(-.375))
    surface(w,strips,.115,.142,'667a32','turf')
    rng=Random(534)
    for p in parts(strips):
        if p.area<2:continue
        for q,a in path_points(p.exterior,.264,.12):
            shrub(w,q,rng.uniform(.149,.316),top(*q)+.089,rng.choice(('6c7f37','657735','87933a','809141')),'grass',.53,1)
    for p,q in [((73.62,-18.41),(87.66,-16.224)),((79,-29.33),(94.88,-14.79)),
            ((83.67,-55.5),(120.41,-25.22)),((88,-63.35),(123.69,-32.98)),
            ((108.7,-31.3),(111.2,-24.12)),((104.72,-31.11),(107.26,-23.14)),
            ((103.19,-29.66),(105.39,-22.58)),((94.7,-76.14),(110.81,-61.5))]:
        line=LineString([p,q]).buffer(.139,cap_style=2).intersection(lawn).difference(ways)
        surface(w,line,.051,.056,'e7e4d4','stone')
    # The timber run, paved Y junction and narrow link back to the two
    # descending walks meet here at the western toe of the roof.
    for pts in [((81.35,-6.07),(84.73,-16.43)),((84.73,-16.43),(75.36,-22.76)),((75.36,-22.76),(68.62,-27.33))]:
        path=LineString(pts).buffer(1.84,cap_style=2)
        surface(w,path,.089,.158,'c5c5bb','paving')
        w.access['ramps'].append([pts[0],pts[1],top(*pts[0])+.089,top(*pts[1])+.089,3.68])
        w.exclusion.append(path)
    # Sparse markers at the edges as seen along the lower diagonal.
    for q,a in path_points(LineString(WAYS[1091010423]['xy']),6.33,2.33):
        v=shift(q,a,0,-1.52)
        z=top(*v)
        w.pole(v,z,z+.47,.039,'625f52','metal',1)
        w.pole(v,z+.47,z+.608,.045,'ffedc6','lamp',1)
    # The open light court is behind a clear safety rail, not a drop from a trail.
    w.access['lightWells']=[outline(p) for p in opened]

def hedge(w,g,col,height,rng):
    """Groundcover in low continuous beds with a more irregular leafy edge."""
    w.slab(g,.074,.192,'c2bbae','stone')
    inner=g.buffer(-.107,join_style=2)
    w.slab(inner,.184,.172+height*.717,col,'meadow')
    for part in parts(inner):
        if part.area<2:continue
        for p,a in path_points(part.exterior,.36,.01):
            shrub(w,p,height*rng.uniform(.71,1.24),.226,col,'bush',.672,1)
        lo,so,hi,no=part.bounds
        for j in range(round(part.area*1.27)):
            q=rng.uniform(lo,hi),rng.uniform(so,no)
            if shapely.contains_xy(part,*q):
                shrub(w,q,height*.85,.19+height*.44,col,'tuft',.653,2)

def precinct(w):
    """Planted rectangles, circular tree grates, outer steps and red paving."""
    from .grounds import bench
    w.use('Teaching_square')
    rng=Random(2121)
    path=LineString([(9.42,-14.51),(20.94,-22.2),(38.4,-27.68),(57.92,-35.57),(73.66,-42.14)])
    zone=Polygon([(7,-16),(31,-9),(64,-15),(73,-19),(81.53,-55),(91.48,-78.6),
                     (98.21,-91.74),(83,-106.89),(19,-41.83)])
    site=zone.difference(w.base)
    w.exclusion.append(zone)
    w.slab(site,.05,.102,'b2b1ac','paving')
    strips=path.buffer(4.136,join_style=2,cap_style=2).intersection(site)
    w.slab(strips,.105,.139,'b87758','paving')
    for l in (0,10,20,31,40.7,52.2,60.1,68.12):
        p=path.interpolate(l)
        target=path.interpolate(l+.55)
        a=math.atan2(target.y-p.y,target.x-p.x)
        w.box(p.coords[0],.151,.35,8.21,.033,'ead9bb',a,'stone')
    for side in (-1,1):
        line=path.offset_curve(side*4.148,join_style=2)
        w.slab(line.buffer(.184,cap_style=2).intersection(site),.132,.157,'ddd5bc','stone')
    # Four pairs of low beds at the columns. Keep both stair landings and
    # the shaded route through each building free of shrubs.
    void=shapely.union_all([LineString([a,b]).buffer(d*.5+.64) for a,b,_,_,d in w.access['stairs']+w.access['ramps']])
    apron=shapely.union_all([zone.buffer(2),w.base]).difference(w.base).difference(void)
    for pivot,a,L in [((50.82,-50.7),2.896,36.16),((82.46,-91.33),3.008,34.51)]:
        for i in range(5):
            q=shift(pivot,a,2.72+i*5.34,-4.682)
            col='657d31' if i in (0,1,4) else '58333d'
            g=Polygon([shift(q,a,u,v) for u,v in [(-1.944,-2.32),(1.94,-2.32),(1.78,2.33),(-1.93,2.34)]])
            g=g.intersection(apron).difference(w.paving.buffer(.12))
            if g.area>1.2:hedge(w,g,col,.422,rng)
    for pts,col in [
      ([(53,-47.6),(56.2,-49.49),(66.29,-52.99),(69.92,-50.22),(61.83,-43.58)],'597328'),
      ([(52.37,-45.48),(66,-40.96),(61.31,-40.83),(51.77,-43.41)],'592e43'),
      ([(72.42,-50.01),(78.78,-55.58),(75.09,-41.03)],'608034'),
      ([(59.14,-66.42),(61.65,-66.17),(66.68,-60.11),(58.74,-56.56)],'6e872c'),
      ([(59.44,-71.88),(61.39,-76.18),(66.78,-78.53),(69.35,-73.69),(66.04,-69.34)],'603648'),
      ([(79.21,-85.51),(88.21,-90.87),(88.56,-86.67),(82.54,-81.42)],'52722f')]:
        hedge(w,Polygon(pts).intersection(apron).difference(strips.buffer(.53)),col,.51,rng)
    # A line of trees backed by white low walls marks the edge of the lawn.
    for i in range(6):
        q=path.interpolate(14.11+8.04*i).coords[0]
        a=-.381
        v=shift(q,a,0,5.16)
        p=shift(v,a,.1,4.43)
        w.box(p,.411,.484,9.15,.673,'cccbbf',a,'stone')
        w.box(p,.76,.499,9.23,.053,'edebdf',a,'stone')
        w.slab(Point(v).buffer(1.27,quad_segs=8),.076,.263,'bdb7ac','stone')
        w.slab(Point(v).buffer(1.11,quad_segs=8),.254,.309,'79943b','turf')
        if not void.intersects(Point(v).buffer(.65)):
            tree(w,v,rng.uniform(5.04,7.249),.287,'slim','Teaching_square')
            for j in range(3):
                q=shift(v,.56+j*2.094,1.084)
                w.bar((*q,.25),(*v,2.48),.068,.062,'816344','timber')
        if i%2==0:bench(w,shift(p,a,1.24),a+math.pi*.5,.092,False)
    # These wedges were drawn as separate lawns around the white bars.
    turf=Polygon([(19,-15.02),(43,-21.55),(64,-30.08),(69.21,-31.41),(70.4,-23.4),(51.25,-13.53),(29.81,-7.21)])
    w.slab(turf.difference(void),.102,.145,'93a546','meadow')
    # Small staked saplings and a planted cross-walk towards T7.
    for x,y,h in ((76.51,-39.39,5.4),(74.38,-34.36,6.1),(71.88,-27.21,5.6),
                  (62.46,-17.6,6.41),(47.38,-11.18,6.01),(57.8,-5.03,7.3),
                  (79.44,-9.71,6.06),(82.7,-12.4,6.5),(74.48,-15.08,5.88)):
        pos=(x,y)
        if void.intersects(Point(pos).buffer(.58)):continue
        h0=top(*pos) if x>76 else .147
        tree(w,pos,h,h0,'broad' if y>-20 else 'slim','Teaching_square')
        for j in range(3):
            w.bar((*shift(pos,j*2.094,.759),h0),(*pos,h0+1.899),.051,.048,'916b47','timber')
    for p,q in [((42.1,-14.43),(57.9,-20.2)),((56.8,-5.47),(72.61,-21.96)),
                ((63.61,-22.25),(72.56,-23.27)),((55.32,-7.09),(26.32,-15.28))]:
        walk=LineString([p,q]).buffer(1.654,cap_style=3)
        w.slab(walk,.126,.169,'d3cbbf','paving')
        w.exclusion.append(walk)
