"""Independent saved-output audit and compact COPYVAL puzzle hand-off notes."""
from cv1314_common import *
from cv1314_generator import corpora, source
from cv1314_load import load
import collections, math, csv

def lines(p):return [json.loads(s) for s in Path(p).read_text().splitlines()]

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def audit():
    clock('delivery_audit_before')
    fr=read(R/'FROZEN.json');s2=read(R/'STAGE2.json');h=read(R/'COPY_TIES_WEIGHTED.json')
    seals=lines(G/'fresh_seals.jsonl');outputs=lines(G/'fresh_outputs.jsonl');rows=lines(G/'fresh.jsonl');corpus=corpora()
    assert len(seals)==len(outputs)==120 and len(rows)==240
    assert len({r['seed'] for r in seals})==120
    lookup={(r['case'],r['rule']):r for r in rows};wrongchecks=0;windowchecks=0;pairtable=collections.Counter();bins={}
    for out,seal in zip(outputs,seals):
        assert out['case']==seal['case'] and out['seed']==seal['seed']
        assert digest(out['outputs'])==seal['outputs_sha256'] and digest(out['window_units'])==seal['windows_sha256'] and digest(out['features'])==seal['features_sha256']
        # Only source text is regenerated. No fitted chart-repair computation
        # is rerun, so all original runtime caps and sealed outputs survive.
        anyrow=lookup[out['case'],fr['rules'][0]['name']]
        _,body=corpus[anyrow['language']][anyrow['book_index']]
        text,_=source(body,out['seed'],anyrow['source'],q=.5)
        for rule in fr['rules']:
            name=rule['name'];rr=lookup[out['case'],name];parts=out['outputs'][name]
            wrong=0;totalpairs=0
            for group in parts:
                counts=collections.Counter(text[b][t] for b,t in group);n=len(group);pairs=n*(n-1)//2
                totalpairs+=pairs;wrong+=pairs-sum(v*(v-1)//2 for v in counts.values())
            assert wrong==rr['wrong_pairs'] and totalpairs==rr['tied_pairs'] and (wrong==0)==rr['zero_wrong'];wrongchecks+=1
            bs=bins.setdefault(name,{key:dict(windows=0,wrong_windows=0,kept_ties=0,wrong_pairs=0) for key in s2['bins'][name]})
            for w,diag in zip(out['window_units'][name],rr['windows']):
                assert w['window_id']==diag['window_id']
                wrong=sum(text[a[0]][a[1]]!=text[b[0]][b[1]] for a,b in w['ties'])
                assert wrong==diag['wrong_pairs'] and len(w['ties'])==diag['kept_ties'] and bool(wrong)==diag['any_wrong'];windowchecks+=1
                b=bs[w['bin']];b['windows']+=1;b['wrong_windows']+=bool(wrong);b['kept_ties']+=len(w['ties']);b['wrong_pairs']+=wrong
    for name,bb in bins.items():
        for key,b in bb.items():
            expected=s2['bins'][name][key]
            assert all(expected[k]==v for k,v in b.items())
            assert expected['smoothed_any_wrong_window']==(b['wrong_windows']+.5)/(b['windows']+1)
            assert expected['smoothed_wrong_pairs_per_kept_tie']==(b['wrong_pairs']+.5)/(b['kept_ties']+1)
    loaded=load();assert loaded['classes']==h['classes'] and loaded['free_classes']==h['free_classes']
    assert (R/'HARD_TIES.json').exists()==s2['hard_bar_passed']
    retracted=[]
    for w in h['windows']:
        r=load(dropped_windows=[w['window_id']]);expect=next(x for x in read(R/'STAGE3.json')['independent_window_retraction_checks'] if x['window_id']==w['window_id'])
        assert r['independent_copy_ties']==expect['copy_ties_after_retraction']
        assert r['retraction_cost']==w['retraction_cost'];retracted.append(w['window_id'])
    empty=load(dropped_windows=[w['window_id'] for w in h['windows']]);assert empty['independent_copy_ties']==0 and empty['free_classes']==901
    assert all(pin(ROOT/p['path'])==p for p in fr['input_pins']+fr['code_pins'])
    dump('VERIFICATION',dict(passed=True,fresh_output_and_feature_seals=120,independent_class_histogram_pair_scores=wrongchecks,
        independent_window_pair_scores=windowchecks,all_bin_counts_and_smoothing_recounted=True,
        loader_full_partition=True,loader_individual_retractions=retracted,loader_all_retracted_background_classes=901,
        all_fresh_supplied_key_roundtrips=sum(r['roundtrip']['known_key_plaintext_roundtrip'] for r in rows[::2]),
        historical_and_frozen_pins_unchanged=True,no_scientific_repair_reruns=True,no_eye_key_fit=True,no_readable_eye_text=True))
    novelty_paths=['notes/CONFLICT_WINDOW_CERTIFICATE_20261101.md','notes/COPYTRANSPORT_20261105.md','notes/TIECORE_20261111.md',
        'notes/TIETRIM_20261111.md','notes/COPYEND_20261111.md','notes/IDEAS.md']
    dump('NOVELTY',dict(exact_paired_comparison_previously_measured=False,paths=[pin(ROOT/p) for p in novelty_paths],
        distinction='814 exact richness proof and1085 richness transport are reused baselines.1310 untrimmed core/1311 fixed-margin trim/1312 tested ends did not pair trim-on versus trim-off at equal3/4/5 richness and redundant support. This experiment adds that exact paired tradeoff and one new120-plant calibration; no new score or cipher family is claimed.',
        closed_line='No further copy-tie refinement proposed; hand off the frozen weights to solver practice.'))
    with (R/'FRESH_WINDOW_RATES.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['rule','bin','windows','wrong_windows','kept_direct_ties','wrong_direct_pairs','smoothed_pair_error_rate','smoothed_any_window_error','retraction_cost'])
        for name,bb in s2['bins'].items():
            for key,b in bb.items():writer.writerow([name,key,b['windows'],b['wrong_windows'],b['kept_ties'],b['wrong_pairs'],b['smoothed_wrong_pairs_per_kept_tie'],b['smoothed_any_wrong_window'],b['retraction_cost']])
    with (R/'EYE_WINDOW_WEIGHTS.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['window_id','passed_tests','tested_span','untested_tails','redundant_min','kept_direct_ties','bin','fresh_windows','fresh_wrong_windows','fresh_ties','fresh_wrong_pairs','smoothed_pair_error','smoothed_any_window_error','retraction_cost'])
        for w in h['windows']:
            b=w['fresh_bin_counts'];writer.writerow([w['window_id'],w['passed_tests'],w['tested_span'],w['untested_tails'],w['redundant_count'],w['kept_ties'],w['bin'],b['windows'],b['wrong_windows'],b['kept_ties'],b['wrong_pairs'],w['wrong_pairs_per_kept_tie'],w['error_weight'],w['retraction_cost']])
    clock('delivery_audit_checkpoint',pair_scores=wrongchecks,window_scores=windowchecks,loader_retractions=len(retracted))

def percent_interval(x):return f"{100*x[0]:.1f}–{100*x[1]:.1f}%"

def documents():
    clock('documents_before')
    s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');h=read(R/'COPY_TIES_WEIGHTED.json');fr=read(R/'FROZEN.json');verified=read(R/'VERIFICATION.json')
    on=next(r['name'] for r in fr['rules'] if r['endpoint_trim']);off=next(r['name'] for r in fr['rules'] if not r['endpoint_trim']);a=s2['rates'][on];b=s2['rates'][off];p=s2['paired']
    hard='passed' if s2['hard_bar_passed'] else 'failed'
    use_status='conditional hard-bar-passing copy ties, also grouped for retraction' if s2['hard_bar_passed'] else 'weighted, whole-window retractable preferences'
    heading='**Endpoint trimming fails the declared added-value tradeoff; it improves reliability but discards too many Eye ties.**'
    if s1['endpoint_adds_value']:heading='**Endpoint trimming passes the declared added-value tradeoff.**'
    text=['# COPYVAL — step1314, lane3','',heading+f" The fresh hard-tie bar **{hard}**. Hand off **{h['independent_copy_ties']} copy ties / {h['free_classes']} free classes** as {use_status}. No readable Eye text appeared; no Eye key, decoder or recovery gate was fitted/run.",'',
        'The endpoint rule is1312’s earliest reverse-tested through latest forward-tested cell. At each richness threshold, both arms use the same1310 listed-intersection atoms and redundant body-pair/offset support. Richness (`n-distinct`) is the established814/1085 score, reused explicitly. No earlier exact paired comparison was found in814/1085/1310–1312 or IDEAS.','',
        '|Richness|Trim off: zero-wrong / mean wrong / Eye ties / classes|Trim on: zero-wrong / mean wrong / Eye ties / classes|','|---:|---|---|']
    for k in (3,4,5):
        cs=[next(c for c in s1['curve'] if c['rule']['min_tests']==k and c['rule']['endpoint_trim']==onoff) for onoff in (False,True)]
        text.append('|'+str(k)+'|'+'|'.join(f"{c['dev']['zero_wrong']}/60 / {c['dev']['mean_wrong_pairs']:.3f} / {c['eye']['independent_copy_ties']} / {c['eye']['free_classes']}" for c in cs)+'|')
    text+=['',
        'At thresholds3/4/5, trimming gains24/15/10 zero-wrong plants but retains71.4%/74.1%/74.1% of Eye ties. None satisfies ≥4 extra successes with ≥90% ties, or ≥10 extra ties with no fewer successes. “Adds no value” is this declared tradeoff verdict, not a claim of zero reliability benefit. Means use59 resolved dev plants; the unresolved minimum fails in/60.', '',
        'Stage0 exactly replays rule4:52/60,0.458 mean wrong,60 Eye ties/841 classes;1311 trim4 redundant:46/60,51 ties. All940 Eye repairs reproduce724 classes/641 pairs; both supplied-key controls pass. Stage1 independently checks366 graph partitions. The best trim-on cell with≥30 Eye ties is richness5; it and its untrimmed partner were frozen with code/input hashes before fresh plants.','',
        f"**Fresh120, paired:** trim-on **{a['zero_wrong']}/120**, Wilson95 **{percent_interval(a['wilson95'])}**, mean wrong **{a['mean_wrong_pairs']:.3f}**; trim-off **{b['zero_wrong']}/120**, **{percent_interval(b['wilson95'])}**, mean wrong **{b['mean_wrong_pairs']:.3f}**. Difference **{p['zero_wrong_count_difference']:+d} plants ({p['percentage_point_difference']:+.2f} percentage points)**; discordant on-only/off-only **{p['trim_on_only']}/{p['trim_off_only']}**, exact two-sided McNemar **p={p['mcnemar_exact_two_sided_p']:.6g}**. Unresolved minima **{a['unresolved']}/120** fail; error means use **{a['resolved']}** resolved outputs. **{s2['enumeration_caps']}** alternative enumerations cap; their cores remain listed-only. The separate1312 stopped prefix is45/51 per rule, excluded from all new estimates.",'',
        f"The ≥116/120 plus≥30-copy-tie hard bar **{hard}**; "+('`HARD_TIES.json` is released conditionally.' if s2['hard_bar_passed'] else '**no HARD_TIES file is written**.')+f" Frozen hand-off ranking selects **{h['rule']['name']}**: **{len(h['windows'])} windows**, **{h['independent_copy_ties']} independent copy ties** beyond126 background, **{h['independent_ties']} total / {h['free_classes']} classes**. Do not union prior copy sets.",'',
        '[COPY_TIES_WEIGHTED.json](../results/copyval_1314_20261111/COPY_TIES_WEIGHTED.json) groups direct ties by whole window. Six frozen bins combine passed tests, tested span, untested tails and redundant count; [STAGE2](../results/copyval_1314_20261111/STAGE2.json) gives each rule’s fresh counts/rates. Jeffreys smoothing is `(wrong+.5)/(ties+1)` for direct pair errors and `(wrong_windows+.5)/(windows+1)` for any window error; retraction cost is `−log(window_error)`. Weights are dependent source/key-prior estimates, not authenticated Eye probabilities. [Loader](../scripts/cv1314_load.py) rebuilds closure after retraction; full, every single-window and all-window deletion checks pass.','',
        f"Start **09:51:55Z**; elapsed UTC is conservatively charged awake against9000s, one worker, initial46.92GiB/6GiB launch floor. Fresh seeds are unique across all120 plants and exclude1312’s51; exact four1279 books, no1298 works. All120 physical/key round trips,240 independent pair-score replays and{verified['independent_window_pair_scores']} window-score replays pass. Both outputs are saved/hash-sealed before scoring; this is algorithmic separation in one process. [Reproduction/pins/bulk](../results/copyval_1314_20261111/REPRODUCE.md). No private fixture, other process/job, account, game, installation, external research post, settings or shared-ledger/map write. Owner98%+equivalence gate unchanged, zero credit. **The copy-tie calibration line is closed.**",'',
        'NEXT: Benchmark lane1’s retractable-window solver on fresh synthetic plants using the frozen COPYVAL groups and costs.','']
    populated={n:{k:b for k,b in bb.items() if b['windows']} for n,bb in s2['bins'].items()}
    selected_bin=h['windows'][0]['fresh_bin_counts']
    bin_note=f"Only one frozen bin is populated per rule ({list(populated[h['rule']['name']])}); all seven Eye windows share it. Selected-bin raw counts: {selected_bin['wrong_pairs']}/{selected_bin['kept_ties']} wrong direct pairs and {selected_bin['wrong_windows']}/{selected_bin['windows']} any-error windows; smoothed rates {selected_bin['smoothed_wrong_pairs_per_kept_tie']:.8f} and {selected_bin['smoothed_any_wrong_window']:.8f}, cost {selected_bin['retraction_cost']:.6f}. No between-window risk differentiation is validated."
    text.insert(-3,bin_note)
    (ROOT/'notes/COPYVAL_20261111.md').write_text('\n'.join(text))
    fact=f"60. **COPYVAL1314 — endpoint trim fails the declared value tradeoff; fresh weighted hand-off.** Dev at richness3/4/5: trim-off22/37/45 of60 zero-wrong with84/81/81 Eye copy ties; trim-on46/52/55 with60/60/60. Trimming improves reliability but loses25.9–28.6% of ties, so no paired cell meets≥4 extra successes at≥90% ties or≥10 extra ties with no fewer successes. Frozen richness5 fresh120: on{a['zero_wrong']}/120 (Wilson95 {percent_interval(a['wilson95'])}), off{b['zero_wrong']}/120 ({percent_interval(b['wilson95'])}); mean wrong{a['mean_wrong_pairs']:.3f}/{b['mean_wrong_pairs']:.3f} on{a['resolved']} resolved, unresolved{a['unresolved']} fail. Paired difference{p['zero_wrong_count_difference']:+d}, on-only/off-only{p['trim_on_only']}/{p['trim_off_only']}, exact McNemar p={p['mcnemar_exact_two_sided_p']:.6g}. Hard bar≥116/120 plus30 ties {hard}; weighted set **{h['independent_copy_ties']} copy ties/{h['free_classes']} classes**, {len(h['windows'])} whole-window groups, six frozen feature bins with fresh Jeffreys error rates and−log(error) retraction costs.1312’s45/51 stopped prefix stays separate. Stage0 exactly reproduces52/60 and46/60,940 repairs724/641,two supplied-key round trips;366 independent dev/Eye partitions,120 fresh round trips and loader/retraction replay pass. Listed-only caps remain disclosed; finite source/key-prior weights authenticate no Eye text. No readable text, Eye key fit or recovery-gate credit. **Copy-tie calibration line closed; use only retractable preferences.** [Report](COPYVAL_20261111.md), [hand-off](../results/copyval_1314_20261111/COPY_TIES_WEIGHTED.json), [rates](../results/copyval_1314_20261111/STAGE2.json)."
    fact=fact.replace('use only retractable preferences.', 'conditional hard-bar pass; recovery gate still separate.' if s2['hard_bar_passed'] else 'use only retractable preferences.')
    ef=ROOT/'notes/EYE_FACTS.md';old=ef.read_text();marker='\n## Constraints for the solver lanes\n';assert '\n60. **COPYVAL1314' not in old and marker in old
    line=f"- **COPYVAL1314, lanes1–2:** replace prior copy preferences with [COPY_TIES_WEIGHTED](../results/copyval_1314_20261111/COPY_TIES_WEIGHTED.json): **{h['independent_copy_ties']} copy ties/{h['free_classes']} free classes**, fresh selected{h['fresh']['zero_wrong']}/120; hard bar {hard}. Load `windows[].ties` and charge each `retraction_cost` once per whole window, rebuilding background plus remaining direct groups after deletion; [loader](../scripts/cv1314_load.py). Six-bin errors are conditional synthetic estimates, never authenticated Eye probabilities. Keep background/source guards separate; do not union1310/1311 copy sets or infer Eye recovery permission. See fact60.\n"
    ef.write_text(old.replace(marker,'\n'+fact+'\n'+marker+'\n'+line,1))
    pending=ROOT/'notes/pending/step1314_IDEAS_ROWS.md'
    pending.write_text(f"# Step1314 lane3 Tier1 hand-off\n\nEndpoint trimming improves development reliability but fails the declared added-value tradeoff because it discards too many Eye ties. The new120-plant paired calibration releases {h['independent_copy_ties']} weighted copy ties in{len(h['windows'])} retractable windows, with{h['free_classes']} free classes, while the hard-tie bar {hard} and no readable Eye text appeared.\n\n|Step/Tier|Question|Result|Receipt|\n|---|---|---|---|\n|1314/Tier1/paired|Does endpoint trim add value over identical richness/support?|NO by declared tradeoff: off22/37/45 vs on46/52/55 of60; Eye ties84/81/81 vs60/60/60. Richness is reused814/1085, exact pairing new.|notes/COPYVAL_20261111.md; results/copyval_1314_20261111/DEV_GRID.csv|\n|1314/Tier1/fresh|Fresh richness5 paired error incidence and window weights?|On{a['zero_wrong']}/120 Wilson95 {percent_interval(a['wilson95'])}; off{b['zero_wrong']}/120 {percent_interval(b['wilson95'])}; difference{p['zero_wrong_count_difference']:+d}, McNemar p={p['mcnemar_exact_two_sided_p']:.6g}; six frozen bins, stopped1312 prefix excluded.|results/copyval_1314_20261111/STAGE2.json; FROZEN.json|\n|1314/Tier1/solver|Can copy preferences be handed off with fresh retraction weights?|{h['independent_copy_ties']} copy ties/{h['free_classes']} classes,{len(h['windows'])} whole-window groups; hard bar {hard}; no Eye fit or recovery-gate credit. COPY-TIE CALIBRATION CLOSED.|results/copyval_1314_20261111/COPY_TIES_WEIGHTED.json; scripts/cv1314_load.py|\n|1314/Tier1/replay|Do historical and sealed fresh results replay?|PASS940 Eye repairs724/641; historical52/60 and46/60;366 graph partitions;120 supplied-key round trips;240 independent pair scores; all-window loader/retraction replay.|results/copyval_1314_20261111/VERIFICATION.json|\n\nNEXT: Benchmark lane1’s retractable-window solver on fresh synthetic plants using the frozen COPYVAL groups and costs.\n")
    clock('documents_checkpoint',report_words=len(' '.join(text).split()),hard=hard)

if __name__=='__main__':
    audit();documents()
