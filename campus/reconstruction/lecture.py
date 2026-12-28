"""The teaching courts between the library and Bo Ya Town.

T7 is visible from the houses across the road. The line of lecture rooms
and the matching open corridors at T6 can be read in the same photograph.
Repetition at T5 and hidden details on all three wings are inferred.
"""
from math import sin,cos,atan2,hypot,pi
from random import Random

from shapely.geometry import LineString, Point, Polygon
from .model import shift,edges,parts,shade
from .facade import Elevation,WHITE,TRIM,METAL
from .land import rail,outline
from .landmarks import stairs
from .lake_wing import awning_light

WINGS=('T5','T6','T7')
FLOORS=(.13,3.39,6.635,10.054,13.584,17.114,20.644)
ACCENTS={'T5':'cd663a','T6':'d3ad19','T7':'ca552e','T8':'e3bc1d'}
GLAZE='456576'
CASE='514e4f'
CHROME='b5b5b1'
TILE='d8ad68'


def folding_screen(w,p,a,l,rise,run):
    """A large and a small set of individual vertical blades over the entrance."""
    def pt(x,u,h=0):
        return *shift(p,a,x,u*run),.31+u*rise+h
    # Short group then long group separated by a deep slot in the frame.
    # Group sizes follow the interrupted pattern at the top of the photograph.
    groups=((5,7,5,10),(5,7,5,10,5,7,5,10,5,7,5,10,5))
    for start,end,cluster in ((.1,l*.228,groups[0]),(l*.298,l-.09,groups[1])):
        space=.269
        pitch=(end-start-.31-space*(len(cluster)-1))/sum(cluster)
        x=start+.155
        for j,num in enumerate(cluster):
            width=num*pitch
            center=x+width/2
            # The recessed spine holds the fine louvres when seen at a distance.
            w.bar(pt(center,.013,.087),pt(center,.989,.087),width-.047,.088,'b46534','timber')
            for i in range(num):
                u=x+(i+.5)*pitch
                tone=('f5b779','fac17e','efb870')[(i+j)%3]
                w.bar(pt(u,.009,.194),pt(u,.984,.194),pitch*.68,.143,tone,'timber',1)
            x+=width+space
        for j in range(8):
            x=start+(end-start)/2
            w.box(pt(x,(j+.36)/8,-.155)[:2],pt(x,(j+.36)/8,-.155)[2],
                  end-start+.186,.102,.119,'b3b6b2',a,'metal')
        for x in (start,end):
            w.bar(pt(x,.015,-.318),pt(x,.984,-.318),.355,.512,'e9ebe8','frame')
            w.pole(pt(x,.953)[:2],.143,rise-.282,.134,'c8c8c3','frame')
        # Curved white upper lip, tangent to the pitched frame and the flat roof.
        angle=atan2(rise,run)
        radius=1.224
        def lip(v):
            u=run-.168+radius*(sin(angle)-sin(v))
            h=rise-.169+radius*(cos(v)-cos(angle))
            return *shift(p,a,(start+end)*.5,u),h
        for i in range(10):
            w.bar(lip(angle*i/10),lip(angle*(i+1)/10),end-start+.435,.279,'ebece9','frame')
        pt0=lip(0)
        w.box(shift(pt0,a,0,.46),pt0[2],end-start+.44,1.29,.265,'ebebe9',a,'frame')
        num=max(4,round((end-start)/.837))
        for j in range(1,num):
            x=start+(end-start)*j/num
            for i in range(4):
                def seam(v):
                    q=lip(angle*v/4)
                    return *shift(q,a,x-(start+end)*.5,-.143*sin(angle*v/4)),q[2]+.143*cos(angle*v/4)
                w.bar(seam(i),seam(i+1),.014,.015,'aaa8a5','metal',1)
    # Planters line the lower sill. Use one pot per group, with small pink flowers.
    from .trees import shrub
    rng=Random(int(l*317))
    for j in range(17):
        q=shift(p,a,(j+.5)*l/17,-.34)
        w.box(q,.285,l/17-.118,.521,.374,'76716c',a,'stone')
        w.box(q,.473,l/17-.046,.582,.086,'96958a',a,'stone')
        shrub(w,q,.468,.479,'4d732c','bush',.936,1)
        for _ in range(4):
            off=shift(q,a,rng.uniform(-.37,.37),rng.uniform(-.224,.238))
            w.item('blossoms',off,rng.uniform(.74,.922),.134,.129,.118,rng.choice(('b45b6d','d96267','e0afbc')),a,'leaves',1)


