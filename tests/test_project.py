import sys, pathlib, unittest, math, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'src'))
from offline import *
class Tests(unittest.TestCase):
    def test_clean(self):
        rows,quality=clean()
        self.assertEqual(quality['raw_rows'],3152)
        self.assertEqual(rows[0]['price'],259000)
        self.assertEqual(rows[1]['price'],505000)
        self.assertTrue(all('EMI' not in r and r['price']>0 for r in rows))
    def test_split(self):
        a,b=split(clean()[0])
        def signature(r): return tuple(r[k] for k in FIELDS)
        self.assertFalse(set(map(signature,a)) & set(map(signature,b)))
        self.assertEqual(len(a)+len(b),3152)
    def test_saved_model(self):
        m=json.loads((ROOT/'models'/'offline_model.json').read_text())
        for r in clean()[0][:50]:
            self.assertTrue(math.isfinite(predict(m,r)))
    def test_metrics(self):
        self.assertEqual(metrics([1,2,3],[1,2,3]),{'MAE':0,'RMSE':0,'R2':1})
if __name__=='__main__': unittest.main()
