"""TC puzzle solver using persistent chronological SMT deck arrays.

NOVELTY1249 was pushed before this implementation. Rotation is a coordinate
offset; two Store swaps update the whole deck. All emissions precede search.
The shared legal move factorization is old; array-theory deck reasoning is new.
"""
import tc1245_model as model
from tw1249_common import *
import z3,resource
class Limit(Exception):pass
class DeckArrays:
 def __init__(self,p,output):
  self.p=p;self.output=output;self.start=float(os.environ.get('TC1245_CASE_STARTED_MONO',time.monotonic()));self.cap=p['cap'];self.stop=self.cap-min(15,self.cap*.025);self.n=p.get('n',83);self.a=p.get('a',27);self.rs=model.banks(self.n,self.a);self.s=z3.Solver();self.s.set(random_seed=1249,threads=1,max_memory=2048);self.actions=[];self.tparams=[];self.text=[];self.initial=[];self.keys=[];self.observations=0;self.arrays=0;self.stores=0;self.checks=0;self.setup_seconds=None;self.search_seconds=0.;self.stats={};self.last=0
 def elapsed(self):return time.monotonic()-self.start
 def timecheck(self):
  if self.elapsed()>=self.stop:raise Limit('TIME_LIMIT_WITH_OUTPUT_RESERVE')
  if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>3*1024**3:raise Limit('OWN_RSS_3_GIB')
 def progress(self,phase):
  d=dict(phase=phase,seconds=self.elapsed(),construction_seconds=self.setup_seconds,search_seconds=self.search_seconds,activated_observations=self.observations,total_observations=sum(map(len,self.p['ciphertext'])),persistent_deck_arrays=self.arrays,store_updates=self.stores,checks=self.checks,solver=self.stats,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,workers=1)
  if self.output:write(str(self.output)+'.progress.json',d)
  return d
 def add(self,*args):self.s.add(*args)
 def local_legal(self,row,j):
  n=self.n
  return sorted(row)==list(range(n)) and (j!=0 or row==list(range(n))) and model.defect(row) in (0,2) and all((row[r]+1)%n!=self.rs[j] for r in self.rs)
 def setup(self):
  n=self.n;a=self.a;p=self.p;ct=p['ciphertext'];fk=p.get('fixed_key',{});ft=fk.get('T',p.get('fixed_T'));fq=fk.get('q',p.get('fixed_q'));partial={int(k):v for k,v in p.get('fixed_actions',{}).items()}
  if any(y<0 or y>=n for row in ct for y in row):return False
  if any(x==y for row in ct for x,y in zip(row,row[1:])):return False
  if ft is not None and not model.legal(ft,n,a,2):return False
  if fq is not None and sorted(fq)!=list(range(n)):return False
  if any(j<0 or j>=a or (ft is not None and row!=ft[j]) for j,row in partial.items()):return False
  # Active moves have a unique increasing-maximum insertion factorization.
  # T = swap1 o swap2 as a pull map; physical arrays swap1 then swap2.
  for j in range(a):
   self.timecheck();fixed=ft[j] if ft is not None else partial.get(j,list(range(n)) if j==0 else None)
   if fixed is not None:
    if not self.local_legal(fixed,j):return False
    tape=model.canonical_tape(fixed);self.tparams.append(dict(fixed=list(fixed),tape=tape));self.actions.append([z3.IntVal(v) for v in fixed]);continue
   active=z3.Bool('active_'+str(j));u,v,w,z=z3.Ints(f'u_{j} v_{j} w_{j} z_{j}');params=(u,v,w,z)
   self.add(*[z3.And(x>=0,x<n) for x in params]);self.add(z3.Implies(active,z3.And(u<v,w<z,v<z)));self.add(z3.Implies(z3.Not(active),z3.And(*[x==0 for x in params])))
   def swap(x,lo,hi):return z3.If(x==lo,hi,z3.If(x==hi,lo,x))
   values=[z3.If(active,swap(swap(z3.IntVal(i),w,z),u,v),i) for i in range(n)]
   for r in self.rs:self.add(values[r]!=(self.rs[j]-1)%n)
   self.tparams.append(dict(active=active,params=params));self.actions.append(values)
  if fq is not None:self.initial=[z3.IntVal(fq.index(i)) for i in range(n)]
  else:
   self.initial=[z3.Int('initial_card_'+str(i)) for i in range(n)];self.add(*[z3.And(v>=0,v<n) for v in self.initial]);self.add(z3.Distinct(self.initial))
  initial=z3.K(z3.IntSort(),z3.IntVal(0))
  for i,v in enumerate(self.initial):initial=z3.Store(initial,i,v)
  initial=z3.simplify(initial)
  crib=p.get('crib',[])
  for b,row in enumerate(ct):
   text=[]
   for t,y in enumerate(row):
    known=crib[b][t] if b<len(crib) and t<len(crib[b]) else None
    if known is not None:
     if not 0<=known<a:return False
     text.append(known)
    else:
     v=z3.Int(f'letter_{b}_{t}');self.add(v>=0,v<a);text.append(v)
   self.text.append(text)
  for b,t,c,u,l in p.get('copies',[]):
   for off in range(l):self.add(self.text[b][t+off]==self.text[c][u+off])
  for b,row in enumerate(ct):
   state=initial
   for t,y in enumerate(row):
    self.timecheck();letter=self.text[b][t]
    if isinstance(letter,int):reader=self.rs[letter]
    else:
     reader=z3.IntVal(self.rs[-1])
     for j in range(a-2,-1,-1):reader=z3.If(letter==j,self.rs[j],reader)
    self.add(z3.Select(state,(reader+t)%n)==y);self.observations+=1
    def update(j):
     tp=self.tparams[j]
     if 'fixed' in tp:
      out=state
      for u,v in tp['tape']:out=self.swap_array(out,(u+t+1)%n,(v+t+1)%n)
      return out
     u,v,w,z=tp['params'];out=self.swap_array(state,(u+t+1)%n,(v+t+1)%n);out=self.swap_array(out,(w+t+1)%n,(z+t+1)%n)
     return z3.If(tp['active'],out,state)
    if isinstance(letter,int):expr=update(letter)
    else:
     expr=update(a-1)
     for j in range(a-2,-1,-1):expr=z3.If(letter==j,update(j),expr)
    # A named frame prevents recursively copying a long persistent expression.
    if isinstance(letter,int) and 'fixed' in self.tparams[letter] and not self.tparams[letter]['tape']:continue
    nxt=z3.Array(f'deck_{b}_{t+1}',z3.IntSort(),z3.IntSort());self.add(nxt==expr);self.arrays+=1;state=nxt
  self.setup_seconds=self.elapsed();self.progress('all_observations_instantiated');return True
 def swap_array(self,array,u,v):
  self.stores+=2;return z3.Store(z3.Store(array,u,z3.Select(array,v)),v,z3.Select(array,u))
 def candidate(self,m):
  T=[[m.eval(v,model_completion=True).as_long() for v in row] for row in self.actions];deck=[m.eval(v,model_completion=True).as_long() for v in self.initial];q=[deck.index(i) for i in range(self.n)];pt=[[v if isinstance(v,int) else m.eval(v,model_completion=True).as_long() for v in row] for row in self.text]
  return dict(T=T,q=q,plaintext=pt),deck
 def run(self):
  status='CAPPED';reason='TIME_LIMIT';complete=False
  try:
   if not self.setup():status='UNSAT';reason='EXACT_INITIAL_CONTRADICTION';complete=True
   else:
    while True:
     self.timecheck();self.s.set(timeout=max(1,int((self.stop-self.elapsed())*1000)));tick=time.monotonic();result=self.s.check();self.search_seconds+=time.monotonic()-tick;self.checks+=1;st=self.s.statistics();self.stats={k:st.get_key_value(k) for k in st.keys()};self.timecheck()
     if result==z3.unknown:raise Limit('SMT_'+self.s.reason_unknown())
     if result==z3.unsat:status='SAT' if self.keys else 'UNSAT';reason='EXHAUSTED_EXACT_ARRAY_THEORY';complete=True;break
     m=self.s.model();key,deck=self.candidate(m);model.verify(self.p,key);self.timecheck();self.keys.append(key);status='SAT';reason='INDEPENDENT_PHYSICAL_PULL_AND_DECODE_REPLAY'
     if not self.p.get('enumerate_all'):break
     block=[v!=got for row,rr in zip(self.actions,key['T']) for v,got in zip(row,rr)];block += [v!=got for v,got in zip(self.initial,deck)];block += [v!=got for row,rr in zip(self.text,key['plaintext']) for v,got in zip(row,rr) if not isinstance(v,int)];self.add(z3.Or(block))
  except Limit as e:reason=str(e)
  except z3.Z3Exception as e:
   if any(s in str(e).lower() for s in ('memory','canceled','cancelled','timeout')):reason='SMT_RESOURCE_'+str(e)
   else:raise
  progress=self.progress('finished');return dict(utc=utc(),status=status,reason=reason,complete=complete,keys=self.keys,seconds=self.elapsed(),search_stopped_seconds=self.elapsed(),search_budget_seconds=self.stop,progress=progress)
def solve(p,output=None):return DeckArrays(p,output).run()
if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1]),sys.argv[2]))
