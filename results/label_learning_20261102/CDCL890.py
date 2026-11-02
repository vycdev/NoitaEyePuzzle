"""Exact lazy label permutation SAT; no answer, language, or source access."""
import os,time,json,sys,resource,ctypes as C
from pysat.engines import Propagator
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType

def solve(p,cap,enum=False):
 start=time.monotonic();n=p['N'];a=p['A'];slots=[i for i,v in enumerate(p['partial_D'])if v<0];faces=p['unknown_labels'];L=len(slots)
 v={(c,s):1+i*L+j for i,c in enumerate(faces)for j,s in enumerate(slots)};inv={x:k for k,x in v.items()};clauses=[];top=L*L
 for row in ([[v[c,s]for s in slots]for c in faces]+[[v[c,s]for c in faces]for s in slots]):
  enc=CardEnc.equals(row,bound=1,top_id=top,encoding=EncType.seqcounter);top=enc.nv;clauses.extend(enc.clauses)
 bank={s:i for i,s in enumerate(p['read'])};pinned={c:s for s,c in enumerate(p['partial_D'])if c>=0}
 # The first four read positions precede the first active swap.
 for tape in p['cipher']:
  for t,c in enumerate(tape[:4]):
   allowed={(s+t)%n for s in p['read']}
   if c in pinned:
    if pinned[c]not in allowed:clauses.append([])
   else:clauses.extend([[-v[c,s]]for s in slots if s not in allowed])
 T=[]
 for pairs in p['swaps']:
  row=list(range(n))
  for x,y in pairs:row[x],row[y]=row[y],row[x]
  T.append(row)
 def check(d):
  initial={c:s for s,c in enumerate(d)};out=[];fail=[]
  for b,tape in enumerate(p['cipher']):
   loc=[initial[c]for c in range(n)];pt=[];used=set()
   for t,c in enumerate(tape):
    if c not in pinned:used.add(c)
    site=loc[c]
    if site not in bank:
     fail.append((t,b,used.copy()));break
    letter=(bank[site]-sum(pt[-3:])-min(t,3))%a;pt.append(letter)
    loc=[(x-1)%n for x in loc]
    if t>=3:loc=[T[pt[t-3]][x]for x in loc]
   out.append(pt)
  return out,min(fail,key=lambda x:(x[0],x[1]))if fail else None
 def certify(core,d,b,tend):
  # A separate partial initial->current location map: unmentioned unknown faces
  # have no positions, and therefore cannot influence this prefix proof.
  known=dict(pinned);known.update({c:s for s,c in enumerate(d)if c in core});pt=[]
  for t,c in enumerate(p['cipher'][b][:tend+1]):
   assert c in known,'unproved dependency'
   site=known[c]
   if site not in bank:return t==tend
   q=(bank[site]-sum(x+1 for x in pt[-3:]))%a;pt.append(q)
   known={c:(s+n-1)%n for c,s in known.items()}
   if t>=3:
    for x,y in p['swaps'][pt[-4]]:
     known={c:y if s==x else x if s==y else s for c,s in known.items()}
  return False
 best=[[]for _ in p['cipher']];deep=0;witnesses=0;selected=[];selectedpt=[];allD=[];added=0;litcount=0;hist={};models=0;proofs=0;blocks=0;timeout=False
 class External(Propagator):
  def __init__(self):
   super().__init__();self.level=0;self.assigned={};self.positive=[];self.dirty=True;self.reasons={};self.pending=[];self.last=None;self.timeup=False;self.jump_hist={};self.clause_hist={};self.explanations=0;self.explanation_lits=0;self.failures=0;self.unique=set();self.reason_requests=0
   self.lib=C.CDLL(str(Path(__file__).resolve().parent/'generated/native890.dylib'))
   self.lib.ll_create.argtypes=[C.c_char_p];self.lib.ll_create.restype=C.c_void_p;self.lib.ll_probe.argtypes=[C.c_void_p,C.POINTER(C.c_int),C.c_int];self.lib.ll_probe.restype=C.c_char_p;self.lib.ll_delete.argtypes=[C.c_void_p]
   nativefile=Path(__file__).resolve().parent/'generated/outputs'/(p['id']+'_CDCL_native.txt')
   lines=[f'{n} {a} {len(p["cipher"])} {max(.001,cap-(time.monotonic()-start))} 0',' '.join(map(str,p['read'])),' '.join(map(str,p['partial_D'])),' '.join(map(str,sum(T,[])))]
   lines +=[str(len(b))+' '+' '.join(map(str,b))for b in p['cipher']];nativefile.write_text('\n'.join(lines)+'\n');self.ctx=self.lib.ll_create(str(nativefile).encode())
  def on_assignment(self,lit,fixed=False):
   self.assigned[abs(lit)]=(lit,self.level)
   if lit>0 and lit in inv:self.positive.append((lit,self.level));self.dirty=True
  def on_new_level(self):self.level+=1
  def on_backtrack(self,to):
   distance=self.level-to;self.jump_hist[distance]=self.jump_hist.get(distance,0)+1;self.level=to
   self.assigned={v:r for v,r in self.assigned.items()if r[1]<=to};self.positive=[r for r in self.positive if r[1]<=to];self.dirty=True
  def probe(self):
   if time.monotonic()-start>=cap:self.timeup=True;return
   if not self.dirty:return
   self.dirty=False;data=[x for lit,_ in self.positive for x in inv[lit]];arr=(C.c_int*len(data))(*data)
   self.last=json.loads(self.lib.ll_probe(self.ctx,arr,len(data)//2));self.timeup=self.last['timeout']
  def propagate(self):
   self.probe()
   if self.timeup or self.last is None:return []
   premises=[-lit for lit,_ in self.positive]
   if self.last['status']<0:
    self.pending.append(premises);self.failures+=1;self.record(premises);return []
   result=[]
   for (c,site),var in v.items():
    if var not in self.assigned and site not in self.last['dom'][c]:
     lit=-var;self.reasons[lit]=premises+[lit];result.append(lit)
   return result
  def record(self,clause):
   self.reason_requests+=1;key=tuple(sorted(clause))
   if key in self.unique:return
   self.unique.add(key);size=len(clause);self.clause_hist[size]=self.clause_hist.get(size,0)+1;self.explanations+=1;self.explanation_lits+=size
  def provide_reason(self,lit):
   reason=self.reasons[lit];self.record(reason);return reason
  def decide(self):
   if self.timeup or self.last is None or self.last['choice']<0:return 0
   c=self.last['choice']
   for site in self.last['dom'][c]:
    var=v.get((c,site))
    if var and var not in self.assigned:return var
   return 0
  def check_model(self,model):
   if time.monotonic()-start>=cap:self.timeup=True
   return True  # Independent physical checker below adds any required lazy clause.
  def has_clause(self):return bool(self.pending)
  def add_clause(self):return self.pending.pop(0)
 ext=External()
 with Solver(name='cadical195',bootstrap_with=clauses,use_timer=True)as sat:
  sat.connect_propagator(ext)
  for var in inv:sat.observe(var)
  while True:
   if time.monotonic()-start>=cap or ext.timeup:timeout=True;break
   sat.conf_budget(20);result=sat.solve_limited()
   if ext.timeup or time.monotonic()-start>=cap:timeout=True;break
   if result is None:continue
   if not result:break
   models+=1;positive={x for x in sat.get_model()if x>0};d=p['partial_D'][:]
   for x in positive:
    if x in inv:c,s=inv[x];d[s]=c
   assert sorted(d)==list(range(n))
   pt,failure=check(d);depth=sum(map(len,pt))
   if depth>deep:deep=depth;best=pt
   if failure is None:
    witnesses+=1
    if not selected:selected=d;selectedpt=pt
    if not enum:break
    allD.append(d);sat.add_clause([-v[c,s]for s,c in enumerate(d)if c not in pinned]);blocks+=1
   else:
    t,b,core=failure;assert certify(core,d,b,t);proofs+=1
    clause=[-v[c,d.index(c)]for c in sorted(core)]
    sat.add_clause(clause);added+=1;litcount+=len(clause);hist[len(clause)]=hist.get(len(clause),0)+1
  stats=sat.accum_stats()
  sat.disconnect_propagator()
 ext.lib.ll_delete(ext.ctx)
 if ext.last and ext.last['deepest']>deep:deep=ext.last['deepest'];best=ext.last['plaintext']
 return dict(status='UNKNOWN'if timeout else'SAT'if witnesses else'UNSAT',seconds=time.monotonic()-start,variables=top,primary_variables=L*L,base_clauses=len(clauses),learned_clauses=added+ext.explanations,learned_literals=litcount+ext.explanation_lits,clause_hist=ext.clause_hist,lazy_clause_hist=hist,certified_clauses=proofs+ext.explanations,external_conflicts=ext.failures,reason_requests=ext.reason_requests,native_queries=ext.last['queries']if ext.last else 0,model_blocks=blocks,nodes=models,conflicts=stats['conflicts'],branches=stats['decisions'],restarts=stats['restarts'],native_stats=stats,backjumps=sum(ext.jump_hist.values()),backjump_sum=sum(int(k)*v for k,v in ext.jump_hist.items()),backjump_max=max(ext.jump_hist,default=0),jump_hist=ext.jump_hist,decision_depth=None,witnesses=witnesses,deepest=deep,D=selected,plaintext=selectedpt if selected else best,all_D=allD,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 p=json.loads(Path(sys.argv[1]).read_text());z=solve(p,float(sys.argv[3]),bool(int(sys.argv[4])));Path(sys.argv[2]).write_text(json.dumps(z,sort_keys=True)+'\n')
