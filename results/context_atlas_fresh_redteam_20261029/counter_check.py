"""Use only pure historical structure functions, with no card or target data read."""
import ast,collections,json,time
from pathlib import Path
from structure import AE
f=Path('/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_card_20261029.py')
tree=ast.parse(f.read_text()); names={'exact_ae','directed','noncommuting','triangles','closures'}
functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
ns={'collections':collections,'time':time,'AE':AE};exec(compile(ast.Module(body=functions,type_ignores=[]),str(f),'exec'),ns)
import sys
packets=[json.loads(x) for x in open(sys.argv[1])]; rows=[json.loads(x) for x in open(sys.argv[2])]
assert len(packets)==len(rows)
for p,r in zip(packets,rows):
    S,H=p['S'],r['H'];v=r['structure'];z=v['values'];off=collections.defaultdict(set)
    for h in H:off[h['i'],h['j']].add(h['offset'])
    nc,_=ns['noncommuting'](H);tri,bad,_,_=ns['triangles'](S,H);cl,status,_=ns['closures'](S,H)
    expected={'passages':len(H),'extras':sum(not ns['exact_ae'](h) for h in H),'max_offsets':max(map(len,off.values()),default=0),'closures':cl,'noncommuting':nc,'triangle_agreements':tri}
    assert z==expected and bad==v['triangle_failures'] and status==v['closure_status'],(p['trial'],p['model'])
print(json.dumps({'status':'PASS','packets':len(rows),'historical_pure_functions_only':True}))
