"""Action-matrix SAT and lazily channelled exact permutation-word products.

Every action is a global one-hot bijection. Support0/3/4 plus reciprocity at
support4 is exactly identity / 3-cycle / two swaps. No swap endpoints appear.
Word-function rows channel all possible output values at once. The comparison
arm uses only exact scalar route explanation clauses on the same action domain.
"""
from sp1265_model import *
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from threading import Timer
import resource
class Cap(Exception):pass
class MatrixWords:
 def __init__(self,p,output):
  self.p=p;self.output=Path(output);self.start=float(os.environ.get('TC1245_CASE_STARTED_MONO',time.monotonic()));self.cap=p['cap'];self.n=p.get('n',83);self.a=p.get('a',27);self.rs=banks(self.n,self.a);self.ids=IDPool();self.s=Solver(name=p.get('sat_solver','cadical195'));self.true=self.ids.id();self.s.add_clause([self.true]);self.nc=1;self.last=0;self.rounds=0;self.cuts=0;self.expansions=0;self.products=0;self.keys=[];self.complete=False;self.gates=[];self.terms=[];self.term_keys={};self.consts={};self.active_obs=set();self.nodes={};self.action=[];self.q=[];self.x=[];self.cells=[];self.progress_data={};self.timer=None
  self.search_cap=self.cap-min(15,self.cap*.025);self.search_stopped=None
  self.default_clauses=0
 def elapsed(self):return time.monotonic()-self.start
 def checktime(self):
  if self.elapsed()-self.last>3:self.progress('working')
  if self.elapsed()>=self.search_cap:raise Cap('TIME_LIMIT_WITH_OUTPUT_RESERVE')
  if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>4*1024**3:raise Cap('OWN_RSS_4_GIB')
 def progress(self,phase):
  self.progress_data=dict(phase=phase,seconds=self.elapsed(),rounds=self.rounds,clauses=self.nc,variables=self.ids.top,word_equations=self.products,function_gates=len(self.gates),function_rows=self.expansions,path_conflict_clauses=self.cuts,solver=self.s.accum_stats(),peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,workers=1)
  self.progress_data.update(group_permutations=len(getattr(self,'group_words',{})),fold=getattr(self,'fold_stats',None),default_transition_clauses=self.default_clauses)
  write(str(self.output)+'.progress.json',self.progress_data);self.last=self.elapsed()
 def clause(self,*lits):
  if self.true in lits:return
  ls=list(dict.fromkeys(l for l in lits if l!=-self.true));self.s.add_clause(ls);self.nc+=1
 def onehot(self,count):
  v=[self.ids.id() for _ in range(count)];c=CardEnc.equals(v,bound=1,vpool=self.ids,encoding=EncType.seqcounter);self.s.append_formula(c.clauses);self.nc+=len(c.clauses);return v
 def constant(self,k,count=None):return [self.true if j==k else -self.true for j in range(count or self.n)]
 def bijection(self,fixed=None):
  if fixed is not None:return [self.constant(k) for k in fixed]
  rows=[self.onehot(self.n) for _ in range(self.n)]
  for col in zip(*rows):
   c=CardEnc.atmost(list(col),bound=1,vpool=self.ids,encoding=EncType.seqcounter);self.s.append_formula(c.clauses);self.nc+=len(c.clauses)
  return rows
 def count_support(self,M):
  moved=[-M[i][i] for i in range(self.n)]
  if self.p.get('legacy'):
   return self.legacy_support(M)
  c=CardEnc.equals(moved,bound=self.p['support'],vpool=self.ids,encoding=EncType.seqcounter);self.s.append_formula(c.clauses);self.nc+=len(c.clauses)
 def legacy_support(self,M):
  # Exact finite automaton for moved-card count, including reverse information
  # through one-hot states; its final state is used in the parity clauses.
  prev=self.constant(0,5)
  for i in range(self.n):
   nex=self.onehot(5);moved=-M[i][i]
   for k in range(5):
    self.clause(-prev[k],moved,nex[k])
    if k<4:self.clause(-prev[k],-moved,nex[k+1])
    else:self.clause(-prev[k],-moved)
   prev=nex
  self.clause(-prev[1]);self.clause(-prev[2]);four=prev[4]
  for i in range(self.n):
   for j in range(i):
    self.clause(-four,-M[i][j],M[j][i]);self.clause(-four,-M[j][i],M[i][j])
 def setup(self):
  n=self.n;a=self.a;p=self.p;ct=p['ciphertext'];self.ct=ct;fk=p.get('fixed_key',{});ft=fk.get('T',p.get('fixed_T'));fq=fk.get('q',p.get('fixed_q'));self.fixed_T=ft
  if any(x==y for row in ct for x,y in zip(row,row[1:])):return False
  if ft is not None and not wide_legal(ft,n,a,p['support'],legacy=p.get('legacy',False)):return False
  if fq is not None and sorted(fq)!=list(range(n)):return False
  partial={int(k):v for k,v in p.get('fixed_actions',{}).items()};self.literal_T={}
  if any(j<0 or j>=a or (ft is not None and row!=ft[j]) for j,row in partial.items()):return False
  for letter in range(a):
   self.checktime();fixed=ft[letter] if ft is not None else partial.get(letter,list(range(n)) if letter==0 else None)
   if fixed is not None:
    if not wide_local(fixed,letter,self.rs,p['support'],legacy=p.get('legacy',False)):return False
    self.literal_T[letter]=fixed
   M=self.bijection(fixed);self.action.append(M)
   if fixed is None:self.count_support(M)
   for r in self.rs:self.clause(-M[r][(self.rs[letter]-1)%n])
  self.q=self.bijection(fq)
  extra=[((b,t+i),(c,u+i)) for b,t,c,u,l in p.get('copies',[]) for i in range(l)];histories={}
  for b,row in enumerate(ct):
   for t in range(len(row)):
    h=tuple(row[:t+1])
    if h in histories:extra.append((histories[h],(b,t)))
    else:histories[h]=(b,t)
  groups=union_source([],lengths=list(map(len,ct)),extra=extra);roots={c:i for i,g in enumerate(groups) for c in g};known={}
  for b,row in enumerate(p.get('crib',[])):
   for t,v in enumerate(row):
    if v is not None:
     k=roots[b,t]
     if k in known and known[k]!=v:return False
     known[k]=v
  if ft is not None and fq is not None:
   text=decode(ct,pulls(ft,n),fq,n,a)
   if text is None:return False
   for b,row in enumerate(text):
    for t,v in enumerate(row):
     k=roots[b,t]
     if k in known and known[k]!=v:return False
     known[k]=v
  self.known=known
  for i in range(len(groups)):self.x.append(self.constant(known[i],a) if i in known else self.onehot(a))
  self.cells=[[roots[b,t] for t in range(len(row))] for b,row in enumerate(ct)]
  if p.get('fold_words') and not self.fold_setup(fq):return False
  self.group_words={};self.group_values=[]
  if p.get('group_words',0):
   freq=collections.Counter()
   for row in self.cells:
    for u,v in zip(row,row[1:]):
     if u in known and v in known:freq[(known[v],known[u])]+=1
   for word,count in sorted(freq.items(),key=lambda z:(-z[1],z[0]))[:p['group_words']]:
    self.checktime();idx=len(self.action);self.group_words[word]=idx;self.action.append(self.bijection())
    # A word is itself a full permutation. Couple all of its83rows and
    # columns to the shared letter actions, rather than just queried sites.
    first,second=word
    for site in range(n):
     mid=self.function(('c',first),self.constterm(site));end=self.function(('c',second),mid);self.equal(self.terms[end],self.shift(self.action[idx][site]))
  # Low-work deterministic phase choice; no source-language routing or answers.
  phases=[M[i][i] for M in self.action for i in range(n) if M[i][i]!=self.true];self.s.set_phases(phases)
  return True
 def rotatevec(self,vec,d):return [vec[(i-d)%self.n] for i in range(self.n)]
 def fold_setup(self,fixed_q):
  from tc1245_fold import build,Contradiction
  try:
   g,uf,components,observations,stats=build(self.n,self.a,self.rs,self.ct,self.cells,self.known,self.literal_T,fixed_q,self.checktime)
  except Contradiction as e:
   self.fold_stats=dict(contradiction=str(e));return False
  self.fold_stats=stats;self.fgraph=g;self.fuf=uf;self.fcomponents=components;self.fbases={};self.factivated=set();self.fobservations=set(observations);self.progress('fold_graph_entailed')
  # Bind all named/known components now. Anonymous colors and transition
  # rows are only allocated when a violated observation needs that path.
  for component,members in sorted(components.items()):
   self.checktime()
   for r,d in members:
    if g.value[r]>=0 or g.glyph[r]>=0:
     vec=self.terms[self.fold_term(r)]
     if g.value[r]>=0:self.equal(vec,self.constant(g.value[r]))
     if g.glyph[r]>=0:self.equal(vec,self.q[g.glyph[r]])
  for u,label,v in g.triples():
   if g.value[u]>=0 and g.value[v]>=0:self.clause(self.action[label][g.value[u]][(g.value[v]-1)%self.n])
  return True
 def fold_term(self,r):
  r=self.fgraph.find(r);key=('fold',r)
  if key in self.term_keys:return self.term_keys[key]
  c,d=self.fuf.find(r)
  if c not in self.fbases:
   members=sorted(self.fcomponents[c]);numeric=[(rr,dd) for rr,dd in members if self.fgraph.value[rr]>=0];names=[(rr,dd) for rr,dd in members if self.fgraph.glyph[rr]>=0]
   if numeric:
    rr,dd=numeric[0];base=self.constant((self.fgraph.value[rr]-dd)%self.n)
   elif names:
    rr,dd=names[0];base=self.rotatevec(self.q[self.fgraph.glyph[rr]],-dd)
   else:base=self.onehot(self.n)
   self.fbases[c]=base
  return self.term(key,self.rotatevec(self.fbases[c],d))
 def fold_product(self,b,t):
  self.active_obs.add((b,t));self.products+=1;g=self.fgraph;u=g.find(self.rs[self.known[self.cells[b][t]]])
  for step in range(t-1,-1,-1):
   self.checktime();label=self.known[self.cells[b][step]];v=g.find(g.out[u][label]);edge=(u,label,v)
   if edge not in self.factivated and label!=0:
    self.factivated.add(edge);x,y=self.fold_term(u),self.fold_term(v);xv=self.terms[x];yv=self.terms[y]
    if label in self.literal_T:
     out=[None]*self.n
     for p,image in enumerate(self.literal_T[label]):out[(image+1)%self.n]=xv[p]
     self.equal(out,yv)
    elif self.true in xv:self.equal(self.shift(self.action[label][xv.index(self.true)]),yv)
    else:self.newgate(('c',label),x,y)
   u=v
  self.equal(self.terms[self.fold_term(u)],self.q[self.ct[b][t]])
 def val(self,v,model):
  for i,l in enumerate(v):
   if (l>0 and l in model) or (l<0 and -l not in model):return i
  raise AssertionError('ONEHOT_VALUE_MISSING')
 def candidate(self,model):
  vals=[[self.val(row,model) for row in M] for M in self.action];self.group_values=vals[self.a:];T=vals[:self.a];q=[self.val(row,model) for row in self.q];xs=[self.val(row,model) for row in self.x];pt=[[xs[k] for k in row] for row in self.cells];return T,q,pt
 def term(self,key,vec):
  if key in self.term_keys:return self.term_keys[key]
  i=len(self.terms);self.terms.append(vec);self.term_keys[key]=i;return i
 def constterm(self,k):return self.term(('const',k),self.constant(k))
 def letter(self,b,t):
  k=self.cells[b][t];return ('c',self.known[k]) if k in self.known else ('x',k)
 def lettervec(self,l):return self.constant(l[1],self.a) if l[0]=='c' else self.x[l[1]]
 def readerterm(self,l):
  if l[0]=='c':return self.constterm(self.rs[l[1]])
  vec=[-self.true]*self.n
  for a,r in enumerate(self.rs):vec[r]=self.x[l[1]][a]
  return self.term(('reader',l),vec)
 def shift(self,v):return [v[(i-1)%self.n] for i in range(self.n)]
 def function(self,l,x):
  key=('f',l,x)
  if key in self.term_keys:return self.term_keys[key]
  xv=self.terms[x]
  if l==('c',0):return self.term(key,self.shift(xv))
  if l[0]=='c' and l[1] in self.literal_T:
   out=[None]*self.n
   for p,v in enumerate(self.literal_T[l[1]]):out[(v+1)%self.n]=xv[p]
   return self.term(key,out)
  if l[0]=='c' and self.true in xv:return self.term(key,self.shift(self.action[l[1]][xv.index(self.true)]))
  y=self.term(key,self.onehot(self.n));self.newgate(l,x,y);return y
 def inversefunction(self,l,x):
  key=('invf',l,x)
  if key in self.term_keys:return self.term_keys[key]
  xv=self.terms[x]
  if l==('c',0):return self.term(key,[xv[(i+1)%self.n] for i in range(self.n)])
  if l[0]=='c' and l[1] in self.literal_T:
   return self.term(key,[xv[(v+1)%self.n] for v in self.literal_T[l[1]]])
  if l[0]=='c' and self.true in xv:
   col=(xv.index(self.true)-1)%self.n;return self.term(key,[self.action[l[1]][i][col] for i in range(self.n)])
  y=self.term(key,self.onehot(self.n));self.newgate(l,x,y,inverse=True);return y
 def newgate(self,letter,x,y,inverse=False):
  self.gates.append(dict(letter=letter,x=x,y=y,rows=set(),inverse=inverse))
  if not self.p.get('default_channels'):return
  start=self.nc;xv=self.terms[x];yv=self.terms[y]
  choices=[(letter[1],self.true)] if letter[0]=='c' else list(enumerate(self.lettervec(letter)))
  # If an action fixes sitep, its rotated transition is exactlyp->p+1.
  # Channel both directions immediately, leaving only sparse moved sites
  # for the more expensive full function-row refinements.
  for a,guard in choices:
   self.checktime()
   for site in range(self.n):
    p=(site-1)%self.n if inverse else site;out=p if inverse else (site+1)%self.n;diagonal=self.action[a][p][p]
    self.clause(-guard,-diagonal,-xv[site],yv[out]);self.clause(-guard,-diagonal,-yv[out],xv[site])
  self.default_clauses+=self.nc-start
 def equal(self,x,y):
  for u,v in zip(x,y):self.clause(-u,v);self.clause(-v,u)
 def product(self,b,t):
  if (b,t) in self.active_obs:return
  if self.p.get('fold_words') and (b,t) in self.fobservations:self.fold_product(b,t);return
  self.active_obs.add((b,t));self.products+=1;x=self.readerterm(self.letter(b,t));lo=0;target=self.q[self.ct[b][t]]
  if self.p.get('interval_words'):
   earlier=[u for u in range(t) if self.ct[b][u]==self.ct[b][t]]
   if earlier:lo=earlier[-1];target=self.terms[self.readerterm(self.letter(b,lo))]
  split=(t+lo)//2 if self.p.get('bidirectional_words') else lo
  u=t-1
  while u>=split:
   self.checktime();l=self.letter(b,u)
   if self.group_words and u-1>=split:
    l2=self.letter(b,u-1);pair=(l[1],l2[1])
    if l[0]==l2[0]=='c' and pair in self.group_words:x=self.function(('c',self.group_words[pair]),x);u-=2;continue
   x=self.function(l,x);u-=1
  if self.p.get('bidirectional_words'):
   right=self.term(('target',b,t,lo),target)
   for u in range(lo,split):self.checktime();right=self.inversefunction(self.letter(b,u),right)
   target=self.terms[right]
  self.equal(self.terms[x],target)
 def expand(self,g,letter,site):
  if (letter,site) in g['rows']:return False
  g['rows'].add((letter,site));self.expansions+=1;guards=[-self.terms[g['x']][site]]
  if g['letter'][0]!='c':guards.append(-self.lettervec(g['letter'])[letter])
  yv=self.terms[g['y']]
  if g.get('inverse'):
   for v in range(self.n):
    edge=self.action[letter][v][(site-1)%self.n];self.clause(*guards,-edge,yv[v]);self.clause(*guards,-yv[v],edge)
  else:
   for v,edge in enumerate(self.action[letter][site]):
    self.clause(*guards,-edge,yv[(v+1)%self.n]);self.clause(*guards,-yv[(v+1)%self.n],edge)
  return True
 def gate_refine(self,model,T):
  added=0;limit=self.p.get('rows_per_round',512)
  for gi,g in enumerate(self.gates):
   if gi%64==0:self.checktime()
   l=g['letter'][1] if g['letter'][0]=='c' else self.val(self.lettervec(g['letter']),model);site=self.val(self.terms[g['x']],model);out=self.val(self.terms[g['y']],model);table=T[l] if l<self.a else self.group_values[l-self.a]
   want=table.index((site-1)%self.n) if g.get('inverse') else (table[site]+1)%self.n
   if want!=out:
    assert self.expand(g,l,site),'REPEATED_INCONSISTENT_ROW';added+=1
    if added>=limit:break
  return added
 def scalar_conflicts(self,T,q,pt):
  bad=[]
  for b,row in enumerate(self.ct):
   for t,y in enumerate(row):
    site=self.rs[pt[b][t]];edges=[];guards=[self.x[self.cells[b][t]][pt[b][t]]]
    for u in range(t-1,-1,-1):
     a=pt[b][u];v=T[a][site];edges.append(self.action[a][site][v]);guards.append(self.x[self.cells[b][u]][a]);site=(v+1)%self.n
    if site!=q[y]:bad.append((t,b,y,edges,guards))
   self.checktime()
  return sorted(bad,key=lambda z:(z[0],z[1]))
 def explain(self,c,q):
  t,b,y,edges,guards=c;ls=set(-v for v in edges+guards+[self.q[y][q[y]]]);self.clause(*ls);self.cuts+=1
 def run(self):
  status='CAPPED';reason='TIME_LIMIT';timer=Timer(max(.01,self.search_cap-self.elapsed()),self.s.interrupt);timer.daemon=True;timer.start();self.timer=timer
  try:
   if not self.setup():status='UNSAT';reason='EXACT_INITIAL_CONTRADICTION';self.complete=True
   else:
    self.progress('setup_done')
    while True:
     self.checktime();ok=self.s.solve_limited(expect_interrupt=True);self.rounds+=1
     if ok is None:raise Cap('SAT_TIME_LIMIT')
     if not ok:
      self.complete=True;status='SAT' if self.keys else 'UNSAT';reason='EXHAUSTED_EXACT_CNF';break
     model={v for v in self.s.get_model() if v>0};T,q,pt=self.candidate(model);refined=0
     if self.p.get('engine','matrix')!='explain':refined=self.gate_refine(model,T)
     if refined:continue
     bad=self.scalar_conflicts(T,q,pt)
     if bad:
      if self.p.get('engine','matrix')=='explain':
       for c in bad[:self.p.get('cuts_per_round',64)]:self.explain(c,q)
      else:
       new=[c for c in bad if (c[1],c[0]) not in self.active_obs]
       assert new,'SEMANTICALLY_EXACT_ACTIVE_PRODUCTS_CONTRADICT';
       for c in new[:self.p.get('products_per_round',4)]:self.product(c[1],c[0])
      continue
     key=dict(T=T,q=q,plaintext=pt);verify(self.p,key);self.checktime();self.keys.append(key);status='SAT';reason='INDEPENDENT_PHYSICAL_AND_PULL_REPLAY'
     if not self.p.get('enumerate_all'):break
     lits=[-self.action[a][i][v] for a,row in enumerate(T) for i,v in enumerate(row)];lits += [-self.q[i][v] for i,v in enumerate(q)];lits += [-self.x[i][self.val(row,model)] for i,row in enumerate(self.x)];self.clause(*set(lits))
  except Cap as e:reason=str(e)
  finally:
   self.search_stopped=self.elapsed();timer.cancel();self.progress('finished');self.s.delete()
  out=dict(utc=utc(),status=status,reason=reason,complete=self.complete,keys=self.keys,seconds=self.elapsed(),search_stopped_seconds=self.search_stopped,search_budget_seconds=self.search_cap,cleanup_seconds=self.elapsed()-self.search_stopped,progress=self.progress_data);write(self.output,out);print(status,round(self.elapsed(),3),'rounds',self.rounds,'products',self.products,'rows',self.expansions,flush=True);return out
if __name__=='__main__':MatrixWords(read(sys.argv[1]),sys.argv[2]).run()
