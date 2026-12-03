from pathlib import Path
import json,html
p=Path('reports/project_report.html')
s=p.read_text(encoding='utf-8')
m=json.loads(Path('reports/offline_cv.json').read_text())
rows=''.join(f'<tr><td>{r["epochs"]}</td><td>{r["learning_rate"]}</td><td>{r["regularization"]}</td><td>{r["CV_MAE"]:,.0f}</td><td>{r["CV_RMSE"]:,.0f}</td><td>{r["CV_R2"]:.4f}</td></tr>' for r in m['candidates'])
extra='<h2>Training-only cross-validation sensitivity analysis</h2><p>Five grouped folds within the original training pool compare four linear-model configurations. The existing configuration had the lowest fold-averaged MAE. This diagnostic analysis did not change the deployed model or original test results.</p><table><tr><th>Epochs</th><th>Learning rate</th><th>Regularization</th><th>CV MAE (INR)</th><th>CV RMSE (INR)</th><th>CV R squared</th></tr>'+rows+'</table><h2>Application verification</h2><p>Nine automated tests passed, including all eleven brands, invalid input, encoding and holdout isolation. Live HTTP/browser testing remains unverified because direct socket connections are blocked in the execution environment.</p>'
s=s.replace('<h2>Limitations</h2>',extra+'<h2>Limitations</h2>')
s=s.replace(chr(7),' | ').replace('R\ufffd','R&sup2;').replace('>?','>&#8377;').replace(' ?',' &#8377;')
p.write_text(s,encoding='utf-8')
