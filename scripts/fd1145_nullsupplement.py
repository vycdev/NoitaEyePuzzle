"""Supplemental strict null constructor; no fresh-gate credit after v1 cap.

The first frozen1084rejection run failed10000/10000 on boundary doubles.
This alternative stays in exactly the declared four-cell-block support and
checks every invariant, but has a different sampling law. No mixing or
randomization significance is claimed. Original failure remains a WALL.
"""
from fd1145_campaign import *
def swap_null(parent,seed):
 import fd1145_campaign as camp
 camp.null_prepare();hits=camp.independent_detect(parent);fixed=[set(range(max(fork(min(i,j),max(i,j)) for j in range(9) if j!=i)+1)) for i in range(9)]
 for b in [0,1]:fixed[b].update(range(49))
 for h in hits:
  for b,s in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
 runs=[]
 for b,row in enumerate(parent):
  s=0
  while s<len(row):
   if s in fixed[b]:s+=1;continue
   t=s+1
   while t<len(row) and t not in fixed[b]:t+=1
   blocks=[p for p in range(s,t-3,4)]
   if len(blocks)>=2:runs.append((b,blocks))
   s=t
 rng=random.Random(seed);child=copy.deepcopy(parent);accepted=0
 for attempt in range(20000):
  b,blocks=rng.choice(runs);p,q=rng.sample(blocks,2);r=child[b];r[p:p+4],r[q:q+4]=r[q:q+4],r[p:p+4]
  if any(a==z for a,z in zip(r,r[1:])):r[p:p+4],r[q:q+4]=r[q:q+4],r[p:p+4];continue
  accepted+=1
  changes=sum(a!=z for a,z in zip(flatten(parent),flatten(child)))
  if attempt>=127 and changes>=30 and pattern(flatten(parent))!=pattern(flatten(child)):break
 else:raise RuntimeError('Supplement20000swapbudgetexhausted')
 checks_=dict(lengths=list(map(len,child))==L,histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child)),forks=all(lcp(child[i],child[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK,no_doubles=not any(a==b for row in child for a,b in zip(row,row[1:])),fixed=all(child[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),isomorphs=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']]) for h in hits),not_common_renaming=pattern(flatten(parent))!=pattern(flatten(child)),changed_inside_Hstar=changes>=30)
 assert all(checks_.values()),checks_
 return child,dict(seed=seed,attempt=attempt,accepted_swaps=accepted,changes=changes,checks=checks_,fixed_positions=[sorted(s) for s in fixed],detected_blocks=[{k:h[k] for k in ['i','j','s','t','u','v','n']} for h in hits],law='Supplemental persistent random4cellblock transpositions; reject each move creating a boundary double; final>=30changes and changed global equality. Not the frozen1084rejection law; no pilot/gate promotion or mixing claim.',fresh_gate_credit=False)

def freeze_amendment():
 clock('stage3_null_supplement_freeze_before')
 write(R/'NULL_SUPPLEMENT_FREEZE1145.json',dict(status='DIAGNOSTIC_ONLY_BEFORE_ANY_SOLVER_OUTPUT',original_failure=pin(R/'NULL_BUILD_DIAGNOSTIC1145.json'),original_protocol=pin(R/'POWER_PROTOCOL1145.json'),change='Retain the10000attemptfailure; when a frozen strict-null build fails, construct a supplemental strict null by persistent4cellblock swaps. Same seeds, same plant source/key, same horizon and allmatching invariants. It is a changed sampling law and earns0freshpower/gatecredit.',runtime=pin(Path(__file__)),source_inputs='Partially generated case0 is byte-replayed; no model/seed/source tuning or solver output has occurred.',gate_authorization='None. All3diagnosticpilots remainWALL if their exact nulls are legal, regardless of the constructor supplement.'))
 checkpoint('stage3 preserve frozen null failure and freeze diagnostic-only strict swap supplement')

def generate_rest():
 clock('stage3_inputs_retry_before');frozen(R/'NULL_SUPPLEMENT_FREEZE1145.json');prepare_metrics();null_prepare();books=read(R/'SOURCES1145.json')['books'];records=[]
 for i in range(4):
  seed=1145100000+i;pt,prov=prose(seed,books[i]);assert pt is not None,prov
  tc,tkey,tprov=transposition_plant(pt,seed);S=list(range(83));random.Random(seed+3000).shuffle(S);tct=[[S[g] for g in row] for row in tc];tkey=dict(sigma=S,permutation=tkey)
  pct,pprov=target(seed+2000,False);assert all(checks(metrics(pct)).values()),checks(metrics(pct))
  for model in FAMILIES:
   ct=tct if model=='DIGIT_TRANS_NAMED' else pct;key=tkey if model=='DIGIT_TRANS_NAMED' else key_for(model,pt,ct)
   assert dispatch_encrypt(model,key,pt)==ct and dispatch_literal(model,key,pt)==ct
   ip=G/f'inputs/power_{model}_{i}.json';ap=G/f'answers/power_{model}_{i}.json';old=ip.read_bytes() if ip.exists() else None;write(ip,dict(ciphertext=ct));assert old is None or old==ip.read_bytes(),'REPLAY_CHANGED_INPUT'
   write(ap,dict(seed=seed,book=books[i]['book'],plaintext=pt,key=key,source=prov,ciphertext_factory=tprov if model=='DIGIT_TRANS_NAMED' else pprov));failed=False
   try:child,cert=null(ct,1145150000+i)
   except RuntimeError as e:
    failed=True;child,cert=swap_null(ct,1145150000+i);cert['frozen_builder_failure']=str(e)
   np_=G/f'inputs/null_{model}_{i}.json';cp=G/f'outputs/null_certificate_{model}_{i}.json';write(np_,dict(ciphertext=child));write(cp,cert)
   records.append(dict(model=model,case=i,seed=seed,input=pin(ip),answer=pin(ap),null_seed=1145150000+i,null_input=pin(np_),null_certificate=pin(cp),plant_metrics=metrics(ct),null_changes_inside_Hstar=cert['changes'],null_constructor='SUPPLEMENT_NO_FRESH_POWER_CREDIT' if failed else 'FROZEN1084',frozen_null_builder_exhausted=failed))
 write(R/'POWER_INPUT_SEAL1145.json',dict(status='SEALED_BEFORE_SOLVING',records=records,protocol=pin(R/'POWER_PROTOCOL1145.json'),supplement=pin(R/'NULL_SUPPLEMENT_FREEZE1145.json'),source_law_failures_retained=True,procedural_blinding='One executor; ciphertext/model-only separate solver process. No OSsecrecy or independenthumanblinding. Outputs not opened before thisseal.'))
 clock('stage3_inputs_complete',plants=12,nulls=12,supplemented_nulls=sum(r['frozen_null_builder_exhausted'] for r in records));checkpoint('stage3 seal12plants12strictnulls with frozen-builder failures preserved')
if __name__=='__main__':globals()[sys.argv[1]]()
