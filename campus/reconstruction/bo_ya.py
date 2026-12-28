"""Bo Ya Town. Staggered shared frames, open landings and roof services.

The photographs of the clock and the Arts Hill pool resolve two facades well
enough to follow their rhythm. Other wings use the same construction family.
Dimensions, floor heights, the backs and all service equipment are estimates.
"""
from math import cos,sin,pi
from random import Random
from shapely.geometry import Polygon,Point
from .model import shift,edges,parts,shade
from .facade import Elevation,WHITE,METAL,TRIM
from .land import rail

GRAPHITE='474645'
CERAMIC='dfdfd8'
ALUMINIUM='4c5154'
SPANDREL='6b6361'

# Approximate run lengths in room pitches, bottom to top. A negative span
# marks an ochre surround. This follows the long view past the clock.
CLOCK=[
    [-3.67,3.23,2.9],
    [2.49,3.95,1.74,-1.66],
    [3.68,-3.07,3.25],
    [2.49,3.27,1.94,2.22],
    [-3.72,3.11,2.78],
    [2.54,3.23,-1.988,1.541]]
POOL=[
    [-2.29,3.11,2.24,3.91,-2.43,2.08],
    [-3.73,2.07,1.88,1.96,-2.07,3.68],
    [2.07,2.32,2.35,-3.19,3.72,1.82],
    [2.87,2.49,3.75,2.15,-2.27,2.31],
    [2.51,2.87,-2.53,3.07,2.07,2.92],
    [-3.86,2.04,2.44,3.16,1.91,-2.59]]
def section(f,start,end):
    return Elevation(f.w,f.at(start),f.a,end-start,f.base)

def stair(f,t,n,accent,reverse=False):
    """Dark stair shaft, opening lights and double-height drying balconies."""
    l=f.l
    core=l*.52
    x=l-core*.5 if reverse else core*.5
    h=t/n
    f.band(t*.5,.079,t,.184,'383434','slate')
    f.box(x,t*.5,.473,core,t+.176,.972,'515056','slate')
    open_x=(l-core)/2 if reverse else (core+l)*.5
    f.box(x,t+.63,.052,core+.126,1.433,1.842,'54504e','slate')
    for k in range(n):
        z=k*h
        width=core-.22
        f.glass(x,z+h*.519,.998,width,h*.707,4,'426474',.064,True)
        f.box(x,z+1.21,1.112,width+.02,.052,.047,'333b3e','metal')
        if k%2:
            for j in (1,2):
                u=x+width*(j-1.5)*.25
                f.brace(u-width*.122,z+1.266,u+width*.122,z+1.266,1.253,.065,.298,ALUMINIUM)
                f.box(u,z+1.684,1.276,width*.228,.743,.065,'325064','glass',2)
        if k%2==0 or k==n-1:
            f.box(open_x,z+.058,.912,l-core,.223,1.84,WHITE,'frame')
            f.box(open_x,z+.398,1.759,l-core,.539,.208,accent,'brick')
            f.box(open_x,z+1.183,1.744,l-core,.059,.097,'635953','metal')
            f.box(open_x,z+.764,1.741,l-core,.811,.079,'525553','screen')
            for j in range(18):
                f.box(open_x+(l-core-.13)*(j-8.5)/18,z+.81,1.833,.031,.757,.03,'434642','metal',1)
            f.glass(open_x,z+1.462,.217,(l-core)*.61,2.542,2,'33444d',.064)
            for j in range(3):
                f.box(open_x,z+2.465,.659+j*.333,l-core-.26,.041,.046,'a5a3a3','metal',1)
        else:
            f.box(open_x,z+.13,.48,l-core,.241,.841,'756856','stone')
            f.box(open_x,z+.664,.938,l-core,.055,.067,SPANDREL,'metal')
    f.box(open_x,t,.938,l-core,.347,1.96,WHITE,'frame')
    f.box(x,t+.039,.607,core+.26,.267,1.322,'625d5a','slate')

