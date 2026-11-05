"""Close a failed-power marathon without opening an Eye payload."""
import sys; sys.dont_write_bytecode = True
from m80_1049_model import *
clock('stage4_admission_start')
pilots=read(R/'PILOTS1049.json');assert pilots['status']=='COMPLETE'
assert all(c['status']=='FAIL_POWER' for c in pilots['candidates']), 'Passing candidates require Stage 4 before this closeout route'
assert not (G/'inputs'/'EYE_PARENT1049.json').exists()
write(R/'EYE_ADMISSION1049.json',dict(status='NOT_ADMITTED_RULE_STOP',
  rule='Stage 4 is gated on Stage3 PASS; neither retained candidate passes the frozen power rule.',
  candidates=[dict(candidate=c['candidate'],pilot_status=c['status']) for c in pilots['candidates']],
  eye_payload_reads=0,eye_payload_hashes=0,eye_census_calls=0,eye_counts=None,
  eye_parent_nulls_generated=0,eye_null_seals=[],eye_null_counts=None,exact_p=None,
  eye_protocols=[],independent_eye_rechecks=0,death_position_anatomy='NOT_APPLICABLE_NO_EYE_CENSUS',
  survivor_only_decode_calls=0,request_draft='NOT_REQUIRED_NO_ADMITTED_EYE_SURVIVOR',
  readable_eye_texts=0,incomplete=False,
  blocker='The frozen Stage3 scientific admission rule forbids Stage 4 after FAIL_POWER. This is a completed gated stop, not missing implementation or missing data.'))
clock('stage4_complete_not_admitted')
checkpoint('stage4 frozen power gate denies Eye access')
clock('closeout_start')

# Independently replay every synthetic parent and recount the sealed vectors.
phys={};definitions(ROOT/'scripts/hy1019_physical.py',{'physical_key','encrypt','decode'},phys)
replay=[]
for p in range(4):
    ans=read(G/'answers'/f'parent_{p}.json');ct=read(G/'inputs'/f'parent_{p}.json')['ciphertext']
    text=ans['source']['plaintext'];assert phys['encrypt']('M61_A4',ans['w'],ans['q'],text,27)==ct
    assert phys['decode']('M61_A4',ans['w'],ans['q'],ct,27)==text
    replay.append(dict(parent=p,characters=sum(map(len,text)),physical_reencrypts=True,physical_decodes=True))
recounts=[]
for c in pilots['candidates']:
    candidate=c['candidate'];counts=[]
    for p in range(4):
        for kind,i in [('null',i) for i in range(4)]+[('parent',None)]:
            tag=f'pilot_{candidate}_{kind}_{p}'+('' if i is None else '_'+str(i))
            result=read(G/'outputs'/f'{tag}.json')
            assert [r['root'] for r in result['rows']]==list(range(729))
            actual=[r['root'] for r in result['rows'] if r['status']!='REJECTED']
            assert actual==result['survivor_ids'] and len(actual)==result['survivor_count']
            assert result['complete'] and not result['unknown_roots'], 'No capped results receive exact-count credit'
            counts.append(dict(tag=tag,survivors=len(actual),complete=True,seconds=result['seconds']))
    assert [z['survivors'] for z in counts if '_parent_' in z['tag']]==c['parent_survivor_counts']
    assert [z['survivors'] for z in counts if '_null_' in z['tag']]==c['null_survivor_counts']
    for p in range(4):
        result=read(G/'outputs'/f'pilot_{candidate}_parent_{p}.json')
        ans=read(G/'answers'/f'parent_{p}.json');true=27*ans['w'][0]+ans['w'][1]
        assert result['rows'][true]['status']=='SURVIVES_NECESSARY_CONSTRAINT'
    seal=read(R/f'PILOT_OUTPUT_SEAL1049_{candidate}.json')
    for f in seal['outputs']:assert sha(f['path'])==f['sha256']
    recounts.extend(counts)
pins=read(R/'PINS1049.json');pinchecks=[]
for f in pins['files']:
    assert sha(f['path'])==f['sha256'], ('HISTORICAL_PIN_CHANGED',f['path'])
    pinchecks.append(dict(path=f['path'],unchanged=True))
for b in read(R/'BUILD1049.json')['rows']:
    assert sha(b['binary']['path'])==b['binary']['sha256']
    for f in b['sources']:assert sha(f['path'])==f['sha256']
