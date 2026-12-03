import sys, pathlib, json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs
from html import escape
sys.path.insert(0,str(pathlib.Path(__file__).parent/'src'))
from offline import *
from diagnostic_views import diagnostics_html
ROWS,QUALITY=clean()
CAT={k:sorted(set(r[k] for r in ROWS)) for k in ['brand','city','fuel','transmission']}
VAR={b:sorted(set(r['variant'] for r in ROWS if r['brand']==b)) for b in CAT['brand']}
MODEL_FILE=ROOT/'models'/'offline_model.json'
def load():
    return json.loads(MODEL_FILE.read_text(encoding='utf-8'))
def estimate(r):
    if (ROOT/'models'/'best_model.joblib').exists() and (ROOT/'reports'/'sklearn_metrics.json').exists():
        import joblib,pandas as pd
        return float(joblib.load(ROOT/'models'/'best_model.joblib').predict(pd.DataFrame([r]))[0])
    return predict(load(),r)
def html(body):
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AutoValue | Used car price prediction</title><style>
    *{box-sizing:border-box}body{font:16px system-ui;background:#edf2f5;color:#142638;margin:0;line-height:1.5}header{background:linear-gradient(115deg,#102a43,#135d64);color:white;padding:30px max(5%,calc((100% - 1000px)/2));}header h1{font-size:38px;margin:0}nav{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}nav a{text-decoration:none;border:1px solid #ffffff55;border-radius:8px;padding:8px 14px}nav a:hover,nav a:focus-visible{background:#ffffff22}a{color:inherit}main{max-width:1000px;margin:24px auto;padding:0 18px}.card{background:white;box-shadow:0 6px 28px #102a4309;border:1px solid #dce5ec;border-radius:18px;padding:24px;margin-bottom:18px}h2{margin-top:0}form,.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:18px}label{display:block;font-weight:600}input,select,button{font:inherit;width:100%;padding:11px;border:1px solid #b9c8d4;border-radius:8px;margin-top:7px;background:white;color:#142638}button{grid-column:1/-1;min-height:48px;background:#087e70;color:white;border:0;font-weight:bold;cursor:pointer}.number{font-size:36px;font-weight:700;color:#087e70}.bar{background:#e6edf2;border-radius:6px;height:16px;margin:6px 0 14px}.bar span{display:block;height:100%;background:#087e70;border-radius:6px}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:10px;border-bottom:1px solid #ddd}small{color:#526879}footer{text-align:center;padding:24px;color:#526879}input:focus,select:focus,button:focus-visible{outline:3px solid #4cbcad;outline-offset:2px}.eyebrow{font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:#087e70}.intro{margin:0 0 24px}.result{border-left:5px solid #087e70}.table-wrap{overflow-x:auto}table{min-width:480px}@media(max-width:480px){header{padding:22px 18px}.card{padding:16px}.number{font-size:28px}form,.grid{grid-template-columns:1fr}.table-wrap{overflow-x:auto}}</style><header><h1>AutoValue</h1><p>Data-driven used car price estimation • India</p><nav><a href="/">Predict</a><a href="/insights">Dataset insights</a><a href="/performance">Model performance</a><a href="/about">About</a></nav></header><main>'''+body+'''</main><footer>Academic ML project • Estimates are not guaranteed market offers.</footer></html>'''
def select(k,title,opts,selected=None):
    return '<label>'+title+'<select name="'+k+'" id="'+k+'">'+''.join('<option'+(' selected' if x==selected else '')+'>'+escape(x)+'</option>' for x in opts)+'</select></label>'
def form(q=None,result=''):
    q=q or {}; b=q.get('brand',CAT['brand'][0]); v=q.get('variant',VAR[b][0])
    return html('<section class="card"><div class="eyebrow">Price estimator</div><h2>Estimate your car’s resale price</h2><p>Choose the exact vehicle specification used by the trained model.</p><form method="post">'+select('brand','Brand',CAT['brand'],b)+select('variant','Variant',VAR[b],v)+select('city','City',CAT['city'],q.get('city'))+select('fuel','Fuel',CAT['fuel'],q.get('fuel'))+select('transmission','Transmission',CAT['transmission'],q.get('transmission'))+'<label>Model year<input required name="year" type="number" min="2008" max="2025" value="'+escape(str(q.get('year',2019)))+'"></label><label>Kilometres driven<input required name="km" type="number" min="0" max="1000000" value="'+escape(str(q.get('km',45000)))+'"></label><button>Predict price</button></form></section>'+result+'<script>const variants='+json.dumps(VAR).replace('</','<\\/')+';document.getElementById("brand").addEventListener("change",e=>{const v=document.getElementById("variant");v.replaceChildren(...variants[e.target.value].map(x=>new Option(x,x)));});</script>')
def insights():
    from collections import Counter
    counts=Counter(r['brand'] for r in ROWS)
    bars=''.join(f'<b>{escape(k)} — {v}</b><div class="bar"><span style="width:{v/max(counts.values())*100}%"></span></div>' for k,v in counts.most_common())
    avg={k:statistics.mean(r['price'] for r in ROWS if r['fuel']==k) for k in CAT['fuel']}
    return html(f'<div class="grid"><section class="card"><small>Cleaned listings</small><div class="number">{len(ROWS):,}</div></section><section class="card"><small>Median listing price</small><div class="number">&#8377;{statistics.median(r["price"] for r in ROWS)/100000:.2f}L</div></section></div><section class="card"><h2>Listings by brand</h2>{bars}</section><section class="card"><h2>Mean price by fuel</h2>'+''.join(f'<b>{escape(k)} — &#8377;{v/100000:.2f}L</b><div class="bar"><span style="width:{v/max(avg.values())*100}%"></span></div>' for k,v in avg.items())+'</section>')
def performance():
    sklearn=ROOT/'reports'/'sklearn_metrics.json'; path=sklearn if sklearn.exists() and (ROOT/'models'/'best_model.joblib').exists() else ROOT/'reports'/'metrics.json'
    m=json.loads(path.read_text(encoding='utf-8'))
    rows=''.join('<tr><td>'+escape(k.replace('Ridge Linear Regression','Linear Regression'))+'</td><td>&#8377;'+f'{v.get("MAE",v.get("CV_MAE",0)):,.0f}'+'</td><td>'+f'{v.get("RMSE",0):,.0f}'+'</td><td>'+f'{v.get("R2",0):.3f}'+'</td></tr>' for k,v in m['validation'].items() if k not in ('Dummy','baseline'))
    t=m['test']
    return html(f'<section class="card"><h2>Selected model: {escape({'linear':'Linear regression','baseline':'Median baseline','tree':'Decision tree','forest':'Random forest','boost':'Gradient boosting'}.get(m['selected'],m['selected']))}</h2><div class="grid"><div><small>Test MAE</small><div class="number">&#8377;{t["MAE"]:,.0f}</div></div><div><small>Test RMSE</small><div class="number">&#8377;{t["RMSE"]:,.0f}</div></div><div><small>Test R²</small><div class="number">{t["R2"]:.3f}</div></div></div></section><section class="card"><h2>Validation comparison</h2><div class="table-wrap"><table><tr><th>Model</th><th>MAE</th><th>RMSE</th><th>R²*</th></tr>{rows}</table></div><p><small>Selection uses validation MAE. Test data is held out. Cross-validation metrics are fold averages when the conventional model is available.</small></p></section>'+diagnostics_html())
class Handler(BaseHTTPRequestHandler):
    def send(self,body,status=200):
        self.send_response(status); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(body.encode())
    def do_GET(self):
        try:
            if self.path=='/': self.send(form())
            elif self.path=='/insights': self.send(insights())
            elif self.path=='/performance': self.send(performance())
            elif self.path=='/about': self.send(html('<section class="card"><h2>About this project</h2><p>Used car listing-price regression using Cars24 data. Brand, variant, model year, city, kilometres, fuel and transmission predict the final advertised price. EMI is excluded to prevent leakage.</p><p>Rhythmpreet Singh (1024170301) • Navdeep Jain (1024170082) • 3Q13</p><p>Historical listing prices are not verified transaction prices or current market quotes.</p></section>'))
            else: self.send(html('<h2>Not found</h2>'),404)
        except FileNotFoundError: self.send(html('<h2>Train the model first</h2>'),503)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=10000: raise ValueError('Invalid input')
            q={k:v[0] for k,v in parse_qs(self.rfile.read(n).decode()).items()}
            for k in CAT:
                if q[k] not in CAT[k]: raise ValueError('Invalid category')
            if q['variant'] not in VAR[q['brand']]: raise ValueError('Invalid variant')
            q['year']=int(q['year']); q['km']=int(q['km'])
            if not 2008<=q['year']<=2025 or not 0<=q['km']<=1000000: raise ValueError('Invalid year or kilometres')
            model=next(r['model'] for r in ROWS if r['brand']==q['brand'] and r['variant']==q['variant'])
            price=max(0,estimate({**q,'model':model}))
            self.send(form(q,f'<section class="card result" aria-live="polite"><small>Estimated listing price</small><div class="number">&#8377;{price:,.0f}</div><p>&#8377;{price/100000:.2f} lakh • Based on historical Cars24 listings.</p></section>'))
        except (ValueError,KeyError,FileNotFoundError) as e: self.send(html('<section class="card"><h2>Unable to predict</h2><p>'+escape(str(e))+'</p><a href="/">Try again</a></section>'),400)
if __name__=='__main__':
    print('AutoValue: http://127.0.0.1:8501',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8501),Handler).serve_forever()
