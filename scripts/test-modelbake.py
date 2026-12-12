"""Synthetic original fixtures; no Mojang data needed in CI."""
import json,io,struct,pathlib,sys,zipfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from modelbake import bake,compile_models,resolve,rotate,state
class BakeTests(unittest.TestCase):
    def fixture(self):
        out=io.BytesIO()
        with zipfile.ZipFile(out,'w') as z:
            data={'models/block/base':{'textures':{'a':'blocks/test'},'elements':[{'from':[4,0,4],'to':[12,12,12],'rotation':{'axis':'z','angle':22.5,'origin':[8,0,8]},'faces':{'east':{'texture':'#a','uv':[0,0,8,12]}}}]},'models/block/child':{'parent':'block/base','textures':{'a':'blocks/override'}},'blockstates/torch':{'variants':{'facing=up':{'model':'child','y':90}}}}
            for n,v in data.items():z.writestr('assets/minecraft/'+n+'.json',json.dumps(v))
        return zipfile.ZipFile(out)
    def test_parent_rotation_uv(self):
        with self.fixture() as z:
            self.assertEqual(resolve(z,'child')['textures']['a'],'blocks/override')
            data=bake(z,{'model':'child','y':90},lambda n:301 if n=='override' else 0)
            self.assertEqual(len(data),44);tex,face,flags,*pts=struct.unpack('<HBB20h',data)
            self.assertEqual(tex,301);self.assertLess(face,6);self.assertNotEqual(pts[0],pts[5]);self.assertEqual(flags,0)
    def test_record_header(self):
        with self.fixture() as z:
            data,extra=compile_models(z,{'tiles':['override'],'blocks':[{'id':1200,'mc':50,'meta':[5]}]},lambda *_:None)
            self.assertEqual(data[:4],b'CFM1');self.assertEqual(struct.unpack_from('<HHH',data,4),(1,1200,1));self.assertEqual(extra,[])
    def test_metadata(self):
        self.assertNotEqual(state(69,5),state(69,13));self.assertNotEqual(state(66,0),state(66,6));self.assertEqual(state(166,0),None)
    def test_parent_cycle(self):
        out=io.BytesIO()
        with zipfile.ZipFile(out,'w') as z:z.writestr('assets/minecraft/models/block/a.json','{"parent":"block/a"}')
        with zipfile.ZipFile(out) as z:
            with self.assertRaises(ValueError):resolve(z,'a')
if __name__=='__main__':unittest.main()
