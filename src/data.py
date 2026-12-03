import csv, re, pathlib, random, math, statistics, json
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/'Cars24_Used_Cars_Raw_Data.csv'
def clean():
    rows=[]; seen=set(); rejected=0; duplicates=0
    with RAW.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            try:
                price=float(re.findall(r'([\d,.]+)\s*lakh',r['Price'],re.I)[-1].replace(',',''))*100000
                km=int(re.sub(r'[^0-9]','',r['Kilometer']))
                year=int(r['Model Year'])
                variant=' '.join(r['Variant'].upper().split())
                brand=r['Brand'].strip()
                model=variant.split()[0]
                for prefix in ('GRAND I10','ELITE I20','NEW I20','WAGON R','VITARA BREZZA','INNOVA CRYSTA','URBAN CRUISER','COROLLA ALTIS','SWIFT DZIRE','ALTO K10','3 SERIES','5 SERIES','S CROSS'):
                    if variant.startswith(prefix): model=prefix; break
                if not (price>0 and 1990<=year<=2026 and 0<=km<=1000000 and brand and variant): raise ValueError()
                item={'brand':brand,'model':model,'variant':variant,'year':year,'km':km,'city':r['City'].strip() or 'Unknown','fuel':r['Fuel_Type'].strip() or 'Unknown','transmission':r['Drive_Mode'].strip() or 'Unknown','price':round(price,2)}
                key=tuple(item.values())
                if key in seen: duplicates+=1; continue
                seen.add(key); rows.append(item)
            except (ValueError,IndexError,KeyError): rejected+=1
    return rows,{'raw_rows':len(rows)+duplicates+rejected,'clean_rows':len(rows),'duplicates':duplicates,'rejected':rejected}
def split(rows):
    # Keep identical vehicle feature signatures together, even when listing prices differ.
    groups={}
    for r in rows:
        key=tuple(r[k] for k in r if k!='price')
        groups.setdefault(key,[]).append(r)
    g=list(groups.values()); random.Random(42).shuffle(g)
    cut=int(.8*len(g))
    return [r for x in g[:cut] for r in x],[r for x in g[cut:] for r in x]
def metrics(actual,pred):
    errors=[a-p for a,p in zip(actual,pred)]
    return {'MAE':sum(map(abs,errors))/len(errors),'RMSE':math.sqrt(sum(e*e for e in errors)/len(errors)),'R2':1-sum(e*e for e in errors)/sum((a-statistics.mean(actual))**2 for a in actual)}
def write_json(path,data):
    pathlib.Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':
    rows,stats=clean(); print(stats)
    out=ROOT/'data'; out.mkdir(exist_ok=True)
    with (out/'cleaned.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    write_json(ROOT/'reports'/'data_quality.json',stats)
