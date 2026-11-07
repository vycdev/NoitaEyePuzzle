"""Representation-only recovery of prospective compact artifact limits.

Never changes a numerical call, rank, source, seed, output selection or verdict.
"""
from cb1183_harness import *
def compact():
 changes=[]
 for name in ['DEV_SEALS1183.json','POWER1183.json']:
  p=R/name
  if not p.exists():continue
  x=read(p)
  if name.startswith('DEV')and isinstance(x.get('rows'),list):
   dst=G/'pinned'/('original_full_'+name);dst.write_bytes(p.read_bytes());runs=x['rows'];write(G/'outputs/dev_sealed_runs.json',runs)
   x['rows']=pin(G/'outputs/dev_sealed_runs.json');x['counts']={str(r['seed']):dict(plant=r['plant']['counts'],null=r['null']['counts'])for r in runs};write(p,x);changes.append(dict(compact=pin(p),preserved_original=pin(dst),same_verdicts=True))
  elif name.startswith('POWER')and any(isinstance(r.get('pipeline',{}).get('rows'),list)for r in x.get('rows',[])):
   dst=G/'pinned'/('original_full_'+name);dst.write_bytes(p.read_bytes())
   for row in x['rows']:
    if isinstance(row.get('pipeline',{}).get('rows'),list):row['pipeline']['rows']=pin(G/f"outputs/dev_{row['seed']}.balanced.rows.json")
   write(p,x);changes.append(dict(compact=pin(p),preserved_original=pin(dst),same_verdicts=True))
 if changes:write(R/'ARTIFACT_COMPACTION1183.json',dict(changes=changes,reason='Prospective1MiB result artifact budget; full numerical rows retained in ignored generated storage. Source loaded by the already-running controller serialized the full rows; disk source was compacted while it ran. No numerical or scientific setting changed.',no_new_gate_credit=True))
 return changes
def main():
 clock('stage2_representation_recovery_before');compact()
 if not(R/'POWER1183.json').exists():
  # The updated scheduler replays its durable per-call outputs. No completed
  # result is recomputed, and old capped/unrun statuses remain explicit.
  subprocess.run([PY,'-B','scripts/cb1183_stage2_balanced.py'],check=True)
 compact();checkpoint('stage2 prospective receipt compaction preserves all full rows and verdicts')
if __name__=='__main__':main()
