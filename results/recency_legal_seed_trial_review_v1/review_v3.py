import argparse, hashlib, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TRIAL=ROOT/'results/recency_legal_seed_design_v1/attempt_06'
PRIOR_REVIEW=ROOT/'results/recency_legal_seed_review_v1/attempt_16/REVIEW_RESULT.json'
OUT=Path(__file__).resolve().parent
CASE_IDS=['EN_725','EN_925','FI_725','FI_925']
PIN_FILES=['run.py','evaluate.py','merge_repair.py','TRIAL_MENU.json','SOURCE_FREEZE.json','STARTED.json']
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(path):return sha_bytes(Path(path).read_bytes())
def load(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write_new(path,obj):
    assert not path.exists(),path
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def freeze():
    pins=[]
    for name in PIN_FILES:
        path=TRIAL/name
        pins.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)})
    pins.append({'path':PRIOR_REVIEW.relative_to(ROOT).as_posix(),'sha256':sha(PRIOR_REVIEW)})
    prior=load(PRIOR_REVIEW)
    assert prior.get('status')=='PASS' and prior.get('eligible_for_full_synthetic_trial') is True
    menu=load(TRIAL/'TRIAL_MENU.json')
    assert menu.get('case_order')==CASE_IDS
    receipt={'status':'FROZEN_WAITING_FOR_ROOT_GO_BEFORE_TRIAL_DATA_ACCESS',
      'source_path':(OUT/'review.py').relative_to(ROOT).as_posix(),'source_sha256':sha(Path(__file__)),
      'pins':pins,'case_ids':CASE_IDS,'trial_menu_sha256':sha(TRIAL/'TRIAL_MENU.json'),
      'prior_review_status':prior['status'],'prior_review_sha256':sha(PRIOR_REVIEW),
      'input_policy':'No trial input, candidate, or truth file opened before explicit root GO.'}
    write_new(OUT/'STARTED_v3.json',receipt)
    execution={'status':'REVIEW_EXECUTION_REGISTERED_WAITING_FOR_ROOT_GO',
      'source_sha256':sha(Path(__file__),'') if False else sha(Path(__file__)),
      'started_receipt_sha256':sha(OUT/'STARTED_v3.json'),'trial_data_opened':False,
      'waiting_for_root_go':True}
    write_new(OUT/'EXECUTION_v3.json',execution)
    print(json.dumps({'status':receipt['status'],'pins':len(pins),'case_ids':CASE_IDS,'trial_data_opened':False}))
def check_frozen():
    start=load(OUT/'STARTED_v3.json'); execution=load(OUT/'EXECUTION_v3.json')
    assert start['source_sha256']==sha(Path(__file__))==execution['source_sha256']
    assert execution['started_receipt_sha256']==sha(OUT/'STARTED_v3.json')
    for p in start['pins']:
        assert sha(ROOT/p['path'])==p['sha256'],p['path']
    return start,execution
