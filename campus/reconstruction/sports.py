"""Markings, nets, roof courts and Huitong village surroundings."""
from shapely.geometry import LineString, Point
from .catalogue import shape, BASE
from .model import rectangle, shift, cos, sin, TAU

def village(w):
    w.use('Huitong')
    for v in BASE['village_villas']:
        p=shape(v['rings'])
        q,a,length,width=rectangle(p)
        pt=lambda u,v:shift(q,a,u,v)
        col=w.rng.choice(('e5decb','d5c7b2','e4d1b6','cec1a9'))
        w.box(q,4.2,length,width,8.4,col,a,'stone')
        for side in (-1,1):
            for floor in range(3):
                z=floor*2.75+1.68
                for j in range(3):
                    w.box(pt((j-1)*length*.29,side*width/2),z,1.7,.17,1.68,'4e6570',a,'glass')
                    w.box(pt((j-1)*length*.29,side*(width/2+.12)),z-.87,1.9,.32,.11,'efe3cb',a)
                w.box(pt(0,side*width/2),z+1,length+.12,.28,.16,'ece4d7',a)
                w.box(pt(side*length/2,0),z,.12,2,1.55,'547481',a,'glass')
            w.face([(*pt(side*length/2,side*width/2),8.4),(*pt(side*length/2,0),10.4),
                    (*pt(side*length/2,-side*width/2),8.4)],col)
            roof=w.rng.choice(('765749','725246','665857','6f605a'))
            w.bar((*pt(0,0),10.44),(*pt(0,side*(width/2+.53)),8.28),length+1.18,.24,roof,'roof')
        w.box(q,10.57,length+1.43,.32,.21,'564945',a)
