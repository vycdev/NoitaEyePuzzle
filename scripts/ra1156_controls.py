"""Exhaustive reduced packet algebra, fault witnesses and exact decoder checks."""
from ra1156_solver import *
from ra1156_admin import before,bounded

def algebra():
 rows=[]
 for n in [5,7,11]:
  count=0;equal=0;support=0
  # Every three-cell ciphertext and body phase for two fixed arbitrary keys.
  for seed in [1156000100,1156000101]:
   key=draw_key(CL,seed,n=n,A=n,bodies=2);H=inverse(key['rotors'][0]);Z=inverse(key['output']);cycle_check(H)
   for d in range(n):
    key['initials']=[[0],[d]]
    for cs in itertools.product(range(n),repeat=3):
     ct=[list(cs[:2]),list(cs[2:])];ss=[0,1,d];v=[(H[(Z[c]+s)%n]-s)%n for c,s in zip(cs,ss)];pt=[v[:2],v[2:]]
     k=key|dict(bank=list(range(n)));assert independent(CL,k,pt,n)==ct==literal(CL,k,pt,n)
     us=[(Z[c]+s)%n for c,s in zip(cs,ss)];W=key['rotors'][0]
     for i,j in itertools.combinations(range(3),2):
      rhs=W[(H[us[i]]+ss[j]-ss[i])%n];assert (v[i]==v[j])==(us[j]==rhs);equal+=1
     for A in [2,3]:
      legal=len(set(v))<=A
      if legal:assert certify(ct,H,Z,[0,d],A=A,n=n)['exact_reencrypts']
      support+=1
     count+=1
  rows.append(dict(prime=n,arbitrary_keys=2,relative_dials=n,all_ciphertexts_per_dial=n**3,packets=count,equality_iff_checks=equal,support_iff_checks=support))
 write(R/'ALGEBRA1156.json',dict(status='PASS',rows=rows,proof='u=W(Bp+s). A=W tau W^-1 so A^(sj-si)ui=W(Bpi+sj), equal to uj iff Bpi=Bpj iff pi=pj. Conversely v=H(Zc+s)-s. A bank exists iff its support has size<=A; choose an injection naming these values and complete unused entries. Equal-cell differences eliminate all bank variables. H bijectivity gives exactly one n-cycle. Exhaustive scope is every3cell packet and relative phase for2fixed arbitrary keys per prime, not an n!key census.'))

def faults():
 n=5;key=dict(bank=[0,1],output=list(range(n)),rotors=[[0,2,1,4,3]],initials=[[0]],end=list(range(n)),cam=[]);pt=[[0,0,0]];ct=independent(CL,key,pt,n)
 assert literal(CL,key,pt,n,'omit_exit_shift')!=ct
 H=inverse(key['rotors'][0]);Z=inverse(key['output']);fixed=dict(H=H,Z=Z,dials=[0]);disabled=literal(CL,key,pt,n,'disabled_stepping');assert disabled==[[0,0,0]]
 o=solve(disabled,pt=pt,A=2,n=n,cap=3,fixed=fixed);assert o['status']=='UNSAT',o
 good=solve(ct,pt=pt,A=2,n=n,cap=3,fixed=fixed);assert good['status']=='SAT',good
 badH=H[:];badH[1]=badH[0];bad=solve(ct,pt=pt,A=2,n=n,cap=3,fixed=dict(H=badH,Z=Z,dials=[0]));assert bad['status']=='UNSAT',bad
 write(R/'FAULTS1156.json',dict(status='PASS',fault1='Omitted physical exit shift disagrees with independent encrypter on fixed key.',fault2='Duplicate inverse-wiring contacts make permutation completion UNSAT.',fixed_key=key,plaintext=pt,production=ct,disabled=disabled,production_accepts=good['status'],production_rejects_disabled=o['status'],mutant_accepts_disabled=True,bad_bijection=bad['status'],qualification='Disabled stepping is tested under the same supplied key. With arbitrary keys its simple-substitution images are contained in production (identity wiring), so an unknown-key mutant-only witness cannot exist.'))

def decoder():
 rows=[]
 for n in [5,7,11]:
  for case in range(4):
   rng=random.Random(1156000300+case);A=3;pt=[[rng.randrange(A) for _ in range(n+3)] for b in range(2)];key=draw_key(CL,1156000400+case,n=n,A=A,bodies=2);ct=independent(CL,key,pt,n)
   o=solve(ct,pt=pt,n=n,A=A,cap=8);assert o['status']=='SAT',(n,case,o);assert independent(CL,o['key'],o['plaintext'],n)==ct;assert o['plaintext']==pt
   rows.append(dict(n=n,case=case,status=o['status'],seconds=o['seconds'],custom=o.get('custom'),reencrypts=True))
 write(R/'DECODER_CONTROLS1156.json',dict(status='PASS',rows=rows))

def fullkey():
 rows=[]
 for case in range(2):
  rng=random.Random(1156000500+case);pt=[[rng.randrange(27) for _ in range(k)] for k in L];key=draw_key(CL,1156000600+case);ct=independent(CL,key,pt);H=inverse(key['rotors'][0]);Z=inverse(key['output']);ds=sum(key['initials'],[])
  o=solve(ct,pt=pt,A=27,cap=20,fixed=dict(H=H,Z=Z,dials=ds));assert o['status']=='SAT',o
  write(G/f'outputs/fullkey_{case}.json',dict(ciphertext=ct,plaintext=pt,planted_key=key,output=o));rows.append(dict(case=case,characters=1027,seconds=o['seconds'],output=pin(G/f'outputs/fullkey_{case}.json')))
 write(R/'FULLKEY_CONTROLS1156.json',dict(status='PASS',rows=rows))

def run():
 before('stage1_controls')
 for job,cap in [('algebra',150),('faults',30),('decoder',120),('fullkey',60)]:
  c=bounded('ra1156_controls.py',[job],seconds=cap);assert c['status']=='DONE',c
 before('stage1_controls_complete')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
