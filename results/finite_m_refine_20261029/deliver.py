"""Step94 compact receipts/report, no change to frozen scientific computation."""
import ast, json, platform, subprocess, sys
from pathlib import Path
import run as R
OUT,GEN,ROOT=R.OUT,R.GEN,R.ROOT
def num(x):return str(x) if isinstance(x,int) else f'{x:.9g}'
def interval(x):return '–'.join(num(v) for v in x)
def yes(x):return 'yes' if x else 'no'
def frac(q):return f"{q['numerator']}/{q['denominator']}"
def rate(q):return f"{q['k']}/{q['n']} ({100*q['fraction']:.4g}%; CP95 {100*q['clopper_pearson95'][0]:.4g}–{100*q['clopper_pearson95'][1]:.4g}%)"
def checks():
    p=R.verify();R.clock('delivery audit before');io=[]
    for f in sorted(GEN.glob('*.IO.json')):
        files=json.loads(f.read_text())['files']
        for s in files:
            assert not any(x in s for x in ['/scratch/','EYE_REPEAT_MAP','EYE_INPUT','/b_decomposition_20261029/','/sparse_action_solver_20261029/'])
            assert not any(s.endswith(x) for x in ['/data/derived/messages.json','/Eye.json','/eye_packets.jsonl','/MAPS.json'])
            assert Path(s).is_relative_to(ROOT) or Path(s).is_relative_to(R.MAIN),s
        io.append(dict(file=f.name,read_count=len(files),all_inputs_allowed=True))
    fresh=R.rows(GEN/'pilot_packets.jsonl')
    assert all(q['values']['opportunities32']==1152 and q['values']['drop_opportunities32']==1120 for q in fresh)
    main=R.rows(GEN/'main_packets.jsonl') if (GEN/'main_packets.jsonl').exists() else []
    if main:
        fresh+=main;ss=R.rows(GEN/'main_scores.jsonl');assert len(main)==len(ss)
        cards=R.read('CARDS.json')['cells'];s2=R.read('S2.json')['cells'];joint=R.read('JOINT.json')
        for law,card in cards.items():
            pp=[q for q in main if q['law']==law];scores=[s for s in ss if s['law']==law]
            assert len(pp)==len(scores)==256
            assert card==R.C.summarize(scores)
            assert s2[law]['primary']==R.summary_s2(pp)
            assert s2[law]['drop_E1W1']==R.summary_s2(pp,'drop_E1W1',48)
            assert card['n']==256 and all(z['required']==26 for z in card['structure'].values())
            assert all(s['triangle_failures']==0 for s in scores)
            qq={q['trial']:q for q in pp}
            assert joint['cells'][law]['b_tail']==R.tail(scores)
            assert joint['cells'][law]['corner']==R.cp(sum(s['b']>=110.9041 and qq[s['trial']]['values']['S2']<=66 for s in scores),256)
        assert len({q['key_hash'] for q in main})==len(main)
        assert not {q['trial'] for q in main}&{q['trial'] for q in R.rows(GEN/'pilot_packets.jsonl')}
        assert joint['fitting_band']==[law for law in ['m12','m16','m20'] if law in cards and cards[law]['pass'] and s2[law]['primary']['inside']]
    assert all(q['values']['opportunities32']==1152 and q['values']['drop_opportunities32']==1120 for q in fresh)
    for f in [OUT/'run.py',OUT/'deliver.py']:ast.parse(f.read_text())
    subprocess.run(['node','--check',str(OUT/'worker.cjs')],check=True,cwd=ROOT,env=R.C.env())
    R.save('CHECKS.json',dict(pass_checks=True,IO=io,all_fresh_denominators_exact=[1152,1120],fresh_packets=len(fresh),main_receipts_recomputed=True,main_keys_globally_distinct=True,pilot_main_disjoint=True,zero_timed_triangle_failures=True,pins_unchanged=True,helpers='One awaited single-threaded Node child, no detached helpers',python=sys.version,node=subprocess.check_output(['node','--version'],text=True,env=R.C.env()).strip(),platform=platform.platform()))
    R.clock('delivery audit completed checkpoint')

