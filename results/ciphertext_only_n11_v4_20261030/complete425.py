"""Post-seal native receipts, including discovery before a scoring timeout.

The frozen solver remains unchanged. Its Python output is written after scoring;
the native TSV is closed earlier. Thus a whole-case timeout must not be mistaken
for zero native classes. This reporting adapter reads both, after sealing.
"""
import json
import shutil
import time
import common425 as c
c.install()
from experiment349 import seal
from solver270 import parse_witness,legal,physical
from campaign425 import cohort

def read(name):return json.loads((c.ROOT/name).read_text())

def native_summary(row):
    tag=row['tag'];stem=row['stem'];p=read(f'generated/solver/packet{tag}.input.json');params=p['params']
    answer=None if row['is_null'] else read(f'generated/evaluator/packet{tag}.answer.json')
    truth=None if answer is None else ''.join(map(str,c.canon(x for b in answer['plaintext'] for x in b)))
    command=read(f'generated/solver/{stem}.process.json')['command'];seed=int(command[command.index('--seed')+1])
    reps=[]
    for rep in range(4):
        child=f'{stem}_r{rep}';path=c.ROOT/f'generated/solver/{child}.tsv'
        if not path.exists():continue
        count=0;found=False;first_verified=False
        for line in path.open():
            fields=line.rstrip('\n').split('\t');count+=1
            if count==1 or fields[4]==truth:
                key=parse_witness(fields[5:],params)
                text=c.history().old.decode(key,p['ciphertext'])
                assert text is not None and legal(key) and physical(key,text)==p['ciphertext']
                assert ''.join(map(str,c.canon(x for b in text for x in b)))==fields[4]
                first_verified=True
                if fields[4]==truth:found=True
        op=c.ROOT/f'generated/solver/{child}.output.json'
        r=json.loads(op.read_text()) if op.exists() else None
        np=c.ROOT/f'generated/solver/{child}.native_stats.json'
        native_stats=json.loads(np.read_text())['stats'] if np.exists() else None
        if native_stats is not None:assert native_stats['classes']==count
        reps.append(dict(stem=child,native_seed=seed*10+rep,classes=count,first_complete_class_physically_verified=first_verified,
            planted_class_discovered=found if truth is not None else None,postprocessing_completed=r is not None,
            stats=r['stats'] if r is not None else native_stats,native_counters_captured=native_stats is not None,
            tsv_sha256=c.digest(path),tsv_bytes=path.stat().st_size))
    row['native_runs']=reps
    row['native_any_complete_class']=any(r['first_complete_class_physically_verified'] for r in reps)
    row['native_planted_class_discovered']=any(r['planted_class_discovered'] for r in reps) if truth is not None else None
    if truth is not None and not row['success']:
        if not row['native_planted_class_discovered']:
            row['miss_cause']='DISCOVERY'
        elif not row['pipeline_completed']:
            row['miss_cause']='NOISE'
            row['miss_detail']='349 whole-pipeline timeout fallback; planted class found but no final selection. NOISE here does not establish sampling noise as cause.'
        elif row['miss_cause'] is None:
            row['miss_cause']='UNRESOLVED'
    return row

def supplement(name):
    current=read(name+'.json')
    if 'rows' not in current:return current
    paths=[c.ROOT/f"generated/solver/{row['stem']}_r{rep}{suffix}" for row in current['rows'] for rep in range(4) for suffix in ['.tsv','.native_stats.json']]
    seal(name+'_NATIVE_OUTPUT_SEAL',[p for p in paths if p.exists()])
    raw=c.ROOT/(name+'_INITIAL_REPORT.json')
    if not raw.exists():shutil.copyfile(c.ROOT/(name+'.json'),raw)
    current['rows']=[native_summary(row) for row in current['rows']]
    if name=='PILOT':
        power=any(r['native_any_complete_class'] for r in current['rows'] if not r['is_null'])
        current.update(status='POWER_PASS' if power else 'POWER_FAIL',power_measured_from='All sealed native TSVs, not only postprocessed seed JSONs')
    if name=='DEVELOPMENT':
        current['miss_counts']={s:sum(r['miss_cause']==s for r in current['rows']) for s in ['DISCOVERY','INFORMATION','NOISE','STABLE-INFORMATION','UNRESOLVED']}
    current['native_reporting_checkpoint']=c.clock(name+'_native_reporting_checkpoint')
    c.save(name+'.json',current)
    return current

