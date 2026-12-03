from pathlib import Path
import json, textwrap, zipfile, html, math, re
from PIL import Image, ImageDraw, ImageFont
from xml.etree import ElementTree as ET
ROOT=Path.cwd(); OUT=ROOT/'reports'; A=OUT/'report_assets'; A.mkdir(exist_ok=True)
m=json.loads((OUT/'final_diagnostics.json').read_text()); scores=json.loads((OUT/'sklearn_metrics.json').read_text()); p=json.loads((OUT/'sklearn_predictions.json').read_text())
keys=[k for k in m['models'] if k!='Dummy']; names=['Linear','Decision tree','Random forest','Gradient boost','XGBoost']
F=Path('C:/Windows/Fonts')
def font(n,b=False,i=False):return ImageFont.truetype(str(F/('timesbd.ttf' if b else 'timesi.ttf' if i else 'times.ttf')),n)
def chart(name,labels,values,unit,colors=None):
 im=Image.new('RGB',(1000,340),'white'); d=ImageDraw.Draw(im); x0=220;y=20; maxv=max(values); row=290/len(labels)
 for i,(k,v) in enumerate(zip(labels,values)):
  yy=int(y+i*row); d.text((5,yy),k,font=font(22),fill='#23374a'); end=x0+int(670*v/maxv);d.rectangle((x0,yy+3,end,yy+int(row)-5),fill='#147d79');d.text((min(end+6,920),yy),str(round(v,2)),font=font(19),fill='#23374a')
 d.text((220,314),unit,font=font(19),fill='#23374a');im.save(A/(name+'.png'))
im=Image.new('RGB',(1000,270),'white');d=ImageDraw.Draw(im)
for y,labels in [(20,['Raw CSV','Clean + group','Five-fold CV','Saved pipeline']),(155,['Vehicle inputs','Validate fields','Model inference','Price estimate'])]:
 for i,label in enumerate(labels):
  x=10+i*250;d.rounded_rectangle((x,y,x+222,y+77),radius=12,fill='#e5eef0',outline='#477b80',width=2);d.text((x+111,y+38),label,font=font(20,True),fill='#23374a',anchor='mm')
  if i<3:d.line((x+222,y+38,x+250,y+38),fill='#477b80',width=3)
d.line((875,97,875,125,621,125,621,155),fill='#477b80',width=3);im.save(A/'ARCH.png')
chart('BRAND',['Maruti','Tata','Hyundai','Honda','Mahindra','Renault','Ford','KIA','Toyota','Volkswagen','BMW'],[340,338,331,327,306,300,293,280,274,257,106],'Number of listings')
chart('IMPORTANCE',[v['feature'].title() for v in m['feature_importance']],[v['mae_increase']/1e5 for v in m['feature_importance']],'Increase in MAE (lakh INR)')
im=Image.new('RGB',(1000,360),'white');d=ImageDraw.Draw(im);pal=['#3267a8','#b7791f','#147d79'];d.line((60,20,60,295,980,295),fill='#555',width=2)
for i,k in enumerate(keys):
 x=100+i*180
 for j,part in enumerate(['train','cv','test']):
  v=m['models'][k][part]['R2']*100;d.rectangle((x+j*40,295-int(2.6*v),x+j*40+34,295),fill=pal[j])
 d.text((x+50,305),names[i],font=font(19),fill='#23374a',anchor='mt')
for j,part in enumerate(['Train','CV','Test']):d.rectangle((250+j*175,335,270+j*175,351),fill=pal[j]);d.text((277+j*175,331),part,font=font(20),fill='#23374a')
for v in (0,50,100):d.text((50,295-int(2.6*v)),str(v),font=font(18),fill='#333',anchor='rm')
im.save(A/'COMPARE.png')
im=Image.new('RGB',(1000,345),'white');d=ImageDraw.Draw(im); actual=[r['actual']/1e5 for r in p];pred=[r['predicted']/1e5 for r in p];res=[a-b for a,b in zip(actual,pred)];limit=max(actual+pred)
for off,xx,yy,lo,hi,xmax,label in [(0,actual,pred,0,limit,limit,'Actual vs predicted'),(500,pred,res,min(res),max(res),max(pred),'Residual vs predicted')]:
 x0=off+45;y0=35;w=420;h=260;d.line((x0,y0,x0,y0+h,x0+w,y0+h),fill='#555',width=2)
 def X(v):return x0+w*v/xmax
 def Y(v):return y0+h-h*(v-lo)/(hi-lo)
 if off==0:d.line((X(0),Y(0),X(limit),Y(limit)),fill='#aaa',width=2)
 else:d.line((x0,Y(0),x0+w,Y(0)),fill='#aaa',width=2)
 for a,b in zip(xx,yy):x,y=X(a),Y(b);d.ellipse((x-2,y-2,x+2,y+2),fill='#147d79')
 d.text((off+250,7),label,font=font(20,True),fill='#23374a',anchor='mt');d.text((off+250,310),'Price (lakh INR)',font=font(18),fill='#23374a',anchor='mt')