def end(f,t,n,number):
    """White end piers beside a deep continuous vertical screen."""
    l=f.l
    f.band(t*.5,.018,t,.11,'adaba6','stone')
    center=l*.491
    width=l*.663
    f.box(center,t*.485,.27,width,t*.976,.568,'53565a','slate')
    for x,i in ((l*.088,0),(l*.918,1)):
        f.box(x,t*.5,.555,l*.163,t+.112,1.157,CERAMIC,'frame')
        f.box(x,t-.061,.873,l*.184,.298,1.676,WHITE,'frame')
        for j in range(n):
            f.box(x,t*(j+.581)/n,1.18,.693,1.43,.123,'787f7e','screen',1)
    if l>8.61:
        m=max(3,int(l*.677))
        for j in range(m):
            u=center+width*((j+.5)/m-.5)
            f.box(u,t*.52,.643,.047,t-.736,.136,'777877','metal',1)
        for k in range(n):
            z=(k+.53)*t/n
            f.glass(center-width*.36,z,.607,.811,1.82,1,'36525d',.059,True)
            f.box(center,z-1.366,.598,width,.044,.079,'494744','metal',1)
        f.band(t+.462,.77,.98,1.843,WHITE,'frame')
    if number:
        f.sign(f.w.key,t-2.34,.813,min(3.05,l*.49),1.244,'eeeade',center+.24)

def lobby(f,h,accent):
    f.band(h*.5,.08,h,.17,'463f3c','slate')
    n=max(3,round(f.l/4.054))
    step=f.l/n
    door=n//2
    for j in range(n):
        x=(j+.5)*step
        f.box(x-step/2+.148,h*.49,.866,.311,h,1.856,'e6e6db','frame')
        if j!=door:
            f.glass(x+.08,h*.495,.211,step-.544,h-.358,3,'405f69',.059,True)
        else:
            f.door(x,.055,.207,min(4.3,step-.343))
            f.box(x,h-.239,1.548,step*1.47,.267,3.247,'dfd8c7','stone')
            f.box(x,h-.443,3.103,step*1.46,.516,.213,accent,'timber')
            f.sign(f.w.key+'   '+f.w.meta[f.w.key]['name'],h-.45,3.254,step*.77,.42,'f4f0e9',x)
            for s in (-1,1):
                f.box(x+step*.615*s,h*.44,2.852,.14,h*.88,.166,'494440','metal')

def window(f,x,pitch,y,k,opening,jamb,j):
    dist=.249 if opening else 1.097
    glass=pitch*.783
    sign=1 if j%2 else -1
    x+=(-.045 if j%2 else .045)*pitch
    shade_color='476172' if j%3 else '425966'
    f.glass(x,y,dist,glass,2.191,2,shade_color,.062)
    f.box(x+glass*sign*.47,y,dist+.046,.103,2.186,.168,'55585a','metal')
    f.box(x+glass*.218*sign,y+.542,dist+.084,glass*.451,.063,.087,'333e44','metal',1)
    if not opening:
        f.box(x,y-.539,1.222,glass,.041,.049,'566069','metal',1)
        if (j+3*k)%5==2:
            f.w.item('box',f.at(x+sign*glass*.228,1.281),f.base+y+.227,glass*.392,.063,.61,'33515d',f.a+.276*sign,'glass',1)
    else:
        # Drying rail and separate bars along the half-height open balcony.
        f.box(x,y-.284,1.29,glass+.229,.047,.061,'515351','metal')
        f.box(x,y-1.113,.855,pitch,.159,1.48,'b4aca0','stone')
        f.box(x,y+.776,.928,glass,.044,.054,'88847b','metal',1)
        for m in range(9):
            f.box(x+glass*(m/8-.5),y-.673,1.292,.024,.791,.029,'45494e','metal',1)
        if (k+j)%4==0:
            f.box(x+glass*.181,y+.398,.94,.341,.688,.09,'b8b2a3','fabric',1)
    if jamb:
        f.box(x+sign*glass*.579,y,.66,.137,2.577,1.312,SPANDREL,'stone')

def rhythm(f,z,h,k,n,accent,pattern,seed):
    """Frames overlap multiple room bays, separate from the slab edge."""
    l=f.l
    margin=.098
    step=(l-2*margin)/n
    if pattern:
        row=pattern[k%6]
    else:
        rng=Random(seed*231+k)
        row=[]
        remaining=n
        while remaining>0:
            m=min(remaining,rng.choice((2,2,3,4)))
            if remaining-m==1:m+=1
            row.append(m*(-1 if rng.random()<.238 else 1))
            remaining-=m
    length=sum(abs(x) for x in row)
    start=margin
    for i,pair in enumerate(row):
        size=abs(pair)*(l-2*margin)/length
        joint=min(.572,.169*step) if (k+seed+i*2)%6==0 else .106
        d=1.617+((k*5+i+seed)%3)*.089
        tone=accent if pair<0 else 'f2f0ea'
        x=start+size/2
        width=max(.481,size-joint)
        for side in (-1,1):
            f.box(x,z+side*h*.363,d-.347,width,.196,1.12,tone,'frame')
            f.box(x+side*(width/2-.115),z,d-.346,.219,h*.739,1.11,tone,'frame')
        if (i+k+seed)%3==0 and width>4.48:
            # A contrasting fin steps in or out at the next room.
            fin=round((x-margin)/step)*step+margin
            f.box(fin,z,d-.19,.131,h*.698,1.112,accent if pair>0 else 'd4cebb','frame')
        start+=size

