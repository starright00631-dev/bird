"""Small public-facing and context volumes outside the previous building list."""
from math import cos, sin
from shapely.geometry import Point
from .model import edges, shift
from .facade import Elevation, METAL, WHITE

def auxiliary(w,p,t,n,role):
    # The map places the slim tower next to the offices. No interiors or
    # unsupported use designation. Distinguish it from another classroom.
    if role=='shaft':
        w.slab(p,0,t,'b4b6b1','stone')
        for q,a,l in edges(p):
            f=Elevation(w,q,a,l)
            f.band(.95,.078,1.9,.17,'65676b','stone')
            for side in (.26,l-.26):
                f.box(side,t/2,.094,.16,t,.21,WHITE,'frame')
            for j in range(10):
                f.band(j*3.88+2.9,.019,.064,.043,'666966','metal',1)
            for j in range(14):
                f.box(l/2,t-2.23+.125*j,.17,l-.97,.067,.34,'545962','metal')
            f.band(t-.13,.22,.26,.46,WHITE,'frame')
        return
    house=role=='house'
    shops=role=='frontage'
    w.slab(p,-.11,t,'dcc49f' if house else 'dad8cb','brick' if house else 'stone')
    w.slab(p.buffer(.37,join_style=2),t-.24,t+.028,WHITE,'frame')
    w.slab(p.buffer(-.13,join_style=2),t+.028,t+.064,'999b93','roof')
    w.rim(p,t,t+.36,.185,'d2cfc3','stone')
    for q,a,l in edges(p.simplify(.04)):
        if l<3:continue
        f=Elevation(w,q,a,l)
        mid=Point(f.at(l*.5,.39))
        if w.base.contains(mid):continue
        f.band(.34,.078,.66,.161,'908d84','stone')
        if shops and l>=12.4:
            # Narrow tenant bays with separately framed glass doors, a sun
            # shade and removable signs along the lane facing the residences.
            north=w.key=='V24-S'
            count=max(2,round(l/6.94))
            fronts=cos(a)>.7 if north else sin(a)<-.5
            named=[]
            if fronts:
                if north and mid.x>-121:
                    named=['塔斯汀中国汉堡','茶作','常来·港记冰室']
                if not north:named=['一点点']
            pitch=(l-.42)/count
            f.band(3.71,.43,.169,1.33,WHITE,'frame')
            f.band(3.56,.54,.106,1.22,'7c7262','timber')
            f.band(.083,.71,.165,1.7,'b7b4a9','stone')
            for j in range(count):
                x=.21+pitch*(j+.5)
                color=('a4432f','83714e','366a59','4d6071')[j%4]
                f.glass(x,1.62,.082,pitch-.26,2.93,4,'355663',.061,True)
                f.box(x,3.27,.24,pitch-.075,.57,.3,color,'surface')
                if j<len(named):
                    label=named[j]
                    f.sign(label,3.27,.405,min(pitch*.81,.46*len(label)),.425,WHITE,x)
                else:
                    f.box(x,3.2,.398,pitch-.97,.062,.034,WHITE,'metal',1)
                for s in (-1,1):
                    f.box(x+s*.146,1.24,.24,.043,.72,.061,'c4c4b1','metal',1)
                    f.box(x+s*pitch*.47,1.57,.2,.168,3.14,.43,'d5ccc1','stone')
                    f.box(x+s*pitch*.31,3.475,.84,.35,.043,.074,'ffe6b1','lamp',1)
            continue
        if l>9 and role=='annex' and sin(a)>.2:
            f.door(l*.5,.025,.12,3.21)
            for s in (-1,1):
                x=l/2+s*l*.31
                for j in range(14):
                    f.box(x,1.16+.156*j,.143,l*.23,.09,.29,METAL,'metal')
            continue
        pitch=l/max(1,round(l/3.3))
        for floor in range(n):
            z=t*(floor+.54)/n
            f.band((floor+1)*t/n-.21,.14,.19,.32,WHITE,'frame')
            for j in range(round(l/pitch)):
                x=(j+.5)*pitch
                f.glass(x,z,.095,pitch*.64,1.78,2,'537586',.081,True)
                f.box(x,z-.93,.147,pitch*.69,.09,.34,WHITE,'stone')
                f.box(x,z+1.02,.29,pitch*.71,.124,.63,WHITE,'frame')
