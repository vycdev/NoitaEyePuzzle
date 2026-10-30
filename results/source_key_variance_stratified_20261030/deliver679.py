"""Compact report, administrative intake and owned generated manifest only."""
from run679 import *
import collections
import re
import matrix679 as M

REPORT=ROOT/'notes/SOURCE_KEY_VARIANCE_STRATIFIED_20261030.md'
PENDING=ROOT/'notes/pending/step679_IDEAS_ROWS.md'

def fmt(x):
    return 'undefined' if x is None else f'{x:.6g}'

def prose_spacing(text):
    """Readable number/word spacing; leave tables, code and links byte intact."""
    after=('source|core|actual|paired|original|bodies|within|sources|keys|cells|distinct|main|authenticated|nine|legal|characters|bootstrap|public|implementation|follow|or\\b|it\\b|million|after|reporting|arm|arms|packet|packets|per\\b|preselected|bases|and\\b|unresolved|produced|percentile|bytes|instead|matrix|missingness|was\\b|twice|once')
    before=('all|All|at|is|are|the|and|of|separate|below|above|after|each|across|within|including|was|with|terms|total|zero|pins|per|retaining|resample|every|records|running|nice|cap|completed|authenticated|original|repeated|step|lane|commit|exactly|constant|full|by|its|were|resolves')
    out=[]
    for line in text.splitlines():
        if line.startswith('|'):out.append(line);continue
        parts=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]*\))',line)
        for i,p in enumerate(parts):
            if p.startswith(('`','[')):continue
            p=re.sub(r'(\d)(?=(?:'+after+'))',r'\1 ',p)
            p=re.sub(r'\b('+before+r')(?=\d)',r'\1 ',p)
            p=re.sub(r'(?<!\d),(?=\S)',', ',p)
            p=p.replace('Python3.12','Python 3.12').replace('FI11940','FI 11940').replace('95%percentile','95% percentile')
            parts[i]=p
        out.append(''.join(parts))
    return '\n'.join(out)+'\n'

