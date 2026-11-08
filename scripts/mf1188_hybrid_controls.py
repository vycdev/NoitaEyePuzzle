"""Complete keyset tests of disjoint h-first buckets, no new development draws."""
from mf1188_common import *
from mf1188_controls import tiny,brute

def main():
 ran=read(R/'HYBRID1188.json')['ran'];rows=[]
 for i in range(4 if ran else 0):
  seed=1188002000+i;m=tiny(seed);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(m,pt,sig,h);expected=brute(m,ct)
  r=call(dict(model=m,ct=ct,enumerate=True,lookahead=2,hybrid=3,prior=[0,1,2]),30,f'hybrid_complete_control_{i}');o=read(ROOT/r['output']['path']);assert set(o['keysets'])==expected and o['status']=='UNSAT' and o['hybrid_buckets']==8,(r,o);rows.append(dict(case=i,keys=len(expected),result=r))
 write(R/'HYBRID_CONTROLS1188.json',dict(status='PASS',ran=ran,complete_keyset_cases=len(rows),buckets_per_case=8,rows=rows))
 m=tiny(1188004100);rng=random.Random(1188004100);sig=list(range(5));rng.shuffle(sig);h=[0,1,0];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(m,pt,sig,h);expected=brute(m,ct)
 r=call(dict(model=m,ct=ct,enumerate=True,hmutant=True,lookahead=2),30,'inherited_hfixed_mutant');bad=set(read(ROOT/r['output']['path'])['keysets']);assert bad!=expected
 mut=call(dict(model=m,ct=[[0],[1]],crib=[[0],[0]],noninjective_mutant=True,mutant=True,lookahead=2),30,'inherited_noninjective_mutant');o=read(ROOT/mut['output']['path']);assert o['status']=='SAT' and o['invalid_leaf_namings']>0
 try:replay(m,o['plaintext'],o['sigma'],o['h']);raise RuntimeError('Noninjective mutant not rejected')
 except AssertionError:pass
 write(R/'INHERITED_MUTANTS1188.json',dict(status='PASS',h_fixed_mutant_caught=True,noninjective_mutant_caught=True,hfixed=r,noninjective=mut,expected_key_count=len(expected),mutated_key_count=len(bad)))
if __name__=='__main__':main()