def hall_side(f,western):
    """Dark courses under two horizontal banks of silver-headed window lights."""
    l=f.l
    f.band(4.704,.062,9.417,.195,CASE,'slate')
    for k,(z,h) in enumerate(((2.027,1.994),(6.922,2.549))):
        n=max(4,round((l-2.37)/.978))
        step=(l-2.37)/n
        breaks=(4,10,16) if western else (4,11,17)
        for j in range(n):
            q=1.131+step*(j+.5)
            if (j>=n-2 or j in breaks or k==0 and western and 5<=j<=8):
                if western and k==0 and j==7:
                    f.glass(q-step*.436,1.559,.175,step*2.638,2.773,3,'28454e',.086,True)
                    f.box(q-step*.47,2.88,.36,step*3.36,.133,.723,CHROME,'metal')
                continue
            f.glass(q,z,.215,step+.007,h,1,'3a5662',.067)
            f.box(q,z+.221,.277,step,.074,.101,METAL,'metal',1)
            f.box(q,z+h*.253,.238,step-.073,h*.432,.123,'b4b6b2' if (j+2*k)%4 else '858d90','screen')
            if j in (1,9,14):awning_light(f,q,z-h*.179,.254,step-.082,h*.454)
        for j in breaks:
            if j>=n-2 or k==0:continue
            f.box(1.13+step*(j+.392),z,.489,.409,h+.318,1.007,WHITE,'frame')
        if k==1:
            f.box(l*.495,8.379,.626,l-1.912,.226,1.27,WHITE,'frame')
    f.band(9.421,.742,.48,1.455,'e8e7df','frame')
    for i in range(5):
        f.band(9.241+i*.091,1.476,.018,.038,'bdbab5','metal',1)
    for x in (1.098,l-1.318):
        f.box(x,4.49,.264,.092,8.888,.108,'4a4542','metal',1)


def lecture_stair(w,p,a,l):
    """Stair, landing, rising walk and the upper junction with the gallery."""
    from .grounds import span
    depth=2.394
    def at(u,offset=0):
        return shift(p,a,u,-1.326+offset)
    def slab(left,right,z):
        g=Polygon([at(u,d) for u,d in [(left,-depth/2),(right,-depth/2),(right,depth/2),(left,depth/2)]])
        w.slab(g,z-.348,z,'d9d7cd','paving')
        w.access.setdefault('high',[]).append([outline(g),z])
        w.exclusion.append(g)
        rail(w,at(left,-depth/2),a,right-left,z,1.023,True)
        w.box(at((left+right)/2,-depth/2),z-.096,right-left,.173,.452,WHITE,a,'frame')
    base,first,second=FLOORS[:3]
    start,mid,end=9.151,16.443,18.651
    stairs(w,at(start),at(mid),base,first,depth,False,floating=True)
    side=-depth*.5+.066
    w.bar((*at(start,side),base+.541),(*at(mid,side),first+.541),.05,.929,'608890','balustrade')
    w.bar((*at(start,side),base+1.033),(*at(mid,side),first+1.033),.073,.065,'797a77','metal')
    w.bar((*at(start,side),base-.076),(*at(mid,side),first-.076),.196,.389,WHITE,'frame')
    for j in range(7):
        w.pole(at(start+(mid-start)*j/6,side),base+(first-base)*j/6,base+(first-base)*j/6+1.01,.028,'818788','metal',1)
    slab(mid,end,first)
    top=l-10.531
    def level(x,y):
        u=cos(a)*(x-p[0])+sin(a)*(y-p[1])
        return first+(second-first)*(u-end)/(top-end)
    span(w,[at(end),at(top)],depth,level,pillars=False)
    slab(top,l-.24,second)
    # A second ramp begins at the gallery level over the landing.
    x0,x1=at(end),at(top)
    w.bar((*x0,first+3.016),(*x1,second+3.016),depth,.397,'f0efe9','frame')
    for j in range(2):
        x0,x1=at(end,side),at(top,side)
        z=3.833 if j==0 else 4.238
        w.bar((*x0,first+z),(*x1,second+z),.054,.84 if j==0 else .061,'739699' if j==0 else '777d7e','balustrade' if j==0 else 'metal')
    for x,t in ((mid+.39,first),(top-.174,second),(l-5.04,second)):
        w.box(at(x,.883),t*.5,.343,.389,t,WHITE,a,'frame')
        w.box(at(x,.918),t+1.582,.273,.315,3.118,WHITE,a,'frame')
    slab(top,l-.24,FLOORS[3])
    slab(mid,end,second)
    rail(w,at(mid,side),a+pi/2,depth,second,1.041,True)
    rail(w,at(top,side),a+pi/2,depth,FLOORS[3],1.041,True)

