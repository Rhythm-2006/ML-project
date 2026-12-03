from pathlib import Path
p=Path('build_academic_report.py'); s=p.read_text(encoding='utf-8-sig')
start=s.index('import matplotlib'); tail=s.index('# Word package')
tables=s[s.index('tables={'):s.index('# PDF fixed pagination')]
head="""from PIL import Image, ImageDraw, ImageFont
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
"""
body="""# Render exact 16 pages with fixed pagination.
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
 im=Image.new('RGB',(WPIX,HPIX),'white');d=ImageDraw.Draw(im);x=150;y=140; width=940
 if i==0:
  y=300
  for n,line in enumerate(lines[1:]):
   f=font(48 if n==0 else 36 if n==1 else 30,n<2)
   for ln in wrap(line,f,900):d.text((620,y),ln,font=f,fill='#111',anchor='mt');y+=f.size+22
   if n==2:y+=120
 else:
  for line in lines:
   if line.startswith('# '):f=font(34,True);d.text((x,y),line[2:],font=f,fill='#111');y+=52
   elif line.startswith('## '):f=font(28,True);d.text((x,y),line[3:],font=f,fill='#111');y+=40
   elif line.startswith('@'):
    name=line[1:]
    if name in tables:
     data=tables[name];n=len(data[0]); widths=[260,680] if n==2 else [230,135,135,135,153,152]
     f=font(21 if n==2 else 18);rh=40
     for r,row in enumerate(data):
      xx=x
      for k,v in enumerate(row):
       d.rectangle((xx,y,xx+widths[k],y+rh),outline='#b5b5b5',fill='#e5eef0' if r==0 else 'white'); ff=font(f.size,r==0);d.text((xx+6,y+7),v,font=ff,fill='#111');xx+=widths[k]
      y+=rh
     y+=10
    else:
     c=Image.open(A/(name+'.png'));h=min(300,round(width*c.height/c.width));w=round(h*c.width/c.height);c=c.resize((w,h));im.paste(c,(x+(width-w)//2,y));y+=h+10
   else:
    caption=line.startswith(('Figure ','Table '));f=font(22 if caption else 25,i=caption);lh=30 if caption else 34
    for ln in wrap(line,f,width):d.text((x,y),ln,font=f,fill='#111');y+=lh
    y+=12
  d.text((620,1660),str(i+1),font=font(22),fill='#555',anchor='mt')
  if y>1625:raise RuntimeError(f'Page {i+1} overflow: {y}')
 im.save(rendered/f'page-{i+1:02d}.png');images.append(im)
pdf=OUT/'AutoValue_Project_Report.pdf';images[0].save(pdf,save_all=True,append_images=images[1:],resolution=150)
print('PDF generated:',pdf)
"""
tailtext=s[tail:].replace("im=mpimg.imread(file); width=5500000;height=int(width*im.shape[0]/im.shape[1]); height=min(height,1900000); width=int(height*im.shape[1]/im.shape[0])","im=Image.open(file); width=5500000;height=int(width*im.height/im.width); height=min(height,1900000); width=int(height*im.width/im.height)")
p.write_text(s[:start]+head+tables+body+tailtext,encoding='utf-8')
