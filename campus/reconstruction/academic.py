"""Lake and courtyard elevations seen in the T4 photo and teaching gallery.

Use the site footprint for the length. Bay widths, split positions, floor
heights and structure underneath the galleries are estimated from the views.
"""
from math import cos, sin
from .facade import WHITE, METAL, Elevation
from .model import shift, edges
from .land import rail, outline
from . import lake_wing

FAN = ('T4', 'T5', 'T6', 'T7')
BRICK = {'T4': 'bb915e', 'T5': 'c79e63', 'T6': 'be955b', 'T7': 'c29a62'}
STONE = '716f6e'
SAND = 'b19b87'
ALLOY = 'bac0c4'


def ribbons(f, top):
    """Four narrow window strips. The white eyebrow changes height at a mullion."""
    l = f.l
    margin = 1.17
    brick = BRICK[f.w.key]
    f.band((top + 6.42) / 2, .07, top - 6.42, .19, brick, 'brick')
    # Actual strip heights vary slightly across the stepped ends.
    data = [(7.69, .45, .0, .0), (11.24, .54, .26, .54),
            (14.84, .79, .27, .79), (18.37, .02, .0, .0)]
    n = max(24, round((l - margin * 2) / .87))
    pitch = (l - margin * 2) / n
    for row, (z, edge, start, end) in enumerate(data):
        idx = round(edge * n)
        for i in range(n):
            mid = margin + (i + .5) * pitch
            # A short drop in the middle strip is distinct from the shadow
            # made by a projecting frame along the adjacent panes.
            drop = .35 if start < (i + .5) / n < end else 0
            h = 1.34 + drop
            f.glass(mid, z - drop / 2, .224, pitch, h, 1, '36566a', .056)
            f.box(mid, z - h / 2 - drop / 2, .31, pitch, .09, .34, '4b4741', 'metal', 1)
            if i % 4 == 1:
                f.box(mid, z + .24, .328, pitch - .02, .037, .071, METAL, 'metal', 1)
        first, last = (idx, n) if row > 0 else (0, idx)
        x0, length = margin + first * pitch, (last - first) * pitch
        f.box(x0 + length / 2, z + .75, .48, length + .13, .16, .71, WHITE, 'frame')
        f.box(margin + idx * pitch, z, .47, .16, 1.64, .74, WHITE, 'frame')
        f.box(l / 2, z + .7, .31, l - 2 * margin, .075, .19, '978672', 'metal')
    # End returns, ceramic joints and the shadow gap below the roof canopy.
    f.band(6.31, .31, .29, .78, STONE, 'stone')
    f.band(top - .96, .23, 1.42, .32, brick, 'brick')
    f.box(l * .848, top - .43, .416, l * .205, .57, .095, '474844', 'screen')
    for j in range(6):
        f.box(l * (.748 + j * .04), top - .43, .48, .13, .72, .21, WHITE, 'frame')
    f.band(top + .04, .56, .26, 1.41, WHITE, 'frame')
    for j in range(1, 5):
        for i in range(4):
            f.box(j * l / 5, 9.49 + 3.55 * i, .186, .028, 2.04, .042, '8d704b', 'metal', 1)