def hall(w,p,t):
    """Split off the triangular volume under the sloping screen."""
    q,a,l=next(v for v in edges(p) if 16<v[2]<20 and cos(v[1])<-.78)
    def uv(x,y):
        return shift(q,a,x,y)
    run=7.748
    solid=next(parts(p.intersection(Polygon([uv(x,y) for x,y in
             ((-8,run),(l+8,run),(l+8,62),(-8,62))]))))
    w.slab(solid,.043,t,CASE,'slate')
    w.slab(solid.buffer(-.064),t,t+.052,'897e70','roof')
    w.rim(solid.buffer(.093,join_style=2),t-.244,t+.248,.235,'e0ded4','frame')
    w.slab(p.difference(solid),.03,.284,'a9a7a2','stone')
    # The two roof lights and their perimeter leaf screens.
    for u in (3.63,12.063):
        c=uv(u,17.891)
        if not solid.contains(Point(c).buffer(3.389)):continue
        w.box(c,t+.171,4.531,4.57,.296,'bab8b0',a,'stone')
        for j in (-1,0,1):
            r=shift(c,a,j*1.397)
            w.box(r,t+.369,1.311,4.379,.146,'627275',a,'glass')
            w.box(shift(r,a,.679),t+.434,.064,4.448,.077,'cbcbc8',a,'metal')
        for j in range(4):
            w.box(shift(c,a,0,1.452*(j-1.5)),t+.473,4.314,.057,.049,'babcb8',a,'metal')
    for start,angle,length in edges(solid):
        f=Elevation(w,start,angle,length)
        if length>30:
            # North-west face connects to the long corridor.
            lecture_stair(w,uv(l,0),angle,length+run)
            hall_side(f,True)
            # At the back wall the lecture rooms meet the classroom gallery.
            for i in range(2):
                s=4.19+4.3*i
                f.sign(w.key,s,.339,1.047,.402,'eeeae3',min(length*.87,13.116))
        elif abs(sin(angle-a))>.891:
            hall_side(f,False)
        elif cos(angle-a)>.75:
            f.band(4.694,.153,9.332,.238,'282f35','slate')
            for k in range(2):
                f.glass(length*.5,2.341+4.18*k,.331,length-.82,3.44,17,'324455',.087,True)
            for j in range(5):
                f.box(j*(length-.38)/4+.19,4.722,.572,.33,9.386,1.16,'565753','frame')
            f.door(l*.6,.243,.517,4.375)
    # Keep the continuous outline as an obstacle at the sunshade sill.
    folding_screen(w,q,a,l,t-.511,run)
    for sign,x in ((1,.126),(-1,l-.129)):
        w.box(uv(x,run*.547),.228,.159,run*.927,.233,'767672',a,'stone')
        rail(w,uv(x,1.7),a+pi/2,run-2.14,.342,1.174,True)
        w.box(uv(x-sign*.71,3.978),.689,1.138,2.288,1.064,'586571',a,'screen')
        for j in range(4):
            w.box(uv(x-sign*.702,3.978),.241+j*.274,1.184,2.321,.035,'4b4f55',a,'metal',1)


