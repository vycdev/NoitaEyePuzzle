"""Step92 reports and additional metadata audits; no production/model changes."""
import ast, collections, hashlib, json, platform, subprocess, sys
from pathlib import Path
import run as R
OUT,GEN,ROOT=R.OUT,R.GEN,R.ROOT
def num(x):return str(x) if isinstance(x,int) else f'{x:.9g}'
def interval(x):return '–'.join(num(v) for v in x)
def yes(x):return 'yes' if x else 'no'
def frac(q):return f"{q['numerator']}/{q['denominator']}"
def checks():
    p=R.verify();R.clock('delivery I/O and receipts audit before')
    io=[]
    for f in sorted(GEN.glob('*.IO.json')):
        q=json.loads(f.read_text());files=q['files']
        assert not any('/scratch/' in s or s.endswith('/data/derived/messages.json') or '/s2_redteam_20261029/' in s or s.endswith('/Eye.json') or 'EYE_REPEAT_MAP' in s or 'EYE_INPUT' in s for s in files)
        for s in files:
            fpath=Path(s)
            assert fpath.is_relative_to(ROOT) or fpath.is_relative_to(R.MAIN),s
        io.append(dict(file=f.name,read_count=len(files),all_synthetic_or_code_or_protocol_or_public_books=True))
    fresh=[]
    for label in ['pilot','main','secondary_routes','secondary_armB']:
        f=GEN/(label+'_packets.jsonl')
        if f.exists():fresh+=R.rows(f)
    assert all(q['values']['opportunities32']==1152 and q['values']['drop_opportunities32']==1120 for q in fresh)
    main=R.rows(GEN/'main_packets.jsonl') if (GEN/'main_packets.jsonl').exists() else []
    if main:
        scores=R.rows(GEN/'main_scores.jsonl')
        assert len(main)==len(scores)==1024
        cards=R.read('CARDS.json')['cells'];s2=R.read('S2.json')['cells'];joint=R.read('JOINT.json')
        for law in p['sizes']['main_laws']:
            pp=[q for q in main if q['law']==law];ss=[s for s in scores if s['law']==law]
            assert cards[law]==R.C.summarize(ss)
            assert s2[law]['primary']==R.summary_s2(pp)
            assert s2[law]['drop_E1W1']==R.summary_s2(pp,'drop_E1W1',48)
            assert all(s['triangle_failures']==0 for s in ss)
            assert cards[law]['n']==256 and all(x['required']==26 for x in cards[law]['structure'].values())
        assert joint['fitting_m']==[law for law in p['sizes']['main_laws'] if cards[law]['pass'] and s2[law]['primary']['inside']]
        assert len({q['key_hash'] for q in main})==1024
        pilot=R.rows(GEN/'pilot_packets.jsonl')
        assert not {q['trial'] for q in pilot}&{q['trial'] for q in main}
    syntax=[]
    for f in [OUT/'run.py',OUT/'deliver.py']:
        ast.parse(f.read_text());syntax.append(f.name)
    subprocess.run(['node','--check',str(OUT/'worker.cjs')],check=True,cwd=ROOT)
    q=dict(pass_checks=True,IO=io,all_fresh_denominators_exact=[1152,1120],fresh_packets=len(fresh),main_cards_and_S2_receipts_recomputed=True,main_keys_globally_distinct=True,pilot_main_disjoint=True,zero_main_timed_triangle_failures=True,syntax=syntax+['worker.cjs'],code_and_protocol_pins_unchanged=True,helpers='One waited single-thread Node child; no helpers left running',python=sys.version,node=subprocess.check_output(['node','--version'],text=True).strip(),platform=platform.platform())
    R.save('CHECKS.json',q);R.clock('delivery I/O and receipts audit completed checkpoint')
