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
  req['hashes'].update({p['path']:p['sha256']for p in saved});req['required_ignored_inputs']=saved;path=R/'REQUEST_DRAFT_1021_RESUME1082_READY.json';write(path,req)
  items.append(dict(id='1021_BLK4_A27_REMAINDER',request=pin(path),readiness='READY'if(R/'CONTROLS1082.json').exists()else'FAILED_CONTROL_OR_UNRUN',remaining_calls=req['remaining_calls'],resume=menu['resume']if menu else dict(rank=639),native_cap_two_worker_hours=req['remaining_calls']*60/7200))
 eye=read(R/'EYE1082_M69-09.json')if(R/'EYE1082_M69-09.json').exists()else None
 if eye and eye['label']=='EYE_EMPTY':removed.append(dict(id='M69-09_SUFFIX',verdict='EYE_EMPTY',covered=[0,2**32]))
 else:items.append(dict(id='M69-09_SUFFIX',readiness='PARTIAL_REQUIRES_CONTINUATION_PACKAGE',remaining_range=eye['resume_range']if eye else[3690266624,2**32],receipt=pin(R/'EYE1082_M69-09.json')if eye else None))
 request=R/'REQUEST_DRAFT_1082_READY.json'
 if request.exists():
  d=read(request);items.append(dict(id='M69_03_10_04_PACKAGE',request=pin(request),readiness='READY_UNSUBMITTED',machines=d['selected_machines'],two_worker_hours=read(R/'PRICE1082.json')['selected_two_worker_hours']))
  for id in d['remaining_machines']:items.append(dict(id=id,readiness='GATED_REMAINDER_AFTER44H_BOUNDARY',request=old['items'][2]['request']))
 tail=copy.deepcopy(old['items'][-1]);tail['id']='1059_ENGLISH_KALEVALA_TAIL_PREFIX';items.append(tail)
 for i,x in enumerate(items,1):x['priority']=i
 write(R/'JOBQUEUE1082.json',dict(status='RANKED_UNSUBMITTED',as_of_utc=dt.datetime.now(dt.timezone.utc).isoformat(),previous=pin(TP/'JOBQUEUE1078.json'),completed_removed=removed,items=items,submission='Only exact terminal1009 status, pinned independent collection with no key/rate lead, tested top entry and rechecked pins permit REQUEST.',collector=old['collector']))
 print(canon(dict(items=[x['id']for x in items],removed=removed)))
if __name__=='__main__':main()
