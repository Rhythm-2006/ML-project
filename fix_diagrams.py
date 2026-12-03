from pathlib import Path
p=Path('build_guideline_diagrams.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("d.line([start,end],fill='#425b66',width=2);ang=", """if any(aa==b and bb==a for aa,bb,_ in edges):
   l=math.hypot(dx,dy) or 1; off=(-dy/l*14,dx/l*14);start=(start[0]+off[0],start[1]+off[1]);end=(end[0]+off[0],end[1]+off[1])
  d.line([start,end],fill='#425b66',width=2);ang=""")
s=s.replace("d.line((x,y,xx,y),fill='#425b66',width=2);dir=1 if xx>x else -1;d.polygon", "d.line((x,y,xx,y),fill='#425b66',width=2);dir=1 if xx>x else -1;d.polygon")
s=s.replace("(2,2,'grouped CV')","(2,1,'grouped CV folds')")
p.write_text(s,encoding='utf-8')
