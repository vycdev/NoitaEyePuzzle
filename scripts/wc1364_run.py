"""Timed, reaped single-worker controller for WRONGCERT1364."""
from wc1364_common import *

def start():
    assert not (R/'START.json').exists()
    elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat('2026-11-17T08:53:41+00:00')).total_seconds()
    write(R/'START.json',dict(start_utc='2026-11-17T08:53:41Z',start_awake=awake()-elapsed,hard_cap_seconds=9000,workers=1,numerical_threads=1,owned=['scripts/wc1364_*.py','generated/wc1364/','results/wrongcert_1364_20261117/','notes/WRONGCERT_20261117.md','notes/pending/step1364_IDEAS_ROWS.md'],allowed_answers=[str(LANE/f'generated/rg1346/answers/{t}_r716.json') for t in TAGS]))
    clock('start')

def stage0_pin():
    clock('stage0_before')
    rel='results/portfolio_1360_20261117/FREEZE.json'
    committed=subprocess.check_output(['git','show',BASE+':'+rel])
    assert (ROOT/rel).read_bytes()==(LANE/rel).read_bytes()==committed
    freeze=json.loads(committed);pins=[dict(kind='freeze',commit=BASE,**pin(ROOT/rel))]
    source_rows=[p for p in freeze['pins'] if p['path'].startswith('scripts/')]+[freeze['accept_rule_source']]
    # physical() is a separate independent replay dependency; pin it to the same commit.
    replay='scripts/tq1283_replay.py'
    source_rows.append(dict(path=replay,sha256=hashlib.sha256(subprocess.check_output(['git','show',BASE+':'+replay])).hexdigest()))
    for row in source_rows:
        for root in (ROOT,LANE):
            assert pin(root/row['path'])['sha256']==row['sha256'],row['path']
        assert hashlib.sha256(subprocess.check_output(['git','show',BASE+':'+row['path']])).hexdigest()==row['sha256']
        pins.append(dict(kind='source',**pin(ROOT/row['path'])))
    for name in ('search','lm_en.npz','lm_fi.npz'):
        rel='generated/pf1360/'+name;expected=next(p for p in freeze['pins'] if p['path']==rel)
        raw=(LANE/rel).read_bytes();assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
        dest=G/name;dest.write_bytes(raw)
        if name=='search':dest.chmod(0o755)
        pins.append(dict(kind='copy',source=str(LANE/rel),expected=expected,local=pin(dest)))
    protocol=read(ROOT/'results/rung716_1346_20261117/PROTOCOL.json')
    for tag in TAGS:
        row=next(x for x in protocol['inputs'] if x['tag']==tag+'_r716')
        for field in ('input','answer'):
            expected=row[field];raw=(LANE/expected['path']).read_bytes()
            assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
            dest=G/('inputs' if field=='input' else 'answers')/(tag+'.json');dest.write_bytes(raw)
            pins.append(dict(kind='open_development_'+field,source=str(LANE/expected['path']),expected=expected,local=pin(dest)))
    checkpoint('PINS',status='PASS',commit=BASE,pins=pins,freeze_sha256=pin(ROOT/'results/portfolio_1360_20261117/FREEZE.json')['sha256'],threshold=freeze['threshold'],no_sealed_input_or_answer_access=True)

def child_solve():
    from wc1364_model import solve
    tag,size,distance,cap,mode,output=sys.argv[2:]
    p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
    kw=dict(fix=mode in ('fixed','badprefix'),bad_prefix=mode=='badprefix',bad_row=mode=='badrow')
    result=solve(p,a,int(size),int(distance),float(cap),**kw)
    write(output,dict(tag=tag,mode=mode,**result))

def call(tag,size,distance,cap,mode,label):
    out=G/'outputs'/(label+'.json')
    rc=timed('child_solve',label,cap+90,tag,size,distance,cap,mode,out)
    if rc==0 and out.exists():
        result=read(out)
    else:result=dict(tag=tag,mode=mode,size=size,distance_required=distance,status='CHILD_CAPPED' if rc<0 else 'CHILD_ERROR',returncode=rc)
    event('SOLVES',label=label,output=pin(out) if out.exists() else None,**{k:v for k,v in result.items() if k not in ('key','plaintext','stats')})
    return result

