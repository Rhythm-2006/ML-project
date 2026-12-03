from pathlib import Path
p=Path('build_academic_report.py')
s=p.read_text(encoding='utf-8')
needle='assert len(pages)==16'
replacement="""# Adapt the supplied academic report format without changing the ML chapter structure.
pages[0]=['# COVER','UML501: Machine Learning','Mini Project Report','USED CAR PRICE PREDICTION USING MACHINE LEARNING','AutoValue','Under the Guidance of','Akshun Sharma','Thapar Institute of Engineering and Technology','Submitted By:','1024170301   Rhythmpreet Singh','1024170082   Navdeep Jain','Subgroup: 3Q13','Computer Science Engineering Department','Thapar Institute of Engineering and Technology, Patiala','In Partial Fulfilment of the Requirements for the Degree of','Bachelor of Engineering in Computer Engineering','December 2026']
# Consolidate dataset pages into two, preserving the figures and evaluation methodology.
data=pages[8]; clean=pages[9]; method=pages[10]
pages[8]=data+['## 4.2 Data cleaning','Final listed prices were converted from lakhs to INR and kilometre strings were parsed numerically. Variant descriptions yielded a derived model. Missing fuel was labelled Unknown. All 3,152 rows were retained; no exact duplicates or rejected rows were found. EMI was excluded to prevent target leakage.']
pages[9]=method[:]+['## 4.6 Exploratory analysis','Listing distribution by brand is shown below. Other analyses examine price against model year, kilometres and fuel.','@BRAND','Figure 4.1. Listing counts by brand in the supplied dataset.']
del pages[10]
pages.insert(2,['# Table of Contents','@TOC'])
tables['TOC']=[['Section','Page'],['Abstract','2'],['1. Introduction','4'],['2. Literature review','6'],['3. System analysis and design','8'],['4. Dataset description and methodology','10'],['5. Implementation and result','12'],['Conclusion and future scope','15'],['References','16']]
assert len(pages)==16"""
assert needle in s
s=s.replace(needle,replacement)
s=s.replace("y=300\n  for n,line in enumerate(lines[1:]):\n   f=font(48 if n==0 else 36 if n==1 else 30,n<2)\n   for ln in wrap(line,f,900):d.text((620,y),ln,font=f,fill='#111',anchor='mt');y+=f.size+22\n   if n==2:y+=120", """y=190
  for n,line in enumerate(lines[1:]):
   f=font(43 if n==2 else 33 if n in (0,1) else 27,n in (0,1,2,5,11))
   for ln in wrap(line,f,960):d.text((620,y),ln,font=f,fill='#111',anchor='mt');y+=f.size+16
   if n in (3,6,10,12):y+=55""")
s=s.replace("widths=[260,680] if n==2 else", "widths=([820,120] if name=='TOC' else [260,680]) if n==2 else")
s=s.replace("def table_xml(data):\n n=len(data[0]); widths=([2400,6700] if n==2 else", "def table_xml(data):\n n=len(data[0]); widths=(( [7900,1200] if data[0]==['Section','Page'] else [2400,6700]) if n==2 else")
s=s.replace("body.extend([para('','Normal')]*4)\n  for n,line in enumerate(lines[1:]):\n   body.append(para(line,'Title' if n<2 else 'Cover','center'))\n   if n==2: body.extend([para('','Normal')]*3)", """body.extend([para('','Normal')]*2)
  for n,line in enumerate(lines[1:]):
   body.append(para(line,'Title' if n in (0,1,2) else 'Cover','center'))
   if n in (3,6,10,12):body.append(para('','Normal'))""")
p.write_text(s,encoding='utf-8')