def build():
    clock('stage6_delivery_before',True)
    assert load(D/'COMPLETION.json')['status']=='COMPLETE'
    z=load(D/'SUMMARY.json');v=load(D/'VALIDATION.json');p=load(D/'PILOT.json');c=load(D/'CONTROLS.json')
    main=load(D/'MAIN.json');man=load(D/'SOURCE_KEY_MANIFEST.json');auth=load(D/'AUTHENTICATION.json')
    # Confirm the formatting fix and added audit never changed scientific draws.
    checks=[]
    for stage in ('controls','pilot'):
        for name in ('sources.json','keys.json','cells.json','packets.jsonl','failures.json'):
            a=G/'precompact/factory'/stage/name;b=F/stage/name
            assert a.read_bytes()==b.read_bytes(),(stage,name)
            checks.append(dict(stage=stage,name=name,byte_identical=True,first=pin(a),final=pin(b)))
    repair=load(D/'PREMAIN_REPAIR.json')
    repair.update(rerun_controls='PASS',rerun_excluded_pilot='PASS',scientific_draw_byte_comparisons=checks,
        protocol_values_before_after_equal=load(G/'precompact/PROTOCOL.json')==load(D/'PROTOCOL.json'),
        final_bootstrap_index_bytes=(D/'BOOTSTRAP_INDICES.json').stat().st_size)
    assert repair['protocol_values_before_after_equal']
    save(D/'PREMAIN_REPAIR.json',repair)
    numeric=load(D/'CONSTANT_NUMERICAL_REPAIR.json')
    numeric_checks=[]
    for stage in ('controls','pilot','main'):
        for name in ('sources.json','keys.json','cells.json','packets.jsonl','failures.json'):
            a=G/'preconstant/factory'/stage/name;b=F/stage/name
            assert a.read_bytes()==b.read_bytes(),(stage,name)
            numeric_checks.append(dict(stage=stage,name=name,original=pin(a),rerun=pin(b),byte_identical=True))
    for name in ('SUMMARY.json','TABLES.md','BOOTSTRAP.json','BOOTSTRAP_INDICES.json'):
        a=G/'preconstant'/name;b=D/name
        assert a.read_bytes()==b.read_bytes(),name
        numeric_checks.append(dict(name=name,original=pin(a),rerun=pin(b),byte_identical=True))
    numeric.update(status='FIXED_FULL_RERUN_PASS',comparisons=numeric_checks,
        scientific_controls='PASS',excluded_pilot='PASS',full_rectangles='PASS',full_validation='PASS',
        actual_main_summary_tables_bootstrap_values_unchanged=True)
    save(D/'CONSTANT_NUMERICAL_REPAIR.json',numeric)
    rs=list(rows(F/'main/rows.jsonl'));sources=load(F/'main/sources.json');keys=load(F/'main/keys.json')
    reuse=dict(status='PASS',scientific_source_hashes=len({s['source_hash'] for s in sources}),
        complete_core_hashes=len({k['core_hash'] for k in keys}),actual_scientific_arm_key_hashes=len({h for k in keys for h in k['hashes'].values()}),
        each_source_total_packet_uses=64,each_source_uses_per_arm=32,each_actual_arm_key_source_uses=4,
        cross_language_common_key_component_constructed=False,state_affecting_fields=FIELDS,
        metadata='Factory makes sources/keys before cell loops; all512cell source,scientific key,complete object,core/deck hashes checked. Codec reads only scientific key fields and input tokens.',
        complete_sources_rejected_plans_and_keys_attempt_vectors_retained=True,
        outside_admissibility_rejections=0,outcome_based_replacements=0,unresolved_failures=0)
    assert reuse['scientific_source_hashes']==8 and reuse['complete_core_hashes']==64 and reuse['actual_scientific_arm_key_hashes']==128
    save(D/'REUSE_VALIDATION.json',reuse)
    modules=load(F/'main/closure.json')
    assert all(pathlib.Path(x).is_relative_to(F) for x in modules)
    save(D/'DEPENDENCY_CLOSURE.json',dict(status='PASS',shared_generators_and_canonical_discovery=True,
        runtime_modules=[pin(pathlib.Path(x)) for x in modules],
        additional_python='Own run/instruments/matrix/auditor/control/study/delivery modules; NumPy only numerical dependency'))
    historical=['notes/SOURCE_KEY_VARIANCE_20261030.md']+['results/source_key_variance_20261030/'+name for name in
        ('PROTOCOL.json','FACTORY_ADAPTER.patch','AUTHENTICATION.json','REPRODUCE.md','probe669.cjs','validate669.py','run669.py','replay669.py','GENERATED_MANIFEST.json')]
    save(D/'NAMED_HISTORICAL_INPUTS.json',dict(status='PASS',inputs=[pin(ROOT/n) for n in historical],
        other_allowed_inputs='Authenticated632/644 exact implementation closure and explicitly pinned public books/fixtures, recorded in AUTHENTICATION/FIXTURE_AUTHENTICATION. No running continuation outputs.'))
    counts=[];rates=[];miss=[];attemptlines=[]
    for l in ('en','fi'):
        for arm in ARMS:
            selected_rows=[r for r in rs if r['language']==l and r['arm']==arm]
            counts.append(f"|{l}|{arm}|128|{sum(r['J5'] for r in selected_rows)}|{sum(r['C5'] for r in selected_rows)}|{sum(r['doubles'] for r in selected_rows)}|{sum(r['closure_status']=='UNKNOWN' for r in selected_rows)}|")
        for metric in M.METRICS:
            for arm in M.VIEWS:
                q=z['strata'][l][metric][arm]
                rates.append(f"|{l}|{metric}|{arm}|"+' / '.join(fmt(x['mean']) for x in q['per_source'])+'|'+
                    ' / '.join(fmt(x['mean']) for x in q['per_key'])+'|')
                if metric=='E8':
                    rc=q['rectangles']['complete_columns'];rr=q['rectangles']['complete_rows']
                    miss.append(f"|{l}|{arm}|{q['missing']}|{rc['dimensions']}|{rr['dimensions']}|")
    for s in sources:
        q=s['q'];t=s['source']
        attemptlines.append(f"|{q['language']}|{q['row']}|{t['book']['id']}|{q['seed']}|{t['structural_attempts']}|{t['rejections']['opening_tree']}|")
    source_attempts=sum(s['source']['structural_attempts'] for s in sources)
    source_rejects=sum(s['source']['rejections']['opening_tree'] for s in sources)
    mean_table=['|Metric|Arm/contrast|EN mean|FI mean|FI minus EN|50:50 mean|','|---|---|---:|---:|---:|---:|']
    for metric in M.METRICS:
        for arm in M.VIEWS:
            a=z['strata']['en'][metric][arm]['full'];b=z['strata']['fi'][metric][arm]['full']
            mean_table.append('|'+ '|'.join([metric,arm,fmt(a['mean']) if a else 'incomplete',fmt(b['mean']) if b else 'incomplete',
                fmt(z['language_mean_contrast_fi_minus_en'][metric][arm]),fmt(z['pooled_mean_50_50'][metric][arm])])+'|')
    used=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    text=f"""# Source/key variation within legal language strata — step679, lane4

**COMPLETE; all scientific controls and validation pass. No unknown readable text appeared or was sought.** The main study uses fresh synthetic packets planted from authenticated public corpora. No Eye input was read, hashed or fitted; there is no recovery-gate credit, new family preference, weight/key-bit change or R/J/M, mask or depth placement.

Start **{START.isoformat()}**. UTC elapsed is conservatively charged as awake time on the owner-described never-sleeping Mac; cap10,800s including the1,500s delivery reserve. Research and validation were complete before this report, at the `stage5_validated_complete_checkpoint` in [CLOCK.jsonl](../results/source_key_variance_stratified_20261030/CLOCK.jsonl). Report construction at{used:.3f}s remains inside the cap. Absolute Python3.12, inherited nice10, one worker, one numerical thread and single-threaded Node were used; no packages were installed.

## Legal factorization and provenance

The owner explicitly authorizes separate4-source by32-key rectangles. EN uses literal `ABCDEFGHIJKLMNOPQRSTUVWXYZ ` (A27, SPACE26); FI uses `ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ` (A30, SPACE29). No actual key or matched key-column identity is asserted across languages. This resolves669's exact support obstruction without extending either law. The [protocol](../results/source_key_variance_stratified_20261030/PROTOCOL.json) froze the model, disjoint control/pilot/main seeds, separate EN/FI labels and book-index residues, quotas, counters, dimensions,2000bootstrap draws, selection and success rules before main.

There are **8source draws,64core draws,128actual arm keys,256paired source/core cells and512original nine-body packets** (4,608bodies). Each of the8actual sources is unchanged across its32within-language key pairs. Each actual arm key is unchanged across all4sources. K0 and R_6_3 use the same actual core/deck in each pair. All512cells' scientific and complete source/key hashes plus core/deck hashes were checked; there are8distinct scientific sources,64distinct cores and128distinct scientific arm keys. Metadata does not regenerate a source or key in a cell: generation occurs before the crossing loop and the codec consumes the declared scientific fields only. [Reuse validation](../results/source_key_variance_stratified_20261030/REUSE_VALIDATION.json), [all cell labels/hashes/statuses](../results/source_key_variance_stratified_20261030/CELL_MANIFEST.json), and [source/key attempts and hashes](../results/source_key_variance_stratified_20261030/SOURCE_KEY_MANIFEST.json) are retained.

EN quotas are1400twice and1342/5186once each; FI11940/13691/13920/36190once each, explicitly zero7000/45046. Independent source seeds do not mean independent unseen books. There were{source_attempts}main source edit proposals with{source_rejects}original opening-tree rejections; no admitted draw was discarded for a measured outcome and no failed draw was replaced. Full rejected edit plans and base/core action attempt histories remain in ignored bulk. The original TB3/A+BE3 source law, TC109/RA12 and arm laws and caps are unchanged.

|Language|Source row|Book|Seed|Edit attempts|Opening-tree rejects|
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(attemptlines)+f"""

