"""TCROWS pinned controls and staged synthetic campaign."""
from tr1278_common import *
def setup():
    clock('stage0_start',True)
    commit=subprocess.check_output(['git','rev-parse','7d20f7b8d']).decode().strip()
    paths=[v['path'] for v in read(ROOT/'results/tcprefix_1275_20261110/PINS.json')['pins']]
    paths += [v['path'] for v in read(ROOT/'results/tcprefix_1275_20261110/FREEZE.json')['code']]
    paths += ['scripts/kc1152_models.py','scripts/tc2_1165_models.py','scripts/rj1224_models.py','results/tcprefix_1275_20261110/ANATOMY.json','results/tcprefix_1275_20261110/DEV.json','results/tcprefix_1275_20261110/FREEZE.json']
    pins=[]
    for path in dict.fromkeys(paths):
        current=pin(ROOT/path)
        old=subprocess.check_output(['git','show',commit+':'+path])
        assert current['sha256']==sha(old),('PIN_DRIFT',path)
        pins.append(current)
    dev=read(ROOT/'results/tcprefix_1275_20261110/DEV.json')
    for call in dev['calls']:
        for kind in ('input','output','log'):assert pin(ROOT/call[kind]['path'])==call[kind]
    prefix=G/'inputs/dev_FI_prefix.json';key=G/'inputs/dev_FI_prefix_key.json'
    p=read(ROOT/'generated/pf1275/inputs/dev_FI.json');q=truncated(p)
    k=read(ROOT/'generated/pf1275/outputs/dev_FI.json.prefix.json')['keys'][0]
    model.verify(q,k);write(prefix,q);write(key,k)
    import importlib.metadata as md
    dump('PINS',dict(utc=utc(),start=START,deadline=(dt.datetime.fromisoformat(START)+dt.timedelta(hours=3)).isoformat(),base_commit=commit,pins=pins,prefix=pin(prefix),prefix_key=pin(key),input_allowlist=paths+['generated/pf1275/inputs/dev_EN.json','generated/pf1275/inputs/dev_FI.json','generated/pf1275/outputs/dev_FI.json.prefix.json','generated/pt1270/answers/pilot_FI.json','results/tcpartial_1270_20261110/SOURCES.json'],owned=['scripts/tr1278_*.py','notes/TCROWS_20261110.md','notes/pending/step1278_IDEAS_ROWS.md','results/tcrows_1278_20261110/','generated/tr1278/'],versions={v:md.version(v) for v in ('python-sat','numpy')},workers=1,no_eye=True))
    dump('FREEZE_STAGE0',dict(utc=utc(),before_run=True,row_definition='Identical in every legal key satisfying only truncated prefix observations; one negated witness-row query per queried row, then unqueried rows for full classification. No other witness rows fixed in queries. UNKNOWN never fixed.',proof_cap=1200,completion='1245 bijection/support encoding restricted to free rows; prefix rows constants/hard units, never assumptions; forward card-provenance clauses at free-row use; exact suffix bank letters; block whole suffix for distinct-text enumeration',controls='10 roundtrips,10 three-row completions,wrong hard row UNSAT,legal wrong action UNSAT,independent six-card enumeration',stage1_cap=900,stage1_success='Full nine-message legal re-encryption and >=98% characters; up to20 distinct suffixes or cap',stage2='If FI passes, one pinned1245 exact EN-prefix attempt, no soft tables,840s',no_gate_credit=True,code=[pin(v) for v in sorted((ROOT/'scripts').glob('tr1278_*.py'))]))
    checkpoint('PINS',status='PASS')
def controls():
    tag='stage0_controls' if not (G/'outputs/stage0_controls.json').exists() else 'stage0_controls_batched'
    dump('CONTROLS_CODE',dict(utc=utc(),tag=tag,code=[pin(v) for v in sorted((ROOT/'scripts').glob('tr1278_*.py'))],reason='Constant-fold fully fixed actions and batch sound letter implications; preserve original bounded timing precheck.'))
    out,call=launch(tag,dict(cap=180),mode='checks')
    dump('STAGE0_CONTROLS',dict(utc=utc(),result=out,call=call));checkpoint('CONTROLS',status=out['status'])
    assert out['status']=='PASS',out
