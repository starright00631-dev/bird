"""Spatially batched, deterministic plants, from trunks to individual fronds."""
import math
import random
from collections import defaultdict
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, Point, box
from scipy.spatial import ConvexHull
from .model import TAU, shift, sin, cos, shade, path_points, parts
from .catalogue import BASE, WAYS, shape

def specimen(form):
    """Reusable templates. Trunk and crown axes are Z-up in the glTF parent."""
    rng=random.Random(8013+sum(ord(v) for v in form))
    triangles=[]
    def tri(a,b,c):
        triangles.extend([a,b,c])
    def quad(a,b,c,d):
        tri(a,b,c)
        tri(c,d,a)
    def ball(q,r,count,rough):
        # Approximately equal-area sampling, perturbed to break the silhouette.
        pts=[]
        for j in range(count):
            angle=2.3999632*j
            z=(j+.5)/count*2-1
            xy=math.sqrt(1-z*z)
            size=rng.uniform(1-rough,1+rough)
            pts.append([q[i]+v*r[i]*size for i,v in enumerate((cos(angle)*xy,sin(angle)*xy,z))])
        pts=np.array(pts)
        hull=ConvexHull(pts)
        for a,b,c in hull.simplices:
            if np.cross(pts[b]-pts[a],pts[c]-pts[a]).dot(pts[a]-q)<0:b,c=c,b
            tri(pts[a],pts[b],pts[c])
    if form in ('oak','evergreen','stand','blossoms'):
        # Four intersecting, inclined leaf fans form each small branch crown.
        # They are fixed in world space. Side and top silhouettes both carry
        # detail as the viewer walks beneath or looks down from a roof.
        def fan(p, width, h, count):
            angle=rng.uniform(0,TAU)
            for j in range(count):
                a=angle+(j+.5)*2.3999632
                tilt=(.04 if j==0 else rng.uniform(.95,1.81))
                across=np.array([cos(a),sin(a),0])*width*.5
                side=np.array([-sin(a)*cos(tilt)*width,cos(a)*cos(tilt)*width,h*sin(tilt)])*.5
                quad(p-across-side,p+across-side,p+across+side,p-across+side)
        if form=='stand':
            for j in range(6):
                a=j*2.3999632
                r=0 if j==0 else rng.uniform(.185,.373)
                d=rng.uniform(.364,.614) if j else .595
                p=np.array([r*cos(a),r*sin(a),rng.uniform(-.125,.15)])
                fan(p,d,d*rng.uniform(.98,1.4),4)
        elif form=='blossoms':
            for j in range(4):
                a=j*2.3999632
                p=np.array([.23*cos(a),.23*sin(a),rng.uniform(-.2,.21)])
                fan(p,.73,.81,3)
        else:
            # A taper towards the top, with small interstices between branches.
            for j in range(21):
                a=j*2.3999632+rng.uniform(-.23,.23)
                z=-.236+j*.0286
                d=(.441-abs(z)*.48)*rng.uniform(.82,1.15)
                r=rng.uniform(.145,.334)*(1-.64*(j/21)**2)
                p=np.array([r*cos(a),r*sin(a),z])
                fan(p,d,d*1.22,3)
            fan(np.array([0.,0.,-.025]),.64,.84,4)
    elif form=='flower':
        ball((0,0,.047),(.384,.37,.44),23,.17)
        for j in range(4):
            a=TAU*j*.381966
            d=rng.uniform(.211,.285)
            z=.16 if j%3==0 else rng.uniform(-.195,.058)
            r=rng.uniform(.204,.291)
            ball((d*cos(a),d*sin(a),z),(r,r,r*1.16),12,.24)
    elif form in ('bush','rock','cluster'):
        ball((0,0,0),(.51,.53,.51),23 if form=='bush' else 17,.195)
    elif form in ('sprig','limbs'):
        # Aligned woody branches and non-billboard leaf sprays. The same seed
        # places the stem of each spray on the end of its supporting limb.
        r=random.Random(817)
        def stick(a,b,size):
            if form!='limbs':return
            across=np.cross(b-a,[0,0,1])
            across*=size/max(.0001,np.linalg.norm(across))
            vert=np.cross(b-a,across)
            vert*=size/max(.0001,np.linalg.norm(vert))
            for x,y in ((across,vert),(vert,-across),(-across,-vert),(-vert,across)):
                quad(a+x,b+x*.62,b+y*.62,a+y)
        for j in range(13):
            a=j*2.399963+r.uniform(-.28,.28)
            k=j/12
            axis=np.array([cos(a),sin(a),0])
            up=np.array([0.,0.,1.])
            root=up*(-.48+k*.49)
            elbow=axis*r.uniform(.11,.21)*(.98-.41*k)+up*(-.17+k*.38)
            stick(root,elbow,.012)
            for s in range(3):
                b=a+(s-1)*.92+r.uniform(-.22,.22)
                end=elbow+np.array([cos(b),sin(b),0])*r.uniform(.097,.19)*(1.06-.45*k)
                end[2]+=r.uniform(-.072,.089)+.09*k
                stick(elbow,end,.0062)
                for i in range(5):
                    c=b+(i-2)*.697+r.uniform(-.31,.31)
                    radial=np.array([cos(c),sin(c),0])
                    across=np.array([-sin(c),cos(c),0])
                    elev=r.uniform(-.49,.86)+k*.54
                    d=r.uniform(.146,.272)
                    tip=end+d*(cos(elev)*radial+sin(elev)*up)
                    offset=r.uniform(-1.39,1.39)
                    normal=-radial*sin(elev)+up*cos(elev)
                    x=d*r.uniform(.37,.57)*(across*cos(offset)+normal*sin(offset))
                    if form=='sprig':quad(end-x,end+x,tip+x,tip-x)
    elif form in ('palm','pinne'):
        for j in range(19):
            a=j*2.3999632
            tip=(j+.5)/19
            length=.384+.131*tip
            def spine(t):
                xy=length*t*(.58+.5*tip)
                return np.array([cos(a)*xy,sin(a)*xy,.024+t*(.54-.41*tip)-t*t*(.16+.42*tip)])
            across=np.array([-sin(a),cos(a),0])
            for k in range(10):
                t=k/10
                q,s=spine(t),spine(t+.1)
                dx=across*(.005+.033*sin(t*math.pi))
                if form=='palm':
                    quad(q-dx,q+dx,s+dx*.89,s-dx*.89)
                else:
                    for side in (-1,1):
                        for m in range(2):
                            f=t+.043*m
                            b=spine(f)
                            end=b+across*(.026+.071*sin(math.pi*f))*side+(s-q)*.86
                            end[2]-=.028+.035*t
                            tri(b,spine(f+.041),end)
    elif form=='lily':
        # Broad lance-shaped leaves above a compact basal rosette.
        for j in range(13):
            a=j*2.399963
            z=rng.uniform(.53,.99)
            side=np.array([-sin(a),cos(a),0])
            axis=np.array([cos(a),sin(a),0])
            reach=rng.uniform(.24,.57)
            old=None
            for i in range(6):
                t=i/5
                v=axis*reach*(.29*t+.71*t*t)+np.array([0,0,-.5+z*t*(1.61-.68*t)])
                width=side*(.053*sin(math.pi*t)**.67+.0014)
                if old is not None:
                    left,right=old
                    quad(left,right,v+width,v-width)
                old=v-width,v+width
    elif form=='grass':
        # A patch of long grass. Spread both roots and tips on the ground
        # so the blades interlock instead of forming isolated conical tufts.
        for i in range(24):
            a=rng.uniform(0,TAU)
            d=.48*math.sqrt(rng.random())
            root=np.array([sin(a)*d,cos(a)*d,-.54])
            tip=root+[.094+rng.uniform(-.12,.106),rng.uniform(-.11,.18),rng.uniform(.64,1.08)]
            side=np.array([cos(a),-sin(a),0])*rng.uniform(.016,.036)
            tri(root-side,root+side,tip)
    elif form=='tuft':
        for j in range(21):
            a=j*2.3999632
            xy=rng.uniform(.17,.48)
            p=np.array([cos(a)*xy,sin(a)*xy,rng.uniform(.11,.5)])
            center=(0,0,-.5)
            u=np.array([-sin(a),cos(a),0])*.051
            q=p*.62+np.array([0,0,-.038])
            tri(center,q-u,q+u)
            tri(q-u,p,q+u)
    else:raise KeyError(form)
    return np.array(triangles)

