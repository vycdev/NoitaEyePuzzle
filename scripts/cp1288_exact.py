"""One exact sparse SAT model for the supplied-text W(s) card puzzle.

Support membership is an explicit Boolean, equivalent to a nonfixed action
row. Exactly s members are selected from each candidate pool. Row/column
one-hot constraints make the selected rows a derangement; reader exclusions
are applied before any word constraints. Sound arc consistency only removes
impossible domains. All residual word edges are channelled eagerly in one
model, with a deterministic cyclic channel outside each candidate pool.
No warm row or support is imposed as an assumption.
"""
from cp1288_puzzle import *
from cp1288_fold import build,Contradiction
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from threading import Timer
import resource

class Limit(Exception):pass
def bits(value):
 while value:
  low=value&-value;yield low.bit_length()-1;value-=low

class SupportWords:
 def __init__(self,p,output):
  self.p=p;self.output=Path(output);self.start=float(os.environ.get('TC1245_CASE_STARTED_MONO',time.monotonic()))
  self.cap=p['cap'];self.stop=self.cap-min(8.,self.cap*.025)
  self.n=p.get('n',83);self.a=p.get('a',27);self.rs=model.banks(self.n,self.a)
  self.pool={int(j):sorted(set(v))for j,v in p.get('candidate_supports',{}).items()}
  self.fixed={int(j):v for j,v in p.get('fixed_actions',{}).items()};self.fixed.setdefault(0,list(range(self.n)))
  if p.get('fixed_T')is not None:self.fixed=dict(enumerate(p['fixed_T']))
  if p.get('fixed_key'):self.fixed=dict(enumerate(p['fixed_key']['T']))
  self.q=p.get('fixed_key',{}).get('q',p.get('fixed_q'))
  assert self.q is not None and all(v is not None for row in p['crib']for v in row),'WHOLE_TEXT_AND_NAMES_REQUIRED'
  for j in range(self.a):
   if j not in self.fixed:assert j in self.pool,'POOL_REQUIRED'
  self.stats=collections.Counter();self.phase='initial';self.last=0.;self.keys=[];self.complete=False
  self.ids=IDPool();self.true=self.ids.id();self.s=Solver(name='cadical195');self.s.add_clause([self.true]);self.clauses=1
  self.family=collections.Counter();self.timer=None;self.core_sizes=[]
 def elapsed(self):return time.monotonic()-self.start
 def check(self):
  if self.elapsed()>=self.stop:raise Limit('INCLUSIVE_TIME_CAP_WITH_OUTPUT_RESERVE')
  if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>4*1024**3:raise Limit('OWN_RSS_4_GIB')
  if self.elapsed()-self.last>=15:self.progress()
 def progress(self):
  self.progress_data=dict(phase=self.phase,seconds=self.elapsed(),variables=self.ids.top,clauses=self.clauses,constraint_family_clauses=dict(self.family),propagation=dict(self.stats),sat=self.s.accum_stats(),core_sizes=self.core_sizes,workers=1,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  write(str(self.output)+'.progress.json',self.progress_data);self.last=self.elapsed()
 def clause(self,lits,family):
  if self.true in lits:return
  lits=list(dict.fromkeys(l for l in lits if l!=-self.true))
  self.s.add_clause(lits);self.clauses+=1;self.family[family]+=1
 def cardinality(self,lits,k,family):
  if not lits:
   if k:self.clause([],family)
   return
  enc=CardEnc.equals(lits,bound=k,vpool=self.ids,encoding=EncType.seqcounter)
  self.s.append_formula(enc.clauses);self.clauses+=len(enc.clauses);self.family[family]+=len(enc.clauses)
 def vector(self,domain,family):
  vals=list(bits(domain))
  if len(vals)==1:return {vals[0]:self.true}
  out={r:self.ids.id()for r in vals};self.cardinality(list(out.values()),1,family);return out
 def setup_domains(self):
  self.phase='graph_and_action_domains';n=self.n;p=self.p
  if sorted(self.q)!=list(range(n)):raise Contradiction('BAD_CARD_NAMES')
  if any(x==y for row in p['ciphertext']for x,y in zip(row,row[1:])):raise Contradiction('ADJACENT_EQUAL_GLYPHS')
  for j,row in self.fixed.items():
   if not model.wide_local(row,j,self.rs,p['support']):raise Contradiction('ILLEGAL_FIXED_ACTION')
  self.action_domains=[]
  for j in range(self.a):
   rows=[];pool=set(self.pool.get(j,[]))
   if j not in self.fixed and len(pool)<p['support']:raise Contradiction('POOL_TOO_SMALL')
   for r in range(n):
    images=[self.fixed[j][r]]if j in self.fixed else sorted(pool)if r in pool else [r]
    images=[v for v in images if r not in self.rs or (v+1)%n!=self.rs[j]]
    if not images:raise Contradiction('NO_LEGAL_ACTION_IMAGE')
    rows.append(sum(1<<v for v in images))
   self.action_domains.append(rows)
  cells=[];known={}
  for row in p['crib']:
   cells.append([])
   for v in row:
    k=len(known);known[k]=v;cells[-1].append(k)
  for b,t,c,u,length in p.get('copies',[]):
   if p['crib'][b][t:t+length]!=p['crib'][c][u:u+length]:raise Contradiction('FALSE_COPY')
  self.graph,self.uf,self.components,_,self.graph_stats=build(n,self.a,self.rs,p['ciphertext'],cells,known,self.fixed,self.q,self.check)
  self.edges=self.graph.triples();self.roots=self.graph.roots()
  self.domains={r:(1<<self.graph.value[r])if self.graph.value[r]>=0 else (1<<n)-1 for r in self.roots}
  self.adj=collections.defaultdict(list);self.label_edges=collections.defaultdict(list)
  for i,(u,j,v)in enumerate(self.edges):
   self.adj[u].append(i);self.adj[v].append(i);self.label_edges[j].append(i)
  self.stats.update(graph_nodes=len(self.roots),graph_edges=len(self.edges))
 def propagate(self):
  """Sound binary arc consistency plus action matching/cardinality feedback."""
  self.phase='exact_domain_propagation';n=self.n;queue=collections.deque(range(len(self.edges)));queued=set(queue);dirty=set(range(self.a))
  def enqueue(indices):
   for i in indices:
    if i not in queued:queued.add(i);queue.append(i)
  def trim_node(r,mask):
   new=self.domains[r]&mask
   if not new:raise Contradiction('EMPTY_WORD_DOMAIN')
   if new!=self.domains[r]:
    self.stats['word_values_removed']+=self.domains[r].bit_count()-new.bit_count();self.domains[r]=new;enqueue(self.adj[r])
  def trim_action(j,r,mask):
   old=self.action_domains[j][r];new=old&mask
   if not new:raise Contradiction('EMPTY_ACTION_DOMAIN')
   if old!=new:
    self.stats['action_values_removed']+=old.bit_count()-new.bit_count();self.action_domains[j][r]=new;dirty.add(j);enqueue(self.label_edges[j])
  while queue or dirty:
   self.check()
   while dirty:
    j=dirty.pop();rows=self.action_domains[j]
    # The images of a permutation are unique. Singleton rows and columns
    # supply exact facts; broader Hall constraints remain in the SAT model.
    singles={};columns=[[]for _ in range(n)]
    for r,d in enumerate(rows):
     if d.bit_count()==1:
      if d in singles:raise Contradiction('DUPLICATE_ACTION_IMAGE')
      singles[d]=r
     for v in bits(d):columns[v].append(r)
    occupied=sum(singles)
    for r,d in enumerate(rows):
     if d.bit_count()>1:trim_action(j,r,~occupied)
    for v,rs in enumerate(columns):
     if not rs:raise Contradiction('EMPTY_ACTION_COLUMN')
     if len(rs)==1:trim_action(j,rs[0],1<<v)
    if j not in self.fixed:
     moved=[r for r,d in enumerate(rows)if not d&(1<<r)]
     optional=[r for r,d in enumerate(rows)if d&(1<<r)and d!=(1<<r)]
     required=self.p['support']-len(moved)
     if required<0 or required>len(optional):raise Contradiction('SUPPORT_CARDINALITY')
     if required==0:
      for r in optional:trim_action(j,r,1<<r)
     elif required==len(optional):
      for r in optional:trim_action(j,r,~(1<<r))
   if not queue:continue
   i=queue.popleft();queued.remove(i);u,j,v=self.edges[i];du=self.domains[u];dv=self.domains[v];rows=self.action_domains[j];fu=0;fv=0
   for r in bits(du):
    images=rows[r];shifted=((images<<1)&((1<<n)-1))|(images>>(n-1));possible=shifted&dv
    if possible:fu|=1<<r;fv|=possible
   trim_node(u,fu);trim_node(v,fv)
   du=self.domains[u];dv=self.domains[v]
   if du.bit_count()==1:
    r=du.bit_length()-1;back=(dv>>1)|((dv&1)<<(n-1));trim_action(j,r,back)
   if dv.bit_count()==1:
    image=(dv.bit_length()-2)%n
    for r,d in enumerate(rows):
     if not du&(1<<r)and d&(1<<image):trim_action(j,r,~(1<<image))
   self.stats['arc_visits']+=1
  self.stats['remaining_word_values']=sum(v.bit_count()for v in self.domains.values())
  self.stats['singleton_word_nodes']=sum(v.bit_count()==1 for v in self.domains.values())
  self.stats['remaining_action_values']=sum(v.bit_count()for row in self.action_domains for v in row)
 def encode(self):
  self.phase='encode_membership_and_word_channels';n=self.n
  self.action=[];self.members={}
  for j,rows in enumerate(self.action_domains):
   self.check();M=[self.vector(d,'action_onehot')for d in rows];self.action.append(M)
   for v in range(n):
    col=[row[v]for row in M if v in row]
    if self.true in col:
     for lit in col:
      if lit!=self.true:self.clause([-lit],'action_bijection')
    else:self.cardinality(col,1,'action_bijection')
   if j in self.fixed:continue
   self.members[j]={r:self.ids.id()for r in self.pool[j]}
   for r,lit in self.members[j].items():
    diag=M[r].get(r,-self.true)
    self.clause([-lit,-diag],'membership_equivalence');self.clause([lit,diag],'membership_equivalence')
   self.cardinality(list(self.members[j].values()),self.p['support'],'exact_s_members')
  # A zero-letter edge differs by a known cyclic offset; share one vector
  # across its whole component rather than allocating duplicate one-hots.
  bases={};self.nodevec={}
  for c,members in self.components.items():
   self.check();domain=(1<<n)-1
   for r,d in members:
    vals=self.domains[r];rot=(vals>>d)|((vals&((1<<d)-1))<<(n-d))if d else vals
    domain&=rot
   if not domain:raise Contradiction('EMPTY_OFFSET_COMPONENT')
   base=self.vector(domain,'word_onehot');bases[c]=base
   for r,d in members:self.nodevec[r]={(v+d)%n:lit for v,lit in base.items()}
  # Full edge equivalence: X=r implies Y=(T_j(r)+1). The default
  # fixed-row transition needs only two clauses; uncertain rows link the
  # same shared action literals to both endpoint vectors.
  for i,(u,j,v)in enumerate(self.edges):
   if i%256==0:self.check()
   if j==0:continue
   X=self.nodevec[u];Y=self.nodevec[v]
   for r,xlit in X.items():
    M=self.action[j][r]
    if self.true in M.values():
     image=next(q for q,lit in M.items()if lit==self.true);ylit=Y.get((image+1)%n,-self.true)
     self.clause([-xlit,ylit],'fixed_word_channel')
     # Reverse is sound because each action is a permutation.
     self.clause([-ylit,xlit],'fixed_word_channel')
    else:
     for image,edge in M.items():
      ylit=Y.get((image+1)%n,-self.true)
      self.clause([-xlit,-edge,ylit],'moved_word_channel')
      self.clause([-xlit,-ylit,edge],'moved_word_channel')
     # The action row and Y are one-hot. Forward implications already
     # exclude every output absent from M; no quadratic forbidden-pair
     # clauses are needed for those absent outputs.
  # Warm values affect phase choice only. They never restrict a solution.
  phases=[];prob_path=self.p.get('diagnostic_marginals')
  if prob_path:
   import numpy as np
   probs=np.load(prob_path)
   for j,M in enumerate(self.action):
    for r,row in enumerate(M):
     if self.true in row.values():continue
     best=max(row,key=lambda v:(float(probs[j,r,v]),-v));phases.append(row[best])
   for j,mem in self.members.items():
    rank=sorted(mem,key=lambda r:(-float(1-probs[j,r,r]),r));chosen=set(rank[:self.p['support']])
    phases += [lit if r in chosen else -lit for r,lit in mem.items()]
  self.s.set_phases(phases)
 def run(self):
  status='CAPPED';reason='TIME_LIMIT';self.timer=Timer(max(.01,self.stop-self.elapsed()),self.s.interrupt);self.timer.daemon=True;self.timer.start()
  try:
   self.setup_domains();self.propagate();self.encode();self.phase='solve_single_exact_model';self.progress()
   while True:
    self.check();ok=self.s.solve_limited(expect_interrupt=True);self.stats['sat_calls']+=1
    if ok is None:raise Limit('SAT_TIME_LIMIT')
    if not ok:
     self.complete=True;status='SAT'if self.keys else'UNSAT';reason='EXHAUSTED_EXACT_CNF';break
    sm=set(v for v in self.s.get_model()if v>0)
    T=[[next(v for v,lit in row.items()if lit==self.true or lit in sm)for row in M]for M in self.action]
    key=dict(T=T,q=self.q,plaintext=self.p['crib']);model.verify(self.p,key);self.check();self.keys.append(key);status='SAT';reason='INDEPENDENT_PHYSICAL_PULL_DECODER_REPLAY'
    if not self.p.get('enumerate_all'):break
    self.clause([-self.action[j][r][v]for j,row in enumerate(T)for r,v in enumerate(row)],'enumeration_block')
  except Contradiction as e:
   self.complete=True;status='UNSAT';reason=str(e)
  except Limit as e:reason=str(e)
  finally:
   self.timer.cancel();self.progress();self.s.delete()
  out=dict(utc=utc(),status=status,reason=reason,keys=self.keys,complete=self.complete,seconds=self.elapsed(),progress=self.progress_data,design='a_sparse_membership_single_SAT',support_assumptions=0,core_swaps=0)
  write(self.output,out);print(status,reason,round(out['seconds'],3),flush=True);return out

if __name__=='__main__':SupportWords(read(sys.argv[1]),sys.argv[2]).run()
