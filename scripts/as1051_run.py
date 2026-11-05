"""One numerical worker; serialized, authenticated puzzle search calls."""
from as1051_common import *
class Worker:
 def __init__(self,A=27,N=83,prior=None,binary=None):
  self.A=A;self.N=N;self.prior=prior;self.binary=Path(binary or G/'engine')
 def solve(self,name,p,arm):
  p=dict(p,variant=arm);ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';err=G/f'outputs/{name}.err'
  assert not op.exists(),('no retries',name);ip.write_text(encode995(p))
  args=[str(self.binary),str(G/f'tables/A{self.A}_N{self.N}.actions'),str(G/'tables/A27_order5.bin')if self.A==27 else'-']
  if self.prior is not None:args.append(str(self.prior))
  start=time.monotonic()
  with ip.open()as fi,op.open('w')as fo,err.open('w')as fe:subprocess.run(args,stdin=fi,stdout=fo,stderr=fe,check=True,timeout=p['cap']+30)
  rows=[json.loads(z)for z in op.read_text().splitlines()];summary=rows[-1];assert summary['type']=='summary'
  record=dict(name=name,arm=arm,input=pin(ip),output=pin(op),stderr=pin(err),seconds=time.monotonic()-start,cap=p['cap'],summary=summary,prior=pin(self.prior)if self.prior else None,binary=pin(self.binary))
  with (G/'CALLS1051.jsonl').open('a')as f:f.write(canon(record)+'\n')
  print(name,summary['status'],summary['keys'],round(record['seconds'],3),flush=True)
  return rows,record
def portfolio(name,p,arm,C=300):
 prior=G/f'inputs/{name.split("__")[0]}_order.txt'if arm=='RXR'else None
 worker=Worker(p['a'],p['n'],prior=prior);stages=[];p=dict(p,limit=1,cap=C/5)
 rows,s=worker.solve(name+'_anneal',p,2 if arm=='P1'else 6);stages.append(s);hs=[h for h in rows if h['type']=='witness']
 if hs:return hs,stages,hs[0]['seconds_at_emit']
 if s['summary']['status']=='EMPTY':return [],stages,None
 p['cap']=4*C/5;rows,t=worker.solve(name+'_lds',p,1);stages.append(t);hs=[h for h in rows if h['type']=='witness']
 return hs,stages,s['summary']['seconds']+hs[0]['seconds_at_emit']if hs else None
def verify(h,p):
 text,ct=physical(p['n'],p['a'],h['keyword'],h['q'],ct=p['ct']);assert ct==p['ct'];assert physical(p['n'],p['a'],h['keyword'],h['q'],text=text)[1]==ct
 assert all(t[:len(c)]==c for t,c in zip(text,p['cr']));return text
