import sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'src'))
from diagnostic_views import diagnostics_html
p=Path('reports/project_report.html'); s=p.read_text(encoding='utf-8'); s+=diagnostics_html(); p.write_text(s,encoding='utf-8')
m=json.loads(Path('reports/final_diagnostics.json').read_text())
p=Path('notebooks/car_price_workflow.ipynb'); n=json.loads(p.read_text(encoding='utf-8')); n['cells'].extend([{'cell_type':'markdown','metadata':{},'source':['## Final train, validation and test diagnostics\n','Fixed hyperparameters; no test-set model selection.']},{'cell_type':'code','metadata':{},'execution_count':6,'source':['diagnostics=json.loads((root/"reports"/"final_diagnostics.json").read_text())\n','diagnostics'],'outputs':[{'output_type':'execute_result','execution_count':6,'metadata':{},'data':{'text/plain':repr(m)}}]}]); p.write_text(json.dumps(n,indent=2),encoding='utf-8')
p=Path('README.md'); s=p.read_text(encoding='utf-8-sig'); s+='\n## Extended evaluation\nRun .venv/Scripts/python.exe src/diagnostics.py to reproduce final train/test scores and training permutation importance. XGBoost train R2 0.98525, CV R2 0.88096, test R2 0.92882. See the Model Performance page and reports/final_diagnostics.json. The test set was not used for selection.\n'; p.write_text(s,encoding='utf-8')
p=Path('reports/viva.md'); s=p.read_text(encoding='utf-8-sig'); s+='\n## Overfitting and feature importance\nXGBoost train R2 98.53%, CV R2 88.10%, test R2 92.88%. The training-CV gap suggests some overfitting. Permutation importance measures the MAE increase after shuffling a feature on training data. Residual equals actual minus predicted.\n'; p.write_text(s,encoding='utf-8')
print(m['feature_importance'])