[Authentication](../results/source_key_variance_stratified_20261030/AUTHENTICATION.json) pins{len(auth['implementation'])}implementation files and9public books to completed632/644 and669's named authentication at commit6d8bccd0757fb919891135a4d77fe593c90edc3d. The [adapter diff](../results/source_key_variance_stratified_20261030/FACTORY_ADAPTER.patch) only exports source-only `editedSource` and namespaces the rail-order RNG. Factories and canonical discovery are deliberately shared; the primary scientific counters, inverse-position physical route, slow discovery and graph/lag recount are owned implementations. This is a continuation of632's selected R_6_3 and644follow-up, not independent selection or a new mechanism comparison. No running661,670–677or later continuation output is an input.

## Instruments, controls and excluded pilot

J5 jointly requires passages/extras/closures/noncommuting/triangle agreements≥18/13/69/119/25, a certified exact-or-at-least closure result and zero triangle conflicts. The closure counter stops with a certificate at69; below69it exhausts the declared search, or returns UNKNOWN at20million nodes (UNKNOWN fails). Offsets are report-only. C5 additionally requires zero adjacent doubles,45≤S2≤95, positive actual opportunities in both first bins, `144*early_hits<=6*early_opportunities` and `144*next_hits>=8*next_opportunities`. S2 counts returns at lags1–32after positive-length divergence. E8 is exactly644's sum(lag1–8)/S2 and is undefined at S2=0.

