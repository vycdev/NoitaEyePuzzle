import sys;sys.dont_write_bytecode=True
"""One serial persistent puzzle worker with blocking per-call IO/watchdog."""
from lg1013_run import *
import select
class Batch:
 def __init__(self,A,N=83):
  self.A=A;self.N=N;self.before=resource.getrusage(resource.RUSAGE_CHILDREN);self.start=time.monotonic();self.closed=False
  self.p=subprocess.Popen([str(G/'batch_engine'),str(G/f'A{A}_N{N}.actions'),str(G/f'models/A{A}_order5.bin')if A in[27,30]else'-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
 def solve(self,name,p,arm):
  assert p['a']==self.A and p['n']==self.N;p=dict(p);p['variant']=arm
  ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';assert not ip.exists()and not op.exists();ip.write_text(encode995(p));start=time.monotonic();deadline=start+p['cap']+30;self.p.stdin.write(ip.read_text());self.p.stdin.flush();rows=[]
  with op.open('w')as f:
   while True:
    # readline may already have a buffered following summary after a witness.
    # The native worker always terminates a call within the frozen cap; select
    # waits only for the first line, then readline consumes its short output.
    if not rows and not select.select([self.p.stdout],[],[],max(.001,deadline-time.monotonic()))[0]:raise TimeoutError(name)
    line=self.p.stdout.readline()
    if not line:raise RuntimeError((name,self.p.poll(),self.p.stderr.read()))
    f.write(line);r=json.loads(line);rows.append(r)
    if r['type']=='summary':break
  s=rows[-1];s.update(name=name,arm=arm,wall_seconds=time.monotonic()-start,cpu_seconds=0,cpu_attribution='Persistent child CPU is recorded on close, not attributable per call.',input_sha256=sha(ip),output_sha256=sha(op),cap=p['cap'],persistent_worker=True)
  with(G/'CALLS1013.jsonl').open('a')as f:f.write(canon(s)+'\n')
  print(name,s['status'],s['keys'],s['nodes'],round(s['wall_seconds'],4),flush=True);return rows[:-1],s
 def close(self):
  if self.closed:return
  self.closed=True;self.p.stdin.close()
  try:self.p.wait(timeout=15)
  finally:
   if self.p.poll()is None:self.p.terminate();self.p.wait(timeout=10)
  assert self.p.returncode==0,self.p.stderr.read()
  after=resource.getrusage(resource.RUSAGE_CHILDREN)
  with(G/'BATCH_PROCESSES1013.jsonl').open('a')as f:f.write(canon(dict(A=self.A,N=self.N,wall_seconds=time.monotonic()-self.start,cpu_seconds=after.ru_utime+after.ru_stime-self.before.ru_utime-self.before.ru_stime))+'\n')
 def __enter__(self):return self
 def __exit__(self,*args):self.close()

def controls():
 clock('batch_controls_begin');summaries=[];rows=[]
 with Batch(2,7)as b:
  for i in range(12):
   p=packet995(G/f'inputs/control_lds_tiny{i}.in');got,s=b.solve(f'control_batch_tiny{i}',p,1);summaries.append(s);old=[json.loads(z)for z in(G/f'outputs/control_lds_tiny{i}.jsonl').read_text().splitlines()][:-1]
   signature=lambda rr:{(tuple(h['keyword']),tuple(h['q']))for h in rr if h['type']=='witness'}
   assert signature(got)==signature(old)and s['status']in['EMPTY','EXHAUSTIVE'];rows.append(dict(case=i,keys=len(got),same_complete_set=True))
 for A,indices in [(27,[0,2]),(30,[1,3])]:
  with Batch(A)as b:
   for i in indices:
    p=packet995(G/f'inputs/control_whole_a1_p{i}.in');got,s=b.solve(f'control_batch_whole{i}',p,1);summaries.append(s);ans=read(G/f'answers/control{i}.json');assert any(verify(w,p)==ans['text']for w in got)
 seal('BATCH_CONTROLS_SEAL1013.json',summaries);write(R/'BATCH_CONTROLS1013.json',dict(status='PASS',reduced=rows,whole_text=4,scope='Same complete key sets and physical whole-text recoveries across repeated calls in one process. Native search bodies are unchanged.'))
 clock('batch_controls_complete')
if __name__=='__main__':controls()
