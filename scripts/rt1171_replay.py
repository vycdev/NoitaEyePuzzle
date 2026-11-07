"""Independent literal and pinned-physical replay of every retained returned key."""
from rt1171_model import *
from rt1171_controls import oracle

def main():
 clock('stage5_independent_replay_start');ns=oracle();records=[json.loads(l)for l in(R/'CHILDREN1171.jsonl').read_text().splitlines()];keys=0;cells=0;rows=[]
 for rec in records:
  for k in('input','native_input','output','resource','log'):
   p=rec.get(k)
   if p:assert pin(ROOT/p['path'])==p,(rec['tag'],k)
  req=read(ROOT/rec['input']['path']);res=read(ROOT/rec['output']['path'])if rec['output']else dict(keys=[])
  for k in res['keys']:
   pt=certify(req,k);assert pt is not None and pt==k['plaintext'];n=req.get('n',83);a=req.get('a',27);T=[permutation(s,n)for s in k['tapes']]
   assert ns['legal'](T,n,a,2,req.get('disabled',False));assert ns['physical'](pt,T,k['q'],n,a)==req['ciphertext'];assert ns['encode'](pt,ns['pulls'](T,n),k['q'],n,a)==req['ciphertext'];keys+=1;cells+=sum(map(len,pt))
  rows.append(dict(tag=rec['tag'],keys=len(res['keys']),status=res['status']))
 assert all(rec['reaped']for rec in records);draft=read(R/'CONTROL_DRAFT_RESOURCE_HISTORY1171.json')['children'];assert all(x['reaped']for x in draft)
 pinned=read(R/'PINS1171.json')['pins'];assert all(pin(ROOT/p['path'])==p for p in pinned),'historical specification changed'
 resources=records+draft;peak=max(max(r['peak_rss_bytes'],r.get('wait4_ru_maxrss_bytes')or 0)for r in resources);assert peak<6*1024**3
 write(R/'REPLAY1171.json',dict(status='PASS',retained_output_calls=len(rows),returned_keys=keys,exact_reencrypted_cells=cells,oracle='Owned literal encrypt/decrypt, original pulled encoder, and pinned independent physical encoder',rows=rows,historical_pins_unchanged=True))
 write(R/'RESOURCE_AUDIT1171.json',dict(status='PASS',retained_call_children=len(records),archived_draft_children=len(draft),total_solver_children=len(resources),all_reaped=True,monitor_faults=sum(r['reason']=='MONITOR_FAULT'for r in resources),maximum_child_rss_bytes=peak,guard_bytes=5632*1024**2,hard_child_budget_bytes=6*1024**3,maximum_numerical_workers=2,preflight=read(R/'MONITOR_PREFLIGHT1171.json'),uses_setrlimit=False,process_inventory_or_other_process_intervention=False,compiler_temporary_caveat=read(R/'BUILD1171.json')['initial_build_caveat'],remaining_helpers=0))
 clock('stage5_independent_replay_complete')
if __name__=='__main__':main()