def rear_band(f,t):
    """Openable strips with four stepped white returns on the north side."""
    n=36
    l=f.l
    step=(l-1.142)/n
    f.band((t+6.31)/2,.097,t-6.31,.244,TILE,'brick')
    f.band(3.124,.115,6.289,.248,'a7a7a3','stone')
    for k in range(2):
        f.glass(l*.5,1.635+3.225*k,.321,l-.526,2.75,16,GLAZE,.085,True)
    for j in range(6):
        f.box(.25+(l-.5)*j/5,3.214,.785,.47,6.428,1.64,WHITE,'frame')
    for i,(z,split) in enumerate(((18.274,18),(14.831,9),(11.242,9),(7.794,25))):
        for j in range(n):
            extra=.424 if j<split and i<3 or j>=split and i==3 else 0
            h=1.219+extra
            x=.428+(j+.5)*step
            f.glass(x,z-extra*.5,.247,step,h,1,'496c7c',.048)
            f.box(x,z+.608,.309,step,.043,.09,'3d4141','metal',1)
            f.box(x,z-.622-extra,.371,step,.077,.422,'56514b','metal')
            if j in (1,3,16,17,29,31) or (i*4+j)%13==0:
                f.box(x,z+.257,.307,step,.049,.083,'444a4e','metal',1)
                if j>=15 or i in (1,2):awning_light(f,x,z-.157-extra*.5,.33,step-.068,h-.444)
        length=((n-split) if i<3 else split)*step
        start=.428+split*step
        f.box(start+length*(.5 if i<3 else -.5),z+.699,.593,length+.309,.243,.793,WHITE,'frame')
        f.box(start,z-.115,.594,.327,1.759,.818,WHITE,'frame')
    f.band(t+.026,.287,.186,.74,'e2e0d5','frame')


