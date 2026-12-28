"""Repeatable external camera stations and per-building approach points.

These are rendering coordinates, not surveyed public entrances. Selection is
deterministic. Only points outside structures and water are walk starts.
"""
import math

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, LineString
from .model import edges,parts,shift,TAU
from .land import outline
from .west_garden import CLOCK

# Eye, target in local ENU metres followed by vertical field of view.
STATIONS = {
    'lake': ('Library waterfront','图书馆湖畔','LRC',[216.23,-140.41,2.97,203.92,-52.62,1.91,59.45]),
    'aerial': ('Phase I from above','一期全景','',[358,-335,159,119,-48,5,47]),
    'offices': ('Administration Building','行政楼','ADMIN',[289.6,-342.41,36.613,191.441,-241.386,12.227,24.9]),
    'forecourt': ('Sports Complex','体育馆及屋顶球场','SPORT',[118.3,-350.11,60.341,46.38,-181.2,12.214,22.565]),
    'gate': ('South gate','南二门','',[71.368,-255.256,3.573,118.553,-203.549,1.014,43.197]),
    'plaza': ('Lakeside plaza','湖畔广场','PLAZA',[125.3,-188.3,3.13,153.69,-162.564,6.664,46.31]),
    'zhonghe': ('Zhonghe · Van Lau','中和 · 文楼','PLAZA',[127.089,-161.439,3.336,146.822,-158.201,6.957,36.91]),
    'stage': ('Outdoor stage','湖边舞台','PLAZA',[147,-155,4.2,167,-155,5.03,48]),
    'reading': ('Learning Resource Centre','学习资源中心','LRC',[182,-137,8.3,166,-78,11.67,44]),
    'garden': ('Library roof garden','图书馆屋顶花园','LRC',[79.474,-8.629,51.837,151.573,-57.413,14.727,40.65]),
    'dining': ('Lakeside dining','湖畔餐厅','T4_SSAC',[282,-54,3.5,309,6,6.4,23]),
    'teaching': ('Business & Management · T1','厚德楼北侧连廊','T1',[110.44,-114.01,1.64,99.573,-125.611,6.873,45.312]),
    'classrooms': ('T1, T2 and T3','厚德楼 · 人文楼 · 格物楼','T2',[105.917,15.505,17.72,72.949,-48.504,15.194,56.15]),
    'green': ('Academic green','教学区草坪','T6',[24,-69,64,130,2,6,48]),
    'lecture': ('Lecture courts','教学楼天井','T7',[103.441,102.24,12.361,120.781,31.81,-.847,46.427]),
    'bridge': ('View from the arched bridge','拱桥上望向图书馆','LRC',[301.821,-112.297,3.789,226.946,-107.974,4.719,40.44]),
    'walkway': ('Island boardwalk','湖心岛栈道','T4',[306.47,-113.89,4.28,259,-25,7.79,42]),
    't4': ('T4 from the island','岛上望向 T4','T4',[280.3,-88.39,2.34,255.16,-19,9.3,55.8]),
    'shops': ('Lakeside shops','湖畔商铺','QUAY',[201,-144,3.16,232.4,-143.16,3.54,39]),
    'hall': ('Performance Theatre','演艺厅','THEATRE',[208,-145,4.7,219,-195,7,47]),
    'corner': ('Teaching galleries','教学楼连廊','T4',[219,-114,2.56,235,-33,9.3,33]),
    'gallery': ('Cultural Creativity Clusters','文化创意群落','CC',[250,-85,4.71,332,-137,8.94,30.5]),
    'arts': ('Arts Hill','艺峯','ART',[348.56,31.139,3.682,353.523,42.19,4.817,38.42]),
    'artsPool': ('Arts Hill cascade','艺峯水池','ART',[356.47,77.59,1.619,344.37,82.92,2.34,53]),
    'village': ('Bo Ya Town','博雅小镇','V20',[3,44,64,92,152,9,44]),
    'residences': ('V15 and V16 · balconies','V15、V16 · 阳台','V16',[219.434,-87.304,85.465,259.071,57.389,27.974,21.635]),
    'portico': ('V16 · under the residence','V16 · 架空层','V16',[262.925,65.057,4.163,265.991,54.214,4.129,68.6]),
    'clock': ('Clock and residence garden','钟楼与书院花园','V25',[60.942,43.723,14.438,-30.005,40.608,12.933,18.505]),
    'chime': ('Clock on the green','草坪钟楼','',[14.17,29.28,4.74,5.26,38.62,10.62,32.516]),
    'raised': ('T29 garden terrace','T29 空中花园','T29',[-56.215,60.21,9.46,-37.85,82.95,13.68,55.31]),
    'park': ('Sports Park','体育公园','',[133,498,144,-125,724,2,40]),
    'track': ('Huitong stadium','会同体育公园田径场','',[-190.75,690.12,5.163,-125.84,731.15,2.25,56]),
    'courts': ('Tennis and basketball','网球场和篮球场','TENNIS',[-74.16,759.774,15.589,-39.38,704.71,4.38,39.72]),
    'playground': ('Playground','儿童乐园','',[-225.11,643.03,1.747,-210.31,654.971,1.826,43]),
    'ring': ('Phase II residences','二期宿舍区','',[-116,677,177,-349,869,9,47]),
    'court': ('Residence court','二期书院庭院','P2_CIRCULAR_COMMONS',[-301.527,827.002,20.967,-360.995,872.704,11.486,42.836]),
    'hub': ('Alumni Hub','鹦鸣馆','P2_CIRCULAR_COMMONS',[-371,837,4,-343,859,4.1,42]),
    'pond': ('Pond and institute','湖畔高等研究院','IAS',[-359,1158,14,-291,1061,6,35]),
    'north': ('North campus','北区教学组团','N3',[-98,1083,158,-337,1372,10,45]),
    'academic': ('Teaching court','智慧之眼 · 中庭','N-BASE',[-40,1509,176,-351,1363,5,35]),
    'future': ('Phase II library design','二期图书馆设计','N-LRC',[-158,1494,3.4,-216,1620,28.4,41.7]),
    'overview': ('Both phases','校园全览','',[810,639,1210,72,660,6,56])
}

