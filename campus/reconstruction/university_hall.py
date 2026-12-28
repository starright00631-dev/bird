"""The perforated roof screen and long entrance flight of University Hall."""
from math import cos, sin, pi
from shapely.geometry import Polygon, Point, LineString
from .facade import WHITE, TRIM
from .model import shift,TAU,rectangle
from .land import rail,outline
from .landmarks import stairs,drum


def hall(f,t):
    l=f.l
    if l<9:
        f.band(t/2,.12,t,.32,'d8d5cb','stone')
        return
    main=f.a<-2 and l>54
    end=-.8<f.a<-.55
    n=round(l/1.46)
    f.band(2.265,.047,4.56,.106,'575659','slate')
    if not end:
        f.glass(l*.5,2.202,.188,l,4.234,n,'30535f',.088,True)
    high=t-4.362
    f.band((high+3.95)/2,.136,high-3.91,.371,'55565a','slate')
    for j in range(n//2):
        # Irregular white slashes on the dark tiled wall of the hall.
        d=(j+.5)*2*l/n
        rise=1.91+(j*7%5)*.77
        direction=.34-(j*7%4)*.224
        if j%3==1:
            f.brace(d,4.116,d+direction*rise,4.116+rise,.591,.14,.18,'d7d8ce')
        elif j%4==2 or j%5==2:
            f.brace(d,high,d,high-rise*.86,.56,.22,.17,'c6c2b8')
        else:
            f.brace(d,high,d+direction*rise,high-rise,.57,.18,.16,'dfded7')
    f.band(4.061,.476,.217,1.16,'8c8981','metal')
    # Deep soffit and a two-layer aluminium veil. At close range see the
    # dark mesh between projecting vertical fins and the pattern of slots.
    f.box(l*.5,high,1.529,l+5.962,.373,3.532,TRIM,'frame')
    f.box(l*.5,high+2.336,.83,l+4.561,4.486,1.792,'92928e','metal')
    f.box(l*.5,high+2.366,2.593,l+5.585,4.547,.143,'afb2ae','screen')
    width=l+5.84
    count=round(width/1.658)
    pitch=width/count
    for j in range(count):
        x=pitch*(j+.5)-2.92
        f.box(x,high+1.115,2.903,pitch-.02,2.194,.183,'e6e6e2','frame')
        f.box(x,high+3.346,2.901,pitch-.02,2.218,.183,'e1e3e1','screen')
        f.box(x-pitch*.5,high+2.26,2.938,.065,4.589,.172,TRIM,'metal')
        h=high+.47+(j*3%7)*.192
        if j%5!=1:
            f.box(x,h,3.01,pitch*.715,.055,.048,'686e71','metal')
        f.box(x,high+3.77,2.77,pitch-.05,.104,.449,'b4b7ae','metal',1)
        for i in range(4):
            f.box(x+(i-1.5)*.377,high-.192,1.517,.026,.061,3.52,'989585','metal',1)
    for h in (high+.15,high+2.226,t+.092,t+.317):
        f.box(l/2,h,2.862,width,.093,.277,'d1d5d2','metal')
    if main:approach(f)
    elif end:loading(f)
    else:
        if f.a>2:
            f.band(4.5,2.29,.463,4.717,WHITE,'frame')
            f.band(4.196,2.331,.178,4.652,'955934','timber')
            for j in range(7):
                f.box((j+.5)*l/7,2.28,3.09,.654,4.56,.921,TRIM,'frame')
            f.door(l*.411,.127,.564,5.17)
            f.glass(l*.5,8.114,.434,l*.62,5.413,20,'334454',.077,True)


def approach(f):
    w=f.w
    a=54.4
    b=39.71
    end=10.248
    offset=3.647
    width=5.173
    low=.139
    high=3.874
    stairs(w,f.at(a,offset),f.at(b,offset),low,high,width,False,'988e80')
    def rect(x,X,d,D):return Polygon([f.at(x,d),f.at(x,D),f.at(X,D),f.at(X,d)])
    deck=rect(end,b,.954,6.282)
    w.slab(deck,.121,high,'b8b4a9','paving')
    w.access.setdefault('decks',[]).append([outline(deck),high])
    w.exclusion.append(rect(4.,f.l,.031,8.013))
    # Treads have a line of reflective full height panes on the inner side.
    for j in range(21):
        x=b+(a-b)*(j+.5)/21
        z=low+(high-low)*(a-x)/(a-b)
        top=7.41+(a-x)*.115
        f.glass(x,(z+top)/2,.814,(a-b)/21,top-z,1,'243e4b',.042)
        f.box(x,(z+top)/2,.886,.041,top-z,.071,'273439','metal',1)
    f.glass((end+b)/2,6.672,.889,b-end,5.557,23,'34535f',.08,True)
    f.door(31.316,high,.993,6.123)
    f.door(19.318,high,1.167,5.303)
    stairs(w,f.at(3.045,offset),f.at(end,offset),low,high,width,False,'b2a797')
    rail(w,f.at(end+.03,6.167),f.a,b-end-.086,high,1.108,True)
    f.box((end+b)*.5,3.57,6.209,b-end,.589,.306,'cfccc2','stone')
    # Sloping cream surround leaves the glazed stair visible below.
    x1=4.143
    x2=f.l-.48
    f.brace(x1,11.541,x2,5.567,2.649,3.071,1.229,'ede8da')
    f.brace(x1,9.997,x2,4.019,1.666,.342,3.311,'797c81')
    f.brace(x1,13.102,x2,7.128,2.648,.151,1.324,'c9c6bd')
    for k in (-.506,.541):
        f.brace(x1,11.541+k,x2,5.567+k,3.271,.029,.052,'858789')
    for j in range(34):
        m=(j+.5)/34
        z=11.541-5.974*m
        f.box(x1+(x2-x1)*m,z,3.274,.025,3.016,.015,'939089','metal',1)
    f.sign('大学会堂    UNIVERSITY HALL',9.369,3.313,10.776,.586,'555455',27.97)
    for x in (58.536,69.34):
        f.box(x,2.164,1.153,.875,4.288,1.973,'646264','slate')
    f.door(65.672,.102,.389,4.38)


def loading(f):
    # Sunken service face towards the street with a stepped side entrance.
    f.band(1.87,.046,3.79,.197,'8e8882','stone')
    f.box(8.136,4.4,1.936,12.14,.286,4.222,'c9c3bb','stone')
    for j in range(5):
        x=2.286+j*2.901
        f.box(x,2.244,3.441,.532,4.407,.582,'b5afa4','stone')
        if j<4:f.box(x+1.453,1.801,.218,2.48,3.293,.216,'797772','screen')
    f.door(29.242,.086,.355,2.89)
    f.box(31.264,3.22,1.146,5.711,.21,2.595,'787873','metal')
    for x in (16.81,18.24,19.67):
        f.box(x,2.287,.319,.894,.974,.521,'bab8ad','hvac')
        f.box(x,2.341,.586,.769,.712,.086,'3b4750','screen')


def roof(w,p,t):
    q,a,l,d=rectangle(p)
    def pt(x,y):return shift(q,a,x,y)
    c=pt(18.286,-.043)
    r=9.46
    # The service court is bordered by a wide pale metal plane at the
    # street end. Duct runs feed the circular light on the opposite end.
    field=p.buffer(2.83,join_style=2)
    room=Polygon([pt(x,y) for x,y in [(-19.61,-17),(31.9,-17),(31.9,16.93),(-19.61,16.93)]])
    w.slab(field.difference(room),t+.033,t+.431,'eae8e2','frame')
    w.slab(room,t+.035,t+.137,'928e88','roof')
    w.rim(field,t+.367,t+.52,.242,'cfcdc6','metal')
    w.rim(room,t+.11,t+.453,.217,'dfded4','frame')
    drum(w,c,r+.716,t+.091,t+.483,'827969')
    drum(w,c,r+.39,t+.482,t+1.071,'b7b6ae')
    drum(w,c,r+.526,t+1.031,t+1.241,'dcdacf','metal')
    drum(w,c,r-.02,t+1.223,t+1.258,'666d6c','glass')
    for j in range(36):
        ang=j*TAU/36
        w.bar((*shift(c,ang,1.056),t+1.289),(*shift(c,ang,r),t+1.289),.068,.09,'a29d8b','metal',1)
    for r0 in (1.11,5.34,7.39):
        w.rim(Point(c).buffer(r0,quad_segs=28),t+1.272,t+1.353,.095,'968e82','metal',1)
    for j in range(5):
        x=-17.447+j*4.88
        for k in (-1,1):
            for m in (0,1):
                u=pt(x,k*(6.731+m*5.2))
                w.box(u,t+1.481,3.712,4.253,2.736,'c7c8be',a,'hvac')
                w.box(u,t+2.931,3.764,4.284,.175,'d1d2c9',a,'metal')
                for s in (-.816,.816):
                    for h in (-.963,.963):
                        v=shift(u,a,s,h)
                        w.pole(v,t+2.986,t+3.09,.67,'666967','metal')
                        w.pole(v,t+3.084,t+3.112,.179,'939496','metal',1)
        for s in (-1,1):
            w.box(pt(x,2.699*s),t+.862,2.05,2.94,1.292,'969996',a,'metal')
            w.box(pt(x,3.171*s),t+1.496,1.75,.83,.142,'707678',a,'screen')
    for i in range(6):
        y=14.955-i*.532
        w.box(pt(6.419,y),t+.658,50.56,.269,.28,'929895',a,'metal')
