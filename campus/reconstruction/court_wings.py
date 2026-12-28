"""The three teaching wings facing the sloped green.

The BNBU teaching gallery gives a straight-on view of the stepped lintels,
the glass bays on the returns and the raised corridors. Dimensions and
the continuation behind each wing are estimates. The map supplies
the projected lengths and the routes of the stairs.
"""
from math import atan2,dist
from shapely.geometry import Polygon,LineString,Point
import shapely
from .model import edges, parts, shift, shade
from .facade import Elevation, WHITE, TRIM, METAL
from .land import outline, rail
from .circulation import add_walls

TONES={'T1':'d8a976','T2':'d4a66e','T3':'d1aa85'}
FLOOR=7.2
CAP=20.06
RECESS=4.26

# Identify the returns using the end points of the archived outlines.
# T1's north ribbon follows two very slightly different plan angles.
NORTH={
 'T1':((132.41,-127.67),(124.24,-126.37),(109.60,-127.22),(91.14,-128.85),(85.06,-133.86)),
 'T2':((97.17,-98.71),(82.46,-91.33),(47.57,-92.65)),
 'T3':((64.26,-60.58),(50.82,-50.70),(15.74,-41.90),(18.66,-31.02)),
}
def face_id(key,q):
    return next((i for i,v in enumerate(NORTH[key]) if dist(v,q)<.3),-1)

def rect(f,left,right,near,far):
    return Polygon([f.at(u,v) for u,v in ((left,near),(left,far),(right,far),(right,near))])

def zones(w,p):
    """Set the solid walls back under the teaching floors and at the top."""
    recess=[]
    terrace=[]
    for q,a,l in edges(next(parts(p.simplify(.15)))):
        f=Elevation(w,q,a,l)
        i=face_id(w.key,q)
        if i==0:
            terrace.append(rect(f,-.38,l+.03,1.6,-3.17))
            if w.key!='T1':recess.append(rect(f,5.16,l+.79,1.63,-RECESS))
        if i==1 and w.key!='T1':
            recess.append(rect(f,-.6,l,1.21,-RECESS))
    return shapely.union_all(recess),shapely.union_all(terrace)

def west_face(w,p):
    q,a,l=next((q,a,l) for q,a,l in edges(next(parts(p.simplify(.15)))) if face_id(w.key,q)==1)
    return Elevation(w,q,a,l)

def solid(w,p,shapes,t):
    """Use the same undercut for the viewer walls and for walk tests."""
    cut,terrace=zones(w,p)
    west=Polygon()
    if w.key=='T1':
        from .management import setback
        shade,top=setback(w,p)
        cut=cut.union(shade)
        terrace=terrace.union(top)
    if w.key=='T3':
        f=west_face(w,p)
        # The footprint includes the turf roof in front of the last six
        # bays. Only its lower two storeys extend towards the teaching green.
        west=rect(f,35.81,63,-.002,14)
        terrace=terrace.union(west)
        from .school_arcades import planted_return
        planted_return(f,p.intersection(west))
    out=[]
    for section,b,h in shapes:
        if b<FLOOR:
            if w.key=='T1' and b<3.42:
                out.append((section.difference(cut).difference(w.management_void),b,min(h,3.42)))
                if h>3.42:out.append((section.difference(cut),3.42,min(h,FLOOR)))
            else:out.append((section.difference(cut),b,min(h,FLOOR)))
        if h>FLOOR and b<CAP:out.append((section.difference(west),max(b,FLOOR),min(h,CAP)))
        if h>CAP:out.append((section.difference(terrace),max(b,CAP),h))
    return out,p.difference(terrace)

def portion(f,a,b):
    return Elevation(f.w,f.at(a),f.a,b-a)

