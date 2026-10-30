"""Rebuild the report/handoff and authenticate this task's ignored outputs."""
import collections
from engine600 import *

def load(name):return json.loads((P/name).read_text())
def fmt(x):return f'{x:.8g}'
def deliver():
    clock('report_and_delivery_start')
    finite=load('CONTROL_FINITE.json');analytic=load('CONTROL_ANALYTIC.json');direct=load('CONTROL_DIRECT.json');physical=load('CONTROL_INDEPENDENT_KEYS.json')
    verdict=load('VERDICT.json');replay=load('REPLAY.json')
    assert verdict['verdict']=='FAILED_CONTROL' and physical['pass_control'] is False
    compact=[]
    for name in ('LF4','CG8'):
        s=finite[name]['smc'];compact.append(dict(control='finite_'+name,expected=s['expected'],mean=s['mean'],se=s['inner_standard_error'],pass_control=s['pass_control']))
    for name,x in analytic.items():
        if name!='pass_control':compact.append(dict(control='analytic_'+name,expected=x['expected'],mean=x['mean'],se=x['inner_standard_error'],pass_control=x['pass_control']))
    for name,x in direct.items():
        if name!='pass_control':compact.append(dict(control='direct_'+name,mean=x['smc_mean'],direct_hits=x['direct_hits'],direct_n=x['direct_n'],pass_control=x['pass_control']))
    compact.append(dict(control='physical_independent_K0_T1',mean=physical['mean'],iid_expected=physical['expected_iid'],extinct=32,systems=32,pass_control=False))
    save(P/'CONTROL_TABLE.json',compact)
    finite_lines=[]
    for name in ('LF4','CG8'):
        s=finite[name]['smc'];finite_lines.append(f"|{name}|{fmt(s['expected'])}|{fmt(s['mean'])}|{fmt(s['inner_standard_error'])}|PASS|")
    analytic_lines=[]
    for name,x in analytic.items():
        if name=='pass_control':continue
        analytic_lines.append(f"|{name}|{math.log10(x['expected']):.6f}|{math.log10(x['mean']):.6f}|{x['ratio']:.6f}|PASS|")
    direct_lines=[]
    for name,x in direct.items():
        if name=='pass_control':continue
        direct_lines.append(f"|{name}|{x['direct_hits']}/{x['direct_n']}|{x['smc_mean']:.6%}|[{x['historical_expanded_band'][0]:.6%}, {x['historical_expanded_band'][1]:.6%}]|PASS|")
    note=f'''# Mask rare-event likelihood — step 600, October 30, 2026

**FAILED_CONTROL. No readable unknown text appeared or was sought.** The frozen independent physical-key T1 control had **32/32 extinct SMC systems**, each with 4,096 particles. Its estimated mean is 0; the specified iid benchmark is **2.1818392473424674e−33**, log10 **−32.661177**. Zero has no finite log10 and fails the required 0.5-decade agreement. The binding control rule therefore prohibits the power pilot and every family cell. No likelihood ratio, family probability, evidence weight, cipher exclusion, SIGNAL, or recovery-gate credit is claimed.

This is a completed control-gated stop, not a missing implementation, timeout, or external-data failure. All nine pinned books were available in the main checkout and authenticated. The fixed-effort estimator, all automata, source, paired-key factory, independent encoder, serialized finalizer, pilot gates, main runner and replay were implemented. The source-rate controls passed, so this is **not** the specified order-3 source-effect stop. No scientific control threshold, particle allocation or source law was changed after seeing this failure; no fix-and-rerun exception was invoked.

## Frozen model and theory

Start **2026-10-30T08:27:52Z**; protocol and theory sealed **2026-10-30T08:33:11.970198Z** before any sampling. Theory used 319.97 seconds of the 2,700-second cap. The final binding control finished 08:39:55.791931Z, 403.82 seconds after freezing, within the 3,600-second control cap. Validation finished 08:42:00.134684Z. CLOCK records stage boundaries and the conservative UTC elapsed charge on the owner-described never-sleeping Mac; the whole run remains inside the 14,400-second awake cap. One computational worker, numerical pools of one, own-process priority reduced by 10, and absolute `/Users/vycdev/eyeloop/venv/bin/python` were used. Node ran serially only for reference replay; no helper remains.

Outer units are a fresh key and a 24-letter same-book opening. The main source would use all nine books round-robin within language with paired openings and core keys across families. Continuations follow the empirical order-3 character model of that book, backing off for unseen contexts and for a forced-unequal distribution with zero allowed mass. Shared ticks copy the left token; edited ticks sample the right context conditional on inequality. S1 edits four, shares four, edits four, shares 13. S2 starts edited, ends an edit with probability 1/3 and starts an edit from shared with probability 1/12. The report-only 1/6 and 1/24 sensitivities were not run after the stop.

T1 is the exact 25-tick ciphertext pattern 4≠4=4≠13= from the fork. T2 is the primary union: unequal burst 1–6, equal gap 1–8, unequal burst 1–6, then 13 equal ticks, accepting by tick 33. T3 asks for 18 equal positions among lags 1–32. Same-key identical opening states and injective banks guarantee the first forced edit emits the fork in all three main families. The independent-key control does not have this guarantee; it applies the first unequal potential too. Its unconditioned iid benchmark differs by only 82/83 from the supplied conditional-fork benchmark, immaterial to the complete extinction.

For E=DΔ, an update gives Δ′=U_a⁻¹ΔU_b. Common committed actions conjugate the difference and preserve cycle type and moved-set size. K0 has an inactive guard under its accepted CORE8 law; its exact common-tick equality probability is the source-weighted reader mass outside the current moved set. LF4 needs three common inputs to align histories; QT needs three to flush its queue. The latter families retain the physical transient guard, so their exact equality predicate also carries both raw readers and previous faces. There is no exact family probability depending only on moved-set cardinality. Under iid uniform 83-site readers, the reference 13-run probability is (1−m/83)^13. A different CORE8/TC6 committed action can change support by at most 32/24 sites respectively, can cancel, and need not do so; four edited ticks can already spread disagreement over the full deck. Hence S1 plaintext alignment does not enforce the ciphertext mask. [THEORY.md](../results/mask_rare_event_likelihood_20261030/THEORY.md) gives the per-tick formula.

## Completed controls

Finite cases use exact integer transfer arithmetic and 16 independent 4,096-particle systems. Both the factor of 1.2 and three-inner-standard-error tests pass. The 319 and 327 N6 headlines are **the same numerical fixture**, not two independent validations.

|Finite control|Exact probability|SMC mean|Inner SE of mean|Result|
|---|---:|---:|---:|---|
{chr(10).join(finite_lines)}

The N6 exact numerator/denominator is 916259635200/562949953421312. The N9/A4 CG8 exact reduced fraction is 23152974019/68719476736. The finite source conventions, guard and emission-before-update semantics are explicit in `controls600.py`; neither finite probability is presented as an N83 natural-source prediction.

Analytic controls use 16 independent 16,384-particle systems and exact known probabilities. They pass both numerical tests, including a tail below 1e−15. With iid state-independent readers, resampling leaves their law unchanged; the binomial survival-fraction product is exactly the same fixed-effort normalizing-constant estimator. The independent uniform key-stream control passes, while the physical persistent-key version below fails.

|Analytic control|Exact log10P|Estimated log10P|Mean/exact|Result|
|---|---:|---:|---:|---|
{chr(10).join(analytic_lines)}

The independently written face-to-location encoder matches the pull-deck implementation for **1,023 binary words of lengths 0–9 / 8,194 characters per family** at a specified N7 toy key. This exhausts words for those keys, not the complete N7 key space. Each family also matches its copied reference byte for byte over **10,000 full-size steps**, with independent decode and **zero doubles**; K0/LF4 additionally match the copied 570 engine. This validates 30,000 full-size reference steps, with no main-family cell generated.

Reachable-rate controls compare order-3 continuation against both the historical exact 95% interval expanded multiplicatively by 1.25 and a fresh direct interval with the same expansion. All pass:

|Control|Fresh direct hits|SMC mean|Expanded historical band|Result|
|---|---:|---:|---:|---|
{chr(10).join(direct_lines)}

K0 uses 16 outer keys per language, two independent 4,096-particle systems each; its 512 direct pairs per language use fresh keys and independent paths. LF4 uses 32 outer keys/two systems each and 2,000 fresh direct pairs. The LF4 control is **CORE8**, matching 378’s 469/2000 k2/any13 definition, not the TC6 main arm. Its two uniformly chosen edit positions can fall after a predivergence 13-run; this is not a return13 statistic. It uses the two historical books; K0 uses all nine. Edits match the historical single-character replacement laws for this control only; main S1/S2 would use the frozen contextual unequal coupling.

The actual disk finalizer processed **768 serialized rows for each of seven verdict branches** (5,376 rows), producing the correct decision and weights in every case. It rejects missing replicate, duplicate and invalid-estimate mutations. The production failed-control finalizer also accepts the correctly empty family-row stream and emits an empty table, empty ratios and no weights. No arithmetic fixture is claimed as a physical carrier or power result.

## Binding failure and unavailable results

The independent physical-key control uses 16 fresh outer units, two independent 4,096-particle systems each, source S1 and two independent K0 keys. All 32 estimate 0. **29 extinctions occur in the first four-equality gap** (zero-based ticks 5:3, 6:16, 7:10); **three occur in the final 13-run** (ticks 14:2, 15:1). Thus most observed loss occurs before a complete gap, while no physical control survives the full run. Finite pre-extinction stage bits are retained in the raw rows; extinction has infinite total conditioning cost and is not replaced by a finite pseudocount.

This failure is compatible with particle genealogical depletion under a sparse context model or with key/source heterogeneity; the run does not distinguish those explanations. Passing iid deep tails establishes arithmetic correctness for independent innovations, not power for persistent physical machines. The physical reference is an approximate iid benchmark, not an exact theorem for the declared source. Calling the result FAILED_CONTROL enforces the task’s requested acceptance rule; it does not prove a defective encoder or a zero physical event probability. The 8-unit replay reproduces the extinction trajectories exactly.

|Family|T1/S1 EN,FI|T1/S2 EN,FI|T2/S2 EN,FI|T3/S2 EN,FI|
|---|---|---|---|---|
|K0|not run|not run|not run|not run|
|LF4-TC6|not run|not run|not run|not run|
|QT_TC6_3|not run|not run|not run|not run|

For all 24 family/language/cell combinations, log10 mean, 95% key-bootstrap interval, median-unit log10, extinction count, top-three share, stage cost and survivor mechanism are **unmeasured**, not zero. No family T2 survivors exist to classify as reader avoidance or state merger. Pilot gates (a) replicate agreement, (b) extinction, (c) ratio precision/planted direction and (d) runtime are all **NOT_ASSESSED_BINDING_CONTROL_STOP**. No outer-unit or particle requirement for those unrun gates can be estimated from this control alone. Extinction of correlated SMC genealogies supplies no nontrivial distribution-free upper probability bound: the exact information bound remains 0≤P≤1. No bootstrap interval or likelihood ratio is fabricated from these zeros.

## Validation and delivery

An initially empty task-owned directory replays **eight completed control outer units / 16 inner systems**. Full scientific rows, including survival fractions and extinction tick, compare as canonical JSON after excluding measured runtime. Finite, analytic and all finalizer tables are rebuilt with unchanged seeds and compare canonically. Direct SMC means are separately reduced from serialized compact rows; the actual empty family table and failed-control decision rebuild exactly. The requested 8-unit replay across main families/cells is prohibited by the binding control stop and is explicitly marked unavailable.

Receipts: [protocol](../results/mask_rare_event_likelihood_20261030/PROTOCOL.json), [protocol seal](../results/mask_rare_event_likelihood_20261030/PROTOCOL_SEAL.json), [input/reference pins](../results/mask_rare_event_likelihood_20261030/INPUTS.json), [book audit](../results/mask_rare_event_likelihood_20261030/BOOK_AUDIT.json), [control table](../results/mask_rare_event_likelihood_20261030/CONTROL_TABLE.json), [independent-key failure](../results/mask_rare_event_likelihood_20261030/CONTROL_INDEPENDENT_KEYS.json), [replay](../results/mask_rare_event_likelihood_20261030/REPLAY.json), [verdict](../results/mask_rare_event_likelihood_20261030/VERDICT.json), [availability](../results/mask_rare_event_likelihood_20261030/FAMILY_AVAILABILITY.json), [bulk manifest](../results/mask_rare_event_likelihood_20261030/GENERATED_MANIFEST.json), and [regeneration](../results/mask_rare_event_likelihood_20261030/REPRODUCE.md).

Only this task’s result path, this report and its own pending handoff are changed. No shared ledger/map/README/AGENTS or other pending file is edited. No Eye body is read, hashed or fitted; only the permitted published mask and 18/32 return count motivate the targets. No private fixture, historical answer, prohibited running-step output, game/save/login, external post/contact, package install, other-process intervention, system/power setting or event log is accessed. The 98%-plus-proven-equivalence recovery gate is unchanged and untested.

NEXT: Validate conditional-reader or look-ahead particle proposals on independent physical-key deep tails, retaining exact importance weights, before retrying any family likelihood cells.
'''
    root=P.parents[1]
    (root/'notes/MASK_RARE_EVENT_LIKELIHOOD_20261030.md').write_text(note)
    pending='''# Step 600 — Tier 1 handoff

Fixed-effort sequential Monte Carlo reproduced the finite and iid deep-tail controls, and the order-3 source passed the reachable-rate checks. The binding independent physical-key control then gave 32/32 extinctions, so the pilot and all family likelihood cells were stopped without evidence weights or readable unknown text.

|ID|Tier|Idea / scope|Result|Weights|Evidence|
|---|---|---|---|---|---|
|600|1|Synthetic rare-event likelihood instrument for K0, LF4-TC6, QT_TC6_3; no Eye fit|FAILED_CONTROL: independent K0-key T1 mean 0 from 32/32 extinct 4,096-particle systems versus iid log10 P −32.661; no family P or ratio measured|none|[Report](../MASK_RARE_EVENT_LIKELIHOOD_20261030.md); [controls](../../results/mask_rare_event_likelihood_20261030/CONTROL_TABLE.json); [verdict](../../results/mask_rare_event_likelihood_20261030/VERDICT.json)|
|600a|1|Persistent-state versus iid rare-tail power qualification|Finite LF4 .001656/.001628 and CG8 .336968/.336920 pass; iid tails down to 1.8e−19 pass; physical control fails mostly in first equal gap 29/32; zero does not bound the physical probability|none|[Theory](../../results/mask_rare_event_likelihood_20261030/THEORY.md); [replay](../../results/mask_rare_event_likelihood_20261030/REPLAY.json)|

Pilot gates are unassessed; all 24 family/language/cell rows are explicitly unavailable. No “13-run unexplained” line is replaced and no recovery-gate credit is earned.

NEXT: Validate weighted conditional-reader/look-ahead proposals on independent physical-key deep tails before retrying family likelihoods.
'''
    (root/'notes/pending/step600_IDEAS_ROWS.md').write_text(pending)
    repro='''# Regeneration — step600

Run from repository root. Nine original public-book files must match BOOKS.json under `/Users/vycdev/code/NoitaEyePuzzle`. Only task-owned generated storage is written. All runs are serial; no packages are needed.

```sh
export PYTHONPYCACHEPREFIX="$PWD/results/mask_rare_event_likelihood_20261030/generated/pycache"
export TMPDIR="$PWD/results/mask_rare_event_likelihood_20261030/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py finite
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py analytic
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py finalizer
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py encoders
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py direct
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/controls600.py physical
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/validate600.py
/Users/vycdev/eyeloop/venv/bin/python results/mask_rare_event_likelihood_20261030/deliver600.py
```

For a later replay, copy the committed task tree to a fresh ignored task-local directory, or use a new empty generated/replay destination and a fresh replay-time anchor. The original START.json/CLOCK are historical receipts; the clock guard intentionally rejects execution beyond its original four-hour window. In a copied task tree, replace only START.json with the current UTC/epoch before running; preserve PROTOCOL.json and original records. A nonempty replay directory is deliberately rejected; preserve it rather than silently overwriting it. Scientific canonical comparisons omit clocks and measured runtimes. The report generator's historical clock prose records the original run.

`protocol600.py` is the original before-generation protocol writer; do not rerun it over the frozen protocol. `study600.py pilot` and `study600.py main` are implemented but refuse the present FAILED_CONTROL receipts; neither was run. Continuing requires new owner/orchestrator direction and a newly frozen instrument, not bypassing that guard.

Dependencies: Python 3.12, numpy, scipy; serial Node for copied-reference comparisons. CODE_SEAL.json authenticates code; INPUTS.json authenticates the read-only copied references. GENERATED_MANIFEST.json lists scientific bulk/log files individually and authenticates the disposable bytecode cache by aggregate size/count/Merkle-style path-size-hash digest. No ignored predecessor data is required beyond the nine pinned books.
'''
    (P/'REPRODUCE.md').write_text(repro)
    files=[];cache=[]
    for f in sorted(G.rglob('*')):
        if not f.is_file():continue
        item=dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        (cache if 'pycache' in f.parts else files).append(item)
    save(P/'GENERATED_MANIFEST.json',dict(files=files,scientific_bulk_and_logs_bytes=sum(x['bytes'] for x in files),
        bytecode_cache=dict(files=len(cache),bytes=sum(x['bytes'] for x in cache),path_size_sha256_digest=hashlib.sha256(canonical(cache).encode()).hexdigest(),disposable=True),
        regeneration='REPRODUCE.md'))
    code=[*P.glob('*.py'),*P.glob('*.cjs'),*P.glob('reference/*')]
    save(P/'CODE_SEAL.json',[dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(code) if f.is_file()])
    clock('report_and_delivery_complete',verdict=verdict['verdict'],weights={})

if __name__=='__main__':deliver()
