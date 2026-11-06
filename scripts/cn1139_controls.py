"""Exact naming-set comparisons, crib-off regression and proven wrong cribs."""
from cn1139_runner import *
def agrees(pt,crib):return pt is not None and all(all(a<0 or a==b for a,b in zip(c,r)) for c,r in zip(crib,pt))
def check_keys(m,ct,r,crib):
 for k in r['keys']:
  pt=literal_decrypt(m,ct,k['inverse_naming']);assert agrees(pt,crib);assert encrypt(m,pt,inverse(k['inverse_naming']))==ct

def main():
 clock('stage1_controls_before');pushed(R/'PINS1139.json');build();members=read(R/'MEMBERS1139.json');frozen=read(LANE2/'generated/m90_1108/frozen_members.json');assert all(m==model(m['family'],m['key']) for m in members);assert all(m in members for m in frozen)
 reduced=[];blocks=[];expected=[];faults=[];exhaustive=[]
 for fi,family in enumerate(FAMILIES):
  for j in range(12):
   case=12*fi+j;m=model(family,j%4,n=7,A=3);x=synthetic(m,1139110000+case,lengths=[7,6,5] if j<6 else [2,2,2],copies=False);ct=x['ciphertext'];crib=[r[:min(len(r),2+(j%3))] for r in x['plaintext']];off=set();on=set();plain=[]
   for inv in itertools.permutations(range(7)):
    pt=literal_decrypt(m,ct,list(inv))
    if pt is not None:
     off.add(inv);plain.append(pt)
     if agrees(pt,crib):on.add(inv)
   assert tuple(inverse(x['naming'])) in off&on
   jobs=[dict(label=f'c{case}_off',seconds=30),dict(label=f'c{case}_on',seconds=30,crib=crib)]
   blocks.append((m,ct,jobs));expected.extend([off,on]);exhaustive.append((m,ct,crib,plain));reduced.append(dict(case=case,family=family,enumerated=5040,without_crib=len(off),with_crib=len(on)))
   if case%12==0:print('ENUMERATED',family,flush=True)
 rows,rec=run_blocks(blocks,'controls')
 for (m,ct,jobs),rr,ee in zip(blocks,[rows[i:i+2] for i in range(0,len(rows),2)],[expected[i:i+2] for i in range(0,len(expected),2)]):
  for job,r,ex in zip(jobs,rr,ee):
   assert r['status']!='CAPPED';assert expand(m,ct,r)==ex,'FAILED_CONTROL_COMPLETE_SET';check_keys(m,ct,r,job.get('crib',[[] for _ in ct]))
 shuffled=[]
 for m,ct,jobs in blocks:shuffled.append((m,ct,list(reversed(jobs))))
 repeated,repeat=run_blocks(list(reversed(shuffled)),'controls_shuffled');by={r['label']:r for r in rows}
 assert all(r['keys']==by[r['label']]['keys'] and r['nodes']==by[r['label']]['nodes'] and r['status']==by[r['label']]['status'] for r in repeated),'FAILED_CONTROL_JOB_STATE'
 for case in range(4):
  m,ct,c,plain=exhaustive[case*12];bad=copy.deepcopy(c);candidate=None
  # Independently enumerate all possible first-body complete cribs first.
  for word in itertools.product(range(3),repeat=len(ct[0])):
   trial=[list(word)]+[[] for _ in ct[1:]]
   if not any(agrees(p,trial) for p in plain):candidate=trial;break
  assert candidate is not None
  proof=G/f'controls/fault{case}_proof_before_call.json';write(proof,dict(method='All5040physical namings enumerated before consumer call; no legal decode agrees with the supplied wrong first-body crib.',total_namings=5040,legal_namings=len(plain),crib=candidate,matching_legal_namings=0))
  rr,receipt=run_blocks([(m,ct,[dict(label=f'fault{case}',crib=candidate,seconds=30)])],f'fault{case}');assert rr[0]['status']=='EMPTY' and not rr[0]['keys'],'FAILED_CONTROL_UNCAUGHT_WRONG_CRIB';faults.append(dict(case=case,proof=pin(proof),receipt=receipt,nodes=rr[0]['nodes']))
 full=[]
 for i in range(4):
  m=members[i*29];x=synthetic(m,1139120000+i);crib=[r[:n] for r,n in zip(x['plaintext'],SHAPES[151])];p=G/f'controls/full{i}.json';write(p,x)
  rr,receipt=run_blocks([(m,x['ciphertext'],[dict(label=f'full{i}',crib=crib,naming=inverse(x['naming']),seconds=30)])],f'full{i}');r=rr[0];assert r['status']=='COMPLETE' and len(r['keys'])==1;check_keys(m,x['ciphertext'],r,crib);assert literal_decrypt(m,x['ciphertext'],r['keys'][0]['inverse_naming'])==x['plaintext'];full.append(dict(case=i,member=m['name'],packet_answer=pin(p),receipt=receipt,exact=True))
 old=read(ROOT/'results/cribname_1134_20261106/CONTROLS1134.json');mutants=[]
 for i in range(8):
  m=model(FAMILIES[i%8],i%4,n=7,A=3);x=synthetic(m,1112100000+i,lengths=[7,6,5],copies=False);rr,receipt=run_blocks([(m,x['ciphertext'],[dict(label=f'mutant{i}',seconds=30)])],f'mutant{i}',origin=False);r=rr[0];assert r['status']!='CAPPED' and r['nodes']==old['crib_off_mutants'][i]['nodes'],'FAILED_CONTROL_1134_NODE_COUNT';mutants.append(dict(case=i,family=m['family'],nodes=r['nodes'],historical_nodes=old['crib_off_mutants'][i]['nodes'],receipt=receipt))
 probes=[]
 for i in range(6):
  m=members[i];x=synthetic(m,1139130000+i);rr,receipt=run_blocks([(m,x['ciphertext'],[dict(label=f'cap{i}',seconds=.003,cap=10000000)])],f'cap{i}');r=rr[0];assert r['status']=='CAPPED' and r['seconds']<=.103;probes.append(dict(case=i,seconds=r['seconds'],reason=r['reason']))
 write(R/'CONTROLS1139.json',dict(status='PASS',reduced_packets=96,per_family=12,exhaustive_namings_per_packet=5040,conditioned_and_unconditioned_sets=192,shuffled_repeats=192,reduced=reduced,receipts=[rec,repeat],full_size_supplied=full,wrong_crib_faults=faults,crib_off_mutants=mutants,cap_probes=probes,disagreements=0,fixes=0,frozen1108subset=61,unchanged1109members=122,binary=pin(G/'batch'),soundness=pin(R/'SOUNDNESS1139.md')))
 clock('stage1_controls_complete',sets=192,full=4,faults=4,mutants=8);checkpoint('stage1 exhaustive naming crib controls mutants and soundness')
if __name__=='__main__':
 try:main()
 except AssertionError as e:
  write(R/'FAILED_CONTROL1139.json',dict(status='FAILED_CONTROL',reason=str(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),Eye_reads=0));raise
