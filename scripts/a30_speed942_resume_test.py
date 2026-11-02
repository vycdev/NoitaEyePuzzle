"""Own-child interrupt/resume and uninterrupted exact-set comparison; one worker."""
from a30_speed942_common import *
import signal,importlib
import a30_speed942_longjob as job
from a30_speed942_native import Engine,signature

def fixture(rule,base):
 # The complete384-key controlled domain is partitioned into384single-key ranges.
 e=Engine();rng=random.Random(942990000+RULES.index(rule));pt=[[rng.randrange(2)for _ in range(n)]for n in L];k=dict(A=30,w=[0,1,0,1,1,0],mul=2,off=1);ct=encode(pt,e.expanded(k,rule));labels=[[r,m,o]for r in range(720)for m in [1,2]for o in range(3)];ip=base/'inputs/control.json';ap=base/'answers/control.json';job.save(ip,dict(A=30,ciphertext=ct,labels=labels));job.save(ap,dict(kind='PLANT',key=k,plaintext=pt));manifest=dict(engine_dylib_sha256=sha(G/'engine.dylib'),rule=rule,A=30,domain=2,fixed=[-1]*6,chunk_words=1,wall_cap_seconds=300,workers=1,rows=[dict(case='control',kind='PLANT',input='inputs/control.json',input_sha256=sha(ip),answer='answers/control.json',answer_sha256=sha(ap),total_words=384)]);job.save(base/'MANIFEST.json',manifest)
def child(rule,path,stop_after,pause_first=False):
 # Finite synthetic test only: pause after the first durable seal so SIGTERM
 # demonstrably precedes completion even on fast hardware. No numerical spin.
 original=job.save;paused=False
 def test_save(p,obj):
  nonlocal paused
  original(p,obj)
  if pause_first and not paused and str(p).endswith('.seal.json'):
   paused=True;time.sleep(.5)
 job.save=test_save
 try:return job.run(rule,Path(path),workers=1,stop_after=stop_after,skip_pins=True)
 finally:job.save=original
def run():
 clock('resume_test_before');t=time.monotonic();rows=[]
 try:
  for rule in RULES:
   if read(R/'ENGINE_EQUIVALENCE.json')['rules'][rule]['label']!='PASS':continue
   base=G/f'resume_test_final/{rule}';fixture(rule,base)
   # Stop after at least one durable chunk via SIGTERM to our own child only.
   code='import sys;sys.path.insert(0,"scripts");from a30_speed942_resume_test import child;child(sys.argv[1],sys.argv[2],0,True)'
   logfile=base/'child.log'
   with logfile.open('w')as out:
    process=subprocess.Popen([sys.executable,'-B','-c',code,rule,str(base)],stdout=out,stderr=out)
    deadline=time.monotonic()+30
    while not list((base/'chunks').glob('*/*.json'))and process.poll()is None and time.monotonic()<deadline:time.sleep(.2)
    before={str(p.relative_to(base)):sha(p)for p in(base/'chunks').glob('*/*.json')if not p.name.endswith('.seal.json')};assert before,'NO_DURABLE_CHUNK';process.send_signal(signal.SIGTERM);process.wait(timeout=30);assert process.returncode==0
   durable={str(p.relative_to(base)):sha(p)for p in(base/'chunks').glob('*/*.json')if not p.name.endswith('.seal.json')};result=child(rule,str(base),0)
   assert all(sha(base/p)==h for p,h in durable.items());assert result['label']=='OUTPUTS_SEALED'and 0<len(durable)<384 and result['new_chunks']>0;sealed=read(base/'outputs/control.json');inp=read(base/'inputs/control.json');full=Engine().search(inp,rule,[-1]*6,domain=2)
   assert signature(sealed['hits'])==signature(full['hits']);check=job.collect(rule,base,test=True);assert check['grades'][0]['pass_record']
   rows.append(dict(rule=rule,label='PASS',own_child_sigterm=True,first_checkpoint_chunks=len(before),durable_before_resume=len(durable),reused_unchanged=len(durable),new_chunks=result['new_chunks'],total_chunks=384,accepted=len(sealed['hits']),uninterrupted_same_set=True,independent_collector=True))
  write(R/'RESUME_TEST.json',dict(rows=rows,numerical_workers=1,other_processes_touched=False))
 finally:charge('resume_test',time.monotonic()-t);clock('resume_test_checkpoint',machine_seconds=used())
if __name__=='__main__':run()
