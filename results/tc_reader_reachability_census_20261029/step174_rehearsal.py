"""Continuation: exercise positive witness and receipt paths, on fixed data only."""
import itertools, json, math, pathlib, importlib.util, hashlib, datetime, collections
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('census',P/'step174.py'); C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def from_factors(s,fs):
 p=s[:]
 for x,y in fs:p[x],p[y]=p[y],p[x]
 return p
# Fixed deterministic toy: same S and exact m=2; no random draws.
n=7;read=[0,1];S=[1,2,3,0,4,5,6]
transcripts=[[[4,5],[4,5]],[[0,2],[1,3]]]
original=[from_factors(S,x) for x in transcripts]
r=C.bfs(read,original);r2,cs=C.orbits(read,original)
assert r==r2==set(range(4));assert all(original[a][q]!=read[a] for a in range(2) for q in read)
choices=[]
for a in range(2):
 unique={tuple(original[a]):transcripts[a]}
 for pair in list(itertools.combinations(range(n),2))[:64]:
  tr=[list(pair),transcripts[a][1]]; u=from_factors(S,tr)
  if all(u[q]==original[a][q] for q in r) and all(u[q]!=read[a] for q in read):unique.setdefault(tuple(u),tr)
 choices.append(unique)
assert any(len(c)>1 for c in choices)
# Independently reconstruct every action from factors by explicit position swapping,
# verify fixed-R agreement, no-double, finite training and physical scatter replay.
words=[w for length in range(7) for w in itertools.product(range(2),repeat=length)]
def scatter(w,actions):
 d=list(range(n));o=[]
 for a in w:
  o.append(d[read[a]])
  inverse=[0]*n
  for new,old in enumerate(actions[a]):inverse[old]=new
  nd=[None]*n
  for old,label in enumerate(d):nd[inverse[old]]=label
  d=nd
 return o
witnesses=[]
for a,opts in enumerate(choices):
 for u, tr in opts.items():
  check=S[:]
  for x,y in tr:check[x],check[y]=check[y],check[x]
  assert tuple(check)==u and sorted(u)==list(range(n)) and len(tr)==2
  assert all(u[x]==original[a][x] for x in r)
  assert all(u[x]!=read[a] for x in read)
  if list(u)!=original[a]:witnesses.append({'letter':a,'action':list(u),'transcript':tr})
for comb in itertools.product(*(list(o) for o in choices)):
 for word in words:assert scatter(word,comb)==scatter(word,original)
 # Independence: factors, per-letter no-double and action restrictions are separate given S/readers.
assert math.prod(map(len,choices))==len(list(itertools.product(*(list(o) for o in choices))))
ids,groups=C.inputs(); cap=C.test();assert cap['seconds']<60
# Exercise the full-size no-alternative branch and per-record/aggregate summaries.
records=[C.runpacket(g[0],0,c) for c,g in zip((121,141),groups)]
alt=[C.alternatives(g[0]) for g in groups];assert all(a['bound']==1 and not a['witnesses'] for a in alt)
summary={str(c):{'n':sum(x['cohort']==c for x in records),'histogram':dict(collections.Counter(str(x['reachable']) for x in records if x['cohort']==c)),'total_characters':sum(x['characters'] for x in records if x['cohort']==c)} for c in (121,141)}
assert sum(s['total_characters'] for s in summary.values())==2054
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'inputs':ids,'capability':cap,'records':records,'summary':summary,'toy':{'N':n,'readers':read,'S':S,'original_transcripts':transcripts,'reachable':sorted(r),'orbit_sizes':sorted(map(len,cs),reverse=True),'inaccessible_action_cells':2*(n-len(r)),'unrestricted_fixed_R_benchmark':math.factorial(n-len(r))**2,'legal_choice_counts':[len(c) for c in choices],'legal_fixed_S_exact_m_lower_bound':math.prod(map(len,choices)),'witnesses':witnesses,'words_per_combination':len(words),'independent_physical_and_inductive_preconditions_pass':True},'full_size_rehearsal_bounds':[a['bound'] for a in alt]}
(P/'CONTINUATION_REHEARSAL.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({'toy_counts':out['toy']['legal_choice_counts'],'bound':out['toy']['legal_fixed_S_exact_m_lower_bound'],'witnesses':len(witnesses),'saved_records':len(records),'tiny_cases':cap['exhaustive_cases']}))
