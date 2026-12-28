"""Lake-facing elevation of T4 from the 2023 photograph and teaching gallery."""

from .catalogue import FRONTAGES
from .facade import WHITE, METAL
from .model import shift, shade

COTTA = 'b28a64'
SLATE = '827f80'
SILVER = 'aab1b5'

def awning_light(f,x,z,d,width,h):
    """A glass sash hinged at the top with two short side arms."""
    a=f.a
    u=width/2
    def corner(dx,bottom):
        return *f.at(x+dx,d+(.167 if bottom else .01)),z+(-.5 if bottom else .5)*h
    lo,ro,ri,li=corner(-u,True),corner(u,True),corner(u,False),corner(-u,False)
    f.w.face([lo,ro,ri,li],'54748a','glass',1)
    for p,q in ((lo,li),(ro,ri),(lo,ro)):
        f.w.bar(p,q,.034,.038,'415060','metal',1)
    for q in (lo,ro):
        f.w.bar(q,(*shift(q,a,0,.17),z-.14*h),.026,.022,SILVER,'metal',1)


def bands(f,top):
    info=FRONTAGES['T4_island']
    n=info['lights']
    length=f.l
    margin=info['margin_left']
    pitch=(length-margin-info['margin_right'])/n
    f.band((6.35+top)/2,.091,top-6.35,.221,COTTA,'brick')
    # Header ends coincide with the dark verticals picked along the four
    # image lines. Runs are indexed from the corner under the T4 lettering.
    for row,(z,headers) in enumerate(zip((18.33,14.82,11.26,7.84),info['headers_top_down'],strict=True)):
        for i in range(n):
            center=margin+(i+.5)*pitch
            drop=.33 if (row==1 and 15<=i<51 or row==2 and 15<=i<33) else 0.
            drop+=.24 if row==3 and 26<=i<53 else 0.
            height=1.372+drop
            mid=z-drop*.5
            f.glass(center,mid,.244,pitch,height,1,'45677c',.04)
            f.box(center,z+.68,.33,pitch,.074,.175,'28363e','metal')
            f.box(center,mid-height/2,.345,pitch,.061,.28,'565251','metal')
            if i%9 in (3,4) or row==3 and 13<=i<=18:
                f.box(center,z+.27,.313,pitch,.045,.067,METAL,'metal',1)
                if (i+row*3)%7 in (1,2,4):awning_light(f,center,mid-.224,.315,pitch-.073,.864)
        for left,right,return_index in headers:
            f.box(margin+(left+right)*pitch/2,z+.779,.582,(right-left)*pitch+.208,.188,.827,WHITE,'frame')
            f.box(margin+return_index*pitch,z+.003,.582,.261,1.726,.827,WHITE,'frame')
        # Narrow movement joints separating courses of ochre tile.
        f.band(z+.91,.215,.025,.012,'785e51','metal',1)
    f.box(length*.828,top-.608,.286,length*.188,.747,.187,'413f40','screen')
    for j in range(7):
        f.box(length*(.744+j*.028),top-.566,.421,.098,.864,.184,'b8b8b5','metal',1)
    f.band(top+.01,.402,.201,1.07,WHITE,'frame')
    for j in range(1,7):
        f.box(length*j/7,20.44,.205,.025,2.58,.023,'8b6f5a','metal',1)


