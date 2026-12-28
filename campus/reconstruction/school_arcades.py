"""Ground floors below the classroom bars, based on BNBU's Teaching Buildings gallery.

The upper green, a balcony and the paved court project onto the same map.
Keep those three levels separate. Projecting a 2D cut for a stair through
all three would tear the continuous white edge and its guardrail.
"""
from math import atan2,ceil,dist,pi
from shapely.geometry import Point,LineString
from .model import parts,edges,shift
from .facade import Elevation,WHITE,TRIM
from .land import outline,rail
from .circulation import add_walls
from .court_wings import RECESS,rect,FLOOR

DECK=3.675

def planted_return(reference,west):
    """Along the stair at the end of the science building."""
    w=reference.w
    w.slab(west,FLOOR,FLOOR+.145,'c0bcb3','paving')
    grass=west.buffer(-.71,join_style=2)
    w.slab(grass,FLOOR+.135,FLOOR+.228,'9fb42e','turf')
    w.rim(west.buffer(-.174,join_style=2),FLOOR+.139,FLOOR+.36,.33,'d5d2c8','frame')
    for side in (-1,1):
        for j in range(3):
            p=reference.at(41+j*5.41,5.62+side*4.61)
            w.box(p,7.453,1.112,.491,.166,'5f6156',reference.a,'screen',1)
    # A strip of darker pavers separates the turf from the drain.
    w.rim(grass.buffer(.065,join_style=2),7.179,7.211,.152,'625f54','metal')
    for part in parts(west):
        for q,a,l in edges(part):
            if l<4:continue
            f=Elevation(w,q,a,l)
            # The recessed wall is closed by the upper ribbon and stair.
            if a>-.6 and a<.6:continue
            if a<-1.5:continue
            f.band(1.849,.075,3.69,.172,'4d4a50','slate')
            f.band(5.423,.079,3.553,.176,'d5a467','brick')
            f.band(3.645,.106,.058,.249,'514c42','metal')
            f.band(7.083,.51,.341,1.291,WHITE,'frame')
            f.band(6.878,.53,.067,1.217,'999286','metal')
            f.band(7.342,.177,.072,.683,'c2c4b9','metal')
            if l>15:
                if a>2.4:
                    # A level landing at the north end of the mapped walk,
                    # recessed double doors, threshold and an outside rail.
                    floor=rect(f,.62,7.94,-.049,5.434)
                    w.slab(floor,3.327,DECK,'ccc8c1','paving')
                    w.access.setdefault('high',[]).append([outline(floor),DECK])
                    rail(w,f.at(.68,5.34),a,5.53,DECK,1.14,True)
                    rail(w,f.at(.68,5.34),a+pi/2,5.28,DECK,1.14,True)
                    f.glass(3.45,5.087,.354,3.841,2.792,4,'466472',.077,True)
                    for dx in (-.079,.079):
                        f.box(3.45+dx,4.81,.475,.032,.507,.058,'c9c9c4','metal',1)
                    for x in (.964,5.966):
                        pier(f,x,4.984,3.376)
                for level in (1.734,5.99):
                    f.glass(l/2,level,.208,l-2.32,1.335,round(l/.844),'327184',.058,True)
                    f.box(l/2,level-.687,.306,l-2.18,.058,.322,'464442','metal')
                f.box(l*.54,5.985,.531,.237,1.967,1.04,WHITE,'frame')
                f.box(l*.74,6.866,.578,l*.47,.259,1.117,WHITE,'frame')
                for j in range(1,5):
                    f.box(j*l/5,4.192,.182,.017,8.31,.036,'706056','metal',1)
            else:
                # The landing meets a narrow half-lit service entrance.
                f.glass(l*.846,5.171,.191,1.489,2.852,2,'426371',.067,True)
                f.box(l*.846,5.02,.319,1.545,.11,.078,'aba8a0','metal')
                for dx in (-.072,.072):
                    f.box(l*.846+dx,4.883,.369,.038,.468,.059,'d2d3d2','metal',1)


def pier(f,x,d,cap=7.14):
    """Round exposed concrete with a stone foot and two casting joints."""
    q=f.at(x,d)
    w=f.w
    w.pole(q,.093,cap,.359,'f2f1eb','frame')
    w.pole(q,.086,.204,.391,'999997','stone')
    w.pole(q,cap-.313,cap+.018,.375,'dcdad4','stone')
    for z in (.225,3.02,4.138,6.68):
        if z>cap:continue
        w.pole(q,z,z+.014,.362,'afaead','metal',1)
    add_walls(w,[(Point(q).buffer(.417,quad_segs=3),0,cap)])