from .trails import ground_height

def tree(w,p,h,base=.02,style='broad',group=None):
    rng=w.rng
    a=rng.uniform(0,TAU)
    x,y=p
    w.use(group or f'Grove_{math.floor(x/155)}_{math.floor(y/155)}')
    palm=style=='palm'
    thin=style=='slim'
    blossom=style=='blossom'
    width=h*(.62 if palm else .41 if thin else .76)*rng.uniform(.81,1.08)
    depth=width*rng.uniform(.78,1.14)
    z=h*(.81 if palm else .65 if thin else .671)
    foliage=h*(.58 if palm else .78 if thin else .673)
    trunk=width*(.029 if palm else .032 if thin else .022)
    bark=rng.choice(('6c5542','846f56','786e5e','675849','5c5145'))
    green=rng.choice(('64914d','3c7036','619a4f','55863c','42743a','68803a','6f9742','527d43','85a94e','609035'))
    if thin:green=rng.choice(('4e783e','497a42','699240','316338'))
    if palm:green=rng.choice(('5e8835','487c37','477b36'))
    # The design presents an open lawn along the main approach to the
    # north library. Keep its entrances and amphitheatre visible.
    if 1494 < y < 1578 and abs(x+158+(y-1494)*.5) < 5+(y-1494)*.25 and not blossom:return
    w.pole(p,base-.22,base+z,trunk,bark,'bark')
    if palm:
        w.pole(p,base+z-.83,base+z+.074,trunk*1.32,'7e844c','bark')
        for j in range(1,round(z/.38)):
            w.pole(p,base+j*.38,base+j*.38+.031,trunk*1.15,'685944','bark',1)
        for form,lod in [('palm',0),('pinne',2)]:
            w.item(form,p,base+z,width,depth,foliage,green,a,'palm',lod)
    else:
        w.item('limbs',p,base+z,width,depth,foliage,bark,a,'bark',2)
        w.item('oak' if not thin else 'evergreen',p,base+z,width*.935,depth*.935,foliage*.941,green,a,'leaves')
        w.item('sprig',p,base+z,width,depth,foliage,green,a,'sprays',2)
        if blossom:
            for k in range(8):
                pt=shift(p,a+k*2.4,width*rng.uniform(.21,.36))
                w.item('blossoms',pt,base+z+rng.uniform(-.05,.32)*foliage,width*.317,depth*.297,foliage*.29,
                       rng.choice(('e28196','df86a9','d56288','ef9cb3')),a+k,'leaves',2)
    w.trees.append([round(x,2),round(y,2),round(base,2),round(h,1),round(width,1),style])

