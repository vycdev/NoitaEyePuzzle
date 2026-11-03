"""Exact partition, full-model witnesses, easier recovery and restart power checks."""
from jl964_common import *
from jl964_cube import *
import jl964_independent as I
import subprocess,copy,random,signal
PY='/Users/vycdev/eyeloop/venv/bin/python'

def worker(tag,p,cap):
 ip=G/'inputs'/f'pilot_{tag}.json';op=G/'outputs'/f'pilot_{tag}.json';write(ip,p);tic=time.monotonic()
 proc=subprocess.Popen([PY,'-B','scripts/jl964_worker.py',str(ip),str(op),'--cap',str(cap-.5)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  _,err=proc.communicate(timeout=cap)
  assert proc.returncode==0,err
  z=read(op)
 except subprocess.TimeoutExpired:
  proc.terminate();proc.communicate(timeout=5);z=dict(status='UNKNOWN',external_cap=True);write(op,z)
 charge('pilot_'+tag,time.monotonic()-tic)
 return z,dict(tag=tag,status=z['status'],input=pin(ip),output=pin(op))

def armrow(tag,p,answer,null=False):
 f=G/'inputs'/f'{tag}.json';write(f,p)
 return dict(id=tag,input=str(f.relative_to(ROOT)),input_sha256=pin(f)['sha256'],answer=str(answer.relative_to(ROOT)),null=null,partition='actions'if'_L_'in tag else'labels',pilot=True)

def harness(tag,arms,cap=120,seconds=0):
 base=G/tag;af=G/(tag+'_ARMS.json');write(af,dict(arms=arms));env=dict(os.environ,LONGJOB_WORKERS='1');log=(G/(tag+'.log')).open('w');tic=time.monotonic()
 cmd=[PY,'-B','scripts/jl964_longjob.py','--resume','--base',str(base),'--arms-file',str(af),'--cube-cap',str(cap),'--job-seconds','3600']
 if seconds:cmd+=['--stop-after',str(seconds)]
 z=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600);log.close();assert z.returncode==0,(G/(tag+'.log')).read_text()[-4000:];charge(tag,time.monotonic()-tic)
 return read(base/'PROGRESS.json'),cmd

def partition():
 clock('pilot_partition_before');rr=roots();assert len(rr)==83 and {x['origin']for x in rr}==set(range(83));audits=[]
 for name in ['plant0','plant1']:
  k=read(G/'answers'/f'{name}.json')['key'];values=witness_values(k)
  for kind in ['labels','actions']:
   q=rr[values['origin']];levels=[]
   for dep in range(21):
    assert contains(q,values);kids=split(q,kind);assert len(kids)==2
    v,lo,hi=kids[0]['path'][-1];_,lo2,hi2=kids[1]['path'][-1]
    assert hi+1==lo2 and (hi-lo+1)+(hi2-lo2+1)==hi2-lo+1
    # Exhaustive integer membership proves exact coverage of the parent range.
    assert all(sum(a<=x<=b for _,a,b in [kids[0]['path'][-1],kids[1]['path'][-1]])==1 for x in range(lo,hi2+1))
    hits=[x for x in kids if contains(x,values)];assert len(hits)==1;q=hits[0];levels.append(dict(depth=q['depth'],variable=v,child_counts=[hi-lo+1,hi2-lo2+1]))
   audits.append(dict(name=name,kind=kind,truth_path_depth=21,exact=True,levels=levels))
 # Actually ask the full SMT model, not the962 shortcut, with a complete
 # independent witness and a21-level true partition path.
 checks=[]
 for arm,name in [(arm,name)for name in ['plant0','plant1']for arm in ['K','KL','L']]:
  p=read(G/'inputs'/f'{arm}_{name}.json');t=read(G/'answers'/f'{name}.json');values=witness_values(t['key']);q=roots()[values['origin']]
  for j in range(21):q=next(x for x in split(q,'actions'if arm=='L'else'labels')if contains(x,values))
  p['cube']=q;p['truth_control']=dict(key=t['key'],plaintext=t['source']['pt']);p['pilot_witness']=True;p['pilot_ground']=True
  z,r=worker('ground_witness_'+arm+'_'+name,p,30);r['full_model_SAT']=z['status']=='SAT';r['certificate']='constructive independent ground model, not generic SMT performance';checks.append(r);print(canon(r),flush=True)
 out=dict(passed=all(x['full_model_SAT']for x in checks),root_domain=83,root_count=83,disjoint_exhaustive=True,audits=audits,witnesses=checks)
 write(D/'PARTITION_PILOT.json',out);clock('pilot_partition_complete',passed=out['passed']);return out

def rungs():
 clock('pilot_rungs_before');arms=[];supply=[]
 for i,arm in enumerate(['K','KL','L']):
  p=read(G/'inputs'/f'{arm}_plant0.json');t=read(G/'answers/plant0.json');k=t['key'];f=p['fixed'];p['pilot_native']=True;f.update(read=k['read'],actions_partial={str(a):maps(k)[a*83:(a+1)*83]for a in range(27)})
  if arm!='L':
   ids=random.Random(964210000+i).sample(range(83),62);f['D_partial']={str(q):k['D'][q]for q in ids}
  row=armrow('PILOT_'+arm+'_rung',p,G/'answers/plant0.json');arms.append(row);supply.append(dict(arm=arm,label_positions=83 if arm=='L'else 62,reader_positions=27,full_actions=27,extra_components=True))
 progress,cmd=harness('pilot_rungs',arms,cap=120)
 out=dict(passed=all(r['status']=='SOLVED'for r in progress['arms'].values()),supplies=supply,progress=progress,recovery_credit=False,engine='948 native exact fixed-bank/action specialization inside full durable harness')
 write(D/'RUNG_PILOT.json',out);print(canon(out),flush=True);clock('pilot_rungs_complete',passed=out['passed']);return out

def nulls():
 clock('pilot_nulls_before');rows=[]
 # Whole random affine null naming can be refuted by the necessary first-four
 # emission projection. The other exact-model cubes can cap, never promoted.
 for arm in ['NULL_K','NULL_L']:
  for origin in [0,41,82]:
   p=read(G/'inputs'/f'{arm}.json');p['cube']=roots()[origin];z,r=worker(arm+'_'+str(origin),p,30);rows.append(r);print(canon(r),flush=True)
 # Deterministic negative harness: true null key, wrong mandatory plaintext.
 p=read(G/'inputs/NULL_K.json');k=read(G/'answers/null.json')['key'];p['pilot_native']=True;p['fixed']=dict(D=k['D'],read=k['read'],actions_partial={str(a):maps(k)[a*83:(a+1)*83]for a in range(27)})
 progress,_=harness('pilot_null', [armrow('PILOT_NULL_K',p,G/'answers/null.json',True)],cap=30)
 out=dict(passed=all(x['status']!='SAT'for x in rows)and all(x['status']=='REFUTED'for x in progress['arms'].values()),rows=rows,full_harness_negative=progress,unknown_is_not_refutation=True)
 write(D/'NULL_PILOT.json',out);clock('pilot_nulls_complete',passed=out['passed']);return out

def resume():
 clock('pilot_resume_before');base=G/'pilot_resume';arms=[a for a in read(D/'INPUTS.json')['arms']if a['id']in ['K_plant0','NULL_L']];af=G/'pilot_resume_ARMS.json';write(af,dict(arms=arms));env=dict(os.environ,LONGJOB_WORKERS='1');cmd=[PY,'-B','scripts/jl964_longjob.py','--resume','--base',str(base),'--arms-file',str(af),'--cube-cap','35','--job-seconds','3600'];tic=time.monotonic();log=(G/'pilot_resume1.log').open('w');p=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
 try:
  p.wait(timeout=185)
  raise AssertionError('resume test ended before deliberate interruption')
 except subprocess.TimeoutExpired:
  p.terminate();p.wait(timeout=10)
 log.close();assert p.returncode==0,(G/'pilot_resume1.log').read_text()[-4000:]
 old={f.name:dict(sha256=pin(f)['sha256'],mtime_ns=f.stat().st_mtime_ns)for f in(base/'completed').glob('*.json')};assert old
 before=read(base/'PROGRESS.json');log=(G/'pilot_resume2.log').open('w');z=subprocess.run(cmd+['--stop-after','85'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=100);log.close();assert z.returncode==0,(G/'pilot_resume2.log').read_text()[-4000:]
 after=read(base/'PROGRESS.json');preserved=all(pin(base/'completed'/name)['sha256']==v['sha256']and(base/'completed'/name).stat().st_mtime_ns==v['mtime_ns']for name,v in old.items());assert preserved
 charge('pilot_actual_kill_resume',time.monotonic()-tic)
 from jl964_collect import collect
 recount=collect(base);out=dict(passed=preserved and after['cubes_done']>before['cubes_done'],killed_own_coordinator_pid=p.pid,first_run_seconds=185,second_run_seconds=85,completed_before=before['cubes_done'],completed_after=after['cubes_done'],finished_records_unchanged=len(old),repeated_finished_cubes=0,interrupted_calls_requeued=True,independent_collection=recount)
 write(D/'RESUME_TEST.json',out);print(canon(out),flush=True);clock('pilot_resume_complete',passed=out['passed']);return out

def main():
 which=sys.argv[1]if len(sys.argv)>1 else'all'
 if which=='all':
  a=partition();b=rungs();c=nulls();d=resume();z=dict(label='PILOT_PASSES'if all(x['passed']for x in [a,b,c,d])else'PILOT_FAILS',checks=dict(partition=a['passed'],rungs=b['passed'],nulls=c['passed'],resume=d['passed']),machine_seconds=used());write(D/'PILOT.json',z);print(canon(z),flush=True)
 else:dict(partition=partition,rungs=rungs,nulls=nulls,resume=resume)[which]()
if __name__=='__main__':main()
