"""Complete reduced known-naming successor-SAT oracle, no Eye inputs."""
from zs1167_sat import *
def main():
 ns=dict(globals());defs(ROOT/'scripts/cm1164_z83.py',{'shift_options'},ns);defs(ROOT/'scripts/cm1164_controls.py',{'brute'},ns);rows=[]
 # Recreate the six1164puzzles independently; each possible supplied naming.
 for case in range(6):
  n=5;A=2;r=random.Random(1164010000+case);rr=random.Random(1164010000+case);reset=list(range(n));rr.shuffle(reset);B=bank(n,A);d=[rr.choice([v for v in range(n) if (B[a]-v)%n not in B]) for a in range(A)];key=dict(n=n,A=A,reset=reset,bank=B,shifts=d);pt=[[r.randrange(A) for _ in range(6)],[r.randrange(A) for _ in range(5)]];ct=emit(key,pt);expected=ns['brute'](ct,n,A);actual=set()
  for naming in itertools.permutations(range(n)):
   out=solve(dict(ciphertext=ct,n=n,A=A,supplied_naming=list(naming)),True)
   actual.update((tuple(row[:n]),tuple(row[n:n+A])) for row in out['key_rows'])
  assert actual==expected,(case,len(actual),len(expected));rows.append(dict(case=case,complete_key_set_equal=True,keys=len(actual)))
 full=[]
 for case in range(2):
  seed=1167040000+case;k=draw(seed);r=random.Random(seed);pt=[[r.randrange(27) for _ in range(n)] for n in L];ct=emit(k,pt);out=solve(dict(ciphertext=ct,supplied_naming=k['reset'],supplied_shifts=k['shifts']));o=decode(out,dict(ciphertext=ct,supplied_naming=k['reset'],supplied_shifts=k['shifts']));assert o['plaintext']==pt;full.append(dict(case=case,correct=1027,seconds=out['seconds']))
 prod=solve(dict(ciphertext=[[0,0]],n=5,A=2,supplied_naming=list(range(5))));mut=solve(dict(ciphertext=[[0,0]],n=5,A=2,supplied_naming=list(range(5)),mutant=True));assert prod['status']=='UNSAT' and mut['status']=='SAT'
 write(R/'SAT_CONTROLS1167.json',dict(status='PASS',reduced=rows,full_key=full,mechanism_off=dict(production=prod['status'],mutant=mut['status']),solver=pin(ROOT/'scripts/zs1167_sat.py')))
if __name__=='__main__':main()
