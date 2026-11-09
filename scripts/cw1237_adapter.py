"""C12 input adapter for the unchanged frozen SWAP T1 decoder."""
from cw1237_common import *
def fullcrib(opening):
 assert len(opening)==9 and all(len(s)==12 and all(c in ABC for c in s)for s in opening)
 return [[ABC.index(c)for c in s]+[-1]*(n-12)for s,n in zip(opening,L)]
def spec(ct,opening):
 host=read(R/'PINS1237.json')['host'];assert list(map(len,ct))==L
 return dict(host=host,ct=ct,crib=fullcrib(opening))
def audit():
 rows=[]
 for suffix in ('transport','transport_models','transport_root','transport_solver'):
  a=ROOT/f'scripts/cr1235_{suffix}.py';b=ROOT/f'scripts/cw1237_{suffix}.py'
  def scientific(p):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  aa,bb=scientific(a),scientific(b);assert aa==bb,('SCIENTIFIC_AST_DRIFT',suffix)
  rows.append(dict(original=pin(a),copy=pin(b),functions=sorted(aa),all_scientific_ASTs_identical=True))
 dump('ADAPTER_AUDIT1237',dict(utc=utc(),status='PASS',rows=rows,adapter=pin(Path(__file__)),scientific_changes=0,C12_semantics='Set only existing crib values at bodycells0..11. All83names,16orientations, full1027cells, V_FREE resets/transports, root filter, cap slicing and search seed remain unchanged. No literal-copy or source constraints added.'))
if __name__=='__main__':audit()
