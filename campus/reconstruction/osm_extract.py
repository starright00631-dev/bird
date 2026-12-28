"""Reduce an OSM /map JSON response to attributed public outdoor geometry only.

Optional maintenance tool. The normal build uses the checked-in extract.
Coordinates are metres east and north from the v89 origin. No personal metadata.
"""
import argparse
import json
from pathlib import Path

from pyproj import Transformer
from shapely.geometry import LineString, Polygon, Point, box

OUT = Path(__file__).resolve().parents[1] / "evidence" / "outdoor_osm.json"
BOUNDS = "113.504,22.348,113.522,22.370"
KEYS = ("highway", "building", "building:levels", "building:part", "landuse",
        "bridge", "level", "height", "layer", "surface", "natural", "leisure",
        "water", "width", "crossing", "location", "construction", "sport", "name",
        "name:en", "roof:shape", "lanes", "incline", "covered", "area", "footway")
def extract(source, date):
    elements = json.loads(source.read_bytes())["elements"]
    project = Transformer.from_crs(4326, 32649, always_xy=True).transform
    nodes = {}
    for e in elements:
        if e["type"] == "node":
            x, y = project(e["lon"], e["lat"])
            nodes[e["id"]] = [round(x - 758940, 2), round(y - 2474080, 2)]
    crop = box(-770, -475, 590, 1870)
    result = []
    for e in elements:
        tags = e.get("tags", {})
        if e["type"] != "way" or (e["id"] not in (545766099,1191854793) and
                                  not any(k in tags for k in KEYS[:5] + ("natural", "leisure"))):
            continue
        if any(n not in nodes for n in e["nodes"]):
            continue
        points = [nodes[n] for n in e["nodes"]]
        if not crop.intersects(LineString(points)):
            continue
        result.append(dict(id=e["id"], date=e["timestamp"][:10],
                           tags={k:tags[k] for k in KEYS if k in tags}, xy=points))
    campus=[Polygon(v['xy']).buffer(4) for v in result if v['id'] in (545766099,1191854793)]
    places=[]
    for item in elements:
        tags=item.get('tags',{})
        if item['type']!='node' or not tags:continue
        p=nodes[item['id']]
        if not any(a.covers(Point(p)) for a in campus):continue
        kind=next((tags[k] for k in ('amenity','shop','tourism','entrance','office','man_made','highway')
                   if tags.get(k)),None)
        if kind not in {'restaurant','cafe','food_court','fast_food','bakery','convenience','doctors',
                        'copyshop','parcel_locker','post_office','social_centre','artwork',
                        'educational_institution','flagpole','bus_stop','yes'}:continue
        if kind=='yes' and tags.get('entrance')!='yes':continue
        if 'name' not in tags and kind!='flagpole':continue
        places.append(dict(id=item['id'],xy=p,name=tags.get('name','旗杆').replace(chr(10),' '),
                           en=tags.get('name:en',''),kind='entrance' if kind=='yes' else kind,
                           date=item['timestamp'][:10]))
    return dict(credit="© OpenStreetMap contributors", license="ODbL 1.0",
                attribution="https://www.openstreetmap.org/copyright",
                source="https://api.openstreetmap.org/api/0.6/map.json?bbox=" + BOUNDS,
                accessed=date, epsg=32649, origin=[758940,2474080], ways=result, places=places)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("date", help="date of retrieval, YYYY-MM-DD")
    args = parser.parse_args()
    data = extract(args.source, args.date)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",",":")).replace('},{"id":','},\n{"id":') + "\n", encoding="utf8")
    print(len(data["ways"]), "ways")
