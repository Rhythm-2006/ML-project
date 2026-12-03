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
     c=Image.open(A/(name+'.png'));h=min(260 if name=='BRAND' else 300,round(width*c.height/c.width));w=round(h*c.width/c.height);c=c.resize((w,h));im.paste(c,(x+(width-w)//2,y));y+=h+10
   else:
    caption=line.startswith(('Figure ','Table '));f=font(22 if caption else 25,i=caption);lh=30 if caption else 34
    for ln in wrap(line,f,width):d.text((x,y),ln,font=f,fill='#111');y+=lh
    y+=12
  d.text((620,1660),str(i+1),font=font(22),fill='#555',anchor='mt')
  if y>1625:raise RuntimeError(f'Page {i+1} overflow: {y}')
 im.save(rendered/f'page-{i+1:02d}.png');images.append(im)
pdf=OUT/'AutoValue_Project_Report.pdf';images[0].save(pdf,save_all=True,append_images=images[1:],resolution=150)
print('PDF generated:',pdf)
# Word package: native paragraphs, data tables and inline PNG figures.
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'; PR='http://schemas.openxmlformats.org/package/2006/relationships'; esc=html.escape
def para(t,style='Normal',align=None):
 return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>'+ (f'<w:jc w:val="{align}"/>' if align else '')+f'</w:pPr><w:r><w:t xml:space="preserve">{esc(t)}</w:t></w:r></w:p>'
rels=[]; body=[]; used=[]
def image_xml(name):
 file=A/(name+'.png'); im=Image.open(file); width=1092200 if name=='THAPAR' else 5500000;height=int(width*im.height/im.width); height=min(height,914400 if name=='THAPAR' else 1900000); width=int(height*im.width/im.height); i=len(used)+1;used.append(file);rid=f'rIdImg{i}'
 rels.append(f'<Relationship Id="{rid}" Type="{R}/image" Target="media/{file.name}"/>')
 return f'<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{width}" cy="{height}"/><wp:docPr id="{i}" name="{name}"/><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{i}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{width}" cy="{height}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
def table_xml(data):
 n=len(data[0]); widths=(( [7900,1200] if data[0]==['Section','Page'] else [2400,6700]) if n==2 else [2200,1300,1300,1300,1500,1500])
 rows=[]
 for i,rr in enumerate(data):
  cells=[]
  for j,val in enumerate(rr):
   cells.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[j]}" w:type="dxa"/>'+('<w:shd w:fill="E5EEF0"/>' if i==0 else '')+'</w:tcPr>'+para(val,'TableHead' if i==0 else 'TableText')+'</w:tc>')
  rows.append('<w:tr>'+('<w:trPr><w:tblHeader/></w:trPr>' if i==0 else '')+''.join(cells)+'</w:tr>')
 return '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>'+''.join(f'<w:{k} w:val="single" w:sz="4" w:color="D9D9D9"/>' for k in ['top','left','bottom','right','insideH','insideV'])+'</w:tblBorders></w:tblPr><w:tblGrid>'+''.join(f'<w:gridCol w:w="{x}"/>' for x in widths)+'</w:tblGrid>'+''.join(rows)+'</w:tbl>'
for i,lines in enumerate(pages):
 if i:body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
 if i==0:
  body.extend([para('','Normal')]*2)
  for n,line in enumerate(lines[1:]):
   body.append(para(line,'Title' if n in (0,1,2) else 'Cover','center'))
   if n==6:body.append(image_xml('THAPAR'))
   if n in (3,6,10,12):body.append(para('','Normal'))
  continue
 for line in lines:
  if line.startswith('# '):body.append(para(line[2:],'Heading1'))
  elif line.startswith('## '):body.append(para(line[3:],'Heading2'))
  elif line.startswith('@'):body.append(table_xml(tables[line[1:]]) if line[1:] in tables else image_xml(line[1:]))
  else:body.append(para(line,'Caption' if line.startswith(('Figure ','Table ')) else 'Normal'))
body.append('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1200" w:right="1200" w:bottom="1200" w:left="1200" w:header="600" w:footer="600"/><w:pgBorders w:offsetFrom="page"><w:top w:val="single" w:sz="8" w:space="22" w:color="000000"/><w:left w:val="single" w:sz="8" w:space="22" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:space="22" w:color="000000"/><w:right w:val="single" w:sz="8" w:space="22" w:color="000000"/></w:pgBorders></w:sectPr>')
document=f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{W}" xmlns:r="{R}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><w:body>'+''.join(body)+'</w:body></w:document>'
def style(id,size,bold=False,after=100,extra=''):
 return f'<w:style w:type="paragraph" w:styleId="{id}"><w:name w:val="{id}"/><w:pPr><w:spacing w:after="{after}" w:line="252" w:lineRule="auto"/>{extra}</w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="{size*2}"/>'+('<w:b/>' if bold else '')+'</w:rPr></w:style>'
styles=f'<w:styles xmlns:w="{W}">'+style('Normal',12)+style('Title',22,True,200)+style('Cover',14,False,200)+style('Heading1',16,True,160,'<w:keepNext/><w:outlineLvl w:val="0"/>')+style('Heading2',13,True,100,'<w:keepNext/><w:outlineLvl w:val="1"/>')+style('Caption',10,False,80)+style('TableText',10,False,25)+style('TableHead',10,True,25)+'</w:styles>'
types='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>'
footer=f'<w:ftr xmlns:w="{W}"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple></w:p></w:ftr>'
docx=OUT/'AutoValue_Project_Report.docx'
with zipfile.ZipFile(docx,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('[Content_Types].xml',types);z.writestr('_rels/.rels',f'<Relationships xmlns="{PR}"><Relationship Id="rId1" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>');z.writestr('word/document.xml',document);z.writestr('word/styles.xml',styles);z.writestr('word/footer1.xml',footer);z.writestr('word/_rels/document.xml.rels',f'<Relationships xmlns="{PR}"><Relationship Id="rIdStyles" Type="{R}/styles" Target="styles.xml"/><Relationship Id="rIdFooter" Type="{R}/footer" Target="footer1.xml"/>'+''.join(rels)+'</Relationships>')
 for file in used:z.write(file,'word/media/'+file.name)
with zipfile.ZipFile(docx) as z:
 assert z.testzip() is None
 for name in z.namelist():
  if name.endswith(('.xml','.rels')):ET.fromstring(z.read(name))
print('DOCX generated:',docx)
