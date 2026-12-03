from pathlib import Path
import zipfile
root=Path.cwd()
readme="""# AutoValue - Used Car Price Prediction

UML501 Machine Learning mini project. Predict historical Cars24 listing prices using a trained XGBoost regression pipeline.

## Results
- Dataset: 3,152 listings, 11 brands, 15 cities.
- Train/test: 2,521 / 631; grouped 5-fold cross-validation.
- XGBoost held-out R2: 0.9288; MAE INR 80,949; RMSE INR 143,633.
- Training R2: 0.9853; validation R2: 0.8810. R2 is not classification accuracy.
- 9 automated unittest methods and 17 direct request/data checks passed.

## Run locally
Install Python 3.12, extract the ZIP and open PowerShell in the project folder.
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-runtime.txt
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:8501. The saved model is used automatically; no training is required. Stop the server with Ctrl+C.

## Reproduce model and evaluate
```powershell
.\.venv\Scripts\python.exe src/data.py
.\.venv\Scripts\python.exe src/train.py
.\.venv\Scripts\python.exe src/diagnostics.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tests/guideline_checks.py
```

## Structure
- app.py: browser interface and HTTP handlers
- src/: cleaning, training, diagnostics and prediction helpers
- models/: saved pipeline and fallback model
- data/: cleaned data; Cars24_Used_Cars_Raw_Data.csv is the supplied raw dataset
- notebooks/: workflow notebook
- reports/: measured model outputs and final academic report
- tests/: automated checks

Estimates represent historical advertised listing prices, not verified transactions or guaranteed market offers. Dataset collection date and vehicle condition are unknown. No public deployment is configured. Only load the joblib model from a trusted source.
"""
(root/'README.md').write_text(readme,encoding='utf-8')
(root/'requirements-runtime.txt').write_text('numpy==2.5.5\npandas==3.1.2\nscikit-learn==1.9.1\nxgboost==3.4.1\njoblib==1.6.0\n',encoding='utf-8')
paths=[root/x for x in ['app.py','README.md','requirements.txt','requirements-runtime.txt','setup.ps1','.gitignore','Cars24_Used_Cars_Raw_Data.csv']]
for d in ['src','models','data','notebooks','tests']:
 paths.extend(p for p in (root/d).glob('*') if p.is_file())
for n in ['AutoValue_Project_Report.docx','AutoValue_Project_Report.pdf','data_quality.json','final_diagnostics.json','metrics.json','offline_cv.json','predictions.json','sklearn_metrics.json','sklearn_predictions.json','guideline_test_report.json']:
 p=root/'reports'/n
 if p.exists():paths.append(p)
for n in ['AutoValue - Used Car Price Prediction.pptx','AutoValue - Used Car Price Prediction.pdf']:
 p=root/n
 if p.exists():paths.append(p)
with zipfile.ZipFile(root/'AutoValue_Project.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in paths:z.write(p,p.relative_to(root))
with zipfile.ZipFile(root/'AutoValue_Project.zip') as z:
 assert z.testzip() is None
 print(len(z.namelist()),'files', (root/'AutoValue_Project.zip').stat().st_size,'bytes');print('\n'.join(z.namelist()))