def main():
    pilot=supplement('PILOT')
    choice=read('BUDGET_CHOICE.json')
    b1=any(r['native_any_complete_class'] for r in pilot['rows'] if r['arm']=='B1' and not r['is_null'])
    b2=any(r['native_any_complete_class'] for r in pilot['rows'] if r['arm']=='B2' and not r['is_null'])
    if choice['power_pass'] != (pilot['status']=='POWER_PASS') or choice['primary_finds_class']!=b1 or choice['B2_finds_class']!=b2:
        shutil.copyfile(c.ROOT/'BUDGET_CHOICE.json',c.ROOT/'BUDGET_CHOICE_INITIAL_REPORT.json')
        shutil.copyfile(c.ROOT/'BUDGET_CHOICE_SEAL.json',c.ROOT/'BUDGET_CHOICE_INITIAL_SEAL.json')
        choice.update(primary_finds_class=b1,B2_finds_class=b2,power_pass=pilot['status']=='POWER_PASS',
            reporting_correction='Native TSV class discovery survives postprocessing timeout; no model, solver, budget, selection or inputs changed',checkpoint=c.clock('corrected_budget_choice_before_any_missing_stage2_generation'))
        # No B2 promotion is possible: its doubled16-case forecast is15360s,
        # already greater than the entire14400s cap before the1800s reserve.
        assert choice['chosen']=='B1' and not choice['B2_allowed']
        c.save('BUDGET_CHOICE.json',choice)
        c.save('BUDGET_CHOICE_SEAL.json',dict(sha256=c.digest(c.ROOT/'BUDGET_CHOICE.json')))
    c.save('NATIVE_REPORTING_CORRECTION.json',dict(
        cause='Frozen wrapper summarizes completed Python seed outputs, which are emitted only after all source scoring. A nonempty sealed native TSV already contains complete physical classes even if the pipeline times out.',
        change='Reporting and native power accounting only; historical349 source and all425 frozen solver adapters remain byte-identical. Initial summaries preserved.',
        fallback='349 timeout fallback NOISE is retained when a planted native class exists; this is pipeline failure, not evidence for a noise mechanism. Absent planted native class retains DISCOVERY priority.',
        checkpoint=c.clock('native_reporting_correction')))
    dev=read('DEVELOPMENT.json')
    if pilot['status']=='POWER_PASS' and dev['status']=='NOT RUN':
        assert not any((c.ROOT/f'generated/solver/packet{t}.input.json').exists() for t in range(425200000,425200008))
        shutil.copyfile(c.ROOT/'DEVELOPMENT.json',c.ROOT/'DEVELOPMENT_INITIAL_POWER_REPORT.json')
        from telemetry425 import install
        install()
        good=cohort('DEVELOPMENT',list(range(425200000,425200008)),list(range(425210000,425210008)),'B1')
        if good:
            cohort('RUNG',list(range(425300000,425300008)),list(range(425310000,425310008)),'B1')
        else:
            c.save('RUNG.json',dict(status='NOT RUN',plants=None,of_plants=4,nulls_accepted=None,of_nulls=4,blocker='Development gate failed; no rung packets generated',checkpoint=c.clock('rung_development_stop')))
    supplement('DEVELOPMENT');supplement('RUNG')
    print(json.dumps(dict(pilot=read('PILOT.json')['status'],budget=read('BUDGET_CHOICE.json')['chosen'],development=read('DEVELOPMENT.json')['status'],rung=read('RUNG.json')['status'])),flush=True)

if __name__=='__main__':main()
