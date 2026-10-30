"""Compact reports, authenticated bulk manifest and lane1 ledger upkeep."""
import hashlib
import json
import re
import time
from pathlib import Path
import common425 as c
c.install()
from solver270 import legal,physical

NOTE='CIPHERTEXT_ONLY_N11_V4_20261030.md'
NEXT='Build exact source-support pruning inside N11 v4 search, with exhaustive tiny weighted-posterior controls.'

def read(name):return json.loads((c.ROOT/name).read_text())

def audit():
    c.clock('final_audit_before')
    for row in read('SOURCE_MANIFEST.json')['rows']:
        assert c.digest(Path(row['path']))==row['expected']
    for name,sha in read('FREEZE.json')['adapter_pins'].items():
        assert c.digest(c.ROOT/name)==sha,name
    assert c.digest(c.ROOT/'PROTOCOL.json')==read('FREEZE.json')['protocol_sha256']
    assert c.digest(c.ROOT/'BUDGET_CHOICE.json')==read('BUDGET_CHOICE_SEAL.json')['sha256']
    if (c.ROOT/'TELEMETRY_FREEZE.json').exists():
        for name,sha in read('TELEMETRY_FREEZE.json')['pins'].items():assert c.digest(c.ROOT/name)==sha
    seals=0
    for path in c.ROOT.glob('*_SEAL.json'):
        for name,sha in json.loads(path.read_text()).get('files',{}).items():
            assert c.digest(c.ROOT/name)==sha,(path,name)
            seals+=1
    planted=0
    for path in (c.ROOT/'generated/evaluator').glob('packet*.answer.json'):
        tag=int(path.name[6:-12]);packet=read(f'generated/solver/packet{tag}.input.json');answer=json.loads(path.read_text())
        p,ct,regen=c.history().make_case(packet['params']['n'],4,tag)
        assert packet==json.loads(json.dumps(dict(tag=tag,params=p,ciphertext=ct))) and answer==json.loads(json.dumps(regen))
        assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==ct
        planted+=1
    certificates=0
    for path in (c.ROOT/'generated/certificates').glob('*.json'):
        cert=json.loads(path.read_text());ct=cert['ciphertext']
        for name in ['planted','returned']:
            assert legal(cert[name]['key']) and physical(cert[name]['key'],cert[name]['plaintext'])==ct
        residual=[(b,t) for b,(x,y) in enumerate(zip(cert['planted']['plaintext'],cert['returned']['plaintext'])) for t,(v,w) in enumerate(zip(x,y)) if v!=w]
        assert [list(x) for x in residual]==cert['residual']
        certificates+=1
    c.save('AUDIT.json',dict(status='PASS',historical_pins=len(read('SOURCE_MANIFEST.json')['rows']),frozen_adapters_unchanged=True,sealed_files=seals,regenerated_plants=planted,certificates=certificates,checkpoint=c.clock('final_audit_checkpoint')))

def manifest():
    files={str(p.relative_to(c.ROOT)):dict(bytes=p.stat().st_size,sha256=c.digest(p)) for p in sorted((c.ROOT/'generated').rglob('*')) if p.is_file()}
    c.save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files.values()),files_count=len(files),ignored=True))

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(map(str,headers))+' |','|'+'|'.join('---' for _ in headers)+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])

def fmt(v):return '—' if v is None else f'{v:,.3g}'

