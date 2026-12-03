from data import *
def run():
    import pandas as pd
    import numpy as np
    import joblib
    from sklearn.base import clone
    from sklearn.pipeline import Pipeline
    from sklearn.dummy import DummyRegressor
    from sklearn.linear_model import Ridge
    from sklearn.tree import DecisionTreeRegressor
    from sklearn.ensemble import RandomForestRegressor,GradientBoostingRegressor
    from sklearn.inspection import permutation_importance
    m=json.loads((ROOT/'reports/sklearn_metrics.json').read_text())
    best=joblib.load(ROOT/'models/best_model.joblib')
    train,test=split(clean()[0])
    def xy(rows):
        df=pd.DataFrame(rows); return df.drop(columns='price'),df['price']
    X,y=xy(train); Xt,yt=xy(test)
    candidates={'Dummy':DummyRegressor(strategy='median'),'Ridge Linear Regression':Ridge(),'Decision Tree':DecisionTreeRegressor(random_state=42),'Random Forest':RandomForestRegressor(n_estimators=150,random_state=42,n_jobs=2),'Gradient Boosting':GradientBoostingRegressor(random_state=42)}
    comparison={}
    for name,info in m['validation'].items():
        if name==m['selected']: pipe=best
        else:
            pipe=Pipeline([('preprocess',clone(best.named_steps['preprocess'])),('model',candidates[name])])
            pipe.set_params(**info['params']); pipe.fit(X,y)
        tr=pipe.predict(X).clip(min=0); te=pipe.predict(Xt).clip(min=0)
        comparison[name]={'train':metrics(y.tolist(),tr.tolist()),'cv':{k:info[k] for k in ['MAE','RMSE','R2']},'test':metrics(yt.tolist(),te.tolist())}
        print(name,comparison[name],flush=True)
    # Compute original input feature importance on training rows, not held-out data.
    perm=permutation_importance(best,X,y,scoring='neg_mean_absolute_error',n_repeats=5,random_state=42,n_jobs=1)
    importance=sorted([{'feature':k,'mae_increase':float(v),'std':float(s)} for k,v,s in zip(X.columns,perm.importances_mean,perm.importances_std)],key=lambda d:-d['mae_increase'])
    write_json(ROOT/'reports'/'final_diagnostics.json',{'models':comparison,'feature_importance':importance,'selected':m['selected'],'notes':'Fixed CV-selected configurations, no selection or tuning on test. All predictions clipped at zero for train/test; CV scores use original search scoring. Permutation importance uses training data.'})
    print('Diagnostics saved',flush=True)
if __name__=='__main__':run()
