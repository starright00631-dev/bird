"""More distant ridges from the same one-degree elevation tile.

Join the edge vertices of the 32 m ground grid to a coarser landscape.
The outer mesh is visible from the campus. No walking surfaces or building
heights are derived from this background.
"""
import numpy as np
from pyproj import Transformer
from scipy.ndimage import map_coordinates
from .model import linear


def perimeter(arr):
    # CCW open loop, south then east then north then west.
    return np.concatenate((arr[0,:-1],arr[:-1,-1],arr[-1,:0:-1],arr[:0:-1,0]))


def horizon(w,grid,colors):
    u,v,z=w.surface
    first=perimeter(np.stack((u,v,z),axis=-1))
    first_color=perimeter(colors)
    home=np.array([u.mean(),v.mean()])
    # Approximately one sample per degree of bearing. Keep all corners.
    edge=np.arange(len(first))
    corners=np.array([0,len(u[0])-1,len(u[0])+len(u)-2,2*len(u[0])+len(u)-3])
    selected=np.union1d(edge[::2],corners)
    radius=np.r_[0,54,np.arange(135,1375,88),np.arange(1412,4351,162),np.arange(4450,9950,263)]
    xy=home+(first[selected,:2]-home)*(1+radius[:,None,None]/3094)
    lon,lat=Transformer.from_crs(32649,4326,always_xy=True).transform(xy[...,0]+758940,xy[...,1]+2474080)
    indices=np.array([(23-lat)*3600,(lon-113)*3600])
    assert indices.min()>0 and indices.max()<3600
    raw=map_coordinates(grid,indices,order=1,output=np.float32)
    curvature=np.square(xy[...,0])+np.square(xy[...,1]-600)
    h=np.maximum(raw-26.,0)-.065-curvature/12742000
    h[0]=first[selected,2]
    points=np.concatenate((xy,h[...,None]),axis=2)
    light=np.clip(h[...,None]/130,0,1)
    pale=np.array(linear('426b46'))
    deep=np.array(linear('335d42'))
    rgb=(pale*(1-light)+deep*light)*np.random.default_rng(20180523).uniform(.89,1.127,light.shape)
    rgb[0]=first_color[selected]
    def faces(data,outer):
        # Wind toward the sky. The inner boundary of this strip uses all
        # vertices on the near grid so there are no T-junctions or cracks.
        offset=np.searchsorted(selected,edge,side='right')-1
        end=outer[(offset+1)%len(outer)]
        inner=np.stack((data,end,np.roll(data,-1,axis=0)),axis=1)
        strip=np.stack((data[selected],outer,np.roll(outer,-1,axis=0)),axis=1)
        return np.concatenate((inner,strip))
    def rest(data):
        a=data[1:-1]
        b=data[2:]
        c=np.roll(b,-1,axis=1)
        d=np.roll(a,-1,axis=1)
        return np.stack((a,b,c,c,d,a),axis=2).reshape(-1,3,3)
    w.use('Horizon')
    w.gradient(np.vstack((faces(first,points[1]),rest(points))),
               np.vstack((faces(first_color,rgb[1]),rest(rgb))),'meadow')
    w.metaTerrain['context']=dict(near_grid=32,projection='EPSG:32649',outer_radius_m=int(radius[-1]+3094),
         sampling='Bilinear on widening rings, 54 to 263 m radial intervals with curvature correction')
