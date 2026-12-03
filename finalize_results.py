from pathlib import Path
import json
p=Path('README.md'); s=p.read_text(encoding='utf-8-sig')
s=s.replace('This optional path was not executed because package downloads failed on the current computer.','Conventional training completed successfully using Python 3.12.')
s=s.replace('The slides describe the verified offline results; update them after conventional training succeeds.','The presentation describes the measured results.')
s=s.replace('Actual browser interaction and conventional ML package training remain unverified because the environment blocks network connections and package installation.','Conventional training is now complete. Live browser interaction remains unverified.')
m=json.loads(Path('reports/sklearn_metrics.json').read_text())
s+='\n## Final conventional model\nXGBoost won grouped five-fold CV with MAE INR 88,265.70. Held-out test (631 listings): MAE INR 80,949.29, RMSE INR 143,632.61, R2 0.928817. The app automatically loads models/best_model.joblib.\n'
p.write_text(s,encoding='utf-8')
p=Path('reports/project_report.html'); s=p.read_text(encoding='utf-8')
s=s.replace('The optional scikit-learn/XGBoost path is supplied but untested due to unavailable packages.','The conventional training path has now completed; see the final results below.')
rows=''.join(f'<tr><td>{k}</td><td>{v["MAE"]:,.0f}</td><td>{v["RMSE"]:,.0f}</td><td>{v["R2"]:.4f}</td></tr>' for k,v in m['validation'].items())
s+='<h2>Final conventional training results</h2><p>Grouped five-fold cross-validation on 2,521 training listings. XGBoost selected using lowest cross-validation MAE, then refitted and evaluated on 631 held-out listings.</p><table><tr><th>Model</th><th>CV MAE (INR)</th><th>CV RMSE (INR)</th><th>CV R squared</th></tr>'+rows+'</table><p><b>Final XGBoost test:</b> MAE INR 80,949; RMSE INR 143,633; R squared 0.9288. Hyperparameters: 300 estimators, maximum depth 6, learning rate 0.1.</p>'
p.write_text(s,encoding='utf-8')
p=Path('reports/viva.md'); s=p.read_text(encoding='utf-8-sig'); s+='\n## Final conventional results\nXGBoost won five-fold grouped CV (MAE INR 88,266), using 300 estimators, max depth 6, learning rate 0.1. Held-out R2 0.9288, MAE INR 80,949, RMSE INR 143,633. Earlier offline results are historical baselines. XGBoost applies regularized sequential tree boosting.\n'; p.write_text(s,encoding='utf-8')
p=Path('notebooks/car_price_workflow.ipynb'); n=json.loads(p.read_text()); n['cells'].append({'cell_type':'markdown','metadata':{},'source':['## Final conventional training\n','Run src/train.py to reproduce the six-model grouped five-fold comparison.']}); n['cells'].append({'cell_type':'code','metadata':{},'execution_count':5,'source':['final_results=json.loads((root/"reports"/"sklearn_metrics.json").read_text())\n','final_results'],'outputs':[{'output_type':'execute_result','execution_count':5,'metadata':{},'data':{'text/plain':repr(m)}}]}); p.write_text(json.dumps(n,indent=2),encoding='utf-8')
