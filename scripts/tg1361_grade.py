"""Seal, replay and grade the finished synthetic 29-card practice-deck job.

No search is launched. Historical functions are loaded as unchanged AST nodes
to avoid their import-time writes to shared or read-only research directories.
Run each numerical stage through this file's timed, reaped child controller.
"""
import os
import sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast
import collections
import datetime as dt
import hashlib
import json
import math
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/tg1361'
R = ROOT / 'results/tcgrade_1361_20261117'
SOURCE = Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-tctime_1298_resume/results/tctime_1298_resume/generated')
LANE1 = Path('/Users/vycdev/code/NoitaEyePuzzle')
OLD = ROOT / 'results/tctime_1298_20261111'
PRIOR = ROOT / 'results/tccollect_1326_20261116'
PF = ROOT / 'results/portfolio_1360_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
NEG = ('fresh_1_en_plant', 'fresh_4_en_shuffled', 'fresh_5_fi_free')
for folder in (G, G/'tmp', G/'cache', R):
    folder.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')

def pin(path):
    path = Path(path)
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
                bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def clock(stage, **extra):
    start = read(R/'START.json')
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW)-start['raw_uptime_start']
    row = dict(utc=utc(), stage=stage, awake_seconds=elapsed,
               free_bytes=shutil.disk_usage(ROOT).free, **extra)
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    assert 0 <= elapsed < 7200, 'TWO_HOUR_LIMIT'
    return row

def defs(path, names, ns):
    nodes = [n for n in ast.parse(Path(path).read_text()).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), ns)

def historical():
    import numpy as np
    ns = dict(np=np, Path=Path, G=G, ROOT=ROOT, L=L)
    defs(ROOT/'scripts/tq1283_common.py',
         {'readers', 'inverse', 'defect', 'legal', 'encrypt', 'decrypt', 'certificate'}, ns)
    defs(ROOT/'scripts/tq1283_replay.py', {'physical', 'projection'}, ns)
    defs(ROOT/'scripts/tq1283_model.py', {'lm_score'}, ns)
    defs(ROOT/'scripts/tt1298_run.py', {'grade', 'selected'}, ns)
    defs(ROOT/'scripts/tc1326_grade.py', {'independent_replay'}, ns)
    return ns

def replay(ns, packet, out):
    legal = ns['legal'](out['key'], packet['n'], packet['a'])
    assert legal
    proj = ns['projection'](packet, out['key'])
    assert proj['text'] == out['plaintext']
    assert abs(proj['objective']-out['objective']) < 1e-7
    for field in ('reader_hits', 'crib_hits'):
        assert proj[field] == out[field]
    cert = bool(ns['certificate'](packet, out['key'], out['plaintext']))
    assert cert == out['certificate']
    assert abs(ns['lm_score'](out['plaintext'], packet['language'])-out['lm']) < 1e-7
    physical = ns['physical'](out['plaintext'], out['key'], 29)
    matches = sum(x == y for a,b in zip(physical,packet['ciphertext']) for x,y in zip(a,b))
    supplied = sum(x is not None and x == y for a,b in zip(packet['crib'],out['plaintext']) for x,y in zip(a,b))
    assert supplied == 511
    independent = ns['independent_replay'](packet, out['key'], out['plaintext']) if cert else None
    assert (matches == 1027) == cert
    return dict(legal=True, certificate=cert, projection_replay=True,
                objective_replay=True, LM_replay=True, exact_reencrypt=matches == 1027,
                reencryption_matches=matches, supplied_text_matches=supplied,
                physical_crib_hits=proj['crib_hits'], reader_hits=proj['reader_hits'],
                independent=independent)

def copy_verified(source, target, expected=None):
    before = pin(source)
    if expected:
        assert before['sha256'] == expected['sha256']
        if 'bytes' in expected:
            assert before['bytes'] == expected['bytes']
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    after = pin(target)
    assert before['sha256'] == after['sha256'] and before['bytes'] == after['bytes']
    assert pin(source) == before
    return dict(source=before, copy=after)

