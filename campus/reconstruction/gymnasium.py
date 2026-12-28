"""South entrance gymnasium, from the BNBU aerial and entrance views.

The white roof of the entrance wing is a separate projection above a
slender balcony. The western street wall is cut back below the courts.
Window divisions, the recesses and the less visible rear are inferred.
"""
from math import pi
from shapely.geometry import Polygon
from .model import rectangle,shift
from .facade import Elevation, WHITE, TRIM
from .circulation import add_walls
from .civic import panels
from .stadium import gym_roof

STONE='d8c7b7'
DARK='504e50'
GLAZING='29606e'
WOOD='aa613b'


def fascia(f,start,end,z,h,d):
    length=end-start
    f.box((start+end)/2,z+h/2,d-.57,length,h,1.11,'d6d6d1','frame')
    for j in range(2):
        b=z+j*h*.5
        panels(f,b+.018,b+h*.5-.018,d,WHITE,1.26,start,length)
    for v in (z+.035,z+h*.49,z+h-.008):
        f.box((start+end)/2,v,d+.056,length+.04,.062,.129,'c1c4c2','metal')


def letters(f,z):
    """Tall raised capitals on the western blade. Coordinates in letter cells."""
    strokes={
        'G': [[(.91,.84),(.8,.96),(.25,.96),(.07,.81),(.07,.19),(.24,.04),(.86,.04),(.9,.41),(.52,.41)]],
        'Y': [[(.05,1),(.5,.51),(.95,1)],[(.5,.51),(.5,0)]],
        'M': [[(.08,0),(.08,.98),(.5,.47),(.92,.98),(.92,0)]],
        'N': [[(.08,0),(.08,.98),(.92,.02),(.92,1)]],
        'A': [[(.06,0),(.5,.99),(.94,0)],[(.2,.31),(.8,.31)]],
        'S': [[(.89,.87),(.75,.96),(.23,.96),(.08,.8),(.08,.65),(.18,.55),(.79,.45),(.91,.34),(.91,.18),(.78,.04),(.22,.04),(.08,.16)]],
        'I': [[(.5,0),(.5,1)]],
        'U': [[(.08,1),(.08,.19),(.24,.04),(.76,.04),(.92,.19),(.92,1)]]
    }
    left=37.59
    for char in 'GYMNASIUM':
        span=1.336 if char=='I' else 3.082
        for path in strokes[char]:
            for (u,v),(x,y) in zip(path,path[1:]):
                f.brace(left+u*span,z+v*3.16,left+x*span,z+y*3.16,1.304,.313,.369,'f4f0e9')
        left+=span+.314


