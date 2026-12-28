"""Facades on the arrival axis, based on the gate and assembly plaza views.

The facing blocks differ in their soffits, upper walls and street levels.
Dimensions, joints, individual doors and service faces are inferred.
"""
from .facade import WHITE, TRIM, METAL

ALU='bec4c5'
SOFFIT='945035'
CONCRETE='d9d6cc'

def panels(f,b,t,depth,color,pitch,offset=0,width=None,finish='frame'):
    # Recessed vertical joints are visible on the white roof edge in the
    # south entrance photo. Some panels span two plates.
    width=f.l if width is None else width
    n=max(1,round(width/pitch))
    for j in range(n):
        x=offset+(j+.5)*width/n
        f.box(x,(b+t)*.5,depth,width/n-.025,t-b,.11,color,finish)
        f.box(x+width/n*.5,(b+t)*.5,depth-.052,.027,t-b,.096,'767a78','metal',1)

def theatre(f,t):
    l=f.l
    front=f.a<-2 and l>40
    # The theatre's sign sits on a horizontal projecting frame. Its upper
    # box has smaller interwoven panels than the adjoining office facade.
    if not front:
        f.band(t/2,.12,t,.27,CONCRETE,'stone')
        if l>13:
            f.glass(l*.5,2.47,.3,l*.81,4.37,round(l*.48),'355061',.082,True)
            f.band(5.48,.53,.73,1.32,WHITE,'frame')
            if f.a>1.98:
                for j in range(7):
                    f.box(2.79+j*(l-5.56)/6,3.51,.689,.529,7,.99,WHITE,'frame')
            f.door(l*.353,.14,.42,3.61)
        return
    f.band(3.11,.1,6.2,.41,'814638','timber')
    panels(f,.19,5.93,.334,'864a36',.969,finish='timber')
    f.box(l*.5,9.08,.7,l+.34,5.96,1.64,'deddd6','stone')
    # Overlapping square panels cast short shadows in low sunlight.
    for i in range(round(l/1.41)):
        for j in range(4):
            f.box(.76+i*1.41,6.86+j*1.49,1.53,1.392,1.47,.05+.054*((j+2*i)%4),
                  'd4d3ce' if (i-j)%5 else 'dddcd8','frame',1)
    for j in range(4):
        x=l*(.285+.164*j)
        f.box(x,2.29,.433,5.13,4.46,.26,'3f3630','stone')
        f.glass(x,2.23,.582,4.95,4.09,5,'2b3840',.077,True)
        for s in (-1,1):
            f.box(x+s*2.61,2.83,.82,.37,5.48,1.03,'9e5638','timber')
            f.box(x+s*.117,1.51,.708,.053,.837,.064,'b6b5ac','metal',1)
    f.band(5.74,2.31,.572,4.97,'e9e4d5','stone')
    f.band(5.409,2.37,.13,4.86,'9f603b','timber')
    f.band(6.06,4.66,.26,.238,'646d71','metal')
    f.sign('演艺厅',6.721,4.61,3.82,1.22,'f9faf6',l*.256)
    f.sign('PERFORMANCE THEATRE',6.704,4.61,l*.55,1.13,'fcfcfa',l*.617)
    for x in (.167,l-.167):
        f.box(x,2.89,2.33,.43,5.78,5.07,WHITE,'frame')
    f.box(3.88,8.89,1.87,6.91,4.14,.41,'474342','metal')
    f.box(3.88,8.89,2.09,6.34,3.78,.069,'993340','surface')
    f.sign('演 艺 厅',9.06,2.14,3.91,.751,'f9e5c6',3.88)
    f.sign('PERFORMANCE THEATRE',8.31,2.14,4.34,.27,'ebdec8',3.88)
    for j in range(13):
        f.box(1.83+3.19*j,5.316,3.47,.372,.044,.138,'faedd6','lamp',1)
    f.box(l*.49,.095,2.67,l*.941,.18,5.46,'cabfb7','paving')

