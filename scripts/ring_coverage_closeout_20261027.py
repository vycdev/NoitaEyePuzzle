"""Independent replay and compact reporting for the synthetic ring experiment."""
from array import array
import ast
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ring_coverage_solver_20261027 as run
ROOT,OUT,GEN=run.ROOT,run.OUT,run.GEN


def ordinary_key(ring,mapping):
    inverse=[0]*83
    for label,site in enumerate(ring['phi']):inverse[site]=label
    a=sum(ring['bank']);reads=[-1]*a;swaps=[None]*a
    for site in range(83):
        if not ring['bank'][site]:continue
        letter=mapping[site];reads[letter]=inverse[site]
        u,v=ring['x'][site],ring['y'][site]
        swaps[letter]=[-1,-1] if u<0 else sorted([inverse[u],inverse[v]])
    return dict(S=[inverse[(ring['phi'][label]-1)%83] for label in range(83)],read=reads,transpositions=swaps)


def restore_snapshot():
    """Regenerate the original freeze snapshot without guessing its content."""
    expected=run.read(OUT/'PROTOCOL.json')['pins'][2]['sha256']
    dest=GEN/'native/controller_at_freeze.py'
    if dest.exists():assert hashlib.sha256(dest.read_bytes()).hexdigest()==expected;return
    s=(ROOT/'scripts/ring_coverage_solver_20261027.py').read_text().replace('import msvcrt\n','')
    a=s.index('    # Different controller stages can overlap; serialize append on Windows.')
    b=s.index('    if active>=14400',a)
    original="    # Only the parent controller writes this journal. Workers return clock data.\n    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\\n')\n"
    s=s[:a]+original+s[b:]
    a=s.index('\ndef naming_build():');b=s.index("\nif __name__=='__main__':",a);s=s[:a]+s[b:]
    s=s.replace("['setup','equivalence','build','freeze','naming_build','pipeline','controls']","['setup','equivalence','build','freeze']")
    s=s.replace("    elif mode=='naming':naming(*args)\n",'').replace("    elif mode=='naming_evaluate':naming_evaluate(*args)\n",'')
    for n in range(6):
        t=s.replace("\n\nif __name__=='__main__':",'\n'*n+"if __name__=='__main__':")
        if hashlib.sha256(t.encode()).hexdigest()==expected:
            with dest.open('x',encoding='utf8',newline='\n') as f:f.write(t)
            return
    raise AssertionError('Freeze snapshot reconstruction did not match original digest')