def ribbon(f,layout,count=None,margin=(1.28,1.03),base=FLOOR,sign=None):
    """Fractional bay breaks run left to right from the lowest row up.
    First pair marks the eyebrows. The third value is the change in sill.
    """
    l=f.l
    color=TONES[f.w.key]
    left=margin[0]
    run=l-left-margin[1]
    n=count or max(2,round(run/.706))
    pitch=run/n
    f.band((21.81+base)/2,.054,21.81-base,.152,'555554','stone')
    # Each light is recessed from the tiled wall and has its own mullion,
    # some fully opening and some split by a transom.
    z0=base
    for row,(a,b,step) in enumerate(layout):
        sill=8.55+(row+3-len(layout))*4.03
        idx=round(abs(step)*n)
        f.band((sill+z0)/2,.352,sill-z0,.64,color,'brick')
        for x,u in [(left*.5,left),(l-margin[1]*.5,margin[1])]:
            if u>.008:f.box(x,sill+.847,.352,u,1.694,.64,color,'brick')
        for i in range(n):
            x=left+pitch*(i+.5)
            raised=(step!=0 and (i>=idx if step>0 else i<idx))
            offset=.485 if raised else 0
            if offset:
                f.box(x,sill+offset/2,.352,pitch,offset,.64,color,'brick')
            mid=sill+.847+offset/2
            f.glass(x,mid,.213,pitch,1.694-offset,1,'456378',.047)
            if (i+3*row)%8 in (1,5):
                f.box(x,mid+.28,.30,pitch-.04,.05,.074,'47565c','metal',1)
                f.box(x+pitch*.34,mid-.18,.348,.021,.175,.07,'b3bcc2','metal',1)
            f.box(x,sill+offset+.011,.451,pitch,.059,.517,'6a6159','metal',1)
        f.box(left+run/2,sill+1.665,.387,run,.071,.599,'766453','metal',1)
        u=left+round(a*n)*pitch
        v=left+round(b*n)*pitch
        if v-u>.04:
            f.box((u+v)/2,sill+1.783,.973,v-u+.19,.202,.783,WHITE,'frame')
            for edge in (u,v):
                if edge==v and b==1:continue
                f.box(edge,sill+.859,.973,.18,1.776,.783,WHITE,'frame')
        # Narrow movement joints are visible at brick course changes.
        f.band(sill+1.837,.681,.022,.027,'715e4a','metal',1)
        z0=sill+1.694
    f.band((z0+21.865)/2,.352,21.865-z0,.64,color,'brick')
    f.band(21.866,.39,.068,.674,'d1b590','metal')
    f.band(base-.125,.22,.289,1.238,WHITE,'frame')
    if sign:
        text,width,x=sign
        f.sign(text,7.84,.759,width,.764,'e9eaeb',x)

def classroom_frames(f,base,top,levels,bays,roof):
    h=(top-base)/levels
    pitch=f.l/bays
    for i in range(bays):
        x=(i+.5)*pitch
        for k in range(levels):
            mid=base+(k+.5)*h
            tan=i%3==0 or (i==bays-1 and not roof)
            sw=pitch*.425 if tan else .035
            f.box(x,mid,.05,pitch-.01,h-.05,.124,'4c5255','stone')
            if tan:
                f.box(x-.5*(pitch-sw),mid,.265,sw,h-.167,.427,'bd8c5a','stone')
                for delta in (-.252,.252):
                    f.box(x-.5*(pitch-sw),mid+h*delta,.486,sw,.024,.035,'644534','metal',1)
            glass=x+.5*sw
            width=pitch-sw-.096
            f.glass(glass,mid,.201,width,h-.308,2 if width>2.1 else 1,'427388',.075,True)
            f.box(glass,mid-h*.207,.307,width,.077,.085,'384454','metal')
            if (i+k*4)%8==2:
                f.w.item('box',f.at(glass,.509),mid,width-.11,.055,h*.381,'243d4a',f.a+.256,'glass',1)
                f.box(glass,mid+h*.194,.55,width,.048,.49,'354249','metal',1)
            # The inside rail is visible in front of some opening lights.
            if (k+i)%3==1:
                for j in range(max(2,round(width/.132))):
                    f.box(glass-width*.5+.075+j*.132,mid-h*.306,.398,.021,h*.284,.026,'575858','metal',2)
                f.box(glass,mid-h*.166,.404,width,.039,.042,'515655','metal',1)
    for j in range(bays+1):
        f.box(j*pitch,(top+base)*.5,.52,.15 if j not in (0,bays) else .21,top-base,.927,WHITE,'frame')
    for j in range(levels+1):
        f.band(base+h*j,.438,.453 if j in (0,levels) else .39,1.159,WHITE,'frame')
        f.band(base+h*j-.19,.919,.025,.174,'a19e96','metal',1)

