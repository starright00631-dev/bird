"""Repeat the visual fit of each photograph against manually marked controls.

The two-dimensional coordinates are hand picks on a 768 x 576 preview.
The three-dimensional controls are estimates in model metres. Residuals
describe the camera fit to those same points, not physical survey accuracy.
"""

import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

SOURCE = Path(__file__).parent / 'evidence' / 'comparisons' / 'views.json'
W,H=768,576

def project(pose,points):
    """ENU eye point, heading clockwise from north, elevation and focal pixels."""
    x,y,z,heading,tilt,focal=pose
    front=np.array([math.sin(heading)*math.cos(tilt),math.cos(heading)*math.cos(tilt),math.sin(tilt)])
    right=np.array([math.cos(heading),-math.sin(heading),0.])
    up=np.cross(right,front)
    offset=points-[x,y,z]
    depth=offset@front
    return np.column_stack([W/2+focal*(offset@right)/depth,H/2-focal*(offset@up)/depth])

def fit(photo):
    world,image,names=zip(*photo["anchors"])
    start=np.asarray(photo["start"])
    prior=np.asarray(photo["prior"])

    def residual(pose):
        error=project(pose,np.asarray(world))-image
        # A soft penalty avoids a mathematically close but impossible camera
        # (e.g., buried under the waterfront). Weights are stored per view.
        return np.r_[error.ravel(),(pose-start)*prior]

    result=least_squares(residual,start,loss='soft_l1',f_scale=9,max_nfev=360)
    if not result.success:raise ValueError(result.message)
    x,y,z,a,b,f=result.x
    if z<=0 or f<=0:raise ValueError('Invalid photograph viewpoint')
    view=np.round([x,y,z,x+75*math.sin(a),y+75*math.cos(a),z+75*math.tan(b),
                   math.degrees(2*math.atan(H/2/f))],3)
    points=project(result.x,np.asarray(world))
    distances=np.linalg.norm(points-image,axis=1)
    return dict(view=view.tolist(),count=len(image),median_px=round(float(np.median(distances)),2),
      worst_px=round(float(distances.max()),2),controls=[
        dict(name=n,observed=target,projected=np.round(pred,2).tolist(),residual_px=round(float(error),2))
        for n,pred,target,error in zip(names,points,image,distances)])

def verify(photos):
    report={}
    for name,photo in photos.items():
        result=fit(photo)
        if not np.allclose(result['view'],photo['view'],atol=.025,rtol=0):
            raise ValueError(name+' camera differs from its reference fit')
        report[name]=result
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path)
    options=parser.parse_args()
    report=verify(json.loads(SOURCE.read_text(encoding='utf-8')))
    for name,item in report.items():
        print(name,item['count'],'controls, median',item['median_px'],'px, max',item['worst_px'],'px')
    if options.report:
        options.report.parent.mkdir(exist_ok=True,parents=True)
        doc=dict(image_px=[W,H],note="In-sample camera fit to manually chosen controls. Not a geometry accuracy measurement.",photos=report)
        options.report.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
