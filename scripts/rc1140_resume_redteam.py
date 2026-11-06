"""Finish the same frozen sample after an own60squery cap, then full-chain replay."""
from rc1140_chain_repair import *
def main():
 clock('stage2_sample_resume_before');build();controls();rows=inventories();rng=random.Random(1140300000);groups=[]
 for cls in ['FINITE','DECK']:
  domain=[r for r in rows if r['family']==cls and r['status']=='CORE_EXCLUDED'];groups.extend((f'CORESCREEN2_{cls}',r,None) for r in rng.sample(domain,200))
 for r in rng.sample(read(R35/'SCREEN_INITIAL_COMPLETE_1135.json')['survivors'],100):
  proof=read(C35/f'cores/{r["id"]}.json');ct=[-1]*(1+max(f['clock'] for f in proof['core']))
  for f in proof['core']:ct[f['clock']]=f['glyph']
  groups.append(('Eye_DEAD_DECK',r,ct))
 for r in read(R95/'EYE_CENSUS1137.json')['rows']:groups.append(('Eye_DEAD_1137',dict(id=r['model'],family='1137',model=r['model']),[-1 if g is None else g for g in r['core']['core'][0]]))
 prefix=[f['glyph'] for f in read(R35/'ORDERED_INVENTORY1135.json')['ordered_cores'][0]];op=G/'redteam_rows.jsonl';records=[json.loads(s) for s in op.open()];completed=len(records);write(R/'REDTEAM_CAP_DISCLOSURE1140.json',dict(completed_before_cap=completed,capped_design=groups[completed][1]['id'],old_cap_seconds=60,resumed_cap_seconds=600,negative_credit_for_capped_call=0,same_sample_and_rules=True,reason='Own query budget, not an external blocker. Complete the remaining all-source DFS within the stage and task budgets.'))
 for index,(group,r,ct) in enumerate(groups):
  if index<completed:
   assert records[index]['id']==r['id'];continue
  if clock('stage2_resume_query_before',id=r['id'])>6900:raise RuntimeError('STAGE2_TIME_LIMIT')
  cls=r['family'];model=r.get('mask',r.get('model'));ct=prefix if ct is None else ct;res=partial(cls,model,ct,cap=600);assert res['status']=='COMPLETE',('STAGE2_QUERY_CAP600',r['id'],res)
  row=dict(group=group,id=r['id'],cls=cls,model=model,cells=ct,returned_keys=len(res['keys']),agreement=not res['keys'],nodes=res['nodes'],seconds=res['seconds']);records.append(row)
  with op.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  print('RESUME',index+1,len(groups),r['id'],round(res['seconds'],2),flush=True)
 summary={g:dict(tested=sum(r['group']==g for r in records),agreed=sum(r['group']==g and r['agreement'] for r in records),disagreed=sum(r['group']==g and not r['agreement'] for r in records)) for g in sorted({r['group'] for r in records})}
 write(R/'REDTEAM1140.json',dict(status='PREFIX_ONLY_INCOMPLETE_CHAIN',groups=summary,re_admitted=read(R/'RED_TEAM_DISAGREES1140.json')['designs'],details=pin(op),controls=pin(R/'REDTEAM_CONTROLS1140.json'),new_Eye_imports=0))
 # Apply separately qualified exact241fact necessary envelope to all complete
 # accepted DFSkey sets; this is the intended whole admission conjunction.
 import rc1140_chain_repair
 rc1140_chain_repair.main()
if __name__=='__main__':main()
