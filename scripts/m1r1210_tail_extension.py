"""Use remaining tail time on exposed BASEPRE rejection/power diagnostics."""
from m1r1210_tail import *
def main():
 clock('stage5_remaining_synthetic_tail');assert read(R/'TAIL1210.json')['status']=='COMPLETE';assert read(R/'PILOT1210.json')['status']=='UNPOWERED'
 cfgs={c['name']:c for c in read(ROOT/'results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json')['designs']};order=[('M1_BEATTY17',1),('M1_STERN17',2)];jobs=[]
 for name,base in order:
  for i in range(2):jobs.append(dict(kind='CSP_affine_known_offsets_free',name=name,base=base,index=i,answer=f'generated/bp1206/answers/dev3_{name}_{i}.json'))
 for name,base in order:
  for i in range(2):jobs.append(dict(kind='CNF_first_outer',name=name,base=base,index=i,answer=f'generated/bp1206/answers/dev3_{name}_{i}.json'))
 for name,base in order:
  for i in range(2):jobs.append(dict(kind='exposed1206pilot_R',name=name,base=base,index=i,answer=f'generated/bp1206/answers/pilot_{name}_{i}.json'))
 dump('TAIL_EXTENSION_FREEZE1210',dict(utc=utc(),jobs=jobs,cap_each=1800,admission='Full1800s cap before25min closeout; no lower-cap regrade',rules='Exposed synthetic BASEPRE inputs only; no Eye calls, no gate credit; the first outer tuple is a one-tuple submodel with unknown offsets/tau/naming, not assumed UNSAT',CNF=pin(ROOT/'scripts/m1r1210_sat.py'),X=pin(ENGINE),purpose='Distinguish wrong-outer rejection cost from supplied-outer recovery and spend the remaining absorbing-tail allocation'))
 rows=[]
 for j in jobs:
  if not room(1800):rows.append(j|dict(status='NOT_RUN_TIME'));continue
  a=read(ROOT/j['answer']);cfg=cfgs[j['name']];a['config']=cfg;verify(a,cfg,a['ciphertext']);tag=f'extension_{j["kind"]}_{j["name"]}_{j["index"]}'
  if j['kind']=='CSP_affine_known_offsets_free':
   small=fixed(cfg,a['key']);small['body_offsets']=cfg['body_offsets'];o=xcall(small,a['ciphertext'],1800,tag,base=j['base'])
  elif j['kind']=='CNF_first_outer':
   k={x:cfg[y][0]for x,y in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};k['offsets']=[o[0]for o in cfg['body_offsets']];small=fixed(cfg,k);small['body_offsets']=cfg['body_offsets'];o=satcall(dict(config=small,key=k,ct=a['ciphertext']),1800,tag)
  else:o=xcall(cfg,a['ciphertext'],1800,tag,base=j['base'])
  row=j|dict(status=o['status'],seconds=o['seconds'],outer_entered=o.get('outer_entered'),nodes=o.get('nodes'),solver_stats=o.get('solver_stats'),correct=None,owner_gate_credit=False)
  if o['status']=='SAT':
   q=o['solutions'][0];verify(q,cfg,a['ciphertext']);row.update(correct=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss)),total=1027,all_nine_reencrypted=True,equivalence_certified=True)
  if j['kind']in('exposed1206pilot_R','CSP_affine_known_offsets_free'):assert o['status']!='UNSAT','FAILED_CONTROL: legal exposed plant rejected'
  rows.append(row);dump('TAIL_EXTENSION1210',dict(status='RUNNING',rows=rows,Eye_bytes_opened=0));print(j['kind'],j['name'],j['index'],o['status'],o['seconds'],flush=True)
 dump('TAIL_EXTENSION1210',dict(utc=utc(),status='COMPLETE',rows=rows,Eye_bytes_opened=0,no_owner_gate_credit=True));checkpoint('stage5 remaining exposed synthetic tail')
if __name__=='__main__':main()