def classroom(f):
    """Layered public galleries with transom lights and paired classroom doors."""
    l=f.l
    accent=ACCENTS[f.w.key]
    count=max(2,round((l-2.668)/15.817))
    step=(l-2.668)/count
    f.band(10.64,.027,21.184,.119,'e6e1d1','stone')
    # Take the railing out where the stair returns to the gallery or a
    # cross-building deck meets it. Both surfaces remain walkable.
    wing=next(r[0] for r in f.w.sites[f.w.key][0] if r[-1]=='overhang_wing')
    hall=next(r[0] for r in f.w.sites[f.w.key][0] if r[-1]=='main_wing' and r[2]<11)
    occupied=wing.buffer(.23).union(hall.buffer(3.325))
    boundary=LineString([f.at(0,2.864),f.at(l,2.864)])
    clear=boundary.difference(occupied)
    walk=Polygon([f.at(x,d) for x,d in ((0,0),(l,0),(l,2.98),(0,2.98))])
    for k,(floor,top) in enumerate(zip(FLOORS,FLOORS[1:])):
        h=top-floor
        z=floor+h*.5
        f.band(floor-.138,1.429,.336,2.987,'e1ded6','stone')
        f.band(floor-.035,2.936,.435,.138,WHITE,'frame')
        for i in range(4):
            f.band(floor-.184+i*.102,3.008,.012,.026,'c1bdb6','metal',1)
        if k==0:
            f.glass(l*.506,1.657,.164,l-.997,2.748,round(l/1.224),'293e49',.068,True)
            f.door(l*.712,.112,.37,4.646)
            f.sign(f.w.key+'  教学楼',3.032,1.421,4.211,.511,'ece8df',l*.712)
        else:
            if k<=3:
                f.w.access.setdefault('high',[]).append([outline(walk),floor])
                for line in (clear.geoms if clear.geom_type=='MultiLineString' else [clear]):
                    if line.length>.118:rail(f.w,line.coords[0],f.a,line.length,floor+.144,1.035,True)
            else:
                rail(f.w,f.at(0,2.863),f.a,l,floor+.144,1.035,True)
            f.box(1.945,z,.133,1.689,h,.086,'af3941','stone')
            f.box(2.91,z,.2,.137,h,.223,'bdc0bb','metal')
            for j in range(count):
                x=2.668+(j+.5)*step
                width=step*(.531 if j%2==0 else .365)
                dx=step*(.123 if j%2==0 else -.077)
                f.box(x+dx,z,.119,width,h,.138,accent,'stone')
                f.box(x+dx+width*.223,z-.191,.195,.727,1.39,.091,'e4e2df','metal')
                f.box(x+dx+width*.223,z+.367,.255,.39,.14,.031,'ba5c51','metal',1)
                f.box(x+dx+width*.221,z+1.06,.289,.282,.177,.164,'e5e2dd','lamp',2)
                for d in (-1,1):
                    u=x+dx+d*(width/2+1.024)
                    if u>l-.834 or u<.927:continue
                    f.box(u,floor+1.312,.203,1.563,2.624,.238,'978974','frame')
                    for side in (-1,1):
                        x0=u+.35*side
                        f.box(x0,floor+1.272,.341,.674,2.531,.104,'e7d4a4','timber')
                        f.glass(x0,floor+1.681,.419,.132,1.147,1,'26394b',.021)
                        f.box(u+.094*side,floor+1.071,.465,.028,.284,.059,'b7b8ae','metal',1)
                    f.box(u,floor+2.821,.382,.545,.199,.082,'446479','metal',1)
        # Regular ceiling ribs turn the corner under the spanning beam.
        f.band(top-.337,1.46,.1,2.722,'b9b9af','metal')
        for r in range(12):
            f.band(top-.407,.308+r*.203,.139,.068,'e3e2d9','metal',1)
        f.band(top-.487,1.721,.041,.071,'ffdfab','lamp',2)
    f.band(20.568,1.511,.337,3.134,'e3e2db','frame')
    f.band(21.249,.193,1.64,.493,'a59c89','screen')
    f.band(21.467,2.84,.981,.22,WHITE,'frame')
    f.band(21.96,1.077,.314,3.921,'d3d1ca','frame')
    f.box(.013,14.214,1.57,.285,15.76,3.298,TILE,'brick')
    for j in range(6):
        x=.56+(l-1.273)*j/5
        f.box(x,21.346,1.681,.273,1.592,.232,WHITE,'frame')
    for x in (l-1.367,l*.465):
        f.box(x,3.247,1.67,.559,6.484,.598,WHITE,'frame')


def back(f,t):
    split={'T7':21.901,'T6':21.753,'T5':21.826}[f.w.key]
    rear_band(Elevation(f.w,f.start,f.a,split),t)
    classroom(Elevation(f.w,f.at(split),f.a,f.l-split))


def t8_end(f,t):
    """Small awning lights set high in the white stair wall beside T7."""
    l=f.l
    f.band(t/2,.127,t,.317,'d0cfca','stone')
    f.band(t+.013,.442,.29,1.116,WHITE,'frame')
    for k in range(5):
        z=2.086+3.361*k
        start=1.419
        n=11
        step=.718
        for j in range(n):
            x=start+step*(j+.5)
            f.glass(x,z,.321,step,.438,1,'273748',.062)
            if (j+2*k)%6 in (0,1):awning_light(f,x,z,.444,step-.062,.397)
        f.box(start+step*n*.5,z+.232,.412,n*step+.14,.072,.327,'7c766b','metal')
    f.box(l-3.667,1.519,.326,3.015,3.124,.493,'727474','slate')
    f.door(l-3.667,.149,.691,2.999)