def report():
    R.verify();R.clock('report before')
    p=R.read('PROTOCOL.json');pilot=R.read('PILOT.json');v=R.read('VALIDATION.json');oracle=R.read('ORACLES.json');assert v['pass_validation'] and oracle['pass_oracles'] and R.read('CHECKS.json')['pass_checks']
    sha=(OUT/'PROTOCOL.sha256').read_text().strip()
    lines=['# Finite-m decks: joint fingerprint card and post-divergence returns — October 29, 2026','']
    if pilot['pass_gate']:
        cards=R.read('CARDS.json')['cells'];s2=R.read('S2.json')['cells'];joint=R.read('JOINT.json');fit=joint['fitting_m']
        lines += [f"**No readable Eye plaintext appeared. The fitting set under the frozen joint rule is {', '.join(fit) if fit else 'empty'}** among m8, m16, m24 and m32. " + ('Every tested m fails at least one required item.' if not fit else 'A FIT is compatibility with this sampled source/key prior, not cipher identification or recovery.'),'']
    else:lines += ['**No readable Eye plaintext appeared. The binding pilot was too weak to tell; the main and secondary cohorts were not run.**','']
    elapsed=R.clock('report checkpoint')
    lines += [f"Owner/orchestrator Tier 1, step 92/lane 2. UTC start **2026-10-29T10:51:25Z**; three-hour measured-awake cap includes preparation, waits and delivery. Charge is max(UTC elapsed, monotonic elapsed plus initial setup); the owner declares this Mac never sleeps. Every stage has before/after checkpoints in [CLOCK.jsonl](../results/finite_m_card_s2_20261029/CLOCK.jsonl). Report checkpoint: **{elapsed:.3f} seconds**.",'',
      f"The [protocol](../results/finite_m_card_s2_20261029/PROTOCOL.json) was sealed before any new or regenerated plant, SHA-256 **`{sha}`**. Namespace base **92,000,000**; pilot 92,000,000, main 92,100,000, secondary routes 92,200,000 and arm B 92,300,000 are disjoint. No draw was replaced or source/key setting tuned.",'',
      '## Unchanged source, encoder and measurements','',
      '**Step 90 arm A is exactly the card default.** It calls the unchanged step-76 `totalEye(trial,.6)` sampler: nine pinned public books, natural-text background with 12% substitutions, the same opening tree, optional copies and four forced motif copies. Its function body matches the step-89/card sampler after removing comments and whitespace; all eight replay sources also match complete plaintext arrays. Arm A is primary here, so there is no different arm-A comparison to add. All historical sources and implementations are hash-pinned in PROTOCOL; the lane-1 clone supplies only read-only public books and saved synthetic step-90 packets.','',
      'The unchanged step-90 m-deck key factory accepts integer m=24. It composes m sampled transpositions per letter with its common shuffle, rejecting illegal read banks as before; this does not require distinct/disjoint swaps. The full control retains its original full-XGAK output convention. The exact step-89 import `scripts/marathon8b_card_20261029.py` supplies the card scorer, with only output/clock paths rebound. All 12 scoring ASTs equal step 82. The unchanged step-90 S2 implementation is imported from `s2_robust_null_20261029.cjs`; no historical research CLI or Eye adapter is invoked.','',
      'Only the stored exact card-v2 Eye scalars and owner-supplied **S2=66/1,152**, **drop-E1/W1=48/1,120** are used. No raw or cached Eye messages are opened or hashed, and no new Eye statistic is computed. Synthetic S2 counts matching labels at distances 1–32 strictly after the first mismatch, for every pair with a nonempty exact prefix; bodies truncate at the shorter length. Drop removes the entire E1/W1 pair only.','',
      '## Oracles and binding power pilot','',
      '**All oracles pass.** The first four saved step-90 arm-A m16 and first four m32 packet lines regenerate byte-for-byte, including every S2/per-pair/source/key field. Four saved step-89 default m8 pilot packets regenerate exactly, and every card-score field plus all six float hex values rescores exactly. Any mismatch would have stopped before new plants. [ORACLES.json](../results/finite_m_card_s2_20261029/ORACLES.json).','',
      f"The pilot uses **64 each m8/m16/m32/full**, 32 English/32 Finnish and all nine books. One-sided asymptotic Mann–Whitney, with ties and continuity correction: **S2 m8>m32 U={pilot['S2_gate']['U']:g}, p={pilot['S2_gate']['p']:.12g}**; **b full<m8 U={pilot['b_gate']['U']:g}, p={pilot['b_gate']['p']:.12g}**. Both required gates **{'PASS' if pilot['pass_gate'] else 'FAIL'}**. The central-95% b alternative also {'passes' if pilot['b_gate']['central95_separation'] else 'does not pass'}.",'',
      '| Pilot law | S2 median [central95%] | b median [central95%] | Stored Eye b inside? |','| --- | --- | --- | --- |']
    for law in ['m8','m16','m32','full']:
        a,b=pilot['S2'][law],pilot['b'][law]
        lines.append(f"| {law} | {a['median']} [{interval(a['central95'])}] | {num(b['median'])} [{interval(b['central95'])}] | {yes(b['pass_b'])} |")
    lines += ['', 'Pilot central95% uses ranks 2/63 of 64. The pilot is a binding power check, and none of its packets counts toward the fresh main or pooled-b fresh denominator. [PILOT.json](../results/finite_m_card_s2_20261029/PILOT.json).','']
    if pilot['pass_gate']:
        lines += ['## Main card: the same 256 packets per m','',
          'Every main law has **128 English/128 Finnish, all nine books and 256 distinct keys**. Source draws are paired across m. Inclusive empirical scalar endpoints are ranks **7/250**; each of the six structure items independently requires at least **26/256** threshold hits. Zero adjacent doubles is mandatory. Triangle hits require zero timed failures. Joint structure is reported separately, without adding a new joint-frequency threshold.','',
          '| Scalar / stored exact Eye value | m8 central95% / verdict | m16 | m24 | m32 |','| --- | --- | --- | --- | --- |']
        for k,eye in R.C.SCALARS.items():
            lines.append('| '+k+' / '+repr(eye)+' | '+' | '.join(interval(cards[law]['scalars'][k]['central95'])+' / '+('PASS' if cards[law]['scalars'][k]['pass'] else 'FAIL') for law in cards)+' |')
        lines += ['', '| Structure item / per-packet threshold | m8 hits/256 | m16 | m24 | m32 |','| --- | ---: | ---: | ---: | ---: |']
        for k,n in R.C.THRESHOLDS.items():
            lines.append('| '+k+' ≥'+str(n)+' | '+' | '.join(str(cards[law]['structure'][k]['hits'][0]) for law in cards)+' |')
        lines += ['| Joint six structure items | '+' | '.join(str(cards[law]['joint'][0]) for law in cards)+' |','| Adjacent doubles | '+' | '.join(str(cards[law]['doubles']) for law in cards)+' |','',
          f"There are **{R.read('CARDS.json')['counter_caps']} timed closure caps/UNKNOWN counts**. Closure output is a certified count capped at 69 for threshold testing, not an invented exact count above 69. All main timed triangle failures are zero. [CARDS.json](../results/finite_m_card_s2_20261029/CARDS.json) records every scalar, individual structure frequency and hard-item verdict.",'',
          '## Main returns and frozen joint result','',
          '| Law | Failed card items | Joint structure | S2 median [central95%] | 66 inside? | Drop median [central95%] | 48 inside? | FITS? |','| --- | --- | ---: | --- | --- | --- | --- | --- |']
        for law in cards:
            a,b=s2[law]['primary'],s2[law]['drop_E1W1'];j=joint['cells'][law]
            lines.append(f"| {law} | {', '.join(cards[law]['failed']) or 'none'} | {cards[law]['joint'][0]}/256 | {a['median']} [{interval(a['central95'])}] | {yes(a['inside'])} | {b['median']} [{interval(b['central95'])}] | {yes(b['inside'])} | {yes(j['FITS'])} |")
        lines += ['', '| Law | 66 upper add-one rank | 66 lower add-one rank | 48 upper rank | 48 lower rank |','| --- | --- | --- | --- | --- |']
        for law in cards:
            a,b=s2[law]['primary'],s2[law]['drop_E1W1']
            lines.append(f"| {law} | {frac(a['upper_add_one'])} | {frac(a['lower_add_one'])} | {frac(b['upper_add_one'])} | {frac(b['lower_add_one'])} |")
        lines += ['',f"**Primary fitting set: {{{', '.join(joint['fitting_m'])}}}.** FIT requires every card item and primary 66 containment. The 48 pair-removal comparison is descriptive robustness and does not change this rule. There is no interpolation, post-result m selection, parameter estimate, whole-family exclusion or cipher identification. These predictive checks are conditional on the frozen source/random-key priors and already-exposed stored Eye values. [S2.json](../results/finite_m_card_s2_20261029/S2.json), [JOINT.json](../results/finite_m_card_s2_20261029/JOINT.json).",'']
        lines += ['The m16 pass has limited margin: only **9/256** plants have b at least the stored Eye value, and **48 is exactly the inclusive lower endpoint** of its drop-pair interval. Those facts do not change the frozen verdict, but make independent source replication more informative than treating m16 as an identified parameter.','']
        secondary=R.read('SECONDARY.json')
        lines += ['## Secondary descriptions','']
        if secondary['status']=='DONE':
            lines += [f"The nonblocking stage started with **{secondary['eligibility_remaining_seconds']:.1f} seconds** remaining, exceeding the required 45 minutes. Each secondary cell has 128 plants, 64 English/64 Finnish and all nine books. Routes use the unchanged step-89 S01/S02 codecs and default source. Arm B uses the unchanged step-90 no-copy source; only the source law changes.",'',
              '| Source / law | S2 median [central95%] | 66 inside? | Drop median [central95%] | 48 inside? |','| --- | --- | --- | --- | --- |']
            for law,z in secondary['cells'].items():
                a,b=z['primary'],z['drop_E1W1']
                lines.append(f"| {law} | {a['median']} [{interval(a['central95'])}] | {yes(a['inside'])} | {b['median']} [{interval(b['central95'])}] | {yes(b['inside'])} |")
            lines += ['', 'These use inclusive central95% ranks 4/125 of 128. Neither route secondary gets a new full-card verdict here; the arm-B comparisons do not alter the primary default-source fitting set.','',
              '| Law | b ≥ stored Eye / pooled n | Fraction | Exact binomial95% interval | Historical n |','| --- | --- | --- | --- | ---: |']
            for law,z in secondary['pooled_b'].items():lines.append(f"| {law} | {z['k']}/{z['n']} | {100*z['fraction']:.6g}% | {100*z['clopper_pearson95'][0]:.6g}–{100*z['clopper_pearson95'][1]:.6g}% | {z['historical_n']} |")
            lines += ['', 'Clopper–Pearson intervals describe the pooled b tail probability under the common sampler. They do not override the fixed main card or FIT rule. Historical identities are deduplicated by law/trial/key hash; this run’s power pilot is excluded. Eligible history: '+', '.join(f"{x['stage']} ({x['rows']} saved m8 rows)" for x in secondary['historical_b_inputs'])+'.']
            for x in secondary['historical_b_skips']:lines.append(f"Historical {x['stage']} skipped: {x['reason']}; exact path `{x['path']}`.")
            lines += ['', '[SECONDARY.json](../results/finite_m_card_s2_20261029/SECONDARY.json) stores all add-one ranks and history pins.','']
        else:lines += [f"Skipped: {secondary['reason']}.",'']
    lines += ['## Validation, limits and delivery','',
      f"**{v['fresh_packets']:,} fresh supplied-key packets / {v['roundtrip_characters']:,} characters** all decode exactly, have zero adjacent doubles, correct body lengths/83-label range and all 36 opening relationships. All cohorts have equal languages, all nine books and distinct keys; sources pair across laws. Every S2 denominator is 1,152 and every drop denominator is 1,120. Twenty seeded-random primary packets independently reproduce flatness, b and T_b (maximum absolute error **{v['max_absolute_scalar_error']:.4g}**) and every S2/per-pair field. {v['seed_replays']} main packets regenerate with every field exact. All historical/model/source pins remain unchanged. [VALIDATION.json](../results/finite_m_card_s2_20261029/VALIDATION.json), [CHECKS.json](../results/finite_m_card_s2_20261029/CHECKS.json).",'',
      'This is a supplied-key synthetic compatibility study, not an unknown-key recovery attempt. Natural corpus source texts are planted inputs; no readable Eye plaintext is sought or produced. No recovery-gate credit, cipher SIGNAL or Tier 2 promotion is claimed. The owner’s 98%-plus-proven-equivalence gate remains unchanged.','',
      'One Python controller and one awaited single-thread Node worker run at a time, with numerical/UV pools set to one; all helpers finish. No installation or download is needed. All new temporary files, caches and bulk packets remain in this task’s ignored generated directory, with a committed [size/SHA manifest](../results/finite_m_card_s2_20261029/GENERATED_MANIFEST.json) and exact [reproduction instructions](../results/finite_m_card_s2_20261029/REPRODUCE.md). The lane-1 clone is read-only.','',
      'No shared IDEAS/README/AGENTS/map file or other pending file is edited, and the step-91 red-team directory is not accessed. No raw/cached Eye read/hash, new Eye statistic, private fixture, historical plaintext answer, scratch search, game/save/login, contact, external research post, other-process intervention, system/power setting change or power/event-log access occurs. [Step 92 pending rows](pending/step92_IDEAS_ROWS.md) provide the Tier 1 record and two-sentence summary for lane 1. Artifact-budget and Git delivery occur under the same cap.','',
      'NEXT: Replicate the frozen m16 joint card-and-S2 check on independent pinned English/Finnish books with matched m8/full controls, using synthetic packets only.','']
    (ROOT/'notes/FINITE_M_CARD_S2_20261029.md').write_text('\n'.join(lines))
    if pilot['pass_gate']:
        summary=f"The pilot detects both planted contrasts and all historical oracles replay exactly, but the frozen joint fitting set is {{{', '.join(joint['fitting_m'])}}} among m8/m16/m24/m32 on 256 fresh same-packet cards and S2 measurements per law. This source-conditional synthetic comparison produces no readable Eye plaintext, fitted key, new Eye statistic or recovery-gate credit."
        pending=['# Step 92 pending Tier 1 rows','',summary,'','| Tier | Hypothesis / expected observation | Test | Result / numerical evidence |','| --- | --- | --- | --- |',f"| 1 | Finite swap count jointly matches whole card and post-divergence returns under one source law | Frozen same-packet card v2 + S2, 256 per m, 128 EN/128 FI, nine books | UNCLEAR as cipher identification; fitting set {{{', '.join(joint['fitting_m'])}}}; predictive compatibility only. |",f"| 1 | Pilot can resolve mixing contrasts | 64 each m8/m16/m32/full; one-sided MW S2 and b | PASS power: S2 p={pilot['S2_gate']['p']:.12g}; b p={pilot['b_gate']['p']:.12g}; eight step90 and four step89 oracles exact. |"]
        for law in cards:
            a,b=s2[law]['primary'],s2[law]['drop_E1W1']
            pending.append(f"| 1 | {law} whole-card and S2 compatibility | Every scalar central95, each structure item ≥26/256; S2 contains66 | {'FITS frozen rule' if joint['cells'][law]['FITS'] else 'NOTHING under joint rule'}: card failures {', '.join(cards[law]['failed']) or 'none'}; joint {cards[law]['joint'][0]}/256; S2 {a['median']} [{interval(a['central95'])}],66 {yes(a['inside'])}; drop {b['median']} [{interval(b['central95'])}],48 {yes(b['inside'])}. |")
        if secondary['status']=='DONE':
            for law,z in secondary['cells'].items():
                a,b=z['primary'],z['drop_E1W1'];pending.append(f"| 1 | Secondary {law} source sensitivity | 128 fresh, S2 only, no new card verdict | DESCRIPTIVE: S2 {a['median']} [{interval(a['central95'])}],66 {yes(a['inside'])}; drop {b['median']} [{interval(b['central95'])}],48 {yes(b['inside'])}. |")
        pending += ['', 'Report: notes/FINITE_M_CARD_S2_20261029.md. Receipts: results/finite_m_card_s2_20261029/. No new cipher SIGNAL or Tier 2 promotion; historical results preserved.','',lines[-2],'']
        (ROOT/'notes/pending/step92_IDEAS_ROWS.md').write_text('\n'.join(pending))
    R.clock('report completed checkpoint')
