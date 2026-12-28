"""Individual light and panel order for the teaching-court returns.

Looking at the gallery, the leftmost bay is 0. Lists go from the lowest
row upwards. Blind colour and the tilt of sashes describe one photographic
appearance, not which windows are open today.
"""
from math import pi
from .facade import WHITE
from .model import shift,shade

# The half-bay at the right return is glass only.
PANEL_ROWS={
 'T1':((0,2),(0,3),(1,3)),
 'T2':((0,2,4,6),(1,4,7),(0,2,5,7)),
 'T3':((0,2,4,6),(1,4,7),(0,2,5,7)),
}
BLINDS={
 'T1':{(0,1),(1,1),(2,2)},
 'T2':{(0,0),(0,1),(0,2),(0,3),(0,6),(0,7),(0,8),(1,1),(2,3)},
 'T3':{(1,1),(2,5),(2,7)}
}
VISO='313b41'

def safety_grille(f,x,z,width,h):
    """Baluster row behind the bottom third of the classroom opening."""
    count=max(2,round(width/.122))
    for j in range(1,count):
        f.box(x-width*.5+j*width/count,z+h*.5,.323,.018,h,.024,'364145','metal',2)
    f.box(x,z+h,.337,width,.043,.046,'353f46','metal',1)

def awning(f,x,sill,width,h):
    """Tipped out at the lower edge around a horizontal hinge."""
    from math import cos,sin
    tilt=.215
    left=x-width/2
    near=.278
    top=sill+h
    def near_face(u,v):return (*f.at(u,near+(top-v)*sin(tilt)),top-(top-v)*cos(tilt))
    for side in (left+.025,x+width/2-.025):
        f.w.bar(near_face(side,sill),near_face(side,top),.047,.048,VISO,'metal',1)
        f.w.bar((*f.at(side,.313),sill+.144),near_face(side,sill+.36),.022,.025,'a6a7a5','metal',1)
    for z in (sill,top):f.w.bar(near_face(left,z),near_face(x+width/2,z),.043,.049,VISO,'metal',1)
    f.w.face([near_face(left,sill),near_face(x+width/2,sill),near_face(x+width/2,top),near_face(left,top)],
             '2c5260','glass',1)
    f.box(x,sill+.048,near+h*sin(tilt)+.04,.171,.026,.048,'a7ada9','metal',1)

def classroom(f,x,z,pitch,h,clad,blue,opened,rail,panel=False):
    left=x-pitch/2
    tan=pitch*.431 if clad else 0
    if tan:
        f.box(left+tan*.5,z,.261,tan,h,.387,'c78952' if not panel else 'bb7748','surface')
        for r in (-.219,.228):
            f.box(left+tan*.5,z+h*r,.463,tan,.028,.046,'674736','metal',1)
    l=left+tan+.053
    w=pitch-tan-.108
    # Dark reveal, transom and pair of bottom lights. Clerestories are
    # visually separate from the turquoise blinds in the room.
    f.box(l+w*.5,z,.13,w+.141,h,.131,'2e3438','metal')
    lower=z-h*.5
    t1=lower+h*.286
    t2=lower+h*.778
    mid=(t1+t2)*.5
    f.glass(l+w*.5,(z+h*.5+t2)*.5,.224,w,h*.222,1,'3e5e65',.057)
    f.glass(l+w*.5,lower+h*.143,.224,w,h*.286,1,'3f6765',.061)
    count=2 if w>1.24 else 1
    glass='2eb1cc' if blue else ('3e5865' if panel else '436e75')
    f.glass(l+w*.5,mid,.216,w,t2-t1,count,glass,.051)
    for top in (t1,t2):
        f.box(l+w*.5,top,.301,w,.074,.091,VISO,'metal')
    if opened:awning(f,l+w-w/(count*2),t1+.023,w/count-.022,t2-t1-.038)
    if blue:f.box(l+w*.5,t1+.059,.305,w-.04,.033,.051,'b9c8c6','metal',1)
    if rail:safety_grille(f,l+w*.5,lower+.043,w,h*.274)

def bays(f,base,top,levels,n,entrance=False):
    h=(top-base)/levels
    key=f.w.key
    pitch=f.l/(n if entrance else n-.427)
    for k in range(levels):
        z=base+(k+.5)*h
        panels=PANEL_ROWS[key][k]
        for i in range(n):
            size=min(f.l-i*pitch,pitch)
            x=i*pitch+size*.5
            if entrance:
                tan=i%2==(0 if f.start[0]<120 else 1)
                show=False
                opened=i in (1,3,4,7)
            else:
                tan=i in panels
                show=(k,i) in BLINDS[key]
                opened=(k,i) in ((0,3),(1,2),(1,5),(2,0),(2,2),(2,6))
            classroom(f,x,z,size,h-(.463 if entrance else .626),tan,show,opened,
                    (i not in (5,8) if entrance else i<=5),entrance)
            fin=.128 if i else .295
            f.box(i*pitch,z,.607,fin,h,.745,WHITE,'frame')
            f.box(i*pitch,z-.048,.98,fin+.017,h-.486,.026,'e1e0db','metal',1)
    f.box(f.l,(base+top)*.5,.493,.146,top-base,.996,WHITE,'frame')
    for k in range(levels+1):
        t=base+h*k
        size=.645 if not entrance else .543 if not k else .144
        f.band(t,.479,size,1.177,WHITE,'frame')
        f.band(t-size*.5,.697,.063,.629,'b5b3ac','metal',1)
        f.band(t+size*.5-.048,.831,.038,.494,'d6d4ce','frame',1)
