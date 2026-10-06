from __future__ import annotations
import hashlib,itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
ROOT_DIR=ROOT/'results/cyclic_pool_pair_actual_v1'
OURS=ROOT/'results/cyclic_pool_pair_independent_v1'
EXPECTED='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 start=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8-sig'))
 if sha(Path(__file__).read_bytes())!=start['comparison_driver_sha256']:
  raise ValueError('comparison driver changed')
 ours=json.loads((OURS/'result.json').read_text(encoding='utf-8-sig'))
 ourscomp=json.loads((OURS/'COMPLETION.json').read_text(encoding='utf-8-sig'))
 if sha((OURS/'result.json').read_bytes())!=ourscomp['result_sha256']:
  raise ValueError('independent completion result hash mismatch')
 rootcomp_raw=(ROOT_DIR/'COMPLETION.json').read_bytes()
 rootcomp=json.loads(rootcomp_raw.decode('utf-8-sig'))
 rootresult_raw=(ROOT_DIR/'result.json').read_bytes()
 if sha(rootresult_raw)!=rootcomp['result_sha256']:
  raise ValueError('root completion result hash mismatch')
 rootresult=json.loads(rootresult_raw.decode('utf-8-sig'))
 rootstart_raw=(ROOT_DIR/'STARTED.json').read_bytes()
 rootstart=json.loads(rootstart_raw.decode('utf-8-sig'))
 erratum_raw=(ROOT_DIR/'PROTOCOL_ARITHMETIC_ERRATUM.json').read_bytes()
 erratum=json.loads(erratum_raw.decode('utf-8-sig'))
 inraw=INPUT.read_bytes()
 inhash=sha(inraw)
 if inhash!=EXPECTED or inhash!=start['input_sha256_from_brief']:
  raise ValueError('input hash changed')
 data=json.loads(inraw.decode('utf-8-sig'))
 rows0=data['body_rows']; rows=[r for _,r in rows0]
 names=[n for n,_ in rows0]; lengths=[len(r) for r in rows]
 if names!=ours['body_names'] or lengths!=ours['body_lengths'] or sum(lengths)!=914:
  raise ValueError('input menu mismatch')
 if rootcomp['status']!='COMPLETE' or rootresult['status']!='COMPLETE_NECESSARY_BOUND':
  raise ValueError('root result is not complete')
 if rootresult['input_sha256']!=inhash or rootstart['input_sha256_from_brief']!=inhash:
  raise ValueError('root input digest mismatch')
 if rootresult['body_names']!=names or rootresult['body_lengths']!=lengths or sum(rootresult['body_lengths'])!=914:
  raise ValueError('root body menu mismatch')
 if ourscomp['input_sha256']!=inhash or ours['input_sha256']!=inhash:
  raise ValueError('independent input digest mismatch')
 if rootstart['driver_sha256']!=start['root_driver_sha256']:
  raise ValueError('root source hash mismatch')
 # Verify pair universe and full graph equivalence (83 choose 2 = 3403).
 pairs=list(itertools.combinations(range(83),2))
 if len(pairs)!=3403:
  raise AssertionError('pair arithmetic')
 oa={int(k):set(v) for k,v in ours['adjacency'].items()}
 ra={int(k):set(v) for k,v in rootresult['adjacency'].items()}
 if oa!=ra:
  mismatch=[(x,sorted(oa.get(x,set())^ra.get(x,set()))) for x in range(83) if oa.get(x,set())!=ra.get(x,set())]
  raise AssertionError(('adjacency mismatch',mismatch[:5]))
 def keypair(p): return tuple(sorted(map(int,p)))
 def norm_ours(w):
  return (keypair(w['pair']),w['body_index'],w['left_position'],w['right_position'],w['repeated_label'],w['other_pair_label'])
 def norm_root(w):
  return (keypair(w['pair']),w['body'],w['left'],w['right'],w['repeated'],w['absent'])
 oc={norm_ours(w)[0]:norm_ours(w) for w in ours['incompatible_pairs']}
 rc={norm_root(w)[0]:norm_root(w) for w in rootresult['incompatible_pairs']}
 if oc!=rc: raise AssertionError('conflict witness sets/coordinates differ')
 if len(oc)+int(ours['compatible_edges'])!=len(pairs):
  raise AssertionError('independent pair accounting invalid')
 if len(rc)+int(rootresult['compatible_edges'])!=len(pairs):
  raise AssertionError('root pair accounting invalid')
 selected=list(map(int,rootresult['independent_set']))
 if len(selected)!=rootresult['required_pools_at_least']:
  raise AssertionError('root selected-set size/claim mismatch')
 selectedpairs=list(itertools.combinations(sorted(selected),2))
 if len(selectedpairs)!=3003:
  raise AssertionError('root selected witness count not C(78,2)')
 if any(b in ra[a] for a,b in selectedpairs):
  raise AssertionError('root selected set not independent')
 rootw=rootresult['selected_pair_witnesses']
 if len(rootw)!=len(selectedpairs):
  raise AssertionError('root selected witness count mismatch')
 seen=set()
 for w in rootw:
  pair=keypair(w['pair'])
  if pair in seen or pair not in set(selectedpairs):
   raise AssertionError('duplicate or outside selected pair witness')
  seen.add(pair)
  if pair not in oc or norm_root(w)!=oc[pair]:
   raise AssertionError(('selected witness differs from independent first witness',pair))
  bi,i,j,repeated,other= w['body'],w['left'],w['right'],w['repeated'],w['absent']
  row=rows[bi]
  if not (0<=bi<len(rows) and 0<=i<j<len(row)):
   raise AssertionError(('witness coordinate range',w))
  if row[i]!=repeated or row[j]!=repeated or other not in pair or repeated not in pair:
   raise AssertionError(('witness endpoints/pair',w))
  if any(label==other for label in row[i+1:j]):
   raise AssertionError(('counterpart intervenes',w))
 if seen!=set(selectedpairs):
  raise AssertionError('missing selected pair witness')
 if erratum['correct_pair_count']!=3403 or erratum['incorrect_pair_count']!=3321:
  raise AssertionError('root arithmetic erratum metadata mismatch')
 outobj={'status':'PASS_COMPARISON','root_result_sha256':sha(rootresult_raw),
  'root_completion_sha256':sha(rootcomp_raw),'root_started_sha256':sha(rootstart_raw),
  'root_protocol_erratum_sha256':sha(erratum_raw),'independent_result_sha256':sha((OURS/'result.json').read_bytes()),
  'independent_completion_sha256':sha((OURS/'COMPLETION.json').read_bytes()),
  'input_sha256':inhash,'body_names':names,'body_lengths':lengths,'event_count':sum(lengths),
  'labels':83,'unordered_pair_count':len(pairs),'root_prose_pair_count_erratum':{'stated':3321,'correct':3403,'implementation_checked':3403},
  'compatible_edges':len([p for p in pairs if p[1] in oa[p[0]]]),
  'incompatible_pairs':len(oc),'full_graph_equal':True,'all_conflict_witnesses_equal':True,
  'independent_bound':ours['required_pools_at_least'],'root_bound':rootresult['required_pools_at_least'],
  'root_certificate_size':len(selected),'root_selected_pair_witnesses_replayed':len(seen),
  'root_certificate_valid':True,'optimality_claimed':False,
  'notes':'Pairwise-incompatible set is a valid lower bound only; no maximum-independent-set optimality. Input was reread only to replay stored selected-pair witnesses and verify hash/menu.'}
 (OUT/'comparison.json').write_text(json.dumps(outobj,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:outobj[k] for k in ('status','unordered_pair_count','compatible_edges','incompatible_pairs','independent_bound','root_bound','root_selected_pair_witnesses_replayed','root_certificate_valid')}))
if __name__=='__main__':main()

