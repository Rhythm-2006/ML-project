from data import *
from collections import Counter
# Dependency-free CART with numeric thresholds and categorical equality splits.
FIELDS=['brand','model','variant','city','fuel','transmission','year','km']
def encoded(r):
    return [r[k] for k in FIELDS]
def tree(X,y,rng,depth=10,leaf=6,features=8):
    avg=sum(y)/len(y)
    if depth==0 or len(y)<2*leaf or max(y)==min(y): return avg
    best=None; base=sum((v-avg)**2 for v in y)
    for j in rng.sample(range(len(FIELDS)),features):
        vals=[x[j] for x in X]
        if j>=6:
            unique=sorted(set(vals)); candidates=[unique[int((len(unique)-1)*q/12)] for q in range(1,12)]
        else: candidates=[v for v,n in Counter(vals).most_common(18) if n>=leaf]
        for t in candidates:
            left=[i for i,v in enumerate(vals) if (v<=t if j>=6 else v==t)]
            if len(left)<leaf or len(y)-len(left)<leaf: continue
            n=len(left); s=sum(y[i] for i in left); total=sum(y)
            gain=s*s/n+(total-s)**2/(len(y)-n)-total*total/len(y)
            if best is None or gain>best[0]: best=(gain,j,t,left)
    if not best or best[0]<=1e-8: return avg
    _,j,t,left=best; ls=set(left); right=[i for i in range(len(y)) if i not in ls]
    return [j,t,tree([X[i] for i in left],[y[i] for i in left],rng,depth-1,leaf,features),tree([X[i] for i in right],[y[i] for i in right],rng,depth-1,leaf,features)]
def predict_tree(t,x):
    while isinstance(t,list):
        j,v,l,r=t; t=l if (x[j]<=v if j>=6 else x[j]==v) else r
    return t
def predict(m,row):
    x=encoded(row); kind=m['kind']
    if kind=='baseline': return m['value']
    if kind=='tree': return predict_tree(m['tree'],x)
    if kind=='forest': return sum(predict_tree(t,x) for t in m['trees'])/len(m['trees'])
    if kind=='boost': return m['initial']+m['rate']*sum(predict_tree(t,x) for t in m['trees'])
    if kind=='linear':
        return m['mean']+sum(m['weights'].get(k,0)*v for k,v in linear_features(row).items())
    raise ValueError(kind)
def linear_features(r):
    return {'year':(r['year']-2017)/5,'km':r['km']/100000,**{k+'='+str(r[k]):1 for k in FIELDS[:-2]}}
def train_linear(rows,rng):
    mean=statistics.mean(r['price'] for r in rows); w={}
    for epoch in range(80):
        order=list(rows); rng.shuffle(order)
        for r in order:
            x=linear_features(r); err=(mean+sum(w.get(k,0)*v for k,v in x.items())-r['price'])
            for k,v in x.items(): w[k]=w.get(k,0)-.012*(err*v+.004*w.get(k,0))
    return {'kind':'linear','mean':mean,'weights':w}
def fit(rows,kind):
    rng=random.Random(42); X=[encoded(r) for r in rows]; y=[r['price'] for r in rows]
    if kind=='baseline': return {'kind':kind,'value':statistics.median(y)}
    if kind=='linear': return train_linear(rows,rng)
    if kind=='tree': return {'kind':kind,'tree':tree(X,y,rng,12,5)}
    if kind=='forest':
        trees=[]
        for _ in range(32):
            ix=rng.choices(range(len(y)),k=len(y))
            trees.append(tree([X[i] for i in ix],[y[i] for i in ix],rng,13,4,5))
        return {'kind':kind,'trees':trees}
    initial=statistics.mean(y); pred=[initial]*len(y); trees=[]
    for _ in range(50):
        t=tree(X,[a-b for a,b in zip(y,pred)],rng,4,8); trees.append(t)
        pred=[p+.12*predict_tree(t,x) for p,x in zip(pred,X)]
    return {'kind':'boost','initial':initial,'rate':.12,'trees':trees}
def run():
    rows,stats=clean(); train,test=split(rows); fit_rows,val=split(train)
    scores={}; fitted={}
    for kind in ['baseline','linear','tree','forest','boost']:
        m=fit(fit_rows,kind); fitted[kind]=m
        scores[kind]=metrics([r['price'] for r in val],[predict(m,r) for r in val]); print(kind,scores[kind],flush=True)
    best=min(scores,key=lambda k:scores[k]['MAE'])
    final=fit(train,best); p=[max(0,predict(final,r)) for r in test]
    result={'validation':scores,'selected':best,'test':metrics([r['price'] for r in test],p),'sizes':{'training':len(fit_rows),'validation':len(val),'test':len(test)},'quality':stats}
    write_json(ROOT/'models'/'offline_model.json',final); write_json(ROOT/'reports'/'metrics.json',result)
    write_json(ROOT/'reports'/'predictions.json',[{'actual':r['price'],'predicted':v} for r,v in zip(test,p)])
    print(result,flush=True)
if __name__=='__main__': run()
