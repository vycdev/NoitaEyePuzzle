"""Actual-run driver. Do not freeze or execute without root GO and review PASS."""
from datetime import datetime, timezone
import hashlib, importlib.util, json, sys, time
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
MENU=OUT/'frozen_menu.json'
ALGORITHM=ROOT/'results/coordinate_prefix_support_v1/prefix_coordinate_dfs.py'
REVIEW=ROOT/'results/coordinate_prefix_review_v1/REVIEW_RESULT.json'
GO=OUT/'GO.json'
REP=ROOT/'results/coordinate_order_eye_v1/REPRESENTATION.json'
PRIOR_RESULT=ROOT/'results/coordinate_order_eye_v1/RESULT.json'
STARTED=OUT/'STARTED.json'
EXECUTION=OUT/'EXECUTION.json'

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha(path): return sha_bytes(path.read_bytes())
def now(): return datetime.now(timezone.utc).isoformat()
def save_exclusive(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')

def gate():
    assert GO.is_file(), 'root GO marker missing'
    go=json.loads(GO.read_text(encoding='utf-8'))
    assert go.get('status')=='GO' and go.get('scope')=='coordinate_prefix_eye_v1', 'root GO marker does not authorize this exact screen'
    review=json.loads(REVIEW.read_text(encoding='utf-8'))
    assert review.get('review_status')=='PASS_SYNTHETIC_AND_SOURCE_REVIEW', 'independent checker/control review PASS missing'
    assert review.get('source_sha256')==sha(ALGORITHM), 'review does not pin unchanged algorithm source'
    return go,review

def freeze():
    # Safe metadata read only: this is not the representation payload.
    prior=json.loads(PRIOR_RESULT.read_text(encoding='utf-8'))
    menu=json.loads(MENU.read_text(encoding='utf-8'))
    assert prior.get('representation_sha256')==menu['expected_representation_sha256_from_prior_RESULT_metadata']
    assert sha(ALGORITHM)==menu['algorithm_source_sha256']
    go,review=gate()
    pins={str(Path(__file__).relative_to(ROOT)).replace('\\','/'):sha(Path(__file__)),
          str(MENU.relative_to(ROOT)).replace('\\','/'):sha(MENU),
          str(ALGORITHM.relative_to(ROOT)).replace('\\','/'):sha(ALGORITHM),
          str(REVIEW.relative_to(ROOT)).replace('\\','/'):sha(REVIEW),
          str(PRIOR_RESULT.relative_to(ROOT)).replace('\\','/'):sha(PRIOR_RESULT),
          str(GO.relative_to(ROOT)).replace('\\','/'):sha(GO)}
    protocol={'utc':now(),'pins':pins,'review_status':review['review_status'],
        'review_scope':'Independent checker/control review; root protocol review/GO is separately pinned',
        'review_hashes':{'review_file_sha256':sha(REVIEW),'algorithm':review['source_sha256']},
        'representation_path':str(REP.relative_to(ROOT)).replace('\\','/'),
        'expected_representation_sha256':menu['expected_representation_sha256_from_prior_RESULT_metadata'],
        'widths':menu['widths']+[x for x in range(*[menu['additional_width_interval_inclusive'][0],menu['additional_width_interval_inclusive'][1]+1])],
        'codebook_support_cap':30,'node_cap_per_width':100000,'time_cap_seconds_per_width':30,
        'decision':'Only exhaustive empty result excludes. Cap is unknown. Witness is coordinate order/axes/support only.'}
    assert len(protocol['widths'])==165 and len(set(protocol['widths']))==165
    save_exclusive(STARTED,protocol)
    print('FROZEN_REVIEWED_BEFORE_REPRESENTATION_ACCESS')

def execute():
    protocol=json.loads(STARTED.read_text(encoding='utf-8'))
    for rel,expected in protocol['pins'].items(): assert sha(ROOT/rel)==expected,rel
    go,review=gate()
    assert sha(REVIEW)==protocol['pins'][str(REVIEW.relative_to(ROOT)).replace('\\','/')]
    assert sha(MENU)==protocol['pins'][str(MENU.relative_to(ROOT)).replace('\\','/')]
    assert sha(ALGORITHM)==protocol['pins'][str(ALGORITHM.relative_to(ROOT)).replace('\\','/')]
    if EXECUTION.exists():
        execution=json.loads(EXECUTION.read_text(encoding='utf-8'))
        assert execution.get('started_sha256')==sha(STARTED)
        assert execution.get('review_sha256')==sha(REVIEW) and execution.get('go_sha256')==sha(GO)
    else:
        save_exclusive(EXECUTION,{'utc':now(),'started_sha256':sha(STARTED),'review_sha256':sha(REVIEW),'go_sha256':sha(GO),'representation_expected_sha256':protocol['expected_representation_sha256']})
    # The sole representation payload read in this execution. No raw input is opened.
    raw=REP.read_bytes()
    assert sha_bytes(raw)==protocol['expected_representation_sha256'],'representation hash mismatch'
    representation=json.loads(raw)
    rows=representation['body_rows']; menu=json.loads(MENU.read_text(encoding='utf-8'))
    assert [r[0] for r in rows]==menu['body_names']
    bodies=[]
    for name,vals,L in zip(menu['body_names'],[r[1] for r in rows],menu['body_lengths']):
        assert len(vals)==L and all(type(v) is int and 0<=v<83 for v in vals),name
        bodies.append([(v//25,(v//5)%5,v%5) for v in vals])
    assert len({v for body in [r[1] for r in rows] for v in body})==83
    spec=importlib.util.spec_from_file_location('frozen_prefix_dfs',ALGORITHM)
    engine=importlib.util.module_from_spec(spec); spec.loader.exec_module(engine)
    per=OUT/'per_width'; per.mkdir(exist_ok=True)
    summary=[]
    for width in protocol['widths']:
        target=per/f'B{width:03d}.json'
        if target.exists():
            item=json.loads(target.read_text(encoding='utf-8'))
            assert item.get('width')==width and item.get('started_sha256')==sha(STARTED)
            summary.append(item); continue
        t=time.monotonic()
        result=engine.search(bodies,width,30,100000,30.0)
        status={'EXCLUDED_UNDER_CAP':'EXCLUDED_CAP30','FULL_COORDINATE_WITNESS':'FULL_COORDINATE_WITNESS','CAPPED_UNKNOWN':'CAPPED_UNKNOWN'}[result['status']]
        item={'width':width,'status':status,'search_status':result['status'],'witness':result['witness'],
            'stats':result['stats'],'elapsed_seconds':result['elapsed_seconds'],'stop_reason':result['stop_reason'],
            'complete_outputs':result['complete_outputs'],'started_sha256':sha(STARTED),'execution_sha256':sha(EXECUTION)}
        save_exclusive(target,item); summary.append(item)
        print(json.dumps({'width':width,'status':status,'nodes':result['stats']['nodes'],'elapsed':result['elapsed_seconds']}),flush=True)
    aggregate={'status':'COMPLETE' if all(x['status']!='CAPPED_UNKNOWN' for x in summary) else 'PARTIAL_WITH_UNKNOWN',
       'width_count':len(summary),'excluded_widths':[x['width'] for x in summary if x['status']=='EXCLUDED_CAP30'],
       'witness_widths':[x['width'] for x in summary if x['status']=='FULL_COORDINATE_WITNESS'],
       'unknown_widths':[x['width'] for x in summary if x['status']=='CAPPED_UNKNOWN'],
       'per_width_sha256':{f"B{x['width']:03d}.json":sha(per/f"B{x['width']:03d}.json") for x in summary},
       'representation_sha256':protocol['expected_representation_sha256'],'raw_input_read':False,'key_or_plaintext':False}
    save_exclusive(OUT/'RESULT.json',aggregate)
    print(json.dumps({'status':aggregate['status'],'excluded_count':len(aggregate['excluded_widths']),'unknown_count':len(aggregate['unknown_widths'])}))

if __name__=='__main__':
    {'freeze':freeze,'execute':execute}[sys.argv[1]]()
