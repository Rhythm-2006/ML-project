import ast, contextlib, io, json
from pathlib import Path
p=Path('notebooks/car_price_workflow.ipynb')
nb=json.loads(p.read_text(encoding='utf-8'))
ns={}
for cell in nb['cells']:
    if cell['cell_type']=='markdown':
        cell['source']=[x.replace('EMA is excluded','EMI is excluded') for x in cell['source']]
        continue
    source=''.join(cell['source']); tree=ast.parse(source)
    out=io.StringIO(); outputs=[]
    with contextlib.redirect_stdout(out):
        if tree.body and isinstance(tree.body[-1],ast.Expr):
            last=tree.body.pop()
            exec(compile(tree,'notebook','exec'),ns)
            val=eval(compile(ast.Expression(last.value),'notebook','eval'),ns)
        else:
            exec(compile(tree,'notebook','exec'),ns); val=None
    if out.getvalue(): outputs.append({'output_type':'stream','name':'stdout','text':out.getvalue().splitlines(True)})
    count=sum(c.get('execution_count') is not None for c in nb['cells'])+1
    if val is not None: outputs.append({'output_type':'execute_result','execution_count':count,'metadata':{},'data':{'text/plain':repr(val)}})
    cell['execution_count']=count; cell['outputs']=outputs
p.write_text(json.dumps(nb,indent=2,ensure_ascii=False),encoding='utf-8')
print('Executed all notebook code cells')