def child_check():
    ns=historical();rows=[]
    # Independent finite check of the exact row parameterization (all 5! rows).
    even_narrow=[];products=set()
    for row in itertools.permutations(range(5)):
        d=ns['defect'](row)
        if d<=2 and d%2==0:even_narrow.append(row)
    for u,v in itertools.combinations(range(5),2):
        for w,z in itertools.combinations(range(5),2):
            row=list(range(5));row[u],row[v]=row[v],row[u];row[w],row[z]=row[z],row[w]
            products.add(tuple(row))
    assert products==set(even_narrow)
    for tag in TAGS:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
        assert ns['legal'](a['key'],29,27)
        assert ns['encrypt'](a['plaintext'],a['key'],29)==p['ciphertext']
        assert ns['physical'](a['plaintext'],a['key'],29)==p['ciphertext']
        assert ns['decrypt'](p['ciphertext'],a['key'],29)==a['plaintext']
        assert ns['certificate'](p,a['key'],a['plaintext'])
        fixed=read(G/'outputs'/(tag+'_fixed.json'))
        assert fixed['status'] in ('OPTIMAL','FEASIBLE')
        assert ns['certificate'](p,fixed['key'],fixed['plaintext'])
        rows.append(dict(tag=tag,characters=1027,messages=9,known_key_roundtrip=True,fixed_cp_solution_certified=True))
    assert read(G/'outputs/en0_badrow.json')['status']=='INFEASIBLE'
    assert read(G/'outputs/en0_badprefix.json')['status']=='INFEASIBLE'
    checkpoint('STAGE0_CHECKS',status='PASS',rows=rows,finite_row_parameterization=dict(cards=5,all_permutations=120,legal_even_defect_at_most_2=len(products),exact_set_equality=True),illegal_single_swap_rejected=True,one_wrong_known_prefix_with_planted_key_rejected=True)

def stage0():
    stage0_pin()
    for tag in TAGS:
        got=call(tag,0,0,60,'fixed',tag+'_fixed')
        assert got['status'] in ('OPTIMAL','FEASIBLE'),got
    for mode in ('badrow','badprefix'):
        got=call('en0',0,0,30,mode,'en0_'+mode)
        assert got['status']=='INFEASIBLE',got
    assert timed('child_check','stage0_certifier',60)==0
    checkpoint('STAGE0',status='PASS')

def child_postcheck():
    label=sys.argv[2];out=read(G/'outputs'/(label+'.json'));tag=out['tag'];ns=historical()
    p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
    size=out['size']
    if size:
        p={**p,'ciphertext':[r[:size] for r in p['ciphertext']],'crib':[r[:size] for r in p['crib']]}
        a={**a,'plaintext':[r[:size] for r in a['plaintext']]}
    assert ns['certificate'](p,a['key'],a['plaintext'])
    assert ns['certificate'](p,out['key'],out['plaintext'])
    assert ns['physical'](out['plaintext'],out['key'],29)==p['ciphertext']
    distance=sum(x!=y for rr,ss in zip(a['plaintext'],out['plaintext']) for x,y in zip(rr,ss))
    assert distance==out['distance'] and distance>=out['distance_required']
    # The frozen equivalence certifier uses precisely these two legal witnesses.
    equivalent=bool(ns['certificate'](p,a['key'],a['plaintext']) and ns['certificate'](p,out['key'],out['plaintext']) and ns['physical'](a['plaintext'],a['key'],29)==p['ciphertext'] and ns['physical'](out['plaintext'],out['key'],29)==p['ciphertext'])
    write(R/(label+'_CERTIFICATE.json'),dict(tag=tag,size=size,distance=distance,legal=True,all_messages_exact_reencrypt=True,existing_equivalence_certificate=equivalent,counts_as_wrong_under_task_wording=not equivalent,below_98_percent=bool(size==0 and distance>=21),output=pin(G/'outputs'/(label+'.json'))))