def handrail(f,start,end):
    """Frosted green panels, laminated top edge, white tile curb below."""
    width=end-start
    count=max(1,ceil(width/1.52))
    mid=(start+end)/2
    f.box(mid,3.435,.132,width,.504,.245,'e6e4df','frame')
    f.box(mid,3.915,.027,width,.488,.268,'f1f1ee','frame')
    f.box(mid,3.716,.244,width,.026,.051,'aaa9a2','metal')
    f.box(mid,4.177,.049,width,.059,.207,'848781','metal')
    f.box(mid,5.101,.049,width,.051,.081,'4e5a57','metal')
    pitch=width/count
    for i in range(count):
        x=start+pitch*(.5+i)
        f.box(x,4.643,.057,pitch-.013,.886,.028,'487a68','balustrade')
        f.box(x-pitch/2+.009,4.649,.051,.014,.889,.029,'4f635c','metal',1)
        for dx in (-.36,.36):
            f.box(x+pitch*dx,4.208,.079,.081,.049,.076,'848c8e','metal',2)

def soffit(f,start,end):
    l=end-start
    mid=(start+end)*.5
    pitch=l/max(1,round(l/4.18))
    for z in (3.212,6.788):
        # Transverse joint grid continues behind the lamps at every bay.
        f.box(mid,z,-2.094,l,.073,RECESS+.141,'d2d1c9','surface')
        for j in range(3):
            f.box(mid,z-.042,-.67-j*1.291,l,.025,.018,'989588','metal',1)
        for i in range(round(l/pitch)):
            x=start+(i+.5)*pitch
            f.box(x-pitch*.5,z-.037,-2.08,.022,.027,RECESS,'817d73','metal',1)
            f.box(x,z-.075,-1.84,1.362,.099,.192,'93969a','metal',1)
            f.box(x,z-.117,-1.84,1.293,.039,.144,'ffefc7','lamp',1)
            if i%2==0:
                f.box(x-.66,z-.05,-3.27,.559,.04,.465,'a2a39e','frame',1)
                for m in range(6):
                    f.box(x-.66,z-.075,-3.404+.052*m,.452,.028,.024,'505252','metal',2)
    # Coved edge and a roof drip at the change from yellow tile to plaster.
    f.box(mid,6.974,-1.665,l,.37,5.011,'e9e8e2','frame')
    f.box(mid,6.798,.774,l,.029,.062,'8c887d','metal',1)

def passage(w):
    """Floor and visible reveals of the through-cuts underneath T2 and T3."""
    p=next(g for g,b,t,n,role in w.sites[w.key][0] if t>20)
    void=w.portals[w.key][0].intersection(p)
    for poly in parts(void):
        w.slab(poly,.025,.121,'c1c4c0','paving')
        w.slab(poly,6.841,7.171,'d9d9d2','frame')
        for q,a,l in edges(poly):
            if l<11:continue
            f=Elevation(w,q,a,l,clip=False)
            # In this polygon positive depth points into the masonry.
            lo=4.346
            hi=l-4.346
            if hi<=lo:continue
            width=hi-lo
            f.box(l*.5,1.674,-.029,width,3.283,.081,'5e5d62','slate')
            f.box(l*.5,5.008,-.048,width,3.618,.112,'ded9ca','stone')
            f.box(l*.5,.238,-.094,width,.234,.122,'444745','metal')
            lampcount=round(width/3.5)
            if lampcount:
                for i in range(lampcount):
                    f.box(lo+(i+.5)*width/lampcount,6.749,-.657,1.36,.088,.116,'f2edde','lamp',1)
            if l>18:
                # The slot with a clear view to the far side is separated
                # by glazing. Keep it open even when the gallery is closed.
                f.glass(l*.5,1.728,-.138,width-.39,2.579,max(1,round(width/1.128)),'668282',.071)
                f.box(l*.5,1.145,-.192,width-.34,.065,.05,'94abac','metal',1)