syntax=[]
for p in sorted((ROOT/'scripts').glob('m80_1049_*.py')):
    ast.parse(p.read_text(),filename=str(p));syntax.append(str(p.relative_to(ROOT)))
write(R/'RECOUNT1049.json',dict(status='PASS',physical_replays=replay,
  physical_characters=sum(r['characters'] for r in replay),census_calls=len(recounts),
  root_decisions=sum(729 for _ in recounts),counts=recounts,pins_unchanged=pinchecks,
  output_seals_unchanged=True,source_and_binary_pins_unchanged=True,syntax=syntax,
  independence='Physical geometry is the pinned1019 separate card-position implementation. Reduced abstract sets already agree with full-word enumeration and separate forward sets; this closeout recount does not rerun a numerical census.'))

manifest=[]
for p in sorted(G.rglob('*')):
    if p.is_file():manifest.append(pin(p))
write(R/'GENERATED_MANIFEST1049.json',dict(files=manifest,bytes=sum(f['bytes'] for f in manifest),
  regeneration=[PY+' scripts/m80_1049_stage0.py',PY+' scripts/m80_1049_proposals.py',
                PY+' scripts/m80_1049_build_controls.py',PY+' scripts/m80_1049_pilots.py',
                PY+' scripts/m80_1049_close.py'],
  caution='Historical results are exposed. Reproduction is not a new blind gate. Use the committed source IDs, frozen seeds and hashes; metadata union depends on repository state. No actual-input stage is part of this reproduction.',
  dependencies='Python3.12 standard library, clang++ C++17; no package install;1numerical thread.'))
elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60
budget=elapsed+4
write(R/'ACCOUNTING1049.json',dict(start_utc=START.isoformat(),elapsed_before_final_git_minutes=elapsed,
  conservative_machine_upper_minutes=budget,final_git_allowance_minutes=4,
  awake_limit_minutes=210,machine_limit_minutes=200,closeout_reserved_minutes=20,
  numerical_workers_max=1,numerical_threads=1,own_helper_processes_remaining=0,
  census_seconds=sum(x['seconds'] for x in recounts),
  charge='All wall elapsed on the never-sleeping Mac, including coding and Git, is conservatively charged as machine time; all numerical calls serial.'))

proposals=read(R/'PROPOSALS1049.json');controls=read(R/'CONTROLS1049.json')
byid={c['candidate']:c for c in pilots['candidates']}
outcomes={}
for p in proposals['proposals']:
    if p['id'] in byid:
        c=byid[p['id']];outcomes[p['id']]=f"UNCLEAR / FAIL_POWER: truth {c['truth_survives']}/4, median wrong-root removal {100*c['median_wrong_root_killed']:.3f}%, nulls alive {c['null_survival_cases']}/16; no Eye test"
    else:outcomes[p['id']]=p['decision']+'; no pilot or Eye coverage'
summary=('We used four new personas to propose twelve crib-free puzzle tests, with seven scoped NEW recipes, and tested two exact card-path filters against complete tiny answers and public-prose plants. '
         'Both filters kept the true roots but failed the frozen power rule against matched nulls, so no Eye payload was opened and nothing readable appeared.')
pending=[summary,'', '| Tier 1 idea | Persona and concrete test | Nearest prior / scope | Outcome |',
         '|---|---|---|---|']
for p in proposals['proposals']:
    pending.append('|1049-'+p['id']+' / '+p['novelty']+'|'+p['persona']+': '+p['lever'].replace('|','/')+'|'+p['nearest_prior'].replace('|','/')+'|'+outcomes[p['id']]+'; [report](../MARATHON80_20261105.md).|')
