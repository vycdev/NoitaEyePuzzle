"""Write the stopped-gate report and compact receipts without any Eye access."""
import hashlib
import json
from pathlib import Path
import subprocess
import weighted_alignment_20261029 as W

NEXT='Calibrate a separate alignment-level repeat probability against no-copy controls, then test short-copy localization on fresh synthetic plants.'


def pct(x):
    return 'unavailable' if x is None else f'{100*x:.2f}%'


def table(head,rows):
    return '\n'.join(['| '+' | '.join(head)+' |','| '+' | '.join(['---']*len(head))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])


def main():
    now=W.checkpoint('closeout_before')
    pilot=W.read(W.OUT/'PILOT.json');assert not pilot['pass'],'This closeout is exclusively for a failed gate.'
    stage1=W.read(W.OUT/'STAGE1.json');sel=W.read(W.OUT/'TRAINING_SELECTION.json');audit=W.read(W.OUT/'AUDIT.json');pack=W.read(W.OUT/'PACKING.json')
    ph=(W.OUT/'PROTOCOL.sha256').read_text().split()[0];th=(W.OUT/'TRAINING_SELECTION.sha256').read_text().split()[0]
    notrun=dict(reason='Stage2 power gate failed; owner explicitly requires stopping before main/held-out/Eye stages',
                stage3='NOT_RUN',stage4='NOT_RUN',eye_message_reads=0,eye_map_reads=0,eye_fits=0,
                soft_skeleton_edges_at_tau=None,new_alignments=None,new_alignment_p_value=None,
                E1_lag28=None,E1_W1_E2=None,E1_partner_copy=None,block_null_scoring='NOT_RUN',
                smallest_attainable_p=None,qualification='Unavailable measurements are not zero findings; historical E1 significance is not reused for the new score.')
    W.put('NOT_RUN.json',notrun)
    p3,p4=pilot['per_mechanism']['3'],pilot['per_mechanism']['4'];e3,e4=pilot['equal_recall']['3'],pilot['equal_recall']['4']
    metrics=table(['Mechanism','Correct / selected at tau','Precision','True-reference recovered','Recall','Detector precision / recall','Weighted precision at detector recall'],[
        ['cycle3',f"{p3['correct']}/{p3['predictions']}",pct(p3['precision']),f"{p3['recovered']}/{p3['reference_true']}",pct(p3['recall']),pct(p3['detector_precision'])+' / '+pct(p3['detector_recall']),pct(e3['precision'])],
        ['full-XGAK',f"{p4['correct']}/{p4['predictions']}",pct(p4['precision']),f"{p4['recovered']}/{p4['reference_true']}",pct(p4['recall']),pct(p4['detector_precision'])+' / '+pct(p4['detector_recall']),pct(e4['precision'])]])
    curve=table(['Predicted range','Edges','Mean prediction','Observed precision','95% trial-cluster interval'],[
        [f"{r['decile']/10:.1f}–{(r['decile']+1)/10:.1f}",r['n'],pct(r['predicted']),pct(r['observed']),
         '–'.join(pct(v) for v in r['cluster_CI95'])] for r in pilot['reliability_curve']])
    short=table(['Planted length','Detected / planted','Recall'],[
        [k,f"{v['detected']}/{v['n']}",pct(v['recall'])] for k,v in pilot['short_bins'].items()])
    class_rows=[]
    for mi in (3,4):
        by={}
        for row in pilot['rows']:
            if row['variant']=='control' or row['mi']!=mi:continue
            for size,q in row['classes'].items():
                v=by.setdefault(size,dict(classes=0,entirely_correct=0,transitive_pairs=0,correct_pairs=0))
                for k in v:v[k]+=q[k]
        for size,q in sorted(by.items(),key=lambda z:int(z[0])):
            class_rows.append(['cycle3' if mi==3 else 'full-XGAK',size,f"{q['entirely_correct']}/{q['classes']}",
                               pct(q['entirely_correct']/q['classes']),f"{q['correct_pairs']}/{q['transitive_pairs']}",pct(q['correct_pairs']/q['transitive_pairs'])])
    classes=table(['Mechanism','Class size','Entirely correct / classes','Class purity','Correct / transitive pairs','Transitive precision'],class_rows)
    last=stage1['attempts'][-1];high=pilot['reliability_curve'][-1]
    note=f'''# Weighted alignment — October 29, 2026

**No readable Eye text appeared. The weighted scorer passes passage retention but fails the fresh synthetic power gate, so the held-out main study and Eye read are not run.** The 16–23-character repeat recall is {pct(pilot['short_16_23']['recall'])}, below the required 80%. The matched-control discovery fraction is {pct(pilot['control_FDR'])}. At the single frozen edge threshold **tau = {sel['tau']}**, cycle3 precision/recall are **{pct(p3['precision'])}/{pct(p3['recall'])}** and full-XGAK **{pct(p4['precision'])}/{pct(p4['recall'])}**. Equal-detector-recall precisions are {pct(e3['precision'])}/{pct(e4['precision'])}, compared with the exposed historical 90.3% direct-edge baseline and the fresh baselines below. No recovery gate, cipher exclusion, readable candidate, new cipher SIGNAL or Tier 2 promotion follows.

Owner/orchestrator Tier 1. UTC start **2026-10-29T03:37:43Z**, hard limit 10,800 measured awake seconds including delivery. This checkpoint charges {now['awake_seconds']:.2f} seconds. The never-sleep Mac uses monotonic elapsed plus conservatively charged initial UTC time; all waits and checks count. [Clock baseline](../results/weighted_alignment_20261029/CLOCK_BASE.json), [stage checkpoints](../results/weighted_alignment_20261029/CLOCK.jsonl).

## Freeze and input boundary

[PROTOCOL.json](../results/weighted_alignment_20261029/PROTOCOL.json) froze at **{W.read(W.OUT/'PROTOCOL.json')['frozen_utc']}**, SHA-256 **`{ph}`**, before any new synthetic result and before any Eye message/map data packet was opened. Named method notes and their already-published window/count summaries were read during setup; the task itself exposes E1 lag 28 and the earlier precision results. This is not a pristine target holdout. No Eye message or map JSON was opened at any stage of this run. The old ciphertext, private fixture and historical answers were not read or hashed.

The source is unchanged step-68 eye-matched R1 p=.6: one public-source motif, capped at 30 characters, copied at lags 30/35 in bodies 1/2, with remaining R1 memberships retained. The short variant adds two to four independent phrase pairs of lengths 12–23, across or within bodies, reserving all openings and existing copies. Whole-plan geometry selection precedes encryption; it never conditions on detector output. **Both variants fit 200/200 plans**, each on the first extra-plan attempt, so no shrink rule is used. [Packing](../results/weighted_alignment_20261029/PACKING.json).

Fresh IDs are 12,100,000–12,100,015 for training, 12,200,000–12,200,015 and 12,201,000–12,201,015 for planted power trials, and 12,202,000–12,202,015 and 12,203,000–12,203,015 for controls. They are disjoint from steps 66–68. Sixteen training plants contain eight cases per mechanism; power uses **16 fresh plants and 16 fresh controls per mechanism**, 64 packets total. Controls have the same source tree and cipher law with no inserted motif or short repeats; natural accidental repeats remain. Every generated packet passes supplied-key decode, lengths, exact opening relationships, copy integrity and no-adjacent-double checks. Training/power cover 16,432/65,728 artificial characters. This is known-source validation rather than a blind plaintext-recovery campaign.

The production generator's read guard rejects Eye/private paths and records the actual named source/code reads. It was added after packing; the historical synthetic adapter's existing audit independently documents its input boundary. [Training reads](../results/weighted_alignment_20261029/IO_training.json), [power reads](../results/weighted_alignment_20261029/IO_pilot.json), [historical adapter audit](../results/repeat_map_redteam_20261029/SYNTHETIC_IO_AUDIT.json). No broad results/raw/truth/scratch search occurred. The stated Python executable was absent from the shell PATH; the installed venv Python was used by absolute path, with no package installation or download.

## Scorer and training

For every pair/offset, including self-lags at least eight, compare aligned ciphertext position-pairs separated by 2–31 columns. Four outcomes distinguish neither side repeating, both repeating, left-only and right-only. Training estimates their probabilities under explicitly planted repeats versus unrelated windows separately for cycle3 and full-XGAK, with Jeffreys half-count smoothing. The latter permits contradictions rather than asserting perfect bijectivity. The two mechanism log-likelihood ratios are averaged for the mechanism-unknown scorer. Distance one is omitted because both laws already forbid adjacent doubles. All scoring is invariant under a common ciphertext-label permutation.

The compiled scanner maximizes the sum of internal position-pair log-likelihood ratios over **every ungapped interval of length 12–64**, at every eligible diagonal. It retains positive intervals optimal for both their start and end; inverses are represented once. Each physical edge uses its highest-scoring covering interval. The implementation scores one canonical orientation of each pair and positive self-lags, rather than separately rescoring inverses. Learned left-only/right-only probabilities are not forced equal, so inverse scoring would not be numerically identical. This is a scope limitation relative to the task’s literal all-ordered-pair menu; the measurements describe the frozen canonical scorer, not an exhaustive two-direction scan. A ridge logistic model converts window score, score density, incident column score, length, literal equality rate and consistency/contradiction density into an edge probability. Coefficients, standardization and thresholds use training only. These are empirical candidate-domain probabilities conditional on the source prior, not universally calibrated beliefs about Eye plaintext.

The first attempt re-finds **{last['refound']}/{last['detector_passages']} = {pct(last['recall'])}** historical-detector passages on the 16 training plants. A re-find is a same-offset candidate covering at least 95% of the detector span and no more than twice its length; this test is before posterior filtering, not a claim of 95% recall above the discovery line. The frozen one-repair rule is unused. [Stage 1](../results/weighted_alignment_20261029/STAGE1.json), [likelihoods](../results/weighted_alignment_20261029/LIKELIHOOD.json), [calibration](../results/weighted_alignment_20261029/CALIBRATION.json).

The training-only rule selects **tau = {sel['tau']}** and an alignment mean-posterior discovery line of **{sel['FDR_line']}**. No grid threshold attains the preferred 92% precision at 50% recall in both mechanisms; the predeclared fallback selects the best minimum precision among thresholds retaining 50% recall in both. Alignment scores are means of their constituent edge probabilities; these means are not themselves calibrated alignment probabilities. The line reaches 169/185 = 91.35% intended-alignment precision in training. [Selection](../results/weighted_alignment_20261029/TRAINING_SELECTION.json), sealed SHA-256 **`{th}`**, before any power plant generation. Neither model nor threshold is changed on power outcomes.

## Stage 2: power gate

{metrics}

Edge precision counts all unique predicted physical pairs. Recall is over true character equalities in the union of the frozen detector's direct edges and the explicitly planted copy pairs, beyond the opening cuts. This denominator is stated because recall over every accidental equal letter in unrelated text would answer a different question. False detector edges are not counted as recall targets. Equal-recall precision is a ranked diagnostic evaluated on the fresh cohort at the detector's recovered-true-edge count; it does not retune tau. The same-cohort detector and historical 90.3% are both shown to avoid attributing source/cohort differences to the scorer.

Short-copy detection requires the right pair/offset, at least 80% of the target span covered, and at least 80% of the selected candidate inside that identical span. Candidates at the same pair/offset with intersection-over-union at least .5 are de-duplicated. The discovery line is fixed before these data.

{short}

For the primary 16–23 bin the result is **{pilot['short_16_23']['detected']}/{pilot['short_16_23']['n']} = {pct(pilot['short_16_23']['recall'])}**. The control-based false-discovery fraction is **{pct(pilot['control_FDR'])}**, computed as selected controls divided by selected plants plus controls after per-packet normalization. Every control selection is conservatively counted false, even if the public source has an accidental genuine copy. This is distinct from within-planted-sample alignment FDR, **{pct(pilot['within_plant_FDR'])}** ({pilot['plant_true_alignments']}/{pilot['plant_alignments']} selected plant alignments satisfy the intended-copy criterion). Mean selections per plant/control packet are {pilot['mean_plant_alignments']:.4f}/{pilot['mean_control_alignments']:.4f}. This control metric does not make all selected plant alignments true.

Gate A (short recall and control FDR): **{'PASS' if pilot['gates']['a'] else 'FAIL'}**. Gate B (90% precision and 50% recall separately at one tau): **{'PASS' if pilot['gates']['b'] else 'FAIL'}**. Gate C (improve on 90.3% and the fresh detector at equal recall in each mechanism): **{'PASS' if pilot['gates']['c'] else 'FAIL'}**. Overall **STOP**. [All 64 power rows and metrics](../results/weighted_alignment_20261029/PILOT.json).

The attempted relaxation does not establish that 24 characters is a fundamental information floor. It establishes that this frozen pattern-likelihood scorer does not meet the required short-copy operating point. Sparse repeated symbols, uncertainty at passage boundaries, the 80% localization requirement and the very high training-selected discovery line all remain possible limitations. No short planted copy passed the discovery line. A different scorer or auxiliary information would need a newly frozen synthetic evaluation. Averaging calibrated per-character probabilities does not calibrate the probability that an entire passage is a repeat; the failed control FDR shows why this distinction matters.

## Reliability and components: power diagnostics only

The following curve uses all candidate edges from the **64 fresh power packets**, including controls. It is reported to explain failure, not substituted for the unrun 64-per-mechanism Stage-3 validation. Intervals use 2,000 whole-trial bootstrap resamples, never independent-edge binomial errors. The 0.9–1.0 bin predicts {pct(high['predicted'])} and observes {pct(high['observed'])}; its 95% cluster interval is {'–'.join(pct(v) for v in high['cluster_CI95'])}.

{curve}

Components below use only edges at least tau, on the 32 planted power packets. Class purity means every member has the same known planted character. Transitive precision is separately reported because precise direct edges do not guarantee a correct whole class. These are descriptive power-sample measurements, not a passed main-study class-size result.

{classes}

## Stages 3–4: deliberately not run

The owner's explicit failed-power stop rule applies. There are **no Stage-3 main plants, no Stage-4 Eye message/map read, no soft Eye skeleton, no NEW-alignment count and no new block-null p-value**. Soft-skeleton edges above tau are **unavailable, not zero**. E1 lag-28 score/edges, E1–W1/E2 matches outside the shared opening, and a partner-copy search are all **not evaluated**. The historical E1 finding is not re-used as evidence for this untested score. No null packets are loaded or resampled; there is no attained Monte Carlo resolution for this run. The protocol's fallback 8,192-draw minimum would have floor 1/8,193 if that stage had run, while the earlier 32,768-draw traces alone cannot score a new endpoint. [Explicit unavailable-result receipt](../results/weighted_alignment_20261029/NOT_RUN.json).

## Correctness, preservation and delivery

An independently enumerated finite-window oracle agrees with the native scanner for **{audit['finite_oracles']} cases and {audit['candidate_windows_compared']:,} candidate windows** across both candidate modes. Common-label renaming leaves all windows and edge bytes unchanged. Every selected column's incident likelihood sum is independently checked, and {audit['planted_pairs_verified']} training copy-pair targets plus all training cuts are verified. [Audit](../results/weighted_alignment_20261029/AUDIT.json). These are numerical controls, not additional power cases.

At most a single Node generator or a Python/native scorer pair computes at a time; the brief finite audit overlaps the power controller, still below six total workers/threads with BLAS/OMP one and Node pool one. No busy waits, subagents, unrelated-process intervention, system/power changes, power/event logs, external research post, game/save/login, private fixture or historical-answer access occurs. No helper remains after completion. All delivered artifacts and generated bulk for this task stay repository-local; Python bytecode writes are disabled. AGENTS.md receives no Completed section; its 98%-plus-proven-equivalence recovery gate is unchanged.

Pending idea rows are folded/deleted if present, the Tier-1 ledger and five-sentence daily summary are updated, and the existing research-map node is extended. [Reproduction](../results/weighted_alignment_20261029/REPRODUCE.md), [preservation and input/code pins](../results/weighted_alignment_20261029/PRESERVATION.json), [generated manifest](../results/weighted_alignment_20261029/GENERATED_MANIFEST.json), [delivery checks](../results/weighted_alignment_20261029/CHECKS.json).

NEXT: {NEXT}
'''
    (W.ROOT/'notes/WEIGHTED_ALIGNMENT_20261029.md').write_text(note)
    # Fold exactly the requested pending files; no other pending material is touched.
    pending=sorted((W.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')) if (W.ROOT/'notes/pending').exists() else []
    ledger=W.ROOT/'notes/IDEAS.md';old=ledger.read_text();body=old[old.index('## '):]
    folded=[]
    for f in pending:
        body+='\n\n'+f.read_text();folded.append(str(f.relative_to(W.ROOT)));f.unlink()
    summary=f'''On October 29, 2026, we tested weighted pattern matches on artificial messages containing short repeated passages.
The scorer retained {pct(last['recall'])} of the older detector's training passages, but found only {pct(pilot['short_16_23']['recall'])} of fresh copies between sixteen and twenty-three characters long.
At the fixed confidence cutoff, correct text matches made up {pct(p3['precision'])} and {pct(p4['precision'])} of the two artificial cipher groups.
The complete power test failed, so we did not read the Eye messages or build a new map from them.
No readable Eye text appeared, and the next task is to measure confidence in whole repeated passages on fresh artificial messages before another attempt.

'''
    rows=f'''## Weighted alignment — October 29, 2026

Owner/orchestrator Tier 1; frozen synthetic-only power gate, no Eye read/fit, recovery credit or Tier 2. [Report](WEIGHTED_ALIGNMENT_20261029.md).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier 1 / WA-local | Pattern likelihood retains old passages while allowing imperfect matches. | Two mechanisms, 16 training plants; all offsets and self lags >=8; intervals 12–64. | UNCLEAR for useful attack: {last['refound']}/{last['detector_passages']} = {pct(last['recall'])} retained; packing 200/200 each; 12 finite oracles/{audit['candidate_windows_compared']} windows agree. | Candidate retention before filtering; no decode or new Eye signal. |
| 2026-10-29 / Tier 1 / WA-short | Short copies reach 80% recall at <=10% control FDR. | Frozen discovery line {sel['FDR_line']}; 16 fresh plants +16 controls per mechanism. | NOTHING at required operating point: {pilot['short_16_23']['detected']}/{pilot['short_16_23']['n']} = {pct(pilot['short_16_23']['recall'])} recall; control FDR {pct(pilot['control_FDR'])}; within-plant FDR {pct(pilot['within_plant_FDR'])}. | This scorer fails; 24 is not a proved information floor. |
| 2026-10-29 / Tier 1 / WA-edge | One posterior cutoff improves equality precision in both mechanisms. | Train-only tau {sel['tau']}; fresh edge truth; detector-matched recall curve. | UNCLEAR / overall gate FAIL: cycle3 P/R {pct(p3['precision'])}/{pct(p3['recall'])}; XGAK {pct(p4['precision'])}/{pct(p4['recall'])}; equal-recall P {pct(e3['precision'])}/{pct(e4['precision'])} versus historical90.3%. | Same-cohort baselines and candidate-domain denominator in report; no threshold retuning. |
| 2026-10-29 / Tier 1 / WA-eye | Validated weights support one frozen soft Eye skeleton. | Require all power conditions before 64-per-law validation and Eye access. | UNCLEAR / NOT_RUN:0 main plants,0 Eye reads; skeleton/NEW count/p/E1 scores unavailable. | Failed-power stop obeyed; fresh pilot reliability is diagnostic only. |

NEXT: {NEXT}

'''
    ledger.write_text(summary+rows+body)
    W.put('HOUSEKEEPING.json',dict(folded_deleted=folded,AGENTS_completed_sections_added=0))
    research=W.ROOT/'data/research-map.json';data=W.read(research);node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Weighted repeat alignment: training retained, fresh short-copy power fails'
    node['description']+=' A weighted follow-up calibrates soft positional equalities and tests shorter repeated passages before any Eye application.'
    node['entryCondition']+=' Weighted follow-up: owner authorizes synthetic training/power gates followed conditionally by held-out calibration and one frozen Eye read.'
    node['rule']+=' Weighted follow-up:16 training;16 fresh plants +16 no-planted-repeat controls per mechanism; require short16–23 recall>=80%,control FDR<=10%,single tau precision>=90%/recall>=50% in each law,and improvement at equal detector recall; stop before main/Eye on failure.'
    node['observed']+=f" Weighted follow-up: packing200/200 each;training{last['refound']}/{last['detector_passages']} passages retained;fresh short recall{pct(pilot['short_16_23']['recall'])},controlFDR{pct(pilot['control_FDR'])};tau{sel['tau']} cycle3 P/R{pct(p3['precision'])}/{pct(p3['recall'])},XGAK{pct(p4['precision'])}/{pct(p4['recall'])};equal-recall P{pct(e3['precision'])}/{pct(e4['precision'])}. Overall power FAIL;0held-out main/0Eye reads,skeleton/NEW/p/E1 unavailable."
    node['limits']+=' Weighted likelihoods/logistic calibration are conditional on nine public books and a manufactured source tree. Candidate retention is before the discovery cutoff; a failed short-copy test does not prove an information floor. Pilot reliability/class statistics do not replace unrun Stage3. No Eye fit, readable text, new cipher SIGNAL or recovery credit.'
    node['next']=NEXT
    node['revisitWhen']='A newly frozen boundary-aware synthetic evaluation passes every short-copy, per-mechanism precision/recall and equal-recall gate before any Eye application.'
    node['evidence'] += [dict(path='notes/WEIGHTED_ALIGNMENT_20261029.md',label='Frozen weighted scorer and failed short-copy power gate'),dict(path='results/weighted_alignment_20261029/PILOT.json',label='Every fresh power case, decile reliability and gate outcome')]
    data['updated']='2026-10-29';research.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    reads=set()
    for f in [W.OUT/'IO_training.json',W.OUT/'IO_pilot.json']:
        reads.update(W.read(f)['reads'])
    reads.add(str(W.ROOT/'AGENTS.md'))
    pins=[]
    for name in sorted(reads):
        f=Path(name);rel=str(f.relative_to(W.ROOT))
        if rel.startswith('results/weighted_alignment_20261029/'):
            continue
        raw=f.read_bytes();pins.append(dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    preserved=subprocess.run(['git','diff','--exit-code','--','AGENTS.md']+[p['path'] for p in pins],cwd=W.ROOT,capture_output=True).returncode==0
    assert preserved
    W.put('PRESERVATION.json',dict(pass_=True,AGENTS_unchanged=True,historical_inputs_unchanged_vs_HEAD=True,
                                 eye_message_map_reads=0,private_fixture_reads_hashes_searches=0,pins=pins,
                                 limitation='read guard added after packing; unchanged historical synthetic adapter audit covers its input set'))
    W.put('RESULTS.json',dict(status='POWER_GATE_FAIL_STOP',gate=pilot['gates'],tau=sel['tau'],FDR_line=sel['FDR_line'],
                             short_16_23=pilot['short_16_23'],control_FDR=pilot['control_FDR'],per_mechanism=pilot['per_mechanism'],
                             equal_recall=pilot['equal_recall'],not_run=notrun,readable_Eye_text=False,NEXT=NEXT))
    (W.OUT/'REPRODUCE.md').write_text('''# Reproduce the synthetic-only stopped gate

Use the pinned public source paths listed in PRESERVATION.json. No Eye input is needed or permitted. Python 3.12, numpy 2.5.4, scipy 1.18.1, Node and clang++ are sufficient; no packages were installed. The original frozen protocol/selection receipts must be preserved. Reproduction should use an isolated copy or move only this task's outputs aside; production packet creation uses exclusive writes.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p results/weighted_alignment_20261029/generated/tmp
export TMPDIR="$PWD/results/weighted_alignment_20261029/generated/tmp"
clang++ -O3 -std=c++17 scripts/weighted_alignment_scan_20261029.cpp -o results/weighted_alignment_20261029/generated/scan
python scripts/weighted_alignment_20261029.py clock 0_packing_before
node --v8-pool-size=1 scripts/weighted_alignment_plants_20261029.cjs packing
python scripts/weighted_alignment_20261029.py clock 0_packing_after
node --v8-pool-size=1 scripts/weighted_alignment_plants_20261029.cjs training
python scripts/weighted_alignment_20261029.py training
python scripts/weighted_alignment_audit_20261029.py
node --v8-pool-size=1 scripts/weighted_alignment_plants_20261029.cjs pilot
python scripts/weighted_alignment_20261029.py pilot
```

The original CLOCK_BASE.json measures the original run and is not a reusable fresh-run clock. A reproduction must initialize its own clock before these commands. Stop on the recorded power failure; do not invoke validation or read Eye packets. The closeout script is a repository mutation and should be run only in an isolated reproduction checkout; it updates the ledger and existing research-map node.
''')
    files=[]
    for f in sorted(W.GEN.rglob('*')):
        if f.is_file():
            raw=f.read_bytes();files.append(dict(path=str(f.relative_to(W.ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    W.put('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(f['bytes'] for f in files),regeneration='REPRODUCE.md',historical_bulk_touched=False))
    code=[]
    for f in sorted((W.ROOT/'scripts').glob('weighted_alignment*20261029.*')):
        raw=f.read_bytes();code.append(dict(path=str(f.relative_to(W.ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    W.put('CODE_MANIFEST.json',dict(files=code))
    W.checkpoint('closeout_after')
    print(json.dumps(dict(note='notes/WEIGHTED_ALIGNMENT_20261029.md',status='POWER_GATE_FAIL_STOP',manifest_files=len(files),generated_bytes=sum(f['bytes'] for f in files))))


if __name__=='__main__':main()