def bays(f,base,t,n,accent,seed,pattern):
    l=f.l
    h=(t-base)/n
    count=max(2,round(l/2.818))
    pitch=l/count
    f.band((base+t)*.5,.11,t-base,.231,'827b6e','stone')
    for k in range(n):
        z=base+(k+.5)*h
        f.band(z-.433*h,.614,h*.177,1.346,'4f4843','slate')
        f.band(z+.437*h,.611,h*.162,1.348,'49443f','slate')
        for j in range(count):
            x=pitch*(j+.5)
            flag=(k*3+j*5+seed)
            open_bay=(flag%7==0 or (pattern is POOL and flag%4==1))
            if j%2==1:
                # Ventilated service column and painted horizontal louvres.
                u=x-pitch*.5
                f.box(u,z,.611,pitch*.283,h*.799,1.216,'46494a','screen')
                f.box(u,z+.35,.833,pitch*.269,.794,.438,'afafaa','hvac',1)
                for r in range(9):
                    f.box(u,z-1.032+r*.257,1.323,pitch*.281,.063,.196,'7b8382','metal',1)
            window(f,x,pitch,z,k,open_bay,j%2==0,j)
        rhythm(f,z,h,k,count,accent,pattern,seed)
    f.band(t-.045,.982,.203,2.15,WHITE,'frame')
    f.band(base+.147,1.09,.26,2.29,'bcb8af','stone')

def facade(f,b,t,n,idx):
    key=f.w.key
    if b:
        f=Elevation(f.w,f.start,f.a,f.l,b)
        t-=b
    from .residence_fronts import facade as south
    if south(f,t,n):return
    number=int(key[1:])
    accent=f.w.meta[key]['accent']
    l=f.l
    if l<1.9:return
    if l<20:
        end(f,t,n,l>10 and idx%2==0 and key!='V26')
        return
    pool=key=='V16' and 1.23<f.a<1.398 and l>60
    clock=key=='V25' and 2.44<f.a<2.61 and l>48
    seed=number*13+idx*19
    # The seven- and eight-level buildings have a recessed entry level.
    # Keep a low threshold and the smaller stepped end screens on shorter wings.
    low=t/n if n>=7 else 0
    if low:lobby(f,low,accent)
    left,right=.763,l-.763
    if l>=37:
        near=clock or pool or (number+idx)%2==0
        width=min(11.53,l*.197)
        if clock:
            width=12.88
            accent='dda357'
        if near:
            x0=8.699 if clock or pool else .985
            x1=x0+width
            if x0>4:bays(section(f,.516,x0-.177),low,t,n-int(bool(low)),accent,seed+3,None)
            stair(section(f,x0,x1),t,n,accent)
            left=x1+.78
        else:
            stair(section(f,l-width-.634,l-.634),t,n,accent,True)
            right=l-width-1.38
    f.box(.26,t*.5,.713,.596,t+.347,1.492,'e5e4df','frame')
    f.box(l-.269,t*.5,.694,.587,t+.346,1.486,'e6e3dc','frame')
    f.box(left-.365,(low+t)*.5,.816,.734,t-low+.443,1.706,WHITE,'frame')
    f.box(right+.367,(low+t)*.5,.81,.735,t-low+.439,1.696,WHITE,'frame')
    span=section(f,left,right)
    bays(span,low,t,n-int(bool(low)),accent,seed,POOL if pool else CLOCK if clock else None)
    if low==0 and l>39:
        x=(left+right)*.5
        if not clock:
            f.box(x,1.627,1.96,5.88,3.254,.593,'53524c','slate')
            f.glass(x,1.531,2.309,4.74,2.698,4,'3d5963',.079,True)
            f.box(x,2.98,3.131,6.011,.192,2.187,WHITE,'frame')
            f.box(x,2.791,4.101,5.936,.422,.24,accent,'timber')
            f.sign(key+'  '+f.w.meta[key]['name'],2.796,4.259,2.741,.387,'fafafa',x)
            for s in (-1,1):f.box(x+s*.18,1.297,2.49,.04,.53,.053,'c1c1bc','metal',1)
    f.band(t+.33,.771,.847,1.755,'e5e5df','frame')
    f.band(t+.797,.698,.116,1.969,WHITE,'frame')
    if number>22 and (l>=39 or (key=='V26' and 30<l<38)):
        # The overhanging upper beam runs between the corners of the roof.
        f.band(t+2.033,-1.439,.189,5.143,'e6e5dd','frame')
        f.band(t+2.091,-1.603,.131,3.843,'837c73','roof')
        for j in range(max(2,round(l/3.555))):
            x=l*(j+.4)/max(2,round(l/3.555))
            for d in (-3.07,.104):
                f.box(x,t+1.285,d,.151,1.621,.192,'635f5b','metal')
        f.band(t+2.407,.571,.036,.043,'847d71','metal',1)