def gallery(edge,corner=False):
    """The superimposed corridors are continuous, including across the stairs."""
    w=edge.w
    t3=w.key=='T3'
    f=Elevation(w,edge.start,edge.a,edge.l,clip=False)
    start=5.16 if corner else 0
    end=f.l
    mid=(end+start)/2
    l=end-start
    if corner:
        f.box(2.58,3.6,.067,5.16,7.2,.222,'818289','slate')
        f.glass(2.809,5.573,.213,1.267,2.301,2,'455961',.061,True)
        f.box(2.785,1.348,.186,1.529,2.521,.109,'b8b8ad','metal')
        for dx in (-.044,.044):
            f.box(2.785+dx,1.214,.258,.024,.44,.043,'62615c','metal',1)
        f.box(2.783,1.344,.263,.016,2.498,.031,'696c65','metal',1)
        f.box(2.777,2.704,.261,.351,.116,.11,'ebe8d7','lamp',1)
        f.box(start,3.58,-RECESS*.5,.294,7.16,RECESS,'636362','slate')
        f.box(start,3.464,-1.527,.32,.547,3.56,WHITE,'frame')
        rail(w,f.at(start+.097,.02),f.a+pi/2,3.852,3.783,1.295,True)
    else:
        passage(w)
    # Floor datum is shared with the landing. Concrete and pavers have
    # separate undersides, avoiding joints showing through the soffit.
    span=rect(f,start,end,-RECESS-.078,.197)
    w.slab(span,3.244,3.563,'c5c5bc','frame')
    w.slab(span,3.562,DECK,'babeb9','stone')
    w.access.setdefault('high',[]).append([outline(span),DECK])
    w.slab(rect(f,start,end,-RECESS-.041,.47),.042,.127,'c8ccc8','paving')
    exit_x=32.643 if t3 and not corner else end
    handrail(f,start,exit_x)
    soffit(f,start,end)
    if t3 and not corner:
        # Stringer and guard posts follow the staircase at the end of the
        # gallery, leaving the full width between the handrails clear.
        for x in (32.733,35.704):
            p=f.at(x,9.82);q=f.at(x,.05)
            w.bar((*p,.034),(*q,3.472),.23,.354,WHITE,'frame')
            w.bar((*p,.742),(*q,4.312),.043,.568,'578185','balustrade')
            w.box(f.at(x,.153),3.889,.086,.51,1.539,'626c6b',f.a,'metal')
    # Only the set-back wall is opened where the stairs or walkways pass.
    d=-RECESS
    edge.box(mid,1.676,d+.103,l,3.223,.236,'434249','slate')
    edge.box(mid,.233,d+.229,l,.183,.116,'36373b','slate')
    edge.box(mid,5.218,d+.067,l,3.039,.164,'d9d5c9','stone')
    n=max(2,round(l/4.07))
    pitch=l/n
    for j in range(n):
        x=start+(j+.5)*pitch
        if (j in (1,3,6) and not corner) or corner and j==1:
            # Narrow ribbed utility doors alternating with glazed panels.
            edge.box(x,1.671,d+.267,1.208,3.027,.067,'666769','metal')
            edge.box(x,1.612,d+.303,1.121,2.907,.058,'385059','glass')
            edge.box(x,1.201,d+.364,1.137,.08,.068,'969b9a','metal')
            edge.box(x+.447,1.361,d+.427,.029,.474,.053,'a6b2b2','metal',1)
            edge.box(x,2.736,d+.358,1.128,.064,.071,'5e6564','metal')
            edge.box(x,2.933,d+.374,1.066,.313,.087,'5e6c71','screen',1)
        elif j==n-2:
            edge.glass(x,1.72,d+.266,2.77,2.924,3,'364d55',.058,True)
            edge.box(x,1.312,d+.346,2.742,.063,.047,'969b9d','metal')
        edge.glass(x,5.22,d+.194,pitch-.433,2.78,3,'486c70',.066,True)
        edge.box(x,4.788,d+.264,pitch-.394,.044,.082,'66706f','metal',1)
        if j in (1,4,7):
            for m in (-.054,.054):
                edge.box(x+pitch*.139+m,4.932,d+.327,.023,.453,.046,'cad0c5','metal',1)
        if j%3==1:
            edge.box(x-.47,6.314,d+.497,.621,.157,.161,'608362','metal',1)
            edge.box(x-.47,6.314,d+.584,.307,.033,.043,'d8efdf','lamp',2)
    if not corner:
        # Column centres digitised along the leading edge, in proportions
        # of the visible bank. A path passes behind the middle pair.
        for x in ([.07,5.09,14.77,24.33,30.25] if t3 else [.13,6.41,18.24,29.41]):
            pier(f,x,.291)
        # Paving trim along the edge of the covered walk.
        f.box(mid,.129,.717,l,.026,.261,'898f8c','stone')
        for j in range(3):
            f.box(mid,.144,.633+j*.069,l,.015,.023,'515652','metal',1)
    w.exclusion.append(rect(f,start,end,1.228,-RECESS))