def street(w,p,a,l,t):
    f=Elevation(w,p,a,l)
    # Deep screen of pale stone above the pedestrian windows. Slight
    # horizontal changes in the panels catch the light at a grazing angle.
    end=l-18.74
    f.box(6.624,t*.5,.12,13.27,t,.39,STONE,'stone')
    f.box(end*.5,(t+6.51)*.5,.18,end,t-6.51,.69,STONE,'stone')
    for j in range(19):
        z=6.55+j*(t-6.57)/18
        f.box(end*.5,z,.531,end,.023,.058,'917e6d','metal',1)
    for k in range(23):
        x=(k+.5)*3.047
        f.box(x,t+.12,.03,3.022,.628,.98,'e1d9c9','stone')
    f.box(6.58,3.195,.264,13.19,6.441,.512,STONE,'stone')
    # Glazed recess with the plane of the piers carried through to grade.
    inner=Elevation(w,f.at(13.06,-2.7),a,end-13.06)
    inner.glass(inner.l/2,3.276,.096,inner.l,6.33,42,'344954',.08,True)
    for j in range(10):
        x=13.427+j*(end-13.903)/9
        f.box(x,3.238,-.962,.654,6.479,1.843,'646460','slate')
        f.box(x,3.234,-.016,.688,6.458,.172,WHITE,'frame')
    f.box((end+13.01)/2,6.36,-1.15,end-12.56,.372,3.511,'6a5d52','metal')
    f.box((end+13.01)/2,6.606,.498,end-12.54,.227,.365,WHITE,'frame')
    for i in range(20):
        f.box(14.69+i*2.808,6.16,-1.041,.52,.055,.145,'ffedca','lamp',1)
    fascia(f,35.4,l-17.5,t-2.05,3.236,1.004)
    f.box(51.681,t-3.93,.769,33.026,3.823,.67,'bcb6ab','frame')
    letters(f,t-5.512)
    for x in (35.52,l-17.77):
        f.box(x,t-.455,-.501,.29,3.241,2.91,WHITE,'frame')
    # Short return of the shaded corner over the west entry.
    length=l-end
    g=Elevation(w,f.at(end),a,length)
    g.band(3.401,-.218,6.721,.968,'514f52','slate')
    g.glass(8.17,2.624,.337,10.872,4.932,8,'305664',.075,True)
    g.door(6.11,.136,.49,4.611)
    g.band(5.766,.407,.436,1.476,WHITE,'frame')
    g.band(6.58,.336,1.318,.901,'5c5553','slate')
    g.band(10.149,.085,6.169,.196,'773836','slate')
    g.glass(12.17,10.338,.291,11.94,4.611,8,'1f5863',.073,True)
    for j in range(28):
        g.box(6.41,8.156+j*.16,.53,6.82,.095,.541,'8e9288','metal')
    g.box(7.144,8.813,1.52,8.957,.962,.057,'77929c','balustrade')
    g.box(7.144,9.316,1.52,8.97,.084,.12,'9b9487','metal')
    g.box(15.039,8.28,1.261,7.532,.903,.395,WHITE,'frame')
    for z in (7.048,13.356):
        g.box(length*.5+1.245,z,.925,length+2.49,.394,2.22,'ede6db','frame')
        g.box(length*.5+1.245,z-.25,.957,length+2.49,.139,2.11,'95603e','timber')
    g.band(15.58,.123,4.091,.357,DARK,'slate')
    fascia(f,l-17.77,l+3.54,t-4.784,5.42,1.774)


def front(w,p,a,l,t):
    f=Elevation(w,p,a,l)
    # The enamelled blade extends past both ends of the corner volume.
    f.box(l/2,t-2.15,.843,l+3.7,4.923,4.847,'cecbc9','frame')
    fascia(f,-1.8,l+3.174,t-4.784,5.42,3.506)
    f.box(l*.5+.68,t-4.833,1.416,l+4.954,.162,4.256,WOOD,'timber')
    for j in range(41):
        x=-1.143+j*1.361
        f.box(x,t-4.92,1.553,.019,.042,3.948,'894730','metal',1)
        if j%2==1:f.box(x,t-4.921,2.889,.349,.046,.092,'f6ecc2','lamp',1)
    # Tiled base, full-height glazing behind the thin return balcony.
    f.box(17.78,8.82,.073,35.56,17.599,.23,DARK,'slate')
    f.box(14.33,1.39,.319,22.894,2.218,.414,'61635e','screen')
    for j in range(5):
        f.box(6.1+3.66*j,1.346,.538,2.227,1.61,.19,'465458','metal')
        for k in range(9):
            f.box(6.1+3.66*j,.631+k*.18,.657,2.19,.084,.199,'6c7169','metal',1)
    f.box(1.29,3.921,.168,1.97,4.64,.114,'5a574f','stone')
    f.sign('体育馆',5.147,.326,2.743,.599,WHITE,2.243)
    for z in (7.048,13.356):
        width=31.226 if z>8 else 18.236
        f.box(width/2-1.09,z,1.151,width+2.034,.422,2.828,WHITE,'frame')
        f.box(width/2-1.09,z-.257,1.178,width+1.983,.126,2.621,WOOD,'timber')
        f.box(width/2-1.09,z+.234,2.543,width+2.073,.06,.123,'939189','metal')
    f.glass(7.187,10.405,.315,14.354,4.594,11,GLAZING,.096,True)
    f.box(2.778,10.214,.551,4.193,5.686,.481,'515356','slate')
    f.box(7.886,10.282,.473,.567,5.593,.441,'4c4751','slate')
    for x in (10.02,12.269,14.672):
        f.box(x,10.169,.397,.225,5.981,.284,'213342','metal')
    f.box(7.37,7.782,1.263,17.99,1.092,.43,WHITE,'frame')
    f.box(16.951,9.966,.611,3.941,6.019,1.244,WHITE,'frame')
    f.box(30.568,13.667,.205,2.61,.929,.628,TRIM)
    # The larger opening is inset, with a short orange link, two dark
    # full-height supports and a white side wall. Keep the walkway open.
    mid=39.623
    f.glass(mid,7.645,.199,13.934,15.178,10,'2c454b',.082,True)
    f.door(40.925,.173,.421,4.109)
    for x in (33.317,38.167,43.017,47.867):
        f.box(x,8.63,1.077,.822,17.44,2.249,'54504b','slate')
    f.box(43.731,3.51,1.38,15.086,.456,2.961,WHITE,'frame')
    f.box(42.871,7.05,1.067,13.414,.518,2.423,'7b4835','timber')
    f.box(35.991,11.627,1.55,5.44,2.631,3.287,'c9965e','frame')
    for j in range(5):
        f.box(33.577+1.203*j,11.631,3.21,.023,2.627,.025,'885947','metal',1)
    f.box(49.3,8.638,1.209,3.99,17.241,2.72,'e6dbcb','stone')
    f.box(48.041,8.682,-1.372,1.591,17.211,6.894,'d2c0a9','stone')
    f.box(51.684,t-2.24,.996,1.22,4.74,4.8,'f1ece2','frame')
    for j in range(3):
        f.box(42.524,.066+.063*j,3.954-.585*j,16.043,.108+.126*j,2.075,'b0a996','paving')
    foot=Polygon([f.at(x,d) for x,d in [(30,-.6),(51.47,-.6),(51.47,7.69),(30,7.69)]])
    w.exclusion.append(foot)
    w.slab(foot,.039,.149,'cfc8bd','paving')