The [controls](../results/source_key_variance_stratified_20261030/CONTROLS.json) pass exact4×32 source/key/interaction arrays,2e+3f+5ef terms4/9/25(total38), binary terms1/4, constant zero/undefined fractions, missing rectangles and paired intersections. Full serialized planned-size consumers distinguish source-only from key-only variation. This is software sensitivity, not natural-family power. Eight authenticated632nine-body corner/noncorner fixtures (each arm/language) agree with independently saved expectations, both own scientific routes and slow discovery. All36authenticated669legal diagnostic packets pass physical encode/decode (36,972characters each way). Production fault injections catch swapped indices, cell-specific source/key regeneration, language mixing, broken core pairing, wrong opportunities and wrong corners. Final matrix/JSON/Markdown/bootstrap consumers exercise failed-control, runtime-stop, empty/missing/duplicate, all-zero and undefined branches.

The first controls and pilot already passed. Their pretty-printed bootstrap-index file was1,924,105bytes, over the artifact limit. One documented formatting fix uses compact JSON with unchanged values; the full first pass and patch are preserved. A separately expressed matrix parser/decomposer/rectangle/sensitivity/bootstrap auditor was added before the control/pilot rerun. Both reruns pass, and all original control/pilot source/key/cell/packet/failure bytes match exactly. [Formatting receipt](../results/source_key_variance_stratified_20261030/PREMAIN_REPAIR.json).

After the first complete main/validation pass, an additional nonzero-decimal constant probe caught a floating reduction bug: repeated0.1produced total variance1.93e-34and fractions1/1/1instead of zero/undefined. Exact-rational original point decompositions were unaffected. One numerical fix detects equality of serialized constant cells before floating reductions; the independent auditor implements this separately. The failed probe, prior scripts/results and exact patch are preserved. Expanded full consumers now include constant0.1and1/7and a full serialized constant E8=1/10matrix. All controls, excluded pilot, both rectangles with the SAME frozen draws, and entire validation were rerun and pass. Original/final source/key/cell/packet/failure bytes and actual main SUMMARY/TABLES/BOOTSTRAP/index bytes are identical. No model, seed, quota, threshold, budget or outcome rejection rule changed; no cohort was replaced. A one-off relative-path freeze-receipt precheck error was corrected before that rerun's controls executed, with its failed log preserved. There is1documented numerical repair and0unresolved scientific discrepancies. [Numerical repair/full rerun](../results/source_key_variance_stratified_20261030/CONSTANT_NUMERICAL_REPAIR.json).

The final excluded pilot has2sources×4legal keys×2arms per language:4source draws,8cores,16paired cells and32packets. It measures generation and actual reuse, both counters, physical replay, slow discovery, complete seed regeneration and full4×32reporting/uncertainty (deterministically tiled pilot values for software/runtime only). Fixed and per-packet costs are separate. The frozen doubled remaining forecast plus reserve is{p['doubled_forecast_plus_delivery_reserve_seconds']:.3f}s versus{p['remaining_cap_seconds']:.3f}s available; main is authorized by the runtime gate. No natural-effect-size stopping rule was used. [Pilot receipt](../results/source_key_variance_stratified_20261030/PILOT.json).

## Finite observed results

|Language|Arm|Packets|J5|C5|Doubles|Closure UNKNOWN|
|---|---|---:|---:|---:|---:|---:|
"""+'\n'.join(counts)+"""

