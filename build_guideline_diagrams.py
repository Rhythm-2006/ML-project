from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from xml.etree.ElementTree import Element,SubElement,ElementTree
import math,textwrap
A=Path('reports/guideline_diagrams');A.mkdir(exist_ok=True)
F=Path('C:/Windows/Fonts')
def font(s,b=False):return ImageFont.truetype(str(F/('timesbd.ttf' if b else 'times.ttf')),s)
W,H=1100,370
mx=Element('mxfile',host='app.diagrams.net')
def new(name):
 dia=SubElement(mx,'diagram',name=name); model=SubElement(dia,'mxGraphModel',page='1',pageWidth=str(W),pageHeight=str(H),grid='1',gridSize='10');root=SubElement(model,'root');SubElement(root,'mxCell',id='0');SubElement(root,'mxCell',id='1',parent='0');return root
def graph(key,title,nodes,edges):
 root=new(title);im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);boxes={}
 for i,(label,x,y,w,h,kind) in enumerate(nodes):
  ident=str(i+2);boxes[i]=(x,y,w,h,ident);style={'process':'rounded=1;fillColor=#e5eef0;strokeColor=#477b80;whiteSpace=wrap;html=0;','store':'shape=cylinder;fillColor=#fff4d8;strokeColor=#957632;whiteSpace=wrap;html=0;','actor':'rounded=0;fillColor=#ffffff;strokeColor=#333333;whiteSpace=wrap;html=0;','class':'rounded=0;fillColor=#e5eef0;strokeColor=#477b80;whiteSpace=wrap;html=0;','state':'rounded=1;fillColor=#e5eef0;strokeColor=#477b80;whiteSpace=wrap;html=0;'}[kind]
  c=SubElement(root,'mxCell',id=ident,value=label,style=style+'fontFamily=Times New Roman;fontSize=16;',vertex='1',parent='1');SubElement(c,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),**{'as':'geometry'})
  fill='#fff4d8' if kind=='store' else '#ffffff' if kind=='actor' else '#e5eef0';d.rounded_rectangle((x,y,x+w,y+h),radius=9 if kind in ('state','process') else 0,fill=fill,outline='#476b73',width=2)
  lines=[]
  for line in label.split('\n'):lines.extend(textwrap.wrap(line,max(12,int(w/11))) or [''])
  total=len(lines)*22;yy=y+(h-total)//2
  for l in lines:d.text((x+w/2,yy),l,font=font(19),fill='#142638',anchor='mt');yy+=22
 for j,(a,b,label) in enumerate(edges):
  x,y,w,h,id1=boxes[a];xx,yy,ww,hh,id2=boxes[b];ac=(x+w/2,y+h/2);bc=(xx+ww/2,yy+hh/2);dx=bc[0]-ac[0];dy=bc[1]-ac[1]
  if abs(dx)/max(w,1)>abs(dy)/max(h,1): start=(x+w if dx>0 else x,ac[1]);end=(xx if dx>0 else xx+ww,bc[1])
  else:start=(ac[0],y+h if dy>0 else y);end=(bc[0],yy if dy>0 else yy+hh)
  if any(aa==b and bb==a for aa,bb,_ in edges):
   l=math.hypot(dx,dy) or 1; off=(-dy/l*14,dx/l*14);start=(start[0]+off[0],start[1]+off[1]);end=(end[0]+off[0],end[1]+off[1])
  d.line([start,end],fill='#425b66',width=2);ang=math.atan2(end[1]-start[1],end[0]-start[0]);d.polygon([end,(end[0]-12*math.cos(ang-.5),end[1]-12*math.sin(ang-.5)),(end[0]-12*math.cos(ang+.5),end[1]-12*math.sin(ang+.5))],fill='#425b66')
  if label:
   mid=((start[0]+end[0])/2,(start[1]+end[1])/2-10);f=font(16);bb=d.textbbox(mid,label,font=f,anchor='mm');d.rectangle(bb,fill='white');d.text(mid,label,font=f,fill='#142638',anchor='mm')
  c=SubElement(root,'mxCell',id=str(100+j),value=label,style='endArrow=block;html=0;rounded=0;fontFamily=Times New Roman;fontSize=14;',edge='1',parent='1',source=id1,target=id2);SubElement(c,'mxGeometry',relative='1',**{'as':'geometry'})
 im.save(A/(key+'.png'))
