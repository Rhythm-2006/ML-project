from pathlib import Path
import zipfile,xml.etree.ElementTree as E
p=Path('reports/AutoValue_Project_Report.docx'); W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';q=lambda s:'{'+W+'}'+s
E.register_namespace('w',W)
with zipfile.ZipFile(p) as z: files={n:z.read(n) for n in z.namelist()}
root=E.fromstring(files['word/styles.xml'])
def elem(parent,name): 
 x=parent.find(q(name));return x if x is not None else E.SubElement(parent,q(name))
for st in root.findall(q('style')):
 name=st.get(q('styleId')); pp=elem(st,'pPr');rp=elem(st,'rPr');f=elem(rp,'rFonts')
 for a in ('ascii','hAnsi','eastAsia','cs'):f.set(q(a),'Times New Roman')
 for a in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):f.attrib.pop(q(a),None)
 sz={'Normal':24,'Heading1':32,'Heading2':28,'Heading3':24,'Caption':24,'TableText':24,'TableHead':24}.get(name)
 if sz:elem(rp,'sz').set(q('val'),str(sz));elem(rp,'szCs').set(q('val'),str(sz))
 if name in ('Heading1','Heading2','Heading3','Title','TableHead'):elem(rp,'b')
 sp=elem(pp,'spacing')
 if name in ('Normal','Heading1','Heading2','Heading3','Caption'):
  sp.set(q('line'),'360');sp.set(q('lineRule'),'auto');sp.set(q('after'),'60')
 if name in ('TableText','TableHead'):sp.set(q('line'),'240');sp.set(q('after'),'20')
 jc=elem(pp,'jc');jc.set(q('val'),'both' if name=='Normal' else 'center' if name in ('Title','Cover','Caption') else 'left')
 if name in ('Title','Cover'):sp.set(q('line'),'240');sp.set(q('after'),'100')
if not any(st.get(q('styleId'))=='Heading3' for st in root.findall(q('style'))):
 st=E.SubElement(root,q('style'),{q('type'):'paragraph',q('styleId'):'Heading3'});E.SubElement(st,q('name'),{q('val'):'Heading 3'});pp=E.SubElement(st,q('pPr'));E.SubElement(pp,q('keepNext'));E.SubElement(pp,q('spacing'),{q('line'):'360',q('lineRule'):'auto',q('after'):'60'});rp=E.SubElement(st,q('rPr'));E.SubElement(rp,q('rFonts'),{q('ascii'):'Times New Roman',q('hAnsi'):'Times New Roman'});E.SubElement(rp,q('b'));E.SubElement(rp,q('sz'),{q('val'):'24'})
files['word/styles.xml']=E.tostring(root,encoding='utf-8',xml_declaration=True)
# Footer uses the document's Normal paragraph style explicitly.
footer=E.fromstring(files['word/footer1.xml'])
for para in footer.findall(q('p')):
 pp=elem(para,'pPr');elem(pp,'pStyle').set(q('val'),'Normal');elem(pp,'jc').set(q('val'),'center')
files['word/footer1.xml']=E.tostring(footer,encoding='utf-8',xml_declaration=True)
tmp=p.with_suffix('.tmp')
with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
 for n,d in files.items():z.writestr(n,d)
with zipfile.ZipFile(tmp) as z:
 assert z.testzip() is None
 assert len(E.fromstring(z.read('word/document.xml')).findall('.//'+q('br')))==15
p.write_bytes(tmp.read_bytes());tmp.unlink()
print('Updated and validated:',p)
