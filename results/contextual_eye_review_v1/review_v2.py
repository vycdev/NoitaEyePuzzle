import argparse, hashlib, json
from pathlib import Path
from collections import Counter
ROOT=Path('.')
SEARCH=ROOT/'results/contextual_eye_search_v1'
OUT=ROOT/'results/contextual_eye_review_v1'
REP=ROOT/'results/coordinate_order_eye_v1/REPRESENTATION.json'
PRIOR=ROOT/'results/coordinate_order_eye_v1/RESULT.json'
CASES=['EN','FI']
FORCED_PAIRS=[(0,37),(11,71),(12,21),(13,60),(19,43)]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def write_new(p,obj):
    assert not p.exists(),p
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def gather_maps(obj,out):
    if isinstance(obj,dict):
        m=obj.get('map')
        if isinstance(m,list) and len(m)==83 and all(type(x) is int for x in m):out.append(tuple(m))
        for v in obj.values():gather_maps(v,out)
    elif isinstance(obj,list):
        for v in obj:gather_maps(v,out)
def refiner_maps(cid):
    toks=(SEARCH/f'refiner_{cid}_v2.stdin').read_text(encoding='ascii').split(); it=iter(toks)
    A=int(next(it)); R=int(next(it))
    for _ in range(R):
        n=int(next(it)); [next(it) for _ in range(n)]; next(it)
    W=int(next(it))
    for _ in range(W):
        n=int(next(it)); [next(it) for _ in range(n)]; next(it)
    B=int(next(it))
    for _ in range(B):
        n=int(next(it)); [next(it) for _ in range(n)]
    N=int(next(it)); maps=[tuple(int(next(it)) for _ in range(83)) for _ in range(N)]
    return A,maps

def freeze():
    # No access to REP occurs here. Freeze only metadata and candidate-map menu.
    prior=load(PRIOR); upstream=load(SEARCH/'STARTED_v2.json'); prep=load(SEARCH/'PREPARED_v2b.json')
    go=load(SEARCH/'ROOT_GO_v2.json'); summary=load(SEARCH/'RUN_SUMMARY_v2.json'); selection=load(SEARCH/'SELECTION_v2.json')
    expected=prior['representation_sha256']
    assert expected==upstream['expected_representation_sha256']==prep['representation_sha256']
    assert go['status']=='GO' and go['prepared_sha256']==sha(SEARCH/'PREPARED_v2b.json')
    assert upstream['status']=='FROZEN_AFTER_INDEPENDENT_REVIEW_BEFORE_SAVED_INPUT_ACCESS'
    assert selection['status']=='FROZEN_WITH_UNKNOWN_CASES'
    menus={}
    for cid in CASES:
        found=[]
        for kind in ('baseline','soft'):
            rec=load(SEARCH/f'{kind}_{cid}_v2.json')
            assert rec['status']=='COMPLETE'
            gather_maps(rec.get('candidate',{}),found)
        union=sorted(set(found))
        A,maps=refiner_maps(cid)
        summary_case=next(x for x in summary['cases'] if x['language']==cid)
        assert len(union)==24==summary_case['unique_candidate_maps_combined']
        assert set(maps)==set(union) and len(maps)==len(set(maps))==24
        assert summary_case['legal_unique_refiner_inputs']==0 and summary_case['finalist_count']==0
        menus[cid]={'candidate_count':len(union),'candidate_maps_sha256':hashlib.sha256(canon(union)).hexdigest(),
                    'refiner_input_count':len(maps),'refiner_input_sha256':sha(SEARCH/f'refiner_{cid}_v2.stdin'),
                    'alphabet_size':A,'candidate_source_hashes':selection['cases'][CASES.index(cid)]['candidate_source_hashes'],
                    'refiner_result_sha256':sha(SEARCH/f'refiner_{cid}_v2.json')}
    # Ensure all upstream pins refer to the described frozen experiment. Content checks wait until markers.
    receipt={'status':'FROZEN_BEFORE_SAVED_REPRESENTATION_ACCESS','review_source_sha256':sha(Path(__file__)),
      'representation_path':str(REP).replace('\\','/'),'expected_representation_sha256':expected,
      'prior_result_sha256':sha(PRIOR),'upstream_started_sha256':sha(SEARCH/'STARTED_v2.json'),
      'prepared_receipt_sha256':sha(SEARCH/'PREPARED_v2b.json'),'root_go_sha256':sha(SEARCH/'ROOT_GO_v2.json'),
      'upstream_pin_count':len(upstream['pins']),'upstream_pins':upstream['pins'],'candidate_menus':menus,
      'forced_pairs':FORCED_PAIRS,'analysis_menu_sha256':hashlib.sha256(canon(menus)).hexdigest(),
      'access_policy':'representation opened only after this STARTED and matching EXECUTION receipts; no truth, private/raw/ninth/scratch'}
    write_new(OUT/'STARTED_v2.json',receipt)
    execution={'status':'STARTED_AFTER_REVIEW_FREEZE_BEFORE_SAVED_REPRESENTATION_ACCESS',
      'review_source_sha256':sha(Path(__file__)),'started_receipt_sha256':sha(OUT/'STARTED_v2.json'),
      'expected_representation_sha256':expected,'opened_representation':False}
    write_new(OUT/'EXECUTION_v2.json',execution)
    print(json.dumps({'status':receipt['status'],'pins':len(upstream['pins']),'candidate_counts':{k:v['candidate_count'] for k,v in menus.items()},'input_opened':False}))

