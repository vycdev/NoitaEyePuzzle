"""Deterministically rebuild the ALREADY DECLARED cohorts; no new research draws.
Use a new generated subdirectory. Historical clock/deadline receipts are not overwritten.
"""
from common599 import *
import argparse,shutil
import study599 as T
from second599 import verify

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='regenerated');args=ap.parse_args()
 assert args.output.isidentifier();out=G/args.output;out.mkdir(exist_ok=False)
 for name in ('tmp','cache'):(G/name).mkdir(exist_ok=True)
 # Public corpora can be restored from their exact pinned599copy or original source.
 for r in json.loads((D/'INPUTS.json').read_text())['copies']:
  dst=ROOT/r['copied']
  if not dst.is_relative_to(G/'public'):continue
  if not dst.exists():
   candidates=[ROOT/r['source']]+([ROOT/r['original']['path']] if 'original'in r else [])
   src=next((p for p in candidates if p.exists()),None)
   if src is None:raise FileNotFoundError('Missing pinned public book; see INPUTS.json: '+r['copied'])
   dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
  assert hashlib.sha256(dst.read_bytes()).hexdigest()==r['sha256']
 gate=json.loads((D/'PILOT_GATE.json').read_text());n=gate['main_size']['n'];specs=[('physical',[611000000],T.REFS+T.CELLS+[T.NG],'control'),('pilot',balanced(611100000,16),T.REFS+T.CELLS+[T.NG],'pilot'),('main',balanced(611200000,n),T.REFS+gate['selection']['kept']+[T.NG],'main')];receipts=[]
 for name,trials,cells,stage in specs:
  p=out/name;p.mkdir();jobs=[dict(id=c,trial=t,stage=stage) for t in trials for c in cells];(p/'jobs.json').write_text(json.dumps(jobs,indent=2,sort_keys=True)+'\n')
  node('worker599.cjs',p/'jobs.json',p/'packets.jsonl',time.time()+3600,timeout=3600)
  expected=json.loads((D/('PHYSICAL_CONTROLS.json' if name=='physical' else name.upper()+'_CHECKPOINT.json')).read_text())['files'];expected=next(x for x in expected if x['path'].endswith('/packets.jsonl'));assert hashlib.sha256((p/'packets.jsonl').read_bytes()).hexdigest()==expected['sha256']
  qs=T.rows(p/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};rows=[];chars=0
  for q in qs:
   if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
   else:chars+=verify(q)
   rows.append(T.score(q))
  if name!='physical':
   z=T.aggregate(rows,len(trials));assert z==json.loads((D/(name.upper()+'_SUMMARY.json')).read_text());assert T.table(z)==(D/(name.upper()+'_TABLE.md')).read_text()
   if name=='main':
    v=T.finish(rows,z,gate['selection']['kept']);v['pilot_kills']=gate['selection']['kills'];assert v==json.loads((D/'VERDICT.json').read_text());assert T.guard_report(rows)==json.loads((D/'GUARD_VERDICT.json').read_text())
  receipts.append(dict(stage=name,packets=len(qs),roundtrip_characters=chars))
 (out/'REPRODUCED.json').write_text(json.dumps(dict(status='PASS',cohorts=receipts),indent=2)+'\n');print('PASS',receipts)
if __name__=='__main__':main()