def stage0():
    clock('stage0_before')
    old = read(OLD/'LONGJOB_INPUTS.json')
    prior = read(PRIOR/'INTERIM_SEAL.json')
    plan = read(SOURCE/'JOB_PLAN.json')
    result = read(SOURCE/'RESULT.json')
    progress = read(SOURCE/'PROGRESS.json')
    assert result['fatal'] is None and not result['answers_opened']
    assert pin(SOURCE/'JOB_PLAN.json')['sha256'] == old['plan']['sha256'] == result['plan_sha256'] == progress['plan_sha256']
    assert result['cases'] == progress['cases'] and not progress['active']
    copies = [copy_verified(SOURCE/name, R/name) for name in ('RESULT.json','PROGRESS.json','JOB_PLAN.json')]
    pins = []
    # All frozen executable and numerical-table pins; only their exact paths.
    for row in plan['pins']:
        source = SOURCE/Path(row['path']).name if '/generated/' in row['path'] else ROOT/row['path']
        got = pin(source)
        assert (got['bytes'],got['sha256']) == (row['bytes'],row['sha256']), row['path']
        pins.append(dict(expected=row, actual=got))
    for row in prior['graders']:
        assert pin(ROOT/row['path']) == row
        pins.append(dict(expected=row, actual=row))
    for model in read(OLD/'LM.json')['models']:
        copies.append(copy_verified(ROOT/model['tables']['path'], G/f"lm_{model['language']}.npz", model['tables']))
    readable = read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    for row in readable['training']:
        source = ROOT/'generated/tt1298/books'/Path(row['path']).name
        copies.append(copy_verified(source, G/'books'/source.name, row))
    assert pin(ROOT/readable['rule_source']['path']) == readable['rule_source']
    rows, segment_manifest = [], []
    for case in plan['cases']:
        tag = case['tag']
        state = next(x for x in result['cases'] if x['tag'] == tag)
        original = next(x for x in old['rows'] if x['tag'] == tag)
        assert state['plan_sha256'] == result['plan_sha256']
        ip = copy_verified(SOURCE/case['input'], G/'inputs'/(tag+'.json'), original['input'])
        assert case['input_sha256'] == ip['copy']['sha256']
        op = copy_verified(SOURCE/state['best']['path'], G/'selected'/(tag+'.json'), state['best'])
        if state['status'] == 'CERTIFIED':
            earlier = next(x for x in prior['rows'] if x['tag'] == tag)
            assert op['copy']['sha256'] == earlier['output']['sha256']
        assert state['status'] in ('CERTIFIED','CAPPED')
        rows.append(dict(tag=tag,status=state['status'],input=ip,output=op,
                         charged_seconds=state['charged_seconds'],completed_segments=state['completed_segments'],
                         answer_sha256=original['answer_sha256'],answer_bytes=original['answer_bytes']))
        if tag in NEG:
            for segment in range(1,state['completed_segments']+1):
                name = f'{tag}_best_after_{segment}.json'
                rec = copy_verified(SOURCE/'state'/name, G/'state'/name)
                endpoint = SOURCE/'outputs'/f'{tag}_seg{segment}.json'
                raw = copy_verified(endpoint,G/'outputs'/endpoint.name) if endpoint.exists() else None
                segment_manifest.append(dict(tag=tag,segment=segment,
                    start='warm' if segment > 1 and segment%2 else 'fresh',best=rec,endpoint=raw))
    ns = historical()
    replays = [dict(tag=row['tag'], **replay(ns,read(ROOT/row['input']['copy']['path']),
                         read(ROOT/row['output']['copy']['path']))) for row in rows]
    assert sum(x['certificate'] for x in replays) == 3
    write(R/'PREANSWER_REPLAY.json',dict(status='PASS',rows=replays,
        interpretation='PASS means exact agreement with the unchanged stored projection/certificate, not six certificates. The three documented CAPPED projections fail physical re-encryption as expected.'))
    write(R/'SEGMENT_MANIFEST.json',dict(rows=segment_manifest,total=len(segment_manifest)))
    write(R/'SEAL.json',dict(utc=utc(),answers_opened=False,rows=rows,pins=pins,
        copies=copies,readability=readable,segments=pin(R/'SEGMENT_MANIFEST.json'),
        replay=pin(R/'PREANSWER_REPLAY.json'),source_result=pin(SOURCE/'RESULT.json'),
        prior_seal=pin(PRIOR/'INTERIM_SEAL.json'),prior_answer_commitments=pin(OLD/'LONGJOB_INPUTS.json'),
        scripts=[pin(Path(__file__))],claim='Six selected states and all 124 per-segment incumbents sealed before the three remaining answers. Procedural separation only.'))
    write(R/'STAGE0.json',dict(status='PASS',checkpoint=clock('stage0_checkpoint'),
         selected=6,certificates=3,capped=3,segment_best_states=len(segment_manifest),answers_opened=False))