def validate_go_and_selection(go_path):
    start,_=check_frozen()
    go=load(go_path)
    assert go.get('status')=='GO_FROZEN_SELECTION', 'Root GO receipt must say GO.'
    selection_path=TRIAL/'SELECTION.json'; seal_path=TRIAL/'SELECTION_FREEZE.json'
    selraw=selection_path.read_bytes(); selection=json.loads(selraw)
    seal=load(seal_path)
    assert seal.get('status')=='FROZEN' and seal.get('selection_sha256')==sha_bytes(selraw)
    assert seal.get('selection_case_count')==4 and seal.get('truth_access') is False
    assert selection.get('status') in ('FROZEN_BEFORE_TRUTH_ACCESS','FROZEN_WITH_UNKNOWN_CASES') and selection.get('truth_access') is False
    assert len(selection['cases'])==4 and [x['case_id'] for x in selection['cases']]==CASE_IDS
    results=[]
    for row in selection['cases']:
        cid=row['case_id']; path=TRIAL/f'CASE_RESULT_{cid}.json'; raw=path.read_bytes(); case_result=json.loads(raw)
        assert sha_bytes(raw)==row['case_result_sha256']
        final=case_result.get('finalists',[])
        finalbytes=json.dumps(final,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
        assert sha_bytes(finalbytes)==row['finalists_sha256']
        if row.get('selected') is not None:
            assert case_result.get('selected')==row['selected']
            mapbytes=json.dumps(row['selected']['map'],separators=(',',':')).encode('ascii')
            assert sha_bytes(mapbytes)==row['selected_map_sha256']
        assert row['finalist_count']==len(final)
        results.append({'case_id':cid,'selection_status':row['status'],'finalist_count':len(final),
           'case_result_sha256':sha_bytes(raw),'finalists_sha256':sha_bytes(finalbytes),
           'selected_map_sha256':row.get('selected_map_sha256'),'selected':row.get('selected'),
           'case_result':case_result})
    sel_audit={'status':'ALL_CASE_SELECTIONS_VERIFIED_BEFORE_TRUTH_ACCESS','selection_sha256':sha_bytes(selraw),
      'selection_freeze_sha256':sha(seal_path),'go_sha256':sha(go_path),'cases':results,
      'truth_access':False}
    write_new(OUT/'SELECTION_AUDIT_v3.json',sel_audit)
    print(json.dumps({'status':sel_audit['status'],'cases':len(results),'selected':sum(x['selected'] is not None for x in results)}))
def legal_and_channel(bodies,mapping):
    pools=[0]*len(mapping)
    for x in mapping:pools[x]+=1
    total=0.0;violations=[]
    for bi,body in enumerate(bodies):
        last=[-1]*len(mapping)
        for pos,label in enumerate(body):
            cl=mapping[label]; den=pools[cl]-(1 if last[cl]>=0 else 0)
            if den<=0 or last[cl]==label:
                violations.append((bi,pos,label,cl)); return False,-math.inf,violations
            total-=math.log(den);last[cl]=label
    return True,total,violations
def evaluate(go_path):
    start,_=check_frozen()
    go=load(go_path); assert go.get('status')=='GO_FROZEN_SELECTION'
    selection=load(OUT/'SELECTION_AUDIT_v3.json')
    assert selection['status']=='ALL_CASE_SELECTIONS_VERIFIED_BEFORE_TRUTH_ACCESS' and selection['truth_access'] is False
    # Only now, after the selection audit, record a truth-open marker and open trial fixture/truth.
    marker={'status':'TRIAL_INPUT_AND_TRUTH_ACCESS_AFTER_GO_AND_SELECTION_AUDIT',
      'source_sha256':sha(Path(__file__)),'selection_audit_sha256':sha(OUT/'SELECTION_AUDIT_v3.json'),
      'go_sha256':sha(go_path),'input_opened':False,'truth_opened':False}
    write_new(OUT/'TRUTH_AUDIT_EXECUTION_v3.json',marker)
    input_raw=(TRIAL/'SOLVER_INPUT.json').read_bytes(); truth_raw=(TRIAL/'TRUTH_SEPARATE.json').read_bytes()
    prep=load(TRIAL/'PREPARE_RESULT.json')
    assert sha_bytes(input_raw)==prep['fixture_sha256']
    assert sha_bytes(truth_raw)==prep['truth_sha256']
    solver=json.loads(input_raw); truth=json.loads(truth_raw)
    cases={x['case_id']:x for x in solver['cases']}; truths={x['case_id']:x for x in truth['cases']}
    results=[]
    for row in selection['cases']:
        cid=row['case_id']; selected=row['selected']; c=cases[cid]; t=truths[cid]
        case_result=row['case_result']; finalists=case_result.get('finalists',[])
        final_replay=[]
        for f in finalists:
            mp=f['map']; assert len(mp)==len(t['key_label_to_plain_character'])
            assert all(type(v) is int and 0<=v<len(c['alphabet']) for v in mp)
            ok,ch,viol=legal_and_channel(c['ciphertext_bodies'],mp)
            assert ok,(cid,'illegal finalist',viol[:1])
            raw=float(f['text_score']); joint=raw+ch
            assert abs(joint-float(f['joint_score']))<1e-7,(cid,'joint mismatch')
            final_replay.append({'map':mp,'raw_text_score':raw,'channel_log_probability':ch,'joint_objective':joint})
        ranked=sorted(final_replay,key=lambda x:(-x['joint_objective'],x['map']))
        if selected is None:
            assert not finalists and row['status']=='UNKNOWN_NO_FINALIST'
            selected_metrics={'status':'UNKNOWN_NO_SELECTION'}
            assert not final_replay
        else:
            assert ranked and ranked[0]['map']==selected['map'],(cid,'selected not finalist argmax')
            mp=selected['map']; alpha=c['alphabet']; bodies=c['ciphertext_bodies']; plain_truth=t['plain_bodies']; key=t['key_label_to_plain_character']
            assert len(mp)==len(key)==83 and len(bodies)==len(plain_truth)==8
            assert [len(b) for b in bodies]==[len(g) for g in plain_truth]
            assert all(type(q) is int and 0<=q<len(mp) for b in bodies for q in b)
            ok,ch,viol=legal_and_channel(bodies,mp); assert ok
            decoded=[''.join(alpha[mp[q]] for q in b) for b in bodies]
            key_chars=[alpha[v] for v in mp]
            key_matches=sum(a==b for a,b in zip(key_chars,key))
            body_matches=[sum(a==b for a,b in zip(d,g)) for d,g in zip(decoded,plain_truth)]
            chars=sum(body_matches); char_total=sum(len(x) for x in plain_truth)
            assert len(key)==83 and char_total==914 and len(plain_truth)==8
            obj=ranked[0]['joint_objective']; assert abs(obj-float(selected['joint_score']))<1e-7
            selected_metrics={'status':'EVALUATED','physical_recency_legal':ok,'recency_log_probability':ch,
              'joint_objective':obj,'key_matches':key_matches,'key_count':len(key),
              'key_accuracy':key_matches/len(key),'character_matches':chars,'character_count':char_total,
              'character_accuracy':chars/char_total,'per_body_matches':body_matches,
              'exact_bodies':sum(x==y for x,y in zip(decoded,plain_truth)),'body_count':8,
              'exact_key':key_matches==len(key),'exact_text':decoded==plain_truth,
              'independent_finalist_argmax':True}
        results.append({'case_id':cid,'finalist_count':len(finalists),
          'independently_scored_finalists':final_replay,'selected_metrics':selected_metrics})
    out={'status':'INDEPENDENT_FINAL_AUDIT_COMPLETE','source_sha256':start['source_sha256'],
      'go_sha256':sha(go_path),'selection_audit_sha256':sha(OUT/'SELECTION_AUDIT_v3.json'),
      'solver_input_sha256':sha_bytes(input_raw),'truth_sha256':sha_bytes(truth_raw),
      'cases':results,'scope':'Four fixed synthetic controls only; all eight bodies fitted, no holdout, no actual/private/ninth inference.'}
    write_new(OUT/'REVIEW_RESULT_v3.json',out)
    print(json.dumps({'status':out['status'],'evaluated_cases':sum(x['selected_metrics']['status']=='EVALUATED' for x in results),
      'unknown_cases':sum(x['selected_metrics']['status']!='EVALUATED' for x in results)}))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','selection','evaluate']);ap.add_argument('--go')
    a=ap.parse_args()
    if a.stage=='freeze':freeze()
    elif a.stage=='selection':
        if not a.go:ap.error('--go is required for selection audit')
        validate_go_and_selection(a.go)
    else:
        if not a.go:ap.error('--go is required for evaluation')
        evaluate(a.go)
