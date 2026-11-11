"""Close COPYEND at the owner's duplicate gate; preserve partial puzzle receipts.

This does not resume a plant, choose another rule, or release new copy ties.
"""
from ce1312_run import *
from ce1312_finish import plot

def dist(v):
    return dict(n=len(v),min=min(v),median=statistics.median(v),mean=statistics.mean(v),max=max(v)) if v else dict(n=0)

def run():
    clock('duplicate_closeout_before')
    assert not (R/'STAGE3.json').exists(),'NEVER_REPLACE_A_COMPLETED_FRESH_RESULT'
    fresh=loadlines(G/'fresh.jsonl');seals=loadlines(G/'fresh_seals.jsonl');cases={r['case'] for r in seals}
    rules=read(R/'FROZEN.json')['rules'];by={rule['name']:[r for r in fresh if r['rule']==rule['name']] for rule in rules}
    assert all(len(rows)==len(cases) and {r['case'] for r in rows}==cases for rows in by.values())
    stats={name:rates(rows) for name,rows in by.items()}
    bins={}
    for name,rows in by.items():
        bb=collections.defaultdict(lambda:[0,0])
        for row in rows:
            for key,val in row['diagnostics']['bins'].items():bb[key][0]+=val[0];bb[key][1]+=val[1]
        bins[name]={key:dict(n=v[0],correct=v[0]-v[1],wrong=v[1],precision=1-v[1]/v[0]) for key,v in bb.items()}
    s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');choice=s2['preferences'][0];chosen=choice['rule']['name'];partial=stats[chosen]
    fs=loadlines(G/'dev_features.jsonl');ef=read(G/'eye_features.json');allfs=[f for r in fs for f in r['features']]+ef
    same=[f for f in allfs if 'rich' in f['window']]
    assert same and all(f['forward_passed_tests']==f['window']['rich'] for f in same)
    proof='notes/CONFLICT_WINDOW_CERTIFICATE_20261101.md'
    duplicate=dict(status='OWNER_DUPLICATE_STOP_LATE_DETECTED',
        owner_rule='Stage0: search for an evidence-based (tested-cell) window end rule or a passed-test window score. If one was already measured, report it and stop.',
        prior_passed_test_score='For every accepted bijective window, forward passed tests equal n minus distinct source glyphs: exactly the existing detector richness score, filtered at>=3.',
        prior_proof=dict(path=proof,pin=pin(ROOT/proof),statement='Step814 proves exact interval richness from predecessor pointers and measures retained windows, threshold controls and complete finite-domain reconstruction.'),
        prior_measurement='notes/IDEAS.md step1085-TRANSPORT records72 guaranteed copy partitions; richness loses0/0/3/15 across four controls. Step814 records146472 maximal intervals and4536 retained windows in8836 finite pairs.',
        existing_native_code=pin(ROOT/'scripts/tt1311_detect.cpp'),
        score_equivalence_checks=len(same),all_match=True,
        initial_search_error='Literal tested-cell/passed-test searches missed the established synonym richness. The initial duplicate precheck was incorrectly passed. The late synonym/code audit found the equivalence after51 completed fresh plants.',
        action='Own fresh helper interrupted through its tracked exec session and collected with exit130. No other process touched. No continuation, replacement plants, new threshold or full fresh pass.',
        completed_fresh=len(cases),remaining_of120=120-len(cases),interrupted_current_plant=1,
        fresh_is_a_stopped_prefix=True,no_full_fresh_claim=True,no_new_hard_ties=True,
        new_endpoint_diagnostic='Tested-end trimming and contamination measurements were generated before the duplicate was recognized. Preserve as provisional outputs; do not credit the passed-test count as new or infer a safe tie set.',
        utc=dt.datetime.now(dt.timezone.utc).isoformat())
    dump('DUPLICATE_STOP',duplicate)
    for name in ('STAGE0','PRECHECK'):
        original=read(R/(name+'.json'));dump(name+'_INITIAL',original)
        original.update(passed=False,computational_replays_passed=True,
            duplicate_gate='FAILED_LATE: existing passed-test score is detector richness; see DUPLICATE_STOP.json')
        dump(name,original)
    start=read(R/'START.json');dump('START_INHERITED_METADATA',start)
    pre=read(R/'PRECHECK_INITIAL.json');start.update(initial_free_bytes=pre['initial_disk_bytes'],owned=pre['owned'],
        duplicate_check='FAILED_LATE; original literal-term check missed richness == passed tests. See DUPLICATE_STOP.',
        metadata_correction='Copied1311 replay-driver prose corrected; initial receipt retained separately; computational output unchanged.')
    dump('START',start)
    dump('STAGE3_INCOMPLETE',dict(status='STOPPED_BY_OWNER_DUPLICATE_GATE',planned=120,completed=len(cases),remaining=120-len(cases),
        rates=stats,precision=bins,passed=False,not_a_full_fresh_estimate=True,
        exact_interval_scope='Exact marginal Clopper-Pearson intervals are descriptive for this stopped, unbalanced prefix; not the predeclared120-plant test. No full gate claim.',
        per_window_scope='Bulk rows retain all implied wrong pairs per failing plant and direct-atom wrong pairs per window.',
        original_outputs_preserved=True,own_helper_exit=130))
    obs=collections.Counter();ctrl=collections.Counter()
    for f in ef:
        obs.update(windows=1,cells=f['window']['n'],forward_passed=f['forward_passed_tests'],reverse_passed=f['reverse_passed_tests'],
            tested_either=sum(f['tested_either']),left_tail=f['left_untested_tail'],right_tail=f['right_untested_tail'])
        ctrl.update(f['control']['counts'])
    eye=dict(observed=dict(obs),random_counts=dict(ctrl),control_reps=256,windows=[compact_feature(f) for f in ef],
        comparison='Descriptive selected-window comparison, not a detector-adjusted p-value. Full-span random passed tests use unchanged first-observed anchors after conflicts; whole-pass likelihood requires no conflict.')
    dump('EYE_EVIDENCE',eye)
    windows=loadlines(G/'stage1_windows.jsonl')[0]['windows'];categories={}
    for cat,counts in s1['categories'].items():
        rr=[r for r in windows if r['cell_categories'].get(cat,0)]
        categories[cat]=dict(cells=counts,window_distributions={k:dist([r[k] for r in rr]) for k in ('left_untested_tail','right_untested_tail','forward_passed_tests','reverse_passed_tests')})
    dump('EVIDENCE_LABELS',dict(categories=categories,spurious_whole_windows=s1['window_distributions'].get('spurious_window'),
        overextension_pair_coverage=s1['overextension_pair_coverage'],status='PROVISIONAL_DIAGNOSTIC_BEFORE_LATE_DUPLICATE_STOP',
        caveat='Cells partition by category; mixed windows appear in multiple distribution rows. True-copy means pre-edit projected equality components.'))
    safe=read(OLD/'SAFE_TIES.json');cov=s1['overextension_pair_coverage']
    dump('EVIDENCE_TIES',dict(status='WITHHELD_OWNER_DUPLICATE_STOP',new_ties_released=False,ties_grouped_by_window=[],per_tie_weight=None,
        reason='Full fresh120 was stopped under the explicit Stage0 duplicate rule; no replacement or partial gate is substituted.',
        provisional_best_rule=choice['rule'],provisional_eye_copy_ties=choice['eye']['independent_copy_ties'],
        provisional_eye_free_classes=choice['eye']['free_classes'],provisional_dev_zero_wrong=choice['dev']['zero_wrong'],
        incomplete_fresh_plants=len(cases),incomplete_fresh_rates=stats,
        lanes1_2_use='Keep1311 SAFE_TIES only as existing retractable preferences, by its original contract. No hard copy ties or new COPYEND weights.',
        active_reference='results/tietrim_1311_20261111/SAFE_TIES.json',active_copy_ties=51,active_total_independent_ties=177,active_free_classes=850,
        recovery_gate_credit=0,no_eye_key_fit=True,no_readable_eye_text=True))
    plot()
    # Add only the requested fact59 and one solver-lane line, preserving all
    # earlier facts and shared ledger/map files.
    mean=ctrl['forward_passed']/(18*256);nctrl=18*256
    tests=[f['forward_passed_tests'] for f in ef];left=[f['left_untested_tail'] for f in ef];right=[f['right_untested_tail'] for f in ef]
    likelihoods=[f['control']['chance_pass_likelihood'] for f in ef]
    fact=f'''59. **COPYEND1312 — late duplicate stop; no new validated ties.** The existing detector's richness score is exactly its forward passed-test count (`n-distinct`), already proved/measured in step814 and used/measured in1085. The required Stage0 duplicate stop was recognized late after a literal-term search missed this synonym; the own fresh helper was stopped/collected, with **{len(cases)}/120** plants completed. Before recognition, tested-end tails cover **2592/2709 (95.68%)** selected and **1341/1376 (97.46%)** intersection overextension attributions on60 dev plants. No one of six rules reaches58/60 with30 Eye copy ties. Best provisional rule trims to tested ends, requires≥4 tests and redundant alignment support: **52/60 dev, {partial['zero_wrong']}/{len(cases)} stopped-prefix fresh zero-wrong**,60 provisional Eye copy ties/841 free classes. This is **not** the full frozen fresh test and supplies no new hard-tie or calibrated-weight hand-off. Eyes'18 windows contain{obs['cells']} cell occurrences, **{obs['forward_passed']} forward/{obs['reverse_passed']} reverse passed tests**,{obs['tested_either']} cells tested in either direction; tests/window{min(tests)}–{max(tests)}, untested left/right tail totals{sum(left)}/{sum(right)} (ranges{min(left)}–{max(left)}/{min(right)}–{max(right)}). Same-body/length random control:256/window, mean{mean:.3f} forward passes, {ctrl['whole_pass']}/{nctrl} whole-bijection passes; per-window descriptive likelihood{min(likelihoods):.4f}–{max(likelihoods):.4f}, not detector-adjusted significance. Six seeds/48 prior scores,940 Eye repairs, SAFE_TIES177/51/850, all-law round trips and independent occurrence/graph checks pass; the novelty precheck failed. **Lanes1–2 retain1311 SAFE_TIES only as existing retractable preferences; no new COPYEND set is released.** No readable Eye text, Eye key fit, decoder or recovery-gate credit. [Report](COPYEND_20261111.md), [duplicate evidence](../results/copyend_1312_20261111/DUPLICATE_STOP.json), [window evidence](../results/copyend_1312_20261111/EYE_EVIDENCE.json), [withheld hand-off](../results/copyend_1312_20261111/EVIDENCE_TIES.json).

'''
    lane='''- **COPYEND1312, lanes1–2:** no new tie set or weights are released: the required duplicate gate failed late because passed tests equal the already measured detector richness score; fresh120 stopped at51 plants. Keep [1311 SAFE_TIES](../results/tietrim_1311_20261111/SAFE_TIES.json) only as existing retractable preferences (51 copy ties/850 free classes). Hard copy ties require a fresh pass; no such pass occurred. See fact59.

'''
    p=ROOT/'notes/EYE_FACTS.md';text=p.read_text();assert '59. **COPYEND1312' not in text
    marker='## Constraints for the solver lanes';assert marker in text
    p.write_text(text.replace(marker,fact+marker+'\n\n'+lane,1))
    table='\n'.join(f"|{i}|{r['rule']['name'].replace('tested_ends','ends')}|{r['dev']['zero_wrong']}/60|{r['dev']['mean_wrong_pairs']:.3f}|{r['eye']['independent_copy_ties']}|{r['eye']['free_classes']}|" for i,r in enumerate(s2['curve'],1))
    report=f'''# COPYEND — step1312, lane3

**Stopped under the owner's duplicate gate. The forward passed-test score is the existing detector richness count, already certified/measured in step814 and measured in1085. The initial search missed the synonym; recognition came after51 fresh plants. No new tie set is released.** No readable Eye text appeared; no Eye key fit, decoder or recovery-gate run occurred.

The task explicitly says: “If one was already measured, report it and stop.” [Step814](CONFLICT_WINDOW_CERTIFICATE_20261101.md) proves interval richness is the number of predecessor pointers inside the interval, and measures8,836 finite pairs/146,472 maximal intervals/4,536 retained windows. For every accepted bijection this equals `n-distinct`, exactly forward passed tests and the existing≥3 detector filter. IDEAS'1085-TRANSPORT also measures richness losses0/0/3/15 on72 guaranteed copy partitions. All{len(same)} available dev/Eye score comparisons agree. This does not show that the proposed endpoint calibration itself was previously done; it triggers the task's separate **passed-test score** stop condition. [Duplicate receipt](../results/copyend_1312_20261111/DUPLICATE_STOP.json).

**Provisional results generated before the late stop:** untested end tails cover **2592/2709 (95.68%)** selected and **1341/1376 (97.46%)** intersection overextension attributions. These use1311's dependent first-wrong-link paths. Of117/35 remaining attributions,114/32 are untested in both directions but lie inside the retained span. [Cell/window distributions](../results/copyend_1312_20261111/EVIDENCE_LABELS.json) give tested shares, both tails and passed tests for true-copy, overextension and spurious cells/windows.

Left trimming keeps the earliest reverse-tested cell; right trimming keeps the latest forward-tested cell. All rules retain1310 intersection atoms before closure. Redundant support survives deletion of every body-pair/offset group; nested windows count once. Six development-only rules were evaluated:

|Plot id|Rule|Dev zero wrong|Mean wrong pairs|Eye copy ties|Free classes|
|---|---|---:|---:|---:|---:|
{table}

[Plot against1311](../results/copyend_1312_20261111/TRADEOFF.svg). No rule meets58/60 plus30 Eye copy ties. Rules4/6 were frozen as the best two preferences; the chance-cut companion gives the same completed-prefix outcomes. Their best provisional hand-off size is60 copy ties/186 total independent ties/841 free classes; **do not substitute it for validated weights**.

**Fresh test incomplete by rule, not by time or missing implementation:** both rules have **{partial['zero_wrong']}/{len(cases)}** zero-wrong completed plants. Remaining plants:69 (one interrupted before sealing,68 not started). The own helper was interrupted through its tracked session and collected with exit130. No replanting or replacement gate occurred. [Stopped-prefix rates/bins](../results/copyend_1312_20261111/STAGE3_INCOMPLETE.json) and hashed bulk preserve every completed result, all implied wrong pairs per failing plant and direct wrong pairs per window. This unbalanced stopped prefix is **not** the planned120-plant validation; no full fresh rate or calibrated Eye weights are claimed.

**Eyes versus random alignments:**18 windows/{obs['cells']} cell occurrences;{obs['forward_passed']} forward and{obs['reverse_passed']} reverse passed tests;{obs['tested_either']} cells tested either way. Tests/window{min(tests)}–{max(tests)}; untested left/right tails total{sum(left)}/{sum(right)}, ranges{min(left)}–{max(left)}/{min(right)}–{max(right)}. The256 same-body/same-length controls per window average{mean:.3f} forward passes;{ctrl['whole_pass']}/{nctrl} pass the whole bijection. Per-window smoothed chance likelihoods range{min(likelihoods):.4f}–{max(likelihoods):.4f}. This selected-window comparison is descriptive, **not a detector-adjusted p-value**. [Window evidence](../results/copyend_1312_20261111/EYE_EVIDENCE.json).

**Lanes1–2:** retain [1311 SAFE_TIES](../results/tietrim_1311_20261111/SAFE_TIES.json) only as existing retractable preferences:51 copy ties,177 total independent ties,850 free classes. [EVIDENCE_TIES](../results/copyend_1312_20261111/EVIDENCE_TIES.json) explicitly withholds new ties/weights. Hard ties need a fresh pass; none occurred. Keep the owner98%+proven-equivalence gate unchanged.

Correctness controls pass: six seeds match1310 and48 prior1311 rule scores; all940 Eye repairs reproduce724 classes/641 pairs; SAFE_TIES177/51/850 and all four supplied-key law round trips replay. Independent occurrence/graph checks pass21,170 labels and366 rule partitions, including retraction-graph equality. Stage0/PRECHECK now record the **failed novelty gate**, with their initial premature passes preserved separately. Answer-free outputs were hashed before scoring; no OS-isolated answer compartment is claimed.

Start09:06:50Z;9,000s cap, one worker, initial disk10.34GiB/6GiB launch floor. All UTC seconds charged. Historical inputs stay read-only; bulk/cache only ignored `generated/ce1312`. No private fixture, other job/process, game/account, system setting or external research post was accessed. Shared ledger/map files remain lane1-owned. [Reproduction and stop caveat](../results/copyend_1312_20261111/REPRODUCE.md).

NEXT: Define a nonduplicate endpoint-only comparison against the established richness baseline before authorizing more plants.
'''
    (ROOT/'notes/COPYEND_20261111.md').write_text(report)
    pending=f'''The tested-end experiment was stopped when a late synonym check found that its passed-test score was already measured as detector richness. No readable Eye text or new validated tie set appeared; the completed diagnostic outputs and51-plant stopped prefix are preserved.

|Tier / step|Hypothesis|Test|Result / numbers|Scope|
|---|---|---|---|---|
|Tier1 /1312-COPYEND /late duplicate stop|Tested-cell endpoints yield safe copy ties.|Required duplicate check missed richness synonym initially; step814 proof/measurements and1085 richness measurements later found.|DUPLICATE_STOP: no credit for passed-test score; own fresh worker stopped/collected at51/120. No new weights/ties released.|User explicitly required stop if a passed-test window score had already been measured.|
|Tier1 /1312-diagnostics /provisional|Untested tails explain overextension.|60 existing dev plants; six rules and partial fresh prefix before late duplicate recognition.|Tails2592/2709=95.68% selected,1341/1376=97.46% intersection. Best dev52/60, stopped-prefix fresh{partial['zero_wrong']}/51; potential60 Eye copies/841 classes, unvalidated.|Retain1311 SAFE_TIES retractably:51 copies/850 classes. No readable Eye text, fitted key or recovery-gate credit. notes/COPYEND_20261111.md; results/copyend_1312_20261111/.|
'''
    (ROOT/'notes/pending/step1312_IDEAS_ROWS.md').write_text(pending)
    for p in read(R/'FROZEN.json')['code_pins']+[read(R/'FROZEN.json')['source_pin']]:assert pin(ROOT/p['path'])==p
    for p in read(R/'PRECHECK_INITIAL.json')['input_pins']+read(R/'PINS.json')['inputs']:assert pin(ROOT/p['path'])==p
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in sorted(G.iterdir()) if p.is_file() and p.name!='.gitignore'],
        reproduction='REPRODUCE.md; do not restart the stopped fresh campaign under this task. A fresh start clock and new owner direction are required for any new experiment.',
        dependencies='Python3.12, scipy, python-sat, matplotlib, Apple clang++; no new installs.',
        stop='Original scientific code and frozen outputs preserved. ce1312_close.py is a reporting-only closeout, not a new solver/threshold.'))
    clock('duplicate_closeout_checkpoint',completed_fresh=len(cases),no_new_ties=True)
    dump('FINAL',dict(status='STOPPED_OWNER_DUPLICATE_GATE_LATE',scientific_task_complete=False,authorized_closeout_complete=True,
        completed_fresh=len(cases),planned_fresh=120,dev_zero_wrong=52,partial_fresh_zero_wrong=partial['zero_wrong'],
        no_readable_eye_text=True,no_eye_key_fit=True,no_new_tie_set=True,active_reference_copy_ties=51,active_reference_free_classes=850,
        charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),all_helpers_collected=True,
        historical_and_frozen_pins_unchanged=True,implementation_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ce1312_*'))]))

if __name__=='__main__':run()
