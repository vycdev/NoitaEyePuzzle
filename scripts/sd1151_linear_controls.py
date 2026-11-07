"""Complete reduced-key oracles and full-key replays for the exact clock view."""
from sd1151_linear import *
from sd1151_backtrack import construct
from sd1151_reference import reference,verify
from sd1151_sourcesat import book_pool

def reduced_solve(ct,n=5,A=2):
 D=[set(range(n)) for _ in range(n)]
 for row in ct:
  for t,g in enumerate(row):
   scale=pow(6,t//n,n);D[t%n]&={pow(scale,-1,n)*(g-a)%n for a in range(A)}
 return all(D)
def physical_stream(state,H,n=5):
 x=list(state);out=[]
 for _ in range(H):out.append(x[0]);x=[(x[(j-1)%n]+2*x[j]+3*x[(j+1)%n])%n for j in range(n)]
 return out

def main():
 clock('linear_controls_before');rows=[]
 for case in range(6):
  rng=random.Random(1151097000+case);lens=[5+case%3,4+case%2];ct=[[rng.randrange(5) for _ in range(n)] for n in lens]
  if case%2==0:
   state=[rng.randrange(5) for _ in range(5)];h=physical_stream(state,max(lens));ct=[[(h[t]+rng.randrange(2))%5 for t in range(n)] for n in lens]
  count=0
  for key in itertools.product(range(5),repeat=5):
   h=physical_stream(key,max(lens));count+=all((g-h[t])%5<2 for row in ct for t,g in enumerate(row))
  assert reduced_solve(ct)==bool(count);rows.append(dict(case=case,key_count=5**5,legal_keys=count,complete_key_source_membership=True))
 full=[]
 for case in range(6):
  seed=1151098000+case;key=draw('CA_LINEAR',seed);rng=random.Random(seed+1);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=reference('CA_LINEAR',key,pt);basis=basis_from_state(key['state']);assert state_from_basis(basis)==key['state'];out=solve_linear(ct);assert out['status']=='SAT' and reference('CA_LINEAR',out['key'],out['plaintext'])==ct;full.append(dict(seed=seed,characters=1027,correct=sum(a==b for rr,ss in zip(pt,out['plaintext']) for a,b in zip(rr,ss)),key_basis_bijection=True))
 faults=[]
 for ct,A,proof in [([[0],[27]],27,'At a common reset clock, two emissions differ by at most26source ranks modulo83. Difference27is impossible for a shared seed.'),([[0]*83+[1]],1,'With one source symbol0, s0=0forces s83=6*s0=0, contradicting the final1. An independent-clock mutant wrongly accepts.')]:
  out=solve_linear(ct,A);assert out['status']=='UNSAT';faults.append(dict(proof=proof,result=out))
 write(R/'LINEAR_CONTROLS1151.json',dict(status='PASS',reduced=rows,exhaustive_keys=18750,full_key=full,proved_faults=faults,theorem='J^83=6I by Frobenius in characteristic83 and S^83=I; exact83x83Krylov matrix inversion certifies a bijection of physical states and observable coordinates. This changes no encoder, alphabet, key count, source grammar or thresholds.'))
 key=nice_key();z,r=construct('CA_LINEAR',key,[book_pool()[0]],seconds=30,seed=1151098800,leaf_limit=4)
 if z:verify(z);p=G/'witnesses/CA_LINEAR_G_NAT.json';write(p,z);r.update(verdict='WITNESS',artifact=pin(p))
 else:r['verdict']='CAP'
 write(R/'LINEAR_SOURCE1151.json',r);print('LINEAR_SOURCE',r['verdict'],r.get('prunes'),flush=True);clock('linear_controls_complete')
if __name__=='__main__':main()
