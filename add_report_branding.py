from pathlib import Path
p=Path('build_academic_report.py');s=p.read_text(encoding='utf-8')
s=s.replace("from PIL import Image, ImageDraw, ImageFont","from PIL import Image, ImageDraw, ImageFont")
s=s.replace("WPIX,HPIX=1240,1754; images=[];", "Image.open(A/'thapar_logo.jpeg').convert('RGB').save(A/'THAPAR.png')\nWPIX,HPIX=1240,1754; images=[];")
s=s.replace("d=ImageDraw.Draw(im);x=150;y=140; width=940", "d=ImageDraw.Draw(im);d.rectangle((46,46,WPIX-47,HPIX-47),outline='black',width=2);x=150;y=140; width=940")
s=s.replace("y=190\n  for n,line", "y=155\n  for n,line")
s=s.replace("if n in (3,6,10,12):y+=55", "if n==6:\n    logo=Image.open(A/'THAPAR.png'); w=205; h=round(w*logo.height/logo.width); logo=logo.resize((w,h)); im.paste(logo,((WPIX-w)//2,y+10));y+=h+24\n   if n in (3,6,10,12):y+=38")
s=s.replace("width=5500000;height=int(width*im.height/im.width); height=min(height,1900000);", "width=1092200 if name=='THAPAR' else 5500000;height=int(width*im.height/im.width); height=min(height,914400 if name=='THAPAR' else 1900000);")
s=s.replace("if n in (3,6,10,12):body.append(para('','Normal'))", "if n==6:body.append(image_xml('THAPAR'))\n   if n in (3,6,10,12):body.append(para('','Normal'))")
border='<w:pgBorders w:offsetFrom="page">'+''.join(f'<w:{k} w:val="single" w:sz="8" w:space="22" w:color="000000"/>' for k in ('top','left','bottom','right'))+'</w:pgBorders>'
s=s.replace('w:footer="600"/></w:sectPr>', 'w:footer="600"/>'+border+'</w:sectPr>')
assert 'THAPAR' in s and '<w:pgBorders' in s
p.write_text(s,encoding='utf-8')
