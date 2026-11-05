"""Admission decision, exact call recount and compact delivery; no Eye reads."""
from m79_1044_common import *
from fractions import Fraction
clock('stage4_admission_before')
eye=read(R/'EYE1044.json');pilot=read(R/'PILOT1044.json');props=read(R/'PROPOSALS1044.json')
assert not eye['stage4_candidates'],'Survivors require the frozen Stage4 consumer/gate, not this empty closeout'
write(R/'STAGE4_ADMISSION1044.json',dict(status='NOT_ADMITTED_NO_EYE_SURVIVORS',powered_candidates=pilot['passing'],eye_surviving_candidates=[],exposed_naming_pilot_calls=0,owner_gate_calls=0,owner_gate_plants_generated=0,eye_naming_calls=0,matched_null_naming_calls=0,readable_eye_text=False,gate_books_status='All four fresh English books remain reserved and unplanted',reason='Stage4 is survivor-only under the owner task; Stage3 has zero survivors. No language-judge substitute or recovery credit.'))
clock('stage4_admission_complete',status='NOT_ADMITTED_NO_EYE_SURVIVORS')
checkpoint('stage4 record no-survivor naming and gate stop')
clock('stage5_closeout_before')
calls=[json.loads(line) for line in (G/'CALLS1044.jsonl').read_text().splitlines()]
assert len(calls)==54 and sum(c['packets'] for c in calls)==9740
assert sum(c['words'] for c in calls)==2485260
pins=read(R/'PINS1044.json')
for item in pins['files']:
    assert sha(item['path'])==item['sha256'],('HISTORICAL_PIN_CHANGED',item['path'])
assert sha(ROOT/'scripts/hy1019_engine.cpp')==sha(G/'vendor/hy1019_engine.cpp')
# Supplement unused Python wrappers explicitly. The native1033 wrapper and
# all scientific code actually used were pinned before the experiment.
write(R/'PINS_SUPPLEMENT1044.json',dict(files=[pin(ROOT/p) for p in ['scripts/cr1033_census.py','scripts/sc1034_independent.py']],timing='Closeout supplement for unused Python wrappers; native1033root wrapper/physical checker and propagation-only1034source were pinned atStage0. These Python wrappers were not scientific dependencies of1044.',no_eye_payload_read=True))
checks=[]
for c in calls:
    output=read_output=[json.loads(line) for line in Path(c['output']['path']).read_text().splitlines()]
    assert len(output)==c['packets']
    assert all(o['status']=='ROOT_CENSUS' for o in output)
    assert sum(o['words'] for o in output)==c['words']
    assert sha(c['output']['path'])==c['output']['sha256']
    assert all(o.get('key_outputs',0)==0 and o.get('language_evaluations',0)==0 and o.get('naming_branches',0)==0 for o in output)
    for o in output:
        if 'root_complete' in o:assert o['root_complete']==len(o['survivor_ids'])
    checks.append(dict(name=c['name'],packets=c['packets'],words=c['words'],output_verified=True))
for s in eye['candidates']:
    b,c=s['paired_b'],s['paired_c'];p=Fraction(sum(math.comb(b+c,t) for t in range(b,b+c+1)),2**(b+c))
    assert (p.numerator,p.denominator)==(s['exact_p_numerator'],s['exact_p_denominator'])
    assert s['eye_keys']==s['null_keys']==s['eye_survivors']==s['null_survivors']==0
    assert s['physical_check']['dead_eye_checked']==s['physical_check']['dead_null_checked']==20
groups={}
for c in calls:
    stage='controls' if c['name'].startswith(('controls_','brute_','fault_','shared_')) else 'pilot' if c['name'].startswith('pilot_') else 'eye_counts' if c['name'].startswith(('eyes_','eye_nulls_')) else 'physical_eye_recheck'
    z=groups.setdefault(stage,dict(process_calls=0,packets=0,root_visits=0,cpu_seconds=0.,wall_seconds=0.))
    z['process_calls']+=1;z['packets']+=c['packets'];z['root_visits']+=c['words'];z['cpu_seconds']+=c['cpu_seconds'];z['wall_seconds']+=c['wall_seconds']