def map_legal(body_rows, mp):
    violations=[]
    for bi,row in enumerate(body_rows):
        body=row[1]; last={}
        for pos,label in enumerate(body):
            klass=mp[label]
            if last.get(klass)==label: violations.append((bi,pos,label,klass))
            last[klass]=label
    return violations

def audit():
    start=load(OUT/'STARTED_v2.json'); execution=load(OUT/'EXECUTION_v2.json')
    assert start['review_source_sha256']==sha(Path(__file__))==execution['review_source_sha256']
    assert execution['status']=='STARTED_AFTER_REVIEW_FREEZE_BEFORE_SAVED_REPRESENTATION_ACCESS'
    assert execution['started_receipt_sha256']==sha(OUT/'STARTED_v2.json')
    # Only after both receipts are frozen may the prior representation be opened.
    b=REP.read_bytes(); rep_sha=hashlib.sha256(b).hexdigest()
    assert rep_sha==start['expected_representation_sha256']==execution['expected_representation_sha256']
    rep=json.loads(b); body_rows=rep['body_rows']; assert len(body_rows)==8
    # Verify upstream pins (including code, data/model, and prior result metadata) after the execution marker.
    pin_results=[]
    for p in start['upstream_pins']:
        actual=sha(p['path']); assert actual==p['sha256'],p['path']; pin_results.append(p['path'])
    result={'status':'PASS','representation_sha256':rep_sha,'representation_path':start['representation_path'],
      'upstream_pins_verified':len(pin_results),'input_body_count':len(body_rows),'cases':[],
      'conclusion':'No legal map in either 24-map pool. This is a candidate-pool/search failure only; zero finalist does not exclude English, Finnish, or the method.'}
    for cid in CASES:
        candidates=[]
        for kind in ('baseline','soft'):
            gather_maps(load(SEARCH/f'{kind}_{cid}_v2.json').get('candidate',{}),candidates)
        maps=sorted(set(candidates)); assert len(maps)==24
        rows=[]
        for idx,mp in enumerate(maps):
            assert len(mp)==83 and all(0<=v<start['candidate_menus'][cid]['alphabet_size'] for v in mp)
            violations=map_legal(body_rows,mp)
            used=len(set(mp))
            pair_checks=[{'pair':list(pair),'equal_class':mp[pair[0]]==mp[pair[1]]} for pair in FORCED_PAIRS]
            rows.append({'candidate_index':idx,'map_sha256':hashlib.sha256(canon(mp)).hexdigest(),
                         'used_plaintext_classes':used,'violating_events':len(violations),
                         'first_violations':[list(x) for x in violations[:8]],'forced_pair_checks':pair_checks,
                         'forced_pair_equal_count':sum(x['equal_class'] for x in pair_checks),
                         'unused_alphabet_classes':start['candidate_menus'][cid]['alphabet_size']-used})
        stdin_A,stdin_maps=refiner_maps(cid)
        assert len(stdin_maps)==24 and set(stdin_maps)==set(maps)
        assert all(x['violating_events']>0 for x in rows)
        assert max(x['used_plaintext_classes'] for x in rows)<=24
        result['cases'].append({'language':cid,'unique_candidate_maps':len(maps),
          'native_refiner_candidate_input_count':len(stdin_maps),'candidate_origin_verified':True,
          'native_legal_unique_input_maps':0,'finalist_count':0,
          'used_class_counts':dict(sorted(Counter(x['used_plaintext_classes'] for x in rows).items())),
          'max_used_classes':max(x['used_plaintext_classes'] for x in rows),
          'maps_with_unused_alphabet_classes':sum(x['unused_alphabet_classes']>0 for x in rows),
          'forced_pair_equal_counts':dict(sorted(Counter(x['forced_pair_equal_count'] for x in rows).items())),
          'candidate_diagnostics':rows})
    result['forced_pair_scope_note']='The five listed pairs were checked as candidate-class equality diagnostics; physical illegality was independently determined from all body events using last label per plaintext class.'
    result['forced_minimum_classes_explains_zero_legal']='No: pairwise forced distinctions alone imply only a small lower bound; candidate failures are event-specific recency violations. Candidate maps use at most 24 classes, which matches the certified cap.'
    out=OUT/'REVIEW_RESULT_v2.json'; write_new(out,result)
    print(json.dumps({'status':result['status'],'per_language':[{k:c[k] for k in ('language','unique_candidate_maps','max_used_classes','maps_with_unused_alphabet_classes','used_class_counts','forced_pair_equal_counts')} for c in result['cases']]}))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('stage',choices=['freeze','audit']); a=ap.parse_args()
    freeze() if a.stage=='freeze' else audit()
