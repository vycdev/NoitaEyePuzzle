import ast,json
from pathlib import Path

def definitions(path,names):
 tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)) or isinstance(n,ast.FunctionDef) and n.name in names];env={};exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),env);return env
x=definitions('scripts/step117_tiny_tracker_run_20261029.py',{'key','enc','source','null','plant'});x['NS']=117000000
y=definitions('scripts/step117_tiny_tracker_audit_20261029.py',{'reference'})
rows=[]
for i in range(8):
 z=x['plant'](i,24,False);ok=True
 for p,c in zip(z['pt'],z['ct']):ok &= y['reference'](z['key'],p)[0]==c and y['reference'](z['key'],c,True)==(p,True)
 rows.append({'id':i,'independent_encoder_decoder_match':bool(ok),'adjacent_equalities':sum(sum(a==b for a,b in zip(c,c[1:])) for c in z['ct'])})
Path('results/tiny_tracker_solver_20261029/SUPPLIED_INDEPENDENT_LATE.json').write_text(json.dumps(rows,indent=2)+'\n')
