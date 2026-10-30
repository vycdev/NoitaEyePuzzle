from structured_support739 import *
from second739 import codec
from analysis739 import gaps
clock('stage1_exact_support_before');cert=[]
for row in load(D/'STRUCTURED_SUPPORT.json')['rows']:
 if row['m']!=3:continue
 A=row['A'];I=np.arange(83);P=np.array([list(I),*row['P_generators']]);cls=row['class_assignment'];Pa=P[cls];back=np.argsort(Pa,axis=1);V=np.array([[[back[h,back[a,Pa[h,Pa[a,x]]]] for x in range(83)] for a in range(A)] for h in range(A)]);U=(V+32)%83
 z=expectation(U,A,True);assert Fraction(z['Omega_exact'])<Fraction(1,5)
 k=dict(id='CAGE_COMMUTATOR_c32',kind='CAGE',law='CAGE_COMMUTATOR',A=A,n=83,c=32,trial=739047000+A,deck=list(map(int,I)),letter_map=list(range(A)),T=[list(map(int,I))]*3,P=Pa.tolist(),pair=[])
 for p in k['P']:assert sorted(p)==list(range(83)) and max(p[:A])<A
 save('commutator_A'+str(A)+'_key.json',k,G);rng=random.Random(739047000+A);S=[]
 for rep in range(16):
  for n in load(D/'DIAL.json')['lengths']:
   w=[rng.randrange(A) for _ in range(n)];s=codec(k,w);assert codec(k,s,True)==w;S.append(s)
 measured=gaps(S);assert abs(measured['Omega']-z['Omega'])<.04
 cert.append(dict(A=A,law=k['law'],key=pin(G/('commutator_A'+str(A)+'_key.json')),exact=z,independent_physical_iid=measured,key_mass_lower_bound='(A! (83-A)!)^-(A-1)',claim='strictly positive mass under full independent uniform cage-table law; not a claim of PRNG-seed reachability'))
save('EXACT_SUPPORT_CERTIFICATES.json',dict(status='PASS',cases=cert,expected_ratio_not_mean_of_ratios=True,body_reset_and_stationary_previous_index_handled_separately=True));clock('stage1_exact_support_checkpoint')
