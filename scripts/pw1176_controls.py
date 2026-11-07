"""Independent finite checks of bodywise mechanical propagation and replay."""
from pw1176_wide import *
def reduced(count=24):
 rows=[]
 for i in range(count):
  rng=random.Random(1176001000+i);n=5+i%2;A=2+i%2;K=2;O=2;nb=3;T=[[[[rng.sample(range(n),A) for t in range(3)] for o in range(O)] for b in range(nb)] for k in range(K)];pt=[[rng.randrange(A) for t in range(3)] for b in range(nb)];sk=rng.randrange(K);oo=[rng.randrange(O) for b in range(nb)];sig=rng.sample(range(n),n);ct=[[sig[T[sk][b][oo[b]][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)];crib={(b,t):pt[b][t] for b in range(nb) for t in range(3) if rng.random()<.2};direct=set();propagated=set();pruned=0
  for k in range(K):
   def rec(b,dom,offsets):
    nonlocal pruned
    if b==nb:
     for ss in itertools.permutations(range(n)):
      q=[ss.index(g) for g in range(n)]
      if all(dom[g]>>q[g]&1 for g in range(n)):propagated.add((k,tuple(offsets),ss))
     return
    for o in range(O):
     obs=[]
     for t,g in enumerate(ct[b]):
      tt=T[k][b][o][t];a=crib.get((b,t));obs.append((g,sum(1<<x for x in tt) if a is None else 1<<tt[a]))
     dd=propagate(dom,obs)
     if dd is not None:rec(b+1,dd,offsets+[o])
     else:pruned+=1
   rec(0,[(1<<n)-1]*n,[])
   for offsets in itertools.product(range(O),repeat=nb):
    for ss in itertools.permutations(range(n)):
     ok=True
     for b,row in enumerate(ct):
      for t,g in enumerate(row):
       vals=T[k][b][offsets[b]][t];a=next((j for j,x in enumerate(vals) if ss[x]==g),None)
       if a is None or (b,t) in crib and a!=crib[b,t]:ok=False;break
      if not ok:break
     if ok:direct.add((k,offsets,ss))
  assert direct==propagated
  rows.append(dict(case=i,alphabet=n,letters=A,all_paid_keys=K*O**nb*math.factorial(n),complete_keyset_size=len(direct),same_complete_keyset=True,pruned_branches=pruned))
 return rows
def controls(config):
 rr=reduced();faults=[]
 for ct,crib,proof in [([[0],[0]],[[0],[1]],'Same phase and injective letter map: distinct letters cannot share one glyph.'),([[0],[1]],[[0],[0]],'Same phase and shared injective naming: one source site cannot emit two glyphs.')]:
  out=decode_w(config,ct,crib,seconds=110);assert out['status']=='UNSAT';faults.append(dict(status='UNSAT',proof=proof))
 key=draw_key(1176002000,config);T=table_w(config,key,0,0);dom=[ALL]*83;dom[0]=dom[1]=1<<T[0];assert all(dom) and matching(dom) is None
 rng=random.Random(1176002000);pt=[[rng.randrange(27) for t in range(n)] for n in L];sig=naming_draw(1176002000);ct=physical_w(config,key,sig,pt);out=decode_w(config,ct,sigma=sig,supplied=key,seconds=110);assert out['status']=='SAT' and out['plaintext']==pt and out['solved_horizon']==1027
 cells=0
 for P in config['periods']:
  for k in range(16):
   for u in config['multipliers']:
    kk=dict(period=P,rank=k,multiplier=u,offsets=[config['offsets'][-1]]*9)
    for b,t in ((0,0),(1,48),(0,49),(1,60),(8,100)):
     assert table_w(config,kk,b,t)==table_w(config,kk,b,t,True);cells+=27
 return dict(status='PASS',reduced=rr,faults=faults,no_injectivity_mutant=dict(status='SAT',caught_by_production=True),full_key=dict(correct=1027,exact_reencryption=True,key=key),independent_map_cells=cells)
if __name__=='__main__':
 if sys.argv[1]=='reduced':write(sys.argv[2],dict(status='PASS',rows=reduced(int(sys.argv[3]))))
 else:write(sys.argv[2],controls(read(R/'W_MODEL1176.json')))
