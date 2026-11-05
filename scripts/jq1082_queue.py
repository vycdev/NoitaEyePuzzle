"""Refresh the lane3 queue; no scheduler submission."""
from jq1082_common import *
def main():
 old=read(TP/'JOBQUEUE1078.json');items=[];removed=[]
 menu=read(R/'MENU1082.json')if(R/'MENU1082.json').exists()else None
 if menu and menu['unrun']==0:removed.append(dict(id='1021_BLK4_A27',verdict=menu['verdict'],caps=menu['caps']))
 else:
  req=read(ROOT/old['items'][0]['request']['path']);req.update(name='blk4_a27_1021_resume1082',step=1082,command=[PY,'-B','scripts/jq1082_launch.py','1021','--future'],workers=2,max_hours=40,remaining_calls=menu['unrun']if menu else 3562,completed_calls=menu['calls']if menu else 0,caps_already_completed=menu['caps']if menu else 0,production_output_empty=False,unsubmitted=True,prior_completed_or_capped_calls_retried=False,storage_adaptation='Only BASE/CONTROL_BASE globals configured; frozen runner byte-identical.',earlier_kill_resume=pin(ROOT/'results/jobqueue_1056_20261105/KILL_RESUME1056.json'))
  req['hashes'].update({str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/jq1082_launch.py',ROOT/'scripts/jq1082_common.py',R/'CONTROLS1082.json']if p.exists()})
  saved=[pin(p)for p in sorted((G/'production1021').rglob('*'))if p.is_file()and(p.name=='STATE.json'or p.parent.name=='calls'or p.name.endswith(('.in','.jsonl','.start.json')))]if(G/'production1021').exists()else[]
  saved_manifest=G/'RESUME_1021_INPUTS1082.json';write(saved_manifest,dict(files=saved,completed_call_count=menu['calls']if menu else 0))
  req['continuation_manifest']=pin(saved_manifest);req['hashes'][str(saved_manifest.relative_to(ROOT))]=sha(saved_manifest);req['required_ignored_inputs']=[pin(saved_manifest)];path=R/'REQUEST_DRAFT_1021_RESUME1082_READY.json';write(path,req)
  items.append(dict(id='1021_BLK4_A27_REMAINDER',request=pin(path),readiness='READY'if(R/'CONTROLS1082.json').exists()else'FAILED_CONTROL_OR_UNRUN',remaining_calls=req['remaining_calls'],resume=menu['resume']if menu else dict(rank=639),native_cap_two_worker_hours=req['remaining_calls']*60/7200))
 eye=read(R/'EYE1082_M69-09.json')if(R/'EYE1082_M69-09.json').exists()else None
 if eye and eye['label']=='EYE_EMPTY':removed.append(dict(id='M69-09_SUFFIX',verdict='EYE_EMPTY',covered=[0,2**32]))
 else:items.append(dict(id='M69-09_SUFFIX',readiness='PARTIAL_REQUIRES_CONTINUATION_PACKAGE',remaining_range=eye['resume_range']if eye else[3690266624,2**32],receipt=pin(R/'EYE1082_M69-09.json')if eye else None))
 request=R/'REQUEST_DRAFT_1082_READY.json'
 if request.exists():
  d=read(request);items.append(dict(id='M69_03_10_04_PACKAGE',request=pin(request),readiness='READY_UNSUBMITTED',machines=d['selected_machines'],two_worker_hours=read(R/'PRICE1082.json')['selected_two_worker_hours']))
  for id in d['remaining_machines']:items.append(dict(id=id,readiness='GATED_REMAINDER_AFTER44H_BOUNDARY',request=old['items'][2]['request'],retained_test_prefix=[0,2**22],remaining_range=[2**22,2**32],retained_coverage=pin(R/'RECOUNT_LONGJOB1082.json')))
 tail=copy.deepcopy(old['items'][-1]);prefix=read(TP/'REQUEST_DRAFT_1078_READY.json');tail.update(id='1059_ENGLISH_KALEVALA_TAIL_PREFIX',full_tail_two_worker_hours=tail['two_worker_hours'],two_worker_hours=prefix['two_worker_hours'],bootstrap95=prefix['two_worker_hours_bootstrap95'],rank_range_inclusive=prefix['real_rank_range_inclusive'],next_unrequested_rank=prefix['resume_next_rank']);items.append(tail)
 for i,x in enumerate(items,1):x['priority']=i
 write(R/'JOBQUEUE1082.json',dict(status='RANKED_UNSUBMITTED',as_of_utc=dt.datetime.now(dt.timezone.utc).isoformat(),previous=pin(TP/'JOBQUEUE1078.json'),completed_removed=removed,items=items,submission='Only exact terminal1009 status, pinned independent collection with no key/rate lead, tested top entry and rechecked pins permit REQUEST.',collector=old['collector']))
 print(canon(dict(items=[x['id']for x in items],removed=removed)))
if __name__=='__main__':main()
