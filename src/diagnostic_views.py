import json, html, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def scatter_svg(points,xlabel,ylabel,diagonal=False):
    xs,ys=zip(*points); xmin,xmax=min(xs),max(xs); ymin,ymax=min(ys),max(ys)
    if diagonal: xmin=ymin=min(xmin,ymin,0); xmax=ymax=max(xmax,ymax)
    X=lambda x:75+530*(x-xmin)/max(xmax-xmin,1)
    Y=lambda y:250-205*(y-ymin)/max(ymax-ymin,1)
    marks=''.join(f'<circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="2.5" fill="#087e70" opacity=".35"/>' for x,y in points)
    guide=f'<path d="M{X(xmin)} {Y(ymin)}L{X(xmax)} {Y(ymax)}" stroke="#64748b" stroke-dasharray="5 4"/>' if diagonal else (f'<path d="M75 {Y(0)}H605" stroke="#64748b" stroke-dasharray="5 4"/>' if ymin<=0<=ymax else '')
    return f'<svg role="img" aria-label="{xlabel} versus {ylabel}" viewBox="0 0 680 295" style="width:100%;max-height:390px"><path d="M75 45V250H605" fill="none" stroke="#64748b"/>{guide}{marks}<g font-size="12" fill="#475569"><text x="75" y="267">{xmin:.1f}</text><text x="605" y="267" text-anchor="end">{xmax:.1f}</text><text x="68" y="45" text-anchor="end">{ymax:.1f}</text><text x="68" y="250" text-anchor="end">{ymin:.1f}</text><text x="340" y="290" text-anchor="middle">{xlabel}</text><text x="75" y="25">{ylabel}</text></g></svg>'
def diagnostics_html():
    file=ROOT/'reports/final_diagnostics.json'
    if not file.exists():return ''
    d=json.loads(file.read_text()); p=json.loads((ROOT/'reports/sklearn_predictions.json').read_text())
    rows=''
    for k,v in d['models'].items():
        if k=='Dummy':continue
        name=k.replace('Ridge Linear Regression','Linear Regression')
        rows+=f'<tr><td>{html.escape(name)}</td><td>{v["train"]["R2"]*100:.2f}%</td><td>{v["cv"]["R2"]*100:.2f}%</td><td>{v["test"]["R2"]*100:.2f}%</td><td>{(v["train"]["R2"]-v["cv"]["R2"])*100:.2f} pp</td><td>&#8377;{v["test"]["MAE"]:,.0f}</td><td>&#8377;{v["test"]["RMSE"]:,.0f}</td></tr>'
    imp=d['feature_importance']; maxv=max(v['mae_increase'] for v in imp)
    bars=''.join(f'<b>{html.escape(v["feature"].replace("_"," ").title())}</b> <span>&#8377;{v["mae_increase"]:,.0f}</span><div class="bar" style="background:#e6edf2;height:14px;margin:6px 0 14px"><span style="display:block;background:#087e70;height:100%;width:{max(0,v["mae_increase"])/maxv*100:.2f}%"></span></div>' for v in imp)
    return '<section class="card"><h2>Training, validation and testing</h2><div class="table-wrap"><table><tr><th>Model</th><th>Train R&sup2;</th><th>CV R&sup2;</th><th>Test R&sup2;</th><th>Train-CV gap</th><th>Test MAE</th><th>Test RMSE</th></tr>'+rows+'</table></div><p><small>R&sup2; is explained variance, not classification accuracy. Train-CV gap is a diagnostic of possible overfitting. XGBoost was selected before test comparisons.</small></p></section><section class="card"><h2>Feature importance</h2><p>Permutation importance: average increase in training MAE (INR) after shuffling each input. Correlated features can share importance; this does not establish causation.</p>'+bars+'</section><section class="card"><h2>Actual vs predicted price (XGBoost)</h2>'+scatter_svg([(r['actual']/1e5,r['predicted']/1e5) for r in p],'Actual (lakh INR)','Predicted (lakh INR)',True)+'<p><small>Dashed line represents perfect prediction.</small></p></section><section class="card"><h2>Residual analysis (XGBoost)</h2>'+scatter_svg([(r['predicted']/1e5,(r['actual']-r['predicted'])/1e5) for r in p],'Predicted (lakh INR)','Actual minus predicted (lakh INR)')+'<p><small>Positive residuals indicate underprediction; negative residuals indicate overprediction.</small></p></section>'