def inside(w,p,a,l,t):
    f=Elevation(w,p,a,l)
    f.band(3.016,.341,6.02,.824,'4c4c4f','slate')
    f.glass(l*.5,2.913,.876,l-.49,5.373,round(l/1.44),'375565',.08,True)
    if l>75:
        f.door(l*.173,.089,1.027,6.43)
        f.door(l*.843,.089,1.027,5.14)
        f.sign('体育馆   SPORTS COMPLEX',6.18,1.918,10.914,.611,'465665',l*.173)
    f.band(6.155,.891,1.186,1.915,WHITE,'frame')
    f.band(6.921,.421,.471,1.175,'404649','metal')
    f.band(13.814,.224,13.811,.587,'dbcbb7','stone')
    n=round(l/6.08)
    for j in range(n):
        x=(j+.5)*l/n
        f.box(x,2.832,.815,.554,5.647,1.173,WHITE,'frame')
        if j%4!=1:
            f.box(x,10.48,.615,l/n-.31,3.476,.371,'6c6d67','screen')
            for r in range(15):
                f.box(x,8.87+r*.234,.816,l/n-.322,.11,.35,'878784','metal',1)
    f.glass(l*.5,17.85,.704,l-.684,2.627,n*4,'486470',.057)
    f.band(19.297,.876,.213,.798,WHITE,'frame')
    fascia(f,-1.78,l+1.27,t-1.036,2.11,1.36)


def gymnasium(w,p,t):
    q,a,length,width=rectangle(p)
    # Use the street corner of the oriented plan as a common datum.
    a-=pi
    def pt(x,y):return shift(q,a,x-length/2,y-width/2)
    def rect(x,X,y,Y):return Polygon([pt(x,y),pt(X,y),pt(X,Y),pt(x,Y)])
    lo=p.difference(rect(13.059,length-18.741,-.52,2.70))
    w.slab(lo,.001,6.295,DARK,'slate')
    w.slab(p,6.295,t,'adaca2','stone')
    add_walls(w,[(lo,.001,6.295),(p,6.295,t)])
    for i in range(10):
        x=13.427+i*(length-18.74-13.903)/9
        add_walls(w,[(rect(x-.38,x+.38,-.18,1.84),0,6.48)])
    street(w,pt(0,0),a,length,t)
    front(w,pt(length,0),a+pi/2,width,t)
    inside(w,pt(length,width),a+pi,length,t)
    inside(w,pt(0,width),a+3*pi/2,width,t)
    gym_roof(w,q,a+pi,length,width,t)
