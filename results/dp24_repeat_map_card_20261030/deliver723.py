"""Compact delivery only; scientific consumers are sealed before main."""
from common723 import *
import sys,platform,subprocess,collections,shutil,re
def pct(x):return 'undefined' if x is None else f'{100*x:.5g}%'
def run():
    clock('delivery_before',True);z=load(D/'SUMMARY.json' if (D/'SUMMARY.json').exists() else G/'main/report/SUMMARY.json');counts=load(D/'MAIN_COUNTS.json');pairs=load(D/'MAIN_PAIRED.json');boot=load(G/'main/BOOTSTRAP.json');validation=load(D/'VALIDATION.json');pilot=load(D/'PILOT.json');runtime=load(D/'RUNTIME_GATE.json');sensitivity=load(D/'SENSITIVITY.json');allocation=load(D/'ALLOCATION.json')
    if (D/'__pycache__').exists():
        cache=G/'cache/initial_pycache';cache.parent.mkdir(exist_ok=True);shutil.move(str(D/'__pycache__'),cache)
        save(D/'CACHE_HOUSEKEEPING.json',dict(reason='The first two preparation Python invocations lacked PYTHONDONTWRITEBYTECODE and created task-local bytecode outside generated. The owned cache was moved intact into ignored generated/cache; all later commands disable bytecode.',destination=str(cache)))
    # Reconcile allocation metadata, successful source histories and actual read
    # closure without reading any unlisted input or historical target array.
    allcounts=counts['all'];sourceattempts=collections.Counter();nullattempts=[];sourcehashes={};protoby={};roles=collections.Counter();rejections=collections.Counter();corelegal=True
    for p in rows(G/'main/packets.jsonl'):
        roles[p['id']]+=1
        if p.get('FAIL'):continue
        if p['id'].endswith('_NULL'):nullattempts.extend(p['null_receipt']['attempts']);continue
        if p['id']=='DP24':
            r=p['source_receipt'];sourceattempts[r['structural_attempts']]+=1;rejections.update(r['rejections']);sourcehashes[p['block']]=p['source_hash'];protoby[p['block']]=p['prototype_hash']
        else:assert sourcehashes[p['block']]==p['source_hash']
    io=load(G/'main/packets.jsonl.IO.json');closure=[pin(p) for p in io['files']];assert all(str(G) in x['path'] for x in closure)
    save(D/'ACTUAL_INPUT_CLOSURE.json',dict(files=closure,source_factory_only=True,no_producer_measurement_calls=True,source_histories=dict(sorted(sourceattempts.items())),source_rejections=dict(rejections),null_max_residual_attempts=max(nullattempts,default=None),null_residual_draws=len(nullattempts),actual_roles=dict(roles),common_plaintext_verified_blocks=len(sourcehashes)))
    # Committed summary remains below the artifact budget. Full uncertainty and
    # canonical reconstruction objects are retained under ignored generated/.
    fields=[]
    for arm in ORDER:
        x=allcounts[arm];e=x['events'];fields.append('|'+ '|'.join(map(str,[arm,x['allocated'],x['completed'],e['J5']['count'],e['C5']['count'],e['Q']['count'],e['E']['count'],e['E_late']['count'],' / '.join(f'{v:.8g}' for v in e['E']['exact95']) if e['E']['exact95'] else 'undefined']))+'|')
    table='\n'.join(['|Arm|Allocated|Completed|J5|C5|Q|E|E & E8≤.227|E exact95 (probability)|','|---|---:|---:|---:|---:|---:|---:|---:|---|',*fields])
    card=[]
    for scope in ('all','en','fi'):
        for arm in ORDER:
            x=z['scopes'][scope][arm];d=x['depth'];bad=','.join(d['outliers']) or 'none';card.append(f"|{scope}|{arm}|{d['n_reference']}|{d['count']}|{d['p']}|{bad}|")
    cardtable='\n'.join(['|Scope|Arm|Own C5 n|Outside H features|Frozen depth rank p|Outside features|','|---|---|---:|---:|---:|---|',*card])
    contrast=[]
    for label in ('DP24_vs_K0','DP24_vs_DP24_NULL','K0_vs_K0_NULL'):
        for event in ('C5','Q','E'):
            x=pairs['paired']['all'][label][event];b=boot['paired']['all'][label][event];contrast.append(f"|{label}|{event}|{x['allocated']}|{x['states_00_01_10_11']}|{x['difference']}|{b['pointwise95']}|{x['p_one_sided']}|")
    contrasttable='\n'.join(['|Comparison|Event|Paired support|00/01/10/11|Difference|Block bootstrap pointwise95|One-sided exact p|','|---|---|---:|---|---:|---|---:|',*contrast])
    dist=[]
    for arm in ORDER:
        x=z['scopes']['all'][arm]
        for condition in ('overall','corners'):
            vals=[]
            for f in ('R','J','M','S2','E8'):
                q=x['features'][f][condition];vals.append(f"{q['q025']}/{q['median']}/{q['q975']} (defined {q['defined']}/{q['n']})")
            dist.append('|'+ '|'.join([arm,condition,*vals])+'|')
    disttable='\n'.join(['|Arm|Condition|R 2.5/50/97.5%|J|M|S2|E8|','|---|---|---|---|---|---|---|',*dist])
    deletion=[]
    for label,p in pairs['single_prototype_deletions'].items():
        x=p['DP24_vs_K0']['E'];b=boot['paired']['delete:'+label]['DP24_vs_K0']['E'];deletion.append(f"|{label}|{x['allocated']}|{x['states_00_01_10_11']}|{x['difference']}|{b['pointwise95']}|{x['p_one_sided']}|")
    deletetable='\n'.join(['|Deleted language/prototype|Retained blocks|E 00/01/10/11|DP−K E difference|Pointwise95|Exact p|','|---|---:|---|---:|---|---:|',*deletion])
    thin=[]
    for scope,arms in z['scopes'].items():
        if scope.startswith('book:') or scope.startswith('prototype:'):
            for arm,x in arms.items():
                if x['corners']<10:thin.append(dict(scope=scope,arm=arm,corners=x['corners'],depth=x['depth']['p']))
    save(D/'THIN_STRATA.json',thin)
    report=f'''# DP24 combined repeat map and frozen held-out card — step 723

**COMPLETE_DESCRIPTIVE. No unknown readable text appeared or was sought.** This is the queued fresh DP24 measurement, with no Eye array open/hash, key fitting, solver, calibration change, recovery gate attempt, weight assignment or historical verdict revision. DP24's fixed-route class projection and the literal DICE24 parity-lock exclusion remain as previously proved.

DP24 has more C5 corners than K0 but reaches the repeat-map point much less often under this fixed prior. The combined E counts remain rare, and the exposed H placement differs substantially by language; neither result establishes a family verdict.

Start **{START.isoformat()}**; four-hour measured-awake cap, 1,500-second delivery reserve. UTC elapsed is charged conservatively on the owner-described never-sleeping Mac. One worker process/numerical thread; absolute authorized Python. Only this clone's step723 files were written. The full allocation, source prior, prototypes, null support, targets, success definitions and analysis consumers were sealed before main.

## Provenance, model and frozen allocation

[Authentication](../results/dp24_repeat_map_card_20261030/AUTHENTICATION.json) checks662's named completed implementation and public prototype file against its pre-main seal, the nine public-book bytes against its source manifest, and named632/644 spent packets against644's authentication/bulk manifests. The entire prototype file is preserved byte-for-byte in ignored runtime storage; all eight DP24 prototypes are used, four EN27 and four FI30. [Model controls](../results/dp24_repeat_map_card_20261030/MODEL_CONTROLS.json) independently check identity resets, associative Latin multiplication tables, route sizes8/8/8/3 or9/9/9/3, distinct readers, nonidentity updates and the exact routed-voice no-double guards. K0 has its own legal key, with a common actual plaintext/source block; its allocation prototype tag is not a shared DP24 key.

The source is unchanged662 TB3/A+BE3 with its exact nine books and one-position within-language book rotation. Fresh source edits and DP24 labels use namespace723000000; fresh trial IDs feed the inherited legal core/K0 key law. Main has4,096 paired blocks,2,048/language, all book/prototype cells populated and within-language book/prototype quotas balanced to at most1. A deterministic pre-outcome largest-remainder/hash rule selects1,024 common null-support blocks,512/language. Each selected original has its own protected-block null. Pilot, main, audit and seed-rebuild IDs are recorded in [allocation](../results/dp24_repeat_map_card_20261030/ALLOCATION.json) and [audit IDs](../results/dp24_repeat_map_card_20261030/AUDIT_IDS.json). The16 slow-audit blocks are distinct, cover all nine books and all eight prototypes, and lie in null support; eight separate balanced seed-rebuild blocks are disjoint from those16.

The source export adapter exposes the unmodified source factory without invoking historical packet measurements. Canonical passage discovery is copied by exact662 pin: **shared ancestry is disclosed**. The positional union-find, separate BFS, raw lag/opportunity counters, structural floors and both H implementations are task-owned, without producer measurement imports. [Actual input closure](../results/dp24_repeat_map_card_20261030/ACTUAL_INPUT_CLOSURE.json) pins every runtime read and records source rejections and residual-null attempts. Discovery independence is claimed only on the audited objects.

R is the sum of NONTRIVIAL passage-position component sizes; J counts those components; M=R−J. Singleton, opening, repeated-label and self-window joins are excluded. These names differ from662's rank/pair-count/largest-class fields. Only661's committed TARGET_RECOUNT point **T=(363,111,252)** is used. Q requires all three coordinates at leastT. J5 uses18/13/69/119/25 with known closure and zero triangle conflict. C5 adds zero doubles,45≤S2≤95 and positive actual opportunity denominators with144×early_hits≤6×early_opportunities and144×next_hits≥8×next_opportunities. E=Q∩C5. Offset is report-only. E∩{{E8≤.227}} is separate. [Protocol](../results/dp24_repeat_map_card_20261030/PROTOCOL_723.json).

## Controls, chronology, sensitivity and runtime

Core controls cover1,024 exhaustive five-node graphs; hand partitions distinguish component count, pair count and rank, including overlaps, unequal bodies, excluded singletons/openings/labels/self joins. Literal histogram/triangle/lag fixtures cover the16 H features and all floor, Q/C5, lag, ratio, missingness/infinity and nearest-rank endpoints. The actual4,096-block serialized JSON/Markdown pipeline covers all paired states and ties, unequal cell weights, empty strata, missing/capped roles and language/book/prototype selections. Actual executable reducer/join/selector/report/resampling source mutations are rejected on immutable inputs. Every control table and the2,000-draw full-allocation rehearsal is independently reconstructed. [Core controls](../results/dp24_repeat_map_card_20261030/CONTROLS_CORE.json), [pipeline controls](../results/dp24_repeat_map_card_20261030/PIPELINE_CONTROLS.json).

One harness repair was needed: the initial positive lag fixture had equal middle/late counts, making the late-bin mutation ineffective. Its failed traceback remains in generated/pipeline_controls; separately specified unequal-tail and late-first-event fixtures were added, and the entire pipeline harness reran before main. A separate pilot-allocation metadata bug was fixed once: the first16 FI blocks covered4/6 FI books. All32 initial excluded blocks and their outputs/timing are retained uncredited; a fresh723110000+32-block pilot covers every book/prototype. Main allocation never changed, and no natural count selected, stopped, resized or replaced a main block. Legal-key checks were added before main and the corrected pilot's complete physical checks/timing were rerun. Repairs are timestamped, never backdated. [Pilot repair](../results/dp24_repeat_map_card_20261030/PILOT_ALLOCATION_REPAIR.json).

The spent H instrument independently recomputes all16 H features on108 named632 corner packets and reproduces644's full depth counts: R-size5/90, K-power11/18, K-size0/18, R-power63/90. **PASS**, with no tuning or replacement depth. [Instrument](../results/dp24_repeat_map_card_20261030/H_INSTRUMENT.json).

The planned-size sensitivity consumer runs2,000 serialized4,096-block allocations at each prescribed law. At(DP-only,K-only,both)=(.01,.001,0), detection is{sensitivity['contrast']['detected']}/2000, exact95%{sensitivity['contrast']['exact95']}, exceeding the required lower bound. At(.0055,.0055,0), false alarms are{sensitivity['symmetric']['detected']}/2000, exact95%{sensitivity['symmetric']['exact95']}. Every expanded row uses the real selector and legal R/J/M inequalities. This validates only that deliberately planted surrogate contrast, not natural DP24, rates near.001, language/prototype rare events or H power. [Sensitivity](../results/dp24_repeat_map_card_20261030/SENSITIVITY.json).

The complete credited32-block/128-object pilot took{pilot['total_seconds']:.3f}s. It includes all physical and null checks, both graph/raw routes,128 slow discoveries/floor/H audits,32 seed-rebuilt objects, independent reports and2,000 resamples. The full-size2,000-draw paired bootstrap rehearsal was measured separately. The final remaining-work forecast was{runtime['remaining_forecast_seconds']:.3f}s; doubled plus1,500s reserve={runtime['doubled_plus_reserve']:.3f}s, below{runtime['remaining_seconds']:.3f}s available. No allocation shrink occurred. [Runtime](../results/dp24_repeat_map_card_20261030/RUNTIME_GATE.json), [clock](../results/dp24_repeat_map_card_20261030/CLOCK.jsonl).

## Fresh cohort results

{table}

All allocated roles completed; undefined event rows and capped nulls are zero. The exact intervals use two-sided Clopper–Pearson, a binomial reference calculation rather than proof of iid/common rates across fixed books and prototypes; stratified block resampling separately preserves the allocation. A zero E is a rate bound, not impossibility. Every stratum retains allocated/completed/undefined denominators and worst-completion bounds in the canonical summary.

{contrasttable}

Null contrasts use only the actual1,024 common-support blocks; the4,096-block DP24/K0 comparison is separate. Historical661/680 rates are context only and never paired here. Significance or nonsignificance is not a new branch, a family likelihood, equivalence or model exclusion.

{disttable}

[Complete event/paired tables](../results/dp24_repeat_map_card_20261030/TABLES.md) give pooled, language, book, prototype and all eight single-prototype-deletion results. [Feature distributions](../results/dp24_repeat_map_card_20261030/FEATURES.md) retain every R/J/M,S2,E8 and H distribution overall and within each arm's own C5 corners, with nearest-rank pointwise bands and missing/infinite denominators.

## Frozen held-out card placement

H uses644's EXACT16 feature order and its published constants byte-preserved in PUBLISHED_H.json: flatness,b,bc,T_b,T_bc,EW_raw,EW_b,EW_bc,C6,F_early,F_late,slope,E8,P8,first_event_H,rise. Opening and canonical-passage masks, pair-bin6806, tied midranks and lag/hazard formulas are unchanged. Positive/zero retains INF;0/0 is missing. Nearest-rank central95% bands include equality; missing targets count outside, absent reference bands do not reject finite targets. Outside-feature count is calibrated against leave-one-out corner counts with the frozen upper mid-tail rank. No644 R63/K0 verdict labels, thresholds for family weights or weight rules are transferred.

{cardtable}

All16 individual target bands/midranks appear for every scope in FEATURES.md and SUMMARY.json. This is an **exposed, conditional reference placement**, not fresh target validation. E8 and rise remain partly constrained by corner selection. A depth rank is an empirical discrete reference rank, not a probability that DP24 generated the Eyes.

## Conditional uncertainty, deletions and thin tails

Two thousand whole-source-block resamples preserve the fixed language/book/prototype quotas and carry every available role together. Pointwise event-rate, paired-contrast and finite-feature-mean intervals are retained in generated/main/BOOTSTRAP.json. The same2,000 allocations are independently regenerated and reduced from saved rows, with canonical equality. Raw distribution bands retain INF; bootstrap finite means explicitly exclude INF and report undefined resamples. This estimates uncertainty under the fixed books/prototypes/source law, not a population of prototypes or unseen books. Corner-conditioned means and bands use each arm's own corners, not common-corner selection.

{deletetable}

Every one of the eight language-specific prototype deletions is reported, with no subset search. All descriptive event and H/depth summaries and bootstrap intervals are also provided for these deletions. There are{len(thin)} book/prototype arm strata with fewer than10 corners, including empty strata where applicable. [Thin-stratum denominators](../results/dp24_repeat_map_card_20261030/THIN_STRATA.json). A handful of corners cannot establish population admission/exclusion, and n=0 features/depths are undefined. Rare E contrasts can remain imprecise even when the broader C5 contrast is measurable.

## Independent validation and delivery

Every{validation['physical']['originals']:,} successful original is independently physically re-encrypted and decoded, {validation['physical']['original_characters_each_direction']:,} characters each direction. Every{validation['physical']['nulls']:,} generated null independently passes opening/fork, protected common-label block, per-body histogram and zero-double checks; no null is claimed to be a parent-key encryption. All64 packets in16 preselected balanced null-support blocks pass independent slow canonical discovery, floor counters, graph/raw routes and all16 H features. Eight distinct balanced blocks truly regenerate from original seeds in empty owned storage:32 full source/key/prototype/ciphertext/map objects agree exactly. Separate column-first consumers reconstruct every summary, H placement/depth, deletion, bootstrap and canonical JSON/Markdown from saved own rows. No primitive discrepancies occurred. [Validation](../results/dp24_repeat_map_card_20261030/VALIDATION.json).

Bulk is ignored under generated/. [SHA-256/size manifest](../results/dp24_repeat_map_card_20261030/GENERATED_MANIFEST.json) and [exact commands](../results/dp24_repeat_map_card_20261030/REPRODUCE.md) identify every output and dependency. Shared ledgers/maps/README/AGENTS were not edited; Tier1 rows and a two-sentence handoff are solely notes/pending/step723_IDEAS_ROWS.md. No raw Eye/private fixture, external research fetch/post/contact, game/login/install, unrelated process intervention, or system/power/event-log access occurred. The98%-plus-proven-equivalence recovery gate is unchanged.

NEXT: Replicate the combined DP24 map/C5 event on newly generated, separately frozen prototypes balanced across the same books to distinguish fixed-prototype placement from a population effect.
'''
    report=report.replace('and SUMMARY.json','and generated/main/report/SUMMARY.json').replace('Every8,192 successful original is','All 8,192 successful originals are').replace('Every2,048 generated null independently passes','All 2,048 generated nulls independently pass')
    report=re.sub(r'\b(checks|unchanged|namespace|has|to|at|the|all|first|covered|fresh|on|size|power|runs|is|than|of|by|complete|plus|below|Every|All|in|same|most|No|pair-bin)(?=\d)',r'\1 ',report)
    (ROOT/'notes/DP24_REPEAT_MAP_CARD_20261030.md').write_text(report)
    dp=allcounts['DP24']['events'];k=allcounts['K0']['events'];dn=allcounts['DP24_NULL']['events'];kn=allcounts['K0_NULL']['events']
    pending=f'''|Step / Tier|Test|Result and scope|
|---|---|---|
|723 / Tier1|Fresh fixed-prototype DP24 versus K0 combined repeat-map/C5 event and exposed frozen644 H placement.|COMPLETE_DESCRIPTIVE:4096 paired blocks,8 exact662 prototypes,1024 common-support own null blocks. DP24/K0/DP-null/K-null C5={dp['C5']['count']}/{k['C5']['count']}/{dn['C5']['count']}/{kn['C5']['count']};Q={dp['Q']['count']}/{k['Q']['count']}/{dn['Q']['count']}/{kn['Q']['count']};E={dp['E']['count']}/{k['E']['count']}/{dn['E']['count']}/{kn['E']['count']}.8192 originals physically verified,2048 nulls checked,64 slow audits,32 full seed objects,independent2000-resample/report/depth rebuild. One ineffective-mutant-fixture and one pilot-book-allocation repair retained; all controls and credited pilot pass before main. No weights/Eye fit/gate credit. [Report](../DP24_REPEAT_MAP_CARD_20261030.md).|

The fresh DP24 and K0 cohorts were measured with the correct passage-position map and the frozen held-out card, preserving all eight prototypes and both legal key laws. The rare combined-event estimates and sparse corner strata remain conditional on these fixed books and prototypes; no unknown readable text appeared or family verdict was assigned.
'''
    (ROOT/'notes/pending/step723_IDEAS_ROWS.md').write_text(pending)
    reproduce='''# Exact step723 regeneration

Use `/Users/vycdev/eyeloop/venv/bin/python`, one process/thread, and the recorded dependency bytes. No historical controller is executed and no target array belongs in any command. The original fixed clock is historical; a future full generation requires a newly owner-authorized clock and namespace, preserving this frozen result.

Original commands, in order (repository root):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/setup723.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/freeze723.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/controls723.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/instrument723.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/sensitivity723.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/pipeline_controls723.py
```

The last command's original attempt failed at the ineffective late-bin mutation. Its traceback and partial outputs are retained; after the one documented fixture fix the exact rerun was:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/pipeline_controls723.py --fixture-repair-1
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/run723.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/repair_pilot723.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/run723.py pilot --allocation-repair-1
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/model_controls723.py
```

The original pilot is retained uncredited because metadata covered only7/9 books. The original pilot command no longer runs without a coverage assertion, deliberately preventing silent reuse of the bad allocation. PILOT_ALLOCATION_REPAIR.json pins both old/new allocations. The later legal-key recheck and revised full forecast are retained as PILOT_LEGAL_KEY_RECHECK.json and RUNTIME_GATE.json; the one-line physical recheck uses `run723.physical_file(G/'pilot_repair1')` and scales its measured cost by8192/64 before the doubled full forecast.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/run723.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/deliver723.py
```

Safe independent table rebuild from saved own rows, no clock/source/target access, into initially empty owned storage:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/reconstruct723.py results/dp24_repeat_map_card_20261030/generated/main/rows.jsonl results/dp24_repeat_map_card_20261030/ALLOCATION.json results/dp24_repeat_map_card_20261030/generated/later_empty_table_rebuild
```

Exact combined independent JSON/Markdown plus full2,000-draw bootstrap replay (the delivery_empty_replay destination was actually tested; choose a new empty owned name for a later run):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/dp24_repeat_map_card_20261030/replay_saved723.py --out results/dp24_repeat_map_card_20261030/generated/delivery_empty_replay
```

For independent bootstrap replay, import only common723 and reconstruct723, load the same rows/allocation, and call `independent_bootstrap(rows, allocation, owned_output, draws=2000, seed=723030001)`. Full32-object seed rebuild jobs are in generated/main/empty_seed_rebuild/jobs.json; the owned worker uses EDIT_NAMESPACE723000000 and NOITA_DATA_ROOT=generated/runtime. Its Node command is recorded by run723.py and never runs an expired historical controller. Exact pins, adapter source,8 prototype identities and nine books are in AUTHENTICATION and ACTUAL_INPUT_CLOSURE; all generated bytes/sizes are in GENERATED_MANIFEST. No external download is needed.
'''
    (D/'REPRODUCE.md').write_text(reproduce)
    # Full SUMMARY may exceed the per-file compact-artifact cap; it remains
    # exactly identified in bulk and a compact top-line card is committed.
    if (D/'SUMMARY.json').exists() and (D/'SUMMARY.json').stat().st_size>950000:
        old=pin(D/'SUMMARY.json');assert sha(D/'SUMMARY.json')==sha(G/'main/report/SUMMARY.json')
        save(D/'SUMMARY_LOCATION.json',dict(sealed_original_copy=old,canonical_identical_bulk_copy=pin(G/'main/report/SUMMARY.json'),reason='Remove only a redundant oversized delivery copy; original scientific bytes remain at the canonical generated path and its independent reconstruction. No numerical change.'))
        (D/'SUMMARY.json').unlink()
        # Note link clearly identifies the canonical ignored location.
        p=ROOT/'notes/DP24_REPEAT_MAP_CARD_20261030.md';p.write_text(p.read_text().replace('and SUMMARY.json','and generated/main/report/SUMMARY.json'))
    save(D/'DELIVERY.json',dict(status='COMPLETE_DESCRIPTIVE',python=sys.version,platform=platform.platform(),owned_files_only=True,unknown_readable_text=False,weights={},source_blocks=4096,prototypes=8,main_roles=dict(roles),validation=validation['status'],started_utc=START.isoformat(),delivered_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    clock('delivery_checkpoint',True)
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    save(D/'GENERATED_MANIFEST.json',dict(files=manifest,count=len(manifest),bytes=sum(x['bytes'] for x in manifest),all_bulk_repository_local=True))
if __name__=='__main__':run()
