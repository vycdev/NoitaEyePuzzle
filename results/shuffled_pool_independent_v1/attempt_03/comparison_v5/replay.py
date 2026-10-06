import hashlib,json,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
D=ROOT/'results/shuffled_pool_independent_v1/attempt_03'
C=Path(__file__).resolve().parent

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,x):
 with Path(p).open('x',encoding='utf-8',newline='\n') as f: json.dump(x,f,indent=2); f.write('\n')

m=json.loads((C/'STARTED.json').read_text(encoding='utf-8-sig'))
rootdir=ROOT/'results/shuffled_pool_pair_actual_v1'
assert sha(rootdir/'result.json')==m['producer_result_sha256']
assert sha(ROOT/m['input_path'])==m['input_sha256']
assert sha(D/'result.json')==m['independent_result_sha256']
assert sha(D/'corrected_certificate.json')==m['corrected_certificate_sha256']
a=json.loads((D/'result.json').read_text(encoding='utf-8-sig'))
b=json.loads((rootdir/'result.json').read_text(encoding='utf-8-sig'))
assert len(b['labels'])*(len(b['labels'])-1)//2==3403
assert a['pair_count']==3403 and a['compatible_edges']==b['compatible_edges']
aa={int(k):set(v) for k,v in a['adjacency'].items()}; bb={int(k):set(v) for k,v in b['adjacency'].items()}
assert aa==bb
ca={tuple(x['pair']):x for x in a['incompatible_pairs']}; cb={tuple(x['pair']):x for x in b['incompatible_pairs']}
assert set(ca)==set(cb) and len(ca)+a['compatible_edges']==3403
chosen=list(b['independent_set']); chosen_set=set(chosen)
assert len(chosen)==len(chosen_set)
assert len(b['selected_pair_witnesses'])==len(list(itertools.combinations(chosen,2)))
wpairs=[tuple(w['pair']) for w in b['selected_pair_witnesses']]
assert len(wpairs)==len(set(wpairs))
assert set(wpairs)==set(itertools.combinations(sorted(chosen),2))
assert all(y not in bb[x] for x,y in itertools.combinations(chosen,2))
rows0=json.loads((ROOT/m['input_path']).read_text(encoding='utf-8-sig'))['body_rows']
rows=[r for _,r in rows0]
assert [name for name,_ in rows0]==a['body_names']
for witness in b['selected_pair_witnesses']:
 pair=tuple(witness['pair']); assert pair in cb and pair[0] not in bb[pair[1]]
 row=rows[witness['body']]
 proj=[(i,x) for i,x in enumerate(row) if x in pair]
 violations=witness['phase_violations']; assert len(violations)==2
 for phase,v in enumerate(violations):
  k=v['projected_left_rank']; assert k%2==phase
  assert proj[k]==(v['left'],v['repeated'])
  assert proj[k+1]==(v['right'],v['repeated'])
 z=[0]
 for _,x in proj:z.append(z[-1]+(1 if x==pair[0] else -1))
 assert max(z)-min(z)>2
out={'status':'PASS','pair_statuses_compared':3403,'adjacency_equal':True,'compatible_edges':a['compatible_edges'],
 'conflict_pairs':len(ca),'selected_certificate_size':len(chosen),'selected_labels_unique':True,
 'selected_certificate_pairwise_independent_in_compatibility_graph':True,
 'selected_witness_pairs_unique_and_complete':len(wpairs)==len(list(itertools.combinations(chosen,2)),),
 'selected_pair_witnesses_replayed_with_both_coordinates':len(wpairs),
 'each_selected_projection_has_prefix_range_gt_2':True,
 'scope':'Bounded re-verification of saved producer result and first-eight witness coordinates; no search rerun or model-sufficiency claim.'}
write(C/'result.json',out)
write(C/'COMPLETION.json',{'status':'PASS','result_sha256':sha(C/'result.json'),'source_sha256':sha(Path(__file__)),'producer_result_sha256':sha(rootdir/'result.json'),'input_sha256':m['input_sha256']})
print(json.dumps(out))