pending+=['','NEXT: Build and power-test a reverse A4 consumer for one shared unnamed terminal symbol, with each final deck tied to its forward body; start with complete reduced answer sets.']
(ROOT/'notes/pending').mkdir(exist_ok=True)
(ROOT/'notes/pending/step1049_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
table=['| Candidate | Truth retained | Parent root counts | Null root counts | Median nonplanted-root removal | Verdict |',
       '|---|---:|---|---|---:|---|']
for c in pilots['candidates']:
    table.append(f"|{c['candidate']}|{c['truth_survives']}/4|"+'/'.join(map(str,c['parent_survivor_counts']))+'|'+
                 str(min(c['null_survivor_counts']))+'–'+str(max(c['null_survivor_counts']))+f" across 16|{100*c['median_wrong_root_killed']:.3f}%|FAIL_POWER|")
history=subprocess.check_output(['git','log','--format=%h %s','--grep=^Step1049','-8'],text=True).strip()
report=f'''# Marathon80 — crib-free decode levers, step1049

No readable Eye text appeared. Both retained candidates **FAIL_POWER** under the frozen rule. Stage 4 is **NOT_ADMITTED_RULE_STOP**: no Eye packet read/hash, Eye-parent null generation, Eye census, Eye recheck, naming fit or decode call occurred. Eye/null counts and exact p are **not applicable**, not zero measurements. No cipher SIGNAL, family exclusion, recovery-gate credit or Tier2 promotion follows.

Start **{START.isoformat()}**, lane 2. Conservative machine upper charge including four minutes for final Git: **{budget:.3f}/200 minutes**, within 210 awake minutes. One numerical worker, one thread, serial library calls; no helper remains. Stages 0–3 each checkpointed and pushed; Stage 4 completed by its frozen scientific gate. No external blocker or missing implementation prevented an admitted stage.

## Frozen proposals and selection

The four personas are master-key locksmith, origami crease-pattern designer, telegraph code-book clerk and plainchant neume copyist. Exact persona searches found no occurrence in IDEAS or the {proposals['persona_search'][0]['files']-1} notes/*MARATHON* files searched. PROPOSALS1049 freezes 12 proposals, **7 scoped NEW / 5 EXTENSION**, before either consumer was built. Novelty means the explicit finite recipe, with nearest priors stated; it does not claim a new general constraint principle. Two highest cost/plausibility candidates were retained, both scoped NEW, leaving time for exact controls and expensive pair pilots.

PINPATH computes a complete one-card observation language for each of 83 unnamed labels. A hit permits only an action reading that card; every other emission forbids reading it. Backward predecessor propagation produces possible INITIAL sites for each complete body. The domains are intersected over all nine resets and checked for a perfect matching of the 83 cards to 83 sites. It uses no opening plaintext, source frequency or text score. Nearest prior 988 used reachability after a known crib; 1048 used stochastic returned-card probabilities.

TWINPATH first applies PINPATH. It then moves two distinct cards under the SAME unknown action, intersects their ordered initial-site relations over all nine bodies and the one-card domains, and rejects an empty relation. The frozen four pairs have the largest total counts, ties by label; per-body histogram preservation makes selection identical for a parent and its nulls. No repeated plaintext passages are asserted, no fixed full naming is imposed, and the excluded joint passage solver is unused. Different projections may use different latent source words, so even their conjunction is only a necessary condition, never a complete puzzle key.

MASTERPIN, CREASEWORD and ANTIPHON are duplicates of a free-key gauge or the excluded joint passage constraint. CREASEHOL and CREASERANK are dropped BEFORE pilots because the null's common protected-block permutation preserves their pure composition/rank lever. ENDRESET, ENDWORD, CHECKPAIR, BREATHCOVER and AMBITUS are priced, lower-ranked unbuilt proposals. Every proposal's exact lever, prior, consumer, plant, null argument and machine price is in PROPOSALS1049 and its pending Tier 1 row. No late candidate promotion or menu tuning occurred.

## Build, controls and source law

Controls PASS for both consumers: **12 complete reduced sets each, 48 root cases, 600 exact projected-language sets**, {controls['complete_legal_key_instances']} complete legal-key instances and **six brute-selected sensitive faults**. Complete word enumeration and independently written forward state sets match every native one-card/pair relation. All legal full-key answers lie inside the relaxed filters; equality with the full-key answer set is neither expected nor claimed. Two faults exercise each new acceptance path: one-card emission/action handling, coupled pair handling and augmenting-path matching. Four full-size supplied-key controls independently decrypt/re-encrypt **4,108 characters**, and all truths survive both filters. No persistent wrong value remains.

Exposed English public prose PG56600/56601 supplies four parents, with 1019's copied-window opening tree and 18 interior copy pairs, disclosed joins and recorded provenance. No fresh recovery gate is claimed. Normal A27 A4, arbitrary 83! initial naming, all 729 (x,k,0,0) roots and ZERO crib letters are frozen. Parent source seeds 1049300000–1049300003; key seeds 1049320000–1049320003. All 83 labels occur and no adjacent output doubles occur in each parent. A separate physical replay rechecks all four parents and 4,108 characters at closeout.

For each candidate and parent, four nulls use seeds 1049400000+100*j+4*p+i. All **32 certificates pass** the unchanged 1030/959/947/759 law: exact lengths and per-body histograms, all 83 labels, no doubles, all 36 opening forks, fixed opening/first-divergence cells, all detected isomorph blocks/borders under one common permutation, >=30 changed sites and >=10% free-site change. The independent exhaustive detector agrees with the native detector on all four parents (20/25/31/26 detected blocks). Identity and created-double certificate faults are caught. No redraw or weaker null is used. The lever depends on free-site occurrence order and common action paths, which the null law does not necessarily preserve.

## Sealed synthetic power pilot

PASS was frozen as truth surviving at least 3/4 parents AND either median nonplanted-root removal>=80% or at most 4/16 null cases retaining any root. Unknown/capped roots count as alive. All 40 censuses complete; **29,160 root decisions**, no caps. Each candidate's 20 output vectors were sealed before evaluator root IDs were read; same-executor procedural separation is disclosed, with no independent-human/OS blindness or owner-gate credit. No text is emitted by either consumer.

{chr(10).join(table)}

These constraints preserve planted truths but do not distinguish them from their matched nulls. Their relaxed card languages allow enough separate unknown source words that no root is removed in this cohort. This is a power failure of the exact frozen abstractions, not evidence against A4, CL, the source books or any unknown plaintext. There are no root-death events in these completed pilots; Eye death-position anatomy and the conditional 40 Eye/null rechecks are unrun because Stage 4 is forbidden by FAIL_POWER. No gated consumer or REQUEST_DRAFT is triggered.

## Pins, freshness, preservation and reproduction

PINS1049 pins the 959 framing/null source, the 1030 null law, the 1030/1033/1036/1046 census wrappers and physical checkers, the 1019 P1 binary, the 1031 portfolio, the 1037 independent checker, the 1011 certificate checker, core751 clauses, and lane 2 ROOTPRIOR1048. Historical pins and task binary/source pins are rechecked unchanged. The framed Eye packet is pinned by inherited expected SHA only, without opening or hashing its payload. Stage 0 audits 988 permitted committed metadata records / 249 unique blobs, explicit books/used_ids fields and all exclusions. Coverage of 1009 and protected 1015 are inherited conservatively from the prior allowed reservation union; no fresh-gate eligibility is claimed. Only exact committed 1045/1047 PINS/RESERVATIONS exceptions are accessed, with no referenced protected files followed.

An initial filename-only git inventory listed protected PINS names before the corrected filter was applied; no protected content was read or hashed in that discovery. Subsequent discovery excludes protected prefixes in Git before metadata content access. The initial unsupported ls-tree glob command failed before reading metadata; it was replaced with filtered ls-files plus ref diffs, with no scientific inputs/results affected. Three early task imports also wrote bytecode in ignored scripts/__pycache__ before the common flags executed; those exact files were moved to task generated/cache, and entrypoints now disable bytecode before imports. These corrections do not change scientific logic, seeds, thresholds or outputs. SCOPE_AUDIT1049 records scope limits. No protected job/status/process, private fixture, historical Eye answer, scratch content, forbidden Finnish/English corpus payload, game/save/account/login, other process, system/power setting, event log, package install, contact or external research post was accessed. Task files, compiler temp/cache and bulk remain inside this repository. Shared ledgers/maps and other pending files are not edited.

Compact receipts are under results/marathon80_1049_20261105; generated corpora, input/answer packets, tables, binaries and full count vectors remain ignored and hashed in GENERATED_MANIFEST1049. Reproduce with the five ordered commands in that manifest, the same source IDs/hashes and seeds. Reproduction is exposed and supplies no new gate credit. Owned Python files pass AST syntax; whitespace and staged artifact budget are checked before the final commit. Lane 1 receives twelve rows and the two-sentence summary in notes/pending/step1049_IDEAS_ROWS.md.

Checkpoint history before final closeout (rebase may alter hashes):
```
{history}
```

NEXT: Build and power-test a reverse A4 consumer for one shared unnamed terminal symbol, with each final deck tied to its forward body; start with complete reduced answer sets.
'''
(ROOT/'notes/MARATHON80_20261105.md').write_text(report)
clock('closeout_checks_complete',conservative_machine_upper_minutes=budget)
checkpoint('stage4 not admitted; closeout report, twelve pending rows and receipts')
