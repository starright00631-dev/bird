"""Details of the six residence courts seen from the oval lawn and sports park."""
import math
from .model import sin,cos,shift,parts,edges
from .facade import WHITE,Elevation

COURT=(-359.83,870.97)


def end_wall(f,b,t,n,accent):
    """Two half-gables together make one end. Keep one courtyard number per house."""
    x,y=f.at(f.l/2)
    dx=x-COURT[0]
    dy=y-COURT[1]
    distance=math.hypot(dx,dy)
    if distance>85 or n<6 or b>.1 or not 7.9<f.l<9.2:return False
    key=f.w.key
    cx,cy,_=f.w.meta[key]['xyz']
    side=(x-cx)*cos(f.a)+(y-cy)*sin(f.a)
    h=(t-b)/n
    if abs(side)>25:
        # These open balconies, unlike the room facades, have no partition
        # walls across the rail. The colored void interrupts one floor.
        f.band(t*.5,.27,t,.53,'25313a','stone')
        color_level=n-4 if n==10 else n-3
        for k in range(n):
            z=b+k*h
            special=k==color_level
            col=accent if special else WHITE
            depth=1.82 if not special else 1.42
            f.band(z+.15,depth*.48,.307,depth+.225,col,'frame')
            f.band(z+.751,depth,.84,.076,'505b5f' if not special else accent,'screen')
            f.band(z+1.236,depth,.101,.12,'65787e','metal')
            if k==0:
                f.door(f.l*.5,0,.59,3.88)
            else:
                f.glass(f.l*.5,z+1.76,.61,f.l-.96,2.92,6,'445762',.073,True,2)
            for i in range(7):
                f.box(.5+i*(f.l-1)/6,z+.77,depth+.06,.038,.964,.053,'464d4c','metal',1)
            for u in (.148,f.l-.148):
                f.box(u,z+h*.5,depth*.54,.296,h+.036,depth+.17,col,'frame')
        f.band(t+.041,1.01,.34,2.18,WHITE,'frame')
        f.band(t-3*h+.171,1.03,.38,2.22,accent,'frame')
        return True
    # Smooth precast end panels, unbroken except for the shadow joints.
    f.band((b+t)*.5,.21,t-b,.465,'e8e9e6','surface')
    for i in range(1,n):
        f.band(b+i*h,.444,.021,.017,'c0c6c5','frame',2)
    # Dark slot between the white wall and the open end of the galleries.
    pos=-.78 if side<0 else f.l+.78
    f.box(pos,t*.5,.147,1.72,t,.492,'253e45','stone')
    for i in range(n):
        f.glass(pos,(i+.5)*h,.44,1.61,h-.16,2,'1e434f',.046,True)
    # Tied pairs (D2, D5) face the middle lawn from opposite wings.
    if n==10 and ((key in ('D2','D4','D1'))==(side>0)):
        f.sign(key[1:],t-.32*t,.518,2.92,4.16,accent,f.l*(.28 if side<0 else .72))
    return True


def outer_corner(f,t,n,accent,depth,step):
    """Colored corner reveal at the outer edge of each residence court."""
    x,y=f.at(f.l/2)
    dx,dy=x-COURT[0],y-COURT[1]
    dist=math.hypot(dx,dy)
    if dist<115 or dx*sin(f.a)-dy*cos(f.a)<.94*dist:return
    h=t/n
    s=-1 if f.w.key in ('D1','D3','D4') else 1
    length=min(f.l*.38,step*2.41)
    pos=length/2 if s>0 else f.l-length/2
    # A continuous two-storey reveal wraps the end of the long balcony.
    f.box(pos,h*4.37,depth+.32,length,h*2.97,.48,'eeefed','surface')
    f.box(pos+s*(length*.5-.16),h*4.2,depth+.543,.329,3.6*h,1.05,accent,'frame')
    f.box(pos,h*2.87,depth+.507,length,.261,1.08,accent,'frame')
    f.box(pos,h*5.925,depth+.507,length,.25,1.08,accent,'frame')
    f.sign(f.w.key[1:],h*4.28,depth+.631,3.9,6.32,accent,pos-s*length*.215)


def screen_wall(f,b,t,key):
    # Each covered gate uses a separate masonry screen. The brown screen
    # has a shadowed diamond bond, the grey variant a rectangular running bond.
    dark=key in ('D3','D5')
    col='784235' if dark else 'ad925e' if key=='D1' else 'c8cbc6'
    h=t-b
    f.band(b+h*.5,.147,h,.35,col,'lattice')
    for z in (b,t):
        f.band(z,.237,.238,.794,'dcded7','frame')
    if f.l<4.2:return
    for dx in (.127,f.l-.127):
        f.box(dx,(b+t)/2,.32,.26,h,.62,'eff1ea','frame')
    n=round(f.l/.725)
    m=round(h/.352)
    length=f.l/n
    dh=h/m
    for k in range(m):
        for j in range(n):
            mid=(j+(.37 if k%2 else .65))*length
            shade=col if (j+2*k)%5 else ('965241' if dark else 'dadad3')
            if dark:
                f.box(mid,b+dh*(k+.5),.364,length*.42,dh*.97,.191,shade,'brick',1)
            else:
                f.box(mid,b+dh*(k+.5),.36,length*.48,dh*.7,.125,'485158','surface',1)
            if j%3==0:
                f.box(mid,b+dh*(k+.94),.385,length*.88,.07,.234,shade,'frame',2)

