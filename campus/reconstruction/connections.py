"""Exterior landings and the raised pedestrian route east of T1.

OSM distinguishes the upper walk, short bridge, descending stair and lower
path. Levels and widths are model estimates. Drawing a single flat surface
for all four leaves the bridge hanging over the lower walk.
"""
from math import atan2,dist
from shapely.geometry import LineString,Point
from .model import shift,parts
from .land import rail,outline
from .facade import WHITE

def landing(w,p,q,width,z,kind='paving'):
    axis=atan2(q[1]-p[1],q[0]-p[0])
    length=dist(p,q)
    start=shift(p,axis,-.28)
    pad=LineString((start,q)).buffer(width/2,cap_style=2)
    w.slab(pad,z-.394,z,'c5bfb2',kind)
    w.access.setdefault('high',[]).append([outline(pad),z])
    w.exclusion.append(pad.buffer(.55))
    w.box(shift(p,axis,length*.5),z-.378,length+.56,width+.08,.165,WHITE,axis,'frame')

def library_links(w,top):
    from .grounds import span
    from .landmarks import stairs
    # Return from the northern stair meets the wide lower reading terrace.
    landing(w,(198.9,-41.1),(195.58,-45.17),9.21,5.14)
    for p in ((193.41,-41.22),(197.01,-39.86)):
        w.pole(p,.076,4.79,.219,'cbc8bf','stone')
    rail(w,(192.2,-40.57),-.365,5.46,5.14,1.09,True)
    # Over the central opening a short return reaches the planted roof.
    landing(w,(129.11,-72.36),(132.83,-76.73),4.66,10.84)
    # The high path follows OSM way 1091010372. Meet the road at grade,
    # leaving the lower service walk under the narrower transverse link.
    path=[(86.22,-86.95),(94.27,-93.87),(120.1,-114.4),(130.66,-122.8),(142.42,-132.12)]
    def level(x,y):
        d=(x-120.1)*.783-(y+114.4)*.622
        return max(.14,3.74+min(0,(d+32)*.276,(20-d)*.411))
    span(w,path,5.43,level,False)
    for x,y in zip(path,path[1:]):
        a=atan2(y[1]-x[1],y[0]-x[0])
        length=dist(x,y)
        for side in (-1,1):
            for j in range(round(length/.97)):
                pitch=length/round(length/.97)
                q=shift(x,a,(j+.5)*pitch,2.62*side)
                if dist(q,(120.1,-114.4))<6.3:continue
                if level(*q)<.65:continue
                rail(w,shift(q,a,-pitch*.5),a,pitch,level(*q),1.09,True)
    # At the junction the rail stops before both turns.
    span(w,[(121.91,-125.55),(119.35,-116.17)],4.11,lambda x,y:3.74)
    landing(w,(121.91,-125.55),(122.02,-126.45),4.63,3.74)
    span(w,[(120.1,-114.4),(126.22,-107.57)],3.8,lambda x,y:3.74)
    landing(w,(125.48,-108.39),(127.55,-106.07),4.37,3.74)
    stairs(w,(132.43,-112.95),(126.22,-107.57),.12,3.74,3.9)
    # Landing terminates at a glazed opening in the return of the library.
    from .facade import Elevation
    f=Elevation(w,(123.37,-104.39),-.686,6.33)
    f.door(3.19,3.74,.083,3.65)
