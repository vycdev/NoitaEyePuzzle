"""Reduced exhaustive comparisons against the unchanged981 Python oracle body."""
from cll988_common import *
from cll988_model import *
from cll988_search import *
_search_call=call
def call(name,*args,**kwargs):
 name="controls_r2_"+name
 op=G/'outputs'/(name+'.jsonl')
 if op.exists() and not name.startswith('controls_r2_retain'):
  rows=[json.loads(x)for x in op.read_text().splitlines()];h=rows[:-1]
  saved=[json.loads(x)for x in(R/'CALLS988.jsonl').read_text().splitlines()if json.loads(x)['name']==name]
  if saved:
   s=saved[-1];assert sha(op)==s['output_sha256']and s['engine_sha256']==sha(G/'engine')
   for row in h:replay(row['w'],row['q'],row['text'],args[0],s['N'],s['A'])
   return s,h
 return _search_call(name,*args,**kwargs)
def oracle():
 code=(ROOT/'scripts/lfn981_controls.py').read_text();code=code[code.index('def brute('):code.index('def geometry(')]
 ns=dict(itertools=itertools,decode=decode);exec(code,ns);return ns['brute']
def geometry(text,pairs):
 validate_framing(text);assert len(pairs)==18
 for b,s,c,t,n in pairs:assert text[b][s:s+n]==text[c][t:t+n]and s!=t
 return dict(passages=18,forks=36)
def main():
 clock('stage1_controls_before');tiny=[];brute=oracle()
 write(R/'DEVELOPMENT_FREEZE988.json',dict(flags=VARIANTS,forward='one-card backward exact reachability relaxation plus bounded exact body continuation; truncated continuation means UNKNOWN/retain',domains='all-label83-card domains intersected across bodies plus exact bipartite perfect matching',shared='981 shared reset-prefix consequences retained; optional exact alignment check',order='MRV across frontier and constrained later labels',cache='only proved-empty bounded body continuations, exact deck and complete naming bytes in key, horizon endpoint and body/position; no hash-only equality',horizon=12,probe_nodes_per_body=128,labels=dict(SUBTREE_CUT='all4 true-keyword naming subtrees exhaustive under60s with all; >=10x main-DFS node reduction required',SUBTREE_PARTIAL='some exhaustive under60s with all and >=10x main-DFS reduction',LOOKAHEAD_NO_GAIN='none exhaustive under60s or reduction<10x'),development='981 ladder2 (1x) plants only, true keyword supplied, no gate credit',diagnostic_cap_seconds=300,reporting='main DFS and internal exact probe nodes both reported; capped baselines give lower-bound DFS reduction only; no timing speed claim from DFS node reduction',retention='optional truth naming is used only by assertions, never decisions, on synthetic supplied-keyword controls'))
 for i in range(12):
  rng=random.Random(988000000+i);N=7;A=2;base=2;dom=[list(range(base))for _ in range(4)];q=list(range(N));rng.shuffle(q);w=[rng.randrange(base)for _ in range(4)]
  text=[[rng.randrange(A)for _ in range(6+b)]for b in range(3)];ct=encode(w,q,text,N,A);crib=[b[:i%4]for b in text];fixed=[-1]*N
  t=time.monotonic();truth=brute(ct,crib,N,A,dom,fixed);charge('tiny_oracle'+str(i),time.monotonic()-t)
  variants=[]
  for label,flags in VARIANTS.items():
   s,h=call('tiny%d_%s'%(i,label),ct,crib,30,N,A,base,dom,fixed,mode=1,limit=500000,flags=flags)
   assert s['exhaustive']and keyset(h)==truth,('FAILED_CONTROL tiny',i,label,len(truth),len(h));variants.append(label)
  tiny.append(dict(case=i,seed=988000000+i,nominal_complete_keys=base**4*math.factorial(N),legal=len(truth),variants=variants,identical_complete_key_text_sets=True,set_sha256=hashlib.sha256(repr(sorted(truth)).encode()).hexdigest()))
  clock('stage1_tiny_checkpoint',case=i)
 full=[]
 for i in range(4):
  rng=random.Random(988001000+i);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);text=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(w,q,text)
  for label,flags in VARIANTS.items():
   s,h=call(f'full{i}_{label}',ct,text,30,flags=flags)
   assert s['exhaustive']and any(x['w']==w and x['q']==q and x['text']==text for x in h),('FAILED_CONTROL full',i,label)
   full.append(dict(plant=i,variant=label,recovered=True,seconds=s['wall_seconds']))
 # Evaluate each pruning rule on the planted naming path, including early
 # branch states. The checker only observes truth, and never changes decisions.
 retention=[]
 for i in range(4):
  rng=random.Random(988002000+i);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);text=[[rng.randrange(27)for _ in range(12)]for _ in range(3)];ct=encode(w,q,text)
  fixed=q[:]
  freed=set(ct[b][3]for b in range(3))
  observed=sorted(set(flatten(ct))-freed);freed.update(rng.sample(observed,8-len(freed)))
  for y in freed:fixed[y]=-1
  s,h=call(f'retain_observed_r3_{i}',ct,[b[:3]for b in text],30,dom=[[v]for v in w],fixed=fixed,truthq=q,flags=31,mode=1,limit=500000)
  assert any(x['q']==q for x in h);retention.append(s)
 faults=[]
 ct=[[0],[1]];crib=[[0],[0]];dom=[[0]for _ in range(4)]
 s,h=call('fault_naming_baseline',ct,crib,5,7,2,2,dom,flags=0);assert not h and s['exhaustive']
 caught=False
 try:s,h=call('fault_naming_mutant',ct,crib,5,7,2,2,dom,fault=1,flags=0)
 except AssertionError:
  raw=[json.loads(x)for x in(G/'outputs'/'controls_r2_fault_naming_mutant.jsonl').read_text().splitlines()][:-1]
  caught=any(sorted(x['q'])!=list(range(7))for x in raw)
 assert caught;faults.append(dict(name='inverse_naming_collision',caught=True))
 q=list(range(7));w=[1]*4;text=[[0,1,0,1,1,0]];ct=encode(w,q,text,7,2);dom=[list(range(2))for _ in range(4)]
 s,h=call('fault_drop_baseline',ct,text,5,7,2,2,dom,q,mode=1);s2,h2=call('fault_drop_mutant',ct,text,5,7,2,2,dom,q,mode=1,fault=2,skip=15)
 assert keyset(h)!=keyset(h2)and s2['words']==15 and s['words']==16;faults.append(dict(name='dropped_keyword',caught=True))
 # Reuse the prior geometry builder source, without importing old writers.
 src=(ROOT/'scripts/lfn981_controls.py').read_text();src=src[src.index(' rng=random.Random(981002000)'):src.index(" write(R/'CONTROLS.json'")]
 src=src.replace('981002000','988003000');ns=globals().copy();exec('def geometry_control():\n'+src+'\n return broken\n',ns)
 assert ns['geometry_control']();faults.append(dict(name='broken_copied_passage',caught=True))
 write(R/'CONTROLS988.json',dict(status='PASS',tiny=tiny,full=full,retention=retention,faults=faults,engine_sha256=sha(ROOT/'scripts/cll988_engine.cpp')))
 clock('stage1_controls_checkpoint',status='PASS',tiny=len(tiny),full=len(full),faults=len(faults))
if __name__=='__main__':main()
