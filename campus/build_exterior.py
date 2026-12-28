"""Build the campus exterior and the viewer record from the reviewed local inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.request import urlopen

from reconstruction.model import World, BinaryScene
from reconstruction.catalogue import CAMPUS
from reconstruction.land import prepare, terrain, streets, bridges
from reconstruction.stadium import sports
from reconstruction.sports import village
from reconstruction.architecture import buildings
from reconstruction.grounds import grounds
from reconstruction.trees import garden, forest
from reconstruction.fixtures import fixtures
from reconstruction.views import cameras

TILE = 'N22E113.hgt.zip'
DIGEST = '134d31f23a96d97e695c9db3c33d38f9282d0d1b351438e687acb300264bebfa'

def tile_path(path):
    if path is None:
        local=CAMPUS.parent/'.work'/TILE
        path=local if local.exists() else CAMPUS/'generated'/TILE
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with urlopen('https://terrain.ardupilot.org/SRTM1/'+TILE,timeout=65) as fh:
                data=fh.read(28_000_000)
            if hashlib.sha256(data).hexdigest()!=DIGEST:
                raise ValueError('Elevation tile checksum mismatch')
            path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Incorrect elevation tile. Expected '+DIGEST)
    return path

def build(tile):
    w=World()
    prepare(w)
    terrain(w,tile)
    streets(w)
    bridges(w)
    sports(w)
    village(w)
    buildings(w)
    grounds(w)
    fixtures(w)
    # Changes to window counts must not move trees into a camera or walkway.
    w.rng.seed(23067)
    garden(w)
    w.rng.seed(78213)
    forest(w)
    cameras(w)
    return w

def export(w,output):
    output.mkdir(parents=True,exist_ok=True)
    start=time.monotonic()
    glb=output/'BNBU_Exterior.glb'
    scene=BinaryScene()
    scene.write(w,glb)
    doc=w.document()
    doc.update(terrain=w.metaTerrain,access=w.access,
               model=dict(file=glb.name,bytes=glb.stat().st_size,sha256=hashlib.sha256(glb.read_bytes()).hexdigest(),
                          nodes=len(scene.doc['nodes']),instances=sum(len(v) for v in w.instances.values())))
    (output/'campus.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
    print(doc['model'],doc['coverage'],f'Export {time.monotonic()-start:.2f}s')
    return doc

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tile',type=Path)
    parser.add_argument('--output',type=Path,default=CAMPUS/'generated')
    args=parser.parse_args()
    start=time.monotonic()
    w=build(tile_path(args.tile))
    print(f'Geometry {time.monotonic()-start:.2f}s')
    export(w,args.output)

if __name__=='__main__':
    main()
