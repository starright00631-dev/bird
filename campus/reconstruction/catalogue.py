"""Sources, local metre coordinates and per-site architectural identities."""
import json
from pathlib import Path

import shapely
from shapely.geometry import Polygon

CAMPUS = Path(__file__).resolve().parents[1]
EVIDENCE = CAMPUS / "evidence"
VERSION = "bnbu-exterior-1"
read = lambda p: json.loads((CAMPUS / p).read_text(encoding="utf8"))
BASE = read("evidence/bnbu_layout_ground_truth_v89.json")
OSM = read("evidence/outdoor_osm.json")
FRONTAGES = read("evidence/comparisons/frontages.json")
WAYS = {v["id"]:v for v in OSM["ways"]}

# A publication date and construction date are different. Unknown image dates
# stay null. The public pages are reference links, never runtime dependencies.
SOURCES = {
    "park": ["BNBU School of General Education · Huitong Sports Park","https://sge.bnbu.edu.cn/en/sports_facilities_teams/Sports_Park.htm",None,
             "The 400 m running track, shared football and rugby turf, jumps, throwing area, west stand and six tennis courts."],
    "parkViews": ["BNBU · Huitong Sports Park opening photographs","https://www.bnbu.edu.cn/info/1076/4147.htm",None,
                  "Early aerial before expansion, sports park sign, basketball standards, athletics and play equipment."],
    "club": ["BNBU · Tennis Country Club","https://www.bnbu.edu.cn/en/info/1076/9555.htm",None,
             "Six hard courts, tree line, ball fences, light towers and the small white gabled clubhouse. Approximate location and door count."],
    "artsOpening": ["BNBU · Arts Hill is officially open","https://bnbu.edu.cn/en/info/1077/2859.htm",None,
                    "Opening, guqin rooms and archery field at the new campus."],
    "artsHill": ["UIC · Arts Hill opening photographs","https://pc.nfnews.com/1856/1878611.html","2019-01-25",
                 "Gable and sign, gold columns, waterfall, reflecting pool, dormitory bays, tree planting, open steel archery pavilion."],
    "zhonghe": ["BNBU · Zhonghe unveiling", "https://www.bnbu.edu.cn/info/1077/4957.htm",None,
                "The plaza sculpture is by Van Lau. Also identifies the archery pavilion and Datong stone. The 3D geometry is an interpretation."],
    "square": ["BNBU · Club fair", "https://www.bnbu.edu.cn/info/1076/4839.htm",None,
               "Aerial oblique across the stage and main steps. Relationships between the green, flags, T1, library and lake edge."],
    "names": ["BNBU · Phase I campus names","https://www.bnbu.edu.cn/info/1077/5364.htm",None,
                "Earlier naming scheme. Building names in the viewer follow the more recent illustrated guide."],
    "campusPhotos": ["BNBU · Campus views", "https://www.bnbu.edu.cn/en/info/1058/11124.htm", None,
                     "Entry sign, assembly plaza, lakeside paths, aerial view of the residences and oval institute."],
    "libraryOpening": ["BNBU · LRC opening", "https://www.bnbu.edu.cn/info/1077/5109.htm", "2018-03-20",
                       "The four floors and central skylight resolve the ambiguous mapped level count."],
    "lrcPhotos": ["BNBU · Learning Resource Centre", "https://www.bnbu.edu.cn/en/info/1058/11125.htm", None,
                  "Front elevation, stairs, lower glass return and canopy."],
    "ccPhotos": ["BNBU · Cultural Creativity Clusters", "https://www.bnbu.edu.cn/en/info/1058/11127.htm", None,
                 "Gallery, lanterns, water edge and north elevation."],
    "activities": ["BNBU Student Affairs Office · Staff and Student Activities Centres","https://sao.bnbu.edu.cn/campus/guidelines/center/introduction.htm",None,
                   "Activity spaces at T4-203 and T29-106. The Student Affairs Office lists T4-101."],
    "teachingPhotos": ["BNBU · Teaching buildings", "https://www.bnbu.edu.cn/en/info/1058/11128.htm", None,
                       "Alternating horizontal and vertical bays, sunscreens, lecture terrace and open galleries."],
    "commonsGate": ["Wikimedia Commons · Main entrance, 2025", "https://commons.wikimedia.org/wiki/File:20250916_Beishi_Xianggang_Jinhui_Daxue.jpg",
                    "2025-09-16","South gate, campus sign, flanking roof edges, crossing and barriers."],
    "commonsT4": ["Wikimedia Commons · T4, 2023", "https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_T4_building,_2023.jpg",
                  "2023","Lake elevation with broken white headers, dark mullions, tiled end wall and railing."],
    "commonsLake": ["Wikimedia Commons · LRC and T4, 2023", "https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_LRC_%26_T4,_2023.jpg",
                    "2024-01-09","View across the lake edge. Stair location, glazed return and island."],
    "commonsDusk": ["Wikimedia Commons · Learning Resource Centre at dusk", "https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_LRC_building,_2023.jpg",
                    "2023-10-10","Light levels, position of the reading room, lower decks and glazing facing the lake."],
    "commonsCC": ["Wikimedia Commons · CC, 2023", "https://commons.wikimedia.org/wiki/File:UIC_1st_phrase_campus,_CC_block,_2023.jpg",
                  "2023","Glazed gallery, fins and stepped promenade."],
    "map": ["BNBU · Campus guide", "https://www.bnbu.edu.cn/campus_life/Campus_Map.htm",
            "2026-10-27", "Illustrated guide dated by asset filename. Building identity and adjacency only."],
    "v89": ["Campus layout · v89", "https://github.com/starright00631-dev/bird/blob/09c1a3bc6fe472efba2d34206d35ddd4bb71ca49/campus/LAYOUT_CORRECTION_ISSUE13.md",
            "2025-06-10", "Image date reported by v89. Footprints use the November 2026 OSM interpretation. Heights are model-relative."],
    "osm": ["OpenStreetMap · Zhuhai", "https://www.openstreetmap.org/#map=16/22.3590/113.5120",
            OSM["accessed"], "Extract date. © OpenStreetMap contributors, ODbL. Mapped outlines and paths may reflect proposals."],
    "core": ["RLP · Arrival axis and waterfront", "https://www.sohu.com/a/246378126_803109",
             "2018-08-10", "Architect's description of the flanking sports complex and hall, lower platforms, projecting decks and lakeside circulation."],
    "rlp": ["Ronald Lu & Partners · Phase I", "https://rlp.asia/en/project/beijing-normal-university-hong-kong-baptist-university-united-international-college/",
            None, "Design rationale for courtyards, balconies, bridges and the lakeside resource centre."],
    "business": ["FBM · T1", "https://fbm.bnbu.edu.cn/en/about_us/contact_us.htm", None,
                 "Entrance side. Brick, ribbon windows, white projections, two-storey piers and covered link."],
    "village": ["Admissions · residences I", "https://admission.bnbu.edu.cn/info/1734/1470.htm", None,
                "Courtyard view. Staggered frames, recessed balconies, warm accents and clock."],
    "residence": ["Admissions · residences II", "https://admission.bnbu.edu.cn/info/1734/1469.htm", None,
                  "Exterior with green 1, deep bays, dark railings and stepped terrace."],
    "phase2": ["BNBU · Phase II photos and designs", "https://www.bnbu.edu.cn/info/1075/108089.htm",
               "2025-06-16", "Photos 3–6 show the ring, hub and pond. The tall library images are design views."],
    "aedas": ["Aedas · Phase II master plan", "https://www.aedas.com/en/project/bnu-hkbu-united-international-college-uic-no-2-campus/",
              None, "Design reference only. Completion varies across the site."],
    "newlibrary": ["Aedas · new Learning Resources Center", "https://www.aedas.com/en/project/learning-resources-center-at-beijing-normal-hong-kong-baptist-university-bnbu-no-2-campus/",
                   None, "Design with vertical fins, deep cutout and glazed atrium. Listed as ongoing."],
    "eye": ["Aedas + DSARD · Phase II spatial design", "https://www.archiposition.com/items/20250402052727",
            "2025-04-02","Design description of the shared courtyard, teaching and office platform, tower, sky links and library."],
    "northViews": ["Aedas · Phase II photos and renderings", "https://www.arkitera.com/en/project/beijing-normal-hong-kong-baptist-university-bnbu-no-2-campus/",
            None,"The residence ring and institute from above, yellow number 3, rendered laboratory roofs, horizontal office fins and library."],
    "academic": ["BNBU · teaching cluster", "https://www.bnbu.edu.cn/info/1078/105779.htm",
                 "2025-03-10", "Five teaching and laboratory blocks and an office building. Topping out is not confirmation of public access."],
    "virtual": ["BNBU · panoramic tour", "https://www.4dmodel.com/UICcode/code/", "2020-07-10",
                "Historical Phase I cross-check. Launch date from the university."],
}
for photo in read("connection_photos_v72.json")["photos"]:
    SOURCES[photo["id"]] = [photo["title"],photo["source_url"],None,photo["observed"]]