def shrub(w,p,h,b,col,form='bush',width=None,lod=2):
    a=w.rng.uniform(0,TAU)
    leaves=form in ('bush','flower')
    w.item('blossoms' if leaves else form,p,b+h*.43,width or h*1.36,width or h*1.17,h,
            shade(col,w.rng.uniform(.89,1.14)),a,'leaves' if leaves else 'foliage',lod)

def garden(w):
    # Avoid roads, open water, parapets, sports surfaces, planted beds and
    # building aprons before spacing actual tree centres.
    rng=w.rng
    occupied=shapely.union_all([w.base.buffer(3.22,quad_segs=2),w.villas.buffer(1.8,quad_segs=2),
                        w.courts.buffer(5.6,quad_segs=2),w.lakes.buffer(1.1,quad_segs=2),
                        w.canopy.buffer(.92,quad_segs=2),*w.exclusion]).simplify(.094)
    occupied=shapely.union_all([occupied,Polygon([(163,-112),(181,-121),(211,-87),(217,-54),(184,-46)])])
    paths=shapely.union_all([w.roads.buffer(.83,quad_segs=2),w.paving.buffer(.32,quad_segs=2)])
    for g in (occupied,paths,w.lakes,w.base):shapely.prepare(g)
    w.tree_exclusion=occupied
    main_seen=defaultdict(list)
    def place(q,h,style='broad',margin=1,allow_paving=False,allow_lawn=False):
        x,y=q
        if not(-790<x<528 and -470<y<1856):return False
        if shapely.contains_xy(occupied,x,y):return False
        if not allow_paving and shapely.contains_xy(paths,x,y):return False
        if not allow_lawn and math.dist(q,(-359,870))<41:return False
        if -219<x<392 and -307<y<271:
            if 251<x<359 and -95<y<-30 and not allow_lawn:return False
            if 60<x<176 and -271<y<-140 and abs((y+263)*.66-(x-80)*.75)<10:return False
        i,j=math.floor(x/10),math.floor(y/10)
        nearest=margin*h*(.196 if style=='palm' else .33)
        for m in range(i-1,i+2):
            for n in range(j-1,j+2):
                if any(math.dist(q,r)<nearest+rad for r,rad in main_seen.get((m,n),())):return False
        main_seen[i,j].append((q,nearest))
        tree(w,q,h,base=max(-.018,float(ground_height(w,x,y))),style=style)
        return True
    # Keep the approach and deep planting bed in front of T1 clear of trunks.
    feature=Polygon([shift((73.73,-148.23),.0994,x,y)
                  for x,y in ((-9,-22),(32,-22),(32,1),(-9,1))])
    clock_walk=LineString([(12.36,37.834),(5.26,38.67)]).buffer(1.51)
    occupied=shapely.union_all([feature,occupied,Point(70.22,-256.5).buffer(7.84),clock_walk])
    shapely.prepare(occupied)
    w.use('T1_garden')
    for start,n in [(2.1,18),(21.18,12)]:
        for j in range(n*4):
            for i in range(3):
                pt=shift((73.73,-148.23),.0994,start+j*.227,-7.16-.32*i+rng.uniform(-.23,.23))
                shrub(w,pt,rng.uniform(.77,1.46),.094,rng.choice(('71933c','578627','6ca42b','46862e','a5c84e')),
                      'lily',rng.uniform(.54,.92),2)
    # Palms, flowering trees and the low lakeside bank have distinct profiles
    # in the island and boardwalk photographs.
    for x,y,h in [(311,-84,10.8),(314,-80,8.6),(317,-87,11.41),(309,-76,7.4),(321,-71,9.4),
                  (291,-43,8.8),(325,-55,12.7),(330,-51,10.23),(302,-56,7.38),
                  (279,-16,8.92),(319,-12,8.3),(353,-100,9.7),(363,-108,8.7),(373,-103,9.07),
                  (177,-120.8,8.32),(165,-130,9.1),(295,-93,7.1)]:
        place((x,y),h,'palm',.81,True,True)
    for j in range(37):
        q=rng.uniform(298,352),rng.uniform(-75,-19)
        place(q,rng.uniform(5,11),'slim' if j%3==0 else 'broad',.89,False,True)
    for q in [(296,-65),(298,-69)]:
        place(q,rng.uniform(3.1,6.3),'broad',.82,False,True)
    for typ,p,b,h in w.streetProps:
        if typ=='tree' and not clock_walk.contains(Point(p)):tree(w,p,h,b)
    for j in range(45):
        a=(j+.5)*TAU/45
        pt=shift((-359.83,870.97),a,rng.uniform(45,53))
        place(pt,rng.uniform(4.8,7.36),'slim' if j%4 else 'broad',.86,False,True)
    # Distinct planted rows along known streets and narrower lanes.
    for i,line,d in w.streets:
        if line.length>5200 or line.length<11:continue
        for side in (-1,1):
            for q,a in path_points(line,8.4 if d>9 else 9.5,3):
                pos=shift(q,a,0,side*(d/2+(3.98 if d>9 else 1.91)))
                if rng.random()<.114:continue
                choice=rng.random()
                h=rng.uniform(6.3,9.81) if d>=9 else rng.uniform(4.8,8.54)
                place(pos,h,'blossom' if choice<.068 else 'slim' if choice<.24 else 'broad')
    for i,line,d in w.walks:
        if line.length<7 or line.length>1000:continue
        for p,a in path_points(line,11.9,3.5):
            q=shift(p,a,0,rng.choice([-1,1])*(d*.5+2.06))
            if rng.random()<.2:continue
            place(q,rng.uniform(4.3,7.63),rng.choice(('slim','broad','broad','broad','blossom')))
    for k,(_,info,p) in w.sites.items():
        if k.startswith('N-'):continue
        for ring in parts(p.buffer(6.8,quad_segs=2)):
            for q,a in path_points(LineString(ring.exterior.coords),9.1,.75):
                if rng.random()<.67:
                    place(q,rng.uniform(4.7,8.26),rng.choice(('broad','broad','slim','blossom')))
    for bounds,n in [((-199,-149,141,195),172),((-510,711,-211,1115),199),
                     ((-231,674,-15,848),92),((28,-245,425,214),151),((-490,1143,-86,1631),212)]:
        x,y,r,t=bounds
        for j in range(n):
            place((rng.uniform(x,r),rng.uniform(y,t)),rng.uniform(4.62,8.86),
                  'slim' if j%3==0 else 'broad')
    # The long grass and three planted berms on the island.
    w.use('Lake_planting')
    for site in [(320,-43,11),(335,-39,6),(339,-55,7)]:
        x,y,rad=site
        for i in range(38):
            pt=shift((x,y),rng.uniform(0,TAU),rng.uniform(rad*.22,rad))
            if shapely.contains_xy(occupied,*pt):continue
            shrub(w,pt,rng.uniform(.48,1.56),.08,rng.choice(('719143','8aa24e','673f37','56702d')))
    lake=next(parts(shape(BASE['waters'][0]['rings'])))
    for j,pt in enumerate(path_points(LineString(lake.interiors[0].coords),1.61,1)):
        p,a=pt
        pos=shift(p,a,0,-1.28)
        if shapely.contains_xy(occupied,*pos):continue
        shrub(w,pos,rng.uniform(.33,.77),.1,'809649','tuft')
    w.use('Borders')
    for p,a,l,d,base,color,flowers in w.beds:
        for i in range(max(2,round(l/.64))):
            q=shift(p,a,-l/2+.394+(i+.47)*(l-.77)/max(2,round(l/.64)),rng.uniform(-.31,.31)*d)
            shrub(w,q,rng.uniform(.22,.43),base,color,width=.73)
            if flowers:
                for j in range(11):
                    pos=shift(q,a,rng.uniform(-.312,.308),rng.uniform(-.37,.37))
                    shrub(w,pos,rng.uniform(.11,.23),base+.199,rng.choice(('bd477c','f686b4','ba4186','edd7ac')),'flower',.164,1)

