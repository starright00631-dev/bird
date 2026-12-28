"""Revisit the window rhythm used in the model, directly on credited photographs.

Coordinates are pixels from the upper left of the distributed photographs.
The detections guide an architectural drawing. They carry no pane identity.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / 'evidence' / 'comparisons'

def read(name):
    return json.loads((SOURCES/name).read_text(encoding='utf8'))

def scan(image, segment, distance, prominence):
    start,end=segment
    x=np.arange(start[0],end[0])
    y=np.interp(x,[start[0],end[0]],[start[1],end[1]])
    brightness=np.stack([map_coordinates(image,[y+i,x],order=1) for i in range(-4,6)]).mean(axis=0)
    indices,_=find_peaks(-brightness,distance=distance,prominence=prominence)
    return x[indices].tolist()

def audit():
    views=read('views.json')
    reports={}
    for key,item in read('frontages.json').items():
        meta=views[item['photo']]
        filename=SOURCES/meta['file']
        if meta['source']!=item['source'] or hashlib.sha256(filename.read_bytes()).hexdigest()!=meta['sha256']:
            raise ValueError('Check image and source for '+key)
        with Image.open(filename) as picture:
            g=np.asarray(picture.convert('RGB')).mean(axis=-1)
        scans=[scan(g,row,item['distance'],item['prominence']) for row in item['rows_top_down']]
        counts=list(map(len,scans))
        if any(abs(count-target)>2 for count,target in zip(counts,item['expected_dips'],strict=True)):
            raise ValueError(f'{key} unexpected pattern {counts}')
        reports[key]=dict(photo=meta['title'],sha256=meta['sha256'],source=meta['source'],
             author=meta['author'],license=meta['license'],terms=meta['terms'],
             dimensions_px=[g.shape[1],g.shape[0]],sample_lines=item['rows_top_down'],
             brightness_minima_x_px=scans,counts=counts,model_lights=item['lights'],note=item['limits'])
        print(key,counts,'local brightness minima. Model uses',item['lights'],'divisions per row.')
    return reports

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    views=audit()
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(views,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
