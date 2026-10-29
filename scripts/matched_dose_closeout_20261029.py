"""Publish compact synthetic-study receipts; never opens the published Eye source."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import importlib.util,json,math,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('matched',ROOT/'scripts/matched_dose_ratios_20261029.py')
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
OUT=M.OUT;GEN=M.GEN
NEXT='Test a packing-feasible ladder of motifs shared by three to five bodies, with fresh synthetic calibration and four-offset power controls.'
def num(x):return '∞' if x=='Infinity' else '—' if x is None else f'{x:.3g}' if isinstance(x,(int,float)) else str(x)
def interval(s):return f"{num(s['median'])} [{num(s['q1'])}, {num(s['q3'])}]"
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])
def main():
    M.checkpoint('closeout_start')
    packing=M.read('PACKING.json');cal=M.read('CALIBRATION.json');doses=M.read('DOSES.json');power=M.read('POWER.json');main=M.read('MAIN_SUMMARY.json');eye=M.read('EYE_LOOKUP.json');freeze=M.read('PROTOCOL_SHA.json')
    mainby={(q['mi'],q['structure']):q for q in main['cells']};eyeby={(q['mi'],q['structure']):q for q in eye['cells']}
    packingtable=table(['Structure','Dose','Fit / 200','Fit rate','Attempts total','Largest attempts','Eligible'],[[q['structure'],q['dose'],q['fit'],f"{100*q['fit_rate']:.0f}%",q['total_attempts'],q['max_attempts'],'yes' if q['eligible'] else 'no'] for q in packing['ladder']])
    caltable=table(['Mechanism','R1 p: median','R2′ k: median','R3 k: median'],[[name]+[next(f"{c['dose']}: {c['median']:g}"+(' ✓' if c['calibrated'] else ' (outside)') for c in doses if c['mi']==mi and c['structure']==s) for s in ['R1','R2p','R3']] for mi,name in enumerate(M.NAMES)])
    laddertable=table(['Mechanism','Structure','Dose → passage median'],[[name,s,', '.join(f"{c['dose']} → {c['median']:g}" for c in cal['ladder'] if c['mi']==mi and c['structure']==s)] for mi,name in enumerate(M.NAMES) for s in M.LADDER])
    powertable=table(['Mechanism','Structure','log1p C/P','log1p R/P','Off-share interval','Extras/P','Max offsets'],[[q['mechanism'],q['structure']]+[interval(q['features'][f]['lower']) if j!=2 else interval(q['features'][f]['lower'])+' to '+interval(q['features'][f]['upper']) for j,f in enumerate(M.FEATURES)] for q in power['cells']])
    mainrows=[]
    for q in main['cells']:
        e=eyeby[(q['mi'],q['structure'])]
        mainrows.append([q['mechanism'],q['structure'],interval(q['passages']),interval(q['ratios']['closures']),interval(q['ratios']['relations']),f"{q['above']}/128 ({100*q['above_rate']:.2f}%)",f"{q['caps']}/128",f"{e['joint_p']:.6f}",'compatible' if e['compatible'] else 'incompatible'])
    maintable=table(['Mechanism','Structure','Passages','Closures/P','Relations/P','ABOVE','Caps','Joint p','Lookup'],mainrows)
    rankrows=[]
    for c in eye['cells']:
        ranks=[]
        for r in c['eye_feature_ranks']:
            ranks.append(str(r['at_or_below']) if r['below']==r['at_or_below'] else f"{r['below']}–{r['at_or_below']}")
        rankrows.append([c['mechanism'],c['structure'],', '.join(ranks),', '.join(f"{r['two_sided_p']:.4f}" for r in c['eye_feature_ranks'])])
    ranktable=table(['Mechanism','Structure','Counts at/below Eye, out of 128: C/P, R/P, share, extras/P, offsets','Two-sided feature p, same order'],rankrows)
    rankratios=[]
    for q in eye['cells']:
        r=q['eye_feature_ranks'];g=mainby[(q['mi'],q['structure'])]
        rankratios.append(f"- **{q['mechanism']} {q['structure']}**: 3.83 is above {r[0]['below']}/128 simulated closure ratios; 6.61 is above {r[1]['below']}/128 relation ratios. Closure maximum {num(g['ratios']['closures']['maximum'])}; relation maximum {num(g['ratios']['relations']['maximum'])}.")
    clock=[json.loads(x) for x in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    bystage={q['stage']:q for q in clock};clockrows=[]
    for n,budget in [(1,1200),(2,2700),(3,2400),(4,3000),(5,None)]:
        a=bystage[f'stage{n}_start'];b=bystage[f'stage{n}_complete'];clockrows.append([n,a['utc'],b['utc'],f"{b['elapsed_awake_s']-a['elapsed_awake_s']:.3f}",budget or 'remaining total'])
    clocktable=table(['Stage','UTC start','UTC checkpoint','Measured seconds','Stage limit seconds'],clockrows)
    note=f'''# Matched-dose ratios — October 29, 2026

**No readable Eye text appeared. Packing, calibration and power gates pass; all ten main cells complete.** Global-motif reuse produces much higher closure ratios than pair-only reuse at the allowed passage doses. The saved-vector joint lookup keeps **2/10 cells**, both R1: cycle-three and full XGAK. This is a conditional finite-grid compatibility result, not identification of a cipher or source.

Owner/orchestrator Tier 1. UTC start **2026-10-29T01:18:16+00:00**; hard cap **10,800 measured awake seconds including closeout**. Checkpoints charge the larger of monotonic plus the initial charge and UTC elapsed on the owner-declared never-sleep Mac. Stage 5 finishes at **462.858 measured seconds**. Every stage is below its allotted time; final checks are in [CLOCK.jsonl](../results/matched_dose_ratios_20261029/CLOCK.jsonl).

{clocktable}

## Fixed inputs, packing and correctness

The unchanged step-63 source sampler uses nine hash-pinned public books, `book=trial mod 9`, the same normalization, exact opening tree and twelve-percent substitutions before inserting phrases. Lengths total 1,027 characters; 867 positions are unprotected. Draws are with replacement and paired across mechanisms; no unseen-book or independent-corpus claim. [Source pins](../results/matched_dose_ratios_20261029/SOURCE_AUDIT.json). The six requested mechanisms are retained. `nonabelian_letter_permutations` is full XGAK. U1_register1 and U2_3x5 are dropped because step 65 produced at most **1 and 0 passages**, respectively, at every tested dose; these implementations cannot reach eighteen as built.

R1 is exactly the step-65 same-book global motif, uniform length 24–40, independent body membership p, uniform legal position. R2′ (`R2p` in JSON) uses distinct same-book phrases of uniform length 24–32 on uniform pairs only. R3 proposes one uniform-length 24–40 motif with p=.3 membership plus k such pair phrases. Whole pair/mix plans are rejected on per-body overflow or duplicate phrase, before any encryption or detector access, with at most 4,096 attempts. Accepted plans are conditioned on physical fit; **R3 membership probabilities also change after conditioning**, so .3 is a proposal probability, not a measured retained fraction. Random per-body order and uniform stars-and-bars slack placement prevent overlap; every retained copy and protected prefix is checked. No overwritten-copy repair or detector-conditioned rejection is used.

{packingtable}

The exact fit rate means success within the bounded attempts, not first-proposal success. R2′ k14 has 819,200 failed proposals; this is not a proof of mathematical impossibility. Ten eligible doses freeze in [PACKING.json](../results/matched_dose_ratios_20261029/PACKING.json), which contains all 2,200 trial outcomes and the ladder digest. Stage 1 performs **zero encryption**. Ten additional deterministic plan replays pass. All **1,440 calibration packets / 1,478,880 characters** pass supplied-key encode/decode round trips; retained-copy totals are in [controls](../results/matched_dose_ratios_20261029/CALIBRATION_CONTROLS.json). The unchanged detector and early counter retain the step-65 32/32 exact regression evidence; seven historical code files are additionally checked unchanged against the starting commit. This known-source verification earns no unknown-key recovery credit.

## Calibration

Fresh trial ranges: packing **6,600,000–6,600,199**; calibration **6,700,000–6,700,023**; power **6,800,000–6,800,031**; main **6,900,000–6,900,127**; controls **7,000,000–7,000,031**. These are disjoint from all step-65 trial ranges. The extra deterministic replay uses 6,600,200. Source and key formulas are in [PLAN.json](../results/matched_dose_ratios_20261029/PLAN.json), written before packing. All R1 cells are rerun because the new task has a new planting module; no historical choice is regraded or reused.

All **1,440/1,440** plants are placed and measured. Eligible doses need 24/24 valid measurements; choose median passage count closest to eighteen, ties to lower dose, then require median in [12,26]. Five mechanisms calibrate under both R1 and R2′, satisfying every continuation gate. No R3 cell and no U4 cell calibrates. Thus only ten calibrated cells enter power and main. Calibration passage medians use the conventional midpoint; subsequent distribution tables use the predeclared inverse empirical CDF, including its lower median for even samples.

{caltable}

Full valid ladder, each entry 24/24:

{laddertable}

These are allowed matched-dose brackets, **not exact conditioning on eighteen passages**. R2′ main passage medians remain twelve; R1 medians range fifteen to twenty. Division by passages does not remove every effect of that remaining difference. [Calibration](../results/matched_dose_ratios_20261029/CALIBRATION.json), [dose freeze](../results/matched_dose_ratios_20261029/DOSE_FREEZE.json).

## Power pilot

**320/320 complete fingerprints, zero caps.** Each cell has sixteen fixed reference and sixteen held-out plants. For each ratio separately, a held-out plant is assigned to the structure with greater inclusive two-sided reference-rank depth; ties count as incorrect. The frozen gate needs at least 26/32 correct for one within-mechanism pair/ratio. This is an exploratory discrimination-power gate, not a significance test. Closure accuracy is **20/32 rotation, 25/32 anchor, 25/32 swap-one, 27/32 cycle-three and 28/32 full XGAK**; relation accuracy is **15/32, 22/32, 21/32, 21/32 and 21/32**, respectively. Two closure comparisons pass.

All five requested feature medians and interquartile ranges follow. Interval-valued off-share is shown as separate lower and upper endpoint summaries; undefined shares are not silently zero. Ratios are log1p here; raw ratios appear in the main table.

{powertable}

ABOVE rates, in the same mechanism order: R1 **7,5,7,4,5 of32**; all R2′ **0/32**. Both ratios become +infinity on either threshold crossing, exactly as directed. A NumPy boolean initially prevented writing POWER.json; the measurements were already saved. Only JSON conversion was repaired, and the identical saved 320 measurements were summarized without regeneration, tuning or regrading. [Repair receipt](../results/matched_dose_ratios_20261029/REPAIR_LOG.json), [POWER.json](../results/matched_dose_ratios_20261029/POWER.json).

## Main cohort and bounded counts

**1,280/1,280 main fingerprints**, plus **64/64 dose-zero controls**, complete. Scope is cycles of length at most eight, unchanged detector, 120 seconds / two-billion-node packet cap. Early exit at the 1,381st closure or 2,381st relation is `ABOVE`, not a time/node cap. Both ratio coordinates are then +infinity; off-share has interval [0,1]. Every cell has **0% caps**, so none crosses the 25%-cap censoring rule. There are **179/1,280 ABOVE** packets, all R1; no cell or ABOVE observation is discarded. Right-censoring still prevents exact log-magnitude variance decomposition.

Entries are **median [first quartile, third quartile]**. Eye reference: **closures/passage = 69/18 = 3.833333**, **relations/passage = 119/18 = 6.611111**.

{maintable}

Dose-zero passage medians are **0 for rotation, 1 for anchor**, with **0/64 caps and 0/64 ABOVE**. They are descriptive controls, not recovery nulls or an added post hoc gate. [Main summary, every feature and control](../results/matched_dose_ratios_20261029/MAIN_SUMMARY.json).

## Frozen lookup, ranks and multiplicity

PROTOCOL.json is frozen at **{freeze['utc']}**, SHA-256 **`{freeze['protocol']['sha256']}`**, before the sole published-vector read at {eye['utc']}. It pins the inputs, code, dose, power and main receipts. The read is only the seven published scalar fields: **18 passages, 13 extras, maximum four offsets, 69 closures, 119 noncommuting relations, 17 agree / 59 fail off-overlap**, in the already published length-eight scope. No raw Eye ciphertext, maps, keys or plaintext are read or fitted. The vector was already given in the task; this is retrospective compatibility, not a fresh Eye holdout.

The first sixteen power plants per cell stay fixed references, leaving **all 128 fresh main plants for conformal calibration**. Feature depth is inclusive two-sided add-one rank support, conservative over intervals. The step-65 joint statistic is `T = -sum(log(q_j))`; its calibrated p is `(1 + count(main T >= Eye T))/129`. A cell is compatible at **p >= .05**. Five features are combined through this joint calibration. For the finite-grid union null, the multiplicity rule is **maximum cell p**, the intersection-union rule; keeping p>=.05 cells forms the model confidence set. It is not ten simultaneous independent exclusion claims.

This rule, recorded before packing, has minimum primary joint/union p **1/129 = .007752 <= .01**. The raw two-sided feature floor is **2/129 = .015504**, and the reported conservative **5×10 Bonferroni marginal floor is .775194**; no marginal one-percent claim is possible. If ten-way Bonferroni joint claims had been required instead of the predeclared union rule, their floor would be **10/129 = .077519**, which cannot reach .01. The grid's union p is **.062016**: it is not rejected at five percent. Source-book cycling and reused public books limit exact exchangeability/generalization; these simulated ranks are not probabilities that an actual cipher is correct.

Per-feature ranks follow. For exact features the rank entry is the number of main values at or below the Eye value, out of 128. For off-share, a range reports certainly-below through possibly-at-or-below counts because some controls are interval-valued. Full lower/upper ranks and marginal adjustments are in [EYE_LOOKUP.json](../results/matched_dose_ratios_20261029/EYE_LOOKUP.json).

{ranktable}

Where the two Eye ratios sit in each cell:

{chr(10).join(rankratios)}

Every R2′ closure ratio lies below the Eye value; all R1 Eye closure ratios lie within their broad interquartile ranges. Eye relations exceed the rotation-R2′ maximum, lie in the upper tails of the other R2′ cells, and lie below the four non-rotation R1 medians. The maximum-four-offset statistic exceeds **all 128 samples in every cell**. The two compatible joint cells therefore do **not** reproduce every individual statistic: their joint calibration retains them at .054264 and .062016. There are **2/10 compatible cells**, removing **log2(10/2) = 2.321928 grid bits**, not key entropy or a recovered mechanical law. U4/R3 were screened out by calibration, not rejected by this Eye lookup.

## Structure versus mechanism

All five mechanisms are represented under both R1 and R2′ with 128 observations each. Exact variance of log1p ratios is **unavailable**, because ABOVE creates right-censored magnitudes. The predeclared ordinal sensitivity keeps every observation and ties all +infinity values. For closure ranks, **structure explains 47.045%** of total sum-of-squares, mechanism **0.201%**, interaction **0.114%**, within-cell variation **52.640%**. Structure clearly dominates mechanism on closures. For relation ranks the split is **21.023% structure, 20.041% mechanism, .646% interaction, 58.290% within-cell**: structure is slightly larger, but the two effects are comparable. These are ordinal effects, not a measurement of uncensored log-magnitude variance. No balanced R3 analysis exists because no R3 cell calibrated.

## Delivery, preservation and reproduction

An independent scalar audit verifies all sixty ladder cells, eighteen dose choices, 1,664 full fingerprints, ten held-out comparisons and all ten saved Eye scores without another published-vector read. It also checks the protocol/receipt pins and preserved historical code. [VALIDATION.json](../results/matched_dose_ratios_20261029/VALIDATION.json). All task writes, compiler temp files and bulk data are repository-local; native workers are single-threaded, at most two plus a waiting controller, and every owned helper exits. Python uses the venv absolute path because the shell lacks a `python` alias. No package installation, download, external research post, private fixture/scratch search, historical-answer access, game/save/login access, contact, other-process intervention, system/power setting or event-log access occurs. The owner 98%-plus-proven-equivalence recovery gate and AGENTS remain unchanged; zero recovery credit, cipher SIGNAL or Tier 2 promotion.

Owned paths: the three new matched-dose scripts and verifier, this note, this named result directory, IDEAS, README, and the existing fingerprint research-map node/derived HTML. Pending idea rows are folded if present; the daily summary has five full plain-English sentences. [Generated size/hash manifest](../results/matched_dose_ratios_20261029/GENERATED_MANIFEST.json), [reproduction](../results/matched_dose_ratios_20261029/REPRODUCE.md), [delivery checks](../results/matched_dose_ratios_20261029/CHECKS.json). Git history and the final response record the publication commit.

NEXT: {NEXT}
'''
    (ROOT/'notes/MATCHED_DOSE_RATIOS_20261029.md').write_text(note)
    summary='''On October 29, 2026, we compared two ways of repeating phrases in artificial messages.
Shorter phrases fixed the packing problem and ten combinations of repetition style and cipher mechanism reached the planned range.
Phrase structure changed the number of closed connections much more than the cipher mechanism did, although their effects on the other ratio were similar.
Two combinations remained compatible with the published fingerprint, but every combination missed its four different shifts in one message pair and no readable Eye text appeared.
The next task is to test phrases shared by smaller groups of messages using fresh artificial examples.
'''
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();old=old[old.index('\n## '):]
    if old.startswith('\n## Matched-dose ratios — October 29, 2026'):
        old=old[old.index('\n## ',4):]
    pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')) if (ROOT/'notes/pending').exists() else []
    for q in pending:old+='\n\n'+q.read_text();q.unlink()
    rows=[['2026-10-29 / Tier 1 / MDR-packing','Shorter pair phrases fit without altering openings or another copy.','200 plans/dose; max4096 proposals, no encryption.','NOTHING / no placement discrepancy:10 doses200/200;pair k14 0/200.','Whole-plan fit conditioning; not a mathematical impossibility proof.']]
    for c in doses:
        key=(c['mi'],c['structure']);e=eyeby.get(key);g=mainby.get(key)
        result=f"UNCLEAR / selected dose{c['dose']}, passage median{c['median']:g}; "+(f"main C/P{num(g['ratios']['closures']['median'])},R/P{num(g['ratios']['relations']['median'])};joint p{e['joint_p']:.6f}, "+('compatible' if e['compatible'] else 'incompatible') if g else 'outside calibration range; no power/main/lookup')
        rows.append([f"2026-10-29 / Tier 1 / MDR-{c['mechanism']}-{c['structure']}",'A source repetition structure calibrates near18 passages and predicts the two ratios.','24/dose eligible ladder;32pilot and128main only if calibrated.',result,'Finite source/key law; no cipher exclusion or readable text; ABOVE stays censored.'])
    rows.extend([
      ['2026-10-29 / Tier 1 / MDR-power','Structure is distinguishable at an allowed passage dose.','16reference/16test rank-depth classifier;ties fail.','UNCLEAR / gate PASS:cycle-three27/32,full XGAK28/32 closure accuracy;320/320fingerprints.','Exploratory power selection; relation comparisons all below80%.'],
      ['2026-10-29 / Tier 1 / MDR-lookup','The finite calibrated grid narrows under the published scalar vector.','Frozen split-conformal joint ranks,union max p;single lookup.','UNCLEAR / 2of10 compatible;max p.062016;2.321928grid bits;no readable Eye text.','All cells miss max4offsets;no mechanical identification,key entropy or recovery credit.'],
      ['2026-10-29 / Tier 1 / MDR-variance','Repetition structure explains more ratio variation than mechanism.','Balanced5mechanisms×2structures×128,ordinal sensitivity retaining ABOVE.','UNCLEAR / closure structure47.045%vsmechanism.201%;relations21.023%vs20.041%.','Exact log-magnitude split unavailable;179ABOVE,0caps;within-cell variation largest.']])
    section='\n## Matched-dose ratios — October 29, 2026\n\nOwner/orchestrator Tier 1; all gates complete, one published-vector lookup, no raw Eye/key/text fit or recovery credit. [Report](MATCHED_DOSE_RATIOS_20261029.md).\n\n'+table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],rows)+'\n\nNEXT: '+NEXT+'\n'
    ledger.write_text(summary+section+old)
    M.dump('HOUSEKEEPING.json',dict(pending_rows_folded=len(pending),pending_files=[str(p.relative_to(ROOT)) for p in pending],summary_sentences=5,AGENTS_unchanged=True))
    readme=ROOT/'README.md';text=readme.read_text();a=text.index('\n\n')+2;b=text.index('\n\n',a)
    text=text[:a]+'''**Unsolved; no readable Eye text or key recovered.** The [matched-dose ratio study](notes/MATCHED_DOSE_RATIOS_20261029.md) completes packing, calibration, power and 1,280 main fingerprints without caps. Global motifs give median closures per passage of 10.75–15.53; sparse pair phrases give 0.23–0.25, versus the published 3.83. The frozen joint lookup keeps 2/10 cells, both using global motifs, while every cell misses four offsets in one pair. Structure dominates closure-rank variation; relation-rank structure and mechanism effects are similar. Next: test a packing-feasible ladder of motifs shared by smaller groups, with synthetic four-offset controls.'''+text[b:];readme.write_text(text)
    mapfile=ROOT/'data/research-map.json';data=json.loads(mapfile.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Fingerprint catalogue: matched-dose structure test retains two global-motif cells'
    node['description']='Preserve the stopped historical catalogues and compare a newly packing-qualified global-versus-pair phrase ladder under the unchanged detector and bounded counter.'
    node['entryCondition']='Earlier broad catalogues stopped at source/runtime gates. New owner direction authorizes six mechanisms, a packing pilot, fresh dose calibration, held-out ratio power and one final published-vector lookup.'
    node['rule']='Historical 51-cell and16-cell attempts remain stopped. Follow-up requires >=90% packing fit, >=2 calibrated mechanisms per source class with overlap, and >=80% held-out ratio discrimination; only calibrated cells get128 main plants. Frozen split-conformal joint confidence set uses union max p and .05 compatibility.'
    node['observed']=node['observed'].split(' Matched-dose follow-up:')[0]
    node['limits']=node['limits'].split(' Follow-up completes')[0]
    if not node['limits'].startswith('Historical stopped attempts: '):node['limits']='Historical stopped attempts: '+node['limits']
    node['observed']+=' Matched-dose follow-up:10/11 packing doses200/200, pair k14 zero;1440/1440 calibration measurements;5 mechanisms calibrate under R1p.6 and R2pair k12. Power closure accuracy27/32 cycle-three,28/32 full XGAK. Main1280/1280 and64 controls complete,179 ABOVE/0caps. Sole saved-vector lookup keeps2/10:global-motif cycle-three/full XGAK,union p.062016,2.321928grid bits.'
    node['limits']+=' Follow-up completes its narrower prospective power gate; earlier stopped gates remain historical. All10 cells miss max4offsets. Exact log-ratio variance is censored; ordinal structure/mechanism shares47.045%/.201%closures and21.023%/20.041%relations. Book cycling/source reuse and allowed12–26 passage bracket limit generalization; no key/plaintext identification or family exclusion.'
    node['next']=NEXT;node['revisitWhen']='A new packing-feasible intermediate-sharing source law completes fresh synthetic calibration and four-offset power controls; do not rerun or tune the completed finite grid.'
    additions=[dict(path='notes/MATCHED_DOSE_RATIOS_20261029.md',label='Packing, full calibration, matched-dose power, main ratios and single frozen lookup'),dict(path='results/matched_dose_ratios_20261029/PROTOCOL.json',label='Frozen five-feature ranks, union correction and saved-vector rule'),dict(path='results/matched_dose_ratios_20261029/MAIN_SUMMARY.json',label='Ten128-plant cells,64controls,caps/ABOVE and ordinal variance')]
    node['evidence'] += [q for q in additions if q['path'] not in {e['path'] for e in node['evidence']}]
    mapfile.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    files=[M.pin(p) for p in sorted(GEN.iterdir()) if p.is_file()]
    M.dump('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),regeneration='See REPRODUCE.md; generated files are ignored, no binary/bulk committed.'))
    (OUT/'REPRODUCE.md').write_text('''# Reproduction

Use a clean checkout of the publication commit on the owner Mac. Keep historical artifacts unchanged. Move aside this task's generated outputs before rerunning because packet writers intentionally use exclusive creation. The committed CLOCK_BASE and protocol record the original run; do not overwrite the original receipts when auditing. Run a reproduction in a separate repository-local checkout with its own output path, or archive this named task directory locally before a full rerun. Only the final `stage5` command opens the published scalar source; omit it to reproduce all synthetic stages without Eye contact.

Dependencies: macOS clang++ with C++17, Node, Python3.12 with NumPy/SciPy in the existing venv. No additional installation is needed. Nine public book paths and exact hashes are in SOURCE_AUDIT.json and the historical step63 protocol; all nine were available. No Windows-only ignored input is required.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p results/matched_dose_ratios_20261029/generated
export TMPDIR="$PWD/results/matched_dose_ratios_20261029/generated"
python scripts/matched_dose_ratios_20261029.py plan
python scripts/matched_dose_ratios_20261029.py stage1
python scripts/matched_dose_ratios_20261029.py stage2
python scripts/matched_dose_ratios_20261029.py stage3
python scripts/matched_dose_ratios_20261029.py stage4
python scripts/matched_dose_ratios_20261029.py stage5
python scripts/verify_matched_dose_ratios_20261029.py
python scripts/matched_dose_closeout_20261029.py
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

The recorded `plan` start is historical and its three-hour cap will intentionally reject a later full rerun. For a separately labelled reproduction, change the start literal to the fresh UTC start before generating new plans, keep all scientific settings/seeds unchanged, and record that clock-only change. Do not call stage3_summary_only unless resuming an interrupted summary from an already complete POWER_RAW.json. The original run needed that command solely for NumPy-boolean JSON serialization; this conversion is fixed in the published code.

Seeds: packing6600000..6600199, calibration6700000..6700023, power6800000..6800031, main6900000..6900127, dose-zero controls7000000..7000031; deterministic plan replay6600200. Source sampler/key encoder formulas and source pins remain exactly declared in PLAN.json. Compare feature counts and decisions, not runtime/RSS/compiler-binary hashes. Every packet is decoded with its supplied synthetic key before measurement. Counter/detector regression is inherited unchanged from step65 and historical code-byte preservation is independently checked. The scalar validator reads only synthetic bulk and EYE_LOOKUP.json, never the original published Eye receipt.

At most two native single-thread workers run at once, with an asynchronous waiting controller. Generation, compilation and workers are sequenced. All task/cache/compiler writes are repository-local. Bulk hashes and sizes are in GENERATED_MANIFEST.json; executables and plant packets are ignored.
''')
    M.checkpoint('closeout_documents_complete')
    print(json.dumps(dict(report='notes/MATCHED_DOSE_RATIOS_20261029.md',main=len(main['cells']),compatible=len(eye['compatible_cells']),pending_folded=len(pending))))
if __name__=='__main__':main()