def galleries(f):
    # White doubled slab edges with fine glazing between silver stanchions.
    # The full-height supports are recessed, leaving long uninterrupted strips.
    width=f.l
    f.band(10.13,.032,20.21,.122,'dbccae','stone')
    n=max(5,round(width/4.21))
    pitch=width/n
    for k in range(6):
        z=.068+k*3.42
        f.band(z+.016,1.097,.312,2.534,'d0ccc1','stone')
        f.band(z+.115,2.356,.388,.177,WHITE,'frame')
        f.band(z+.454,2.356,.207,.175,'e6e4da','frame')
        if k:
            f.band(z+.952,2.277,.808,.044,'739595','balustrade')
            f.band(z+1.365,2.277,.056,.086,SILVER,'metal')
            f.band(z+.604,2.277,.048,.086,SILVER,'metal')
        for j in range(n):
            x=(j+.5)*pitch
            f.box(x,z+1.677,.13,pitch-.033,3.242,.16,
                  ('c9aa47','cdc2ac','cc9359','c8b580')[((j//2)+k//2)%4],'stone')
            f.glass(x+.27,z+1.563,.259,1.85,2.46,2,'35495d',.055,True)
            for r in (-.5,.0,.5):
                if k:f.box(x+r*pitch,z+.941,2.293,.032,.864,.044,METAL,'metal',1)
            if (j+k)%4==0:
                f.box(x, z+2.874,.351,2.02,.172,.28,'574f43','metal')
        for j in range(4):
            x=.76+(width-1.53)*j/3
            f.box(x,z+1.71,1.164,.366,3.42,.476,WHITE,'frame')
        f.band(z+3.197,1.69,.076,.081,'ecd7b3','lamp',1)
    f.band(20.52,1.097,.288,2.534,'d0ccc1','stone')
    f.band(21.03,.13,1.994,.267,'645750','screen')
    f.band(21.97,1.298,.264,3.048,WHITE,'frame')
    for x in (.14,width-.16):
        f.box(x,14.11,1.17,.27,15.775,2.415,COTTA,'brick')
    for k in range(5):
        f.box(width*(k+.24)/4.5,21.261,.893,.32,1.424,.294,WHITE,'frame')
    f.box(width-.107,12.72,1.111,.328,18.653,2.22,SLATE,'slate')


def base(f,side=False):
    """Terracotta panels, differently spaced returns and the recessed lobby."""
    n=5 if side else 17
    pitch=f.l/n
    tone='bb967e'
    for k in range(2):
        z=1.696+k*3.12
        f.band(z,.047,3.12,.17,'957c68','stone')
        for i in range(n):
            x=(i+.5)*pitch
            glass=pitch*(.396 if i%3==1 else .54)
            f.box(x,z,.229,pitch-.035,3.07,.27,shade(tone,1.+.015*((i%3)-1)),'stone')
            f.glass(x-.135,z,.398,glass,2.877,1 if glass<1.19 else 2,'334b5b',.082,True)
            f.box(x+glass/2-.112,z,.501,.087,3.1,.212,'2f363a','metal')
            for v in (-.49,.59):
                f.box((i+.91)*pitch,z+v,.373,.301*pitch,.02,.021,'614c44','metal',1)
            if k==0 or i%3!=2:
                f.box(pitch*i+.111,z,.757,.222,3.101,1.477,'ede9de','frame')
        f.band(3.18+k*3.14,1.081,.267,2.238,SLATE,'slate')
    f.band(.137,.95,.264,2.62,'b2a999','stone')
    # A bench-height curb and subtle glass rail around the waterside apron.
    f.band(.389,2.042,.222,.221,'c3bfb3','stone')
    f.band(.867,2.045,.828,.036,'678085','balustrade')
    f.band(1.336,2.045,.062,.056,'abb1b5','metal')
    for i in range(n*2+1):
        f.box(f.l*i/(n*2),.867,2.034,.035,1.066,.043,'69727a','metal',1)
    if side:
        # Two tiny outdoor café tables on the open lower return.
        for i in range(2):
            x=4.301+i*3.08
            p=f.at(x,1.281)
            f.w.pole(p,.224,.933,.049,'57493d','metal')
            f.w.pole(p,.893,.966,.434,'d4bb8f','timber')
            for d in (-.758,.758):
                q=f.at(x+d,1.282)
                f.w.box(q,.633,.412,.411,.057,WHITE,f.a,'frame',1)
                for r in (-1,1):
                    f.w.box(shift(q,f.a,.18*r),.438,.046,.372,.405,'8b897c',f.a,'metal',1)
                f.w.box(shift(q,f.a,.211 if d>0 else -.211),.837,.043,.418,.398,'dadac9',f.a,'frame',1)
        return
    x=f.l*.736
    width=16.46
    f.box(x,4.797,1.735,width,3.294,1.47,SLATE,'slate')
    f.glass(x+1.17,4.8,2.497,width*.673,2.319,13,'2e414f',.066,True)
    for i in (-1,1):
        f.box(x+1.17+i*width*.345,4.83,2.559,.161,2.7,.525,'726c67','slate')
        f.box(x+i*(width*.5-.25),1.716,1.637,.502,3.128,1.638,'685e58','slate')
    f.door(x,.134,.64,4.695)
    f.box(x,3.26,2.29,width+.12,.47,.577,SLATE,'slate')
    f.box(x-4.49,1.879,1.944,.973,2.823,.09,'346594','metal',1)
    f.sign('T4',2.364,2.01,.744,.388,'e5e9ea',x-4.49)
    f.box(x-4.49,2.671,2.017,.927,.092,.052,'d8ae48','metal',1)


def end_wall(f,top):
    """Dark grey staggered tiles with three narrow, triple-light slots."""
    base(f,side=True)
    x0=f.l*.405
    length=f.l-x0
    f.band((top+6.35)/2,.095,top-6.35,.253,'956f53','brick')
    # The deep wall and the thin south return make a sharp overhanging edge
    # at the lake corner. A pale soffit separates it from the lower columns.
    f.box(x0+length*.5,14.774,.883,length-.011,16.79,1.72,'827f7b','slate')
    f.band(21.78,.884,2.798,1.72,'827f7b','slate')
    f.band(23.218,.886,.093,1.813,'c3c1ba','metal')
    f.box(f.l-.168,14.795,.951,.336,16.936,2.09,'9a9794','slate')
    for j in range(3):
        x=f.l-2.314
        z=11.638+j*3.426
        f.box(x,z,1.791,.884,2.962,.132,'35363c','metal')
        for m in range(3):
            f.glass(x,z+(m-1)*.921,1.878,.709,.832,1,'426071',.061)
        for i in (-1,1):
            f.box(x+i*.418,z,1.887,.069,2.966,.193,'626467','metal')
        f.box(x0+length*.5,z-1.726,1.757,length,.042,.022,'464244','metal')
    f.sign('T4',7.692,1.839,1.246,.893,'dedad2',x0+.417*length)
    for j in range(4):
        z=6.38+3.473*j
        x=x0*.5-.471
        f.glass(x0*.54,z+1.631,.313,3.94,2.752,3,'395363',.078)
        f.box(x,z,1.614,x0+1.164,.323,3.423,'d2cec5','stone')
        f.box(x,z-.188,3.25,x0+1.189,.163,.21,'dfdfd5','frame')
        for h in (.329,1.015):
            f.box(x,z+h,3.243,x0+1.164,.586,.199,WHITE,'frame')
            for side in (-1,1):
                f.box(x+side*(x0*.5+.484),z+h,1.674,.213,.586,3.254,WHITE,'frame')
        for s in (-1,1):
            f.box(x+s*(x0*.5-.551),z+1.721,.86,.348,3.489,.36,'e5dfd3','stone')
    f.box(2.62,23.237,-.574,4.745,.117,.626,'4a5058','metal',1)
    for j in range(3):
        f.box(2.62,23.32,-.074-j*.71,4.643,.074,.64,'364258','solar',1)
    for k in range(14):
        f.box(.38+k*(f.l-.62)/14,23.416,1.746,.021,.422,.021,SILVER,'metal',1)
    f.band(23.614,1.746,.032,.027,SILVER,'metal',1)
    f.box(f.l-.25,23.616,1.685,.02,.922,.027,SILVER,'metal',1)
