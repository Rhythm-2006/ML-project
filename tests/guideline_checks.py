import sys,io,json,hashlib,math,datetime
from pathlib import Path
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import app
def call(path='/',payload=None,raw=None):
 h=object.__new__(app.Handler);h.path=path;responses=[];h.send=lambda body,status=200:responses.append((status,body))
 if payload is None and raw is None:h.do_GET()
 else:
  b=raw if raw is not None else urlencode(payload).encode();h.headers={'Content-Length':str(len(b))};h.rfile=io.BytesIO(b);h.do_POST()
 return responses[0]
r=app.ROWS[0];q={k:r[k] for k in ['brand','variant','city','fuel','transmission','year','km']}
cases=[]
def add(id,desc,expected,fn):
 try:actual,passed=fn()
 except Exception as e:actual=str(e);passed=False
 cases.append(dict(id=id,scenario=desc,expected=expected,actual=str(actual),status='PASS' if passed else 'FAIL'))
def check(path,token):
 status,body=call(path);return f'HTTP {status}; expected content present={token in body}',status==200 and token in body
for id,path,t in [('T01','/','Predict price'),('T02','/insights','Listings by brand'),('T03','/performance','Feature importance'),('T04','/about','Rhythmpreet Singh')]:add(id,'GET '+path,'200 and named content',lambda p=path,t=t:check(p,t))
def predict_case():
 status,body=call(payload=q);return f'HTTP {status}; result displayed={"Estimated listing price" in body}',status==200 and 'Estimated listing price' in body
add('T05','Valid vehicle prediction','200; estimated price displayed',predict_case)
for i,(k,v) in enumerate([('brand','invalid'),('variant','invalid'),('year',1900),('km',-1),('km','abc'),('city','invalid'),('fuel','invalid'),('transmission','invalid')],6):
 add(f'T{i:02}','Invalid '+k+' = '+str(v),'400; unable to predict',lambda k=k,v=v:(lambda t:(f'HTTP {t[0]}; error page={"Unable to predict" in t[1]}',t[0]==400 and 'Unable to predict' in t[1]))(call(payload={**q,k:v})))
add('T14','Unknown route','404',lambda:(lambda t:(f'HTTP {t[0]}',t[0]==404))(call('/not-a-page')))
add('T15','Empty POST','400',lambda:(lambda t:(f'HTTP {t[0]}',t[0]==400))(call(raw=b'')))
def splitcheck():
 a,b=app.split(app.ROWS);sig=lambda r:tuple(r[k] for k in app.FIELDS);shared=len(set(map(sig,a))&set(map(sig,b)));return f'{len(a)} train / {len(b)} test; {shared} shared signatures',len(a)==2521 and len(b)==631 and shared==0
add('T16','Grouped split','2,521/631; no overlap',splitcheck)
def modelcheck():
 m=app.estimate({k:v for k,v in r.items() if k!='price'});return f'INR {m:,.0f}; finite={math.isfinite(m)}',math.isfinite(m) and m>=0
add('T17','Saved model prediction','Finite nonnegative INR prediction',modelcheck)
out={'tested_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version_sha256':hashlib.sha256((ROOT/'app.py').read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((ROOT/'models/best_model.joblib').read_bytes()).hexdigest(),'method':'Direct HTTP handler invocation (no socket), real saved XGBoost pipeline and local data','cases':cases}
(ROOT/'reports'/'guideline_test_report.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print([(x['id'],x['status']) for x in cases])
