from kb1185_model import *
def main():
 clock('stage1_controls_before');rows=[]
 for i in range(12):
  rng=random.Random(1185000000+i);m=recipe('TOPDECK',3,n=5+i%2,A=2);sig=list(range(m['n']));rng.shuffle(sig);h=[rng.randrange(3) for _ in range(2)];pt=[[rng.randrange(2) for _ in range(3+i%2)] for b in range(2)];ct=scalar(m,pt,sig,h)
  expected,maps,keys=exhaustive(m,ct);o=call_engine(m,ct,f'reduced_{i}',cap=60,mode=2,uniform=True);actual={tuple(map(tuple,w['plaintext'])) for w in o['witnesses']};assert expected==actual,(i,len(expected),len(actual));rows.append(dict(case=i,n=m['n'],source_sequences=len(expected),compatible_complete_keys=keys,leaves=len(o['witnesses']),status='PASS',output=o['output']))
 # Independent adjacent-range fault proof before asking the exact engine.
 faults=[]
 for i in range(2):
  m=dict(name='reduced_fault',n=6,A=2,K=3,bank=[0,3],actions=[[(x+d)%6 for x in range(6)] for d in (1,2,4)])
  ct=[[i,i]];checks=[m['bank'][a]!=U[m['bank'][b]] for a,b in itertools.product(range(2),repeat=2) for U in m['actions']];assert all(checks)
  expected,_,_=exhaustive(m,ct);assert not expected
  o=call_engine(m,ct,f'fault_{i}',cap=60,mode=2,uniform=True);assert o['status']=='UNSAT';faults.append(dict(case=i,premise='Equal adjacent glyphs require B[a]=U_h[a](B[b]); all 12 bank/action pairs are unequal.',independent_pair_checks=len(checks),brute_force_empty=True,engine=o['status']))
 # Generic Hall oracle versus permutation enumeration, including deficient
 # subsets with no empty individual domain. The production specialization
 # has only singleton/free domains, so singleton collision is the Hall test.
 def matching(ds,n):
  match=[-1]*n
  def aug(x,seen):
   for y in range(n):
    if ds[x]>>y&1 and y not in seen:
     seen.add(y)
     if match[y]<0 or aug(match[y],seen):match[y]=x;return True
   return False
  return all(aug(x,set()) for x in range(n))
 hr=random.Random(1185010000)
 for i in range(120):
  n=3+i%4;ds=[hr.randrange(1,1<<n) for _ in range(n)];assert matching(ds,n)==any(all(ds[x]>>p[x]&1 for x in range(n)) for p in itertools.permutations(range(n)))
 write(R/'CONTROLS1185.json',dict(status='PASS',reduced=rows,faults=faults,hall_random=120,scope='Exact exhaustive text-set equivalence. Beam truncation is never an UNSAT certificate. Supplied-key and mutants follow on full-size dev packet.'))
 clock('stage1_controls_complete',reduced=12,faults=2)
if __name__=='__main__':main()
