"""Repeated facade assemblies. Every window is a visual reconstruction only."""
import math
from shapely.geometry import Point,LineString
from .model import shift, cos, sin, shade, rectangle, edges, parts
from .land import rail
from .circulation import trim

WHITE='f0efe9'
TRIM='e0ded5'
METAL='415260'
WARM='cfaa76'
DARK='5e6266'
GLASS='487688'

class Elevation:
    """A horizontal run along one facade. Positive depth projects towards the viewer."""
    def __init__(self,w,start,angle,length,base=0,*,clip=True):
        self.clip=clip
        self.base=base
        self.w,self.start,self.a,self.l=w,start,angle,length
    def at(self,x,d=0):
        return shift(self.start,self.a,x,-d)
    def box(self,x,z,d,length,height,depth,col,mat='surface',lod=0):
        z+=self.base
        if self.clip and trim(self,x,z,d,length,height,depth,col,mat,lod):return
        self.w.box(self.at(x,d),z,length,depth,height,col,self.a,mat,lod)
    def band(self,z,d,h,depth,col,mat='surface',lod=0):
        self.box(self.l/2,z,d,self.l,h,depth,col,mat,lod)
    def glass(self,x,z,d,length,h,n=1,col=GLASS,div=.06,split=False,lod=0):
        if length<.13 or h<.1:return
        # Vary panes independently as blinds and different sky views break the reflection.
        pitch=length/n
        for k in range(n):
            mid=x-length/2+(k+.5)*pitch
            tint=shade(col,self.w.rng.choice((.86,1,1,1.09,1.18,.96)))
            self.box(mid,z,d,pitch-.012,h,.095,tint,'glass',lod)
            self.box(mid-pitch/2,z,d+.049,div,h+.04,.102,METAL,'metal',max(lod,1))
        self.box(x+length/2,z,d+.05,div,h+.04,.102,METAL,'metal',max(lod,1))
        if split:
            self.box(x,z+h*.22,d+.062,length,.062,.084,METAL,'metal',1)
    def sign(self,text,z,d,width,height,color='eeeae1',x=None,bg=None):
        self.w.sign(self.at(x if x is not None else self.l/2,d),self.base+z,self.a,text,width,height,color,bg)
    def brace(self,x1,z1,x2,z2,d,width,depth,color=WHITE):
        v=math.hypot(x2-x1,z2-z1)
        self.w.item('box',self.at((x1+x2)/2,d),self.base+(z1+z2)/2,v,depth,width,
                    color,self.a,'frame',0,math.atan2(z2-z1,x2-x1))
    def door(self,x,b,d,width):
        self.glass(x,b+1.48,d,width,2.88,4,'426a76',.075,True)
        for s in (-1,1):
            self.box(x+s*.17,b+1.18,d+.144,.035,.57,.05,'bfc9c5','metal',1)
        self.box(x,b+2.92,d+.82,width+.53,.19,1.95,WHITE)
        self.box(x,b+.1,d+.79,width+.54,.20,1.89,'aaa9a2','stone')
        self.box(x,b+.04,d+1.94,width+.8,.08,.55,'c2bdb2','stone')
    def gallery(self,b,t,n,accent,depth=1.45):
        """Open upper galleries, recessed doors, steel sill and safety rail."""
        h=(t-b)/n
        count=max(1,round(self.l/4.4))
        pitch=self.l/count
        for floor in range(n):
            z=b+h*floor
            self.band(z+.13,depth*.47,.26,depth+.28,WHITE)
            self.band(z+.32,depth,.18,.12,TRIM)
            self.band(z+1.34,depth,.067,.076,'9e9989','metal')
            if z>.2:
                self.band(z+.84,depth,.89,.04,'75989a','balustrade')
            for j in range(count):
                x=(j+.5)*pitch
                self.box(x,z+h*.5,.03,pitch-.04,h-.12,.13,
                         accent if (floor+j//3)%3==0 else 'c6c1af','stone')
                self.glass(x+.28,z+h*.46,.15,pitch*.49,h*.68,2,'365362',lod=1)
                self.box(x-pitch/2+.12,z+h*.5,depth-.12,.21,h,.23,WHITE,'frame')
                if z>.2:
                    self.box(x,z+.86,depth,.042,1.02,.054,METAL,'metal',1)
        self.band(t,depth*.47,.23,depth+.55,WHITE)

def teaching(f,b,t,n,role,idx):
    key=f.w.key
    l=f.l
    h=(t-b)/n
    tan={'T1':'d5ad79','T2':'d3ab72','T3':'d2aa75','T4':'cca362',
         'T5':'dbb375','T6':'cea86d','T7':'d4af75','T8':'cea573','T29':'bc9868'}[key]
    if role=='bridge_link':
        # The lower T1–T3 connectors are open underneath.
        f.gallery(b,t,n,'d0bf92',.56)
        return
    if l<3.4:return
    if l<10 or (10<=l<17 and n>3 and key in ('T4','T5','T6','T7','T8')):
        f.band((b+t)/2,.06,t-b,.19,'98948b','brick')
        if l>5.8:
            for k in range(n):
                f.glass(l*.52,b+(k+.52)*h,.165,.74,h*.78,1,'527d90')
        return
    south=cos(f.a)>.35
    if role=='overhang_wing' or (key in ('T4','T5','T6','T7') and cos(f.a)<-.32 and n>4):
        f.gallery(b,t,n,{'T4':'c97941','T5':'e0b333','T6':'c55d3e','T7':'cc8a39'}.get(key,'cd8c4a'))
        return
    if key=='T29' and cos(f.a)<.35:
        f.gallery(b,t,n,'c5ad7a',.85)
        return
    low=min(n,2 if not b and n>4 else 1)
    if b<=.01:
        floor_h=h*low
        number=max(2,round(l/3.48))
        step=l/number
        for j in range(number):
            x=(j+.5)*step
            f.glass(x,floor_h*.5,.093,step-.17,floor_h-.24,2,'466979',.081,True)
            f.box(x-step/2+.14,floor_h*.5,.34,.4,floor_h,.72,WHITE,'frame')
            if j%2:
                f.box(x-step*.29,floor_h*.5,.26,step*.29,floor_h-.22,.41,'bd8961','brick')
        if low==2:
            f.band(h,.49,.33,1.09,WHITE)
            f.band(h+.54,.82,.76,.05,'86a09e','balustrade')
        f.band(floor_h-.18,.51,.32,1.07,WHITE)
        if l>=18 and south:
            f.door(l*.49,0,.49,4.1)
            f.sign(key+'   '+f.w.meta[key]['name'],3.31,.99,5.35,.52,'934f32',l*.49)
    else:low=0
    if n<=low:return
    # A projecting ceramic surround sits proud of the glass plane. The precise
    # number of panes between the returns varies with the measured edge length.
    margin=min(1.23,l*.075)
    usable=l-2*margin
    window=min(1.63,h*.46)
    sill=(h-window)*.5
    f.band(b+low*h+sill*.5,.27,sill,.6,tan,'brick')
    for k in range(low,n):
        z=b+(k+.5)*h
        f.glass(l/2,z,.079,usable,window+.06,max(2,round(usable/1.16)),'527080',.065)
        for x in (margin/2,l-margin/2):
            f.box(x,z,.268,margin,window+.005,.596,tan,'brick')
        f.box(l/2,z-window*.5,.37,usable,.08,.53,'847f71','metal',1)
        f.box(l/2,z+window*.5,.39,usable,.095,.57,'dedbd1','frame')
        if k<n-1:f.band(z+h*.5,.27,sill*2,.6,tan,'brick')
        else:f.band(t-sill/2,.27,sill,.6,tan,'brick')
        # The headers step across the long side of T4, visible from the island.
        split=(.29,.63,.46,.78,.54,.35)[(k+idx)%6]
        if l>19:
            begin=margin+usable*split if k%2 else margin
            end=l-margin if k%2 else margin+usable*split
            f.box((begin+end)*.5,z+window*.5+.08,.685,end-begin,.21,.55,WHITE,'frame')
            f.box(margin+usable*split,z,.682,.17,window+.35,.57,WHITE,'frame')
    if key in ('T1','T2','T3') and l>18 and not south:
        # Tall bays on the park elevation break the strip glazing.
        width=min(12.4,l*.37)
        x=l*.51
        for k in range(low,n):
            z=b+(k+.5)*h
            f.glass(x,z,.83,width,h-.19,6,'497885',.12,True)
            f.box(x,z+h/2,1,width+.75,.31,.59,WHITE,'frame')
        for j in range(5):
            f.box(x+(j-2)*width*.25,(t+b+h*low)/2,1.07,.29,t-b-h*low+.29,.66,WHITE,'frame')

def housing(f,b,t,n,role,idx):
    l=f.l
    info=f.w.meta[f.w.key]
    accent=info['accent']
    h=(t-b)/n
    from .residences import screen_wall, end_wall, outer_corner
    if role=='dorm_gatehouse_bridge':
        if l>=2:screen_wall(f,b,t,f.w.key)
        return
    if end_wall(f,b,t,n,accent):return
    if l<3.1:return
    if (l<15.6 or role=='dorm_link_core') and n>=3:
        f.band((t+b)/2,.11,t-b,.29,'e4e5df','stone')
        if l>6.2:
            for k in range(n):
                f.glass(l*.34,b+(k+.52)*h,.31,min(1.37,l*.17),h*.8,2,'446977')
            f.box(l*.21,(t+b)/2,.22,.72,t-b,.47,'666d70','stone')
        return
    if n<3:
        f.gallery(b,t,n,accent,.75)
        return
    # Balcony floors extend from the facade. A projecting frame can wrap
    # several bays. Dark returns and handrails remain visible from oblique views.
    count=max(2,round(l/5))
    step=l/count
    depth=1.78
    outer=depth-.1
    f.band((t+b)/2,.02,t-b,.13,'6a7171','stone')
    for k in range(n):
        z=b+k*h
        f.band(z+.12,depth*.5,.24,depth+.15,WHITE,'frame')
        if k==n-4:
            f.band(z+.3,depth*.54,.45,depth+.58,accent,'frame')
            f.band(z+h-.25,depth+.13,.236,.666,accent,'frame')
            for j in range(count):
                f.box((j+.5)*step,z+.97,depth+.15,step-.054,.96,.127,accent,'metal',2)
                f.box(j*step+.16,z+h*.5,depth+.19,.419,h,.731,accent,'frame')
        if k:
            for dz in (.5,1.17):
                f.band(z+dz,outer,.061,.071,'4c585d','metal',0 if dz>1 else 1)
            f.band(z+.78,outer-.035,.83,.038,'44545a','screen')
        for j in range(count):
            x=(j+.5)*step
            brick=j==0 or j==count-1 or (j+k+idx)%6==0
            wc='c9c9c2'
            f.box(x,z+h*.5,.14,step-.025,h-.2,.21,wc if brick else 'a6a4a0','stone')
            f.glass(x-step*.075,z+h*.505,.28,step*.63,h*.77,3 if step>4.45 else 2,'3f5a64',.064,True)
            f.box(x+step*.337,z+h*.58,.409,step*.135,h*.58,.28,'485459','screen',1)
            f.box(x-step*.5+.066,z+h*.5,depth*.51,.15,h,depth-.06,'c1c1b9','frame')
            if k:
                for dx in (-.38,-.12,.12,.38):
                    f.box(x+dx*step,z+.74,outer+.018,.032,.96,.04,'343c41','metal',1)
            if (j+k)%3==0:
                f.box(x+.34*step,z+h*.77,.56,.83,.5,.44,'bdc1bb','hvac',1)
                f.box(x+.34*step,z+h*.77,.8,.63,.35,.053,'596469','screen',1)
        f.band(z+h-.03,depth,.19,.27,WHITE,'frame')
    for j in range(count+1):
        f.box(j*step,(t+b)*.5,depth,.23,t-b+.42,.43,WHITE,'frame')
    f.band(t+.11,depth*.5,.3,depth+.49,WHITE,'frame')
    if role in ('dorm_high_wing','dorm_terrace_wing') and l>31 and n>=6 and b<.2:
        outer_corner(f,t,n,accent,depth,step)