def audit():
    run.clock('Before independent final audit');run.functions();input_rows=[];output_rows=[];named=[]
    scope=run.read(OUT/'SCOPE.json')
    for old in scope['historical_pins']:assert run.pin(ROOT/old['path'])==old
    protocol=run.read(OUT/'PROTOCOL.json')
    for old in protocol['pins'][:2]:assert run.pin(ROOT/old['path'])==old
    frozen=GEN/'native/controller_at_freeze.py'
    assert hashlib.sha256(frozen.read_bytes()).hexdigest()==protocol['pins'][2]['sha256']
    old={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(frozen.read_text()).body if isinstance(n,ast.FunctionDef)}
    now={n.name:ast.dump(n,include_attributes=False) for n in ast.parse((ROOT/'scripts/ring_coverage_solver_20261027.py').read_text()).body if isinstance(n,ast.FunctionDef)}
    # After the research freeze: journal serialization, naming/orchestration,
    # and a null-only corrected wrapper were added. Original functions fixed.
    compared=[n for n in old if n not in ['clock']]
    for name in compared:assert old[name]==now[name],name
    for group,offset in [('dev',100),('plant',1000),('null',2000),('generic',3000)]:
        rng=random.Random(run.SEED+offset);index=run.read(OUT/f'INPUTS_{group}.json')['rows']
        for item in index:
            stem=item['id'];lang=item['language'];c=run.corpus(lang);a=len(c['alphabet'])
            if group=='null':ct=run.null(rng)
            else:
                pt=run.source(c,rng);k=run.key(rng,a) if group=='generic' else run.single83(rng,a)
                ct=run.physical(k,pt);rk=None if group=='generic' else run.ring_key(k)
                assert run.read(GEN/'truth'/f'{stem}.json')==dict(plaintext=pt,key=k,ring=rk)
            packet=run.read(GEN/'inputs'/f'{stem}.json')
            assert packet['ciphertext']==ct and run.pin(GEN/'inputs'/f'{stem}.json')==item['packet']
            assert run.pairs(ct)==run.PREFIX and list(map(len,ct))==run.LENGTHS
            row=dict(id=stem,characters=sum(run.LENGTHS),regenerated=True)
            init_index=OUT/f'INITIALIZATION_{group}_c.json'
            if init_index.exists():
                receipt=next(r for r in run.read(init_index)['rows'] if r['id']==stem)
                values=list(map(int,(GEN/'inputs'/f'{stem}.c').read_text().split()))
                phi,bank=values[:83],values[83:166]
                assert run.pin(GEN/'inputs'/f'{stem}.c')==receipt['output']
                assert sorted(phi)==list(range(83)) and phi[0]==0 and sum(bank)==a
                assert all(not(bank[z] and bank[(z+1)%83]) for z in range(83))
                selected=next((v['horizon'] for v in receipt['steps'] if v['status'] in ['FEASIBLE','OPTIMAL']),None)
                if selected:
                    assert all(bank[(phi[c]+t)%83] for body in ct for t,c in enumerate(body[:selected]))
                row['initializer_horizon']=selected
            if group=='generic':
                seen=set();cycles=[]
                for z in range(83):
                    if z in seen:continue
                    cur=z;length=0
                    while cur not in seen:seen.add(cur);length+=1;cur=k['S'][cur]
                    cycles.append(length)
                row['cycles']=sorted(cycles);assert len(cycles)>1
            input_rows.append(row)
            tags=['check','a'] if group=='dev' else ['a','b','c'] if group=='plant' else ['c']
            for tag in tags:
                raw=run.read(GEN/'outputs'/f'{stem}.{tag}.json');check=run.simulate(raw,ct)
                assert run.ring_legal(raw) and sum(raw['bank'])==a
                assert raw['covered']==check['covered'] and raw['tokens']==check['tokens']
                seal=run.read(OUT/'seals'/f'{stem}.{tag}.json');assert run.pin(GEN/'outputs'/f'{stem}.{tag}.json')==seal['output']
                if tag in ['a','b']:
                    initial=list(map(int,(GEN/'inputs'/f'{stem}.{tag}').read_text().split()))
                    assert raw['phi']==initial[:83]
                    if tag=='a':assert raw['bank']==initial[83:166]
                output_rows.append(dict(id=stem,tag=tag,coverage=check['coverage'],legal=True,simulation_match=True))
                namepath=GEN/'outputs'/f'{stem}.{tag}.names.json'
                if namepath.exists():
                    names=run.read(namepath);mapping=names['mapping'];text=[[mapping[z] for z in row] for row in raw['tokens']]
                    assert text==names['raw']==names['projected'] and names['missing']==0
                    assert sorted(mapping[z] for z in range(83) if raw['bank'][z])==list(range(a))
                    lm=array('f');lm.frombytes((ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32').read_bytes())
                    score=0
                    for row in text:
                        h=[a-1]*3
                        for b in row:score+=lm[((h[0]*a+h[1])*a+h[2])*a+b];h=[h[1],h[2],b]
                    err=abs(score-names['score']);assert err<1e-7
                    reverse={b:z for z,b in enumerate(mapping) if b>=0}
                    assert run.encrypt_ring(raw,[[reverse[b] for b in row] for row in text])==ct
                    ordinary=ordinary_key(raw,mapping)
                    assert run.legal(ordinary) and run.physical(ordinary,text)==ct
                    true_score=0
                    for body in run.read(GEN/'truth'/f'{stem}.json')['plaintext']:
                        h=[a-1]*3
                        for letter in body:
                            true_score+=lm[((h[0]*a+h[1])*a+h[2])*a+letter];h=[h[1],h[2],letter]
                    named.append(dict(id=stem,tag=tag,language_score_error=err,reencryption=True,ordinary_physical_reencryption=True,
                        selected_score=score,planted_score=true_score,selected_minus_planted=score-true_score,
                        diagnosis='Evaluator-only score comparison, after all outputs sealed; no tuning or regrading. True text need not be a substitution of a wrong recovered token sequence.'))
    lines=[json.loads(line) for line in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    assert lines[0]['initial']>=0 and max(r['active_seconds'] for r in lines)<14400
    run.put(OUT/'AUDIT.json',dict(status='PASS',regenerated_packets=len(input_rows),characters=len(input_rows)*sum(run.LENGTHS),
        outputs_checked=len(output_rows),named_checked=len(named),inputs=input_rows,outputs=output_rows,naming=named,
        frozen_functions_unchanged=compared,clock_rows_valid=len(lines),historical_pins_unchanged=True,
        controller_snapshot='Byte-identical freeze snapshot reconstructed from later controller by removing only documented additions; digest matches original protocol. No historical file overwritten.',
        clock=run.clock('Independent audit checkpoint')))
    print('Independent audit PASS',len(input_rows),'packets',len(output_rows),'ring outputs',len(named),'named outputs')


def summary():
    stages={}
    for tag in ['a','b','c']:
        rows=run.read(OUT/f'RESULTS_plant_{tag}.json')['rows'];names=run.read(OUT/f'PLAINTEXT_plant_{tag}.json')['rows']
        stages[tag]=dict(rows=rows,names=names,full_coverage=sum(r['coverage']==1 for r in rows),
            exact_output_equivalence=sum(r['exact_output_equivalence'] for r in rows),
            exact_plaintext=sum(r['exact_plaintext'] for r in names),
            coverage_range=[min(r['coverage'] for r in rows),max(r['coverage'] for r in rows)],
            seconds_range=[min(r['awake_seconds'] for r in rows),max(r['awake_seconds'] for r in rows)])
    controls={g:run.read(OUT/f'RESULTS_{g}_c.json')['rows'] for g in ['null','generic']}
    decision={}
    for lang in ['en','fi']:
        plants=[r for r in stages['c']['rows'] if r['language']==lang]
        decision[lang]={}
        for group,rows in controls.items():
            nulls=[r for r in rows if r['language']==lang]
            p=[r['coverage'] for r in plants];q=[r['coverage'] for r in nulls]
            decision[lang][group]=dict(plant_range=[min(p),max(p)],null_range=[min(q),max(q)],
                mean_gap_percentage_points=100*(sum(p)/len(p)-sum(q)/len(q)),separation_percentage_points=100*(min(p)-max(q)))
    c_names=stages['c']['names']
    ready=all(sum(r['exact_plaintext'] for r in c_names if f'_{lang}_' in r['id'])>=3 for lang in ['en','fi'])
    run.put(OUT/'SUMMARY.json',dict(stages=stages,controls=controls,coverage_gaps=decision,gate_draft_ready=ready,
        owner_gate_credit=0,actual_input_access=False,clock=run.clock('Research summary checkpoint')))
    print(json.dumps(dict(stages={k:{x:v[x] for x in ['coverage_range','seconds_range','full_coverage','exact_output_equivalence','exact_plaintext']} for k,v in stages.items()},gaps=decision,gate_ready=ready)))


def manifest():
    run.clock('Before owned generated-artifact manifest')
    rows=[run.pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    run.put(OUT/'GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(p['bytes'] for p in rows),
        regeneration='See REPRODUCE.md; only this task-owned generated directory is enumerated.',clock=run.clock('Manifest checkpoint')))
    print('Generated manifest',len(rows),'files')


def report():
    s=run.read(OUT/'SUMMARY.json');audit=run.read(OUT/'AUDIT.json');cp=run.clock('Before final research report')
    assert not s['gate_draft_ready'],'Successful prerequisite requires preparing the owner-requested frozen gate draft.'
    stage_table=[];case_table=[];greedy=[]
    for tag,label in [('a','phi and read bank supplied'),('b','phi supplied'),('c','nothing supplied')]:
        st=s['stages'][tag];lo,hi=st['coverage_range'];t0,t1=st['seconds_range']
        stage_table.append(f'| 1({tag}) {label} | {100*lo:.2f}–{100*hi:.2f}% | {st["full_coverage"]}/8 | {st["exact_output_equivalence"]}/8 | {t0:.3f}–{t1:.3f} | {st["exact_plaintext"]}/8 |')
        named={v['id']:v for v in st['names']}
        g=[];a=[]
        for row in st['rows']:
            n=named[row['id']];v=run.read(GEN/'outputs'/f'{row["id"]}.{tag}.json');ms=v['milestones']
            g.append(next(m['covered'] for m in ms if m['stage']=='greedy_first_use')/1027)
            a.append(next((m['covered'] for m in reversed(ms) if m['stage'].startswith('coordinate_ascent')),g[-1]*1027)/1027)
            correct='not named: incomplete decode' if n['correct'] is None else f'{n["correct"]}/1027'
            naming_time='skipped' if 'awake_seconds' not in n else f'{n["awake_seconds"]:.3f}'
            case_table.append(f'| {row["id"]} | {tag} | {row["covered"]}/1027 | {row["exact_output_equivalence"]} | {row["awake_seconds"]:.3f} | {naming_time} | {correct} | {n["exact_plaintext"]} |')
        greedy.append(f'| {tag} | {100*min(g):.2f}–{100*max(g):.2f}% | {100*min(a):.2f}–{100*max(a):.2f}% |')
    null_table=[]
    for lang,d in s['coverage_gaps'].items():
        for group,v in d.items():
            lo,hi=v['plant_range'];n0,n1=v['null_range']
            null_table.append(f'| {lang} | {group} | {100*lo:.2f}–{100*hi:.2f}% | {100*n0:.2f}–{100*n1:.2f}% | {v["mean_gap_percentage_points"]:.2f} | {v["separation_percentage_points"]:.2f} |')
    init=run.read(OUT/'INITIALIZATION_plant_c.json')['rows']
    horizons=[next((step['horizon'] for step in r['steps'] if step['status'] in ['OPTIMAL','FEASIBLE']),None) for r in init]
    init_times=[r['awake_seconds'] for r in init]
    text=f'''# Ring coverage solver — October 27, 2026

**The ring framing is exactly equivalent to the declared single-cycle near-class model. Coverage maximization is not an exact-plaintext solver.** The nothing-supplied rung recovers {s['stages']['c']['exact_output_equivalence']}/8 exact unnamed output sequences and {s['stages']['c']['exact_plaintext']}/8 exact selected plaintexts. The requested threshold is not met; no owner recovery-gate protocol is drafted or run. No Eye input is read, hashed or fitted, no family is excluded, and no new cipher SIGNAL or Tier2 promotion occurs.

## Scope, time and preservation

Owner/orchestrator Tier1 direction, conservative start **2026-10-27 17:04:00 UTC**, hard cap **14,400 measured awake seconds**, including closeout. This report checkpoint is **{cp['utc']}**, **{cp['active_seconds']:.3f} awake seconds**, wall-minus-awake **{cp['wall_minus_awake_seconds']:.6f} seconds**. The initial conservative interval is charged entirely as awake; later samples use Windows QueryUnbiasedInterruptTime. No power/event logs or cause audit. Native workers request ES_CONTINUOUS|ES_SYSTEM_REQUIRED and reset on exit. Four coverage workers per batch; per-case budgets are awake elapsed under shared load, not CPU time. Some setup/naming development overlaps the supplied-bank batch, disclosed as shared load. Early 100% coverage stops are retained; capped failures are UNKNOWN for exclusion.

All writes, caches, temporary files, builds and new synthetic truth stay in this run's repository-local ignored generated directory. No installation/download, private fixture/historical answer, game/saves/login, contact/external research post, unrelated-process intervention or persistent setting change. One agent, no subagents. Requested commit/push is authorized closeout. Historical input pins and the owner exact-plaintext gate remain unchanged. [Scope](../results/ring_coverage_solver_20261027/SCOPE.json), [clock](../results/ring_coverage_solver_20261027/CLOCK.jsonl), [reproduction](../results/ring_coverage_solver_20261027/REPRODUCE.md).

## Exact ring equivalence and coverage definition

The ordinary deck update is `D_next(q)=D_old(S(T_b(q)))`. Therefore an old-slot card at p moves to `T_b(S^-1(p))`. For a single 83-cycle Q=S^-1, choose `phi(Q(p))=phi(p)+1 mod83`, fixing residual rotation with phi(0)=0. A label c starts at phi(c), the reader for b is phi(read_b), and the swap endpoints are phi(u_b),phi(v_b). Thus **emit first, advance all cards +1, then apply the read site's fixed swap**. Swapping before advancing is a different machine.

Exactly A=27/30 occupied sites form an independent set on the ring. There is also a letter-specific legality condition: `T_r(r+1)` must be outside the read bank. Nonadjacency alone does not impose this condition on active swaps. Every fitted candidate enforces both.

Given a complete valid trajectory, the current site identifies its action without letter names. Partial candidates also encounter labels outside the read bank; coverage alone leaves their next action undefined. The declared deterministic convention counts a miss and applies identity while still advancing every card. A 100% candidate uses no such fallback and independently re-encrypts. Incomplete coverage is a heuristic score, not a physical plaintext. Unconditioned random-site hit probabilities are 27/83=32.53% and 30/83=36.14%; optimization and the matched opening/no-double conditions change the relevant null distribution.

The independent explicit moving-ring encoder/decoder matches ordinary physical encryption on **32 full-size fresh cases /32,864 characters**; all correct keys have100% coverage and exact tokens. A swap-before-advance negative control differs. Two native supplied-full-key development controls pass in about0.001s each. [Equivalence](../results/ring_coverage_solver_20261027/EQUIVALENCE.json), [native controls](../results/ring_coverage_solver_20261027/RESULTS_dev_check.json).

## Frozen research search and component rungs

The method is frozen before the eight main draws: four English/four Finnish, nine body lengths totaling1,027 characters and all36 exact opening relationships, half-active legal one-swap keys. It uses the historical all-template char/.12 edited source from two public development books. These source priors and the same-book frozen4gram table limit generalization. Explicit ciphertext/component files are separated from generated truth, but share an OS user; this is not security isolation or an owner recovery gate. Each rung's eight outputs are sealed before truth evaluation. [Protocol](../results/ring_coverage_solver_20261027/PROTOCOL.json).

Greedy identity/all legal swap-pair enumeration follows first-use order, then exact coordinate ascent and16-replica tempering. The primary score is raw hits; sum of valid reset-prefix lengths and then fewer active swaps only break equal-hit ties. Every proposal simulates all repeated actions exactly. Budgets are600awake seconds per case for each rung, with early termination at100%. In1(a) phi and bank stay fixed;1(b) fixes phi and allows legal bank moves;1(c) also permits phi transpositions. No language score enters coverage search.

For1(b), an exact size-A independent set maximizes early-weighted no-swap counts under supplied phi. For1(c), the pure-progressive exact one-hot phi/bank model is attempted on reset horizons24/16/12/8/4/2,10s each,60s total, selecting the first feasible fit; swaps start identity. Main selected horizons are **{horizons}**, initialization **{min(init_times):.3f}–{max(init_times):.3f}s**. This clean initializer is not evidence that the full disturbed trajectories are correct. Search time below excludes initialization, which is separately recorded and charged to the global cap. [Initialization](../results/ring_coverage_solver_20261027/INITIALIZATION_plant_c.json).

| Rung | Final coverage | 100% coverage | Exact unnamed output equivalence | Search seconds/case | Exact selected plaintext |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(stage_table)}

Exact unnamed output equivalence means one bijection of recovered read sites to planted letters explains every observed position, with full independent re-encryption. It is a finite nine-body equivalence check, not equality of every original parameter or universal action equivalence on unseen texts. Missing sites fail; a valid but different read-site sequence also fails. Gate success requires the actual selected names, not this evaluator's correspondence.

| Rung | After greedy coverage | After coordinate ascent coverage |
| --- | ---: | ---: |
{chr(10).join(greedy)}

## Naming and coverage ambiguity

Stage2 applies the frozen ordinary bijective substitution search only to physically complete token sequences,60awake seconds/case, with no crib or source-window match. Missing sites are never filled with language guesses. Incomplete fixed keys fail exact text without a naming run. Supplied-component naming is diagnostic and earns no owner-gate credit. [Naming protocol](../results/ring_coverage_solver_20261027/NAMING_PROTOCOL.json).

Development already exposes the limit: both supplied-phi/bank cases reach100% coverage in10.769/28.158s, but their token sequences differ from the planted ones at3/2 positions and admit no exact site-to-letter correspondence. They are alternative fully legal decodes. Their selected names reach993/1018 of1,027 characters,0/2 exact. Thus maximizing coverage need not identify the planted plaintext even with strong supplied components; this is distinct from a search cap or original-key gauge ambiguity. No conclusion of information-theoretic impossibility follows for language-aided recovery.

Main naming accuracy is **8,036/8,216 = 97.81%** with phi and the bank supplied, and **8,023/8,216 = 97.65%** with phi supplied. Both languages recover **0/4 exact texts** in each rung. Even the one exact-token case, plant_en_0 in rung a, selects wrong names: their frozen language score exceeds the planted naming by **15.692 nats**. This evaluator-only comparison exposes a language-objective problem as well as the wrong-token alternatives; it does not retune or regrade the results.

| Case | Rung | Covered | Exact unnamed equivalence | Search seconds | Naming seconds | Correct selected plaintext | Exact plaintext |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- |
{chr(10).join(case_table)}

## Matched controls

Eight random no-double tries and eight generic-shuffle near-class plants retain the same nine lengths and all36 opening relationships, four cases per alphabet. Both receive the identical nothing-supplied initializer and600s coverage search; both cohorts are sealed before comparison. Random tries do not preserve unigram/bigram counts. Generic plants retain the half-active legal swap law but allow a multi-cycle S. This compares finite search outcomes under these priors; it is not a universal null bound or family exclusion.

| Alphabet | Control | Single-cycle plant range | Control range | Plant minus control mean, percentage points | Min plant minus max control, points |
| --- | --- | ---: | ---: | ---: | ---: |
{chr(10).join(null_table)}

A positive or overlapping coverage gap is a calibration result on8+8 controls, not a recovered cipher or an established decision threshold. No posthoc threshold is promoted to a frozen owner gate. Per-case control times and scores remain in [summary](../results/ring_coverage_solver_20261027/SUMMARY.json).

All 16 control searches take **600.000–600.006 awake seconds per case**, excluding the separately recorded clean initialization. None reaches full coverage, so none supplies a valid readable plaintext. The generic-control ranges overlap the plant ranges in both languages; the random English range touches the lowest plant score. No single coverage cutoff is established.

## Gate decision, audit and closeout

**Not gate-ready.** Stage1(c) plus2 does not recover at least3/4 exact plants separately in each language. No frozen recovery-gate protocol is drafted, no gate is run, no actual-input command is created, and no Eye fit is authorized by this run. The owner rule remains exact planted plaintext in at least3/4 fresh cases under frozen settings plus matched nonreadable nulls; equivalent keys count. Supplied components,100% coverage of different plaintexts, approximate text and incomplete decodes earn zero gate credit.

Independent audit: **{audit['regenerated_packets']} seed-replayed packets /{audit['characters']:,} characters**, **{audit['outputs_checked']} ring outputs**, **{audit['named_checked']} named outputs**, all historical pins unchanged. Every recovered key is legal, every coverage/token count matches an independent explicit moving-ring simulation, supplied components remain fixed, and named complete outputs independently re-encrypt with matching4gram scores. [Audit](../results/ring_coverage_solver_20261027/AUDIT.json), [generated-artifact manifest](../results/ring_coverage_solver_20261027/GENERATED_MANIFEST.json).

Implementation corrections occurred before affected work: missing CRIBS in AST extraction stopped generation before any draw; a naming-adapter macro collision was corrected before any naming output. A premature evaluation attempt failed on the absent all-eight seal before reading any truth. Null generation later stopped on uninitialized rk after writing only the first input packet, before any control fit/evaluation. A separate corrected wrapper replays the identical declared seeds and verifies/reuses that packet without overwriting it; generic draws are validated multi-cycle without resampling. [Control correction](../results/ring_coverage_solver_20261027/CONTROL_GENERATION_CORRECTION.json). The journal gains a Windows file lock before overlapping controllers append further rows; every line parses. The frozen controller snapshot is reconstructed byte-identically and checked against its original hash; original generator/search functions remain unchanged, with logging, orchestration, naming and the isolated control wrapper added afterward. No coverage-source/binary or main search method changes or regrading occur. The research-map build/tests and staged artifact check are recorded in CHECKS.json. No Tier2 map node is added; the retired suppression-counter task stays retired.

**NEXT:** Recover unknown ring coordinates with the read bank supplied using disturbance-aware constraints on fresh synthetic plants. Requires new owner/orchestrator direction; not started here.
'''
    path=ROOT/'notes/RING_COVERAGE_SOLVER_20261027.md'
    with path.open('x',encoding='utf8',newline='\n') as f:f.write(text)
    print('Report written')


def ledger():
    s=run.read(OUT/'SUMMARY.json');a=s['stages']['a'];b=s['stages']['b'];c=s['stages']['c'];cp=run.clock('Before ledger and completion update')
    control_ranges={g:[100*min(v['coverage'] for v in rows),100*max(v['coverage'] for v in rows)] for g,rows in s['controls'].items()}
    next_task='Recover unknown ring coordinates with the read bank supplied using disturbance-aware constraints on fresh synthetic plants.'
    daily=f'''On October 27, we verified that the changing-card model is exactly a ring that advances before applying each read site's swap.
With the starting coordinates supplied, all eight plants reached full coverage, but most valid token sequences differed slightly from the planted text.
With nothing supplied, the solver reached {100*c['coverage_range'][0]:.1f} to {100*c['coverage_range'][1]:.1f} percent coverage and recovered {c['exact_plaintext']} of eight complete plaintexts.
Matched random and generic-shuffle controls measured the finite coverage gap; no Eye input was read or fitted and no recovery gate was prepared.
The next proposed task recovers unknown ring coordinates with the read bank supplied using disturbance-aware constraints on fresh simulations.
'''
    block=f'''
## Ring coverage solver — October 27

Owner/orchestrator Tier1; conservative start17:04:00UTC, four-hour measured awake cap including closeout. [Report](RING_COVERAGE_SOLVER_20261027.md), [summary](../results/ring_coverage_solver_20261027/SUMMARY.json), [reproduction](../results/ring_coverage_solver_20261027/REPRODUCE.md). Fresh synthetic data only, one agent/no subagents. Historical sources/receipts and owner exact-plaintext gate unchanged. No Eye read/hash/fit, new cipher SIGNAL, Tier2 promotion or gate credit.

| Tier1 hypothesis | Expected observation / test | Verdict / numerical line |
| --- | --- | --- |
| The near-class single-cycle machine has an exact ring representation. | Conjugate S^-1 to+1; independently compare physical and moving-ring encryption, output before advance then swap; full native controls. | **CALIBRATION PASS:**32fresh full-size cases/32,864characters,100%coverage/exact tokens; swap-before-advance negative controls differ. Active swaps also require T_r(r+1) outside the independent bank. |
| Read-site coverage recovers swaps without naming letters. | Fresh4EN4FI, phi/bank supplied; greedy all-pair enumeration, coordinate ascent,16-replica exact-simulation tempering,600s cap. | **CALIBRATION / AMBIGUITY:**{a['full_coverage']}/8full coverage in{a['seconds_range'][0]:.3f}–{a['seconds_range'][1]:.3f}s;{a['exact_output_equivalence']}/8exact unnamed output equivalence. Other full-coverage legal decodes can differ at rare tokens. |
| Phi alone suffices to recover the bank and actions. | Exact weighted independent-bank initialization; same600s coverage search with bank moves. | **CALIBRATION / AMBIGUITY:**{b['full_coverage']}/8full coverage in{b['seconds_range'][0]:.3f}–{b['seconds_range'][1]:.3f}s;{b['exact_output_equivalence']}/8exact unnamed equivalence. No language in coverage objective. |
| Early pure constraints bootstrap a fully unknown disturbed key. | First feasible clean CP horizon24/16/12/8/4/2; then jointly refine phi/bank/swaps,600s/case. | **NOTHING for exact recovery / UNKNOWN for exclusion:**{100*c['coverage_range'][0]:.2f}–{100*c['coverage_range'][1]:.2f}%coverage,{c['full_coverage']}/8full,{c['exact_output_equivalence']}/8exact unnamed,{c['exact_plaintext']}/8exact selected plaintexts. |
| Coverage separates single-cycle plants from matched controls. |8random no-double+8generic multi-cycle plants; identical unknown initializer and600s search, both cohorts sealed before comparison. | **CALIBRATION ONLY:**random{control_ranges['null'][0]:.2f}–{control_ranges['null'][1]:.2f}%,generic{control_ranges['generic'][0]:.2f}–{control_ranges['generic'][1]:.2f}%coverage. Report per-language mean gaps/range overlaps; no population bound or chosen threshold. |
| Naming and matched controls establish a gate-ready method. | Ordinary60s4gram substitution on physically complete tokens only;8random no-double+8generic controls, same unknown c initializer/search. | **NOT GATE-READY:**a/b/c exact selected plaintext{a['exact_plaintext']}/{b['exact_plaintext']}/{c['exact_plaintext']}of8. No missing-site language projection; no recovery-gate protocol drafted/run. Coverage distributions remain finite calibration, no threshold promoted. |

Numerical line: **8main plants,16matched controls,32independent physical equivalence cases;0Eye fits/0owner-gate credit/0new cipher SIGNAL.** Research/closeout checkpoint{cp['active_seconds']:.3f}awake seconds under same4hcap. All writes/temp/cache repository-local; no installation/download, private fixture/historical answer, game/saves/login/contact/external research post, other-process intervention/settings/power or event logs. **NEXT:** {next_task} New owner/orchestrator direction required; not started here. Suppression counter stays retired.

## Previous daily summary: progressive decomposition

'''
    path=ROOT/'notes/IDEAS.md';old=path.read_text(encoding='utf8');assert '## Ring coverage solver — October 27' not in old
    path.write_text(daily+block+old,encoding='utf8',newline='\n')
    path=ROOT/'README.md';old=path.read_text(encoding='utf8');prefix='# Noita Eye Messages\n\n';assert old.startswith(prefix)
    brief=f'''**Unsolved; ring coverage does not yet recover the unknown plaintext.** The [ring-coverage report](notes/RING_COVERAGE_SOLVER_20261027.md) verifies the advance-then-swap framing on 32 full-size synthetic cases. Supplying coordinates and readers yields 8/8 full-coverage fits; supplying coordinates alone also yields 8/8. Most fits have different rare tokens despite 100% coverage. With nothing supplied, coverage reaches {100*c['coverage_range'][0]:.2f}–{100*c['coverage_range'][1]:.2f}%, with {c['exact_plaintext']}/8 exact texts. Generic-shuffle controls overlap the plant scores. No Eye input is read, hashed or fitted, no recovery gate is drafted or run, and no family is excluded. Next proposed task: {next_task[0].lower()+next_task[1:]}

## Earlier October27 progressive decomposition

'''
    path.write_text(prefix+brief+old[len(prefix):],encoding='utf8',newline='\n')
    path=ROOT/'AGENTS.md';old=path.read_text(encoding='utf8');marker='# Completed: progressive decomposition, October 27, 2026.';i=old.index(marker)
    completion=f'''# Completed: ring coverage solver, October 27, 2026.

Owner/orchestrator Tier1; conservative start17:04:00UTC, four-hour measured awake cap.
Exact ring equivalence:32fresh full-size cases/32,864characters; emit,advance+1,
then site-attached swap. Independent bank plus T_r(r+1) outside bank required.
Fresh4EN4FI supplied phi/bank:{a['full_coverage']}/8full coverage,{a['exact_output_equivalence']}/8exact unnamed
output equivalence in{a['seconds_range'][0]:.3f}–{a['seconds_range'][1]:.3f}s. Phi-only:{b['full_coverage']}/8full,
{b['exact_output_equivalence']}/8exact unnamed in{b['seconds_range'][0]:.3f}–{b['seconds_range'][1]:.3f}s. Full coverage admits different
valid token sequences. Nothing supplied:{100*c['coverage_range'][0]:.2f}–{100*c['coverage_range'][1]:.2f}%coverage,
{c['exact_output_equivalence']}/8exact unnamed,{c['exact_plaintext']}/8exact selected plaintext;600s/case plus early clean CP.
Stage a/b/c exact named texts:{a['exact_plaintext']}/{b['exact_plaintext']}/{c['exact_plaintext']}of8; incomplete physical decodes are not projected.
Eight no-double/eight generic-shuffle controls use identical c settings; finite
coverage gaps only, no selected threshold or owner gate. No gate protocol drafted/run,
Eye read/hash/fit, cipher SIGNAL or Tier2 promotion; capped search remains UNKNOWN.
All writes/temp/cache repository-local; historical pins and owner exact-plaintext
gate unchanged. No private fixture/historical answer/game/saves/login/download/
install/contact/external research post/other-process intervention/settings/power
or event logs. Report:notes/RING_COVERAGE_SOLVER_20261027.md; compact receipts under
results/ring_coverage_solver_20261027/. Finish map/tests/artifact budget/commit/push.
Single proposed NEXT: {next_task}
Requires new direction; do not start here. Suppression counter stays retired.

'''
    path.write_text(old[:i]+completion+old[i:],encoding='utf8',newline='\n')
    print('Daily summary, Tier1 rows, current brief and completion record updated')


def checks():
    run.clock('Before research map and closeout checks');rows=[]
    for name in ['scripts/ring_coverage_solver_20261027.py','scripts/ring_coverage_closeout_20261027.py']:
        ast.parse((ROOT/name).read_text(encoding='utf8'))
    for cmd in [[sys.executable,'-B','scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],
                ['git','diff','--check'],['git','diff','--cached','--check'],
                [sys.executable,'-B','scripts/check_artifact_budget.py']]:
        result=subprocess.run(cmd,cwd=ROOT,text=True,encoding='utf8',capture_output=True)
        row=dict(command=cmd,exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr);rows.append(row)
        print('PASS' if result.returncode==0 else 'FAIL',' '.join(cmd),flush=True)
        assert result.returncode==0,row
    run.put(OUT/'CHECKS.json',dict(status='PASS',python_syntax=True,commands=rows,
        clock=run.clock('Research map/tests/artifact budget checkpoint')))


if __name__=='__main__':globals()[sys.argv[1]]()
