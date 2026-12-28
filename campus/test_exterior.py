"""End-to-end checks on the actual bytes consumed by the exterior viewer."""
import hashlib
import json
import math
from pathlib import Path
import struct
import unittest

import numpy as np
import shapely
from shapely.geometry import Point,Polygon

from reconstruction.catalogue import BASE, CAMPUS, OSM, VERSION, site_data, shape


class CampusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model=CAMPUS/'generated'
        if not (model/'campus.json').exists():
            raise RuntimeError('Run python campus/build_exterior.py before checking the release')
        cls.data=json.loads((model/'campus.json').read_bytes())
        cls.binary=(model/cls.data['model']['file']).read_bytes()
        head=struct.unpack_from('<I',cls.binary,12)[0]
        cls.glb=json.loads(cls.binary[20:20+head])
        cls.start=28+head
        cls.catalogue=site_data()

    def array(self,index):
        accessor=self.glb['accessors'][index]
        view=self.glb['bufferViews'][accessor['bufferView']]
        n=int(accessor['type'][-1])
        self.assertEqual(view['byteLength'],accessor['count']*n*4)
        return np.frombuffer(self.binary,dtype='<f4',offset=self.start+view['byteOffset'],
                             count=accessor['count']*n).reshape(-1,n)

    def test_geographic_coverage(self):
        sites=self.data['sites']
        self.assertEqual(self.data['version'],VERSION)
        self.assertEqual(set(sites),set(self.catalogue))
        self.assertGreaterEqual(len(sites),53)
        aliases=[i['alias'] or k for k,i in sites.items()]
        self.assertEqual(len(set(aliases)),len(aliases))
        for old in BASE['buildings']:
            self.assertIn(old['id'],aliases)
        self.assertEqual(sites['IAS']['alias'],'P2_LRC_LAB_COMPLEX')
        self.assertEqual(sites['N-LRC']['status'],'design')
        self.assertGreater(sites['N-LRC']['xyz'][1]-sites['IAS']['xyz'][1],500)
        self.assertEqual(self.data['spatialReference']['epsg'],32649)
        self.assertEqual(self.data['spatialReference']['origin'],OSM['origin'])
        self.assertTrue('OpenStreetMap' in self.data['credit'])
        for k,(models,info,shape_) in self.catalogue.items():
            self.assertAlmostEqual(shape_.area,sites[k]['area'],places=1)
            self.assertTrue(shape_.is_valid and all(e[0].is_valid for e in models))
            for ref in info['sources']:
                name,url,date,note=self.data['sources'][ref]
                self.assertTrue(name and url.startswith('http') and note)

    def test_each_family_has_depth(self):
        for k,site in self.data['sites'].items():
            stats=self.data['stats'][k]
            self.assertGreater(sum(stats.values()),30,k)
            if site['kind']!='small':
                self.assertGreater(stats['glass'],5,k)
            if site['kind'] in ('T','D','V'):
                self.assertGreater(stats['glass'],120,k)
                self.assertGreater(stats['frame'],20,k)
                self.assertGreater(stats['metal'],10,k)
            if site['kind']=='V':self.assertGreater(stats['hvac'],0)
        for key,x,y,z,a,width,height,text,*_ in self.data['labels']:
            if key[:1]=='D' and key in self.catalogue:
                self.assertLessEqual(z+height/2,self.data['sites'][key]['xyz'][2]+.1,(key,text))
        self.assertEqual({p[7] for p in self.data['labels'] if p[0] in {f'D{n}' for n in range(1,7)}},set('123456'))

    def test_actual_landmarks(self):
        d=self.data
        self.assertGreaterEqual(len(d['water']),6)
        self.assertGreaterEqual(len(d['water'][0][1]),1)
        self.assertGreaterEqual(len(d['access']['stairs']),21)
        self.assertGreaterEqual(len(d['access']['ramps']),18)
        self.assertGreater(d['stats']['Lake_walk']['timber'],200)
        self.assertGreater(d['stats']['P2_CIRCULAR_COMMONS']['timber'],70)
        self.assertGreater(d['stats']['LRC']['glass'],350)
        self.assertGreater(d['stats']['SPORT']['mark'],30)
        self.assertGreater(d['stats']['Sports_park']['mark'],60)
        self.assertGreater(d['stats']['Canopies']['surface'],50)
        self.assertGreater(d['terrain']['range_m'][1],100)
        self.assertLess(d['terrain']['range_m'][0],0)
        self.assertEqual([i[7] for i in d['labels'] if i[0]=='LRC'],
                         ['学习资源中心','LRC','LRC','LEARNING','RESOURCE','CENTRE'])
        self.assertIn('libraryOpening', d['sites']['LRC']['sources'])
        models, _, _ = self.catalogue['LRC']
        floors={role: levels for _, _, _, levels, role in models}
        self.assertEqual(floors['lrc_main_cube']+floors['lrc_terrace_wing'],4)
        upper=next(x for x in models if x[-1]=='lrc_main_cube')
        lower=next(x for x in models if x[-1]=='lrc_steps_plinth')
        self.assertGreater(upper[1],lower[2]+4)
        self.assertTrue(any(abs(z1-lower[2])<.05 and width>10 for _,_,_,z1,width in d['access']['stairs']))

    def test_plant_clearance(self):
        trees=self.data['trees']
        self.assertGreater(len(trees),600)
        self.assertTrue({'slim','broad','blossom','palm'}<={t[-1] for t in trees})
        mask=shapely.union_all([shape(q['rings']) for q in BASE['waters']]+
                               [poly for _,_,poly in self.catalogue.values()])
        shapely.prepare(mask)
        x,y=np.asarray([p[:2] for p in trees]).T
        hits=shapely.contains_xy(mask,x,y)
        self.assertEqual(np.sum(hits),0,np.array(trees)[hits][:10])

    def test_glb_structure_and_bounds(self):
        self.assertEqual(struct.unpack_from('<4sII',self.binary),(b'glTF',2,len(self.binary)))
        self.assertEqual(self.data['model']['sha256'],hashlib.sha256(self.binary).hexdigest())
        self.assertEqual(len(self.binary),self.glb['buffers'][0]['byteLength']+self.start)
        self.assertEqual(self.glb['nodes'][0]['children'],list(range(1,len(self.glb['nodes']))))
        self.assertTrue(np.allclose(self.glb['nodes'][0]['rotation'],[-math.sqrt(.5),0,0,math.sqrt(.5)]))
        for i,attr in enumerate(self.glb['accessors']):
            a=self.array(i)
            self.assertTrue(np.isfinite(a).all())
            self.assertTrue(np.allclose(a.min(0),attr['min']) and np.allclose(a.max(0),attr['max']))
        for mesh in self.glb['meshes']:
            attrs=mesh['primitives'][0]['attributes']
            p,n=self.array(attrs['POSITION']),self.array(attrs['NORMAL'])
            self.assertTrue(len(p)>0 and len(p)%3==0 and len(n)==len(p))
            self.assertTrue(np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4))
        seen=set()
        for node in self.glb['nodes'][1:]:
            meta=node['extras']
            seen.add(meta['site'])
            self.assertEqual(meta['scene_version'],VERSION)
            self.assertIs(meta['is_surveyed'],False)
            self.assertIs(meta['bird_glass_denominator'],False)
            if 'extensions' not in node:continue
            attrs=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            p,r,s,c=[self.array(attrs[k]) for k in ('TRANSLATION','ROTATION','SCALE','_COLOR_0')]
            self.assertEqual(len({len(p),len(r),len(s),len(c)}),1)
            self.assertTrue(np.allclose(np.linalg.norm(r,axis=1),1,atol=1e-5))
            self.assertTrue((s>0).all() and (c>=0).all() and (c<=1).all())
            if meta['site'] in self.catalogue:
                self.assertLessEqual(p[:,2].max(),self.data['sites'][meta['site']]['xyz'][2]+5,node['name'])
        self.assertTrue(set(self.catalogue)<=seen)
        self.assertEqual(self.data['coverage']['measuredPanes'],0)

if __name__=='__main__':
    unittest.main()