def forest(w):
    """Lower-cost canopy outside the populated areas, following the DSM."""
    rng=w.rng
    homes=shapely.union_all([w.base,w.villas]).buffer(8.9,quad_segs=2)
    zones=shapely.union_all([w.courts.buffer(8),w.lakes.buffer(7),homes,
                              Polygon([(-243,-116),(71,-292),(293,-261),(406,-206),
                                       (426,34),(312,156),(192,183),(-21,215),(-221,125)]),
                              Point(-359,871).buffer(155),
                              box(-479,1169,-145,1674),box(-179,636,-15,861),
                              box(-532,768,-462,865),box(397,-104,454,-41),
                              box(224,119,305,178),box(145,-295,249,-185)])
    omit=shapely.union_all([w.tree_exclusion,*[l.buffer(6.12) for _,l,_,_ in w.trails],w.roads.buffer(6.25),w.paving.buffer(3.12),zones])
    shapely.prepare(omit)
    colors=('557242','39643f','486e3d','4f7547','486942','658443','54804c','3c673d','335e35')
    # Subcanopies reflect the smaller trees on these humid hillsides.
    # Jitter and patchy margins keep planted edges distinct from wild scrub.
    from scipy.ndimage import gaussian_filter
    fields=np.random.default_rng(7801).normal(size=(353,253))
    edges=gaussian_filter(fields,3.1)*11
    for j,y in enumerate(range(-826,2317,9)):
        for i,x in enumerate(range(-1190,1060,9)):
            u=x+rng.uniform(-4.37,4.37)
            v=y+rng.uniform(-4.37,4.37)
            if shapely.contains_xy(omit,u,v):continue
            h=ground_height(w,u,v)
            woods=h>5 or (328<u<660 and -215<v<250) or (116<v<623 and -227<u<448)
            boundary=min(u+1190,1060-u,v+826,2317-v)
            prob=min(.987,(.92 if woods else .71)+.19*edges[j,i])*min(1.,boundary/230)
            if rng.random()>prob:continue
            w.use(f'Wood_{math.floor(u/251)}_{math.floor(v/251)}')
            l=rng.uniform(11.4,17.24) if woods else rng.uniform(9.7,15.98)
            rise=rng.uniform(.77,1.13) if woods else rng.uniform(.57,.89)
            w.item('stand',(u,v),h+l*rise*.348,l,l*rng.uniform(.8,1.24),l*rise,rng.choice(colors),rng.uniform(0,TAU),'forest',3)