def fins(f,base,top,levels,bays,roof=False,court=False):
    if court:
        from .classroom_windows import bays as windows
        windows(f,base,top,levels,bays)
    else:classroom_frames(f,base,top,levels,bays,roof)
    if not roof:return
    # A narrow roof terrace with a glass guard, condenser grilles and
    # the aluminium frame carrying the top row of photovoltaic panels.
    l=f.l
    f.band(top-.164,-1.19,.39,4.39,'c3bcb1','paving')
    rail(f.w,f.at(0,.644),f.a,l,top+.079,1.125,True)
    f.band(22.662,-1.648,.26,4.5,WHITE,'frame')
    for i in range(4):
        f.box(.29+(l-.58)*i/3,21.423,-1.71,.28,2.42,.31,TRIM,'frame')
    for j in range(round((l-.4)/1.59)):
        x=.887+j*1.59
        if j%4!=0:
            f.box(x,21.13,-2.343,1.33,1.81,1.5,'dadad4','hvac')
            f.box(x,21.124,-1.564,1.13,1.53,.07,'5f6f72','screen')
        f.box(x,23.054,-1.76,1.54,.121,3.95,'3c5569','solar')
        f.box(x,22.868,-1.77,.131,.271,4.27,'8e9799','metal',1)

def stair_bay(f):
    """Openings in the brick wall have glass balustrades and slatted soffits."""
    color=TONES[f.w.key]
    f.band(14.38,.067,14.42,.154,'4c4541','stone')
    f.band(8.009,.447,1.612,.89,color,'brick')
    f.band(20.432,.445,2.827,.89,color,'brick')
    for x in (.28,f.l-.28):
        f.box(x,14.482,.473,.616,14.61,.949,color,'brick')
    for k in range(3):
        z=8.455+3.615*k
        f.box(f.l/2,z,.437,f.l-1.12,.362,.986,WHITE,'frame')
        f.box(f.l/2,z+3.301,.441,f.l-1.12,.224,.993,'cac7be','screen')
        rail(f.w,f.at(.56,.849),f.a,f.l-1.12,z+.17,1.137,True)
        f.brace(.65,z+.2,f.l-1.58,z+3.332,.234,.178,.24,'936f55')

def shaft_end(f,x):
    f.band(11.341,.101,22.608,.24,'919093','slate')
    f.band(22.6,.409,.164,1.08,'bbbcb7','metal')
    f.box(x,12.524,.252,.908,11.866,.106,'343a3c','metal')
    for i in range(3):
        z=8.551+3.977*i
        f.glass(x,z,.286,.82,3.243,1,'314e5c',.061,True)
        f.box(x,z-.308,.37,.858,.065,.077,'383b3e','metal')
        f.box(x,z+1.947,.364,.851,.567,.229,'d2d1cb','frame')

def junction(f):
    """Small glazed side of the projecting white box next to the ribbons."""
    fins(f,FLOOR,CAP,3,max(1,round(f.l/1.62)))
    f.band(CAP+.73,.21,1.45,.479,TRIM,'stone')

def arcade(f,corner=False):
    from .school_arcades import gallery
    gallery(f,corner)

def business_base(f,b,entry=False):
    if b>=FLOOR:return
    if f.w.key=='T1' and f.a<-2.7 and f.l>14:
        from .classroom_windows import bays
        bays(f,3.675,FLOOR,1,round(f.l/2.061),entrance=True)
    else:fins(f,3.675,FLOOR,1,max(2,round(f.l/1.854)))
    f.band(3.572,.412,.627,1.518,WHITE,'frame')
    if b<.4:
        f.band(1.638,.027,3.27,.159,'48464a','slate')
        n=max(1,round(f.l/4.06))
        for i in range(n):
            x=(i+.5)*f.l/n
            if entry and abs(x-f.l/2)<3.39:continue
            f.glass(x,1.644,.146,1.29,2.875,2,'436270',.057,True)
        if entry:f.door(f.l*.5,.062,.24,4.65)
    if entry:
        f.sign('T1   厚德楼   BUSINESS & MANAGEMENT BUILDING',3.534,1.22,min(f.l-.76,15.49),.538,'724a37',f.l*.544)

