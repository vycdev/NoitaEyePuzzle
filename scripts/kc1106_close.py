"""Final compact report and lane1 ledger after the conditional stages close."""
from kc1106_common import *
def main():
    clock('stage6_close_before')
    assert read(R/'RECOUNT1106.json')['status']=='PASS'
    assert read(R/'EYE_LEGALITY1106.json')['Eye_calls']==0
    powers=[]
    for K in [2,3]:
        p=R/f'POWER_K{K}_1106.json'
        if p.exists():
            z=read(p);assert z['complete'];powers+=z['rows']
    assert not any(r['powered'] for r in powers)
    # Verify the effective solver and generator still equal the preplant Git seal.
    first=subprocess.check_output(['git','log','--reverse','--format=%H','--',str((R/'POWER_FREEZE_K2_1106.json').relative_to(ROOT))],text=True).splitlines()[0]
    checks=[]
    paths=['scripts/kc1106_solver.py','scripts/kc1106_model.py','scripts/kc1106_common.py','scripts/kc1106_sources.py','scripts/kc1106_power.py']
    for p in paths:
        blob=subprocess.check_output(['git','show',first+':'+p]);assert hashlib.sha256(blob).hexdigest()==sha(ROOT/p)
        checks.append(pin(ROOT/p))
    for p in read(R/'PINS1106.json')['files']:assert sha(ROOT/p['path'])==p['sha256']
    write(R/'FROZEN_SOURCE_CHECK1106.json',dict(status='PASS',preplant_commit=first,files=checks,all_initial_pins_unchanged=True,scope='Closeout check against the actual pushed preplant source commit; no post-answer solver or source-law changes.'))
    inventory=read(G/'freshness_1106_inventory.json');protected=[]
    for row in inventory['files']:
        p=row['path'];assert not any(v in p.lower() for v in ['tolerant','m69_queue_1082','joint_long','longjob','long_job','long-job','jl964','lj1050'])
        if re.search(r'(?<!\d)(1104|1105)(?!\d)',p):
            assert re.fullmatch(r'RESERVATIONS\d+\.json',Path(p).name);protected.append(dict(path=p,lane=row['lane'],sha256=row['sha256']))
    write(R/'SAFE_METADATA_CHECK1106.json',dict(status='PASS',observations=len(inventory['files']),protected_steps_reservations_only=protected,private_fixture_or_scientific_content_read=False,ledger_handoffs='Final delivered payloads are separately authorized and recorded in LEDGER_FOLD1106.'))
    from kc1106_stage0 import fold
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    folded=fold()
    control=read(R/'CONTROLS1106.json');recount=read(R/'RECOUNT1106.json')
    plant_sat=sum(r['plants_SAT'] for r in powers);null_unsat=sum(r['nulls_UNSAT'] for r in powers);unknown=sum(r['UNKNOWN'] for r in powers)
    calls=[c for r in powers for c in r['calls'] if 'call' in c]
    plant_calls=sum(c['kind']=='plant' for c in calls);null_calls=sum(c['kind']=='null' for c in calls)
    source_failures=[f for r in powers for f in r['source_failures']]
    capcalls=[c['call'] for c in calls if c['status']=='UNKNOWN'];frees=[c.get('h_nonsingleton') for c in capcalls]
    branches=[c['branches'] for c in capcalls if 'branches' in c]
    anatomy=[]
    for K in [2,3]:
        group=[c['call'] for c in calls if c['call']['K']==K]
        if not group:continue
        anatomy.append(dict(K=K,calls=len(group),status_counts=dict(collections.Counter(c['status'] for c in group)),setup_seconds_range=[min(c['setup_seconds'] for c in group),max(c['setup_seconds'] for c in group)],swap_variables=sorted({c['swap_variables'] for c in group}),model_variables=sorted({c['model_variables'] for c in group}),model_constraints=sorted({c['model_constraints'] for c in group}),search_branches_range=[min(c['branches'] for c in group),max(c['branches'] for c in group)],UNKNOWN_reported_map_nonsingletons=[c['h_nonsingleton'] for c in group if c['status']=='UNKNOWN']))
    write(R/'ANATOMY1106.json',dict(rows=anatomy,domain_scope='CP-SAT reported backend domains are execution diagnostics, not exhaustive projected h domains or proofs that any particular map entry is identified. UNKNOWN retains every unproved legality question. No entropy or global map count inferred.'))
    matrix=['|Public action set|Actions|Plants SAT /2|Nulls UNSAT /4|Unknown calls|Pilot verdict|Eye verdict|','|---|---:|---:|---:|---:|---|---|']
    for r in powers:
        name=r['recipe']+('/H27' if r['recipe']=='TOPDECK' else '')
        pricewall=r['UNKNOWN']>len(r['calls'])/2
        verdict=r['verdict']+('; PRICE_WALL on executed calls' if pricewall and r['verdict']!='PRICE_WALL' else '')
        matrix.append(f"|{name}|{r['K']}|{r['plants_SAT']}|{r['nulls_UNSAT']}|{r['UNKNOWN']}|{verdict}|NOT RUN: power failed|")
    summary=[
        'We tested five deck designs in which each letter secretly chooses one of a few public shuffles.',
        'The exact checker passed its tests, and we repaired a logging mistake by restoring the original saved message files.',
        f'Fresh prose trials produced {plant_sat} complete legal fits, while {null_unsat} scrambled controls were rejected.',
        'No design met the frozen requirement for testing the real messages, so the real messages were never opened.',
        'No readable Eye text appeared, and the next task is to derive short contradictions that can be checked without recovering the hidden map.'
    ]
    elapsed=clock('stage6_research_complete',plants_SAT=plant_sat,nulls_UNSAT=null_unsat,UNKNOWN=unknown,Eye_calls=0)
    text=(ROOT/'notes/KCLASS_20261106.md').read_text().split('## Power pilot')[0].rstrip()
    text+='\n\nThe exact model and both directions of its equivalence proof are in [KCLASS_THEORY1106](../results/kclass_1106_20261106/KCLASS_THEORY1106.md).\n\n## Power pilot\n\n'+'\n'.join(matrix)+'\n\n'
    text+=f'Across {len(powers)} distinct recipe/action-count pairs: **{plant_sat}/{plant_calls} actual plant calls SAT; {null_unsat}/{null_calls} actual strict-null calls UNSAT; {unknown} UNKNOWN calls**. The matrix denominators are the required two plants/four nulls per model, including missing draw slots. Each full call has a frozen 120-second cap, including setup. There are {len(source_failures)} frozen source/null draw failures, recorded separately in the input seals and never counted SAT, UNSAT or solver UNKNOWN. TOPDECK/H27 is one identical unknown-map model, not independent evidence.\n\n'
    if source_failures:
        text+='The three-action PORT7 case 1 and PORT10 case 0 exhausted the predeclared 100,000 class-preserving five-character bridge attempts. Each missing parent also leaves two dependent strict-null slots ungenerated. Those slots are incomplete because the frozen single-draw/no-redraw source rule forbids replacing them; the affected recipes fail admission. This is a source-procedure outcome, not missing public data, missing implementation or a solver verdict. All remaining sealed inputs were run.\n\n'
    if capcalls:
        text+=f'The capped search branches range from {min(branches):,} to {max(branches):,}. Reported non-singleton map entries range from {min(v for v in frees if v is not None)} to {max(v for v in frees if v is not None)} of 27. These backend domains are execution diagnostics, not exhaustive projected key domains, counts of globally extendible maps, or identified-bit certificates. The bottleneck is joint hidden-map/shared-naming search, after the sparse circuit has been built; supplied-naming controls are separately qualified. The two-action circuit has 1,818 swap variables and 5,573 model variables; three actions have 3,636 and 8,300. ANATOMY1106 records setup, search and domain ranges. No cap proves an empty class or excludes the broader letter-dependent deck family.\n\n'
        write(R/'REQUEST_DRAFT_1106.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',recipient='Lane3queue, for future orchestrator review only',question='Can a complete unknown-map/shared-naming legality decision be priced beyond the120second pilot?',evidence=dict(capped_calls=len(capcalls),reported_map_entries_free=frees,search_branch_range=[min(branches),max(branches)]),inputs='Synthetic exposed plant inputs sealed in POWER_INPUT_SEAL_K2/K3_1106; no Eye input authorized by this draft.',workers=1,extra_compute_estimate='UNKNOWN; this run provides no validated scaling forecast. No larger job should be scheduled solely from a timeout.',prerequisite='First derive short ciphertext-only contradictions or a new exact elimination of the shared naming/map coupling, validate reduced complete sets and fresh plants/nulls, then freeze any proposed larger budget.',preservation='Do not alter the existing frozen inputs, sources, settings, outputs or owner gate. No queue submission, process start or external post made.'))
    text+='The optional three-action sets were fixed before any plant: append the transposition on the lexicographically first nonzero coordinate pair disjoint from the original transposition endpoints, then compose the common cycle. K3_PRICE1106 records whether all conservative calls fit the Stage 2 deadline. The two fresh public prose sources are PG64167 and PG64169; one candidate failed source-only eligibility. Both model parameters and source were fixed before the corresponding plants. Strict nulls lock every detected passage and border, all opening forks and the first 49-cell mask, preserve each body histogram, prohibit adjacent doubles, change the global equality pattern and move at least 30 cells. No language score or parent-text-exclusion condition selects fresh nulls.\n\n'
    text+='## Conditional Eye and owner-gate stages\n\nNo recipe met the required two SAT plants plus at least three UNSAT nulls. Stage 3 therefore ran **zero Eye or Eye-parent-null calls**, and supplies no Eye core, open-map count or comparison of Eye behaviour with nulls. Every tested recipe/action-count pair has Eye verdict **NOT_RUN_POWER_FAILED**; any unpriced three-action set is NOT_RUN_K3_NOT_PRICED. Stage 4 generated no fresh owner-gate cases and earns zero gate credit. Stage 5 ran zero naming censuses, selector calls or Eye decode sweeps. **No readable Eye text appeared; the Eye input was never read or hashed.** These are completed conditional skips under the frozen rules, not claims of model exclusion or an external-data blocker.\n\n'
    text+='## Independent verification and delivery\n\n'
    correction=read(R/'PATH_CORRECTION1106.json')
    text+=f"A logger path collision was found before closeout: after each power call, the solver wrote its public-model wrapper over the ciphertext-only input path. The ciphertext arrays were unchanged. All {len(correction['rows'])} original wrappers are now preserved byte-exactly in a separate directory, and every ciphertext-only packet is restored to its pre-call sealed SHA256. Original call journals, result receipts and outputs remain unchanged; [PATH_CORRECTION1106](../results/kclass_1106_20261106/PATH_CORRECTION1106.json) resolves their original path/hash pairs. This was an artifact-preservation error, repaired and explicitly documented, not a clean initial preservation check or a scientific regrade. No owner gate or Eye result exists.\n\n"
    text+=f"Literal physical-card replay checks {recount['calls']} sealed calls, {recount['witnesses']} witnesses and {recount['characters']:,} emitted characters. It independently rebuilds each public action, checks every permutation and full message, verifies all input/output hashes through the documented path correction and every adjacent-range fault certificate. Control seed replays: {len(recount['control_seed_replays'])}; fresh plant seed replays: {len(recount['plant_seed_replays'])}; strict-null seed replays: {recount['null_seed_replays']}; failed source-draw replays: {len(recount['failed_source_seed_replays'])}. Five h-fixed historical null verdicts are separately replayed on byte-identical 1086 synthetic packets. Every original source pin and every effective source file still matches the pushed preplant source commit. FROZEN_REGENERATION1106 reconstructs every fresh packet, answer and null certificate byte-exactly in a separate rebuild directory without a new freshness draw or solver run.\n\n"
    text+=f'Research/validation close: {elapsed:.3f} measured seconds ({elapsed/60:.2f} minutes) after start; delivery checks remain inside the same 12,600-second cap. Bulk, caches, compiler products, public source text, inputs, answers and outputs stay ignored under generated/kc1106. GENERATED_MANIFEST1106 supplies sizes, hashes, dependencies and regeneration commands. Lane1 folds only delivered final handoffs verified on origin/main; LEDGER_FOLD1106 records the exact disposition. Ledger/map tests and staged artifact checks run before final delivery. No AGENTS section was added.\n\n'
    text+='No protected 1104/1105 scientific output, private fixture, scratch search, historical Eye answer, prohibited long-job copy, other-clone write, game/save/Steam/login, package/global installation, external research post/contact, unrelated process, system/power setting or event log was accessed. Network use was public-book retrieval and authorized Git delivery only. One serial research worker; no helper remains after completion. No larger queued computation is justified by this pilot, so no request was submitted.\n\nNEXT: Derive short ciphertext-only contradictions for hidden letter-class decks and validate them on fresh synthetic plants and strict nulls.\n'
    (ROOT/'notes/KCLASS_20261106.md').write_text(text)
    ledger=ROOT/'notes/IDEAS.md';raw=ledger.read_text();marker='<!-- BEGIN_STEP1106 -->'
    raw=re.sub(r'<!-- BEGIN_DAILY_STEP1106 -->.*?<!-- END_DAILY_STEP1106 -->\n*','',raw,flags=re.S)
    raw=re.sub(r'<!-- BEGIN_STEP1106 -->.*?<!-- END_STEP1106 -->\n*','',raw,flags=re.S)
    daily='<!-- BEGIN_DAILY_STEP1106 -->\n## Daily summary — November 6, 2026, step 1106\n\n'+'\n'.join(summary)+'\n<!-- END_DAILY_STEP1106 -->\n\n'
    block=marker+'\n## Step 1106 — Hidden letter-to-action deck maps\n\n|Date / Tier 1 / ID|Hypothesis, expected observation and exact test|Result and numerical scope|\n|---|---|---|\n'
    block+='|2026-11-06 / Tier1 / 1106-CONTROL|A shared unknown map from 27 letters into a small public action set should admit exact whole-packet legality via the sparse swap circuit; compare every small naming/map and full-size/reset/fault specializations.|PASS: 12 exact exhaustive class sets, four ciphertext-only structural plants, four balanced supplied-name hidden-map plants, four one-cell UNSAT certificates; 32 historical development verdicts and five fixed-map null verdicts reproduce. [Report](KCLASS_20261106.md).|\n'
    for r in powers:
        block+=f"|2026-11-06 / Tier1 / 1106-{r['recipe']}-K{r['K']}|Hide all 27 letter-action assignments and shared glyph naming; exact legality on two fresh prose plants and four strict locked-passage nulls at 120 seconds per call. Expect both plants SAT and at least three nulls UNSAT.|UNCLEAR / {r['verdict']}: plants {r['plants_SAT']}/2 SAT; nulls {r['nulls_UNSAT']}/4 UNSAT; {r['UNKNOWN']} UNKNOWN. Eye NOT_RUN_POWER_FAILED; no family exclusion, naming/selector call or gate credit.|\n"
    block+='|2026-11-06 / Tier1 / 1106-CLOSE|Only powered models may receive Eye legality inversion, then a fresh frozen owner gate and one authorized decode sweep; independently replay every seal and synthetic seed.|Conditional stages closed without Eye access: 0 Eye/null calls, 0 owner gates, 0 sweeps, 0 readable Eye text. Caps remain UNKNOWN. Recount and generated manifest retained.|\n\nNEXT: Derive short ciphertext-only contradictions for hidden letter-class decks and validate them on fresh synthetic plants and strict nulls.\n<!-- END_STEP1106 -->\n\n'
    block=block.replace('\n\nNEXT:',f"\n|2026-11-06 / Tier1 / 1106-PATH|Call logging should preserve the frozen ciphertext-only packet paths; compare every pre-call seal, journal and archived wrapper.|CORRECTED: {len(correction['rows'])} wrapper/packet path collisions. Every wrapper preserved and original packet SHA256 restored; ciphertexts and all decisions unchanged. Original receipts preserved with an explicit path/hash resolver. [Correction](../results/kclass_1106_20261106/PATH_CORRECTION1106.json).|\n\nNEXT:")
    ledger.write_text(daily+block+raw)
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Step 1106: No readable Eye text appeared.**\n\n'
        +f'Exact hidden letter-to-action map inversion passed its controls. Across {len(powers)} frozen recipe/action-count pairs, actual fresh prose calls gave {plant_sat}/{plant_calls} SAT and strict scrambled-control calls gave {null_unsat}/{null_calls} UNSAT; {unknown} calls were unresolved and {len(source_failures)} source draws failed their frozen cap. No model met the synthetic power requirement, so no Eye input was read, owner gate attempted or decode sweep run. Capped search leaves these classes unresolved.\n\n'
        +'[Report](notes/KCLASS_20261106.md) · [Power summary](results/kclass_1106_20261106/SUMMARY1106.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\n'
        +'NEXT: Derive short ciphertext-only contradictions for hidden letter-class decks and validate them on fresh synthetic plants and strict nulls.\n')
    subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    write(R/'SUMMARY1106.json',dict(status='COMPLETE_WITH_CONDITIONAL_SKIPS_AND_FROZEN_SOURCE_FAILURES' if source_failures else 'COMPLETE_WITH_CONDITIONAL_SKIPS',control='PASS',recipe_K_pairs=len(powers),plants_SAT=plant_sat,plant_calls=plant_calls,planned_plant_slots=2*len(powers),nulls_UNSAT=null_unsat,null_calls=null_calls,planned_null_slots=4*len(powers),source_failures=source_failures,UNKNOWN=unknown,Eye_read=False,Eye_calls=0,gates=0,sweeps=0,readable_Eye_text=False,elapsed_seconds=elapsed,powers=[{k:v for k,v in r.items() if k!='calls'} for r in powers],next='Derive short ciphertext-only contradictions for hidden letter-class decks; validate on fresh plants and strict nulls.'))
    clock('stage6_delivery_checks_complete')
    from kc1106_verify import manifest
    manifest()
    checkpoint('stage6 verified recount manifest report ledger and map closeout',extra=['notes/IDEAS.md','README.md','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