def courtyard(w):
    """The circular walks, inset lights and narrow beds in the Phase II views."""
    import random
    import shapely
    from shapely.geometry import LineString,Point
    from .model import path_points
    from .trees import shrub,tree

    rng=random.Random(1912)
    w.use('Phase_II_court')
    q=Point(COURT)
    hub=Point(w.meta['P2_CIRCULAR_COMMONS']['xyz'][:2])
    n=hub.buffer(17.13)
    plaza=q.buffer(53.61,quad_segs=44)
    spokes=[]
    inner=[]
    for i,line,width in w.walks:
        if q.distance(line)>55.1:continue
        arc=line.intersection(plaza)
        if arc.length<2:continue
        if i in (1212923805,1593916003,1593916001,1593916002):
            inner.append(arc.buffer(1.126))
        else:spokes.append(arc.buffer(2.02))
    stone=shapely.union_all(spokes).difference(n)
    paving=shapely.union_all(inner).difference(stone).difference(n)
    w.slab(stone,.071,.087,'8d969d','paving')
    w.rim(stone,.087,.108,.223,'dbd5c7','stone')
    w.slab(paving,.079,.122,'d4cebd','paving')
    perimeter=hub.buffer(17.22,quad_segs=32)
    w.slab(perimeter.difference(hub.buffer(16.67,quad_segs=28)),.089,.143,'c4c1b4','paving')
    aisle=shapely.union_all([stone,paving,n])
    w.exclusion.extend([stone,paving,n])
    w.paving=shapely.union_all([w.paving,aisle])
    # The inner lawn stays open. A few individual trees have timber supports.
    order=[(-367,894),(-356,891),(-369,881),(-394,877),(-389,864),
           (-385,846),(-397,888),(-391,896),(-380,889),(-364,861),
           (-352,898),(-346,901),(-338,894),(-360,904),(-364,854)]
    for p in order:
        if aisle.distance(Point(p))<1.08:continue
        tree(w,p,rng.uniform(4.11,6.69),.04,'slim' if rng.random()<.37 else 'broad')
        w.use('Phase_II_court')
        w.exclusion.append(Point(p).buffer(2.01))
        for j in range(3):
            w.bar((*shift(p,j*2.094,.694),.12),(*p,1.84),.066,.073,'977c56','bark',2)
    for g in parts(stone):
        for p,a in path_points(LineString(g.exterior.coords),14.2,2):
            pt=shift(p,a,0,-.736)
            if aisle.distance(Point(pt))<.3 or q.distance(Point(pt))<38:continue
            w.pole(pt,.071,2.92,.054,'353c38','metal',2)
            w.pole(pt,2.92,3.31,.065,'fff8de','lamp',2)
            w.pole(pt,3.31,3.39,.078,'3c403e','metal',2)
    # Small offset paving lights on the far side of the circular lawn.
    for j in range(8):
        for i in range(9):
            pt=(-394.5+j*1.79,-5.6+874+i*1.612+j*.361)
            if aisle.distance(Point(pt))>.79:
                w.box(pt,.106,.596,.596,.126,'dee0d9',.27,'paving')
    # Shrubs along the glass-covered links, with gaps for the six entrances.
    reserved=shapely.union_all([w.base.buffer(2.43),w.paving.buffer(.36),w.roads.buffer(.85),
                                 w.canopy,*w.exclusion])
    shapely.prepare(reserved)
    for i in range(97):
        a=i*math.tau/97
        r=rng.uniform(49,57.4)
        p=shift(COURT,a,r)
        if shapely.contains_xy(reserved,*p):continue
        for j in range(16):
            pt=shift(p,a,rng.uniform(-.72,.72),rng.uniform(-3.14,3.14))
            if shapely.contains_xy(reserved,*pt):continue
            shrub(w,pt,rng.uniform(.34,1.18),.069,
                  rng.choice(('718d3b','668d33','598637','557033','69953e','974443')))
    # Arches on the colonnade; its actual roof follows the OSMap polygons.
    for n in range(62):
        a=n*math.tau/62
        p=shift(COURT,a,66.67)
        if w.canopy.distance(Point(p))>.89 or w.base.distance(Point(p))<3:continue
        for s in (-1,1):
            for i in range(5):
                def stop(j):
                    v=math.pi*.1*j
                    return (*shift(p,a,s*(.37+2.1*(1-cos(v)))),2.23+1.62*sin(v))
                w.bar(stop(i),stop(i+1),.27,.32,'eaeae3','frame',2)
        w.pole(p,.12,2.62,.171,'eaeae3','frame',2)