def cameras(w):
    for label,(en,cn,site,view) in STATIONS.items():
        w.cameras[label]=dict(en=en,cn=cn,site=site,view=view)
    tree_index=cKDTree(np.asarray([t[:2] for t in w.trees]))
    no_step=shapely.union_all([w.base.buffer(2.28,quad_segs=2),w.villas.buffer(.58),w.lakes.buffer(.81)])
    shapely.prepare(no_step)
    no_sight=shapely.union_all([w.base.buffer(.22,quad_segs=1),w.villas])
    shapely.prepare(no_sight)
    for k,(pieces,info,p) in w.sites.items():
        x,y,h=info['xyz']
        best=None
        for g in parts(p.simplify(.33)):
            for q,a,l in edges(g):
                if l<2:continue
                face=shift(q,a,l*.5,-.78)
                for distance in (10,16,24,33,44):
                    eye=shift(face,a,0,-distance)
                    if shapely.contains_xy(no_step,*eye):continue
                    if shapely.intersects(no_sight,LineString([face,eye])):continue
                    clear=tree_index.query(eye)[0]
                    if clear<1.14:continue
                    score=min(l,47)*.45+min(distance,29)+min(clear,5)*1.41
                    score+=3*(math.cos(a)+math.sin(a))
                    if best is None or score>best[0]:
                        best=(score,eye,face,a)
        if not best:
            # A shared podium can wrap an entire building. Look back over
            # the court from the closest clear arc outside the full block.
            for dist in range(17,135,4):
                for j in range(24):
                    a=TAU*j/24
                    eye=shift((x,y),a,0,-dist)
                    if not shapely.contains_xy(no_step,*eye) and tree_index.query(eye)[0]>1.2:
                        best=(0,eye,(x,y),a)
                        break
                if best:break
        if not best:raise ValueError('No walk approach for '+k)
        _,eye,face,a=best
        walk=[*eye,1.74,*face,min(h*.49,2+.21*math.dist(eye,face)),59]
        info['walk']=[round(v,3) for v in walk]
        # The search destination needs enough perspective for recognition
        # while nearby wings must stay visible for context.
        xmin,ymin,xmax,ymax=info['bounds']
        radius=max(xmax-xmin,ymax-ymin,22)
        view=shift((x,y),a-.27,0,-radius*.986)
        info['view']=[round(v,3) for v in (*view,h*.88+radius*.357,x,y,h*.44,48)]
    for k,cam in [('LRC','lake'),('T1','teaching'),('T4_SSAC','dining'),('T4','t4'),('P2_CIRCULAR_COMMONS','hub'),
                  ('IAS','pond'),('PLAZA','plaza'),('CC','gallery'),('ART','arts'),('THEATRE','hall')]:
        w.meta[k]['view']=w.cameras[cam]['view']
    # Keep the nearest view aimed at its own address (particularly the
    # one-storey shops in front of taller student housing).
    for k,view in {
        'TENNIS':[-77.33,713.354,12.571,-56.66,680.239,2.417,35],
        'V24-S':[-108,129,7.6,-105,146,2.7,50],
        'V28-S':[-106.7,-99,8,-87,-91,2.7,50],
        'ART-S':[396.18,58.27,12.21,372.83,40.16,4.21,41],
        'N-TOWER':[-346,1358,28,-308,1390,19,57],
        'N-BASE':[-240,1293,146,-366,1365,16.2,53],
        'N-OFFICE':[-180,1319,75,-292,1357,15,53],
        'N1':[-425,1198,45,-366,1256,14,48],
        'N2':[-461,1270,49,-382,1309,15,48],
        'N3':[-462,1347,49,-385,1365,15,48],
        'N4':[-458,1390,49,-373,1419,15,48],
        'N5':[-402,1525,47,-349,1469,15,48],
        'T29_SSAC_PODIUM':[12,76,33,-37,44,7.3,45],
        'T29':[-56.215,60.21,9.46,-37.85,82.95,13.68,55.31],
        'V16':[248.137,-6.642,36.627,265.1,57.913,14.241,37],
        'V18':[151.33,34.56,19.51,167.409,86,13.5,47],
        'V25':[-13.3,63,26.69,-39.1,12.96,13.22,44.23],
        'V26':[-48.36,68.26,34.12,-89.61,24.09,12.328,40.21]
    }.items():w.meta[k]['view']=view
    for k,view in {
        'LRC':[183.3,-111.23,2.13,168,-81,10.48,58],
        'QUAY':[218.52,-146.22,1.78,232,-143,3.01,61],
        'T4':[278.13,-79.27,1.76,257,-26,9.38,46],
        'T4_SSAC':[282,-18,1.73,305,7,6.2,41],
        'T1':[110.44,-114.01,1.761,99.135,-125.327,5.86,56],
        'P2_CIRCULAR_COMMONS':[-351,838,1.73,-341,861,4.3,57],
        'IAS':[-343,1044,1.78,-296,1065,5,48],
        'T5':[185.632,59.03,1.742,206,34,7.6,52],
        'T6':[150,64,1.741,168,32,8.4,51],
        'T7':[104.77,81.326,1.742,115.209,52.64,6.67,57.9],
        'V22':[62,126,1.76,38,136,7,61],
        'V15':[267,103,4.066,258,130,10,54],
        'V16':[230.452,64.471,4.066,257.681,61.099,10.42,57.95],
        'TENNIS':[-46,691,1.811,-55.1,679,2.83,46.4],
        'V24-S':[-107,133,1.74,-110,145,2.4,48],
        'V28-S':[-99,-107,1.74,-92,-96,2.4,46],
        'V25':[-38.23,59.06,9.01,-42.83,25.797,15.885,48],
        'V26':[-66.33,53.45,9.01,-87.58,34.746,12.716,58],
        'T29':[-55.622,61.62,9.01,-37.43,82.18,13.43,55],
        'T29_SSAC_PODIUM':[-6,41,1.74,-25,38,3.2,51],
        'ADMIN':[209,-263,1.74,188,-241,9,55],
        'D4':[-351,826,1.74,-410,802,14,51],
        'D6':[-355,917,1.75,-391,952,12,54],
        'D-WEST':[-491,800,1.74,-507,803,2.65,56],
        'E-HOUSE':[418,-86,1.76,430,-73,3.5,52],
        'N1':[-383,1203,2,-367,1256,13,56],
        'N2':[-328,1314,1.74,-364,1304,12,59],
        'N3':[-324,1353,1.74,-363,1366,13,56],
        'N4':[-321,1378,1.74,-357,1410,13,58],
        'N-WEST':[-417,1489,1.74,-425,1458,3.3,42],
        'N-TOWER':[-322,1361,1.74,-308,1390,14,75],
        'N-LRC':[-158,1494,1.74,-216,1620,28.4,41.7],
        'N5':[-397,1519,2,-349,1469,12,57],
        'N-OFFICE':[-217,1346,2,-283,1355,14,55],
        'ART':[351.26,36.917,3.716,353.35,42.03,4.836,65],
        'ART-S':[382.41,55.58,3.715,374.13,37.58,4.697,51],
        'T2':[40,-124,2,55,-101,11,62],
        'T3':[4,-86,2,28,-57,10,57],
        'HALL':[105,-216,2,151,-232,8,53],
        'THEATRE':[213,-151,3.1,219,-195,7,48]
    }.items():w.meta[k]['walk']=view
    w.access['courts']=[outline(p) for p in parts(w.courts)]
    w.access['villas']=[outline(p) for p in parts(w.villas)]
    w.access['walks']=[[[round(x,2),round(y,2)] for x,y in q.coords] for _,q,_ in w.walks if q.length>=4]
    w.access['links']=[[[round(x,2),round(y,2)] for x,y in q.coords] for _,q in w.bridges]
    w.access['names']={k:t for k,t in [('Residence clock',list(CLOCK)),('Sports Park',[-104,724])]}
