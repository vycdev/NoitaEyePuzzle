from bk1184_common import *
original_call=call
def call(spec,cap,tag):return original_call(spec,cap,'v2_'+tag)
def tiny(kind,seed):
 rng=random.Random(seed);n=5;A=3;B=3
 if kind:
  C=[(x+1)%n for x in range(n)];tau=list(range(n));tau[1],tau[3]=tau[3],tau[1]
  return dict(name='TINY_K',kind=1,n=n,A=A,bank=[0,2,4],actions=[C,[tau[x] for x in C]])
 maps=[]
 for b in range(B):
  pp=[]
  for post in range(2):
   jj=[]
   for j in range(3):v=list(range(n));rng.shuffle(v);jj.append(v[:A])
   pp.append(jj)
  maps.append(pp)
 maps[1][0][0]=maps[0][0][0][:];maps[2][0][0]=maps[0][0][0][:]
 return dict(name='TINY_LP',kind=0,n=n,A=A,P=3,maps=maps,align=[0,0,0])
def brute(m,ct,crib=None,hfixed=None):
 # Independent key enumeration and physical inverse, not action-path search.
 keys=set()
 for sig in itertools.permutations(range(m['n'])):
  for h in itertools.product((0,1),repeat=m['A']):
   if hfixed is not None and list(h)!=hfixed:continue
   valid=True
   for b,row in enumerate(ct):
    D=list(sig);j=0
    for t,g in enumerate(row):
     cand=[a for a in range(m['A']) if (D[m['bank'][a]] if m['kind'] else sig[m['maps'][b][int(t>=49)][j][a]])==g and (not crib or crib[b][t]<0 or crib[b][t]==a)]
     if not cand:valid=False;break
     a=cand[0]
     if m['kind']:D=[D[x] for x in m['actions'][h[a]]]
     else:j=(j+1+h[a])%m['P']
    if not valid:break
   if valid:keys.add(','.join(map(str,sig))+',|'+''.join(map(str,h)))
 return keys
def main():
 clock('stage1_controls_start');assert child('scripts/bk1184_driver.py',['build'],90,'build_controls')['reason']=='EXIT'
 rows=[];totals={i:0 for i in (1,2,3)};seconds={i:0 for i in totals};hmutantcaught=False
 for kind in (0,1):
  for i in range(6):
   seed=1184000000+100*kind+i;m=tiny(kind,seed);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in ([1,2,3] if i==0 else [4,5,6])];ct=encode(m,pt,sig,h);assert replay(m,pt,sig,h)==ct;expected=brute(m,ct)
   for look in (1,2,3):
    r=call(dict(model=m,ct=ct,enumerate=True,lookahead=look),30,f'control_{kind}_{i}_L{look}');assert r['status']=='UNSAT',r;o=read(ROOT/r['output']['path']);assert set(o['keysets'])==expected,(kind,i,look,len(o['keysets']),len(expected));totals[look]+=o['nodes']+o['lookahead_nodes'];seconds[look]+=o['seconds'];rows.append(dict(kind=kind,case=i,L=look,key_count=len(expected),result=r))
   if i==3:
    rr=call(dict(model=m,ct=ct,enumerate=True,hmutant=True),30,f'hfixed_mutant_{kind}');bad=set(read(ROOT/rr['output']['path'])['keysets']);assert bad!=expected;hmutantcaught=True
 chosen=min((2,3),key=lambda v:(totals[v],v));write(R/'LOOKAHEAD_FREEZE1184.json',dict(before_plants=True,L=chosen,candidates=[2,3],no_future_baseline=1,reduced_work=totals,reduced_seconds=seconds,rule='Min total search+lookahead nodes across12 exhaustive reduced puzzles among genuine future-lookahead L2/L3, then smallerL. L1 is a measured no-future baseline only.',memo='Only proven dead states cached; exact key contains allbodypositions, physicalstates, partialh, namingdomains and per-candidate repeated-letter requirements. A bare(state,h) cache is unsound. Disabled for exhaustive enumeration; bounded4096entries at multiples8 through depth192 for first-witness search.',body_MRV='Fewest locally supported action bits, then fewest supported coordinates, then bodyindex; chronological order within eachbody.'))
 faults=[];m=tiny(0,1184000200)
 for i,(ct,cr) in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  assert not brute(m,ct,cr);r=call(dict(model=m,ct=ct,crib=cr,lookahead=chosen),30,f'fault_{i}');assert r['status']=='UNSAT';faults.append(dict(result=r,independent_exhaustive_UNSAT=True,proof='Shared reset injective bank and naming: sameglyph cannot name twoletters; sameletter cannot emit twoglyphs.'))
 mutant=call(dict(model=m,ct=[[0],[1]],crib=[[0],[0]],mutant=True,lookahead=chosen),30,'noninjective_mutant');o=read(ROOT/mutant['output']['path']);assert o['status']=='SAT' and o['invalid_leaf_namings']>0
 try:replay(m,o['plaintext'],o['sigma'],o['h']);raise RuntimeError('Mutant not caught')
 except AssertionError:pass
 full=[]
 for name in ('LP','TOPDECK'):
  m=host(name);rng=random.Random(1184000400+m['kind']);sig=list(range(83));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(27)];pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(m,pt,sig,h);assert replay(m,pt,sig,h)==ct;r=call(dict(model=m,ct=ct,sigma=sig,h=h,lookahead=chosen),60,'fullkey_'+name);assert r['status']=='SAT';assert read(ROOT/r['output']['path'])['plaintext']==pt;full.append(dict(host=name,result=r,correct=1027))
 write(R/'CONTROLS1184.json',dict(status='PASS',reduced_puzzles=12,exact_key_set_comparisons=36,rows=rows,faults=faults,h_fixed_mutant_caught=hmutantcaught,no_injectivity_mutant_caught=True,mutant=mutant,fullkey=full,lookahead=chosen,binary=pin(G/'bk1184_solver')));clock('stage1_controls_complete',L=chosen)
if __name__=='__main__':main()
