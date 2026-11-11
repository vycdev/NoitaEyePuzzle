"""Task-owned instrumentation of the pinned synthetic puzzle solver."""
from sc1289_common import *
import numpy as np
h=modules()
from tc1245_sat import Cap
Base=h.Horizon
class SolverProxy:
 def __init__(self,s,owner):self.s=s;self.owner=owner
 def __getattr__(self,n):return getattr(self.s,n)
 def solve_limited(self,*args,**kw):
  o=self.owner;w=o.w;beg=w.elapsed();before=self.s.accum_stats();ok=self.s.solve_limited(*args,**kw);after=self.s.accum_stats()
  row=dict(depth=o.layers[-1]['depth'] if o.layers else 0,started=beg,finished=w.elapsed(),seconds=w.elapsed()-beg,status='SAT' if ok else ('UNSAT' if ok is False else 'UNKNOWN'),stats_before=before,stats_after=after,clauses=w.nc,solver_clauses=self.s.nof_clauses(),retractions=len(o.released),assumptions=len(kw.get('assumptions',[])),stats={k:after[k]-before.get(k,0) for k in after},refinements=w.expansions,products=w.products)
  with Path(str(o.output)+'.sat.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
  return ok
class Instrumented(Base):
 def __init__(self,p,output):
  super().__init__(p,output);self.w.s=SolverProxy(self.w.s,self)
 def snapshot_assumptions(self,T,q,depth,Q=None,P=None):
  super().snapshot_assumptions(T,q,depth,Q,P)
  qs=queries([r[:depth] for r in self.p['crib']],T)
  entry=self.layers[-1];previous=max([z['depth'] for z in self.layers[:-1] if z.get('complete')]+[0])
  old=collections.Counter(x for row in self.p['crib'] for x in row[:previous]);new=collections.Counter(x for row in self.p['crib'] for x in row[previous:depth]);seen=collections.Counter(x for row in self.p['crib'] for x in row[:max(0,depth-1)])
  entry.update(new_letter_occurrences=dict(new),first_constrained_moves=sorted(set(seen)-set(x for row in self.p['crib'] for x in row[:max(0,previous-1)])),queried_rows={str(j):sorted(v) for j,v in qs.items()},unread_rows=sum(self.w.n-len(qs[j]) for j in range(self.w.a) if j not in self.w.literal_T))
  write(str(self.output)+'.layers.json',dict(layers=self.layers,released=self.released))
def queries(texts,T):
 qs=collections.defaultdict(set);n=len(T[0]);rs=h.model.banks(n,len(T))
 for text in texts:
  for t,j in enumerate(text):
   site=rs[j]
   for x in reversed(text[:t]):qs[x].add(site);site=(T[x][site]+1)%n
 return qs
h.Horizon=Instrumented

def anchored():
 import nh1266_soft as soft
 original=soft.anchors
 def anchors(p):
  mask,pins,conflicts=original(p)
  for g,v in p.get('fixed_names',{}).items():
   g=int(g)
   if (g in pins and pins[g]!=v) or any(y!=g and x==v for y,x in pins.items()):conflicts.append([g,v])
   pins[g]=v
  mask[:]=1
  for g,v in pins.items():mask[g,:]=0;mask[:,v]=0;mask[g,v]=1
  return mask,pins,conflicts
 soft.anchors=anchors

def roundtrips(p,output):
 rows=[]
 for i in range(3):
  os.environ['TC1245_CASE_STARTED_MONO']=str(time.monotonic())
  pp,a=h.plant('FI' if i==2 else 'EN',1285000000100+i,26,30,'T','pilot')
  pp.update(fixed_q=a['q'],fixed_actions={str(j):v for j,v in enumerate(a['T'])})
  out=h.solve(pp,str(output)+'.'+str(i));assert out['keys'];h.model.verify(pp,out['keys'][0]);rows.append(dict(status=out['status'],characters=1027))
 out=dict(status='PASS',keys=[],rows=rows);write(output,out);return out
if __name__=='__main__':
 mode,ip,op=sys.argv[1:];p=read(ip)
 if mode=='roundtrips':out=roundtrips(p,op)
 elif mode=='baseline':anchored();out=h.solve(p,op)
 else:raise ValueError(mode)
 print(out['status'],flush=True)
