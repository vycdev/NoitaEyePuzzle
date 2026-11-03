from lfn981_common import *
from lfn981_model import *
from lfn981_search import call,keyset
def brute(ct,crib,N,A,dom,fixed):
 answer=set();labels=[y for y in range(N)if fixed[y]<0];sites=sorted(set(range(N))-set(fixed))
 for w in itertools.product(*dom):
  for tail in itertools.permutations(sites):
   q=fixed[:]
   for y,p in zip(labels,tail):q[y]=p
   plain=decode(w,q,ct,N,A)
   if plain is not None and all(b[:len(c)]==c for b,c in zip(plain,crib)):answer.add((tuple(w),tuple(q),tuple(map(tuple,plain))))
 return answer
def geometry(text,pairs):
 validate_framing(text)
 assert len(pairs)==18
 for b,s,c,t,n in pairs:assert text[b][s:s+n]==text[c][t:t+n]and s!=t
 return dict(passages=18,forks=36)
def main():
 clock('stage1_controls_before');price('STAGE1',22,30,900,extra='12tiny,4fixed-naming,3faults,compile+tableaudit+geometry <=3 reserve slots; exhaustive Python oracle separately priced120s')
 t=time.monotonic();p=subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/lfn981_engine.cpp'),'-o',str(G/'engine')],capture_output=True,text=True);assert p.returncode==0,p.stderr;charge('compile',time.monotonic()-t)
 # Compare the generator to the pinned968 function without importing its writer.
 code=(ROOT/'scripts/m66_968_models.py').read_text();fragment=code[code.index('def rankperm('):code.index('@lru_cache(None)\ndef move(')]
 ns=dict(lru_cache=functools.lru_cache,BANK=list(range(0,81,3)),OTHER=[p for p in range(83)if p%3 or p>78]);exec(fragment,ns)
 cells=0
 for a in range(27):
  for w in range(27):assert list(action(a,w))==ns['action']('CL',a,w);cells+=83
 tiny=[]
 for i in range(12):
  rng=random.Random(981000000+i);N=7;A=2;base=2;dom=[list(range(base))for _ in range(4)];q=list(range(N));rng.shuffle(q);w=[rng.randrange(base)for _ in range(4)]
  text=[[rng.randrange(A)for _ in range(6+b)]for b in range(3)];ct=encode(w,q,text,N,A);crib=[b[:i%4]for b in text];fixed=[-1]*N
  t=time.monotonic();truth=brute(ct,crib,N,A,dom,fixed);charge('tiny_brute'+str(i),time.monotonic()-t)
  s,h=call('tiny'+str(i),ct,crib,30,N,A,base,dom,fixed,mode=1,limit=500000)
  assert s['exhaustive']and keyset(h)==truth,('FAILED_CONTROL tiny',i,len(truth),len(h))
  tiny.append(dict(case=i,seed=981000000+i,N=N,A=A,nominal_complete_keys=base**4*math.factorial(N),legal=len(truth),complete_key_text_sets_agree=True,set_sha256=hashlib.sha256(repr(sorted(truth)).encode()).hexdigest()))
 fixedrows=[]
 for i in range(4):
  rng=random.Random(981001000+i);w=[rng.randrange(27)for _ in range(4)];text=[[rng.randrange(27)for _ in range(n)]for n in L]
  q=fixed968([rng.randrange(28),rng.randrange(28),rng.randrange(27)])if i<2 else naming974(['alpha','puzzle'][i-2])
  ct=encode(w,q,text);s,h=call('fixed_special'+str(i),ct,text,30,fixed=q)
  assert s['exhaustive']and any(x['w']==w and x['q']==q and x['text']==text for x in h),'FAILED_CONTROL fixed naming recovery'
  fixedrows.append(dict(source='968block'if i<2 else'974KF',seed=981001000+i,legal=s['hits'],truth_recovered=True,seconds=s['wall_seconds']))
 # Mutation1 removes the inverse-naming collision check. Two unequal labels at
 # the same reset reader must be rejected; the mutant emits a non-bijection.
 ct=[[0],[1]];crib=[[0],[0]];dom=[[0]for _ in range(4)]
 s,h=call('fault_naming_baseline',ct,crib,5,7,2,2,dom);assert not h and s['exhaustive']
 caught=False
 try:
  s,h=call('fault_naming_mutant',ct,crib,5,7,2,2,dom,fault=1)
 except AssertionError as e:caught='naming bijection'in str(e)
 assert caught,'FAILED_CONTROL uncaught naming bug'
 # Mutation2 drops an explicitly planted nominal keyword, including aliases.
 q=list(range(7));w=[1]*4;text=[[0,1,0,1,1,0]];ct=encode(w,q,text,7,2);dom=[list(range(2))for _ in range(4)]
 s,h=call('fault_drop_baseline',ct,text,5,7,2,2,dom,q,mode=1)
 truth=keyset(h);s2,h2=call('fault_drop_mutant',ct,text,5,7,2,2,dom,q,mode=1,fault=2,skip=15)
 dropped=keyset(h2)!=truth and s2['words']==15 and s['words']==16;assert dropped,'FAILED_CONTROL uncaught dropped keyword'
 # Passage validator checked with an independently constructed geometry packet.
 rng=random.Random(981002000);p=[[None]*n for n in L]
 def grow(node,start,excluded=()):
  ids,end,children=([node],L[node],[])if isinstance(node,int)else node
  first=next(a for a in range(27)if a not in excluded);part=[first]+[rng.randrange(27)for _ in range(end-start-1)]
  for b in ids:p[b][start:end]=part
  used=[]
  for child in children:used.append(grow(child,end,used))
  return first
 grow(TOPO,0);pairs=[]
 for bodies,starts in GROUPS:
  part=[rng.randrange(27)for _ in range(34)]
  for b,s in zip(bodies,starts):p[b][s:s+34]=part
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):pairs.append([b,starts[i],bodies[j],starts[j],34])
 # Overlapping later passages replace common suffixes identically; validate all.
 geo=geometry(p,pairs);bad=[b[:]for b in p];bad[0][28]=(bad[0][28]+1)%27
 broken=False
 try:geometry(bad,pairs)
 except AssertionError:broken=True
 assert broken,'FAILED_CONTROL uncaught broken passage'
 write(R/'CONTROLS.json',dict(status='PASS',tiny=tiny,full_naming=fixedrows,generator_cells=cells,geometry=geo,faults=[dict(name='naming_bijectivity',caught=caught),dict(name='dropped_keyword',caught=dropped),dict(name='broken_passage',caught=broken)],solver_sha256=sha(ROOT/'scripts/lfn981_engine.cpp')))
 clock('stage1_controls_checkpoint',status='PASS',tiny_cases=12,fixed_cases=4)
if __name__=='__main__':main()