def stage1():
    clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS'
    checkpoint('PILOT_PLAN',sizes=[40,80,0],tags=['en0','fi0'],distance=21,caps=[30,240,600],stage_cap_seconds=3000,seed=1364,model=pin(ROOT/'scripts/wc1364_model.py'),all_true_witness_variables_hinted=True,interpretation='d>=21 challenges the 98% criterion. Any legal full re-encryption witness is automatically equivalent under the existing two-witness certificate; such outputs cannot also be non-equivalent wrong text. No impossible non-equivalence predicate is silently substituted.')
    began=awake();rows=[]
    for tag in ('en0','fi0'):
        for size,cap in ((40,30),(80,240),(0,600)):
            label=f'{tag}_pilot_{size or "full"}'
            got=call(tag,size,21,cap,'unknown',label)
            summary={k:v for k,v in got.items() if k not in ('key','plaintext','stats')}
            summary['label']=label
            if got['status'] in ('FEASIBLE','OPTIMAL'):
                assert timed('child_postcheck',label+'_certifier',60,label)==0
                summary.update(outcome='DISTANT_EQUIVALENT_FOUND',certificate=pin(R/(label+'_CERTIFICATE.json')))
            elif got['status']=='INFEASIBLE':summary['outcome']='PROVEN_NONE'
            elif got['status'] in ('UNKNOWN','CHILD_CAPPED'):summary['outcome']='CAPPED'
            else:raise RuntimeError(summary)
            rows.append(summary)
            checkpoint('STAGE1_PROGRESS',rows=rows,stage_seconds=awake()-began)
    decided=[r for r in rows if r['size']==0 and r['outcome']!='CAPPED']
    checkpoint('STAGE1',status='GO' if decided else 'STOP',rows=rows,full_size_decided=len(decided),stage_seconds=awake()-began,definition_conflict='All legal re-encrypting alternatives satisfy existing equivalence; the 98% distance condition remains distinct.')

def child_accept():
    import numpy as np
    clock('stage3_before')
    for row in read(R/'PINS.json')['pins']:
        if row['kind'] in ('source','freeze'):
            assert pin(row['path'])['sha256']==row['sha256'],row['path']
    frozen=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json');assert frozen['threshold']==-2.46
    assert pin(ROOT/frozen['accept_rule_source']['path'])['sha256']==frozen['accept_rule_source']['sha256']
    assert hashlib.sha256(subprocess.check_output(['git','show',BASE+':scripts/pf1360_common.py'])).hexdigest()==frozen['accept_rule_source']['sha256']
    tables={}
    for lang in ('en','fi'):
        expected=next(p for p in frozen['pins'] if p['path']==f'generated/pf1360/lm_{lang}.npz')
        assert pin(G/f'lm_{lang}.npz')['sha256']==expected['sha256']
        with np.load(G/f'lm_{lang}.npz') as data:tables[lang]={k:data[k] for k in data.files}
    ns=historical();ns['tables_for']=lambda lang:tables[lang]
    defs(ROOT/'scripts/pf1360_common.py',{'assess'},ns)
    rows=[]
    for tag in TAGS:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'))
        got=ns['assess'](p,a,-2.46)
        rows.append(dict(tag=tag,role='planted_positive',margin=got['suffix_mean']+2.46,**got))
    # Only full-size candidates may challenge the all-nine frozen rule.
    for line in (R/'SOLVES.jsonl').read_text().splitlines():
        r=json.loads(line)
        if r['mode']!='unknown' or r['size']!=0 or r['status'] not in ('FEASIBLE','OPTIMAL'):continue
        out=read(r['output']['path']);p=read(G/'inputs'/(out['tag']+'.json'))
        got=ns['assess'](p,out,-2.46)
        rows.append(dict(tag=out['tag'],label=r['label'],role='below_98_negative',distance=out['distance'],margin=got['suffix_mean']+2.46,**got))
    negatives=[r for r in rows if r['role']=='below_98_negative']
    checkpoint('STAGE3',status='PASS_EXECUTION',unchanged_assess_ast=True,threshold=-2.46,rows=rows,positives=4,positive_accepts=sum(r['accepted'] for r in rows if r['role']=='planted_positive'),negatives=len(negatives),false_accepts=sum(r['accepted'] for r in negatives),closest_negative=max(negatives,key=lambda r:r['margin']) if negatives else None,limit='An empty negative set cannot validate rejection of certified inaccurate text.')

def audit_stop():
    """Finish the remaining read-only checks when the pilot requires STOP."""
    clock('stage2_before')
    assert read(R/'STAGE1.json')['status']=='STOP'
    checkpoint('STAGE2',status='NOT_RUN_PILOT_STOP',rule_blocker='Stage 1 explicitly forbids the main campaign unless at least one full-size plant is decided.',en1='NOT_RUN',fi1='NOT_RUN',readable_decoy_match=None,decoy_status='NOT_ATTEMPTED_PILOT_STOP')
    assert timed('child_accept','accept_rule_control_audit',120)==0

