import sys,json,statistics,math,html
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent/'src'))
from data import *
rows,quality=clean()
m=json.loads((ROOT/'reports'/'metrics.json').read_text())
pred=json.loads((ROOT/'reports'/'predictions.json').read_text())
def chart(title,points,xlabel,ylabel):
    xs,ys=zip(*points); xmin,xmax=min(xs),max(xs); ymin,ymax=min(ys),max(ys)
    marks=''.join(f'<circle cx="{65+(x-xmin)/max(xmax-xmin,1)*550:.1f}" cy="{245-(y-ymin)/max(ymax-ymin,1)*205:.1f}" r="2.4" fill="#087e70" opacity=".4"/>' for x,y in points)
    return f'<h2>{title}</h2><svg viewBox="0 0 680 290" xmlns="http://www.w3.org/2000/svg"><path d="M65 35V245H615" fill="none" stroke="#34495e"/>{marks}<text x="65" y="264">{xmin:.1f}</text><text x="615" y="264" text-anchor="end">{xmax:.1f}</text><text x="340" y="286" text-anchor="middle">{xlabel}</text><text x="60" y="40" text-anchor="end">{ymax:.1f}</text><text x="60" y="245" text-anchor="end">{ymin:.1f}</text><text x="65" y="20">{ylabel}</text></svg>'
def bars(title,vals):
    maxv=max(v for k,v in vals)
    return f'<h2>{title}</h2>'+''.join(f'<div>{html.escape(str(k))} — {v:,.1f}<div style="height:14px;background:#e8eef2;border-radius:5px"><div style="width:{v/maxv*100:.1f}%;height:100%;background:#087e70;border-radius:5px"></div></div></div>' for k,v in vals)
t=m['test']
table=''.join(f'<tr><td>{k}</td><td>{v["MAE"]:,.0f}</td><td>{v["RMSE"]:,.0f}</td><td>{v["R2"]:.3f}</td></tr>' for k,v in m['validation'].items())
body=f'<h1>Used Car Price Prediction</h1><p>Rhythmpreet Singh • Navdeep Jain, 3Q13</p><h2>Abstract</h2><p>Predicting final advertised Cars24 listing prices from 3,152 vehicles. Five regression methods were implemented and compared using validation MAE. The held-out test set was not used to choose the model.</p><h2>Methodology</h2><p>Parse discounted prices, convert kilometre strings, preserve unknown fuel values, derive model label from variant, exclude EMI to prevent leakage, group identical vehicle signatures, and split into train/validation/test (2016, 505, 631). The final model is fitted to 2521 training and validation examples.</p><h2>Results</h2><table><tr><th>Model</th><th>Validation MAE (INR)</th><th>RMSE</th><th>R²</th></tr>{table}</table><p>Selected model: {m["selected"]}; held-out MAE ₹{t["MAE"]:,.0f}, RMSE ₹{t["RMSE"]:,.0f}, R² {t["R2"]:.4f}.</p>'
body+=bars('Listings by brand',Counter(r['brand'] for r in rows).most_common())
body+=bars('Price distribution (lakh INR)',sorted(Counter(f'{int(r["price"]//200000)*2:02d}–{int(r["price"]//200000)*2+2:02d}' for r in rows).items()))
body+=chart('Model year versus price',[(r['year'],r['price']/1e5) for r in rows],'Model year','Price (lakh)')
body+=chart('Kilometres versus price',[(r['km']/1000,r['price']/1e5) for r in rows],'Thousands of km','Price (lakh)')
body+=chart('Held-out actual vs predicted',[(r['actual']/1e5,r['predicted']/1e5) for r in pred],'Actual (lakh)','Predicted (lakh)')
body+='<h2>Limitations</h2><p>Historical asking prices are not sale prices. The scrape date and condition are unknown; the dataset differs from the original CarDekho proposal. The offline models are educational implementations. The optional scikit-learn/XGBoost path is supplied but untested due to unavailable packages. The test error is not a prediction interval.</p><h2>Conclusion</h2><p>The model explains a substantial portion of held-out price variation and outperforms a median baseline on validation MAE. Further tuning and time-separated evaluation would strengthen generalisation claims.</p>'
(ROOT/'reports'/'project_report.html').write_text('<!doctype html><meta charset="utf-8"><title>AutoValue report</title><style>body{max-width:850px;margin:40px auto;padding:20px;font:16px system-ui;color:#142638}svg{width:100%;max-height:400px}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:8px;border-bottom:1px solid #ddd}h2{margin-top:36px}</style>'+body,encoding='utf-8')
cells=[]
def md(s): cells.append({'cell_type':'markdown','metadata':{},'source':s.splitlines(True)})
def code(s): cells.append({'cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':s.splitlines(True)})
md('# AutoValue: reproducible ML workflow\nCars24 listing price regression.')
code("import sys, pathlib\nroot=pathlib.Path.cwd()\nif not (root/'src').exists(): root=root.parent\nsys.path.insert(0,str(root/'src'))\nfrom offline import *\nrows,quality=clean()\nquality")
md('## Exploratory analysis\nInspect missing categories, distributions and price relationships.')
code("from collections import Counter\nprint(Counter(r['brand'] for r in rows))\nprint(Counter(r['fuel'] for r in rows))\nprint('Median INR:',statistics.median(r['price'] for r in rows))")
md('## Model selection\nFit five models on training set; compare using validation MAE; refit the winner and evaluate test set.')
code("from offline import run\nrun()")
code("import json\nresults=json.loads((root/'reports'/'metrics.json').read_text())\nresults")
md('## Interpretation\nEMA is excluded because it is derived from price. The target is advertised price, not a verified sale price. See the HTML report for graphs.')
write_json(ROOT/'notebooks'/'car_price_workflow.ipynb',{'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':4})
