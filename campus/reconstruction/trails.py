"""Drape the mapped eastern hill paths over the triangulated height field."""
import math
import shapely
from shapely.geometry import Polygon
from .model import shift, parts

# These cross contour lines. Buffering them as flat campus paving previously
# erased the wooded ridge to the east of the library in the lake camera.
TRAILS={1255224521,1255224522,1261834890}

def ground_height(w,x,y):
    u,v,z=w.surface
    i=min(max((x-u[0,0])/32,0.),u.shape[1]-1.0001)
    j=min(max((y-v[0,0])/32,0.),u.shape[0]-1.0001)
    row,col=int(j),int(i)
    tx,ty=i-col,j-row
    a,b=z[row,col],z[row,col+1]
    c,d=z[row+1,col],z[row+1,col+1]
    # The diagonal is SW--NE. Bilinear interpolation can float across a
    # steep saddle, which exposes gaps directly underneath trunks.
    if tx>=ty:return a+(b-a)*tx+(d-b)*ty
    return a+(c-a)*ty+(d-c)*tx

def paths(w):
    from .land import outline
    u,v,z=w.surface
    west,south=u[0,0],v[0,0]
    for identifier,line,width,steps in w.trails:
        w.use('Hill_path')
        base=line.buffer(width/2,quad_segs=3)
        w.exclusion.append(base.buffer(1.16))
        w.access.setdefault("trails",[]).append([outline(base),.253 if steps else .156])
        w.paths.append([[round(x,1),round(y,1)] for x,y in line.coords])
        x,y,X,Y=base.bounds
        shapely.prepare(base)
        pts=[]
        for i in range(int((x-west)/32),int((X-west)/32)+1):
            for j in range(int((y-south)/32),int((Y-south)/32)+1):
                a,b=(west+32*i,south+32*j)
                for c in ((a+32,b),(a,b+32)):
                    tri=Polygon([(a,b),c,(a+32,b+32)])
                    if not base.intersects(tri):continue
                    for p in parts(base.intersection(tri)):
                        result=shapely.constrained_delaunay_triangles(p)
                        xy=shapely.get_coordinates(shapely.orient_polygons(result)).reshape(-1,4,2)
                        pts.extend((x,y,ground_height(w,x,y)+.156) for x,y in xy[:,:3].reshape(-1,2))
        if pts:w.face(pts,'c2bcb1' if steps else '99785a','paving' if steps else 'turf')
        if not steps:continue
        for p,q in zip(line.coords,list(line.coords)[1:]):
            length=math.dist(p,q)
            angle=math.atan2(q[1]-p[1],q[0]-p[0])
            rise=ground_height(w,*q)-ground_height(w,*p)
            if abs(rise)<.163:continue
            for side in (-1,1):
                r,s=(shift(pt,angle,0,side*(width/2-.11)) for pt in (p,q))
                for d in (.63,1.31):
                    w.bar((*r,ground_height(w,*p)+d),(*s,ground_height(w,*q)+d),.072,.072,'6d6255','metal')
                n=max(1,math.ceil(length/1.92))
                for j in range(n):
                    t=j*length/n
                    foot=shift(p,angle,t)
                    h=ground_height(w,*foot)
                    w.pole(shift(r,angle,t),h+.11,h+1.31,.04,'706d63','metal')
            n=max(1,math.ceil(abs(rise)/.157))
            for j in range(n):
                a=length*j/n
                b=length*(j+1)/n
                top=max(ground_height(w,*shift(p,angle,t)) for t in (a,b))+.174
                w.box(shift(p,angle,(a+b)/2),top-.153,b-a+.012,width-.12,.306,
                      'cdc7bc',angle,'stone')