def reproduce():
    (OUT/'REPRODUCE.md').write_text('''# Reproduce step 92 finite-m card and S2

Use the delivered commit in a separate checkout; preserve all historical receipts and generated data. Python 3.12 with SciPy and Node are sufficient; this run used the owner venv and required no installation/network download. Source books and production code are individually pinned in PROTOCOL.json. The lane-1 clone at `/Users/vycdev/code/NoitaEyePuzzle` supplies read-only public books and step-90 synthetic oracle packets. No Eye array is needed or permitted.

The protocol SHA is frozen before plants. Do not overwrite or re-freeze delivered receipts. For a reproducibility replay, retain that protocol and its pins unchanged; use a separate checkout at the identical absolute root or explicitly document path relocation. Start with an empty task-owned generated directory, restore the committed receipts from the delivered commit, and replace CLOCK_BASE.json with a fresh UTC start_utc/anchor_utc and monotonic anchor under a new 10,800-second cap. Empty CLOCK.jsonl. The immutable code START constant belongs to the original freeze only; later stages use CLOCK_BASE and can be replayed unchanged.

All output writes go to `results/finite_m_card_s2_20261029/`, requested report and step92 pending file. TMPDIR, XDG_CACHE_HOME and Python caches are task-local under ignored generated. The controller sets all numeric/UV pools to one and launches a single awaited `node --single-threaded --v8-pool-size=1` child. At most two processes, no detached helpers.

From repository root, run sequentially (absolute Python path on the owner Mac):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py secondary
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/deliver.py checks
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/run.py manifest
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/deliver.py reproduce
/Users/vycdev/eyeloop/venv/bin/python -B results/finite_m_card_s2_20261029/deliver.py report
```

Only proceed to main if PILOT.pass_gate is true. A failed oracle stops the run. Secondary is nonblocking and only starts with at least 45 minutes remaining. All packet files exclusive-create; rerunning in place fails rather than replacing a prior packet. Preserve and compare GENERATED_MANIFEST size/SHA values, excluding timing metadata/logs as appropriate. Historical oracle input files must remain byte-identical to their committed manifests; absent oracle inputs are a blocker, not license to make a new fixture.

Seed allocation, balanced book/language order, same-trial source pairing, integer m24 support, card rule and S2 rule are in PROTOCOL. Pilot namespace 92000000 is disjoint from main92100000, route secondary92200000 and no-copy secondary92300000. Main n256 is fresh and does not include pilot or history. Six scalar endpoints are inclusive ranks7/250; each structure item needs26/256; doubles kill. FIT requires every card item and66 containment only. Pair-removal48 remains descriptive. No interpolation or parameter tuning is permitted.

Historical b pooling uses only exact named saved score files: step76 confirm_statistics.json and step89 default m8 pilot scores are available and pinned; step82 fresh_scored.jsonl is absent on this Mac and is skipped. No old packet is counted as fresh. Deduplicate historical identities by law/trial/key hash; tail is inclusive b>=stored exact Eye with two-sided95% Clopper–Pearson intervals. This changes no historical verdict.

Validation independently recomputes flatness, b, T_b and all S2 fields on20 seeded-random main packets. Every packet roundtrips under its supplied key, with the exact opening tree and zero doubles. Eight main packets regenerate from exact jobs; output fields match. All measured opportunities equal1152/1120. Only stored Eye scalars/counts are used. Do not invoke historical eye modes, read cached Eye arrays, search scratch, or touch the concurrent step91 red-team directory.

Before committing only owned files, run the required staged artifact check with the owner venv Python: `python -B scripts/check_artifact_budget.py` (use its absolute path if python is absent from the shell PATH). Do not build the research map or update shared ledger files in this lane. Git push/rebase time remains charged.
''')
if __name__=='__main__':globals()[sys.argv[1]]()