def offices(f,t,n):
    """Street windows use the five bands visible behind University Hall."""
    from .court_wings import fins, portion
    l=f.l
    front=.79<f.a<.88 and l>60
    corner=-.78<f.a<-.69 and f.start[1]<-272
    h=(t-4.33)/5
    if l<6:
        f.band(t*.5,.021,t,.23,'b9bdbd','stone')
        return
    if front or corner:
        offset=24.081 if front else l
        g=portion(f,0,offset)
        # The first bay has a high pilotis level and a recessed service
        # zone. Five rows project in front of the yellow stair return.
        g.band(2.087,.081,4.163,.235,'7e7569','stone')
        g.glass(g.l/2,1.961,.217,g.l-1.122,3.657,round(g.l/1.75),'46515a',.09,True)
        for i in range(round(g.l/3.8)+1):
            x=.198+i*(g.l-.396)/round(g.l/3.8)
            g.box(x,2.148,.993,.443,4.227,.621,'d7d2c7','stone')
        fins(g,4.179,t-.754,5,15 if front else 6)
        for z in (4.029,t-.378):
            g.band(z,.801,.273,1.97,'ebe5dc','frame')
        if not front:return
        wall=portion(f,offset,l)
        wall.band(t/2,.053,t,.167,'6e6359','stone')
        wall.band(2.69,.366,5.323,.62,'d4b782','brick')
        wall.band(t-1.254,.366,2.61,.62,'d5b680','brick')
        # Each storey has a different alignment of the short white brow.
        for i,edges in enumerate(((.45,.759),(.128,.513),None,(.21,.399),(.501,.723))):
            z=6.66+i*3.513
            r=wall.l
            wall.box(r*.5,z-.363,.351,r,2.898,.64,'d1b178','brick')
            for start,end,n in ((.073,.712,39),(.758,.931,11)):
                left=r*start
                pitch=r*(end-start)/n
                for j in range(n):
                    x=left+pitch*(j+.5)
                    wall.glass(x,z,.782,pitch,1.51,1,'335867',.051)
                    if (j+i)%4==0:
                        wall.box(x,z+.274,.89,pitch,.069,.079,'405561','metal',1)
                wall.box((start+end)/2*r,z-.774,.723,r*(end-start),.099,.237,'978059','metal')
            wall.band(z+1.752,.38,1.899,.689,'d0b17c','brick')
            if edges:
                x,y=edges
                wall.box(r*(x+y)*.5,z+.836,1.076,r*(y-x)+.15,.191,.837,WHITE,'frame')
                wall.box(r*x,z+.052,1.076,.156,1.638,.837,WHITE,'frame')
            if i==2:
                wall.box(.841*r,z+.826,1.075,.182*r,.205,.831,WHITE,'frame')
                wall.box(.93*r,z+.08,1.075,.177,1.641,.828,WHITE,'frame')
        for x in (7.936,15.436,30.21):
            wall.box(x,1.538,.787,1.657,2.82,.237,'635d54','metal')
            wall.box(x,3.07,1.352,2.218,.177,1.649,'827361','metal')
            for sign in (-1,1):
                wall.box(x+sign*.093,1.359,.941,.033,.431,.082,'bdb6a5','metal',1)
        wall.box(38.87,3.679,1.613,9.415,.255,2.614,'78766b','metal')
        wall.box(40.197,1.66,.895,6.099,3.241,.461,'a7a699','metal')
        for j in range(4):
            wall.box(19.3+j*2.582,3.756,.764,1.45,.749,.228,'dbd4bb','metal')
            wall.box(19.3+j*2.582,3.781,.899,1.29,.593,.131,'8d8877','screen')
        wall.glass(wall.l-6.119,2.007,.779,5.18,3.874,6,'2a4655',.068,True)
        wall.door(wall.l-6.123,.152,.948,3.385)
        return
    if f.a<-2.17 and l>40:
        f.band(2.116,.071,4.23,.224,'595552','slate')
        f.glass(f.l*.5,1.976,.367,l-.413,3.719,round(l/1.71),'344b5a',.076,True)
        for j in range(round(l/6.12)):
            f.box((j+.5)*l/round(l/6.12),2.123,.776,.421,4.233,.489,'dbd4c4','frame')
        f.door(l*.14,.081,.724,5.72)
        f.sign('行政楼   ADMINISTRATION',4.381,1.177,9.042,.596,'625e5d',l*.14)
        for start,end in ((0,.337),(.41,.78),(.834,1)):
            g=portion(f,l*start,l*end)
            fins(g,4.183,t-.33,5,round(g.l/1.82))
        for x,X in ((.337,.41),(.78,.834)):
            o=portion(f,l*x,l*X)
            o.band((4.163+t)/2,.43,t-4.163,.923,'777474','slate')
            for j in range(5):o.glass(o.l*.54,4.399+(j+.5)*h,1.001,.947,h*.779,1,'325462')
    else:
        f.band(t/2,.066,t,.221,'756f69','slate')
        for j in range(5):
            z=4.143+(j+.5)*h
            f.glass(l*.381,z,.318,.972,h*.767,1,'334a59')
            f.glass(l*.751,z,.318,l*.29,h*.476,3,'334a59',.062,True)
        f.box(l*.17,1.584,.24,1.695,3.057,.413,'999b93','metal')
        f.band(t,.43,.313,1.381,TRIM,'frame')


def office_roof(w,p,t):
    """Grid of exposed equipment and access beams on the narrow roof."""
    from .model import shift
    a=.83933
    def pt(x,y):return shift((167.887,-281.852),a,x,y)
    w.box(pt(52,.165),t+.976,61.26,.386,1.943,'d6b685',a,'brick')
    w.box(pt(52,.169),t+1.957,61.36,.41,.132,'cac2ad',a,'metal')
    for y in (2.484,9.981,17.416):
        w.box(pt(45.526,y),t+2.136,73.858,.39,.4,'c5c5be',a,'frame')
        w.box(pt(45.526,y),t+2.374,73.838,.632,.138,'8f8f8a',a,'metal')
    for j in range(13):
        x=8.874+j*6.063
        for y in (2.484,9.981,17.416):
            w.box(pt(x,y),t+1.054,.512,.456,2.13,TRIM,a,'frame')
        w.box(pt(x,9.98),t+2.137,.426,15.994,.43,'cfcdc6',a,'frame')
        if j==12:continue
        for k in (-1,1):
            y=9.983+3.805*k
            h=.968 if j%4 else 1.433
            w.box(pt(x+2.807,y),t+h*.5,4.671,4.288,h,'aaa79e',a,'hvac')
            w.box(pt(x+2.807,y),t+h,4.762,4.348,.16,'c7c6c1',a,'frame')
            for i in (-1,1):
                q=pt(x+2.807+i*1.073,y)
                w.pole(q,t+h,t+h+.189,.871,'757770','metal')
                w.pole(q,t+h+.178,t+h+.269,.173,'90928c','metal',1)
