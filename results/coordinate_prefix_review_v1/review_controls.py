import hashlib, importlib.util, itertools, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / 'results/coordinate_prefix_support_v1'
OUT = pathlib.Path(__file__).resolve().parent

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
started=json.loads((SRC/'STARTED.json').read_text())
menu=json.loads((SRC/'frozen_menu.json').read_text())
control=json.loads((SRC/'CONTROL_RESULTS.json').read_text())
source=SRC/'prefix_coordinate_dfs.py'
assert sha(source)==started['source_sha256']==control['pins']['source_sha256']
assert sha(SRC/'frozen_menu.json')==started['menu_sha256']==control['pins']['menu_sha256']
assert sha(SRC/'run_controls.py')==started['controls_sha256']==control['pins']['controls_sha256']
assert sha(SRC/'DESIGN.md')==started['design_sha256']==control['pins']['design_sha256']
text=source.read_text()
# Source-level checks for the stated traversal and conservative status mapping.
checks={
 'triples generated in global-block then column order': 'for g in range(0, 3*n, 3*width):' in text and 'for j in range(width): triples.append((g+j,g+width+j,g+2*width+j))' in text,
 'cursor consumes each now-complete triple using latest coordinate q2': 'while c<len(triples) and triples[c][2] < len(digits):' in text,
 'pruning only after support exceeds cap': 'if len(s)>cap:' in text,
 'all unused body indices and six axes traversed': 'for bi in range(len(bodies)):' in text and 'for ai, seq in enumerate(variants[bi]):' in text,
 'node/time budget interruptions mark search non-exhaustive': 'exhausted=False; stop="node_cap"' in text and 'exhausted=False; stop="time_cap"' in text,
 'only exhausted empty search is exclusion': '"EXCLUDED_UNDER_CAP" if exhausted else "CAPPED_UNKNOWN"' in text,
 'incomplete final block omitted': 'if g+3*width > 3*n: break' in text,
}
assert all(checks.values()), checks
# Import the pinned implementation, invoking search ONLY on locally generated synthetic inputs.
spec=importlib.util.spec_from_file_location('pinned_prefix_dfs',source)
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
# Three deliberately small, valid bodies with 5/4/6 token lengths (N=12) and labels 0..4.
bodies=[]
for b,L in enumerate((5,4,6)):
    body=[]
    for i in range(L):
        body.append(tuple((17*b+11*i+7*b*i+i*i+3*k+2*b*k)%5 for k in range(3)))
    bodies.append(body)
assert [len(x) for x in bodies]==[5,4,6] and all(len(t)==3 and all(0<=v<5 for v in t) for x in bodies for t in x)
axes=tuple(itertools.permutations(range(3)))
def transform_literal(body,axis): return [tuple(tok[k] for k in axis) for tok in body]
def literal_support(order,axis_ids,B):
    digits=[]
    for bi,ai in zip(order,axis_ids):
        for tok in transform_literal(bodies[bi],axes[ai]): digits.extend(tok)
    N=sum(map(len,bodies)); labels=set()
    # Separate literal global phase-zero blocks; no production decoder/cursor/helper calls.
    for block_start in range(0,3*N,3*B):
        if block_start+3*B>3*N: break
        for col in range(B):
            labels.add(25*digits[block_start+col]+5*digits[block_start+B+col]+digits[block_start+2*B+col])
    return labels

def exhaustive_min(B):
    best=126; bestpath=None; count=0
    for order in itertools.permutations(range(3)):
        for axids in itertools.product(range(6),repeat=3):
            support=literal_support(order,axids,B); count+=1
            if len(support)<best: best,bestpath=len(support),(order,axids,sorted(support))
    return best,bestpath,count
cases=[]
for B in (1,2,3,4,5):
    minimum,path,assignments=exhaustive_min(B)
    assert assignments==6**3*6 # 3! orders x six axes per each body
    # cap=min must retain a full witness
    kept=mod.search(bodies,B,minimum,node_cap=100000,time_cap=30)
    assert kept['status']=='FULL_COORDINATE_WITNESS' and kept['witness'] is not None
    kept_support=literal_support(tuple(kept['witness']['order']),tuple(kept['witness']['axes']),B)
    assert len(kept_support)<=minimum and kept_support==set(kept['witness']['support'])
    # cap=min-1 must completely exhaust with no witness
    excluded=mod.search(bodies,B,minimum-1,node_cap=100000,time_cap=30)
    assert excluded['status']=='EXCLUDED_UNDER_CAP' and excluded['witness'] is None and excluded['stop_reason']==''
    assert excluded['stats']['nodes']>0
    expected_outputs=B*((sum(map(len,bodies))//B)//B) # not used; exact count below
    complete=(sum(map(len,bodies))//B)*B
    assert kept['complete_outputs']==complete and excluded['complete_outputs']==complete
    cases.append({'width':B,'assignments_independent_bruteforce':assignments,'minimum_support':minimum,'cap_min_status':kept['status'],'cap_min_witness_support':len(kept_support),'cap_min_minus_1_status':excluded['status'],'cap_min_minus_1_nodes':excluded['stats']['nodes'],'complete_outputs':complete,'global_digit_count':3*sum(map(len,bodies)),'trailing_incomplete_digits':(3*sum(map(len,bodies)))%(3*B)})
# Forced resource cap: cannot be treated as exclusion, even with valid inputs.
unknown=mod.search(bodies,2,125,node_cap=1,time_cap=30)
assert unknown['status']=='CAPPED_UNKNOWN' and unknown['stop_reason']=='node_cap' and unknown['witness'] is None
# Review frozen full-size controls: capped planted positives remain unknown by design.
large={r['name']:r for r in control['full_positive']}
assert all(large[f'positive_B{B}']['dfs']['status']=='CAPPED_UNKNOWN' for B in (457,914))
assert all(large[f'positive_B{B}']['planted']['encoder_roundtrip'] for B in (457,914))
result={
 'review_status':'PASS_SYNTHETIC_AND_SOURCE_REVIEW',
 'scope':'Source and frozen synthetic controls only; no actual data or actual-data script execution.',
 'review_script_sha256':sha(pathlib.Path(__file__)),
 'source_sha256':sha(source),
 'menu_sha256':sha(SRC/'frozen_menu.json'),
 'source_checks':checks,
 'synthetic_input':{'body_lengths':[len(x) for x in bodies],'token_digit_range':[0,4],'all_inputs_valid':True,'data_generated_deterministically_in_review_script':True},
 'exact_minimum_tests':cases,
 'forced_node_cap':{'status':unknown['status'],'stop_reason':unknown['stop_reason'],'nodes':unknown['stats']['nodes'],'classified_as_exclusion':unknown['status']=='EXCLUDED_UNDER_CAP'},
 'fullsize_positive_budget_note':{'B457':{'planted_witness_verified_in_frozen_controls':True,'search_status':large['positive_B457']['dfs']['status']},'B914':{'planted_witness_verified_in_frozen_controls':True,'search_status':large['positive_B914']['dfs']['status']},'interpretation':'Both remain UNKNOWN; budget failures do not refute planted witnesses.'},
 'limitations':['Review covers implementation invariants and small synthetic exhaustive cases, not actual-data execution or independent validation of all full-size generator internals.','No plaintext recovery claim is tested or implied.']
}
(OUT/'REVIEW_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['review_status'],'cases':cases,'forced_node_cap':result['forced_node_cap']},indent=2))









