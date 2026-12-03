from pathlib import Path
p=Path('build_academic_report.py');s=p.read_text(encoding='utf-8').split('# Word package:')[0]
s=s.replace("caption=line.startswith(('Figure ','Table '));f=font(22 if caption else 25,i=caption);lh=30 if caption else 34\n    for ln in wrap(line,f,width):d.text((x,y),ln,font=f,fill='#111');y+=lh\n    y+=12", """caption=line.startswith(('Figure ','Table '));f=font(25,i=caption);lh=38
    wrapped=wrap(line,f,width)
    for j,ln in enumerate(wrapped):
     if caption:d.text((x+width/2,y),ln,font=f,fill='#111',anchor='mt')
     elif j<len(wrapped)-1 and len(ln.split())>1:
      words=ln.split();space=(width-sum(f.getlength(w) for w in words))/(len(words)-1);xx=x
      for w in words:d.text((xx,y),w,font=f,fill='#111');xx+=f.getlength(w)+space
     else:d.text((x,y),ln,font=f,fill='#111')
     y+=lh
    y+=8""")
s=s.replace("h=min(260 if name=='BRAND' else 300,round(width*c.height/c.width))","h=min(220 if name=='BRAND' else 270,round(width*c.height/c.width))")
# PDF layout keeps figures compact to preserve the confirmed 16-page section structure.
Path('render_formatted_report.py').write_text(s,encoding='utf-8')