def manifest():
    clock('stage4_before')
    assert pin(ROOT/'scripts/wc1364_model.py')==read(R/'PILOT_PLAN.json')['model']
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[r['pid'] for r in children if r['event']=='launch'];reaps=[r['pid'] for r in children if r['event']=='reap']
    assert sorted(launches)==sorted(reaps)
    # Before finishing, recheck every historical source and input copy pin.
    for row in read(R/'PINS.json')['pins']:
        if row['kind'] in ('source','freeze'):
            assert pin(row['path'])['sha256']==row['sha256']
        elif 'local' in row:
            assert pin(row['local']['path'])==row['local']
    import importlib.metadata
    checkpoint('BULK_MANIFEST',files=files,total_bytes=sum(p['bytes'] for p in files),sources=[pin(ROOT/'scripts'/f'wc1364_{s}.py') for s in ('common','model','run')],versions={p:importlib.metadata.version(p) for p in ('ortools','numpy')},regeneration=[PY+' -B scripts/wc1364_run.py start',PY+' -B scripts/wc1364_run.py stage0',PY+' -B scripts/wc1364_run.py stage1',PY+' -B scripts/wc1364_run.py audit_stop',PY+' -B scripts/wc1364_run.py report_stop',PY+' -B scripts/wc1364_run.py manifest'],historical_pins_preserved=True,all_children_reaped=True,children=len(launches),sealed_inputs_answers_or_states_opened=False,Eye_access=False,other_clone_writes=False,new_installations=False)
    checkpoint('STAGE4',status='COMPLETE',tracked_number='Unchanged: 449/1027 supplied (7/16) on the 29-card practice deck; no Eye/83-card or owner-gate credit.',solver_constraint='A certified same-ciphertext alternative is equivalent under the existing certifier; the unresolved challenge is a legal witness at distance >=21, not non-equivalence.',research_outcome='UNKNOWN; pilot stopped without a full-size decision.')