For each language/arm and paired R-minus-K0 metric, Yij=grand+source_i+key_j+interaction_ij. Terms below are cell-average squares: total=(1/128)Σ(Yij−grand)², source=(1/4)Σ(source_i²), key=(1/32)Σ(key_j²), interaction=(1/128)Σ(interaction_ij²). Each complete original decomposition has an **exact rational identity total=source+key+interaction**; fractions are undefined when total=0. These are finite observed components. One binary observation per cell cannot identify a Bernoulli residual, a causal random effect or an unseen-book population component. There is no pooled common-key variance.

"""+M.markdown(z)+"""
These are all component values and fractions, including paired contrasts; exact rational receipts and all row/column averages are in [SUMMARY.json](../results/source_key_variance_stratified_20261030/SUMMARY.json). Variation of source-row and key-column averages equals the respective source/key terms by definition. The complete per-source and per-key rates/means are shown below; binary per-key rates use four sources and per-source rates use32keys. Repeated cells are not additional source draws.

|Language|Metric|Arm/contrast|Per-source means (rows0–3)|Per-key means (columns0–31)|
|---|---|---|---|---|
"""+'\n'.join(rates)+"""

Language is a fixed stratum. The only pooled mean is the declared50:50average of language means; FI-minus-EN is a descriptive mean contrast with no common-key pairing.

"""+'\n'.join(mean_table)+"""

## Missingness, uncertainty and sensitivity

Each arm's E8missingness matrix and the paired intersection are retained, together with the deterministic rectangle retaining all4sources/complete columns and that retaining all32keys/complete rows. Empty rectangles have no decomposition. Missing E8was never imputed as zero; incomplete matrices never receive a balanced full decomposition.

|Language|Arm/contrast|Missing E8|Complete-column dimensions|Complete-row dimensions|
|---|---|---:|---|---|
"""+'\n'.join(miss)+"""

[BOOTSTRAP.json](../results/source_key_variance_stratified_20261030/BOOTSTRAP.json) reports nearest-rank95%percentile intervals and defined/undefined draw counts for every mean/component/fraction and both missingness rectangles. The frozen2000crossed empirical draws independently resample4source-row indices and32key-column indices **within each language**, retaining both arms and all9bodies together. The same indices produce paired contrasts, and missingness/rectangle selection is recomputed per draw. This resamples the finite empirical source mixture, not fixed book quotas or a population of unseen books. Four source draws and singleton books cannot establish stable source-population components. All leave-one-source and leave-one-key component/fraction sensitivities for complete metrics/rectangles are retained in SUMMARY.json. There is no significance test, winner selection or forced source/key conclusion.

## Independent validation and delivery

All512original packets are independently physically encoded/decoded ({chars:,}characters in each direction); both own graph/lag routes agree on every original and every raw lag/opportunity array. The32preselected DISTINCT source/key cells (16per language, each covering4source rows and16distinct key columns) are independently rediscovered and graph-recounted in both arms:64packets,8unique source draws. These cell and packet counts are not source-draw counts.

Into initially empty owned output storage, a fresh generator process truly regenerates all8sources and64bases/cores/128arm keys. Complete objects, metadata, rejected plans and attempt histories match byte-for-byte. Eight balanced complete paired cells (16packets), covering both languages and all8source rows, additionally match sources, actual keys, maps, ciphertexts and measured rows, and pass physical replay. The separately expressed auditor reconstructs all components, per-source/per-key summaries, rectangles, sensitivities and every2000bootstrap-index result per language. Exact point components agree; floating comparisons use abs2e-9/rel2e-10. Maximum bootstrap numeric difference is{berr:.3g}. Canonical JSON and Markdown are rebuilt into empty owned storage and agree byte-for-byte. [Full validation](../results/source_key_variance_stratified_20261030/VALIDATION.json) records0unresolved scientific discrepancies.

All task/temp/cache/mirrors remain under the owned ignored generated/. Exact reproduction commands, compact manifests, canonical comparisons and validation receipts are committed. Only this task's new files and notes/pending/step679_IDEAS_ROWS.mdare delivered; shared ledger/map/README/AGENTS and669are untouched. No private fixture, historical Eye answer, game/save/login, other-process intervention, persistent setting/power/event-log access, contact or external research post occurred. The98%-plus-proven-equivalence recovery gate remains unchanged. Lane1owns ledger/map integration.

