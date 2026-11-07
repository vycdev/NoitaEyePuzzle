"""Independent finite image checks before any exact Eye key-set verdict."""
from ra1156_solver import *
from ra1156_admin import before,bounded

def oracle():
 prior=set()
 def collect(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if isinstance(v,str) and 'sha256' in k and re.fullmatch('[0-9a-f]{64}',v):prior.add(v)
    else:collect(v)
  elif isinstance(x,list):
   for v in x:collect(v)
 for item in read(R/'RESERVATIONS1156.json')['metadata']:collect(read(ROOT/item['path']))
 collect(read(ROOT/'results/rotdec_1155_20261107/SOURCES1155.json'))
 selected=[b[k]['sha256'] for b in read(R/'SOURCES1156.json')['books'] for k in ['raw','normalized']];assert len(set(selected))==16 and not set(selected)&prior
 write(R/'FRESH_HASH_AUDIT1156.json',dict(status='PASS',prior_metadata_hashes=len(prior),selected_raw_normalized_hashes=selected,scope='Allowed1151/1153/1154/1155reservation metadata and1155source metadata only; IDs prospectively disjoint including unused reserves.'))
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
 rng30=random.Random(1156000950);pt30=[[rng30.randrange(30) for _ in range(k)] for k in L];key30=draw_key(CL,1156000951,A=30);ct30=independent(CL,key30,pt30)
 o30=solve(ct30,pt=pt30,A=30,cap=10,fixed=dict(H=inverse(key30['rotors'][0]),Z=inverse(key30['output']),dials=sum(key30['initials'],[])));assert o30['status']=='SAT' and o30['support']==30
 from ra1156_eye import name30
 named30=name30(o30);assert independent(CL,named30['key'],named30['plaintext'])==ct30==literal(CL,named30['key'],named30['plaintext'])
 write(G/'outputs/fullkey_A30.json',dict(ciphertext=ct30,plaintext=pt30,planted_key=key30,output=o30,named_output=named30))
 write(R/'LEGALITY_CONTROLS1156.json',dict(status='PASS',A30_fullsize_control=dict(characters=1027,status='PASS',named_reencrypts=True,output=pin(G/'outputs/fullkey_A30.json')),prime=5,complete_fixed_bank_key_images=len(perms)**2,distinct_ciphertexts=len(image),selected_positive_packets=24,proved_negative_packets=24,rows=rows,different_phase_copy_counterexample=dict(plaintext=[[0,0,0],[0,0,0]],ciphertext=toy,key=toykey,relabelled_isomorph=False),qualification='Complete independent physical image over all5!wirings and5!namings for a sixcell repeated-letter packet. Twenty-four positive and24periodicity-breaking negative packets test exact unknown-key search. Repeated-letter t0/t5 must emit identically for any legal production key.'))

def run():
 before('stage3_exact_legality_controls');c=bounded('ra1156_legality_controls.py',['oracle'],seconds=120);assert c['status']=='DONE',c
 before('stage3_legality_controls_complete');checkpoint('stage3 independent finite exact legality image checks')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
