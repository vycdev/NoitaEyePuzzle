"""Own-child SIGTERM/resume through actual coordinator; full-width one-label engineering fixtures only."""
from a27_speed946_common import *
import signal
import a27_speed946_longjob as job
from a27_speed946_native import Engine,signature

def fixture(rule,base,acceptance):
 e=Engine();rng=random.Random(946990000+RULES.index(rule));pt=[[rng.randrange(27)for _ in range(n)]for n in L]
 if acceptance=='V3':pt=read(G/'historical/boundary.json')['plaintext']
 k=dict(A=27,w=[0,1,0,1,1,0],mul=2,off=1);ct=encode(pt,e.expanded(k,rule));route=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k['w'][j],j))));labels=[[route,k['mul'],k['off']]];ip=base/'inputs/control.json';ap=base/'answers/control.json';job.save(ip,dict(A=27,ciphertext=ct,labels=labels));job.save(ap,dict(kind='PLANT',key=k,plaintext=pt));manifest=dict(engine_dylib_sha256=sha(G/'engine.dylib'),rule=rule,A=27,domain=27,fixed=[-1]*6,acceptance=acceptance,partition='keyword01',partitions=729,chunk_cap_seconds=1200,wall_cap_seconds=300,workers=1,rows=[dict(case='control',kind='PLANT',input='inputs/control.json',input_sha256=sha(ip),answer='answers/control.json',answer_sha256=sha(ap),total_words=__import__('a27_speed946_native').words(27,labels,[-1]*6))]);job.save(base/'MANIFEST.json',manifest)
def child(rule,path,pause_first=False):
 original=job.save;paused=False
 def test_save(p,obj):
  nonlocal paused
  original(p,obj)
  if pause_first and not paused and str(p).endswith('.seal.json'):paused=True;time.sleep(.5)
 job.save=test_save
 try:return job.run(rule,Path(path),workers=1,skip_pins=True)
 finally:job.save=original

def run():
 rows=[]
 for rule in RULES:
  if not(R/f'GATE_CONFIG_{rule}.json').exists():continue
  clock('stage4_resume_'+rule);acceptance=read(R/f'GATE_CONFIG_{rule}.json')['acceptance'];base=G/f'resume_test/{rule}';fixture(rule,base,acceptance)
  code='import sys;sys.path.insert(0,"scripts");from a27_speed946_resume_test import child;child(sys.argv[1],sys.argv[2],True)'
  with(base/'child.log').open('w')as out:
   proc=subprocess.Popen([sys.executable,'-B','-c',code,rule,str(base)],stdout=out,stderr=out);deadline=time.monotonic()+30
   while not list((base/'chunks').glob('*/*.seal.json'))and proc.poll()is None and time.monotonic()<deadline:time.sleep(.2)
   before={str(p.relative_to(base)):sha(p)for p in(base/'chunks').glob('*/*.json')if not p.name.endswith('.seal.json')};assert before,'NO_DURABLE_CHUNK';proc.send_signal(signal.SIGTERM);proc.wait(timeout=30);assert proc.returncode==0,(base/'child.log').read_text()
  durable={str(p.relative_to(base)):sha(p)for p in(base/'chunks').glob('*/*.json')if not p.name.endswith('.seal.json')};result=child(rule,str(base));assert all(sha(base/p)==h for p,h in durable.items());assert result['label']=='OUTPUTS_SEALED'and 0<len(durable)<729 and result['new_chunks']>0
  out=read(base/'outputs/control.json');inp=read(base/'inputs/control.json');full=Engine().search(inp,rule,[-1]*6,domain=27)
  if acceptance=='V3':
   from a27_speed946_readability import features_v3,accepts_v3,RULE
   full['hits']=[h for h in full['hits']if accepts_v3(features_v3(h['plaintext'],27),RULE,27)]
  assert signature(out['hits'])==signature(full['hits']);check=job.collect(rule,base,test=True);assert check['grades'][0]['pass_record']
  # Mutating a finished output must be rejected by the independent seal audit.
  op=base/'outputs/control.json';saved=op.read_bytes();bad=json.loads(saved);bad['accepted_count']+=1;job.save(op,bad);caught=False
  try:job.collect(rule,base,test=True)
  except AssertionError:caught=True
  finally:op.write_bytes(saved)
  assert caught
  rows.append(dict(rule=rule,label='PASS',own_child_SIGTERM=True,first_durable_chunks=len(before),reused_unchanged=len(durable),new_chunks=result['new_chunks'],total_chunks=729,exact_uninterrupted_set=True,independent_collector=True,output_mutation_caught=True,acceptance=acceptance,owner_gate_credit=False))
  write(R/'RESUME_TEST.json',dict(rows=rows,numerical_workers=1,gate_cases_generated=False,other_processes_touched=False))
if __name__=='__main__':stage('stage4_resume_tests',run)