def roof(w,p,t):
    """Tanks, drying frames and plant on each wing of the L-shaped buildings."""
    code=int(w.key[1:])
    rng=Random(192+code)
    w.slab(p.buffer(-.117,join_style=2),t,t+.073,'a7a69e','roof')
    w.rim(p,t,t+.659,.147,'c5c5bd','stone')
    w.rim(p.buffer(.013),t+.651,t+.698,.196,'eeeae3','frame')
    for j in (.88,1.27):
        w.rim(p.buffer(-j,join_style=2),t+.106,t+.247,.123,'797b78' if j==.88 else 'c4c4bb','metal')
    if 15<=code<=22:
        from .residence_fronts import solar_rails
        solar_rails(w,p,t)
        return
    # Pick two distinct wing axes. Reject corners that extend off a roof
    # instead of continuing a rectangular bank over the open courtyard.
    axes=[]
    used=[]
    count=0
    if code==26:
        # The water tanks rise above the lower roof in both clock views.
        for j in range(3):
            v=shift((-86.978,45.391),1.099,-2.27*j)
            w.pole(v,t+.142,t+2.117,.928,'a3adb2','metal')
            for m in range(8):
                w.pole(v,t+.293+m*.218,t+.357+m*.218,.966,
                       '697077' if m%2==0 else 'c2c9c8','metal')
            w.pole(v,t+2.119,t+2.192,.882,'dcddd1','metal')
            used.append(Point(v).buffer(1.018))
    for q,a,l in sorted(edges(next(parts(p.simplify(.18)))),key=lambda row:-row[2]):
        if l<28 or any(abs(cos(a-y))>.784 for y in axes):continue
        axes.append(a)
        n=max(3,round(l/4.128))
        for j in range(n):
            x=l*(j+.5)/n
            center=shift(q,a,x,7.023)
            slab=Polygon([shift(center,a,u,v) for u,v in [(-1.867,-2.796),(1.867,-2.796),(1.867,2.797),(-1.867,2.797)]])
            if not p.contains(slab) or any(g.intersects(slab) for g in used):continue
            used.append(slab)
            w.box(center,t+.177,3.724,5.291,.171,'c2bdaf',a,'stone')
            if count==0:
                w.box(center,t+1.278,3.79,5.279,2.367,'aeaaa0',a,'stone')
                w.box(center,t+2.517,4.056,5.518,.209,'dcdad1',a,'frame')
                w.box(shift(center,a,0,-2.681),t+1.461,2.823,.149,1.462,'5f6467',a,'screen')
            elif j%6 in (1,2):
                for d in (-1.26,1.26):
                    v=shift(center,a,0,d)
                    w.pole(v,t+.29,t+2.173,1.009,'969ca0','metal')
                    w.pole(v,t+2.174,t+2.302,.898,'b4b6b6','metal')
                    for k in range(10):
                        h=t+.337+k*.19
                        w.pole(v,h,h+.04,1.032,'c9cbd0' if k%2 else '616a70','metal',1)
            elif j%6 in (0,3):
                w.box(center,t+.934,2.418,3.853,1.388,'e5e7e5',a,'hvac')
                w.box(shift(center,a,1.22,0),t+.883,.076,3.431,1.105,'707475',a,'screen')
                for k in (-1,1):
                    v=shift(center,a,0,.909*k)
                    w.pole(v,t+1.608,t+1.678,.73,'586364','metal')
                    for i in range(4):
                        angle=.7854*i+rng.random()*.093
                        w.box(v,t+1.694,1.34,.052,.071,'868b8c',angle,'metal',1)
            else:
                for k in range(4):
                    angle=.211
                    v=shift(center,a,0,(k-1.5)*1.227)
                    w.item('box',v,t+.999,3.536,1.17,.093,'4c5c6d',a,'solar',0,angle)
                    for off in (-1.47,1.47):
                        w.box(shift(v,a,off),t+.682+.104*off,.082,.12,1.003+.22*off,'929797',a,'metal',1)
            count+=1
