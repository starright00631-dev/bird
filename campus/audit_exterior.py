"""Cross-check the exterior plan against mapped building and building:part ways.

Run after building the model. Overlap measures horizontal coverage by related
source data, not independent validation, facade accuracy or completion status.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

import shapely

from reconstruction.catalogue import BASE, CAMPUS, OSM, WAYS, shape, way, site_data

BOUNDARIES = (545766099, 1191854793)


def audit(doc):
    region=shapely.union_all([way(i) for i in BOUNDARIES])
    layers={}
    for name,(_,site,p) in site_data().items():
        if (name not in doc["sites"] or not doc["stats"].get(name)
             or abs(doc["sites"][name]["area"]-p.area)>.051):
            raise ValueError("Model, catalogue and plan differ at "+name)
        layers[name]=p
    if not doc['stats'].get('Canopies'):
        raise ValueError('No covered walks in the exported model')
    layers['Canopies']=shapely.union_all([shape(s['rings']) for s in BASE['canopies']])
    records=[]
    for i,o in sorted(WAYS.items()):
        tags=o["tags"]
        if not (tags.get("building") or tags.get("building:part")):continue
        p=way(i)
        if p.is_empty or region.intersection(p).area<=0:continue
        inside=region.covers(p.centroid)
        base=dict(way=i,edited=o['date'],centroidInside=inside,
                  type="building" if "building" in tags else "building:part",
                  mappedAs=tags.get("building") or tags["building:part"],
                  footprint_m2=round(p.area,3))
        if tags.get("location")=="underground":
            records.append(dict(**base,scope="underground"))
            continue
        linked={k:g for k,g in layers.items() if g.intersection(p).area>.0001}
        coverage=p.intersection(shapely.union_all(list(linked.values()))).area/p.area if linked else 0
        note=''
        if i in (1191618600,1209647875):
            note='Central courtyard in the oval institute is open in the model.'
        records.append(dict(**base,scope="surface" if inside else "boundary context",
                         sites=list(linked),planOverlap=round(coverage,6),note=note))
    surface=[r for r in records if r['scope']=='surface']
    missing=[r['way'] for r in records if r.get('planOverlap',1)<(.94 if r.get("note") else .99)]
    return dict(model=doc['model']['sha256'],boundaries=list(BOUNDARIES),mapping=OSM['accessed'],
                source=OSM['source'],credit=OSM['credit'],license=OSM["license"],
                interpretation="Plan overlaps within the supplied map extract. Nested outlines overlap and are not separate building counts. Shared mapping inputs are not survey control. Heights, windows, entrances, vegetation and paths are not tested by this calculation.",
                scope=dict(Counter(r["scope"] for r in records)),types=dict(Counter(r["type"] for r in surface)),
                minimumSurfaceOverlap=min(r["planOverlap"] for r in surface),unresolved=missing,features=records)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,default=CAMPUS/'generated/campus.json')
    parser.add_argument('--report',type=Path,default=CAMPUS.parent/'dist/qa/exterior/coverage.json')
    args=parser.parse_args()
    report=audit(json.loads(args.scene.read_bytes()))
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(report['scope'],report['types'],'minimum overlap',report['minimumSurfaceOverlap'])
    if report["unresolved"]:
        raise ValueError("Check missing or partial outlines: "+str(report["unresolved"]))

if __name__=='__main__':main()
