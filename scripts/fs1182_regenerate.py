"""Rebuild the public frozen1181tables into owned storage only."""
from fs1182_common import *

def regenerate():
 path=ROOT/'scripts/m102_1181_models.py';tree=ast.parse(path.read_text());ns=dict(globals())
 for node in tree.body:
  if isinstance(node,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ('B','FINITE') for x in node.targets):exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),ns)
 defs(path,{'board','knight_order','xs','bells','cube','juggle_states','table'},ns)
 data={name:dict(emit=ns['table'](name)[0],next=ns['table'](name)[1]) for name in ns['FINITE']};dst=G/'pinned/finite_tables.json';write(dst,data);assert pin(dst)['sha256']=='0c096b0f2d675b71389df71ec1d3597f737871e5764e9ec1e8e1074693c2931a';return dst
if __name__=='__main__':
 if len(sys.argv)>1:
  G=Path(sys.argv[1]).resolve();assert G.is_relative_to(ROOT/'generated/fs1182');(G/'pinned').mkdir(parents=True,exist_ok=True)
 print(pin(regenerate()))
