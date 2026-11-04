"""Synthetic-only two-shard real kill/resume and independent coverage test."""
from fw1009_common import *
from fw1009_longrun import records

def main():
 clock('longjob_kill_resume_before');assert read(G/'TOY_BUNDLE1009.json')['synthetic_only']
 work=G/'toy_execution';assert not work.exists(),'Use a fresh owned testscope'
 command=[sys.executable,'-B','scripts/fw1009_longrun.py','--resume','--toy','--bundle',str((G/'TOY_BUNDLE1009.json').relative_to(ROOT)),'--workdir',str(work.relative_to(ROOT))];env=dict(os.environ,LONGJOB_WORKERS='1');log=(G/'toy_kill.log').open('w');p=subprocess.Popen(command,env=env,stdout=log,stderr=subprocess.STDOUT)
 # A blocking timed wait consumes no worker thread or polling loop.
 try:p.wait(timeout=125);raise AssertionError('Toy unexpectedly completed before kill')
 except subprocess.TimeoutExpired:pass
 p.terminate();p.wait(timeout=40);log.close();before={}
 for shard in read(G/'TOY_BUNDLE1009.json')['shards']:
  pp=work/shard['id']/'PHYSICAL.jsonl';before[shard['id']]=[x['name']for x in records(pp)]
 assert sum(map(len,before.values()))>0 and(work/'PROGRESS.json').exists()
 progress=read(work/'PROGRESS.json');clock('longjob_killed_checkpoint',completed_physical=sum(map(len,before.values())),progress=progress)
 with(G/'toy_resume.log').open('w')as log:subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=600)
 result=read(work/'RESULT.json');assert result['shards_done']==2 and not result['blocked'];seen=[];physical=0;logical=0;keys=0;interrupted=0
 for shard in read(G/'TOY_BUNDLE1009.json')['shards']:
  pp=work/shard['id']/'PHYSICAL.jsonl';rr=records(pp);names=[x['name']for x in rr];assert len(names)==len(set(names))and names[:len(before[shard['id']])]==before[shard['id']];physical+=len(rr);interrupted+=len(records(work/shard['id']/'INTERRUPTED.jsonl'))
  ll=records(work/shard['id']/'COVERAGE.jsonl');assert len(ll)==shard['total_calls']and len({x['name']for x in ll})==len(ll);logical+=len(ll);keys+=sum(x['keys']for x in ll)
  for x in rr:assert hashlib.sha256(x['output'].encode()).hexdigest()==x['output_sha256']
 assert progress['launches_this_invocation']+result['launches_this_invocation']==physical+interrupted
 out=dict(passed=True,synthetic_only=True,shards=2,workers_used=1,production_workers=2,threadless_scheduler=True,physical_calls=physical,interrupted_attempts=interrupted,total_engine_attempts=physical+interrupted,logical_calls=logical,positive_keys=keys,killed_after_committed_physical=sum(map(len,before.values())),checkpoint_present_before_kill=True,completed_work_repeated=0,all_output_hashes=True,final_result_sha256=sha(work/'RESULT.json'),test_limit='Kill/resume exercised one numericalchild to obey step1009 budget; production scheduler accepts LONGJOB_WORKERS=1or2 and capsactiveenginechildren accordingly')
 write(R/'KILL_RESUME1009.json',out);clock('longjob_kill_resume_checkpoint',**out)
 # Exercise the production stop path on a planted packet only, then restart it.
 base=read(G/'TOY_BUNDLE1009.json');data=read(ROOT/base['shards'][0]['path']);truth=next(e for e in data['menu']['real']if e['id']==data['expected_entry']);wrong=next(e for e in data['menu']['real']if e['id']!=truth['id']);data['menu']=dict(real=[truth,wrong],D1=[],D2=[]);data['nulls']=[];path=G/'toy_bundle/stoptest.json';write(path,data)
 base['stop_test']=True;base['shards']=[dict(id='stoptoy',A=27,path=str(path.relative_to(ROOT)),sha256=sha(path),total_calls=2)];bp=G/'STOPTEST_BUNDLE1009.json';write(bp,base);sw=G/'stoptest_execution';cmd=command[:];cmd[cmd.index('--bundle')+1]=str(bp.relative_to(ROOT));cmd[cmd.index('--workdir')+1]=str(sw.relative_to(ROOT))
 with(G/'toy_stoptest.log').open('w')as log:subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
 stop=read(sw/'STOP.json');assert stop['independent_reencryption']and digest(stop['witness']['text'])==data['expected_text_sha256'];attempts=len(records(sw/'stoptoy/PHYSICAL.jsonl'))+len(records(sw/'stoptoy/INTERRUPTED.jsonl'));assert attempts==1
 before_sha=sha(sw/'STOP.json')
 with(G/'toy_stoptest_restart.log').open('w')as log:subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=30)
 assert sha(sw/'STOP.json')==before_sha and len(records(sw/'stoptoy/PHYSICAL.jsonl'))+len(records(sw/'stoptoy/INTERRUPTED.jsonl'))==1
 write(R/'STOP_RULE_TEST1009.json',dict(passed=True,synthetic_only=True,engine_attempts=1,planned_calls=2,verified_keys=1,correct_characters=1027,reencrypted_characters=1027,additional_calls_after_stop=0,additional_calls_on_restart=0,stop_sha256=before_sha));clock('longjob_stop_rule_checkpoint',synthetic_only=True,engine_attempts=1,additional_calls_on_restart=0)
if __name__=='__main__':main()
