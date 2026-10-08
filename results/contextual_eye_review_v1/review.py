import argparse, hashlib, json
from pathlib import Path
ROOT=Path('.')
SEARCH=ROOT/'results/contextual_eye_search_v1'
OUT=ROOT/'results/contextual_eye_review_v1'
REP=ROOT/'results/coordinate_order_eye_v1/REPRESENTATION.json'
PRIOR=ROOT/'results/coordinate_order_eye_v1/RESULT.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def write_new(p,obj):
    assert not p.exists(),p
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def freeze():
    # Only metadata before the fresh review and execution markers; do not open REP.
    prior=load(PRIOR); started=load(SEARCH/'STARTED_v2.json'); prep=load(SEARCH/'PREPARED_v2b.json'); go=load(SEARCH/'ROOT_GO_v2.json')
    expected=prior['representation_sha256']
    assert expected==started['expected_representation_sha256']==prep['representation_sha256']
    assert go['prepared_sha256']==sha(SEARCH/'PREPARED_v2b.json') and go['menu_sha256']==started['menu_sha256']
    assert started['status']=='FROZEN_AFTER_INDEPENDENT_REVIEW_BEFORE_SAVED_INPUT_ACCESS'
    assert go['status']=='GO'
    receipt={'status':'FROZEN_BEFORE_REPRESENTATION_ACCESS','review_source_sha256':sha(Path(__file__)),
      'representation_path':str(REP).replace('\\','/'),'expected_representation_sha256':expected,
      'prior_result_path':str(PRIOR).replace('\\','/'),'prior_result_sha256':sha(PRIOR),
      'upstream_started_sha256':sha(SEARCH/'STARTED_v2.json'),'prepared_receipt_sha256':sha(SEARCH/'PREPARED_v2b.json'),
      'root_go_sha256':sha(SEARCH/'ROOT_GO_v2.json'),'protocol_pin_count':len(started['pins']),
      'protocol_pins':started['pins'],'review_scope':'candidate physical-recency legality diagnosis only; no repair/search/relabeling; truth/private/raw/ninth prohibited'}
    write_new(OUT/'STARTED.json',receipt)
    execrec={'status':'STARTED_AFTER_REVIEW_FREEZE_BEFORE_REPRESENTATION_ACCESS',
      'review_source_sha256':sha(Path(__file__)),'started_receipt_sha256':sha(OUT/'STARTED.json'),
      'expected_representation_sha256':expected,'opened_representation':False}
    write_new(OUT/'EXECUTION.json',execrec)
    print(json.dumps({'status':receipt['status'],'pins':len(started['pins']),'input_opened':False}))
def run():
    frozen=load(OUT/'STARTED.json'); marker=load(OUT/'EXECUTION.json')
    assert frozen['review_source_sha256']==sha(Path(__file__))==marker['review_source_sha256']
    assert marker['status']=='STARTED_AFTER_REVIEW_FREEZE_BEFORE_REPRESENTATION_ACCESS'
    # First saved-representation access occurs only after STARTED and EXECUTION receipts above.
    repbytes=REP.read_bytes(); actual=hashlib.sha256(repbytes).hexdigest()
    assert actual==frozen['expected_representation_sha256'],(actual,frozen['expected_representation_sha256'])
    rep=json.loads(repbytes)
    # Temporary placeholder; completed below once source schema is inspected after this marker.
    print(json.dumps({'representation_hash_matches':True,'top_level_type':type(rep).__name__,'top_level_keys':list(rep) if isinstance(rep,dict) else len(rep)}))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('stage',choices=['freeze','run']); a=ap.parse_args()
    freeze() if a.stage=='freeze' else run()
