"""Independent finite image checks before any exact Eye key-set verdict."""
from ra1156_solver import *
from ra1156_admin import before,bounded

def oracle():
 n=5;pt=[[0]*(n+1)];image=set();perms=list(itertools.permutations(range(n)))
 toykey=dict(bank=[0],output=list(range(n)),rotors=[[0,2,1,4,3]],end=list(range(n)),initials=[[0],[1]],cam=[])
 toy=independent(CL,toykey,[[0,0,0],[0,0,0]],n);assert toy==[[0,1,4],[1,4,1]] and pattern(toy[0])!=pattern(toy[1])
 # Bank contact0 is without loss by input-boundary translation.
 for W in perms:
  for O in perms:
   key=dict(bank=[0],output=list(O),rotors=[list(W)],end=list(range(n)),initials=[[0]],cam=[])
   image.add(tuple(independent(CL,key,pt,n)[0]))
 rng=random.Random(1156000900);positive=rng.sample(sorted(image),24);negative=[]
 for cs in positive:
  q=list(cs);q[-1]=(q[0]+1)%n;negative.append(tuple(q))
 assert all(c not in image for c in negative)
 rows=[]
 for want,packets in [('SAT',positive),('UNSAT',negative)]:
  for cs in packets:
   o=solve([list(cs)],pt=pt,A=2,n=n,cap=3);assert o['status']==want,(cs,o)
   rows.append(dict(ciphertext=list(cs),expected=want,status=o['status'],seconds=o['seconds']))
 write(R/'LEGALITY_CONTROLS1156.json',dict(status='PASS',prime=5,complete_fixed_bank_key_images=len(perms)**2,distinct_ciphertexts=len(image),selected_positive_packets=24,proved_negative_packets=24,rows=rows,different_phase_copy_counterexample=dict(plaintext=[[0,0,0],[0,0,0]],ciphertext=toy,key=toykey,relabelled_isomorph=False),qualification='Complete independent physical image over all5!wirings and5!namings for a sixcell repeated-letter packet. Twenty-four positive and24periodicity-breaking negative packets test exact unknown-key search. Repeated-letter t0/t5 must emit identically for any legal production key.'))

def run():
 before('stage3_exact_legality_controls');c=bounded('ra1156_legality_controls.py',['oracle'],seconds=120);assert c['status']=='DONE',c
 before('stage3_legality_controls_complete');checkpoint('stage3 independent finite exact legality image checks')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
