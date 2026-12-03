import sys, json, math, statistics, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from offline import *
def folds(rows,k=5):
    groups={}
    for r in rows: groups.setdefault(tuple(r[x] for x in FIELDS),[]).append(r)
    groups=list(groups.values()); random.Random(42).shuffle(groups)
    partitions=[[] for _ in range(k)]
    for g in groups: min(partitions,key=len).extend(g)
    return partitions
def fit_ridge(rows,epochs,lr,reg):
    mean=statistics.mean(r['price'] for r in rows); w={}; rng=random.Random(42)
    for epoch in range(epochs):
        order=list(rows); rng.shuffle(order)
        for r in order:
            x=linear_features(r); err=mean+sum(w.get(k,0)*v for k,v in x.items())-r['price']
            for k,v in x.items(): w[k]=w.get(k,0)-lr*(err*v+reg*w.get(k,0))
    return {'kind':'linear','mean':mean,'weights':w}
def run():
    train,_=split(clean()[0]); partitions=folds(train); candidates=[(40,.012,.004),(80,.012,.004),(120,.008,.002),(80,.006,.01)]
    results=[]
    for epochs,lr,reg in candidates:
        scores=[]
        for i,val in enumerate(partitions):
            tr=[r for j,part in enumerate(partitions) if j!=i for r in part]
            m=fit_ridge(tr,epochs,lr,reg)
            scores.append(metrics([r['price'] for r in val],[max(0,predict(m,r)) for r in val]))
        result={'epochs':epochs,'learning_rate':lr,'regularization':reg,'CV_MAE':statistics.mean(s['MAE'] for s in scores),'CV_RMSE':statistics.mean(s['RMSE'] for s in scores),'CV_R2':statistics.mean(s['R2'] for s in scores)}
        results.append(result); print(result,flush=True)
    write_json(ROOT/'reports'/'offline_cv.json',{'method':'Five-fold grouped cross-validation on original training pool only','candidates':results,'best':min(results,key=lambda r:r['CV_MAE']),'note':'Diagnostic experiment only; original held-out test result and deployed model remain unchanged.'})
if __name__=='__main__': run()
