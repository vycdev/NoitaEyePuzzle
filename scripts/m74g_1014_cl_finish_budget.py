"""Finish only unstarted CL calls inside the original40min clock; no retries."""
from m74g_1014_common import *
from m74g_1014_cl_search import call

def main():
 tag='CL_EYE_A27';rp=R/f'{tag}_RESULT1014.json';out=read(rp)
 if out['status']=='EYE_EMPTY' or not out['unrun']:return
 # An unresolved cap or witness blocks continuation. Only the generic wrapper's
 # conservative start-guard handoff is eligible, with the original deadline.
 assert out['eye_keys']==out['null_keys']==out['eye_caps']==out['null_caps']==0
 assert out['incomplete']['reason']=='full applicable call cap and reserve no longer fit'
 startrow=next(json.loads(x)for x in(R/'CLOCK1014.jsonl').read_text().splitlines()if json.loads(x)['stage']==tag+'_before')
 deadline=datetime.datetime.fromisoformat(startrow['utc'])+datetime.timedelta(seconds=2400)
 initial=G/'CL_INITIAL_GUARD_HANDOFF1014';write(initial.with_suffix('.json'),out)
 records=read(G/f'{tag}_CONTEXTS1014.json');es=[];admit=read(R/'CL_ADMISSION1014.json');eligible=set(admit['eligible'])
 for f in read(R/'CL_MENU_FREEZE1014.json')['menus']:
  if f['family']not in eligible:continue
  m=read(G/f'CL_menu_{f["family"]}_A27.json')
  for kind in ['real','D1','D2']:es+=m[kind]
 done={(r['role'],r['null'],r['rank'])for r in records}
 before=len(records)
 for i in range(5):
  role='null'if i<4 else'eye';n=i if i<4 else None
  parent=read(G/'inputs'/f'{tag}_{"n"+str(i)if i<4 else"parent"}.json')['ct']
  for k,e in enumerate(es):
   if(role,n,k)in done:continue
   now=datetime.datetime.now(datetime.timezone.utc)
   # Full60second cap plus30second subprocess grace and10second seal reserve.
   if (deadline-now).total_seconds()<=100:break
   if role=='eye':assert all(('null',j,t)in done for j in range(4)for t in range(len(es)))
   s,hs,ss=call(f'{tag}_{"n"+str(i)if i<4 else"eye"}_{k:03}',parent,e,27)
   records.append(dict(role=role,null=n,rank=k,entry=e['id'],kind=e['kind'],summary=s,physical=[s['name']],witnesses=len(hs)));done.add((role,n,k))
   if hs or not s['exhaustive']:raise RuntimeError('Stop for full witness/cap review; raw output is sealed in CALLS1014')
  else:continue
  break
 nulls=[r for r in records if r['role']=='null'];eyes=[r for r in records if r['role']=='eye'];unrun=[]
 for i in range(5):
  role='null'if i<4 else'eye';n=i if i<4 else None;missing=[k for k in range(len(es))if(role,n,k)not in done]
  if missing:unrun.append(dict(role=role,null=n,canonical_ranges=[[missing[0],len(es)]]))
 elapsed_local=2400-(deadline-datetime.datetime.now(datetime.timezone.utc)).total_seconds();assert elapsed_local<2400
 out.update(null_calls=len(nulls),eye_calls=len(eyes),nulls_complete=len(nulls)==4*len(es),counts={k:sum(r['kind']==k for r in eyes)for k in ['real','D1','D2']},unrun=unrun,machine_seconds=elapsed_local,status='EYE_EMPTY'if not unrun else'EYE_PARTIAL'if len(nulls)==4*len(es)else'NULLS_INCOMPLETE_EYE_BLOCKED',incomplete=None if not unrun else dict(reason='Original40minute deadline: full60second call plus grace/seal reserve no longer fits'))
 write(G/f'{tag}_CONTEXTS1014.json',records);seals=[dict(name=n,sha256=sha(G/'outputs'/(n+'.jsonl')))for r in records for n in r['physical']];write(R/f'{tag}_OUTPUT_SEAL1014.json',dict(outputs=seals,digest=digest(seals)));write(rp,out)
 draft=read(R/'REQUEST_DRAFT_1014.json')
 for a in draft['arms']:
  if a['tag']==tag:a.update(unrun=unrun,reason=out['incomplete'],completed_calls=len(records),measured_seconds_per_call=elapsed_local/max(1,len(records)))
 write(R/'REQUEST_DRAFT_1014.json',draft)
 write(R/'CL_BUDGET_HANDOFF1014.json',dict(original_deadline=deadline.isoformat(),added_only_unstarted_calls=len(records)-before,final_calls=len(records),local_seconds=elapsed_local,cap_seconds=60,retries=0,budget_increase_seconds=0,model_menu_inputs_nulls_success_rule_unchanged=True))
 clock('stage3_cl_original_budget_finished',calls=len(records),status=out['status'])
if __name__=='__main__':main()