def colonnade(f, sign=True):
    n = max(2, round(f.l / 3.0))
    pitch = f.l / n
    for i in range(n):
        x = (i + .5) * pitch
        for k in range(2):
            z = 1.63 + k * 3.12
            f.box(x, z, .12, pitch, 3.11, .31, SAND, 'stone')
            f.glass(x - .14, z, .315, pitch * .61, 2.93, 2, '355568', .081, True)
            f.box(x + pitch * .342, z, .42, pitch * .218, 3.07, .37, 'c2a68e', 'stone')
        f.box(x - pitch * .5 + .09, 3.2, .61, .21, 6.38, 1.28, WHITE, 'frame')
        if i % 3 == 0:
            f.box(x - pitch * .5 + .42, 3.2, .83, .17, 6.38, .68, 'ece6dd', 'frame')
    f.band(3.13, .88, .34, 1.94, STONE, 'stone')
    f.band(3.34, .88, .09, 1.98, 'aea899', 'frame')
    f.band(6.25, .75, .32, 1.76, STONE, 'stone')
    f.band(.22, 1.01, .33, 2.3, 'bcb5a4', 'stone')
    for j in range(n // 2 + 1):
        f.box(j * pitch * 2, .91, 2.11, .041, 1.16, .043, ALLOY, 'metal')
    f.band(1.49, 2.11, .057, .068, ALLOY, 'metal')
    if sign and f.l >= 20:
        # Deep stone surround and a recessed lobby beneath the blind panel.
        x, width = .739 * f.l, min(f.l * .38, 18.4)
        f.box(x, 4.75, 1.58, width, 3.23, 1.29, '646161', 'brick')
        f.glass(x, 4.76, 2.25, width * .66, 2.32, round(width * .79), '273e4d', .066, True)
        f.box(x, 3.13, 1.77, width, .36, 1.36, '817b74', 'stone')
        f.door(x, .17, .67, 4.7)
        for side in [-1, 1]:
            f.box(x + side * (width / 2 - .21), 1.7, 1.61, .42, 3.18, 1.31, '645d59', 'brick')
        f.sign(f.w.key + '  教学楼', 3.2, 2.464, 3.42, .41, 'efefec', x)


def academic_face(f, bottom, top, role):
    key = f.w.key
    if key not in FAN or role != 'main_wing' or top < 20 or bottom > .1:
        return False
    if key == 'T4' and -.75 < f.a < -.65 and 11 < f.l < 14:
        lake_wing.end_wall(f, top)
        return True
    if f.l < 58 or cos(f.a) < .44 or sin(f.a) < .11:
        return False
    closed = {'T4': 46.64, 'T5': 46.0, 'T6': 43.01, 'T7': 44.85}[key]
    stone = Elevation(f.w, f.start, f.a, closed)
    if key=='T4':
        lake_wing.base(stone)
        lake_wing.bands(stone,top)
        lake_wing.galleries(Elevation(f.w,f.at(closed),f.a,f.l-closed))
        return True
    colonnade(stone)
    ribbons(stone, top)
    # The enclosed wing ends where the matching gallery begins. White slab
    # edges, a recessed bright wall and glass guardrails continue to the east.
    open_face = Elevation(f.w, f.at(closed), f.a, f.l - closed)
    open_face.gallery(.08, 20.61, 6, {'T4': 'c6a237', 'T5': 'e7c154', 'T6': 'd07842', 'T7': 'dca438'}[key], 2.4)
    open_face.band(21.02, .07, 1.81, .17, '4f4941', 'screen')
    open_face.band(22.04, 1.58, .22, 3.43, WHITE)
    for j in range(6):
        open_face.box((open_face.l - .43)*j/5 + .21, 21.21, 1.18, .34, 1.51, .36, WHITE, 'frame')
    open_face.box(.07, 14.16, 1.21, .24, 15.78, 2.32, BRICK[key], 'brick')
    return True

def stepped_links(w, poly, b, t):
    """Floor slabs over the shaded public route between two classroom bars.

    Lower parts share an edge with the longer deck. Joining the outlines
    before placing the rail avoids closing the crossing at either end.
    """
    import math
    from shapely.geometry import LineString
    from .model import parts
    from .lecture import FLOORS
    pieces=w.sites[w.key][0]
    next_building=w.sites['T'+str(int(w.key[1])+1)][0]
    opposite=next(r[0] for r in next_building if r[-1]=='main_wing' and r[2]>18)
    own=next(r[0] for r in pieces if r[-1]=='main_wing' and r[2]>18)
    side=next(r[0] for r in pieces if r[-1]=='bridge_link')
    low=w.key=='T7'
    floors=FLOORS[1:4] if low else FLOORS[2:]
    margin=own.buffer(3.158).union(opposite.buffer(2.481))
    for k,z in enumerate(floors):
        secondary=k<=1 if w.key in ('T4','T7') else k<=2
        geom=poly.union(side) if secondary else poly
        slab=geom.buffer(.158,join_style=2)
        w.slab(slab,z-.36,z,'dcd9cf','stone')
        for part in parts(slab):
            if z<floors[-1]:
                w.access.setdefault('high',[]).append([outline(part),z])
            for q,a,l in edges(part):
                if l<1:continue
                edge=LineString([q,shift(q,a,l)])
                guard=edge.difference(margin)
                for span in (guard.geoms if guard.geom_type=='MultiLineString' else [guard]):
                    if span.length<.21:continue
                    f=Elevation(w,span.coords[0],a,span.length)
                    f.band(z-.029,.012,.468,.174,WHITE,'frame')
                    f.band(z-.116,.109,.015,.021,'c6c7bc','metal',1)
                    if z<floors[-1]:
                        rail(w,f.at(0,-.06),a,span.length,z+.163,1.015,True)
                    if k:
                        f.band(z-.398,-1.011,.087,.119,'ffdf93','lamp',2)
        if k==0:
            for origin,a,length in edges(next(parts(poly.simplify(.328)))):
                if length<15:continue
                for i in range(3):
                    center=shift(origin,a,(i+.5)*length/3,1.372)
                    w.pole(center,.096,z-.305,.211,'d6d4c9','stone')
                    w.pole(center,z-.352,floors[-1]-.303,.194,WHITE,'frame')
            for q,a,l in edges(next(parts(side))):
                if l<15 or poly.distance(LineString([q,shift(q,a,l)]))<1.28:continue
                for u in (1.29,l-1.27):
                    w.pole(shift(q,a,u,.673),.068,floors[1]-.33,.219,WHITE,'frame')
    if not low:
        core=poly.centroid.buffer(2.01,quad_segs=1).envelope
        w.slab(core,.077,floors[-1]-.128,'746b64','slate')
        for q,a,l in edges(next(parts(core))):
            f=Elevation(w,q,a,l)
            for z in floors[:-1]:
                f.glass(l/2,z+1.338,.079,2.27,2.715,3,'395663',.071)
                f.box(l/2,z+2.87,.171,2.431,.236,.351,'b9b4a7','frame')
    w.slab(poly.buffer(-.213,join_style=2),floors[-1],floors[-1]+.067,'989287','roof')

