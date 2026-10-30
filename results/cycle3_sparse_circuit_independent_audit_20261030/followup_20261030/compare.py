import json,math,pathlib,os
from audit import P,dump,actions,direct
import random
R=pathlib.Path(os.environ.get('AUDIT_PRODUCER',str(P.parent/'cycle3_sparse_trajectory_factorization_20261030')))
load=lambda p:json.loads(p.read_text())
c=load(P/'CENSUS_SEAL.json');b=load(R/'BARRIER.json');receipts=load(R/'TIMING_RECEIPTS.json')['rows'];cert=load(P/'ORIGINAL_RECONSTRUCTION_SEAL.json')['rows']; own=load(P/'OWN_CERTIFICATE_SEAL.json')['rows']
assert (c['legal_keys'],c['nonempty'],c['empty'],c['sum'])==(b['legal_keys'],b['nonempty_fibres'],b['empty_fibres'],b['complete_projected_key_totals']['baseline'])
assert len(cert)==len(own)==16 and all(x['cnf_hash'] and x['output_hash'] and x['full_signed_clause_check'] for x in cert)
result={}
for arm in ('baseline','variant'):
 o=[x['output'] for x in receipts if x['arm']==arm]
 assert len(o)==8 and all(x['status']=='SAT' for x in o)
 result[arm]={'sat':len(o),'variables':sum(x['variables'] for x in o),'clauses':sum(x['clauses'] for x in o),'total_s':sum(x['end_to_end_s'] for x in o),'phases':{k:sum(x[k] for x in o) for k in ('build_s','serialization_s','load_s','solver_s','extract_s','audit_s')}}
base=result['baseline'];v=result['variant'];result['differences']={'clauses_saved':base['clauses']-v['clauses'],'variables_added':v['variables']-base['variables'],'time_saved_s':base['total_s']-v['total_s'],'ratio':base['total_s']/v['total_s'],'clause_reduction_percent':100*(1-v['clauses']/base['clauses']),'time_reduction_percent':100*(1-v['total_s']/base['total_s'])}
assert (base['variables'],v['variables'],base['clauses'],v['clauses'])==(811654,860356,8992522,6503672)
assert round(base['total_s'],6)==79.660048 and round(v['total_s'],6)==42.440811
# Compare only the allowed post-seal reports. Their exact-key claims are deliberately ignored.
producer_audit=load(R/'AUDIT.json'); paired=load(R/'PAIRED.json'); completion=load(R/'COMPLETION_AUDIT.json')
for ar in producer_audit['rows']:
 x=next(y['output'] for y in receipts if y['seed']==ar['seed'] and y['arm']==ar['arm'])
 assert all(ar[k]==x[k] for k in ('status','clauses','variables','physical'))
for pair in paired['rows']:
 for arm in ('baseline','variant'):
  x=next(y['output'] for y in receipts if y['seed']==pair['seed'] and y['arm']==arm);z=pair['arms'][arm]
  assert all(z[k]==x[k] for k in ('status','clauses','variables','end_to_end_s','build_s','serialization_s','load_s','solver_s','audit_s','extract_s','stats')) and z['valid']
for x in completion['independent_closed_counts']:
 seed=x['seed'];n=20;A=6;key=next(z['output']['key'] for z in receipts if z['seed']==seed);rng=random.Random(seed)
 rng.sample(range(n),n)
 for a in range(A):rng.choice(actions(n,a,A))
 prefix=[i%A for i in range(8)];shared=[rng.randrange(A) for _ in range(8)]
 words=[(prefix+shared)[:z]+[rng.randrange(A) for _ in range(length-z)] for length,z in ((40,16),(48,16),(56,8))]
 cipher=direct(n,words,key['deck'],key['actions']);L=sum(max(i for i,v in enumerate(ct) if v==c) for ct in cipher for c in set(ct));K=sum(len(actions(n,a,A)) for a in range(A));M=sum(map(len,words))
 bv=2*K-A+A*n*(2*n-1)+3*n*n-2*n+L*(2*n-1)
 bc=3*K-3*A+A*n*(3*n-3)+n*K+2*n*(3*n-3)+M+L*(n*n+3*n-3)
 assert x['trajectory_rows']==L and x['complete_actions']==K and x['baseline_variables']==bv and x['baseline_clauses']==bc
 assert x['variant_variables']==bv+3*A*(2*n+1)+3*L and x['variant_clauses']==bc-(n*n-10*n-3)*L+9*A*n+3*K

 for arm in ('baseline','variant'):
  y=next(z['output'] for z in receipts if z['seed']==x['seed'] and z['arm']==arm)
  assert x[arm+'_variables']==y['variables'] and x[arm+'_clauses']==y['clauses']
assert abs(completion['aggregate_clause_reduction']-result['differences']['clause_reduction_percent']/100)<1e-12
assert abs(completion['all_case_capped_ratio']-result['differences']['ratio'])<1e-12
seal=load(R/'OUTPUT_SEAL.json')['rows'];manifest={x['path']:x for x in load(R/'GENERATED_MANIFEST.json')['files']}
for row in receipts:
 x=next(x for x in seal if x['seed']==row['seed'] and x['arm']==row['arm'])
 assert x['hash']==row['sealed_output_hash'] and x['cnf_hash']==row['output']['cnf']
 for suffix,ref in (('.json',x['hash']),('.cnf',x['cnf_hash'])):
  path=f"generated/main/solver/output_{row['seed']}_{row['arm']}{suffix}";assert all(manifest[path][k]==ref[k] for k in ('bytes','sha256'))
result['detailed_report_comparisons']='16 audit rows, 16 paired rows and 8 count rows agree; exact-key fields ignored'
result['producer_report_keys']={'audit':list(producer_audit),'paired':list(paired),'completion':list(completion)}
result['barrier_agrees']=True;result['saved_barrier_fibres']='original missing in both clones; count file independently reconstructed and manifest hash matched by rebuild_check';result['no_timing_rerun']=True
dump(P/'NUMERICAL_COMPARISON.json',result)
