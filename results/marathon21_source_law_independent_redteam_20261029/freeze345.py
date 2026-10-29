import json,hashlib,datetime
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def pin(p):
 b=p.read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
old=json.loads((ROOT/'results/marathon21_source_law_13run_20261029/INPUT_CLOSURE.json').read_text())['files'];deps=[]
for x in old:
 rel=x['path'].split('/NoitaEyePuzzle-lane3/',1)[1];p=ROOT/rel
 if p.exists():
  z=pin(p)
  if z['sha256']!=x['sha256']:raise ValueError('dependency mismatch '+rel)
  deps.append(z)
 else:raise FileNotFoundError(rel)
for rel in ['results/cg8_independent_redteam_20261029/source329.cjs','results/cg8_independent_redteam_20261029/tc109.cjs']:
 deps.append(pin(ROOT/rel))
files=['toys.cjs','test_toys345.cjs','TOY_FREEZE.json','TOY_ROWS.json','TOY_VALIDATION.json','export345.cjs','runner345.py','measure345.py','detect345.py','finalize345.py','report345.py','REHEARSAL.json','REBUILD_CONTROL.json','INSTRUMENT.json','PILOT.json']
ids=[]
for lang in ('en','fi'):
 ids.append([n for n in range(345100000,345100100) if (n%9<3)==(lang=='en')][:8])
ids=[v for pair in zip(*ids) for v in pair]
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'synthetic only; historical headline exposed; independent code and fresh sampling','group_ids':ids,'source_namespace':271000000,'arms':[l+'_'+r for l in ['AS2','ROT4','WORD','MOVE8','DIST12','BLOCK8'] for r in ['LF4','K0']],'null':'own 304 block null, 2048 conditional proposals; no mixing or uniformity certificate','floor_thresholds':[18,13,4,69,119,25],'card':'ten marginal nearest-rank central95 ranges; n16 min/max','screen_gate':'zero doubles, each floor >=2/16, card >=8/10, median S2<=132, any13>=2/16 and own null any13<=1/16; no selected arm or significance test','code':list(map(lambda n:pin(P/n),files)),'dependencies':deps,'pilot':pin(P/'PILOT.json')};(P/'FREEZE.json').write_text(json.dumps(out,indent=2)+'\n');print('frozen',ids,'dependencies',len(deps))