def node(t,x,y,w=230,h=72,k='process'):return(t,x,y,w,h,k)
def chain(key,title,labels,kinds=None):
 n=len(labels);w=200 if n>=5 else 235; gap=(W-40-w*n)/(n-1);nodes=[node(t,int(20+i*(w+gap)),145,w,80,(kinds or ['process']*n)[i]) for i,t in enumerate(labels)];graph(key,title,nodes,[(i,i+1,'') for i in range(n-1)])
graph('DFD0','DFD Level 0',[node('Vehicle user',25,145,210,80,'actor'),node('0: AutoValue system',425,145,250,80),node('Local project files',865,145,210,80,'store')],[(0,1,'vehicle details'),(1,2,'read/write artifacts'),(2,1,'model + metrics'),(1,0,'price / insights')])
graph('DFD1','DFD Level 1',[node('Raw CSV',20,20,200,70,'store'),node('1. Clean + split',310,20),node('2. Train + evaluate',610,20),node('Model + reports',870,20,210,70,'store'),node('User',20,250,200,70,'actor'),node('3. Validate input',310,250),node('4. Predict / display',610,250),node('Clean listings',870,250,210,70,'store')],[(0,1,''),(1,2,''),(2,3,''),(4,5,''),(5,6,''),(3,6,''),(7,6,''),(1,7,'')])
chain('DFD2','DFD Level 2: prediction subprocess',['3.1 Parse form','3.2 Check categories','3.3 Check year / km','3.4 Derive model','4.1 Infer + render'])
graph('CLASS1','Class diagram 1: HTTP runtime',[node('BaseHTTPRequestHandler',40,25,300,80,'class'),node('Handler\n+ do_GET()\n+ do_POST()\n+ send()',400,15,310,145,'class'),node('ThreadingHTTPServer\n+ serve_forever()',790,30,280,110,'class'),node('Application module\nform(), insights(), performance(), estimate()',400,245,310,105,'class')],[(1,0,'inherits'),(2,1,'dispatches'),(1,3,'calls')])
graph('CLASS2','Class diagram 2: ML pipeline',[node('Pipeline\n+ fit() / predict()',40,135,230,100,'class'),node('ColumnTransformer\n+ fit_transform()',360,25,270,100,'class'),node('XGBRegressor\n+ fit() / predict()',360,245,270,100,'class'),node('OneHotEncoder\n+ StandardScaler',800,25,270,100,'class')],[(0,1,'preprocess'),(0,2,'model'),(1,3,'contains')])
def sequence(key,title,actors,msgs):
 root=new(title);im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);xs=[int(120+i*(W-240)/(len(actors)-1)) for i in range(len(actors))]
 for i,(x,a) in enumerate(zip(xs,actors)):
  d.rectangle((x-100,8,x+100,48),outline='#477b80',fill='#e5eef0');d.text((x,28),a,font=font(18,True),fill='#142638',anchor='mm');d.line((x,48,x,H-15),fill='#9ca3af',width=1)
  c=SubElement(root,'mxCell',id=str(i+2),value=a,style='shape=umlLifeline;whiteSpace=wrap;html=0;size=40;',vertex='1',parent='1');SubElement(c,'mxGeometry',x=str(x-100),y='8',width='200',height=str(H-25),**{'as':'geometry'})
 for j,(a,b,label) in enumerate(msgs):
  y=75+j*43;x=xs[a];xx=xs[b];d.line((x,y,xx,y),fill='#425b66',width=2);dir=1 if xx>x else -1;d.polygon([(xx,y),(xx-dir*10,y-5),(xx-dir*10,y+5)],fill='#425b66');d.text(((x+xx)/2,y-6),label,font=font(16),fill='#142638',anchor='ms')
  c=SubElement(root,'mxCell',id=str(100+j),value=label,style='endArrow=block;html=0;rounded=0;',edge='1',parent='1');g=SubElement(c,'mxGeometry',relative='1',**{'as':'geometry'});SubElement(g,'mxPoint',x=str(x),y=str(y),**{'as':'sourcePoint'});SubElement(g,'mxPoint',x=str(xx),y=str(y),**{'as':'targetPoint'})
 im.save(A/(key+'.png'))
