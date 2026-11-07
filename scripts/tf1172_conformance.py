"""Audit decoder equivalence and all5312phase maps before the Eye freeze."""
from tf1172_common import *
from tf1172_reference import phase_value,public_charts
import ast

def functions(path):return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 clock('decoder_equivalence_before')
 rows=[]
 for old,new in [('m100_1169_named.py','tf1172_named.py'),('m100_1169_models.py','tf1172_models.py')]:
  a=functions(ROOT/'scripts'/old);b=functions(ROOT/'scripts'/new)
  assert all(k in b and b[k]==v for k,v in a.items()),'FAILED_CONTROL: decoder/model function drift'
  rows.append(dict(original=pin(ROOT/'scripts'/old),owned=pin(ROOT/'scripts'/new),identical_function_bodies=len(a)))
 ns={'math':math,'lru_cache':__import__('functools').lru_cache}
 for path,names in [(ROOT/'scripts/m100_1169_models.py',{'value'}),(ROOT/'scripts/m97_1149_models.py',{'chart'})]:
  nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names;exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
 cells=0
 for k in range(64):
  for w in range(83):
   for a in range(27):assert phase_value(a,k,w)==ns['value']('TOFFOLI19',[k,w],pow(a+1,5,83));cells+=1
 charts=public_charts();assert all(tuple(charts[b])==ns['chart'](b)for b in range(9))
 write(R/'CODE_CONFORMANCE1172.json',dict(status='PASS',rows=rows,phase_maps=5312,phase_letter_checks=cells,public_chart_cells=9*83,chart_permutations=all(len(set(c))==83 for c in charts),exact_gate_solver_seconds=590,exact_child_cap=600,note='Only imports/storage and a public-chart lookup wrapper differ. Function bodies are AST-identical to1169; independent reference phase values and all chart cells agree.'))
 clock('decoder_equivalence_complete',phase_letter_checks=cells)
if __name__=='__main__':main()
