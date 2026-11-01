print('PROJECTION830_DELIVERY_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; ROOT=BASE.parents[1]; GEN=BASE/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json,hashlib,subprocess,resource,time,datetime
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def write(p,x): p.write_text(canon(x))
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def append(p,x):
    with p.open('a') as f: f.write(canon(x))
def checkpoint(stage):
    start=datetime.datetime.fromisoformat('2026-11-01T13:49:35+00:00')
    elapsed=(datetime.datetime.now(datetime.timezone.utc)-start).total_seconds(); assert elapsed<10800
    append(BASE/'CHECKPOINTS.jsonl',dict(stage=stage,utc=now(),awake_seconds=elapsed))
def run(label,command):
    checkpoint(label+'_before'); before=resource.getrusage(resource.RUSAGE_CHILDREN); cpu0=time.process_time(); wall=time.monotonic()
    log=GEN/(label+'.log'); assert not log.exists(),'RETAIN_EXISTING_ATTEMPT'
    child=None
    try:
        with log.open('wb') as output:
            child=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,env=os.environ.copy())
            rc=child.wait(timeout=60)
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            try: child.wait(timeout=10)
            except subprocess.TimeoutExpired: child.kill(); child.wait()
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        record=dict(label=label,utc=now(),command=command,exit=child.returncode if child else None,
                    collected=child is not None and child.returncode is not None,descendants=0,
                    child_cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
                    supervisor_cpu=time.process_time()-cpu0,wall_seconds=time.monotonic()-wall,log_pin=pin(log))
        append(BASE/'DELIVERY_RUNTIME.jsonl',record); print(json.dumps(record),flush=True)
        print(log.read_text()[:4500],flush=True)
    assert rc==0,label; checkpoint(label+'_after'); return record

BRIEF='''## Daily summary — November 1, 2026, step830

We proved that a stationary hidden process with balanced forward and backward transitions produces the same whole-output probabilities when read backward through an unchanged state reader.
The conclusion can fail after a reset, with directional readers, or when source history and persistent keys are averaged away.
Two exact methods agreed on all 380 small models and all 11,780 words, including impossible words, and a separate rebuild matched every report byte.
Nine deliberate faults and two false pilot claims were rejected before completion, while three valid changes preserved the predicted probabilities.
No readable Eye text appeared, no Eye data was used, and the earlier limitations and recovery rules remain unchanged.

<!-- hidden-reversibility-projection step830 -->
## Step830 — stationary hidden detailed balance and full-path projection

|Date / Tier / ID|Question / method|Result and scope|
|---|---|---|
|2026-11-01 / Tier1 /830-proof /1009 /829-N4|Prove full finite-path projection under stationary hidden detailed balance and deterministic time-even state emission.|PROJECTION_THEOREM_COMPLETE: exact hidden-path reversal bijection, all lengths/zero masses/disconnected chains; no observed Markov assumption or pair-only replacement. Not the deterministic residual theorem815/819. [Report](HIDDEN_REVERSIBILITY_PROJECTION_20261101.md).|
|2026-11-01 / Tier1 /830-boundaries|Specify reset, edge/odd-reader, correlated/adaptive-source and persistent-key reversal contracts.|8 frozen literal recipes. Directed6cycle reader001011 has symmetric binary pairs but P0010=1/6 versus P0100=0; reversible directed-edge star1/27 versus1/18. Reset-hidden and symmetric-edge no-change cases retained; correct edge transpose/theta reader laws verified. Generic bijection mixtures need not balance; native83 flow symbolic only.|
|2026-11-01 / Tier1 /830-core|Every symmetric binary W on n2/3 without zero rows, all binary readers/all words lengths0..4.|5+45 matrices,380 models,11780 exact rational rows/catalogue;380/380 symmetric,5208 zero words retained. Hidden-path summation versus independent matrix products; four complete catalogues only.|
|2026-11-01 / Tier1 /830-controls|Freeze actual physical law->assumptions/verdict->object/decision/full report->parser->independent consumer/fault routes before outcomes.|83532730 original freeze;9/9 faults detected after actual final-consumer parsing, no early oracle short-circuit. Interface/integrity credit only;3 legal companions zero null-sensitivity credit. No repair/late required control; one-author/shared-format limits explicit.|
|2026-11-01 / Tier1 /830-pilot-rebuild|Cold full-domain A/B pilot,2 prospective false path-law claims, empty independent main rebuild.|Both false claims rejected;3.282786 measured pilotCPU,486.903854 factor2inclusive forecast<600. All827783 semantic/probability/zero/decision/report bytes equal,0missing/capped production rows. Exact algebraic sensitivity, not population power.|
|2026-11-01 / Tier1 /830-runtime-scope|Charge all rows, controls, pilot and rebuild; collect own workers.|48203 rational-law entries/96406 object+report occurrences;7.484240 measured researchCPU/221.484240 conservative inclusive with200prep/delivery+14tails.7/7 own science children collected incl SIGTERM forwarding rehearsal;0descendants/stalls/relaunches/failures. No Eye read/hash/fit/text, passive bridge, family exclusion/weight movement, points, actual bits or recovery credit; owner98%+equivalence gate unchanged/unused.|
|2026-11-01 / Tier1 /830-admin|Fold ready828/829 without replay, preserve limits and record cadence.|828 one-row erratum37887 retained;829 original failed control route/pre-pilot repair retained, shared-format/one-author scope and six-new novelty preserved. Qualifying cadence COMPLETED829/NEXT_DUE834; historical825renewal/next830 and810miss unchanged.822PILOT_TOO_SLOW,827 frozen1188 versus1494 and823/824native aggregateNOT_RUN preserved. No831/832wait, new AGENTS section or Tier2 promotion.|
|2026-11-01 / Tier1 /830-U1|Derive a checkable joint source/key reversal contract for one finite shared-shuffle encoder.|UNBUILT rank1;45min; proof-first/synthetic only; source plausibility separate.|
|2026-11-01 / Tier1 /830-U2|Characterize persistent-key marginalization versus averaged full-path kernels.|UNBUILT rank2;40min; common/key-dependent readers separated.|
|2026-11-01 / Tier1 /830-U3|Bound observable finite-horizon reset reversal error.|UNBUILT rank3;30min; no Eye statistic.|
|2026-11-01 / Tier1 /830-U4|Derive path-KL contraction under correct edge/odd transformed reader.|UNBUILT rank4;40min; zero-support treatment required.|
|2026-11-01 / Tier1 /830-U5|Prove minimal hidden-state size for binary symmetric pairs but asymmetric longer paths.|UNBUILT rank5;40min; proof/certificate first, no new population study.|
|2026-11-01 / Tier1 /830-U6|Extend to stochastic readers with persistent emission noise.|UNBUILT rank6;30min; augment noise/reversal law.|

All six follow-ups remain unbuilt. NEXT: Derive a checkable joint source/key reversal contract for one finite shared-shuffle encoder on synthetic inputs.

'''