im.save(A/'RESIDUAL.png')
tables={
'SOFTWARE':[['Component','Role'],['Python 3.12','Runtime and local web server'],['Pandas / NumPy','Data and numerical operations'],['Scikit-learn / XGBoost','ML preprocessing, training and regression'],['Joblib / Matplotlib','Model persistence and visualizations'],['HTML, CSS, JavaScript','Browser interface'],['Windows / web browser','Development and demonstration']],
'FIELDS':[['Raw field','Role'],['Brand','Manufacturer category'],['Variant','Trim text; source of derived model'],['Model Year','Numerical predictor'],['City','Location category'],['Kilometer','Convert to numeric km'],['Price','Final advertised price in INR (target)'],['EMI','Excluded: target leakage'],['Fuel_Type','Categorical predictor'],['Drive_Mode','Transmission category']],
'PARAMS':[['Model','Selected parameters'],['Linear Regression (Ridge)','alpha = 0.1'],['Decision Tree','max_depth = None; min_samples_leaf = 2'],['Random Forest','150 trees; max_depth = None; min_samples_leaf = 1'],['Gradient Boosting','200 estimators; max_depth = 5'],['XGBoost','300 estimators; max_depth = 6; learning_rate = 0.1']],
'RESULTS':[['Model','Train R2','CV R2','Test R2','Test MAE','Test RMSE']]+[[n]+[f'{m["models"][k][part]["R2"]*100:.2f}%' for part in ['train','cv','test']]+[f'{m["models"][k]["test"][metric]:,.0f}' for metric in ['MAE','RMSE']] for n,k in zip(names,keys)]}
pages=[s.strip().splitlines() for s in (ROOT/'report_content.txt').read_text(encoding='utf-8-sig').split('===PAGE===')]
# Merge the architecture and software/workflow pages to fit the requested 16-page cap.
pages[7]=pages[7][:5]+['## 3.5 Software requirements','@SOFTWARE','## 3.6 Workflow','Clean and group records; partition train/test; fit preprocessing within five-fold CV; select by MAE; refit; serialize; validate inputs and display the estimate. Python, scikit-learn and XGBoost provide model development; the local HTTP application uses HTML, CSS and JavaScript.']
del pages[8]
# Adapt the supplied academic report format without changing the ML chapter structure.
pages[0]=['# COVER','UML501: Machine Learning','Mini Project Report','USED CAR PRICE PREDICTION USING MACHINE LEARNING','AutoValue','Under the Guidance of','Akshun Sharma','Thapar Institute of Engineering and Technology','Submitted By:','1024170301   Rhythmpreet Singh','1024170082   Navdeep Jain','Subgroup: 3Q13','Computer Science Engineering Department','Thapar Institute of Engineering and Technology, Patiala','In Partial Fulfilment of the Requirements for the Degree of','Bachelor of Engineering in Computer Engineering','December 2026']
# Consolidate dataset pages into two, preserving the figures and evaluation methodology.
data=pages[8]; clean=pages[9]; method=pages[10]
pages[8]=data+['## 4.2 Data cleaning','Final listed prices were converted from lakhs to INR and kilometre strings were parsed numerically. Variant descriptions yielded a derived model. Missing fuel was labelled Unknown. All 3,152 rows were retained; no exact duplicates or rejected rows were found. EMI was excluded to prevent target leakage.']
pages[9]=method[:]+['## 4.6 Exploratory analysis','Listing distribution by brand is shown below. Other analyses examine price against model year, kilometres and fuel.','@BRAND','Figure 4.1. Listing counts by brand in the supplied dataset.']
del pages[10]
pages.insert(2,['# Table of Contents','@TOC'])
tables['TOC']=[['Section','Page'],['Abstract','2'],['1. Introduction','4'],['2. Literature review','6'],['3. System analysis and design','8'],['4. Dataset description and methodology','10'],['5. Implementation and result','12'],['Conclusion and future scope','15'],['References','16']]
assert len(pages)==16
# Render exact 16 pages with fixed pagination.
Image.open(A/'thapar_logo.jpeg').convert('RGB').save(A/'THAPAR.png')
WPIX,HPIX=1240,1754; images=[]; rendered=OUT/'report_pages';rendered.mkdir(exist_ok=True)
def wrap(text,f,width):
 words=text.split(); out=[]; line=''
 for word in words:
  candidate=(line+' '+word).strip()
  if f.getlength(candidate)>width and line:out.append(line);line=word
  else:line=candidate
 if line:out.append(line)
 return out