# Each fraction follows the visible fold of an eyebrow over a segment of glass.
DEFAULT=((.24,.84,.84),(.53,1,.53),(0,.34,-.34))
def court(f,b,t):
    key=f.w.key
    if key not in NORTH or t<21:return False
    i=face_id(key,f.start)
    if i==0:
        fins(f,FLOOR,CAP,3,5 if key=='T1' else 9,True,court=True)
        if key=='T1':
            f.band(6.96,.277,.417,1.439,WHITE,'frame')
        else:arcade(f,True)
    elif i==1 and key=='T3':
        run=portion(f,0,30.45)
        ribbon(run,((.204,.785,.785),(.576,1,.576),(0,.204,.40)),39,(1.92,.65))
        f.sign('T3   格物楼  SCIENCE BUILDING',7.879,.776,10.17,.792,26.756)
        arcade(f)
    elif i==1 and key=='T2':
        ribbon(f,((.297,.76,.76),(.592,1,.592),(0,.37,.37)),45,(1.8,.21),sign=('T2   人文楼  HUMANITIES BUILDING',11.42,16.79))
        arcade(f)
    elif i==1 and key=='T1':
        ribbon(f,((.731,1,0),(.99,1,0),(0,.913,.919)),19,(1.88,0))
        business_base(f,b)
    elif i==2 and key=='T1':
        ribbon(f,((0,.753,.753),(.263,1,.263),(0,1,0)),26,(0,0))
        business_base(f,b,True)
    elif i in (2,3) and key=='T3':
        # The second and third mapped edges belong to the two-storey
        # return only. The higher wall sits in the plane of the long bar.
        if i==2:
            plan=next(g for g,b,t,n,r in f.w.sites[key][0] if t>21)
            face=west_face(f.w,plan)
            stair_bay(portion(face,30.45,36.45))
            ribbon(portion(face,36.45,57.08),((.134,.824,.824),(.24,1,.24),(.027,.93,0)),27,(1.159,.37))
    elif key=='T3' and f.start[0]<-.7 and f.l>15 and f.a<-1.7:
        # Visible end wall above and behind the planted roof.
        outer=portion(f,0,11.543)
        outer.band(3.6,.08,7.2,.19,'958775','brick')
        fins(outer,.215,6.78,2,6)
        cap=portion(f,11.543,f.l)
        cap.band(10.8,.136,21.6,.294,'7e7971','slate')
        cap.glass(cap.l*.28,12.32,.277,.96,14.09,2,'365564')
    elif key=='T1' and i==3:
        stair_bay(f)
    elif i>0:
        ribbon(f,((.32,1,.32),(.14,1,.14),(0,1,0)),margin=(.65,1.86))
        business_base(f,b)
    elif 1.1<f.l<=3.2 and f.start[0]>43 and f.a>1.2:
        junction(f)
    elif key!='T1' and 1.15<f.a<1.56 and 7.12<f.l<7.94 and f.start[0]>57:
        shaft_end(f,1.828)
    elif key!='T1' and f.a>1.2 and 5.1<f.l<6.6 and f.start[0]>57:
        from .classroom_windows import bays
        end=2.117
        shaft_end(portion(f,0,end),1.042)
        edge=portion(f,end,f.l)
        edge.band(3.593,.093,7.179,.22,'85858a','slate')
        edge.band(20.877,.094,1.628,.232,'969699','slate')
        bays(edge,FLOOR,CAP,3,3)
    elif key=='T1' and f.a>1.6 and f.l>14:
        from .management import east_face
        east_face(f)
    elif key=='T1' and f.start[0]<63 and -.32<f.a<-.12 and f.l>8:
        from .management import west_face as west
        west(f)
    elif key=='T1' and abs(f.a)<.15 and f.l>24:
        # The street wall is almost straight. It was split at a 1 degree
        # angle in the plan. Lay out the window lights as a single row
        # across this break and keep the column near the western return.
        if f.start[0]>104:return True
        start=f.start
        x,y=(133.434,-142.773)
        face=Elevation(f.w,start,atan2(y-start[1],x-start[0]),dist(start,(x,y)))
        from .management import shaft
        road(portion(face,0,face.l-6.357),0,b)
        shaft(portion(face,face.l-6.357,face.l))
    elif key!='T1' and f.l>62 and -.36<f.a<.03:
        road(f,14.61 if key=='T2' else 14.97,b)
    else:return False
    return True