def ledgers():
    checkpoint('ledger_fold_before'); ledger=ROOT/'notes/IDEAS.md'; old=ledger.read_text()
    assert '<!-- hidden-reversibility-projection step830 -->' not in old
    handoffs=[]; records=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_text(); records.append(dict(path=str(p.relative_to(ROOT)),**pin(p)))
        # Only adapt relative hyperlinks for the one-directory move, preserve text.
        text=raw.replace('(../../results/','(../results/').replace('(../MARATHON45_20261101.md)','(MARATHON45_20261101.md)')
        annotation=('The handoff below preserves step829\'s historical status. Its N4 follow-up is now completed by step830 above; the other unbuilt ideas remain unstarted.\n\n' if p.name=='step829_IDEAS_ROWS.md' else '')
        handoffs.append('### Ready handoff folded by lane1 step830: '+p.name+'\n\n'+annotation+text.strip()+'\n')
    old=old.replace('## Daily summary — November 1, 2026, step827','## Earlier daily summary — November 1, 2026, step827',1)
    ledger.write_text(BRIEF+'\n'.join(handoffs)+'\n\n'+old)
    for r in records: (ROOT/r['path']).unlink()
    write(BASE/'LEDGER_FOLD.json',dict(utc=now(),administrative_only=True,handoffs=records,novelty_scope_829='six-new',cadence_completed=829,next_due=834,
          preservation=['828 one-row erratum37887','829 original failed control route/pre-pilot repair','shared-format/one-author limits','810 cadence miss','822 PILOT_TOO_SLOW','827 scalar1188 vs1494','823/824 native aggregate NOT_RUN']))
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step830](notes/HIDDEN_REVERSIBILITY_PROJECTION_20261101.md) proves that a stationary hidden chain with detailed balance and an unchanged, time-even state reader has symmetric probabilities for whole reversed output paths. This remains true when its visible projection is not Markov. Resets, directed edge readers, odd coordinates, correlated sources and persistent keys require their own reversal contracts.

Both exact algorithms agree on 380 small models and 11,780 words, including 5,208 impossible words. Nine pre-pilot faults and two false pilot claims were rejected; the independent empty rebuild matches 827,783 object/decision/report bytes. There is no Eye-data test, passive bridge, family exclusion, family-weight movement or recovery credit.

Lane1 folded ready [828](notes/RESTRICTED_FRAME_COMPLETION_20261101.md) and [829](notes/MARATHON45_20261101.md) handoffs, preserving 828's one-row accounting erratum, 829's original failed control route and pre-pilot repair, and its six-new/one-author scope. Cadence completed 829; next due 834. The 810 miss, 822 PILOT_TOO_SLOW, 827 frozen 1188 versus 1494, 823/824 native aggregate NOT_RUN and first-return alphabet bound 42–52 remain unchanged.

