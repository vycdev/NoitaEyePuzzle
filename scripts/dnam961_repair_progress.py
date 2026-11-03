"""Finalize skipped trailing rows without modifying frozen gate scripts or pins."""
from dnam961_common import *
from dnam961_native import IDS

def main():
 p=R/'GATE_RESULTS.json';x=read(p);got={r['cell']:r for r in x['cells']};pilot=read(R/'PILOTS.json')['cells'];order=[c for c in pilot if c['A']==30]+sorted([c for c in pilot if c['A']==27],key=lambda c:(c['gate_search_forecast_seconds'],IDS.index(c['layout']),RULES.index(c['rule'])));prior={}
 snapshots=sorted(R.glob('EYE_BATCH*_GATE_RESULTS.json'),key=lambda p:int(p.name.split('_')[1].removeprefix('BATCH')))
 for snap in snapshots:
  for c in read(snap)['cells']:prior[c['cell']]=c
 missing=[c['cell']for c in order if c['cell']not in got]
 for ident in missing:assert ident in prior,('MISSING_HISTORY',ident);got[ident]=prior[ident]
 x['cells']=[got[c['cell']]for c in order];assert len(x['cells'])==84
 if missing:
  with(R/'PROGRESS_FINALIZATION_REPAIRS.jsonl').open('a')as f:f.write(canon(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),missing_skipped_tail_rows=missing,source_snapshots=[dict(path=p.name,sha256=sha(p))for p in snapshots],reason='Frozen rolling controller appends skipped existing rows in memory but omits its final progress write. Restore only these unchanged rows from committed prior batch snapshots; no search/gate outcome or frozen source altered.'))+'\n')
  write(p,x)
 print(canon(dict(finalized_cells=len(x['cells']),recovered_skipped_rows=missing)))
if __name__=='__main__':main()