def committed(path):
    data = subprocess.check_output(['git','show','HEAD:'+str(path.relative_to(ROOT))])
    assert hashlib.sha256(data).hexdigest() == pin(path)['sha256']

def readability():
    import numpy as np
    ns = dict(np=np, G=G, ROOT=ROOT, ABC=ABC, collections=collections, math=math, _MODEL=None)
    defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    ns['model']()
    assert pin(G/'lm27.npy')['sha256'] == read(R/'SEAL.json')['readability']['table']['sha256']
    return ns

def stage1():
    clock('stage1_before')
    committed(R/'SEAL.json')
    committed(R/'PREANSWER_REPLAY.json')
    seal = read(R/'SEAL.json')
    assert pin(Path(__file__)) == seal['scripts'][0]
    ns = historical()
    answers = {}
    for tag in NEG:
        row = next(x for x in seal['rows'] if x['tag'] == tag)
        p = ROOT/'generated/tt1298/long_answers'/(tag+'.json')
        # Hash is checked before parsing any answer text.
        assert pin(p)['sha256'] == row['answer_sha256'] and p.stat().st_size == row['answer_bytes']
        answers[tag] = read(p)
    selected = []
    for row in seal['rows']:
        if row['tag'] not in NEG:
            continue
        p,out = read(ROOT/row['input']['copy']['path']),read(ROOT/row['output']['copy']['path'])
        grade = ns['grade'](p,answers[row['tag']],out)
        selected.append(dict(tag=row['tag'],original_1298_grade=grade,
                             at_least_98=grade['correct']>=1007,
                             certified=bool(out['certificate']),
                             every_difference_certified_equivalent=bool(out['certificate'])))
    rr = readability()
    nulls = []
    trajectories = []
    for row in read(R/'SEGMENT_MANIFEST.json')['rows']:
        tag = row['tag']
        packet = read(G/'inputs'/(tag+'.json'))
        out = read(ROOT/row['best']['copy']['path'])
        grade = ns['grade'](packet,answers[tag],out)
        rec = dict(tag=tag,segment=row['segment'],start=row['start'],correct=grade['correct'],
                   certificate=out['certificate'],LM=out['lm'],objective=out['objective'])
        if row['endpoint']:
            endpoint=read(ROOT/row['endpoint']['copy']['path'])
            eg=ns['grade'](packet,answers[tag],endpoint)
            rec.update(endpoint_correct=eg['correct'],endpoint_certificate=endpoint['certificate'],
                       endpoint_LM=endpoint['lm'],endpoint_objective=endpoint['objective'])
        trajectories.append(rec)
        if tag != NEG[0]:
            f=rr['features'](out['plaintext']);ind=rr['independent_features'](out['plaintext'])
            assert all(abs(f[k]-ind[k])<1e-7 for k in f)
            nulls.append(dict(tag=tag,segment=row['segment'],certificate=bool(out['certificate']),
                A27v3=f,independent_agrees=True,
                check_1298_failure=bool(out['certificate'] or f['accepted_v3']),
                FI_validated=tag != NEG[2]))
    prior=read(PRIOR/'GRADES.json')['rows']
    passing=sum(r['at_least_98_percent'] and r['certificate'] and r['every_residual_difference_ciphertext_equivalent'] for r in prior)
    fresh1=next(r for r in selected if r['tag']==NEG[0])
    passing+=bool(fresh1['at_least_98'] and fresh1['certified'] and fresh1['every_difference_certified_equivalent'])
    clean=not any(r['check_1298_failure'] for r in nulls)
    write(R/'NULL_READABILITY.json',dict(rows=nulls,states=len(nulls),
        readable_projections=sum(r['A27v3']['accepted_v3'] for r in nulls),
        certificates=sum(r['certificate'] for r in nulls),clean_under_frozen_checks=clean,
        check_1298='Stop on certificate OR A27v3 accepted projection, unchanged tt1298_run.py.',
        caveat='A27v3 on accent-folded Finnish is diagnostic only; frozen v4 ready:false. No validated Finnish readability guarantee.'))
    write(R/'TRAJECTORY.json',dict(rows=trajectories))
    write(R/'GRADES.json',dict(utc=utc(),selected=selected,prior_plants=prior,plant_passes=passing,
         fresh_plants=4,nulls_clean_frozen=clean,gate_pass=bool(passing>=3 and clean),
         verdict='Sealed fresh pass at the 50% known-text rung on the 29-card practice deck under the frozen checks.' if passing>=3 and clean else 'FAIL',
         Eye_run_authorized=False,reason='The eyes have no known text; this rung supplies 511 known characters.',
         answers_opened=list(NEG),seal_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
         checkpoint=clock('stage1_checkpoint')))