def seminar_wing(w,p,t):
    """Lower two-storey returns, set back under the grass roofs.

    The side above the mapped stair shares an edge with the next bar.
    The sheltered route follows the doors around the west corner.
    """
    ring=next(parts(p.simplify(.15)))
    q,a,l=next((q,a,l) for q,a,l in edges(ring) if a>2.71 and l>12)
    f=Elevation(w,q,a,l)
    inset=4.876 if w.key=='T1' else 4.18
    recess=rect(f,-1,l+2,-inset,2)
    corner=rect(f,l-2.746,l+3,-17.11,1.28)
    ground=p.difference(recess.union(corner))
    add_walls(w,[(ground,0.,3.346),(p,3.346,t)])
    # Keep an actual open undercroft, paved through to the next bar.
    w.slab(p,.017,.124,'c7c7bf','paving')
    w.slab(ground,.123,3.346,'5b5659','slate')
    w.slab(p,3.346,3.699,'e3e1d9','frame')
    w.slab(p,3.699,t,'d3a770','brick')
    w.slab(p.buffer(.307,join_style=2),t-.219,t+.17,WHITE,'frame')
    rim=p.buffer(-.196,join_style=2)
    w.rim(rim,t+.169,t+.452,.262,'edebe5','frame')
    lawn=p.buffer(-.586,join_style=2)
    w.slab(lawn,t+.166,t+.241,'9dae45','turf')
    w.rim(lawn.buffer(.042,join_style=2),t+.171,t+.206,.128,'817a66','screen')
    if w.key=='T1':
        for x in (5.61,12.182):
            w.box(f.at(x,-8.198),t+.271,1.42,9.923,.183,'a2a296',a,'paving')
    # Only the planes in the gallery have doors. The side walls are
    # tile with a small ventilator where they meet the stair head.
    for g in parts(ground):
        for r,b,n in edges(g):
            s=Elevation(w,r,b,n)
            if n<3.95:continue
            if Point(s.at(n/2)).distance(p.boundary)<.18 and abs(b)<.55:continue
            bays=max(1,round(n/3.887))
            pitch=n/bays
            for j in range(bays):
                x=pitch*(.5+j)
                s.glass(x,1.691,.111,pitch-.27,2.927,3,'43767c',.079,True)
                s.box(x,1.111,.169,pitch-.244,.059,.056,'bcc0bc','metal',1)
                s.box(x,2.938,.197,pitch-.291,.17,.13,'3c454c','screen',1)
                if j==bays//2:
                    for dx in (-.086,.086):
                        s.box(x+dx,1.243,.265,.061,.51,.053,'c4cbc9','metal',1)
                else:
                    s.box(x,1.095,.211,pitch*.965,.064,.082,'9ba79b','metal',1)
    for r,b,n in edges(ring):
        if n<4.5 or abs(b)<.58:continue
        s=Elevation(w,r,b,n)
        s.band(3.531,.162,.292,.492,'eeeae5','frame')
        s.band(6.89,.333,.121,.892,'b3ada5','metal')
        s.glass(n*.5,5.905,.132,n-1.196,1.524,round(n/.84),'477781',.068,True)
        s.box(n*.5,5.117,.183,n-1.124,.102,.401,'6e675d','metal')
        s.box(n*.284,6.771,.459,n*.53,.227,1.044,WHITE,'frame')
        s.box(n*.533,5.931,.484,.23,1.875,1.062,WHITE,'frame')
    for x in (.984,l*.397,l*.714,l-.87):
        pier(f,x,-.843,3.366)
        f.box(x,3.265,-inset/2,.416,.231,inset,'e1dfd9','frame')
    for x in (l*.172,l*.557,l*.839):
        f.box(x,3.31,-2.459,1.47,.061,.171,'ffe8b5','lamp',1)
    for j in range(2):
        pier(f,l-1.641,-7.67-j*6.4,3.372)
    # Consolidated threshold at the front of the lobby.
    f.box(l*.5,.139,-inset+.651,l-5.468,.047,1.12,'aba79f','stone')
    w.exclusion.append(p.buffer(.51))
