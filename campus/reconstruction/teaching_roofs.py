"""Plant decks behind the ochre teaching wings.

The zoomed university tour shows arrays along the street half of each roof,
a high spine on concrete posts and a separate lower service lane with cooling
equipment and red pipe runs. Individual service runs are illustrative.
"""
from math import atan2,dist
from shapely.geometry import Point
from .model import parts,edges,shift
from .facade import Elevation,WHITE,TRIM
from .court_wings import rect

def cabinet(f,x,d,z,wide=True):
    """Condensers stand on a short metal shoe above the pipework."""
    w=f.w
    width=1.662 if wide else .976
    for side in (-1,1):
        f.box(x+side*width*.373,z+.126,d,.123,.221,1.179,'818581','metal')
    f.box(x,z+.92,d,width,1.461,.956,'dddfd7','hvac')
    for sign in (-1,1):
        f.box(x,z+.893,d+sign*.496,width-.121,1.16,.047,'939993','screen',1)
    for off in ((-.4,.4) if wide else (0,)):
        pt=f.at(x+off,d)
        w.pole(pt,z+1.621,z+1.693,.341,'565e62','metal')
        w.pole(pt,z+1.692,z+1.711,.095,'bec5c0','metal',1)
        for j in range(4):
            w.box(pt,z+1.713,.651,.023,.025,'b6bdbb',f.a+.785398*j,'metal',1)

def array(f,x0,x1,d,width,z,tilt=.056):
    w=f.w
    count=max(1,round((x1-x0)/1.057))
    rows=round(width/1.669)
    pitch=(x1-x0)/count
    band=width/rows
    for i in range(count):
        x=x0+(i+.5)*pitch
        for j in range(rows):
            y=(j+.5)*band-width/2
            # The frame itself has a silver return below the blue glazing.
            center=f.at(x,d+y)
            h=z+.164+x*tilt-x0*tilt
            w.item('box',center,h,pitch-.008,band-.007,.078,'b6bdbb',f.a,'metal',0,tilt)
            w.item('box',center,h+.041,pitch-.056,band-.052,.032,'3e5373',f.a,'solar',0,tilt)
        if i%2==0:
            f.box(x,z+(h-z)*.46,d,.066,h-z,width-.29,'949da0','metal',1)

def mount(f,x,z):
    """Raised concrete boxes separating banks of solar panels."""
    f.box(x,z+.279,-3.794,4.795,.605,6.741,'c6c3b7','stone')
    f.box(x,z+.594,-3.794,4.058,.044,5.95,'7d786b','roof')
    f.box(x,z+.591,-2.153,2.68,.11,1.66,'635e54','screen')
    for side in (-1,1):
        f.box(x+side*2.316,z+.574,-3.794,.213,.184,6.671,'e2e1d9','frame')

def plant(w,p,t):
    # This is the long street axis. The short split in T1 has two angles.
    main=next(g for g,b,z,n,r in w.sites[w.key][0] if z>21)
    if w.key=='T1':
        q=(73.739,-148.231)
        r=(133.427,-142.767)
        a=atan2(r[1]-q[1],r[0]-q[0]);length=dist(q,r)
    else:
        q,a,length=next((q,a,l) for q,a,l in edges(next(parts(main.simplify(.15)))) if l>62)
    f=Elevation(w,q,a,length)
    roof=p.buffer(-.134,join_style=2)
    w.slab(roof,t,t+.067,'a09786','roof')
    w.rim(p,t,t+.378,.181,TRIM,'frame')
    w.rim(p.buffer(.012,join_style=2),t+.368,t+.433,.227,'d0d1cc','metal')
    for off in (1.266,1.612):
        w.rim(p.buffer(-off,join_style=2),t+.067,t+.25,.098,'7d7d71','metal',1)
    # On all three bars the panels are above the street elevation only.
    z=t+1.112
    f.band(z-.116,-3.668,.251,7.49,'bfb8a9','roof')
    f.band(z-.083,.095,.216,.216,'dbddd8','frame')
    for i in range(1,round(length/4)):
        x=i*4.01
        for u in (.998,6.831):
            f.box(x,t+.478,-u,.343,1.131,.398,'e0ded3','frame')
    k=w.key
    blocks={'T1':[(1.34,11.13),(31.578,length-1.64)],
            'T2':[(1.246,11.689),(21.883,57.622)],
            'T3':[(.86,15.21),(26.409,59.582)]}[k]
    for start,stop in blocks:
        groups=max(1,round((stop-start)/6.26))
        run=(stop-start)/groups
        for j in range(groups):
            array(f,start+run*j,start+run*(j+1)-.303,-3.157,5.432,z)
    for h in (13.907,18.989) if k=='T1' else (length-10.707,length-5.591):
        mount(f,h,z)
    # A red distribution line, silver cooling pipes and roof access pads.
    for offset,color,width,rise in ((-8.216,'9e4d43',.296,.411),(-8.782,'b4b4ac',.166,.204),
                               (-9.162,'c2c4bd',.187,.339)):
        stop=length-9.039
        f.box((4.056+stop)*.5,t+rise,offset,stop-4.056,width,width,color,'metal')
        for j in range(6,round(stop),4):
            f.box(j,t+rise,offset,.104,width*1.26,width*1.25,'797b76','metal',1)
    for j in range(12,round(length-8),2):
        f.box(j,t+.123,-10.26,1.877,.123,.874,'acac9b','paving',1)
    machines={
        'T1':[(7,4,-11.939),(27,5,-12.479),(42,4,-12.49)],
        'T2':[(5,5,-13.19),(29,4,-13.913),(49,6,-16.204)],
        'T3':[(4,4,-14.226),(31,4,-15.295),(51,5,-16.402)]}
    for start,count,d in machines[k]:
        for j in range(count):
            x=start+j*1.861
            if roof.covers(rect(f,x-.94,x+.94,d-1,d+1)):
                cabinet(f,x,d,t+.095,j%4!=2)
                f.box(x,t+.314,(d-9.167)*.5,.075,.069,abs(d+9.167),'7e8888','metal',1)
    # Short tanks and return risers at the roof service room.
    for x in (20.556,21.914,23.281):
        pt=f.at(x,-11.163)
        if not p.contains(Point(pt)):continue
        w.pole(pt,t+.14,t+1.41,.576,'a8adb0','metal')
        for y in range(5):
            w.pole(pt,t+.179+y*.269,t+.221+y*.269,.598,'828a8f','metal',1)