def stage2():
    clock('stage2_before')
    import numpy as np
    freeze=read(PF/'FREEZE.json')
    base='a2b702ed6'
    source_pins=[freeze[k] for k in ('accept_rule_source','driver_source','portfolio_source','dev_separation')]
    evidence=[]
    for row in source_pins+[pin(PF/'FREEZE.json')]:
        assert pin(ROOT/row['path']) == row
        frozen=subprocess.check_output(['git','show',base+':'+row['path']])
        assert hashlib.sha256(frozen).hexdigest()==row['sha256'],row['path']
        evidence.append(row)
    tables={}
    for lang in ('en','fi'):
        row=next(x for x in freeze['pins'] if x['path']==f'generated/pf1360/lm_{lang}.npz')
        source=LANE1/row['path']
        assert pin(source)['sha256']==row['sha256']
        with np.load(source) as data:
            tables[lang]={k:data[k] for k in data.files}
        evidence.append(dict(expected=row,source=pin(source)))
    ns=historical()
    ns['tables_for']=lambda language:tables[language]
    defs(ROOT/'scripts/pf1360_common.py',{'assess'},ns)
    threshold=freeze['threshold']
    assert threshold == -2.46
    dev=read(PF/'DEV_SEPARATION.json')
    # Three varied committed development decisions: accepted EN, accepted FI,
    # and a null. Answers are unnecessary and are never opened here.
    specs=[next(x for x in dev['rows'] if x['accepted'] and 'en' in x['label']),
           next(x for x in dev['rows'] if x['accepted'] and 'fi' in x['label']),
           next(x for x in dev['rows'] if x['correct'] is None)]
    checks=[]
    if any(x['field'] for x in specs):
        defs(ROOT/'scripts/ln1350_run.py',{'asout'},ns)
    for row in specs:
        def located(record):
            candidates=[ROOT/record['path'],LANE1/record['path']]
            path=next(p for p in candidates if p.exists())
            assert pin(path)['sha256']==record['sha256']
            return path
        packet=read(located(row['input_pin']))
        obj=read(located(row['state_pin']))
        out=ns['asout'](obj[row['field']]) if row['field'] else obj
        got=ns['assess'](packet,out,threshold)
        assert all(got[k]==row[k] for k in got), (row['label'],got)
        checks.append(dict(label=row['label'],exactly_reproduced=True,decision=got,
                           input_pin=row['input_pin'],state_pin=row['state_pin']))
    # Save correctness evidence before applying the rule to unseen job states.
    write(R/'ACCEPT_RULE_CORRECTNESS.json',dict(status='PASS',commit=base,
            rule_import='Unchanged assess() AST, unchanged dependencies and pinned tables; shared module top-level writes are not executed.',
            threshold=threshold,pins=evidence,checks=checks))
    rows=[]
    for row in read(R/'SEGMENT_MANIFEST.json')['rows']:
        p=read(G/'inputs'/(row['tag']+'.json'))
        out=read(ROOT/row['best']['copy']['path'])
        got=ns['assess'](p,out,threshold)
        rows.append(dict(tag=row['tag'],segment=row['segment'],role='negative',
                         margin=got['suffix_mean']-threshold,**got))
    for row in read(R/'SEAL.json')['rows']:
        if row['status']!='CERTIFIED':continue
        p=read(ROOT/row['input']['copy']['path']);out=read(ROOT/row['output']['copy']['path'])
        got=ns['assess'](p,out,threshold)
        rows.append(dict(tag=row['tag'],role='positive',margin=got['suffix_mean']-threshold,**got))
    negatives=[x for x in rows if x['role']=='negative']
    margins=np.array([x['margin'] for x in negatives])
    summary={}
    for tag in NEG:
        subset=[x for x in negatives if x['tag']==tag]
        vals=np.array([x['margin'] for x in subset])
        summary[tag]=dict(count=len(subset),false_accepts=sum(x['accepted'] for x in subset),
                         minimum=float(vals.min()),median=float(np.median(vals)),maximum=float(vals.max()))
    write(R/'ACCEPT_RULE_AUDIT.json',dict(utc=utc(),threshold=threshold,rows=rows,
        negatives=len(negatives),positives=3,false_accepts=sum(x['accepted'] for x in negatives),
        positive_accepts=sum(x['accepted'] for x in rows if x['role']=='positive'),
        margin_definition='suffix_mean - frozen threshold; positive means above the LM threshold',
        negative_margin_quantiles=dict(zip(('min','q25','median','q75','max'),map(float,np.quantile(margins,[0,.25,.5,.75,1])))),
        closest_negative=max(negatives,key=lambda x:x['margin']),by_case=summary,
        caveat='These states have 511 supplied characters (50%), not the 449 (7/16) in 1360. Evidence about the rule, not a verdict on 1360.',
        checkpoint=clock('stage2_checkpoint')))