def courts(w):
    """Pale paving and vented glass roof lights between the ochre teaching wings."""
    from .green import hedge
    from .catalogue import way
    w.use('Lecture_courts')
    rng=Random(9162)
    square=Polygon([(84,46.18),(99,35.34),(116,38.15),(144,19.72),
                (195,1.23),(222,5),(249,27),(241,52),(92,96),(78,71)])
    clear=square.difference(w.roads.buffer(.18)).difference(w.base.buffer(.11,quad_segs=2))
    w.exclusion.append(clear)
    w.slab(clear,.034,.108,'c9c3b7','paving')
    # Wide paths in the paving change direction as the wings turn.
    for path in ([(103,89),(110,87),(101,70),(94,54),(86,48)],
                 [(151,75),(145,58),(143,41),(133,24)],
                 [(186,57),(182,47),(195,19),(194,8)]):
        line=LineString(path)
        w.slab(line.buffer(1.213,join_style=2).intersection(clear),.116,.128,'b4afa1','paving')
        for offset in (-1,1):
            g=line.offset_curve(offset*1.168,join_style=2).buffer(.093)
            w.slab(g.intersection(clear),.135,.143,'e0dccb','stone')
    for wid in (1319029680,1319029681,1319029682,1319029683,1319030539):
        hedge(w,way(wid).intersection(clear),'668837',.47,rng)
    for q,a in [((119.27,80.61),-2.073),((162.02,59.96),-1.803),((206.27,45.89),-1.665)]:
        def uv(x,y=0):return shift(q,a,x,y)
        def plot(corners,color,rise):
            g=Polygon([uv(x,y) for x,y in corners]).intersection(clear)
            hedge(w,g,color,rise,rng)
        plot([(8.58,-4.27),(15.31,-4.27),(15.31,-10.73),(10.39,-10.73),(8.54,-6.76)],'527227',.58)
        plot([(10.39,-10.816),(15.31,-10.816),(15.31,-11.73),(10.51,-11.73),(9.31,-8.96)],'9aaf3e',.48)
        plot([(19.53,-4.36),(29.26,-4.36),(29.16,-5.68),(19.53,-5.72)],'68872c',.527)
        plot([(28.411,-9.79),(25.6,-14.1),(30.83,-16.51),(33.1,-15.001),(30.61,-11.84)],'7c9b3a',.47)
        # Low square skylight, operable louvers along its curb.
        c=uv(17.415,-7.442)
        w.box(c,.406,3.88,6.214,.703,'c5c6c2',a,'frame')
        for i in range(3):
            for s in (-1,1):
                w.box(shift(c,a,(i-1)*1.259,3.142*s),.458,1.124,.149,.39,'646b6f',a,'screen')
        for i in range(5):
            for s in (-1,1):
                w.box(shift(c,a,1.96*s,(i-2)*1.209),.458,.149,1.112,.39,'666e71',a,'screen')
            for k in range(3):
                w.box(shift(c,a,(k-1)*1.247,(i-2)*1.206),.822,1.198,1.139,.154,'667d87',a,'glass')
        for s in (-1,1):
            w.box(shift(c,a,s*1.924),.863,.113,6.203,.098,CHROME,a,'metal')
            w.box(shift(c,a,0,s*3.057),.863,3.967,.119,.098,CHROME,a,'metal')
        for x,y in ((12.77,-12.085),(32.89,-15.47)):
            c=uv(x,y)
            w.box(c,.268,4.74,.692,.361,'dbd6c7',a,'stone')
            for j in range(5):
                w.box(shift(c,a,0,(j-2)*.116),.494,2.59,.1,.073,'ba6e3a',a,'timber')
        # U-shaped glass guard around a lowered and shaded service well.
        c=uv(31.73,-8.507)
        width=3.36
        length=7.31
        w.box(c,.162,length,width,.105,'404647',a,'screen')
        for s in (-1,1):
            rail(w,shift(c,a,-length/2,s*width/2),a,length,.176,1.039,True)
        rail(w,shift(c,a,length/2,-width/2),a+pi/2,width,.176,1.039,True)
        for j in range(7):
            w.box(shift(c,a,(j-3)*.286-2.53),.226,.258,width-.21,.071,'948e85',a,'stone')
        # The red hydrant and path marker are visible on the house side of the court.
        q0=uv(11.13,-16.719)
        w.pole(q0,.13,.805,.103,'ae3632','metal')
        for h in (.26,.573,.778):w.pole(q0,h,h+.056,.135,'c84336','metal')
        w.bar((*shift(q0,a,-.244),.653),(*shift(q0,a,.244),.653),.172,.173,'ca4436','metal')
    hedge(w,Polygon([(87.31,62.68),(89.41,65.74),(89.49,79.97),(87.28,81.18)]),'62762d',.632,rng)