def report():
    reg=read('REGRESSION.json');pilot=read('PILOT.json');dev=read('DEVELOPMENT.json');rung=read('RUNG.json');sc=read('SCALING.json');choice=read('BUDGET_CHOICE.json');clock=c.clock('documentation_checkpoint')
    fits=sc['fits']['endpoint_tests'];expo=fits['exponential'];power=fits['power']
    pilot_rows=[]
    for row in pilot['rows']:
        native=row['native_runs'];found=sum(x['classes']>0 for x in native);planted=None if row['is_null'] else sum(bool(x['planted_class_discovered']) for x in native)
        pilot_rows.append([row['tag'],row['arm'],'null' if row['is_null'] else 'plant',','.join(str(x['classes'])+('*' if x['classes']==0 and x['stats'] is None else '') for x in native),planted,row['pipeline_completed'],row.get('distance'),row.get('miss_cause','—')])
    devrows=[[r['tag'],r['pipeline_completed'],r['distance'],f"{r['accuracy']:.6%}",r['exact_reencryption'],r['residual_equivalence_certified'],r['miss_cause'] or '—'] for r in dev.get('rows',[])]
    costs=[]
    for row in sc['rows']:
        if row['rep']!=0 or row['arm']!='B1':continue
        event=row['first_event'];censored=event['event']=='right_censored'
        costs.append([row['N'],row['tag'],('>' if censored else '')+fmt(event.get('draws')),('>' if censored else '')+fmt(event.get('endpoint_tests')),fmt(event.get('seconds')),row['planted_class_discovered'],row['classes']])
    fraction_rows=[[r['N'],r['arm'],f"{r['planted_class_first_seeds']}/{r['first_seeds']}",f"{r['planted_class_seeds']}/{r['seeds']}"] for r in sc['fractions']]
    fitrows=[]
    for unit,models in sc['fits'].items():
        for kind,f in models.items():
            fitrows.append([unit,kind,fmt(f.get('ln_cost_at_N9')),fmt(f.get('slope')),f.get('observed'),f.get('right_censored'),fmt(f.get('AIC')),fmt(f.get('median_cost',{}).get('13')),fmt(f.get('median_cost',{}).get('17'))])
    phase_rows=[[p['tag'],p['classes'],f"{sum(r['positive_source'] for r in p['samples'])}/{len(p['samples'])}",fmt(p['linear_physical_forecast']),fmt(p['linear_source_forecast_without_memoization'])] for p in sc['phase_profile']]
    text=f'''# Ciphertext-only N11 v4 rung — step425

**Pilot {pilot['status']}; budget {choice['chosen']}; development {dev.get('successes')}/8 ({dev['status']}); fresh rung {rung['status']}.** No readable unknown text appeared. Every plaintext in this task consists of anonymous synthetic symbols. No Eye input was read, hashed or fitted, and this task earns zero owner recovery-gate credit.

Owner/orchestrator Tier1, lane1; conservative UTC start **2026-10-30T01:48:34Z**, four-hour monotonic cap. Documentation checkpoint **{clock['utc']}**, **{clock['awake_seconds']:.3f}s** elapsed. One computational worker at a time, numerical thread limits1, own-worker priority lowering attempted with sandbox-safe fallback. All retained task data, caches and bulk outputs are repository-local; lane5 bulk was read only. One failed diagnostic compiler retry did not explicitly override TMPDIR and may have used the system default temporary area; subsequent compiles use the repository-local temporary directory. No step417 research packet or run path was used; only its requested administrative handoff was folded. [Clock](../results/ciphertext_only_n11_v4_20261030/CLOCK.jsonl).

## Regression and frozen protocol

All **19/19**349 freeze entries match, including the archived executable. The unmodified source compiles locally. Packets349200003 and349200000 regenerate to their recorded input hashes and replay to the identical selected class hashes at distances **0 and9**, with physical re-encryption and residual-equivalence certificates. Stage0 took **{reg['stage_seconds']:.3f}s**. [Source pins](../results/ciphertext_only_n11_v4_20261030/SOURCE_MANIFEST.json), [regression](../results/ciphertext_only_n11_v4_20261030/REGRESSION.json).

N11 uses exactly289's `make_case(11,4,seed)` cell: **N11, alphabet4, region5, two swaps per letter, scale4, nine reset bodies**, lengths **52,56,64,52,72,64,64,64,60**, total **548** cells. Source, fork geometry, TC base/action priors, exact source marginalization, global anonymous alignment, legal positive-source98% ball selection and physical model are unchanged. Null425100002 preserves each parent body's first7 cells and samples each tail label uniformly except its predecessor, without redraw.

Protocol and source pins were frozen before pilot generation. B1 uses min2/max4 independent60s native seeds and a **240s strict whole-pipeline cap**; stop after a pooled update at bootstrap selected-ball probability≥.8. The sole alternative B2 uses120s seeds and480s whole-pipeline cap. This task explicitly tightens349's historical420s whole-pipeline allowance to240s. Native60/120s plus scoring overhead can therefore exhaust the whole-case cap before four seeds finish; an interrupted pipeline is a failure, never a completed null rejection. In fact a clean null has no positive selected ball and must run all four seeds, so four full60s runs plus nonzero overhead cannot complete inside a strict240s wall cap (likewise four120s runs inside480s). The requested timing rule therefore prevents a clean null pipeline from completing unchanged; it is not evidence that a null contains a legal message. The bootstrap remains a Float64 diagnostic around exact Fraction selection over discovered classes, not a complete posterior.

Budget choice **{choice['chosen']}** follows the predeclared rule. B1 native classes found: **{choice['primary_finds_class']}**; B2: **{choice['B2_finds_class']}**. B2's doubled conservative16-case forecast is **{choice['B2_doubled_forecast']:.0f}s**, exceeding the recorded remaining-minus-reserve allowance **{choice['remaining_minus_reserve']:.3f}s**. The choice and its hash precede every Stage2 input. [Freeze](../results/ciphertext_only_n11_v4_20261030/FREEZE.json), [protocol](../results/ciphertext_only_n11_v4_20261030/PROTOCOL.json), [choice](../results/ciphertext_only_n11_v4_20261030/BUDGET_CHOICE.json).

## Pilot

{table(['Packet','Arm','Kind','Native classes by started seed','Planted-class seeds','Pipeline complete','Selected distance','Miss'],pilot_rows)}

Pilot runtime **{pilot['stage_seconds']:.3f}s**. An asterisk marks an interrupted native seed with no complete counters. A nonempty native TSV can contain complete physical classes even when later verification/source scoring exceeds the pipeline cap. The inherited wrapper emits its seed JSON only after that later work; its initial summary therefore omitted such discoveries. A post-seal reporting adapter verifies native witnesses, restores the power accounting and preserves the initial report. The search, source, budgets, stopping and selection code remain unchanged. A NOISE label on a whole-pipeline timeout is349's conservative fallback and does **not** show sampling noise caused the miss. [Pilot](../results/ciphertext_only_n11_v4_20261030/PILOT.json), [reporting correction](../results/ciphertext_only_n11_v4_20261030/NATIVE_REPORTING_CORRECTION.json).

## Development and fresh rung

A separately controlled, pre-development I/O hook copies native stderr counters immediately after the native process returns, preserving the original subprocess result unchanged; all scientific349 modules and425 frozen adapters remain untouched. Its control and new telemetry pins precede every development input. All eight development inputs and outputs were sealed and hashed before grading. PASS requires≥7/8 at98%, exact legal physical re-encryption and a two-witness certificate for every residual difference.

{table(['Packet','Pipeline complete','Distance','Accuracy','Re-encrypt','Equivalent','Miss'],devrows) if devrows else dev.get('blocker','Not run')}

Development result **{dev.get('successes')}/8**, miss counts **{dev.get('miss_counts',{})}**. Rung **{rung['status']}**: {rung.get('blocker','See RUNG.json for the four plants and four nulls.')}. A skipped rung means plant/null counts are unmeasured, not0/4. [Development](../results/ciphertext_only_n11_v4_20261030/DEVELOPMENT.json), [rung](../results/ciphertext_only_n11_v4_20261030/RUNG.json).

## Search-cost anatomy

349's frozen source lacks first-event telemetry. A separate diagnostic build links that exact source with a clock-forwarding observer, retaining RNG, branches, action weights and state updates. The observer records counters at the end of the first successful base draw, when its complete class enters the catalogue, and stops that diagnostic replay. Negative-run draw/endpoint counters match end-of-run counters exactly; positive diagnostic witnesses physically re-encrypt. These are observational work counts, not new gate outputs. Shadow wall times include current load and observer overhead. Two pilot native totals were lost when postprocessing was killed; separately labeled matched-cap native replays supply new diagnostic counters, without replacing those original totals, discovery fractions or gate results. `>` retains right censoring; missing counters from an interrupted native run remain unavailable. [Observer control](../results/ciphertext_only_n11_v4_20261030/OBSERVER_CONTROL.json).

The table uses the first60s seed per case; the compact receipt retains every measured seed, including B2 separately.

{table(['N','Packet','Draws to first class','Endpoint tests to first class','Shadow/native censor seconds','Planted found in seed','Complete classes'],costs)}

{table(['N','Arm','Planted class: first seeds','Planted class: all completed native seeds'],fraction_rows)}

The all-seed fractions are descriptive because sequential stopping selects which later seeds run. N7/N9 are349's complete eight-case validation/development cohorts, not its selected miss study. N11 pilot/development cohorts remain separately identified in the receipt. A complete physical class may have zero source likelihood; first-class discovery cost is different from finding the planted class and selecting a98% answer.

Both fits use lognormal accelerated-cost regression, including no-class seeds as right-censored observations at their actual endpoint/draw counters. The exponential is `cost=exp(a+b*(N-9))`; the power model is `cost=exp(a)*(N/9)^b`. Only the first seed per plant enters a fit. Extrapolations are fitted median work counts, **not validated runtime forecasts or proven complexity laws**.

{table(['Cost unit','Model','a','b','Events','Censored','AIC','N13 median cost','N17 median cost'],fitrows)}

Only three sizes are available; alphabet size, action geometry, source length and packet difficulty also change. These data cannot establish a universal asymptotic law. The unchanged binary also has `MAXN=12` and supports only `m<=2`; the proportional N13/N17 cells require `m=3`. Their extrapolations are counterfactual summaries that this frozen executable cannot run. DISCOVERY means the planted class was absent from the observed native catalogue, even if other physical classes were plentiful. INFORMATION/STABLE-INFORMATION require the frozen posterior diagnostic; pipeline timeouts do not establish an information limit. No apparent speed for the first arbitrary class should be used as a forecast for recovery of the planted class.

Stage4 took **{sc['stage_seconds']:.3f}s**. Its sampled physical/source phase timings and all fit data are in [SCALING](../results/ciphertext_only_n11_v4_20261030/SCALING.json). The source-phase sample is descriptive and its linear forecast does not account for all memoization.

{table(['Packet','Native classes','Positive source among16 sampled rows','Physical replay forecast seconds','Source forecast seconds before memo savings'],phase_rows)}

**Decision: improve search and exact source-support filtering before another rung.** Seven development misses lack the planted exact class. The remaining plant did discover it, but the pipeline never reached a selection. There is no demonstrated INFORMATION or STABLE-INFORMATION miss and no evidence here that changing the source/language prior would fix recovery. In the sampled catalogues most rows have zero source probability; evaluating every complete candidate after native enumeration is already too costly for the whole-case budget. More budget alone is not supported by the poor planted-class discovery fraction or by the widely divergent extrapolations. The exponential endpoint fit has AIC{expo['AIC']:.3f} versus{power['AIC']:.3f} for power, which is descriptive preference, not validation of a complexity law. First-class draw-count fits are almost flat/decreasing while endpoint work rises sharply; raw draw counts hide the growing work per base.

## Preservation and delivery

Frozen historical and425 adapter pins, all input/output seals, regenerated plants and every emitted certificate pass the final audit. Bulk catalogues, outputs, evaluator answers, certificates and executables remain ignored with byte sizes and SHA256s in the generated manifest. The solver receives input packets only; answers are kept in a separate evaluator directory and not read until cohort output seals exist. This is dataflow withholding, not permission-isolated blinding. [Audit](../results/ciphertext_only_n11_v4_20261030/AUDIT.json), [bulk manifest](../results/ciphertext_only_n11_v4_20261030/GENERATED_MANIFEST.json), [reproduction](../results/ciphertext_only_n11_v4_20261030/REPRODUCE.md).

Lane1 folds pending administrative rows into IDEAS, updates README and rebuilds/tests the research map. No AGENTS growth, Eye/private-fixture/historical Eye-answer access, game/saves/login/download/install/contact/external research posting, other-clone write, unrelated-process intervention, persistent setting or power/event-log access occurred. No cipher SIGNAL, family exclusion, Tier2 promotion, actual-input authorization or owner-gate credit follows.

NEXT: {NEXT}
'''
    (c.REPO/'notes'/NOTE).write_text(text)

