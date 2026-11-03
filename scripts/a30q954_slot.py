"""Offline942 slot host; only path/progress delivery changes, no scientific edits."""
from a30q954_run import job,c,G,R,ROOT,checkfreeze,read,write,sha
import os,sys,argparse,datetime,time,signal,subprocess,random
TOP=R/'generated'
original_save=job.save
def mirrored(path,obj):
 original_save(path,obj)
 if str(path).endswith('PROGRESS.json')and Path(path)!=TOP/'PROGRESS.json':original_save(TOP/'PROGRESS.json',dict(checkpoint_path=str(Path(path).relative_to(TOP)),checkpoint=obj))
from pathlib import Path
job.save=mirrored
def execute(rule):
 for p,h in read(R/f'SLOT_FREEZE_{rule}.json')['files'].items():assert sha(ROOT/p)==h,('SLOT_HOST_PIN',p)
 checkfreeze(rule);job.verify(rule);base=G/f'gate_{rule}'
 if not(base/'MANIFEST.json').exists():job.prepare(rule,base)
 z=job.run(rule,base,max(1,min(2,int(os.environ.get('LONGJOB_WORKERS','2')))))
 if z['label']=='OUTPUTS_SEALED':z=job.collect(rule,base)
 original_save(TOP/'RESULT.json',z);print(c.canon(z),flush=True)
def fixture(rule,base):
 e=job.Engine();rng=random.Random(954990000+c.RULES.index(rule));pt=[[rng.randrange(2)for _ in range(n)]for n in c.L];k=dict(A=30,w=[0,1,0,1,1,0],mul=2,off=1);ct=c.encode(pt,e.expanded(k,rule));labels=[[r,m,o]for r in range(720)for m in[1,2]for o in range(3)]
 ip=base/'inputs/control.json';ap=base/'answers/control.json';job.save(ip,dict(A=30,ciphertext=ct,labels=labels));job.save(ap,dict(kind='PLANT',key=k,plaintext=pt));job.save(base/'MANIFEST.json',dict(engine_dylib_sha256=sha(G/'engine.dylib'),rule=rule,A=30,domain=2,fixed=[-1]*6,chunk_words=1,wall_cap_seconds=300,workers=1,rows=[dict(case='control',kind='PLANT',input='inputs/control.json',input_sha256=sha(ip),answer='answers/control.json',answer_sha256=sha(ap),total_words=384)]))
def test_child(rule,base):
 paused=False
 def pausing(path,obj):
  nonlocal paused
  mirrored(path,obj)
  if str(path).endswith('.seal.json')and not paused:paused=True;time.sleep(1)
 job.save=pausing;job.run(rule,base,1,skip_pins=True)
def test(rule):
 from a30q954_common import charge,clock
 from a30_speed942_native import signature
 clock('slot_host_test_before');t=time.monotonic();base=TOP/f'slot_host_test/{rule}';assert not base.exists();fixture(rule,base)
 with(base/'child.log').open('w')as out:
  child=subprocess.Popen([sys.executable,'-B',str(ROOT/'scripts/a30q954_slot.py'),'--rule',rule,'--test-child',str(base)],stdout=out,stderr=out)
  deadline=time.monotonic()+30
  while not list((base/'chunks').glob('*/*.seal.json'))and child.poll()is None and time.monotonic()<deadline:time.sleep(.2)
  durable={str(p.relative_to(base)):sha(p)for p in(base/'chunks').glob('*/*.json')if not p.name.endswith('.seal.json')};assert durable
  child.send_signal(signal.SIGTERM);child.wait(timeout=30);assert child.returncode==0
 before={str(p.relative_to(base)):sha(p)for p in(base/'chunks').glob('*/*.json')if not p.name.endswith('.seal.json')}
 z=job.run(rule,base,1,skip_pins=True);assert z['label']=='OUTPUTS_SEALED'and 0<len(before)<384
 assert all(sha(base/p)==h for p,h in before.items())
 sealed=read(base/'outputs/control.json');full=job.Engine().search(read(base/'inputs/control.json'),rule,[-1]*6,domain=2);assert signature(sealed['hits'])==signature(full['hits']);cert=job.collect(rule,base,test=True);assert cert['grades'][0]['pass_record']
 write(R/f'SLOT_HOST_TEST_{rule}.json',dict(label='PASS',own_child_sigterm=True,durable_chunks=len(before),complete_chunks=384,unchanged_reused_chunks=True,independent_collector=True,full_domain_exact_set_matches=True,scientific_original_functions_unchanged=True));charge('slot_host_test',time.monotonic()-t);clock('slot_host_test_checkpoint')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rule',required=True);p.add_argument('--resume',action='store_true');p.add_argument('--test',action='store_true');p.add_argument('--test-child');a=p.parse_args()
 if a.test_child:test_child(a.rule,Path(a.test_child))
 elif a.test:test(a.rule)
 else:execute(a.rule)