def child(stage, cap):
    clock(stage+'_launch')
    started=time.clock_gettime(time.CLOCK_UPTIME_RAW)
    log=G/'tmp'/(stage+'.log')
    proc=None
    try:
        with log.open('w') as fd:
            proc=subprocess.Popen([PY,'-B',str(Path(__file__)),stage],cwd=ROOT,stdout=fd,stderr=subprocess.STDOUT)
            with (R/'CHILDREN.jsonl').open('a') as f:
                f.write(json.dumps(dict(utc=utc(),event='launch',stage=stage,pid=proc.pid,cap=cap))+'\n')
            proc.wait(timeout=cap)
    finally:
        if proc is not None:
            if proc.poll() is None:proc.kill()
            proc.wait()
            with (R/'CHILDREN.jsonl').open('a') as f:
                f.write(json.dumps(dict(utc=utc(),event='reap',stage=stage,pid=proc.pid,returncode=proc.returncode,
                    seconds=time.clock_gettime(time.CLOCK_UPTIME_RAW)-started))+'\n')
    assert proc.returncode==0,log.read_text()[-5000:]
    print(json.dumps(dict(stage=stage,status='PASS',clock=clock(stage+'_reaped'))))

if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2],float(sys.argv[3]))
    else:globals()[sys.argv[1]]()
