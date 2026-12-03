from pathlib import Path
p=Path('app.py'); s=p.read_text(encoding='utf-8')
s=s.replace('from offline import *','from offline import *\nfrom diagnostic_views import diagnostics_html')
target='Cross-validation metrics are fold averages when the conventional model is available.</small></p></section>\')'
replacement='Cross-validation metrics are fold averages when the conventional model is available.</small></p></section>\'+diagnostics_html())'
assert target in s
s=s.replace(target,replacement)
p.write_text(s,encoding='utf-8')
