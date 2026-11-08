"""Complete reduced keysets, independent faults, and reset-join mutation."""
from mf1188_common import *
def tiny(seed,K=2):
 rng=random.Random(seed);n=5;A=3;B=3;maps=[]
 for b in range(B):
  pp=[]
  for post in range(2):
   jj=[]
   for j in range(3):v=list(range(n));rng.shuffle(v);jj.append(v[:A])
   pp.append(jj)
  maps.append(pp)
 for b in (1,2):maps[b][0][0]=maps[0][0][0][:]
 return dict(name='TINY_LP',kind=0,n=n,A=A,P=3,K=K,maps=maps,align=[0,1,2])
def brute(m,ct,crib=None,resetfault=0):
 keys=set()
 for sig in itertools.permutations(range(m['n'])):
  for h in itertools.product(range(m.get('K',2)),repeat=m['A']):
   valid=True
   for b,row in enumerate(ct):
    j=0
    for t,g in enumerate(row):
     if t==m.get('reset',49):j=(t-m['align'][b]+resetfault)%m['P']
     cand=[a for a in range(m['A']) if sig[m['maps'][b][int(t>=m.get('reset',49))][j][a]]==g and (not crib or crib[b][t]<0 or crib[b][t]==a)]
     if not cand:valid=False;break
     j=(j+1+h[cand[0]])%m['P']
    if not valid:break
   if valid:keys.add(','.join(map(str,sig))+',|'+''.join(map(str,h)))
 return keys

def main():
 clock('stage1_controls_start');assert child('scripts/mf1188_build.py',[],90,'build')['reason']=='EXIT'
 rows=[];totals={v:0 for v in (2,3)};times={v:0 for v in totals};firstdeath=[]
 for i in range(12):
  seed=1188000000+i;m=tiny(seed);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in [51,53,55]];ct=encode(m,pt,sig,h);assert replay(m,pt,sig,h)==ct;expected=brute(m,ct);assert expected
  for engine,look in [('binact',2),('frontier',2),('frontier',3)]:
   r=call(dict(model=m,ct=ct,enumerate=True,lookahead=look,binact=engine=='binact'),30,f'control_{i}_{engine}_L{look}');o=read(ROOT/r['output']['path']);assert o['status']=='UNSAT' and set(o['keysets'])==expected,(i,engine,look,o)
   if engine=='frontier':totals[look]+=o['nodes']+o['lookahead_nodes'];times[look]+=o['seconds']
   rows.append(dict(case=i,engine=engine,L=look,key_count=len(expected),result=r))
  if i<4:
   bad=[r[:] for r in ct];bad[0][-1]=(bad[0][-1]+1)%5
   exact=None
   for n in range(1,sum(map(len,bad))+1):
    if not brute(m,prefix(bad,n)):
     exact=n;break
   r=call(dict(model=m,ct=bad,first_death=True,lookahead=2),30,f'boundary_{i}');assert r.get('first_death_cell')==exact,(r,exact);firstdeath.append(dict(case=i,expected=exact,result=r))
 chosen=min(totals,key=lambda v:(totals[v],v));write(R/'LOOKAHEAD_FREEZE1188.json',dict(before_plants=True,L=chosen,candidates=[2,3],reduced_work=totals,reduced_seconds=times,rule='Minimum total DFS+lookahead nodes over12 complete reset-spanning puzzles; ties smallerL.',frontiers='Prefix[0,49), suffix[49,end), up to18. MRV action-count, coordinate-count, frontierindex.',join='Reset projection overwrites prefix phase. Suffix origin must equal(49-ALIGN[b])mod13; allfrontiers share exact naming,h and occurrence requirements. No equality with discarded phase. Canonical suffix evolution preserved by forward steps.',memo='All18 positions, phases, origins/ends, every naming domain, h and all candidate occurrence requirements; disabled during enumeration; cache only proved-dead subtrees.',hybrid_bits=8,hybrid_order='Descending pooled normalized public-book letter frequency, ties alphabet index. 256 disjoint assignments, equal per-bucket share of total cap; capped bucket prevents UNSAT.'))
 faults=[];m=tiny(1188000200)
 for i,(ct,cr) in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  assert not brute(m,ct,cr);r=call(dict(model=m,ct=ct,crib=cr,lookahead=chosen),30,f'fault_{i}');assert r['status']=='UNSAT';faults.append(dict(result=r,independent_exhaustive_UNSAT=True))
 # A deliberately shifted suffix start is satisfiable segment-by-segment but
 # conflicts with the public reset. It is not a different supported model.
 m=tiny(1188000300);rng=random.Random(1188000300);sig=list(range(5));rng.shuffle(sig);h=[0,1,0];pt=[[rng.randrange(3) for _ in range(52)] for _ in range(3)];bad=[]
 for b,row in enumerate(pt):
  j=0;rr=[]
  for t,a in enumerate(row):
   if t==49:j=(49-m['align'][b]+1)%3
   rr.append(sig[m['maps'][b][int(t>=49)][j][a]]);j=(j+1+h[a])%3
  bad.append(rr)
 assert not brute(m,bad,pt);assert brute(m,bad,pt,1)
 prod=call(dict(model=m,ct=bad,crib=pt,sigma=sig,h=h,resetfault=1),30,'join_fault_production');assert prod['status']=='UNSAT' and prod['join_rejections']>0
 mut=call(dict(model=m,ct=bad,crib=pt,sigma=sig,h=h,resetfault=1,mutant=True),30,'join_removed_mutant');assert mut['status']=='SAT';assert replay(m,pt,sig,h)!=bad
 m=host('LP');rng=random.Random(1188000400);sig=list(range(83));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(27)];pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(m,pt,sig,h);r=call(dict(model=m,ct=ct,sigma=sig,h=h,lookahead=chosen),60,'fullkey');assert r['status']=='SAT' and read(ROOT/r['output']['path'])['plaintext']==pt
 write(R/'CONTROLS1188.json',dict(status='PASS',reduced_puzzles=12,three_way_keyset_comparisons=36,rows=rows,faults=faults,join_mutant=dict(production=prod,mutant=mut,independently_UNSAT=True,shifted_segments_SAT=True,independent_replay_rejects_mutant=True,scope='Diagnostic mutant accepts a segment-consistent leaf and deliberately bypasses canonical full replay; production always replays allnine bodies.'),supplied_key_correct=1027,fullkey=r,firstdeath_controls=firstdeath,binary=pin(G/'mf1188_solver')));clock('stage1_controls_complete',L=chosen)
if __name__=='__main__':main()
