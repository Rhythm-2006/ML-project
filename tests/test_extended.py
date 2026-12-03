import io, sys, pathlib, unittest, math
from urllib.parse import urlencode
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import app
class ExtendedTests(unittest.TestCase):
    def invoke(self,row):
        h=object.__new__(app.Handler); h.path='/'; responses=[]
        h.send=lambda body,status=200: responses.append((status,body))
        data=urlencode(row).encode(); h.headers={'Content-Length':str(len(data))}; h.rfile=io.BytesIO(data)
        h.do_POST(); return responses[0]
    def test_each_brand(self):
        for brand in app.CAT['brand']:
            r=next(r for r in app.ROWS if r['brand']==brand)
            q={k:r[k] for k in ['brand','variant','city','fuel','transmission','year','km']}
            status,body=self.invoke(q); self.assertEqual(status,200,brand)
            self.assertIn('&#8377;',body)
            self.assertTrue(math.isfinite(app.estimate({k:v for k,v in r.items() if k!='price'})))
    def test_invalid(self):
        r=app.ROWS[0]; q={k:r[k] for k in ['brand','variant','city','fuel','transmission','year','km']}
        for key,value in [('brand','invalid'),('variant','invalid'),('year',1900),('km',-1),('km','abc'),('city','invalid')]:
            self.assertEqual(self.invoke({**q,key:value})[0],400)
    def test_html_encoding(self):
        for body in [app.form(),app.insights(),app.performance()]:
            self.assertNotIn(chr(7),body)
            self.assertNotIn(chr(65533),body)
            self.assertIn('charset="utf-8"',body)
if __name__=='__main__': unittest.main()
