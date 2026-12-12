"""Local archive, native aliases and title menu tests with original synthetic assets."""
import io,json,pathlib,sys,tempfile,unittest,zipfile,hashlib
from PIL import Image
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from assetvault import archive_resources,read_manifest
from packtools import convert
from javamenu import read_art,panorama,menu_logo
BASE=pathlib.Path(__file__).resolve().parents[1]
def png(size,color):
    b=io.BytesIO();Image.new('RGBA',size,color).save(b,format='PNG');return b.getvalue()
class AssetTests(unittest.TestCase):
    def test_archive_exact_bytes_and_no_code(self):
        b=io.BytesIO();data=b'{"custom":true}'
        with zipfile.ZipFile(b,'w') as z:
            z.writestr('assets/minecraft/models/item/test.json',data)
            z.writestr('assets/minecraft/../../evil.png',b'no')
            z.writestr('assets/minecraft/test.class',b'no')
            z.writestr('Test.class',b'no')
        with zipfile.ZipFile(b) as z:out,m=archive_resources(z)
        self.assertEqual(m['count'],1);self.assertEqual(m['files'][0]['sha256'],hashlib.sha256(data).hexdigest())
        with zipfile.ZipFile(io.BytesIO(out)) as z:self.assertEqual(z.read('assets/minecraft/models/item/test.json'),data);self.assertEqual(len(z.namelist()),1)
    def test_duplicate_rejected(self):
        import warnings
        b=io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            with zipfile.ZipFile(b,'w') as z:
                for _ in range(2):z.writestr('assets/minecraft/lang/en_US.lang',b'a=b')
        with zipfile.ZipFile(b) as z:
            with self.assertRaises(ValueError):archive_resources(z)
    def test_convert_and_menu(self):
        with tempfile.TemporaryDirectory() as t:
            source=pathlib.Path(t)/'source.jar';dest=pathlib.Path(t)/'pack.zip'
            with zipfile.ZipFile(source,'w') as z:
                for name,size in [('blocks/stone',(16,16)),('environment/rain',(64,256)),('gui/container/hopper',(256,256)),('gui/title/minecraft',(256,256)),('gui/widgets',(256,256)),('font/ascii',(128,128))]:z.writestr('assets/minecraft/textures/'+name+'.png',png(size,'#88cc88'))
                for i in range(6):z.writestr('assets/minecraft/textures/gui/title/background/panorama_'+str(i)+'.png',png((256,256),(i*40,80,140,255)))
            convert(BASE/'assets/catalog.json',dest,source)
            m=read_manifest(dest);self.assertEqual(m['count'],12)
            with zipfile.ZipFile(dest) as z:
                self.assertIsNone(z.testzip());self.assertIn('fusion-hopper.png',z.namelist());self.assertIn('rain.png',z.namelist());self.assertIn('default.png',z.namelist())
            art=read_art(dest);self.assertEqual(menu_logo(art).size,(310,44));self.assertEqual(panorama(art).size,(1200,320))
    def test_fallback(self):
        self.assertIsNone(panorama({}));self.assertIsNone(menu_logo({}))
if __name__=='__main__':unittest.main()
