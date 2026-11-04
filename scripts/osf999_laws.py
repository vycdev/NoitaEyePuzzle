"""Exact observable-state capacity and conditional copy laws for the puzzle."""
from osf999_common import *
def menu():
 out=[]
 for reset in [True,False]:
  def add(kind,r,reason,**kw):
   out.append(dict(id=kind+'_'+str(kw.get('digit',kw.get('pair',r)))+('_RESET'if reset else'_CARRY'),kind=kind,r=r,k=2 if kind=='sum2'else 1,reset=reset,reason=reason,**kw))
  for d in range(3):add('digit',5,'One visible base-5 trigram coordinate selects a substitution.',digit=d)
  for pair in [[0,1],[0,2],[1,2]]:add('pair',25,'Two visible trigram coordinates select a substitution.',pair=pair)
  for r in range(2,12):add('mod',r,'Small cyclic indicator on the previous public numeric label.')
  for r in range(2,12):add('band',r,'Equal value bands on the previous public numeric label.')
  for d in range(3):add('sum2',5,'Sum of the same visible digit in the last two trigrams.',digit=d)
 assert len(out)==58 and len({m['id']for m in out})==58
 return out
def state(m,h,t=0):
 x=h[-1]
 if m['kind']=='digit':return x//5**m['digit']%5
 if m['kind']=='pair':return sum((x//5**d%5)*5**j for j,d in enumerate(m['pair']))
 if m['kind']=='mod':return x%m['r']
 if m['kind']=='band':return x*m['r']//83
 if m['kind']=='sum2':return sum(z//5**m['digit']%5 for z in h[-2:])%5
 if m['kind']=='free':return m['map'][x]
 if m['kind']=='clock':return t%m['r']
 raise ValueError(m)
def states(ct,m):
 out=[];h=[0]*m['k']
 for row in ct:
  if m['reset']:h=[0]*m['k']
  z=[]
  for t,c in enumerate(row):z.append(state(m,h,t));h=(h+[c])[-m['k']:]
  out.append(z)
 return out
def capacity(ct,m,A,h=1):
 sets=[set()for _ in range(m['r'])];ss=states(ct,m)
 for row,z in zip(ct,ss):
  for c,s in zip(row,z):sets[s].add(c)
 counts=list(map(len,sets));bad=next((s for s,n in enumerate(counts)if n>A*h),None)
 return dict(label='CAPACITY_HOLDS'if bad is None else'CAPACITY_FAILS',A=A,homophones=h,maximum=max(counts),counts=counts,witness=None if bad is None else dict(state=bad,count=counts[bad],labels=sorted(sets[bad]),bound=A*h))
def copy_consistency(ct,m,pairs,A):
 # Equal source letters imply equal D entries. Union-find plus row-injectivity
 # gives exact impossibility witnesses; absence is necessary-only, not a decoder.
 ss=states(ct,m);parent={};members={}
 def root(x):
  parent.setdefault(x,x)
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 edges=[]
 for i,s,j,t,n in pairs:
  for z in range(n):
   a=(ss[i][s+z],ct[i][s+z]);b=(ss[j][t+z],ct[j][t+z]);ra,rb=root(a),root(b)
   if ra!=rb:parent[ra]=rb
   edges.append([list(a),list(b),[i,s+z,j,t+z]])
 for x in parent:members.setdefault(root(x),[]).append(x)
 for comp in members.values():
  by=collections.defaultdict(set)
  for s,c in comp:by[s].add(c)
  for s,cs in by.items():
   if len(cs)>1:return dict(label='COPY_INTERPRETATION_FAILS',witness=dict(state=s,labels=sorted(cs),component=[list(x)for x in comp]),premise='Detected passages encode identical plaintext; not established by isomorphism alone.')
 # Resynchronization check: after k consecutive identical outputs, same state
 # follows if public clock components also agree. For all menu maps no clock.
 sync=[]
 for i,s,j,t,n in pairs:
  run=0
  for z in range(n):
   if run>=m['k']and ct[i][s+z]!=ct[j][t+z]:
    return dict(label='COPY_INTERPRETATION_FAILS',witness=dict(bodies=[i,j],positions=[s+z,t+z],reason='k equal recent ciphertext labels then a different next label under assumed equal next plaintext'),premise='Identical plaintext at every selected pair position.')
   run=run+1 if ct[i][s+z]==ct[j][t+z]else 0
 return dict(label='COPY_CONSISTENT_NECESSARY_ONLY',equalities=len(edges),components=len(members),premise='No plaintext-copy inference; report only.')
def successors(ct,reset=True):
 out=[set()for _ in range(83)];prev=0
 for row in ct:
  if reset:prev=0
  for c in row:out[prev].add(c);prev=c
 return out
def free_r(ct,A,cap=20,reset=True,seed=999030000):
 from ortools.sat.python import cp_model
 start=time.monotonic();succ=successors(ct,reset);degrees=list(map(len,succ))
 if max(degrees)>A:return dict(label='NO_FINITE_R',witness=dict(previous=degrees.index(max(degrees)),successors=sorted(succ[degrees.index(max(degrees))])),seconds=time.monotonic()-start)
 # Deterministic best-fit greedy upper bound, no key or language information.
 groups=[];unions=[];order=sorted(range(83),key=lambda x:(-degrees[x],x))
 for x in order:
  ok=[j for j,u in enumerate(unions)if len(u|succ[x])<=A]
  if ok:j=min(ok,key=lambda j:(len(unions[j]|succ[x])-len(unions[j]),-len(unions[j]),j));groups[j].append(x);unions[j]|=succ[x]
  else:groups.append([x]);unions.append(set(succ[x]))
 upper=len(groups);greedy=[0]*83
 for j,g in enumerate(groups):
  for x in g:greedy[x]=j
 model=cp_model.CpModel();x=[[model.new_bool_var(f'x_{i}_{j}')for j in range(upper)]for i in range(83)];y=[[model.new_bool_var(f'y_{j}_{c}')for c in range(83)]for j in range(upper)];u=[model.new_bool_var('u'+str(j))for j in range(upper)]
 for i in range(83):
  model.add_exactly_one(x[i])
  for j in range(upper):
   model.add(x[i][j]<=u[j]);model.add_hint(x[i][j],int(greedy[i]==j))
   for c in succ[i]:model.add(x[i][j]<=y[j][c])
 for j in range(upper):
  model.add(sum(y[j])<=A*u[j]);model.add(u[j]<=sum(x[i][j]for i in range(83)))
  if j:model.add(u[j]<=u[j-1])
 # Every used output belongs to one or more state banks.
 model.add(sum(u)>=math.ceil(len(set().union(*succ))/A));model.minimize(sum(u))
 solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=cap;solver.parameters.num_search_workers=2;solver.parameters.random_seed=seed
 status=solver.solve(model);feasible=status in[cp_model.OPTIMAL,cp_model.FEASIBLE]
 mp=[next(j for j in range(upper)if solver.value(x[i][j]))for i in range(83)]if feasible else greedy
 used=sorted(set(mp));mp=[used.index(j)for j in mp];ub=len(used)
 m=dict(id='FREE',kind='free',r=ub,k=1,reset=reset,map=mp);assert capacity(ct,m,A)['label']=='CAPACITY_HOLDS'
 lb=max(math.ceil(len(set().union(*succ))/A),math.ceil(solver.best_objective_bound-1e-7))
 return dict(label='EXACT_MINIMUM'if ub==lb else'BOUNDED_MINIMUM',minimum=ub if ub==lb else None,lower_bound=lb,upper_bound=ub,partition=mp,capacity=capacity(ct,m,A),status=solver.status_name(status),seconds=time.monotonic()-start,solution_count_lower_bound=1,solution_count_upper_bound='83rd Bell number (unlabelled partitions); no uniqueness claim',successor_counts=degrees,reset=reset)
def freeze():
 maps=menu();write(R/'STATE_MAPS999.json',dict(maps=maps,count=len(maps),padding=[0,0],carry='History carries between bodies in declared packet order; body clock restarts.',before_eye_access=True))
 doc='''# LAWS999, frozen before Eye input access

OS(k,g) emits c=E(g(last k ciphertext labels),p). Each E row is an
unknown injective map from A letters to83 public labels. E is time-independent
unless the public clock is explicitly included in g. For each realized state,
the union of distinct emitted labels has size at most A. This uses no language
or copied-plaintext premise. A failure witness is one state and A+1 labels.
For h-homophonic rows the bound is h*A, with disjoint label sets per letter.

Conditional copy consistency equates D(sA,a)=D(sB,b) along selected passages.
An equality component containing different labels in one row contradicts row
injectivity. After k equal recent ciphertexts and equal public clock components,
the states agree; equal next plaintext must then give equal next ciphertext.
Different clock components need not synchronize. These copy tests are report-only:
isomorphic ciphertext is not evidence of equal plaintext.

58 fixed state maps in STATE_MAPS999: digits, digit pairs, mod/bands2..11,
two-label same-digit sums, each reset or carried. No glyph geometry order list.
Reset padding is label0. Free k1 partitions all83 previous labels into banks
whose successor unions fit A. CP-SAT optimizes the number of banks; report exact
only with matching primal/dual bounds. At least one witness partition, no false
uniqueness/count. 20s per null/alphabet;120s Eye/alphabet initial budget, optional
additional fixed240s certification if unresolved, within Stage1 55min.

Truth controls: 2 plants per map/alphabet, supplied-key replay and 100% capacity
retention. 32 balanced996 arithmetic,32 exact944 leading-family controls,
16 certified block-preserving nulls with free-r computation. Null seeds
999900000+4*j+i (Stage1 j=0..3,i=0..3); source/key seeds99901xxxx.
No language fit in this stage. One authorized933 Eye law application after push,
same58 maps/A27/A30, free-r both alphabets versus16 certified nulls. No claim
of a fresh held-out message; published all-nine structure already known.
'''
 (R/'LAWS999.md').write_text(doc)
 write(R/'LAWS999.json',dict(code_sha256=sha(Path(__file__)),maps_sha256=sha(R/'STATE_MAPS999.json'),document_sha256=sha(R/'LAWS999.md'),before_eye=True,eye_once=True,raw_pin='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',frame_pin=PACKET_SHA))
if __name__=='__main__':stage('stage1_freeze',freeze)