def road(f,glazed,b):
    """Southern elevation, including the fourth ribbon below the lawn level.

    Unlike the lawn side, a narrow projecting stone stair separates the
    white framed classrooms from the yellow face. Three white brows span
    different sets of lights below an uninterrupted solar canopy.
    """
    key=f.w.key
    if glazed:
        front=portion(f,0,glazed)
        fins(front,3.615,CAP,4,9,True)
        front.band(1.83,.055,3.633,.183,'555158','slate')
        front.glass(glazed/2,1.73,.16,glazed-.381,3.14,11,'39515d',.066,True)
    shaft=portion(f,glazed,glazed+5.872)
    shaft.band(10.958,.524,21.942,1.221,'504b4d','slate')
    shaft.band(21.927,.851,.203,1.843,'595559','metal')
    shaft.box(1.231,10.91,1.221,1.292,21.798,1.941,'423e42','slate')
    for row in range(5):
        z=3.601+4.039*row
        shaft.box(3.926,z-.113,1.352,4.046,.293,2.132,WHITE,'frame')
        if row==4:break
        shaft.glass(3.918,z+1.614,1.254,3.961,3.133,4,'283f53',.059,True)
        shaft.box(3.943,z+.679,2.189,3.889,1.165,.331,'d49b53','brick')
        shaft.box(3.946,z+1.262,2.253,3.919,.097,.426,'eae8dc','frame')
        for j in range(12):
            shaft.box(2.146+j*.325,z+1.409,2.328,.027,.333,.046,'575353','metal',1)
        shaft.box(3.94,z+1.594,2.331,3.887,.054,.06,'847e75','metal')
    shaft.box(3.861,20.788,1.37,4.018,1.827,.181,'46424a','slate')
    wall=portion(f,glazed+5.872,f.l)
    l=wall.l
    rows={
        'T1':((.46,1,-.265),(.219,.582,.582),(.746,1,.277),(.595,1,.14)),
        'T2':((.27,.769,.769),(.148,.47,.47),(.33,.91,-.81),(0,.587,.587)),
        'T3':((.252,.605,-.252),(.401,1,-.401),(0,.352,.77),(.215,.765,.215)),
    }[key]
    ribbon(wall,rows,round((l-4.9)/.739),(2.14,2.86),base=3.387)
    # Low dark wall behind a screen of freestanding piers and notice cases.
    wall.band(1.707,.065,3.382,.207,'5b5559','slate')
    n=round(l/3.942)
    for j in range(n):
        x=(j+.5)*l/n
        if j in (1,2,n-2):continue
        width=l/n-.42
        wall.glass(x,1.7,.238,width,3.11,3,'334b59',.066,True)
        wall.box(x+width/2+.192,1.686,.94,.326,3.363,1.881,'47464a','slate')
        if j%4==3:
            wall.box(x,1.48,.415,1.981,1.101,.17,'929694','metal')
            for i in range(3):
                wall.box(x+.583*(i-1),1.47,.508,.54,.856,.023,'dbddc7','frame',1)
    wall.door(l*.137,.092,.58,5.861)
    wall.door(l*(n-1.5)/n,.092,.62,3.389)
    sign={'T1':'厚德楼   BUSINESS & MANAGEMENT BUILDING','T2':'人文楼   HUMANITIES BUILDING','T3':'格物楼   SCIENCE BUILDING'}[key]
    if key!='T1':wall.sign(key+'   '+sign,3.924,.764,16.167,.769,'fffdf0',l*.285)
