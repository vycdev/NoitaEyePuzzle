"""Finalize sealed additional outputs after a result-dict serialization error."""
from dnam961_t2_more import *

def main():
 clock('additional_saved_output_collector_before');begin=time.monotonic();prior=read(R/'T2_RESULTS.json')['cells'];done={};charges=[]
 for p in sorted(R.glob('T2_MORE_GATE_SEAL_*.json')):
  ident=p.stem.removeprefix('T2_MORE_GATE_SEAL_');cfg=read(R/f'GATE_CONFIG961_T2_MORE_{ident}.json');c=cfg['settings'];owner=cfg['rule'].startswith('At least');rr=[]
  for sr in read(p)['outputs']:
   assert sha(R/sr['output'])==sr['output_sha256'];out=read(R/sr['output']);inp=read(R/sr['input']);ans=read(R/sr['answer']);hits=out['hits']
   for h in hits:certify(c,inp['ciphertext'],h)
   accepted=[h for h in hits if h.get('accepted_v3',True)];chosen=min(accepted,key=lambda h:(h.get('parameter',[]),h.get('key',h.get('word')),h.get('advance',[])))if accepted else None;texts={digest(h['plaintext'])for h in hits};r=dict(index=sr['index'],kind=sr['kind'],keys=len(hits),capped=out['capped'],seconds=out['seconds'],output_sha256=sr['output_sha256'])
   if sr['kind']=='PLANT':
    right=sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(ans['plaintext'],[])))if chosen else 0;r.update(correct=right,exact=right==1027,equivalence_certified=bool(chosen),passed=bool(chosen)and right>=1007 and(len(texts)>1 or right==1027)and not out['capped'])
   else:r['passed']=not hits and not out['capped']
   rr.append(r)
  pp=[r for r in rr if r['kind']=='PLANT'];nn=[r for r in rr if r['kind']=='NULL'];blocked=any(r['capped']for r in nn)or(not owner and any(r['capped']for r in pp));label='GATE_FAILS'if blocked else'NULL_ACCEPTS'if any(r['keys']for r in nn)else'GATE_PASSES'if sum(r['passed']for r in pp)>=3 else'GATE_FAILS'
  done[ident]={**c,'label':label,'case_cap_seconds':cfg['case_cap_seconds'],'rows':rr,'correct':[r['correct']for r in pp],'null_keys':[r['keys']for r in nn],'plants_passed':sum(r['passed']for r in pp),'corrected_owner_rule':owner}
  # The original helper failed after sealing/grading, before its charge/write.
  stage='stage5_additional_gate_'+ident
  if not any(json.loads(s)['stage'].startswith(stage)for s in(R/'MACHINE.jsonl').read_text().splitlines()):
   wall=max(0,p.stat().st_mtime-datetime.datetime.fromisoformat(cfg['utc']).timestamp())+60;charge(stage+'_recovered_with_60s_allowance',wall);charges.append(dict(cell=ident,seconds=wall,method='Own protocol UTC to own seal-filemtime, plus60seconds for grade/error overhead; no process/power/event logs'))
 rows=[done.get(c['cell'],c)for c in prior if c['label']=='DEFERRED_TO_SLOT'];write(R/'T2_ADDITIONAL_RESULTS.json',dict(cells=rows,original_results_unchanged=True,saved_output_collector=True));write(R/'ADDITIONAL_COLLECTOR_RECOVERY.json',dict(error='Duplicate keyword label when merging a prior deferred row into a result dict; all8outputs were already sealed. New independent collector merges dictionaries without changing scientific sources, outputs, selection or success rule.',charges=charges,no_search_repeated=True,completed=list(done)))
 charge('additional_saved_output_collector',time.monotonic()-begin);clock('additional_saved_output_collector_checkpoint',completed=list(done))
if __name__=='__main__':main()