def parts(g):
    if g.is_empty:
        return
    if g.geom_type == "Polygon":
        if g.area > 0.001:
            yield shapely.orient_polygons(g)
    elif hasattr(g, "geoms"):
        for child in g.geoms:
            yield from parts(child)

def shape(rings):
    return shapely.union_all([Polygon(r['outer'],r.get('holes',[])).buffer(0) for r in rings])

def way(i):
    return Polygon(WAYS[i]["xy"]).buffer(0)

def site_data():
    sites = {}
    def add(key, name, en, kind, zone, models, refs, detail, status="mapped", alias="", color=""):
        polygons = [s[0] for s in models]
        footprint = shapely.union_all(polygons)
        x,y = footprint.centroid.coords[0]
        top = max(s[2] for s in models)
        info = dict(id=key, name=name, en=en, kind=kind, district=zone, status=status,
                    xyz=[round(x,2),round(y,2),round(top,2)], bounds=[round(n,2) for n in footprint.bounds],
                    area=round(footprint.area,1), sources=list(dict.fromkeys(["map","osm","campusPhotos"] + refs)),
                    note=detail, alias=alias, accent=color,
                    outline=[[[round(x,2),round(y,2)] for x,y in p.exterior.coords] for p in parts(footprint)])
        sites[key]=(models,info,footprint)
    names = {
        'T1':'厚德楼','T2':'人文楼','T3':'格物楼','T8':'博简楼','T29':'教学楼',
        'T29_SSAC_PODIUM':'博雅小镇平台','T4_SSAC':'师生活动中心 · 春晖园','YUZHAN':'榆栈','CC':'文化创意群落',
        'LRC':'学习资源中心','SPORT':'体育馆','HALL':'大学会堂','THEATRE':'演艺厅','ADMIN':'行政楼',
        'P2_CIRCULAR_COMMONS':'鹦鸣馆','P2_LRC_LAB_COMPLEX':'高等研究院 · 餐厅'}
    for n,name in enumerate("明心 尚贤 仁爱 抱朴 真知 笃行 博文 雅志 雪芹 阳明 东坡 歌德 雨果 莎翁 容闳".split(),15):
        names[f'V{n}']=name+'楼'
    for n,name in enumerate("雍雅苑 二期宿舍 乐雅苑 二期宿舍 宏雅苑 正雅苑".split(),1):
        names[f'D{n}']=name
    for b in BASE["buildings"]:
        key = b["id"]
        kind = b['family']
        en=b["display_label"].split(" · ")[-1].split(" / ")[0]
        models=[(shape(p["rings"]),p["z_min"],p["z_max"],max(1,p["levels"]-p.get("min_level",0)),p["role"]) for p in b["parts"]]
        zone="Academic"
        color=""
        alias=""
        status="mapped"
        refs=["v89","rlp"]
        if kind=='T' or key=='T29':
            kind='T'
            refs+=['teachingPhotos','P11','P13','P03','virtual']
            if key=='T4': refs[:0]=['commonsT4','commonsLake']
            if key=='T1': refs.insert(0,'business')
            if key in ('T4','T5','T6','T7','T8'):refs.insert(0,'P02')
            note="Warm tiled walls, continuous window strips and projecting white frames. Bay spacing and door positions are estimates."
            if key in ('T1','T2','T3'):
                refs.append('names')
                note="Three ribbons at the green, four at the road, tall white bays and a dark projecting stair. Window breaks, undercuts and bay spacing are inferred from the teaching gallery and aerial views."
            if key=='T7':
                note="The north elevation follows the teaching gallery photo. Two groups of sloping screens, staggered window headers, orange corridors and a stair beside the lecture hall are visible. Door locations, paths and vent details are estimates."
            elif key in ('T5','T6'):
                note="The lecture halls, tilted screens and open corridors follow the mapped wings and the adjoining court. Slat and door spacing are inferred from T7."
            if key=="T4":
                note=f"The four window bands facing the island use {FRONTAGES['T4_island']['lights']} divisions each. The spacing and folded headers follow visible repeats in the 2023 photo. Exact pane boundaries and sizes remain unverified."
        elif kind=='V':
            zone="Bo Ya Town"
            refs=['virtual','village','P07','P14','P11','v89']
            if key=='V16':refs.insert(0,'artsHill')
            color=['cf9145','c88843','d89b4d','d5a656','c79c54','c78a45','b48347','d59841','cd9946','d3a45f','9b7550','b58154','bb8242','bf8b50','cf9039'][int(key[1:])-15]
            note="Staggered balcony surrounds and shaded galleries. The color sequence and individual recesses are inferred from housing photos."
        elif kind=='D':
            zone="Phase II"
            n=int(key[1:])
            en=f'Residence {n}'
            refs=['phase2','residence','northViews','eye','aedas','v89']
            color=['87a633','77508d','e5be25','d7763d','125587','0496ad'][n-1]
            note="Stepped wings with an elevated link and a colored floor break. " + ("Number and color visible in exterior photographs." if n!=4 else "Accent and exact sign location need confirmation.")
        elif key=='P2_CIRCULAR_COMMONS':
            zone="Phase II"
            en="Alumni Hub"
            kind="hub"
            refs=["phase2","v89"]
            p=models[0][0]
            models=[(p,0,8.75,2,"pavilion")]
            note="Timber-colored raised drum with a dark ribbon of glass. Name from the university guide, height from OSM way 1191618603."
        elif key=='P2_LRC_LAB_COMPLEX':
            zone="Phase II"
            en="Institute for Advanced Study & dining"
            alias=key
            key="IAS"
            kind="ias"
            refs=["phase2","v89"]
            # The university pond view shows two glazed levels and a roof
            # garden, with a much wider ground platform. Preserve the mapped
            # atrium but do not turn each setback into another floor.
            deck,lower,terrace,upper=[m[0] for m in models]
            models=[(deck,0,.58,1,'plaza'),(lower,.58,5.3,1,'dining'),
                    (terrace,5.3,5.6,1,'gallery'),(upper,5.6,10.36,1,'institute')]
            note="The campus guide identifies the institute and dining. Two glass levels and the white roof ring follow the university pond photographs. Terrace height and number of interior floors remain uncertain."
        else:
            kind=key
            zone={"LRC":"Lake","CC":"Lake","T4_SSAC":"Lake","T29_SSAC_PODIUM":"Bo Ya Town","YUZHAN":"Bo Ya Town"}.get(key,"South gate")
            if key=='LRC':
                # Seen across the lake, the glazed box sits above two distinct
                # lower levels. Scale from the ~41 m span, not a surveyed datum.
                heights = {
                    'lrc_main_cube': (10.72, 23.42, 2),
                    'lrc_steps_plinth': (0., 5.14, 1),
                    'lrc_lakeside_canopy': (5.14, 9.93, 1),
                    'lrc_terrace_wing': (0., 10.61, 2)
                }
                models=[(g, *heights[r], r) for g,b,t,n,r in models]
                refs=['commonsDusk','lrcPhotos','libraryOpening','commonsLake','P06','P16','P11','P04','v89','rlp']
                note="Four floors, glazed reading room, inclined white braces, roof light, broad stairs and planted terrace. Individual pane widths and structure are visual estimates."
            elif key in ('CC','T4_SSAC'):
                if key=='CC':
                    # The roof of the blue gallery continues the line of the
                    # adjacent white corridor in both water-side photographs.
                    models=[(g,b,19.95 if t==16 else t,n,r) for g,b,t,n,r in models]
                refs=['ccPhotos','commonsCC','core','P01','P09','P04','v89']
                note="The waterfront photographs show a folded pair of studio roofs, projecting blue gallery, the open galleries and the white western screens. Spacing, terrace depth and stairs are estimates."
            elif key in ('YUZHAN','T29_SSAC_PODIUM'):
                refs+=['P07','P14']
                note="Residential support building. Extent from the map, openings and finishes inferred."
            else:
                refs=['campusPhotos','core','P11','P16','P04','v89','rlp']
                note={"SPORT":"Rooftop ball courts, fencing and a deep projecting white fascia.",
                      "HALL":"Broad, light roof rim, circular roof light and screened walls.",
                      "ADMIN":"Regular vertical window fins beside the University Hall.",
                      "THEATRE":"Compact hall behind the entry plaza and lake steps."}[key]+" Dimensions and service fittings are approximate."
        if key in ('HALL','ADMIN'):
            high={'HALL':18.78,'ADMIN':24.21}[key]
            models=[(p,b,high,n,r) for p,b,t,n,r in models]
            refs[:0]=['commonsGate','P11']
            if key=='HALL':
                note="Inclined entrance fascia, glazed stair, pale perforated veil, circular roof light and a tiled service wall. Flight lengths, plant and panel patterns are inferred."
            else:
                note="Five upper window rows, white frames on the projecting corner and long roof beams. Inward-facing windows and door positions are inferred."
        if key=='SPORT':
            models=[(p,b,22.37,n,r) for p,b,t,n,r in models]
            refs[:0]=['commonsGate','P11']
            note="Three tennis courts above a pale stone street wall, large raised letters, a dark tiled corner and an overhanging entrance frame. Height, rear bays and rooftop equipment are inferred."
        if key=='T4_SSAC':
            en='Staff and Student Activities Centre · Chunhui Yuan'
            refs=['activities','virtual','commonsT4','teachingPhotos','commonsLake','P01','P09','P04','v89']
            note="Rounded dining terraces, a turning timber stair and paired upper windows beside T4. An open canopy, skylight and green roof face the teaching courts. Signs reflect historic photos, tenants may change. The centre lists T4-203. Only the exterior is modelled."
        if key in ('T29','T29_SSAC_PODIUM','T4'):refs.insert(0,'activities')
        # These three footprints lie entirely inside the same two-level
        # podium. Count only the levels visible above its planted roof.
        if key in ('V15','V16'):
            # The residence court sits above Excellent Road. Preserve
            # the number of storeys and raise the ground datum with it.
            # A perspective fit to the V16 roof, three balcony rows, V15
            # corners and the base of the portico suggests different heights.
            pitch=3.6 if key=='V16' else 3.4
            models=[(p,2.416,n*pitch+2.416,n,r) for p,b,t,n,r in models]
            note="The white end wall, narrow window stack and screened stair face the raised residence court. The heights of V15 and V16 are estimated from perspective, not surveyed."
        if key in ('V16','V18','V20','V22'):
            refs[:0]=['virtual','village']
            note="The south side follows the frame groups visible in the enlarged 360° campus view. Upper rooms cross the shaded ground floor. The back, window sizes, height and internal walls are approximate."
        if key in ('T29','V25','V26'):
            models=[(p,7.308,t,n-2,r) for p,b,t,n,r in models]
            refs[:0]=['teachingPhotos','village','virtual']
            if key=='T29':
                note="Four classroom levels face the raised garden. The dark stair towers, pale parapets, exposed flights and glazed returns follow the teaching gallery. Stair geometry is inferred."
            elif key=='V25':
                note="Six levels facing the clock above the two-level podium. White and ochre frame groups follow the residence photo. Widths and individual openings remain approximate."
            else:
                note="Five levels above the podium beside the red walk. The outer bays and rooftop water tanks follow the residence photo. Visible stairs and window spacing are estimates."
        if key=='T29_SSAC_PODIUM':
            refs[:0]=['virtual','village','teachingPhotos']
            note="The raised garden links the V25, V26 and T29 wings above shops and service rooms. Garden paths, wall openings and ceiling levels are inferred. The bridge leads toward the clock below."
        if key=='D6':
            # A small triangular return overlooked in the older plan.
            models.append((way(1459181737),0.,9.9,3,'infill'))
        add(key,names.get(b["id"],"教学楼"),en,kind,zone,models,refs,note,status,alias,color)
    add('ART','艺峯','Arts Hill','small','Lake',[(way(1201625883),0,7.885,1,'arts')],['artsHill','artsOpening','P11','virtual'],
        "Guqin hall and pond. White gable, lettering, round posts and cascade follow the 2019 opening photos. The long sides and ridge height are estimates.")
    add('ART-S','艺峯南翼 · 射道馆','Arts Hill · archery','small','Lake',[(way(1201625882),0,7.386,1,'arts')],['artsHill','artsOpening','virtual'],
        "Open gabled canopy beside the mapped archery field. Position of trusses and equipment inferred. The identity of the wing is based on its position beside the field.")
    add('PLAZA','湖畔平台','Lakeside pavilion','small','Lake',[(way(1201625876),0,8.937,1,'roof')],['zhonghe','square','P11','P16','campusPhotos'],
        "White screened pavilion with timber panels and a freestanding inscription. The Zhonghe sculpture by Van Lau and nearby flagpoles are visually interpreted. Heights, perforations and flag graphics are estimates.")
    # The two shop points are mapped. The lake-side view shows a rounded
    # terrace with doors beneath it. The plan is a fitted arc and one chord.
    from math import cos,sin,asin,tau
    radius=8.67
    alpha=asin(4.16/radius)
    a=-2.158-tau/4
    arc=[a+alpha+(tau-2*alpha)*j/31 for j in range(32)]
    frontage=Polygon([(234.5+radius*cos(u),-143.9+radius*sin(u)) for u in arc])
    add('QUAY','湖畔商铺','Lakeside shops','quay','Lake',[(frontage,0.,4.02,1,'shops')],
        ['commonsCC','ccPhotos','core'],'The convenience store and shop have mapped points. The circular deck, glazing and shop depth are estimated from a lakeside photo. Shop names can change.','inferred')
    # A single-storey bar intersects the end of Yang Ming House in plan.
    # Keep the two exposed wings, so no new walls cut through the house.
    exposed=way(1206553328).difference(shapely.union_all([sites[k][2] for k in ('V23','V24')]))
    for key,cn,en,poly in (
        ('V24-S','阳明楼旁商铺','Shops by Yang Ming House',exposed),
        ('V28-S','莎翁楼旁商铺','Shops by Shakespeare House',way(1202303549))):
        add(key,cn,en,'shops','Bo Ya Town',[(poly,0,4.1,1,'frontage')],['village'],
            'Mapped one-storey outline and nearby food outlets. Shop division, sign order, awnings and openings are estimates. Tenants may change.')
    add('D-WEST','D4 西侧附楼','West annex by D4','annex','Phase II',
        [(way(1434554457),0.,5.1,1,'annex')],['phase2'],
        'Mapped near the outer ring and shown in the illustrated campus guide. The function, number of floors and openings are uncertain.')
    add('E-HOUSE','东侧住宅','Eastern residence','annex','Lake',
        [(way(1215697328),0.,6.6,2,'house')],['osm'],
        'Mapped residential footprint on the eastern hillside. Two floors and window arrangement are inferred. No public access implied.')
    add('N-TOWER','智慧之眼 · 庭院塔楼','Courtyard tower','small','North campus',
        [(way(1459105140),0.,40.2,1,'shaft')],['eye','northViews'],
        'The architects identify the courtyard tower as a focal point. Height from the 40.2 m map entry. The detailing is inferred.','developing')
    add('N-WEST','北区西侧附楼','Northwest annex','annex','North campus',
        [(way(1459082765),0.,5.8,1,'annex')],['osm'],
        'Mapped as a single storey beside the north boundary. Included as context. Current use and access unconfirmed.','developing')
    # A separate clubhouse south of the courts, visible in the facilities
    # photos but absent from the outdoor mapping snapshot.
    add('TENNIS','乡村网球俱乐部','Tennis Country Club','tennis','Sports Park',
        [(Polygon([(-66.52,673.93),(-43.254,674.391),(-43.432,683.471),(-66.698,683.01)]),0,5.53,1,'clubhouse')],
        ['park','club','parkViews','virtual'],"Tennis clubhouse by the six hard courts. The pitched roof, signage and opening rhythm follow the photos. Footprint, height and individual doors are inferred.",'inferred')
    # Preserve the distinction between current mapped structures and design views.
    for i in range(5):
        add(f'N{i+1}','教学实验楼','Teaching & laboratories '+str(i+1),'north','North campus',
            [(way(1384048510+i),4.6,28.65,5,'teaching')],['academic','northViews','eye','aedas'],
            "N codes are local. Six levels including the shared base. Ribbon windows, end screens and rooftop arrays follow the architects' renderings. Completion and access need confirmation.","developing")
    add('N-BASE','智慧之眼 · 教学组团平台','Eye of Wisdom · Teaching court & links','northBase','North campus',
        [(way(1384101161),0,4.6,1,'deck')]+[(way(i),4.6,23.9,4,'link') for i in range(1384101157,1384101161)],
        ['academic','northViews','eye','aedas'],"Mapped podium and connecting wings. Facade divisions are provisional.","developing")
    add('N-OFFICE','办公组团','Academic offices','north','North campus',
        [(way(1388933765),0,4.5,1,'deck'),(way(1459082762),4.5,13,2,'link')]+
        [(way(i),4.5,31.45,6,'office') for i in (1446422779,1446422780)],
        ['academic','northViews','eye','aedas'],"Two wings around an elevated connection. Function and model dimensions are provisional.","developing")
    add('N-LRC','二期学习资源中心','Phase II Learning Resource Centre','newlibrary','North campus',
        [(way(1459105120),0,5.5,2,'deck'),(way(1459105121),5.5,10.7,1,'plinth'),(way(1459105119),10.7,61.1,7,'library')],
        ['newlibrary','aedas','phase2','eye','northViews'],"Design study. The mapped 61.1 m tower is marked under construction. This is separate from the oval institute beside the pond.","design")
    add('N-GATE','东大门','East gate','small','North campus',[(way(1459105110),0,9.9,1,'roof')],['aedas'],
        "Design study from the mapped construction outline. No assertion of current access.","design")
    return sites
