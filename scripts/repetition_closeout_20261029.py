"""Publish the stopped calibration and preserve exact scope and unavailable results."""
import hashlib,json,pathlib,subprocess,sys
from repetition_catalogue_20261029 import ROOT,OUT,GEN,NAMES,read,dump,pin,checkpoint
NEXT='Pre-register a packing-feasible sparse-phrase dose ladder and calibrate it on fresh synthetic plants before another fingerprint power pilot.'
def main():
    c=read('CALIBRATION.json');r=read('COUNTER_REGRESSION.json');g=read('GENERATOR_CONTROLS.json')
    assert c['status']=='STOP' and c['calibrated_cells']<8
    # Only the exact nine source allowlist; never inventory enclosing results/raw/scratch.
    old=read('../fingerprint_catalogue_20261029/PROTOCOL.json');source_root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');sources=[]
    for b in old['source']['books']:
        p=source_root/b['path'];raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==b['sha256']
        sources.append(dict(path=b['path'],sha256=h,bytes=len(raw),language=b['language'],book=b['book']))
    historical=['AGENTS.md','scripts/redteam_counter_20261029.cpp','scripts/redteam_detector_20261029.hpp','scripts/fingerprint_catalogue_20261029.cjs','scripts/family_discrimination_20261027.cjs','scripts/related_text_models_20261025.cjs','results/fingerprint_catalogue_20261029/PROTOCOL.json']
    preserved=[]
    for name in historical:
        raw=subprocess.check_output(['git','show','ca0e69bd:'+name],cwd=ROOT);assert raw==(ROOT/name).read_bytes();preserved.append(pin(ROOT/name))
    dump('SOURCE_AUDIT.json',dict(baseline='ca0e69bd',public_source_pins=sources,preserved=preserved,owned_code=[pin(p) for p in sorted((ROOT/'scripts').glob('repetition_*_20261029.*'))],eye_raw_or_maps_or_published_receipt_read=False,prior_context='Task and step63/64 notes/summaries contain the previously supplied fingerprint and ratios; no new lookup/scoring.',private_fixture_access=False,AGENTS_changed=False,installs_downloads_external_posts=False,python=sys.version,node=subprocess.check_output(['node','--version'],text=True).strip()))
    dump('GUARD_CHECK.json',dict(stage3_cli_returns_before_generation=True,stage4_cli_returns_before_lookup=True,power=read('POWER.json'),lookup=read('LOOKUP_STATUS.json')))
    folded=[];receipts=[]
    for directory in [ROOT/'notes/pending',source_root/'notes/pending']:
        if directory.exists():
            for p in sorted(directory.glob('*_IDEAS_ROWS.md')):
                raw=p.read_bytes();folded.append(raw.decode());receipts.append(dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()));p.unlink()
    dump('HOUSEKEEPING.json',dict(pending_rows_folded=receipts,daily_summary_sentences=5,AGENTS_changed=False,worker_processes=2,helpers_awaited=True,no_broad_input_search=True))
    def num(x):return 'unavailable' if x is None else f'{x:g}'
    def cell(mi,s):return next(q for q in c['chosen'] if q['mi']==mi and q['structure']==s)
    def ladder(mi,s):return [q for q in c['ladder'] if q['mi']==mi and q['structure']==s]
    chosen=['| Mechanism | R1 chosen p | Median passages | In [12,26]? | R2 chosen k | Median passages | In [12,26]? |','| --- | ---: | ---: | --- | ---: | ---: | --- |']
    for mi in range(8):
        a,b=cell(mi,'R1'),cell(mi,'R2');chosen.append(f"| {NAMES[mi]} | {num(a['dose'])} | {num(a['median'])} | {'yes' if a['calibrated'] else 'no'} | {num(b['dose'])} | {num(b['median'])} | {'yes' if b['calibrated'] else 'no'} |")
    tables=[]
    for s,doses in [('R1',[.15,.3,.5,.75]),('R2',[2,4,7,11,16])]:
        tables += [f'### {s} ladder', '', '| Mechanism | '+' | '.join(map(str,doses))+' |','| --- | '+' | '.join(['---:']*len(doses))+' |']
        for mi in range(8):
            vals=[f"{num(q['passage_median'])} ({q['valid']}/24)" for q in ladder(mi,s)]
            tables.append('| '+NAMES[mi]+' | '+' | '.join(vals)+' |')
        tables.append('')
    report=f'''# Repetition structure catalogue — October 29, 2026

**No readable Eye text appeared. The dose-calibration gate stops this attempt: only {c['calibrated_cells']}/16 cells reach a median of 12–26 passages, below the required eight-cell minimum to continue. There is no power pilot, main catalogue or Eye lookup.** This is a source-generation/calibration failure, not evidence excluding a cipher mechanism.

Owner/orchestrator Tier 1. Conservative UTC start **2026-10-29T01:03:15Z**; hard limit four hours of measured awake time, including delivery. Python monotonic checkpoints conservatively charge the initial UTC interval and take the larger of monotonic and UTC elapsed time on the owner-declared never-sleep Mac. [Clock](../results/repetition_structure_catalogue_20261029/CLOCK.jsonl), [base](../results/repetition_structure_catalogue_20261029/CLOCK_BASE.json). Stage 1 research runs 01:06:49.752–01:07:19.617 UTC, **29.864 seconds** after initial inspection and implementation; stage 2 runs 01:08:11.960–01:10:22.102 UTC, **130.142 seconds**. Calibration finishes at **427.102 measured seconds** from start. Stage 3/4 skip checkpoints and housekeeping remain within the same cap; the final clock receipt records delivery checks.

## Counter and generator checks

The new [counter](../scripts/repetition_counter_20261029.cpp) preserves the step-64 code in place and adds an optional `above` argument. It uses cycle length **≤8**, exactly the published executable statistic. It stops immediately at the first certified **1,381st closure** or **2,381st noncommuting relation**, returning status `ABOVE` and partial lower bounds. The other cycle-dependent counts then remain censored. `exact` mode retains the original complete counting behavior, with explicit time/node caps. [Native detector/counter adapter](../scripts/repetition_fingerprint_20261029.cpp).

The 32 regression packets are fixed before testing: step-64 pure rotation and anchor-site, doses 0/1, trials 0–7. **32/32 agree, zero mismatches**: **{r['above']} ABOVE** and **{r['below']} exact below-threshold** records. Every below-threshold closure, relation, off-overlap and timed count is unchanged. Every ABOVE lower bound is no greater than its complete count and exceeds at least one threshold. Both exit branches are exercised: ten closure exits and four relation exits. There are **0/64 time/node caps** across the 32 exact plus 32 early counter calls; the early-mode ABOVE rate is **14/32 = 43.75%**, a regression rate only. [Regression receipt](../results/repetition_structure_catalogue_20261029/COUNTER_REGRESSION.json).

The [generators](../scripts/repetition_structure_20261029.cjs) preserve all nine body lengths and every opening/fork character. R1 uses a same-book phrase of uniform length 24–40, independent Bernoulli p membership per body, and a uniform legal insertion position. R2 proposes k distinct same-book phrases of uniform length 24–40, each on a uniform pair, or a triple with probability 1/4, then places nonoverlapping copies in random order with uniform slack gaps. Every final retained copy is checked directly in the plaintext. Both use the unchanged step-63 nine-book source sampler, normalization, opening tree and 12% substitutions before insertion; draws are with replacement, reused across cells. No disjoint-book or unseen-corpus claim.

**R2 feasibility is a material source-law limitation.** There are only **867 unprotected plaintext positions**. A k=16 proposal requests an average **1,152 copied characters**; even length-24 copies allow only 32 separate copies across the nine bodies, so any triple at k=16 is impossible without overlap. To keep every inserted copy intact, this implementation rejects infeasible whole plans before encryption/detection, with a frozen bound of **4,096 attempts per packet**, then returns `UNPACKABLE`. Accepted R2 plans therefore follow the requested proposal **conditioned on physical fit**, rather than the unconditional pair/triple law. No detector outcome enters rejection. This deviation was recorded before calibration; the high-dose failure must not be presented as a cipher failure or repaired by silently overwriting phrases.

Generator checks: **{g['determinism_checks']} deterministic replays**, **{g['length_opening_and_copy_checks']} successfully placed test packets**, **{g['copies_checked']:,} final copies / {g['characters']:,} plaintext characters checked**, and **{g['encoder_roundtrips']} complete supplied-key encoder/decoder round trips**. The other 37 unit-test plans are explicitly UNPACKABLE; they do not count as passed placement tests. [Controls](../results/repetition_structure_catalogue_20261029/GENERATOR_CONTROLS.json). No decoder was fitted, and known synthetic source text supplies no Eye-recovery credit.

## Calibration and frozen choices

The [plan](../results/repetition_structure_catalogue_20261029/PLAN.json) is written before calibration; source/key/phrase seed ranges, tie breaking, missing-data treatment and stop rules are explicit. Calibration uses trials **10,000–10,023**, 24 requested plants per mechanism/structure/dose, with at most two single-thread native workers plus a waiting controller. All nine pinned books are present and hash-checked. There are no mechanism substitutions: `nonabelian_letter_permutations` is the step-63 name for `full_xgak`; `U1_register1` / `U4_packet36` are the requested U1_reg1 / U4_pkt36 aliases, and the cycle-three law is `cycle83_cycle3_50`.

Of **{c['plants_requested']:,} requested packets**, **{c['measured']:,} are generated, round-trip checked and measured** with the frozen independent detector; **296 are UNPACKABLE**, all in R2 at k11/k16. No counter runs on the calibration plants because this stage requests passages only. Only doses with all **24/24** valid measurements are eligible; choose the smallest absolute median distance from 18, breaking ties toward the lower dose. A chosen dose is calibrated only if its median lies in [12,26]. [Full ladder/ranges/placement costs](../results/repetition_structure_catalogue_20261029/CALIBRATION.json), [chosen doses](../results/repetition_structure_catalogue_20261029/DOSES.json), [dose commitment](../results/repetition_structure_catalogue_20261029/DOSE_FREEZE.json).

'''+ '\n'.join(chosen)+'''

Numbers below are median passages, followed by the number successfully placed and measured. Partial medians at k11 are descriptive and ineligible; they are not substituted for 24-plant doses.

'''+ '\n'.join(tables)+'''
Each R2 dose has the same placement validity across mechanisms because the source/phrase plans are paired. At k2/k4/k7/k11 the retained triple counts are **9/48, 22/96, 26/168 and 13/121** phrases, respectively; these differ from the proposal probability 1/4 because of fit conditioning and finite sampling. k11 needs 81,230 proposed plans for 11 successes and 13 bounded failures; k16 needs 98,304 proposals for 24 bounded failures. k7 completes all 24 in 172 proposals. These are exact generator-work figures per mechanism; the same plans are reused across mechanisms.

## Stopped stages and statistical limits

**Power coverage and separation: unavailable, zero power plants generated.** Within-mechanism R1/R2 separation is also unavailable. **Compatible Eye cells, per-feature Eye ranks, bits removed, mechanism-versus-structure variance, R1/R2 closure/passage medians and relation/passage medians: unavailable.** No main plants, dose-zero controls or positive-control cohort are generated. Main cap/ABOVE rates are unavailable, not 0%. The 120-second packet cap and ABOVE policy were prepared, but never applied to a main cohort. [Stop receipt](../results/repetition_structure_catalogue_20261029/STOP.json), [guard checks](../results/repetition_structure_catalogue_20261029/GUARD_CHECK.json).

The prospective joint rule in PLAN uses 64 pilot plants per cell split 16 reference / 32 calibration / 16 held-out, five features, inclusive two-sided rank depth on log1p closure/passage and relation/passage plus off-overlap agreement share, extras/passage and maximum offsets. Split-conformal rank-product calibration supplies joint 95% predictive containment; power requires ≥90% pooled own-cell coverage and ≥80% rejection for some ordered pair. ABOVE means +infinity for both ratios; undefined/censored off-overlap share gets conservative interval support [0,1]; caps stay unavailable. Prepared main splitting is 64 reference / 192 calibration from 256 plants: nominal per-feature rank resolution 1/257 and joint resolution 1/193. These are **prospective, unmeasured resolutions**, not attained p-values. No final stage-3 PROTOCOL/FREEZE is issued after this gate failure.

If a future cohort includes ABOVE, variance in uncapped log ratios cannot be computed exactly; the plan would report that limitation and a separately labeled ordinal sensitivity rather than drop censored cases. This also remains unmeasured. The draft stage-3/4 implementation was not exercised beyond its early guards and earns no statistical validation. The sole allowed published Eye receipt was never opened, read, hashed or scored. Historical task/notes already supplied the reference vector and ratios; this attempt adds **zero Eye contact** and no raw ciphertext/map access.

## Delivery and preservation

Owned paths are the new `scripts/repetition_*_20261029.*`, this result directory, this note, IDEAS, and the existing research-map/README brief. Implementation occurs in `results/repetition_structure_catalogue_20261029/generated/checkout` on an isolated branch based at ca0e69bd. Existing counter/detector/encoder/protocol files and AGENTS are unchanged. The 98% plus proven-equivalence recovery gate is preserved, with zero recovery-gate credit, new cipher SIGNAL or Tier 2 promotion. No private fixture, scratch search, game/save/login access, installation/download, contact, external research post, unrelated-process intervention, power/event-log access or persistent setting change occurs. All writes/caches/bulk are repository-local; all helpers are awaited. Python is invoked by its venv absolute path because the tool shell did not expose the `python` alias.

[Source audit](../results/repetition_structure_catalogue_20261029/SOURCE_AUDIT.json), [bulk hash/size manifest](../results/repetition_structure_catalogue_20261029/GENERATED_MANIFEST.json), [reproduction](../results/repetition_structure_catalogue_20261029/REPRODUCE.md). Pending IDEAS rows are folded and removed if present; the daily summary has five full sentences. Research-map, artifact-budget and publication checks are recorded in CHECKS.json and DELIVERY.json. AGENTS receives no new Completed section.

NEXT: '''+NEXT+'\n'
    (ROOT/'notes/REPETITION_STRUCTURE_CATALOGUE_20261029.md').write_text(report)
    summary='''On October 29, 2026, we tested whether different ways of repeating phrases could explain the Eye message statistics.
The new counter stopped safely on very repetitive artificial messages and matched all thirty-two exact comparison cases.
Only four of sixteen model and repetition combinations reached the required amount of repetition, so the experiment stopped before the larger study.
The strongest sparse-phrase doses often could not fit inside the messages without damaging a protected opening or another copied phrase.
No readable Eye text appeared, and the next task is to design a feasible sparse-phrase test before comparing further statistics.
'''
    ledger=['## Repetition structure catalogue — October 29, 2026','', 'Owner/orchestrator Tier 1; calibration gate STOP at4/16, no power/main plants or Eye lookup, no fit/readable text/recovery credit/Tier2. [Report](REPETITION_STRUCTURE_CATALOGUE_20261029.md).','', '| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |','| --- | --- | --- | --- | --- |',
      '| 2026-10-29 / Tier 1 / RSC-counter | Threshold exits preserve all exact small counts and certify dense counts are above the declared bounds. | 32 step64 bracket packets, exact versus early, scope≤8. | NOTHING / no discrepancy:0mismatches;14ABOVE,18exact;0/64caps. | ABOVE lowerbounds are censored, not exact counts. |',
      '| 2026-10-29 / Tier 1 / RSC-source | Shared phrases can be inserted without changing lengths or openings and without overwriting another copy. | 256 deterministic controls;32 codec roundtrips. | UNCLEAR / feasibility limit:219valid,37UNPACKABLE;1246copieschecked;867freepositions versus k16expected1152copiedcharacters. | Fit-conditioned R2 differs from unconditional pair/triple proposal; incomplete doses ineligible. |']
    for mi in range(8):
        for s in ['R1','R2']:
            q=cell(mi,s);state='reaches passage range' if q['calibrated'] else 'outside passage range'
            ledger.append(f"| 2026-10-29 / Tier 1 / RSC-{NAMES[mi]}-{s} | Repetition dose calibrates median passage count near18. | Frozen ladder24/dose; nearest full-dose median, lower-dose tie break. | UNCLEAR / {state}:chosen dose{num(q['dose'])},median{num(q['median'])};total gate4/16STOP. | No full fingerprint or Eye comparison;R2k11valid11/24,k16valid0/24;[ladder](../results/repetition_structure_catalogue_20261029/CALIBRATION.json). |")
    ledger+=['','NEXT: '+NEXT,'']
    p=ROOT/'notes/IDEAS.md';oldtext=p.read_text();rest=oldtext.split('\n\n',1)[1];p.write_text(summary+'\n'+'\n'.join(ledger)+'\n'+rest+('\n\n'+'\n\n'.join(folded) if folded else ''))
    p=ROOT/'data/research-map.json';data=json.loads(p.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Fingerprint catalogue: repetition dose calibration stops at four of sixteen cells'
    node['observed']+=' Repetition-structure calibration:32/32early-exit regressions agree;1432/1728plants measured,296source-packing failures;4/16cells calibrate,below8minimum. No power/main/Eye lookup.'
    node['limits']+=' R2proposals conditioned on nonoverlap fit,4096attempt bound;k11only11/24valid,k16zero. Coverage,separation,compatible cells,ratio medians and variance effects unavailable. This source/power stop is not mechanical exclusion.'
    node['next']=NEXT;node['revisitWhen']='A newly registered packing-feasible source ladder completes its dose-calibration gate, then a fresh complete coverage/separation pilot passes.'
    node['evidence'] += [dict(path='notes/REPETITION_STRUCTURE_CATALOGUE_20261029.md',label='Early-exit regression and stopped repetition-structure dose calibration'),dict(path='results/repetition_structure_catalogue_20261029/CALIBRATION.json',label='Complete ladder, failed fit attempts and4/16calibration gate')]
    data['updated']='2026-10-29';data['history'].insert(0,dict(date='2026-10-29',summary='Repetition-structure catalogue stops at dose calibration:4/16cells reach12–26median passages,below8minimum. New early-exit counter matches32exact cases. R2packing blocks296/1728requested plants;1432fast fingerprints measured. No power/main/Eye lookup,readable text or recovery credit.'))
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    p=ROOT/'README.md';parts=p.read_text().split('\n\n');parts[1]='**Unsolved; no readable Eye text or key recovered.** The [repetition-structure catalogue](notes/REPETITION_STRUCTURE_CATALOGUE_20261029.md) stops at dose calibration: only4/16cells reach the required passage range,below the eight-cell minimum. The new early-exit counter matches32exact tests; sparse phrase packing blocks296of1728requested plants. No power pilot,main catalogue or Eye lookup runs. Next:pre-register a packing-feasible sparse-phrase ladder.';p.write_text('\n\n'.join(parts))
    (OUT/'REPRODUCE.md').write_text('''# Reproduce the stopped calibration

Use Python3.12+NumPy, Node and clang++ on macOS. No downloads or installs were required. Set NOITA_DATA_ROOT to a repository containing the exact nine public book paths/hashes in the step63 protocol; defaults to the owner repository. Outputs must be absent or use a fresh isolated checkout; historical receipts are never overwritten as cleanup.

From the isolated repository root, with its ignored result generated directory created and CLOCK_BASE.json initialized for the new measured four-hour attempt:

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR=$PWD/results/repetition_structure_catalogue_20261029/generated
python -B scripts/repetition_catalogue_20261029.py plan
python -B scripts/repetition_catalogue_20261029.py stage1
python -B scripts/repetition_catalogue_20261029.py stage2
```

Stage1 compiles two single-thread C++17 programs, runs generator controls and the fixed32step64bracket comparisons. Stage2 generates the1728specified source/key plans and uses at most two native workers to measure passages; all seeds and source pins are in PLAN.json. The expected stop is4/16calibrated,1432valid measurements and296UNPACKABLE. Do not execute power/main work after that stop. The stage3/stage4 entry guards were checked:both return before plant generation or Eye access. They remain unvalidated drafts for any successful future gate.

The closeout script writes this attempt's stopped-study report/ledger/map using existing receipts. It inventories only this task's own generated directory and the exact nine public source pins. Run research-map and artifact checks before committing. Generated packets, executables, logs, raw vectors and caches stay ignored; GENERATED_MANIFEST.json commits SHA-256 and sizes.
''')
    files=[pin(p) for p in sorted(GEN.iterdir()) if p.is_file()]
    dump('GENERATED_MANIFEST.json',dict(files=len(files),total_bytes=sum(q['bytes'] for q in files),inventory=files,scope='Only this isolated task generated directory, no enclosing worktree/results/raw/scratch traversal',regeneration='REPRODUCE.md;PLAN.json source and seed pins'))
    checkpoint('stage5_note_ledger_map_written')
if __name__=='__main__':main()