def housekeeping():
    pilot=read('PILOT.json');dev=read('DEVELOPMENT.json');sc=read('SCALING.json')
    p=c.REPO/'notes/IDEAS.md';old=p.read_text();folds=[];sections=[]
    for path in sorted((c.REPO/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=path.read_bytes();body=raw.decode();sha=hashlib.sha256(raw).hexdigest()
        # Convert pending-directory-relative report/results links to notes/.
        body=body.replace('](../../results/','](../results/')
        body=re.sub(r'\]\(\.\./(?!results/)','](',body)
        sections.append(f'\n<!-- step425 fold: {path.name}; sha256:{sha} -->\n\n'+body)
        folds.append(dict(file=path.name,sha256=sha,bytes=len(raw)))
    own=f'''## Step425 ciphertext-only N11 v4 — October30,2026

|Date / Tier / ID|Hypothesis and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier1 /425-controls|Unchanged349 source and generator must reproduce frozen N9 controls before increasing size.|PASS:19/19 pins; both packet hashes, selected class hashes and distances0/9 match; physical replay and residual certificates pass.|
|2026-10-30 / Tier1 /425-pilot|Fresh N11 scale4, nine bodies548cells; fixed60s and120s native budget arms plus unchanged270 null.|UNCLEAR: {pilot['status']}; B1 chosen by frozen rule. Native discovery and pipeline timeouts are recorded separately; no readable text.|
|2026-10-30 / Tier1 /425-dev|Eight fresh plants must reach≥7/8 certified98% before a fresh4+4 rung.|{dev['status']}: {dev.get('successes')}/8; misses {dev.get('miss_counts',{})}; rung {read('RUNG.json')['status']}. No Eye fit or owner recovery-gate credit. [Report]({NOTE}).|
|2026-10-30 / Tier1 /425-scaling|Matched60s v4 N7/N9/N11 first-seed costs; clock-only observational replay and censored exponential/power fits.|UNCLEAR: both empirical fits andN13/N17 work forecasts recorded; only3sizes and packet/source geometry changes. First arbitrary class is not planted-class recovery. [Receipts](../results/ciphertext_only_n11_v4_20261030/SCALING.json).|

NEXT: {NEXT}

'''
    summary=f'''On October 30, 2026, we tested the unchanged small-cipher solver on larger made-up messages containing 548 symbols.
The controls reproduced both earlier results exactly, and the pilot compared the two budgets fixed in advance.
The larger experiment recovered {dev.get('successes')} of eight development messages to the required accuracy, with search and pipeline failures recorded separately.
The cost comparison includes unsuccessful searches, but three sizes cannot establish a dependable rule for still larger messages.
No readable unknown text appeared, and the next task is to reduce the large catalogues while preserving the exact source probabilities.

'''
    if '## Step425 ciphertext-only N11 v4' not in old:
        p.write_text(summary+own+'## Step425 delivered administrative handoffs\n'+''.join(sections)+'\n## Previous daily summary retained\n\n'+old)
    elif sections:
        p.write_text(old+'\n## Step425 delivery-rebase handoffs\n'+''.join(sections))
    for row in folds:(c.REPO/'notes/pending'/row['file']).unlink()
    prior=read('LEDGER_FOLD.json')['rows'] if (c.ROOT/'LEDGER_FOLD.json').exists() else []
    c.save('LEDGER_FOLD.json',dict(rows=prior+folds,checkpoint=c.clock('ledger_fold_checkpoint')))
    (c.REPO/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step425](notes/{NOTE}) tested the unchanged v4 solver on fresh N11 synthetic messages after reproducing both frozen N9 controls exactly.

**{dev.get('successes')}/8** development plants met the required 98% accuracy and physical-certificate criterion; the fresh rung is **{read('RUNG.json')['status']}**. Native class discovery and whole-pipeline timeouts are recorded separately. The matched-size cost comparison includes both exponential and power fits, with explicitly tentative N13/N17 work forecasts.

The earlier [exact sampler repair](notes/EQUAL_PLAINTEXT_VALUE_V2_20261030.md) remains a pilot-stop result with no Eye bit estimate. Lane1 has folded the delivered pending research handoffs into the ledger without promoting their conclusions.

See the [ledger](notes/IDEAS.md), [research map](research-map.html) and [98% plus certified-equivalence gate](AGENTS.md). Build the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.
''')

def reproduce():
    (c.ROOT/'REPRODUCE.md').write_text('''# Reproduce step425

From the repository root, use `/Users/vycdev/eyeloop/venv/bin/python -B`.
Python3.12, NumPy, SciPy and clang++ with C++17 are sufficient; no installation or external corpus is needed.
Set all numerical thread pools to1 (common425 does this) and run one stage at a time.

1. `python -B results/ciphertext_only_n11_v4_20261030/setup425.py`
2. `python -B results/ciphertext_only_n11_v4_20261030/campaign425.py`
3. `python -B results/ciphertext_only_n11_v4_20261030/complete425.py`
4. `python -B results/ciphertext_only_n11_v4_20261030/scaling425.py`
5. `python -B results/ciphertext_only_n11_v4_20261030/finalize425.py`

For a new replay, use an isolated checkout without425 generated bulk, reset START.json to the current UTC and time.monotonic() with cap_seconds14400, step425 and lane1, and empty CLOCK.jsonl before step1; the checked-in START/CLOCK and sealed scientific receipts are historical evidence and must not be overwritten casually. Runtime-limited samplers may complete different draw counts under different machine load. The native RNG sequence and first-event work counts are reproducible for the named seeds with the same compiler/platform; complete posterior estimates are finite samples.

All349 frozen scientific modules are called in place read only, with the common425 path/clock adapter and two fail-closed shims for unused historical reporting imports. SOURCE_MANIFEST authenticates all19 frozen entries. If349 ignored bulk is absent locally, only exact named349 files in `/Users/vycdev/code/NoitaEyePuzzle-lane5` are read. No step417 research paths are used; its pending administrative row is folded as requested.

Pilot packet seeds425100000–002, development425200000–007, rung425300000–007 only after its gate; solver seeds and all caps are in PROTOCOL.json. Regression explicitly reuses349200003/349200000 and their recorded solver seeds. Scaling explicitly replays only the eight349 N7 validations and eight349 N9 development cases, under the frozen v4 kernel; B2 is kept separate.

complete425 preserves the initial Python-only reports and supplements them from sealed native TSVs. It never replaces a timed-out gate output with a partial result. Its only continuation is the already-authorized development cohort when the native pilot power criterion passed but the inherited reporting wrapper missed that fact.

observer425 is a diagnostic clock-forwarding companion to unchanged search349.cpp. It records first completed-base counters and optionally exits that own replay. Its outputs never enter solver selection or gate grading. SCALING retains right-censored failures and the exact fit data. GENERATED_MANIFEST records every ignored bulk file's size and SHA256.
''')

def main():
    audit();manifest();reproduce();report();housekeeping()
    c.save('DOCUMENTATION_CHECKPOINT.json',c.clock('documentation_and_ledger_checkpoint'))
    print(json.dumps(dict(status='COMPLETE',note=NOTE,next=NEXT)),flush=True)

if __name__=='__main__':main()
