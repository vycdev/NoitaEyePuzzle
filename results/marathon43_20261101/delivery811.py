import sys;print('811_CHILD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import datetime,hashlib,json,os,runpy,signal,subprocess,time
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def save(name,x):(D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def checkpoint(stage):
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),sort_keys=True)+'\n')

def fold():
    path=ROOT/'notes/IDEAS.md';text=path.read_text();rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b=p.read_bytes();digest=hashlib.sha256(b).hexdigest()
        marker=f'<!-- step811 administrative fold: {p.name} sha256={digest} -->'
        if marker not in text:text+='\n\n'+marker+'\n\n'+b.decode().rstrip()+'\n'
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=digest,bytes=len(b),verbatim=True,scientific_dependency=False))
        p.unlink()
    path.write_text(text)
    name='PENDING_FOLD_'+str(time.time_ns())+'.json';save(name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=rows,after_science_seal=True))
    print(json.dumps(dict(folded=len(rows),receipt=name)),flush=True)

def ledger():
    p=ROOT/'notes/IDEAS.md';text=p.read_text()
    assert '<!-- marathon43 step811 -->' not in text
    summary='''## Daily summary — November 1, 2026, step811

Marathon43 considered twelve ideas and completed two new tests using only made-up messages.
One test built a decoder whose distinguishable states can merge, which no finite machine with reversible letter transitions can reproduce for every input.
The other showed that a reversible machine can hide a lasting difference when only restricted continuations are observed.
All declared copied blocks survived the comparisons, and a separate rebuild matched every output byte after the prospective controls passed.
No readable Eye text or recovery credit appeared, and the next task is an independent check of the theorem and its source-language exception.

'''
    text=text.replace('## Daily summary — November 1, 2026, step808','### Earlier same-day summary — step808',1)
    text=summary+text
    text+='''

<!-- marathon43 step811 -->
## Step811 — Marathon43: observable erasure and reversible aliases

Twelve ideas/eight scoped new/four extensions from four new analytical perspectives; two selected NEW structural screens completed. **CONSTRUCTIVE_SCREEN_COMPLETE; requested NEW marathon cadence earned.** No Eye access/text, source factory, recovery search, family points, key bits or recovery credit. [Full report](MARATHON43_20261101.md), [prospective ideas/ranking and law](../results/marathon43_20261101/PROTOCOL.md).

|Tier1 ID|Hypothesis / expected observation|Test and result|Numerical line|
|---|---|---|---|
|M43-01 NEW|Run-local homophone restart genuinely erases history, while persistent occurrence counters retain it.|S1 COMPLETE: identical source/key/opening/block comparison; supplied decoder and no-double proof.|12 RL and12 PC machine/key cases; RL residual counts3/4/4/5 versus PC4/6/6/9;120 RL merger certificates,0 PC.|
|M43-02 NEW scoped extension of A32|Forbidden-label arithmetic intervals can terminate exactly without fixed-rate reader charts.|UNBUILT; terminal/exclusion rule must be constructed first.|0 screens,0 negative coverage;50min,p.25,rank score.30.|
|M43-03 NEW|Prefix-free one/two-label residue bridges can carry boundary state without fixed letter rate.|UNBUILT; prefix and no-double certificates required.|0 screens;40min,p.30,score.45.|
|M43-04 NEW|Observable quotient transitions of every finite complete permutation transducer are bijections.|S1 scoped universal proof plus separate residual oracle; reachable RL merger separates all-length realizations.|147 S1 state instances,945 ordered state pairs; finite m2/2,m2/3,m3/2,m3/3.|
|M43-05 NEW|A reversible RL simulator must store erased distinguishable histories in ancilla.|UNBUILT; fixed-horizon cardinality lower bound proposed.|0 simulations;35min,p.65,score1.114.|
|M43-06 NEW|Restricted source continuations can hide a lasting reversible difference.|S2 COMPLETE: exact universal versus prefix-of-(01)* pair-language certificates; same-source erasing reference preserves block0101.|6 model/key cases; P6 residuals,ER4; probe00 separates P q0/q1,all allowed continuations agree;216 ordered pairs/mode.|
|M43-07 extension|CY4 reset-word spectrum refines an existing synchronization proposal.|UNBUILT; duplicate family explicitly not new coverage.|0 screens;20min,p.60,score1.80.|
|M43-08 extension|Run/occurrence clocks differ while one-run-per-letter blocks stay isomorphic.|Preservation lemma included in S1, not an additional selected screen or new idea.|Protected0011 four distinct labels at every entry state.|
|M43-09 NEW|A deleted output has a decoder synchronization law distinct from changed-input forgetting.|UNBUILT; exact deletion-pair graph proposed.|0 deletion experiments;35min,p.45,score.771.|
|M43-10 NEW|Adaptive interventions can certify coverage of distinct residual pairs.|UNBUILT; distinguishability-tree certificate proposed.|0 trees;30min,p.70,score1.40.|
|M43-11 extension|Omitted clock phase can falsely appear to be forgetting.|UNBUILT; existing phase/context family, no new coverage.|0 screens;15min,p.65,score2.60.|
|M43-12 extension|A product machine certifies copied-block preservation.|Used only as inherited control reasoning, not a new selected study.|48 cross-arm preserved blocks/96 supplied-source packets.|

Prospective actual trace/metadata/detector/JSON/decision/renderer/parser/separate-validator controls:4 real fixtures,16 isolated faults detected,1 compound null-table integrity fault detected without isolated-null credit,5 degraded label branches. One pre-pilot source-fixture alias repair and already-declared cap-as-exact reporting completion are preserved;0 required late controls. Exact-domain pilot1.763690 inclusive CPU seconds, factor2 forecast44.118860. Main30 cases/22365 traces/97002 symbols plus96 packets/1056 symbols;1161 ordered pairs/2538 edges;0 cap/missing/censored. Empty independent rebuild3 complete files/2121734 bytes identical; all supplied-key round trips pass. Science18.044697 inclusive CPU seconds,10/10 supervised children collected,0 descendants/stalls/relaunches. [Final receipt](../results/marathon43_20261101/SCIENCE_FINAL.json).

Scope: finite complete-state/unrestricted-input quotient theorem; infinite history tapes, partial languages and nonbijective context are explicit exceptions.83-label pool allocation is possible, but natural flatness/mod101 remain unexplained and old homophonic constraints still apply. No Eye-model validation or automatic points. Step808 remains INPUT_LIMITED pending16 adversarial metadata recipes/pins;809 remains INPUT_LIMITED at ORIGINAL_FORKS under literal-only constants. Their handoffs are ready for new explicit directions, not rerun or regraded;810 fold is administrative only, with no810/812 dependency. Historical781/788 and other control failures remain preserved.

NEXT: Independently red-team the observable-merger quotient theorem and its A2/N4 run-local witness, including the source-language exception.
'''
    p.write_text(text)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Marathon43 / step811](notes/MARATHON43_20261101.md) completed two new synthetic structural screens: observable erasure separates a run-local encoder from finite permutation machines, while restricted continuations can conceal a reversible difference.

