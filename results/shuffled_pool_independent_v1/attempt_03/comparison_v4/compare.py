import hashlib,json,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
D=ROOT/'results/shuffled_pool_independent_v1/attempt_03'
C=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):
 with Path(p).open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,indent=2);f.write('\n')
marker=json.loads((C/'STARTED.json').read_text(encoding='utf-8-sig'))
rootpath=ROOT/'results/shuffled_pool_pair_actual_v1'
assert sha(rootpath/'result.json')==marker['expected_producer_result_sha256']
assert sha(ROOT/marker['input_path'])==marker['input_sha256_from_brief']
a=json.loads((D/'result.json').read_text(encoding='utf-8-sig'))
b=json.loads((rootpath/'result.json').read_text(encoding='utf-8-sig'))
assert a['pair_count']==len(b['labels'])*(len(b['labels'])-1)//2==3403
assert a['compatible_edges']==b['compatible_edges']
aa={int(k):set(v) for k,v in a['adjacency'].items()}; bb={int(k):set(v) for k,v in b['adjacency'].items()}
assert aa==bb
ca={tuple(x['pair']):x for x in a['incompatible_pairs']}; cb={tuple(x['pair']):x for x in b['incompatible_pairs']}
assert set(ca)==set(cb) and len(ca)+a['compatible_edges']==3403
rows0=json.loads((ROOT/marker['input_path']).read_text(encoding='utf-8-sig'))['body_rows']; rows=[r for _,r in rows0]
assert [n for n,_ in rows0]==a['body_names']
rootchosen=b['independent_set']; assert len(rootchosen)==b['required_pools_at_least']
pairchecks=0
for witness in b['selected_pair_witnesses']:
 pair=tuple(witness['pair']); assert pair in cb and pair[0] not in bb[pair[1]]
 body=witness['body']; row=rows[body]; proj=[(i,x) for i,x in enumerate(row) if x in pair]
 violations=witness['phase_violations']; assert len(violations)==2
 for phase,v in enumerate(violations):
  k=v['projected_left_rank']; assert k%2==phase
  assert proj[k]==(v['left'],v['repeated']) and proj[k+1][1]==v['repeated']
  assert v['repeated'] in pair and proj[k+1][1]==proj[k][1]
 # Independently recompute full prefix range for the selected pair/body.
 z=[0]
 for _,x in proj:z.append(z[-1]+(1 if x==pair[0] else -1))
 assert max(z)-min(z)>2
 pairchecks+=1
assert pairchecks==len(rootchosen)*(len(rootchosen)-1)//2
# Also validate each root selected pair against the independent saved range witness.
myw={tuple(x['pair']):x for x in a['incompatible_pairs']}
assert all(tuple(x['pair']) in myw for x in b['selected_pair_witnesses'])
out={'status':'PASS','pair_count_compared':3403,'compatible_edges_both':a['compatible_edges'],
 'all_pair_statuses_equal':True,'independent_adjacency_equal':True,
 'independent_conflict_witness_count':len(ca),'producer_conflict_witness_count':len(cb),
 'producer_certificate_size':len(rootchosen),'producer_selected_pair_witnesses_replayed':pairchecks,
 'selected_witnesses_match_independent_range_failures':True,
 'input_sha256':marker['input_sha256_from_brief'],'scope':'Graph and certificate audit only; no model sufficiency or pool recovery claim.'}
write(C/'result.json',out);write(C/'COMPLETION.json',{'status':'PASS','result_sha256':sha(C/'result.json'),'producer_result_sha256':sha(rootpath/'result.json'),'independent_result_sha256':sha(D/'result.json')})
print(json.dumps(out))