def report_stop():
    clock('report_before')
    p=read(R/'STAGE1.json');accept=read(R/'STAGE3.json');assert p['status']=='STOP'
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    durations={r['tag']:r['seconds'] for r in children if r['event']=='reap'}
    solves=[json.loads(s) for s in (R/'SOLVES.jsonl').read_text().splitlines()]
    summaries=[];superseded=[]
    for row in solves:
        rec={k:v for k,v in row.items() if k!='output'}
        if row['output'] and pin(row['output']['path'])==row['output']:
            out=read(row['output']['path'])
            rec['statistics']=dict(line.split(': ',1) for line in out.get('stats','').splitlines() if ': ' in line)
        else:superseded.append(dict(record=row,reason='Unfrozen preliminary fixed-key control repeated after fixing its internal decomposition coordinates; summary/hash retained, work file reused. No historical input or frozen output was replaced.'))
        summaries.append(rec)
    checkpoint('SOLVER_STATISTICS',rows=summaries,superseded_precheck_records=superseded)
    lines=[]
    for tag in ('en0','fi0'):
        r=[x for x in p['rows'] if x['tag']==tag]
        cells=[]
        for size in (40,80,0):
            x=next(x for x in r if x['size']==size)
            cells.append(f"{x['outcome'].replace('PROVEN_NONE','NONE')} {x['solver_seconds']:.2f}s / {durations[x['label']]:.2f}s")
        lines.append('| '+tag+' | '+' | '.join(cells)+' |')
    positive_lines=['| '+r['tag']+f" | {r['suffix_mean']:.6f} | {r['margin']:+.6f} | {'accept' if r['accepted'] else 'reject'} |" for r in accept['rows'] if r['role']=='planted_positive']
    next_task='Table-encode the legal L1249 action rows and repeat the full-size 21-difference pilot on en0 and fi0.'
    note=f'''# WRONGCERT — step 1364, lane 3

**Unresolved: neither full-size pilot produced a certified alternative or a proof of none. The frozen accept rule therefore has zero certified inaccurate negatives to test; rejection of wrong text remains unvalidated. No new readable recovery appeared.**

The exact CP-SAT model shares 29 unknown card names and 27 action rows across nine reset messages, with suffix letters and deck states explicit. Supplied readers are floor(29x/27); timing is emit → advance → action. Two swaps represent exactly identity/3-cycle/disjoint swaps; first-row identity and reader prohibition are enforced. All 449 prefix cells are fixed; 578 suffix cells are unknown. The planted witness is only a hint. Distance ≥21 fails 98% accuracy.

Stage 0 **PASS**: 4/4 planted round trips and fixed-key/text CP witnesses certify (4,108 characters). An illegal single-swap row and wrong prefix under the planted key are INFEASIBLE. Exhausting 120 five-card permutations confirms exactly 36 legal rows. An initial control capped during presolve; supplying the known key's internal swap coordinates resolved this, and controls were repeated before freezing the pilot. Preliminary statuses remain recorded.

The 1298 binary hash is `a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba`. Rule, certifier dependencies and FREEZE match `a2b702ed6`; PINS.json records full hashes. Unmodified `assess()` uses pinned tables and threshold **−2.46 nats/letter**.

Times are **solver / whole child seconds**. All 360 cells at size 40 are known: NONE is trivial. Size 80 has 720 cells; full size has 1,027. CAPPED implies no uniqueness result.

|Plant|40/message|80/message|Full size|
|---|---|---|---|
{chr(10).join(lines)}

Full size has 193,634 variables and 437,753 constraints. Both pilots remain undecided, triggering Stage 1 STOP. **en1/fi1 full searches: not run, 0s**, blocked by that rule. Five-state collection and readable decoys were not attempted; largest satisfiable decoy match is **unmeasured**.

Stage 3 rechecks source/table hashes and runs the unchanged rule: **{accept['positive_accepts']}/4 positives accepted; false accepts 0/0 certified negatives; closest negative margin unavailable.** Margin = suffix mean +2.46.

|Planted positive|Suffix mean|Margin|Decision|
|---|---:|---:|---|
{chr(10).join(positive_lines)}

Definition conflict: the existing certifier calls any two legal same-ciphertext witnesses equivalent, including distance ≥21. Excluding every equivalent state excludes the entire challenge class. Accuracy is a separate requirement. This distance-21 search establishes neither uniqueness nor accept-rule robustness.

Tracked-number note: **unchanged**, 449/1,027 known on the 29-card practice deck; no Eye/83-card or owner-gate credit.

Constraint for solver lanes: challenge certification plus **distance ≥21**; ciphertext equivalence alone does not establish 98% accuracy.

Start **2026-11-17T08:53:41Z**; CLOCK/CHILDREN.jsonl record awake time and reaping. One worker/thread; all children reaped. Only four open development answers were read. No live sealed/Eye access, other-clone writes, installation or shared-ledger edit. Receipts: `results/wrongcert_1364_20261117/`; ignored bulk: `generated/wc1364/`. BULK_MANIFEST.json records versions, hashes, sizes and original commands (fresh task storage required for replay).

NEXT: {next_task}
'''
    (ROOT/'notes/WRONGCERT_20261117.md').write_text(note)
    pending=f'''An exact puzzle model passed all four supplied-key controls but capped on both full-size attempts to find inaccurate text. No new readable text or certified inaccurate challenge appeared, so the frozen accept rule's rejection guarantee remains untested.

|Date / step / tier|Hypothesis and test|Result|Numerical receipt|
|---|---|---|---|
|2026-11-17 / WRONGCERT1364 / Tier 1|At 7/16 known on L1249 p29, seek legal all-nine witnesses ≥21 suffix letters from the open planted text, then challenge frozen 1360 acceptance.|UNCLEAR; Stage 1 STOP, both full pilots CAPPED; en1/fi1 and readable decoy blocked by pilot rule.|4/4 fixed controls certified; 2/2 invalid controls rejected; full en0 {next(x for x in p['rows'] if x['tag']=='en0' and x['size']==0)['solver_seconds']:.2f}s and fi0 {next(x for x in p['rows'] if x['tag']=='fi0' and x['size']==0)['solver_seconds']:.2f}s; frozen positives {accept['positive_accepts']}/4, false accepts 0/0 negatives, no closest margin. [Note](../WRONGCERT_20261117.md)|

NEXT: {next_task}
'''
    (ROOT/'notes/pending/step1364_IDEAS_ROWS.md').write_text(pending)
    print(json.dumps(dict(note_words=len(note.split()),positive_accepts=accept['positive_accepts'],false_accepts=0,negatives=0)),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