sequence('SEQ1','Sequence diagram 1: valid prediction',['Browser','Handler','estimate()','Pipeline'],[(0,1,'POST vehicle details'),(1,2,'validated feature row'),(2,3,'predict(DataFrame)'),(3,2,'estimated price'),(2,1,'numeric INR'),(1,0,'200 result HTML')])
sequence('SEQ2','Sequence diagram 2: model development',['Developer','data.py','train.py','Artifacts'],[(0,1,'clean and split'),(1,2,'training + holdout'),(2,1,'grouped CV folds'),(2,3,'save fitted pipeline'),(2,3,'save metrics'),(2,0,'final test result')])
graph('COL1','Collaboration diagram 1: prediction',[node('Browser',30,140,200,80,'actor'),node('Handler',420,140,240,80),node('estimate()',850,140,220,80),node('Saved pipeline',850,275,220,75,'store')],[(0,1,'1: POST'),(1,2,'2: infer'),(2,3,'3: load'),(2,1,'4: price'),(1,0,'5: HTML')])
graph('COL2','Collaboration diagram 2: performance view',[node('Browser',30,130,220,80,'actor'),node('Handler',400,130,250,80),node('performance()',800,20,260,80),node('diagnostics_html()',800,260,260,80),node('JSON reports',400,260,250,75,'store')],[(0,1,'1: GET'),(1,2,'2: render'),(2,3,'3: charts'),(3,4,'4: read'),(1,0,'5: HTML')])
graph('STATE1','State chart 1: prediction request',[node('Form ready',30,140,210,80,'state'),node('Validating',320,140,210,80,'state'),node('Predicting',610,20,200,80,'state'),node('Result displayed',875,20,200,80,'state'),node('Error displayed',610,260,200,80,'state')],[(0,1,'submit'),(1,2,'valid'),(2,3,'success'),(1,4,'invalid'),(4,0,'retry')])
chain('STATE2','State chart 2: model lifecycle',['Raw data','Cleaned data','CV evaluated','Selected + refit','Saved pipeline'],['state']*5)
graph('USE','Use case diagram',[node('Buyer / seller',20,135,210,80,'actor'),node('Predict price',400,10,260,75),node('View dataset insights',400,100,260,75),node('View model performance',400,190,260,75),node('Read project details',400,280,260,75),node('Developer',850,135,210,80,'actor')],[(0,1,''),(0,2,''),(0,3,''),(0,4,''),(5,3,'evaluate')])
chain('ACTIVITY','Activity diagram: model training',['Read CSV','Clean + split','Fit CV models','Select by MAE','Save + test'])
graph('COMP','Component diagram',[node('Browser\nHTML/CSS/JS',20,115,230,100,'actor'),node('app.py\nHTTP routes',320,115,230,100),node('ML pipeline\nJoblib estimator',640,10,230,100),node('diagnostic_views.py',640,250,230,100),node('CSV + JSON',900,130,190,80,'store')],[(0,1,'HTTP'),(1,2,'predict'),(1,3,'render'),(3,4,'read'),(1,4,'read')])
graph('DEPLOY','Deployment diagram',[node('Local browser\n127.0.0.1:8501',40,130,260,105,'actor'),node('Windows host\nPython HTTP server',420,130,260,105),node('Local disk\nCSV / joblib / JSON',800,130,260,105,'store')],[(0,1,'HTTP loopback'),(1,2,'file I/O')])
graph('STORAGE','Logical storage model (files, no SQL database)',[node('Raw CSV\n9 input columns',20,30,230,95,'store'),node('Cleaned CSV\n8 features + price',310,30,240,95,'store'),node('best_model.joblib\npreprocess + estimator',620,30,300,95,'store'),node('metrics JSON\nCV + holdout',310,250,240,95,'store'),node('diagnostics JSON\ntrain / test / importance',620,250,300,95,'store')],[(0,1,'clean'),(1,2,'fit'),(1,3,'evaluate'),(2,4,'diagnose'),(3,4,'compare')])
ElementTree(mx).write(A/'AutoValue_System_Diagrams.drawio',encoding='utf-8',xml_declaration=True)
print('Diagrams:',len(mx))