for i,lines in enumerate(pages):
 im=Image.new('RGB',(WPIX,HPIX),'white');d=ImageDraw.Draw(im);d.rectangle((46,46,WPIX-47,HPIX-47),outline='black',width=2);x=150;y=140; width=940
 if i==0:
  y=155
  for n,line in enumerate(lines[1:]):
   f=font(43 if n==2 else 33 if n in (0,1) else 27,n in (0,1,2,5,11))
   for ln in wrap(line,f,960):d.text((620,y),ln,font=f,fill='#111',anchor='mt');y+=f.size+16
   if n==6:
    logo=Image.open(A/'THAPAR.png'); w=205; h=round(w*logo.height/logo.width); logo=logo.resize((w,h)); im.paste(logo,((WPIX-w)//2,y+10));y+=h+24
   if n in (3,6,10,12):y+=38
 else:
  for line in lines:
   if line.startswith('# '):f=font(34,True);d.text((x,y),line[2:],font=f,fill='#111');y+=52
   elif line.startswith('## '):f=font(28,True);d.text((x,y),line[3:],font=f,fill='#111');y+=40
   elif line.startswith('@'):
    name=line[1:]
    if name in tables:
     data=tables[name];n=len(data[0]); widths=([820,120] if name=='TOC' else [260,680]) if n==2 else [230,135,135,135,153,152]
     f=font(21 if n==2 else 18);rh=40
     for r,row in enumerate(data):
      xx=x
      for k,v in enumerate(row):
       d.rectangle((xx,y,xx+widths[k],y+rh),outline='#b5b5b5',fill='#e5eef0' if r==0 else 'white'); ff=font(f.size,r==0);d.text((xx+6,y+7),v,font=ff,fill='#111');xx+=widths[k]
      y+=rh
     y+=10
    else:
     c=Image.open(A/(name+'.png'));h=min(190 if name=='BRAND' else 270,round(width*c.height/c.width));w=round(h*c.width/c.height);c=c.resize((w,h));im.paste(c,(x+(width-w)//2,y));y+=h+10
   else:
    caption=line.startswith(('Figure ','Table '));f=font(25,i=caption);lh=38
    wrapped=wrap(line,f,width)
    for j,ln in enumerate(wrapped):
     if caption:d.text((x+width/2,y),ln,font=f,fill='#111',anchor='mt')
     elif j<len(wrapped)-1 and len(ln.split())>1:
      words=ln.split();space=(width-sum(f.getlength(w) for w in words))/(len(words)-1);xx=x
      for w in words:d.text((xx,y),w,font=f,fill='#111');xx+=f.getlength(w)+space
     else:d.text((x,y),ln,font=f,fill='#111')
     y+=lh
    y+=8
  d.text((620,1660),str(i+1),font=font(22),fill='#555',anchor='mt')
  if y>1625:raise RuntimeError(f'Page {i+1} overflow: {y}')
 im.save(rendered/f'page-{i+1:02d}.png');images.append(im)
pdf=OUT/'AutoValue_Project_Report.pdf';images[0].save(pdf,save_all=True,append_images=images[1:],resolution=150)
print('PDF generated:',pdf)