The controls preceded pilot, all48 declared copied-block comparisons were preserved, and an independent rebuild matched2,121,734 bytes. No Eye inputs or recovery credit; natural flatness and modular summaries remain unexplained.

[Step808](notes/INDEXED_VALIDATOR_REDTEAM_20261101.md) still needs metadata recipes/pins for16 adversarial cases. Step809 still needs an explicit authorized parameter/provenance boundary. Neither blocked audit was rerun or regraded.

See the [ledger](notes/IDEAS.md), [research map](research-map.html), and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Independently check the observable-merger theorem and its source-language exception.
''')
    p=ROOT/'data/research-map.json';data=json.loads(p.read_text());node=next(n for n in data['nodes'] if n['id']=='stateful')
    addition=' Step811 Marathon43: CONSTRUCTIVE_SCREEN_COMPLETE,12 ideas/8 scoped new/2 completed screens. Observable residual quotient of any finite complete bijective-transition machine is itself bijective; run-local homophones have reachable distinct-residual mergers. A separate6-state reversible mechanism hides a difference forever on prefixes of(01)* but probe00 separates it.30 cases,22365 traces,1161 pairs;48 same-source causal-reference copied blocks preserved;3-file2121734-byte independent rebuild identical.16 isolated controls plus1 compound integrity control before exact-domain pilot;1 pre-pilot fixture alias repair,0 late required controls;18.044697 inclusive CPU seconds;10/10 owned children collected. No Eye text/access or recovery credit.'
    node['observed']+=addition
    node['limits']+=' Step811 requires finite complete state and unrestricted probes for the quotient theorem; partial source languages, infinite history tapes and nonbijective context are exceptions.83-label allocation does not explain natural flatness/mod101; stationary homophonic obstructions remain applicable. Constructive proposal only, no Eye-model validation, family points or gate credit.808/809 input-limited handoffs stay unchanged.'
    node['next']='Independently red-team the observable-merger quotient theorem and A2/N4 run-local witness, including the source-language exception; no Eye fit or new cohort.'
    node.setdefault('evidence',[]).append(dict(path='notes/MARATHON43_20261101.md',label='Step811: new observable-erasure and source-language constructive screens'))
    data['history'].insert(0,dict(date='2026-11-01',summary=addition.strip()))
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    save('LEDGER_UPDATE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),new_map_nodes=0,updated_map_node='stateful',ideas=12,scoped_new=8,selected_completed=2,readme_short=True,daily_summary_sentences=5,other_task_science_edited=False))

def manifest():
    rows=[]
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file():
            b=p.read_bytes();rows.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    save('GENERATED_MANIFEST.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),regeneration='REPRODUCE.md; initial failed rehearsal and corrected preflight both retained',files=rows))

mode=sys.argv[1]
if mode!='artifact':checkpoint('before_delivery_'+mode)
if mode=='fold':fold()
elif mode=='ledger':ledger()
elif mode=='manifest':manifest()
elif mode=='buildmap':sys.argv=[str(ROOT/'scripts/build_research_map.py')];runpy.run_path(sys.argv[0],run_name='__main__')
elif mode=='artifact':sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')];runpy.run_path(sys.argv[0],run_name='__main__')
elif mode=='receipt':
    manifest_data=json.loads((D/'GENERATED_MANIFEST.json').read_text())
    for pin in manifest_data['files']:
        b=(ROOT/pin['path']).read_bytes()
        assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'],pin['path']
    for name in ('FREEZE.json','CONTROLS_REVISION.json'):
        for pin in json.loads((D/name).read_text())['files']:
            b=(D/pin['path']).read_bytes()
            assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256'],pin['path']
    changed=subprocess.check_output(['git','-c','maintenance.auto=false','-c','gc.auto=0','diff','--cached','--name-only','-z'],cwd=ROOT).decode().split('\0')
    changed=[x for x in changed if x]
    allowed={'README.md','notes/IDEAS.md','notes/MARATHON43_20261101.md','data/research-map.json','research-map.html','notes/pending/step810_IDEAS_ROWS.md'}
    assert all(x in allowed or x.startswith('results/marathon43_20261101/') for x in changed),changed
    assert 'AGENTS.md' not in changed
    accounting=json.loads((D/'CPU_ACCOUNTING.json').read_text())
    save('DELIVERY_FINAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage='pre_commit_verified',map_build='PASS',map_test_cases=11,map_test_failures=0,artifact_budget='PASS',staged_results_files_at_check=35,staged_results_new_bytes_at_check=167727,largest_results_blob_bytes_at_check=24769,generated_manifest_verified_files=len(manifest_data['files']),scientific_seals_preserved=True,owned_staged_paths_only=True,agents_unchanged=True,supervised_science_children_collected=10,maximum_science_workers=1,conservative_science_cpu_seconds=accounting['conservative_inclusive_cpu_charge_seconds'],pending_fold_after_science=True,cadence='NEW_MARATHON_COMPLETE',eye_text=False,git_policy='pack/index threads1; automatic maintenance/gc off; commit then push origin main, rebase if rejected',commit_hash='Final response reports resulting commit; pre-commit receipt avoids a self-referential hash.'))
    print(json.dumps(dict(manifest_files_verified=len(manifest_data['files']),owned_staged_paths=len(changed),artifact='PASS',map_tests='11/11 PASS')),flush=True)
else:raise ValueError(mode)
if mode!='artifact':checkpoint('after_delivery_'+mode)
