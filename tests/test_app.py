import io, sys, pathlib, unittest
from urllib.parse import urlencode
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
class TestApp(unittest.TestCase):
    def handler(self,path,payload=None):
        h=object.__new__(app.Handler); h.path=path; responses=[]
        h.send=lambda body,status=200: responses.append((status,body))
        if payload is None: h.do_GET()
        else:
            data=urlencode(payload).encode(); h.headers={'Content-Length':str(len(data))}; h.rfile=io.BytesIO(data); h.do_POST()
        return responses[0]
    def test_pages(self):
        for p in ['/','/insights','/performance','/about']:
            status,body=self.handler(p); self.assertEqual(status,200); self.assertIn('AutoValue',body)
    def test_prediction(self):
        r=app.ROWS[0]; q={k:r[k] for k in ['brand','variant','city','fuel','transmission','year','km']}
        status,body=self.handler('/',q); self.assertEqual(status,200); self.assertIn('Estimated listing price',body)
        q['km']=-1; self.assertEqual(self.handler('/',q)[0],400)
if __name__=='__main__': unittest.main()