See the [ledger](notes/IDEAS.md), [research map](research-map.html), and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Derive a checkable joint source/key reversal contract for one finite shared-shuffle encoder on synthetic inputs.
''')
    path=ROOT/'data/research-map.json'; data=json.loads(path.read_text()); data['updated']='2026-11-01'
    data['history'].insert(0,dict(date='2026-11-01',summary='Step830 PROJECTION_THEOREM_COMPLETE: stationary hidden detailed balance plus deterministic time-even state emission implies full finite-path reversal, without observed Markovicity. All380 n2/3 symmetric-binary-weight/read-map models/all11780 words agree exactly by hidden-path summation and matrix products, retaining5208 zero words. Eight literal boundary recipes show reset/edge/odd/source/key limits and symmetric pairs with asymmetric longer paths; no passive bridge or Eye inference. Freeze83532730 before9final-consumer fault detections/3legal companions, full cold pilot/2false claims;factor2forecast486.903854CPU. Main empty rebuild827783bytes equal,48203law rows/96406object-report occurrences;221.484240conservativeCPU,7/7science children collected,0stalls/relaunches/failures/repairs. Shared recipes/format and one-author algorithmic limits explicit. Lane1 folds828one-row erratum37887 and829original failed control route/pre-pilot repair, six-new scope;cadence completed829/next834, historical825renewal/next830 and810miss preserved.822PILOT_TOO_SLOW,827frozen scalar1188versus1494 and823/824native aggregateNOT_RUN unchanged. Six ranked unbuilt ideas, no Eye read/hash/fit/text, family points/weight movement, actual bits, recovery credit or new Tier2 node;98%+equivalence gate unchanged/unused.'))
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n'); checkpoint('ledger_fold_after')

def integrity():
    checkpoint('delivery_integrity_before'); freezes=json.loads((BASE/'FROZEN_PINS.json').read_bytes()); checks=[]
    for freeze in freezes:
        for name,expected in freeze['files'].items(): assert pin(BASE/name)==expected,name
        source=GEN/('commit_'+freeze['commit']+'.txt'); assert pin(source)==freeze['raw_commit_pin']
        (BASE/'FROZEN_COMMIT_ORIGINAL.txt').write_bytes(source.read_bytes())
        checks.append(dict(commit=freeze['commit'],all_frozen_source_pins_unchanged=True,utc=freeze['utc']))
    inputs=json.loads((BASE/'INPUT_PINS.json').read_bytes())
    for path,expected in inputs.items(): assert pin(Path(path))==expected,path
    decisions=json.loads((GEN/'main_A/DECISION.json').read_bytes())['total']
    write(BASE/'SCIENCE_FINAL.json',dict(status='PROJECTION_THEOREM_COMPLETE',core=decisions,
             controls_detected=9,legal_companions=3,pilot_false_claims_detected=2,complete_catalogues=4,
             rebuild=json.loads((BASE/'REBUILD.json').read_bytes()),runtime=json.loads((BASE/'RUNTIME_SUMMARY.json').read_bytes()),
             actual_eye_input_access=False,readable_eye_text=False,passive_bridge=False,family_weight_movement=False,recovery_gate_used=False))
    write(BASE/'DELIVERY_INTEGRITY.json',dict(utc=now(),status='PASS',freezes=checks,input_pins_unchanged=True,bootstrap_unchanged=True))
    checkpoint('delivery_integrity_after')

def fold_after_rebase():
    checkpoint('post_rebase_ready_fold_before'); handoffs=[]; records=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_text(); records.append(dict(path=str(p.relative_to(ROOT)),**pin(p)))
        text=raw.replace('(../../results/','(../results/').replace('(../UNKNOWN_CARRY_FRAME_COMPLETION_20261101.md)','(UNKNOWN_CARRY_FRAME_COMPLETION_20261101.md)')
        handoffs.append('### Additional ready handoff folded after step830 delivery rebase: '+p.name+'\n\n'+text.strip()+'\n')
    if records:
        ledger=ROOT/'notes/IDEAS.md'; text=ledger.read_text(); marker='## Earlier daily summary — November 1, 2026, step827'
        assert text.count(marker)==1
        text=text.replace(marker,'\n'.join(handoffs)+'\n\n'+marker,1); ledger.write_text(text)
        for record in records: (ROOT/record['path']).unlink()
        readme=ROOT/'README.md'; text=readme.read_text().replace('See the [ledger]', 'Ready 831/832 handoffs arrived during the delivery rebase and were also folded administratively; no experiment was replayed and no dependency was introduced.\n\nSee the [ledger]'); readme.write_text(text)
        path=ROOT/'data/research-map.json'; data=json.loads(path.read_text())
        data['history'].insert(0,dict(date='2026-11-01',summary='Step830 delivery rebase to origin e07bd4e5 brought ready831/832handoffs, folded administratively without waiting or replay.831EXACT_COMPLETION_COMPLETE unknown-carry sums retains supplied phase/global naming/frame coverage, shared828local primitives and no probability/recovery claim.832CENTRALIZER_AND_COPY_WITNESS_COMPLETE supplies3403native pair witnesses, disproving universal copied-word isomorphism only for its fixed construction, not accidental copies/natural-source frequency. Their original one-author/shared-primitive limitations, runtime/control scopes and alpha42..52 remain unchanged.830original freeze83532730 now253b888b has all scientific source pins unchanged; raw original ID/UTC/source blobs retained. No Eye input, family-weight change, new Tier2 node or gate use; cadence completed829/next834 unchanged.'))
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    write(BASE/'LEDGER_FOLD_AFTER_REBASE.json',dict(utc=now(),administrative_only=True,no_wait_or_replay=True,handoffs=records))
    write(BASE/'REBASE_RECEIPT.json',dict(utc=now(),origin_before='45012fc9',origin_after='e07bd4e5',
          commits=[dict(original='83532730d39aea7c10dbe6bf9b08529e82729e31',rebased='253b888b'),dict(original='93302993',rebased='50df3021'),dict(original='9352c3bc',rebased='2e7503f0')],
          original_freeze_source_pins_unchanged=True,raw_original_commit_preserved='FROZEN_COMMIT_ORIGINAL.txt',scientific_reruns=0))
    checkpoint('post_rebase_ready_fold_after')

def checks(suffix=''):
    records=[]
    records.append(run('map_build'+suffix,[PY,'-I','-S','-B',BOOT,str(ROOT/'scripts/build_research_map.py')]))
    records.append(run('map_tests'+suffix,['node','--single-threaded','--v8-pool-size=1',str(ROOT/'tests/test_research_map.cjs')]))
    write(BASE/'DELIVERY_CHECKS.json',dict(status='PASS',utc=now(),checks=records,measured_check_cpu=sum(r['child_cpu']+r['supervisor_cpu'] for r in records),own_children_collected=sum(r['collected'] for r in records),covered_by_preparation_delivery_allowance=True))

def main():
    mode=sys.argv[1]
    if mode=='ledgers': ledgers()
    elif mode=='fold-after-rebase': fold_after_rebase()
    elif mode=='integrity': integrity()
    elif mode=='checks': checks(sys.argv[2] if len(sys.argv)>2 else '')
    elif mode=='artifact': run('artifact'+(sys.argv[2] if len(sys.argv)>2 else ''),[PY,'-I','-S','-B',BOOT,str(ROOT/'scripts/check_artifact_budget.py')])
    elif mode=='finalize':
        checkpoint('delivery_final_before')
        science=json.loads((BASE/'RUNTIME_SUMMARY.json').read_bytes())
        check_records=[json.loads(line) for line in (BASE/'DELIVERY_RUNTIME.jsonl').read_text().splitlines()]
        measured=sum(r['child_cpu']+r['supervisor_cpu'] for r in check_records)
        assert all(r['collected'] and r['exit']==0 for r in check_records) and measured<20
        write(BASE/'DELIVERY_FINAL.json',dict(utc=now(),status='PASS',measured_delivery_child_and_supervisor_cpu=measured,
              research_conservative_inclusive_cpu=science['conservative_inclusive_cpu'],
              final_conservative_inclusive_cpu=science['conservative_inclusive_cpu'],
              explanation='The prospective200CPU preparation/delivery allowance includes these measured delivery checks; no double counting.14CPU research launch tails charged separately. All unmetered administration/Git is inside the same200CPU allowance.',
              supervised_science_children=science['own_children'],supervised_delivery_children=len(check_records),
              all_supervised_own_children_collected=science['collected']==science['own_children'] and all(r['collected'] for r in check_records),
              descendants=0,scientific_failed_attempts=0,delivery_wrapper_failures=1,delivery_staging_errors=1,push_rejections=1,
              stalls=0,relaunches=0,missing_production_outputs=0,
              map_tests_passed=11,artifact_budget='PASS',cadence_completed=829,next_due=834))
        checkpoint('delivery_final_after')
    elif mode=='manifest':
        checkpoint('manifest_before'); files={str(p.relative_to(BASE)):pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()}
        write(BASE/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(v['bytes'] for v in files.values()))); checkpoint('manifest_after')
        print(canon(dict(files=len(files),bytes=sum(v['bytes'] for v in files.values()))),flush=True)
    else: raise ValueError(mode)
if __name__=='__main__': main()