def proofs():
    clock('stage0_row_proofs',True)
    p=dict(prefix=read(G/'inputs/dev_FI_prefix.json'),prefix_key=read(G/'inputs/dev_FI_prefix_key.json'),cap=1200)
    out,call=launch('stage0_row_proofs',p,mode='proofs')
    dump('ROW_PROOFS',dict(utc=utc(),status=out['status'],call=call,queried_total=out.get('queried_total'),queried_classified=out.get('queried_classified'),fixed_rows=sum(map(len,out.get('fixed_rows',{}).values())),free_rows=len(out.get('free_rows',[])),unknown_rows=len(out.get('unknown_rows',[])),reason=out.get('reason')))
    checkpoint('ROW_PROOFS',status=out['status'])
    return out['status']=='PASS'
def stage1():
    clock('stage1_fi_completion',True)
    proof=read(G/'outputs/stage0_row_proofs.json')
    assert proof['status']=='PASS' and not proof['unknown_rows'],'EXACT_ROW_PARTITION_REQUIRED'
    assert read(R/'STAGE0_CONTROLS.json')['result']['status']=='PASS'
    p=read(ROOT/'generated/pf1275/inputs/dev_FI.json')
    p.update(cap=900,fixed_rows=proof['fixed_rows'],phase_key=read(G/'inputs/dev_FI_prefix_key.json'),max_texts=20)
    dump('FREEZE_FI',dict(utc=utc(),before_completion=True,cap=900,max_distinct_suffix_texts=20,selection='First complete legal certificate, sealed before grading; later certificates describe ambiguity only.',row_proofs=pin(G/'outputs/stage0_row_proofs.json'),fixed_row_count=sum(map(len,proof['fixed_rows'].values())),free_row_count=len(proof['free_rows']),code=[pin(v) for v in sorted((ROOT/'scripts').glob('tr1278_*.py'))]))
    out,call=launch('dev_FI_completion',p,mode='complete')
    files=[pin(v) for v in sorted((G/'outputs').glob('dev_FI_completion*')) if v.is_file()]
    dump('SEAL_FI',dict(utc=utc(),before_evaluator_answer_read=True,files=files,call=call,selected_index=0 if out.get('keys') else None))
    answer=read(ROOT/'generated/pt1270/answers/pilot_FI.json');model.verify(p,answer)
    grades=[]
    for i,k in enumerate(out.get('keys',[])):
        model.verify(p,k)
        residuals=[[b,t,answer['plaintext'][b][t],v] for b,row in enumerate(k['plaintext']) for t,v in enumerate(row) if v!=answer['plaintext'][b][t]]
        grades.append(dict(index=i,correct=1027-len(residuals),characters=1027,residuals=residuals,legal_reencryption=True,equivalence_certified=True,equivalence='Planted and recovered legal key/text pairs independently re-encrypt all nine identical ciphertext messages.',passes=len(residuals)<=20))
    passed=bool(grades and grades[0]['passes'])
    prior=read(ROOT/'results/tcprefix_1275_20261110/DEV.json')
    dump('DEV_FI',dict(utc=utc(),status=out['status'],passes=passed,selected=grades[:1],alternative_grades=grades[1:],distinct_suffix_texts=out.get('distinct_suffix_texts',0),certified_representative_keys=len(out.get('keys',[])),enumeration_exhausted=out.get('enumeration_exhausted',False),key_count_scope='One representative per distinct text; unused-row key multiplicities not enumerated.',call=call,stats=out.get('stats'),free_rows_used=out.get('free_rows_used'),last_failure=out.get('last_failure'),prior1275=dict(inclusive_seconds=prior['calls'][1]['seconds'],prefix_seconds=prior['grades'][1]['prefix_seconds'],extension_rounds=1337,outcome='CAPPED; no full certificate')))
    checkpoint('STAGE1',passes=passed,status='PASS' if passed else 'STOP_FI_FAILED')
    return passed
if __name__=='__main__':
    {'setup':setup,'controls':controls,'proofs':proofs,'fi':stage1}[sys.argv[1]]()