def report():
    p=R.verify();R.clock('Stage5 report before');pilot=R.read('PILOT.json');v=R.read('VALIDATION.json')
    assert v['pass_validation'] and R.read('ORACLES.json')['pass_oracles'] and R.read('CHECKS.json')['pass_checks']
    sha=(OUT/'PROTOCOL.sha256').read_text().strip();elapsed=R.clock('report charged-time checkpoint')
    lines=['# Finite-m refinement — October 29, 2026','',
      'No readable Eye plaintext appeared. This supplied-key synthetic comparison tests predictive compatibility under the frozen nine-book source and key priors; it supplies no cipher identification, recovery-gate credit or Tier 2 promotion.','',
      f"Owner/orchestrator Tier 1, step94/lane2. Start **{p['start_utc']}**, cap10,800 measured-awake seconds including preparation, waits and delivery. Report checkpoint **{elapsed:.3f}s**. The Mac is owner-declared never-sleep; charge is max(UTC elapsed, monotonic elapsed plus setup). Stage clocks are in [CLOCK.jsonl](../results/finite_m_refine_20261029/CLOCK.jsonl).",'',
      f"[PROTOCOL.json](../results/finite_m_refine_20261029/PROTOCOL.json) was frozen before any plant, SHA256 **`{sha}`**. Namespaces: pilot94,000,000; main94,100,000; disjoint from76–93. No source draw replaced and no fitted parameter tuned. Only stored card-v2 Eye scalars and S2=66/1,152, drop-E1/W1=48/1,120 were accessed; no raw/cached Eye read/hash or new Eye statistic.",'',
      'The step76 totalEye(trial,.6) default sampler, step90 m-deck factory (including full-control convention), card scorer scripts/marathon8b_card_20261029.py and S2 implementation scripts/s2_robust_null_20261029.cjs are unchanged and hash-pinned. The card scorer is imported exactly as in step92, with only output/cache paths rebound. Nine public books and old synthetic packets are read-only, with lane1 supplying public books. Step92 protocol SHA fe69ff518b13d9f8a33824c272cf604309301a300cc5cbeba56f2bd409638181 and its dependencies remain unchanged.','',
      'The per-letter wrapper calls the intact m8 and m24 factories with the same key trial, verifies their common deck/shuffle/read bank, and selects each letter’s action and rejection count from its requested size. The four all16 controls exercise that selector and reproduce complete m16 key bytes. This freezes a coupled per-letter key prior, rather than defining a new sequential variable-size RNG stream.','',
      'Frequency ranks pool the unchanged normalized source books separately by language, counting all plaintext symbols including SPACE and breaking ties by alphabet index. N1 assigns8 to the top8 and24 to the rest; N2 reverses this. These rankings use source text only.','',
      '| Language | Descending source-frequency rank (SPACE shown as ␠) | N1 mean m | N2 mean m |','| --- | --- | ---: | ---: |']
    for lang,q in p['frequency_rankings'].items():
        lines.append(f"| {lang} | {''.join(z['symbol'] for z in q['ranking']).replace(' ','␠')} | {q['frequency_weighted_mean_m']['N1']:.6f} | {q['frequency_weighted_mean_m']['N2']:.6f} |")
    lines += ['', 'All8 historical oracle lines (4 m16,4 m8) regenerate byte-for-byte with line SHA receipts; every saved card-score field, all float hex values and S2/per-pair field rescore exactly. All4 all16 wrapper keys are byte-exact. Any mismatch would have stopped the run. [ORACLES.json](../results/finite_m_refine_20261029/ORACLES.json).','',
      f"Binding pilot:64 per m12/m20/N1/N2,32EN/32FI and all9books. One-sided asymptotic Mann–Whitney S2(m12>m20), ties/continuity corrected: **U={pilot['S2_gate']['U']:g}, p={pilot['S2_gate']['p']:.12g}**, {'PASS' if pilot['pass_gate'] else 'too weak to tell'}. N1/N2 roundtrip exactly and emit zero doubles. Pilot packets do not count later.",'',
      '| Pilot law | b median [central95%] | S2 median [central95%] |','| --- | --- | --- |']
    for law in p['sizes']['pilot_laws']:
        a,b=pilot['b'][law],pilot['S2'][law];lines.append(f"| {law} | {num(a['median'])} [{interval(a['central95'])}] | {b['median']} [{interval(b['central95'])}] |")
    if pilot['pass_gate']:
        cards=R.read('CARDS.json')['cells'];s2=R.read('S2.json')['cells'];joint=R.read('JOINT.json');robust=R.read('ROBUSTNESS.json');laws=list(cards)
        lines += ['', 'Main:256 per law,128EN/128FI, all9books, globally distinct keys and paired source draws. Every card item is required: scalar endpoints inclusive ranks7/250, each structure count≥26/256 independently, triangle hits require zero timed failures, zero doubles. Joint structure is descriptive. FIT also requires66 inside S2 central95%; drop48 is descriptive and cannot rescue/kill FIT.','',
          '| Law | Card failures | Joint structure | S2 median [95%] | Drop median [95%] | FIT | b tail (CP95) | Corner (CP95) |','| --- | --- | ---: | --- | --- | --- | --- | --- |']
        for law in laws:
            a,b=s2[law]['primary'],s2[law]['drop_E1W1'];z=joint['cells'][law]
            lines.append(f"| {law} | {', '.join(cards[law]['failed']) or 'none'} | {cards[law]['joint'][0]}/256 | {a['median']} [{interval(a['central95'])}] | {b['median']} [{interval(b['central95'])}] | {yes(z['FITS'])} | {rate(z['b_tail'])} | {rate(z['corner'])} |")
        lines += ['', 'The corner is the predeclared b≥110.9041 AND S2≤66 event. Its interval and the b-tail intervals are exact two-sided Clopper–Pearson95%; they are descriptive, with no new FIT threshold. b tails use the stored exact b=110.9041095890411.','',
          '| Card scalar / exact stored Eye | '+' | '.join(laws)+' |','| --- | '+' | '.join('---' for _ in laws)+' |']
        for k,eye in R.C.SCALARS.items():lines.append('| '+k+' / '+repr(eye)+' | '+' | '.join(interval(cards[law]['scalars'][k]['central95'])+' / '+('PASS' if cards[law]['scalars'][k]['pass'] else 'FAIL') for law in laws)+' |')
        lines += ['', '| Structure item / threshold | '+' | '.join(laws)+' |','| --- | '+' | '.join('---' for _ in laws)+' |']
        for k,n in R.C.THRESHOLDS.items():lines.append('| '+k+' ≥'+str(n)+' | '+' | '.join(str(cards[law]['structure'][k]['hits'][0])+'/256 / '+('PASS' if cards[law]['structure'][k]['pass'] else 'FAIL/UNKNOWN') for law in laws)+' |')
        lines += ['| Adjacent doubles / must be0 | '+' | '.join(str(cards[law]['doubles'])+' / PASS' for law in laws)+' |','',
          f"Timed closure caps: **{R.read('CARDS.json')['counter_caps']}**. Counts stopped at69 are certified lower bounds, not exact counts above69. [CARDS.json](../results/finite_m_refine_20261029/CARDS.json) preserves every item/verdict.",'',
          '| Law | 66 upper add-one rank | 66 lower rank | 66 inside? | 48 upper rank | 48 lower rank | 48 inside? |','| --- | --- | --- | --- | --- | --- | --- |']
        for law in laws:
            a,b=s2[law]['primary'],s2[law]['drop_E1W1'];lines.append(f"| {law} | {frac(a['upper_add_one'])} | {frac(a['lower_add_one'])} | {yes(a['inside'])} | {frac(b['upper_add_one'])} | {frac(b['lower_add_one'])} | {yes(b['inside'])} |")
        band=joint['fitting_band']
        lines += ['', f"**Uniform fitting band: {{{', '.join(band)}}}. Fresh m16 {'replicates' if joint['m16_replicated'] else 'fails to replicate'}** under the unchanged joint rule. The tested band implies approximately **{', '.join(str(joint['approx_bits_per_letter'][law])+' bits/letter ('+law+')' for law in band) or 'no passing bits-per-letter value'}** using12·m. This is conditional bookkeeping for sampled transpositions, not measured key entropy or recovered key size; no interpolation between tested values.",
          f"N1 beats uniform: **{yes(joint['beats_uniform'].get('N1',False))}**; N2: **{yes(joint['beats_uniform'].get('N2',False))}**. Beating requires both FIT and a corner CP95 interval entirely above m16’s interval. No verdict is selected from an unplanned metric.",'',
          f"Descriptive m16 b tail pooled with step92’s256: **{rate(joint['m16_pooled_b_tail'])}**. All512 law/trial/key identities are distinct; pilot excluded.",'',
          'Robustness is descriptive, with no new primary verdict. EN/FI use128 each and ranks4/125, requiring13/128 per structure item. Leave-one-book-out uses the same inverse-ECDF rule at the remaining sample size (ranks ceil(.025n)/ceil(.975n)); these are reanalyses of the same nine books, not independent-book replication.','',
          '| m16 split | n | b tail (CP95) | S2 median [95%] | 66 inside | FIT | Flip from pooled? | Failed card items |','| --- | ---: | --- | --- | --- | --- | --- | --- |']
        for name,z in robust['splits'].items():
            a=z['S2'];lines.append(f"| {name} | {z['n']} | {rate(z['b_tail'])} | {a['median']} [{interval(a['central95'])}] | {yes(a['inside'])} | {yes(z['FITS'])} | {yes(z['fit_flips_from_pooled'])} | {', '.join(z['card']['failed']) or 'none'} |")
        lines += ['', '**Flipping robustness splits:** '+(', '.join(robust['flipping_splits']) or 'none')+'.', '']
        if joint['not_run']:lines += ['Not run under time priority: '+', '.join(joint['not_run'])+'.','']
    else:lines += ['', '**Too weak to tell.** The binding pilot failed; no main or robustness cohort was run.','']
    lines += [f"Validation: **{v['fresh_packets']:,} supplied-key packets / {v['roundtrip_characters']:,} characters**, exact roundtrip,0doubles, exact lengths/83-label range and all36 opening relations on every packet. Cohorts use equal languages/all9books/distinct keys, with source draws paired. All S2 denominators are1152/1120. Independent recomputation of b,T_b,flatness and every S2/per-pair field on20 seeded-random packets passes; max scalar error **{v['max_absolute_scalar_error']:.4g}**. {v['seed_replays']} packets regenerate with every field exact. [VALIDATION.json](../results/finite_m_refine_20261029/VALIDATION.json), [CHECKS.json](../results/finite_m_refine_20261029/CHECKS.json).",'',
      'All production/source/history pins remain unchanged. All new task/temp/cache/bulk writes are local under this task, bulk ignored with size/SHA [manifest](../results/finite_m_refine_20261029/GENERATED_MANIFEST.json) and [reproduction instructions](../results/finite_m_refine_20261029/REPRODUCE.md). One Python controller plus one awaited single-thread Node child, numeric pools1; no helpers left running. No package install/download needed.','',
      'No shared ledger/README/AGENTS/map or other pending file edited; no concurrent step93/step84 output accessed. No raw/cached Eye read/hash,new Eye statistic,private fixture,historical plaintext answer,scratch search,game/save/login,contact,external research post,other-process intervention,system/power settings or power/event logs. The owner98%-plus-proven-equivalence gate is unchanged. Staged artifact-budget check and Git delivery stay inside the same cap.','',
      'NEXT: Test the frozen finite-m fitting band on source variants with motif copies removed and unchanged nine-book sampling, using fresh paired synthetic packets.','']
    (ROOT/'notes/FINITE_M_REFINE_20261029.md').write_text('\n'.join(lines))
    pending=['# Step94 pending Tier1 rows','']
    if pilot['pass_gate']:
        pending += [f"The fresh same-packet card/S2 comparison gives the uniform fitting band {{{', '.join(band)}}}; m16 {'replicates' if joint['m16_replicated'] else 'fails to replicate'}, while N1/N2 beating verdicts are {joint['beats_uniform']}. The nine-book source-conditional synthetic results produce no readable Eye plaintext, fitted key, new Eye statistic or recovery-gate credit.",'',
          '| Tier | Hypothesis / expected observation | Test | Result / numerical evidence |','| --- | --- | --- | --- |',f"| 1 | m12/m20 return contrast is resolvable | Binding64/law pilot,32EN/32FI | PASS: MW(m12>m20) p={pilot['S2_gate']['p']:.12g};8 byte-exact historical packets,4 wrapper keys. |"]
        for law in laws:
            a=s2[law]['primary'];z=joint['cells'][law]
            pending.append(f"| 1 | {law} jointly fits card-v2 and S2 |256 fresh,128EN/128FI,9books,paired source | {'FITS' if z['FITS'] else 'NOTHING under frozen joint rule'}; card failures {', '.join(cards[law]['failed']) or 'none'}; joint {cards[law]['joint'][0]}/256; S2 {a['median']} [{interval(a['central95'])}]; b tail {rate(z['b_tail'])}; corner {rate(z['corner'])}. |")
        pending += [f"| 1 | m16 fit robust to language/book mix | EN/FI and9leave-one-book-out descriptive splits | Flips: {', '.join(robust['flipping_splits']) or 'none'}; no independent-book claim. |"]
    else:pending += [f"The binding pilot is too weak to tell (p={pilot['S2_gate']['p']:.12g}), so main/robustness cohorts were stopped. This synthetic-only run produces no readable Eye plaintext or recovery-gate credit."]
    pending += ['', 'Report: notes/FINITE_M_REFINE_20261029.md; receipts: results/finite_m_refine_20261029/. No cipher SIGNAL or Tier2 promotion; all historical results preserved.','',lines[-2],'']
    (ROOT/'notes/pending/step94_IDEAS_ROWS.md').write_text('\n'.join(pending))
    R.clock('Stage5 report completed checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