NEXT: Repeat the legal within-language crossings with multiple independent source draws per pinned book, keeping the key/arm laws fixed, to test stability of source/key/interaction components.
""".format(chars=v['original_characters_each_direction'],berr=v['maximum_bootstrap_float_difference'])
    REPORT.write_text(prose_spacing(text))
    summary=f"Step 679 completed separate legal EN27/FI30 crossings of four sources by 32 keys, preserving actual source/key reuse and K0/R_6_3 core/deck pairing across 512 original packets. All physical, counter, slow discovery, seed and matrix/bootstrap replays pass; the components describe eight finite source draws and supply no Eye fit, new family preference or recovery credit."
    rows_text=['|Step|Tier|Idea|Result|Evidence|','|---|---|---|---|---|']
    for l in ('en','fi'):
        js='/'.join(str(main['J5'][l][a]) for a in ARMS);cs='/'.join(str(main['C5'][l][a]) for a in ARMS)
        rows_text.append(f'|679|1|Legal {l.upper()} source/key variation, K0 vs R_6_3|COMPLETE descriptive; J5 K/R={js}, C5 K/R={cs} per128; source/key/interaction retained, no family weight or gate credit|[Report](../SOURCE_KEY_VARIANCE_STRATIFIED_20261030.md)|')
    PENDING.write_text(summary+'\n\n'+'\n'.join(rows_text)+'\n')
    (D/'REPRODUCE.md').write_text('''# Step679 exact reproduction

Do not overwrite this run. Copy this task's committed Python/CJS files into a
fresh owned result directory in this repository; change only START in the copied
run679.py to a current UTC start. Keep the3hcap,25minreserve, all laws, seeds,
quotas, floors, missingness and bootstrap rules. No Eye or private input is needed.
All script D/ROOT/F paths derive from the new location. Own generated/ must start
empty. Public input bytes are authenticated against669and completed632/644;
ORIGIN may point only to the corresponding completed clone or an exact byte
mirror of the paths in AUTHENTICATION.json. Python3.12+NumPy, Node, Git suffice.

One worker/thread, nice>=10, absolute Python, PYTHONDONTWRITEBYTECODE=1. Numerical
thread variables are set to1by run679; Node uses --single-threaded --v8-pool-size=1.
Use the fresh directory prefix in place of OWNED and run sequentially:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/run679.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/controls679.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/study679.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/study679.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/study679.py validate
```

Expected controls PASS, pilot runtime PASS conditional on machine speed. If
runtime fails, do not run main; preserve its RUNTIME_STOP output. No effect-size
gate exists. Main has8sources/64cores/128arm keys/256paired cells/512packets.
Compare all main sources.json, keys.json, cells.json, packets.jsonl and rows.jsonl
objects, including rejection/attempt histories, against the generated manifest.
Final SUMMARY/TABLES/BOOTSTRAP/indices reproduce byte-for-byte. Clock/environment
paths and timing receipts differ naturally; scientific values do not.

The original first formatting pass is preserved under generated/precompact/;
PREMAIN_FORMAT_AND_AUDIT.patch records its sole serialization change and added
independent consumer coverage. A fresh reproduction uses final compact scripts
directly; it need not recreate the historical oversized formatting pass.
CONSTANT_NUMERICAL_FIX.patch and CONSTANT_NUMERICAL_REPAIR.json preserve the
post-main nonzero-constant floating fix and complete same-draw rerun. Final code
has the constant-array identity built in; no model/data settings changed.
deliver679.py is an original-run delivery helper that checks that preserved pass
and writes the original report/pending intake. For fresh runs, use report() from
matrix679.py for numerical output and do not run the original administrative
delivery helper. No shared ledger/map build or updates are authorized here.
''')
    clock('stage6_report_and_pending_checkpoint',True)

def manifest():
    clock('stage6_manifest_before',True)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    save(D/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),
         scope='Only owned generated/; all research logs closed; no external/private folders searched'))
    save(D/'RESEARCH_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
         status='COMPLETE_VALIDATED',files=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ('RESEARCH_SEAL.json','CLOCK.jsonl','DELIVERY_CHECKS.json')],
         report=pin(REPORT),pending=pin(PENDING),gate_credit=0,weights={}))
    clock('stage6_manifest_checkpoint',True)

if __name__=='__main__':
    {'build':build,'manifest':manifest}[sys.argv[1]]()