brutewords=sum(c['words'] for c in calls if c['brute'])
write(R/'RECOUNT1044.json',dict(status='PASS',native_process_calls=len(calls),packets=sum(c['packets'] for c in calls),root_visits=sum(c['words'] for c in calls),groups=groups,
    tiny_brute_root_visits=brutewords,tiny_complete_naming_tuples=brutewords*math.factorial(7),tiny_brute_note='Each physical brute root loops every7!naming, most rejected immediately by its supplied complete-key prior; not that many legal keys.',
    successful_unique_full_size_parents=16,full_size_planted_characters=16432,synthetic_null_packets=64,eye_parent_null_packets=488,null_certificates_total=552,
    unique_eye_naming_entries=122,eye_root_visits=88938,eye_null_root_visits=355752,independent_eye_recheck_packets=160,independent_eye_recheck_root_visits=116640,
    compiler_process_calls=6,compiler_detail='1037checker rebuilt in each ofthreeStage0attempts; counts/physical/nulllibrary compiled once each inStage2. CLportfolio and1019P1 copied exact. No compiler still running.',
    administrative_failed_attempts=['Stage0 ls-tree unsupported glob pathspec: stopped before returning names','Stage0 unanchored exclusion yielded0records: invalid checkpoint preserved, corrected before plants','First pilot controller lacked exported validate_framing: stopped before any pilot counter or output; same fixed seed replayed without tuning'],
    successful_parent_generations=16,aborted_preconsumer_parent_generations=1,aborted_preconsumer_full_physical_roundtrips=1,
    supplied_reduced_truth_cases=36,corrupted_reduced_cases=12,complete_reduced_sets=48,recipe_comparisons=256,recipe_faults_caught=8,shared_consumer_faults_caught=2,
    naming_calls=0,owner_gate_calls=0,eye_naming_calls=0,readable_eye_text=False,language_evaluations=0,naming_branches=0,emitted_keys=0,
    all_native_outputs_checked=checks,scope='Recount of sealed existing counts; no scientific reruns, Eye input read/hash, new seed or language ranking during closeout.'))
write(R/'SCOPE_AUDIT1044.json',dict(status='QUALIFIED_COMPLETE',initial_filename_discovery='Broader-than-exact-path filename-only inventory, disclosed in note and pins; no scientific payload/private fixture/protected metadata/historical answer opened or hashed by it.',
    invalid_freshness_snapshot='INITIAL_RETAINED has zero metadata and earns no freshness credit; corrected results-anchored exclusions produce913file/ref records/234unique blobs/289explicit fields before any plant.',
    freshness_coverage=read(R/'RESERVATIONS1044.json')['coverage'],missing_manifest1009='No committed source manifest exists; all other requested step metadata covered.',
    gate_books=read(R/'RESERVATIONS1044.json')['books'],gate_plants_generated=0,
    unused_wrapper_pin_timing='Native1033and1034wrappers pinnedStage0; two unused Python wrappers explicitly supplemented atcloseout. Do not claim those two Python files were Stage0-pinned.',
    persona_targets_met=True,new_proposal_targets_met=True,kept_new_target_met=True,stage4='Conditionally unadmitted, not incomplete',
    scientific_external_blockers=[],no_unrelated_process_or_protected_job_intervention=True,no_other_clone_writes=True,
    no_game_login_contact_external_research_post_global_install_or_system_change=True,shared_ledgers_not_edited=True))

proposal_by={p['id']:p for p in props['proposals']};eye_by={s['candidate']:s for s in eye['candidates']}
outcomes={}
for p in props['proposals']:
    if p['id'] in eye_by:
        s=eye_by[p['id']];outcomes[p['id']]=f"NOTHING / EYE_EMPTY: pilot4/4truths,0/16nulls,100%median wrong-key kill; Eye0/{s['eye_entries']},null0/{s['null_entries']},exact p1,threshold.0025; no naming/gate."
    elif p['status'].startswith('DUPLICATE'):outcomes[p['id']]='DUPLICATE: proved/tested prior equivalence;0new experimental coverage.'
    else:outcomes[p['id']]='UNTESTED / DEFERRED: below the four retained candidates in the frozen cost/plausibility ranking;0new negative coverage.'
pending=ROOT/'notes/pending/step1044_IDEAS_ROWS.md'
lines=['# Step 1044 pending Tier 1 rows','',
 'Four attacks used the known message lengths to build small sets of complete puzzle keys, without guessing any opening letters; all passed their invented-message pilots and were empty on the nine Eye Messages. No readable Eye text appeared, and the lack of survivors prevented a naming run or owner recovery gate.','',
 '| Tier / proposal / scope | Persona and hypothesis | Test and expected observation | Outcome |','|---|---|---|---|']
for p in props['proposals']:
    lines.append(f"|Tier1 /1044-{p['id']} /{p['label']}|{p['persona']}: {p['attack']}|{p['leverage']} Nearest: {p['nearest_prior']}|{outcomes[p['id']]}|")
lines+=['','Detailed report: `notes/MARATHON79_20261105.md`; receipts: `results/marathon79_1044_20261105/`. Seven scoped NEW recipes, five extensions; four kept, three NEW. NEW credits only the exact finite recipe absent from the full local search, not an entire cipher family.','',
 'NEXT: Build and pilot a reverse A4/CL consumer for shared unnamed terminal symbols, with transported final decks and no opening crib.']
pending.write_text('\n'.join(lines)+'\n')
clock('stage5_recount_complete',native_calls=54,packets=9740,root_visits=2485260)
print('CLOSEOUT_RECOUNT_READY',flush=True)
