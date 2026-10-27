"""Compact reporting/verification for the authorized October27 audit."""
import ast
from collections import defaultdict
import csv
import itertools
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import lag83_and_progressive_form_20261027 as f

OUT,GEN,ROOT = f.OUT,f.GEN,f.ROOT
NEXT = 'Separate cycle-coordinate recovery from letter naming on fresh pure-progressive synthetic controls, using maximum read-bank coverage before language scoring.'


def tables():
    f.clock('Before compact tables stage')
    p2 = f.read(OUT/'PART2.json')
    eye = p2['eye']
    with (OUT/'ADJACENCY_SPECTRUM.csv').open('x',newline='') as h:
        w = csv.writer(h)
        w.writerow(['d','eye_count','opportunities','eye_rate','euler_null_mean','euler_null_q025','euler_null_q975',
                    'frozen_generic_mean','frozen_cycle83_mean','fresh_generic_mean','fresh_cycle83_mean','ordinary_null_mean'])
        for d in range(41):
            e = eye['null_count_summaries'][d]
            w.writerow([d,eye['counts'][d],eye['opportunities'][d],eye['rates'][d],e['mean'],e['q025'],e['q975']]+
                [p2['groups'][g]['count_means'][d] for g in ['frozen_generic_pooled','frozen_cycle83_pooled',
                  'fresh_generic_pooled','fresh_cycle83_pooled','ordinary_nulls']])
    rows = f.read(OUT/'CARRIERS.json')['carriers']
    with (OUT/'LAG83_CARRIERS.csv').open('x',newline='') as h:
        w = csv.writer(h)
        w.writerow(['id','label','body_a','time_a_from_c1_zero','c1_column_a','body_b','time_b_from_c1_zero','c1_column_b','within'])
        for i,r in enumerate(rows,1):
            w.writerow([i,r['label'],r['a'],r['a_time'],r['a_c1'],r['b'],r['b_time'],r['b_c1'],r['within']])
    f.put(OUT/'TABLES.json',dict(rows_spectrum=41,rows_carriers=26,
        pins=[f.pin(OUT/'ADJACENCY_SPECTRUM.csv'),f.pin(OUT/'LAG83_CARRIERS.csv')],clock=f.clock('Tables checkpoint')))


def controls():
    f.clock('Before independent diagnostic checks')
    old = f.read(OUT/'FROZEN_COHORTS.json')
    checked = 0
    for row in old['plants']:
        ct,cut = f.load_packet(f.OLD/'generated/screen'/f"{row['id']}.txt")
        raw,opp = f.counts(ct,cut)
        assert row['counts']==raw and old['opportunities']==opp
        checked += 1
    for row in old['ordinary_nulls']:
        ct,cut = f.load_packet(f.OLD/'generated/screen'/f"null_{row['id']}.txt")
        raw,opp = f.counts(ct,cut)
        assert row['counts']==raw and old['opportunities']==opp
        checked += 1
    ct,cut = f.load_packet(f.OLD/'generated/screen/eye.txt')
    raw,opp = f.counts(ct,cut)
    assert raw==f.read(OUT/'EYE_ADJACENCY.json')['counts']
    # Exact minimum number of dirty OUTPUT endpoints needed to cover d1 pairs.
    edges = defaultdict(set)
    for a,b in itertools.combinations(range(9),2):
        for t in range(cut[a],len(ct[a])):
            for u in [t-1,t+1]:
                if cut[b]<=u<len(ct[b]) and ct[a][t]==ct[b][u]:
                    x,y = ((a,t),(b,u)) if t%2==0 else ((b,u),(a,t))
                    edges[x].add(y)
    matched = {}
    def visit(x,seen):
        for y in edges[x]:
            if y in seen:
                continue
            seen.add(y)
            if y not in matched or visit(matched[y],seen):
                matched[y] = x
                return True
        return False
    matching = sum(visit(x,set()) for x in edges)
    fresh = f.read(OUT/'FRESH_COHORTS.json')['rows']
    proof = dict(fresh_cases=len(fresh),characters=len(fresh)*1027,
                 clean_d1_pairs=sum(x['clean_counts'][1] for x in fresh),
                 clean_output_fraction_post=sum(x['clean_outputs_post'] for x in fresh)/sum(x['outputs_post'] for x in fresh),
                 clean_output_fraction_early40=sum(x['clean_outputs_early40'] for x in fresh)/sum(x['outputs_early40'] for x in fresh))
    f.put(OUT/'DIAGNOSTIC_CHECKS.json',dict(status='PASS',independent_frozen_packet_counts=checked+1,
        cells_compared=(checked+1)*41,eye_d1_edges=sum(map(len,edges.values())),
        minimum_dirty_output_endpoints=matching,method='Adjacent times form a bipartite graph by time parity. Kuhn maximum matching equals minimum vertex cover; each d1 equality needs at least one dirty output endpoint. This counts output occurrences, not distinct cards or swap events.',
        fresh_clean_proof=proof,clock=f.clock('Independent diagnostic checks checkpoint')))
    print(json.dumps(dict(checked=checked+1,minimum_dirty_endpoints=matching,proof=proof)),flush=True)


def report():
    f.clock('Before final report stage')
    p1,p2,p3 = [f.read(OUT/(x+'.json')) for x in ['PART1','PART2','PART3']]
    carriers = f.read(OUT/'CARRIERS.json')
    st = f.read(OUT/'CARRIER_STRUCTURAL_AUDIT.json')
    checks = f.read(OUT/'DIAGNOSTIC_CHECKS.json')
    dev = f.read(OUT/'PROGRESSIVE_CONTROLS.json')
    cp = f.clock('Research complete, closeout inside same cap')
    pc = p3['groups']['pooled']
    e = p2['eye']
    def pct(x):
        return f'{100*x:.2f}%'
    lines = [
        '# Lag 83 and progressive form — October 27, 2026',
        '',
        '**Lag 83 survives as a weak secondary lead, not a recovered cycle or a passed discovery screen.** '
        'There are **26 raw pairs but 21 effective carrier relations** after merging the same label at the same two reset times. '
        'The secondary single-lag p-value is **34/8,192 = 0.004150390625**; the conservative merged sensitivity is '
        '**245/8,192 = 0.0299072265625**. Including shared openings gives **0.371337890625**. '
        'The original 82-lag corrected result remains **0.175537109375**. '
        'The adjacent-column diagnostic does **not** refute clean-card structure: the Eye ratio is **0.819684**, '
        'within both planted distributions. The synthetic progressive search recovers '
        f"**{pc['exact_texts']}/8 exact plaintexts**, with **{pct(pc['projected_accuracy'])} projected character accuracy** "
        f"and **{pct(pc['projected_early40_accuracy'])} in the first 40 positions after divergence**. "
        'No Eye key fit, readable Eye plaintext, recovery-gate credit, new cipher SIGNAL or Tier 2 promotion occurs.',
        '',
        '## Scope, clocks and preservation',
        '',
        'Owner/orchestrator Tier 1 direction; conservative UTC start **2026-10-27 15:25:50 UTC**. '
        'The hard cap is **14,400 measured awake elapsed seconds**, including preparation and closeout. '
        f"Research completes at **{cp['utc']}**, **{cp['active_seconds']:.3f} awake seconds**. "
        f"Wall-minus-awake at that checkpoint is **{cp['wall_minus_awake_seconds']:.6f} seconds**; no cause or power/event-log audit is performed. "
        'Each stage checks QueryUnbiasedInterruptTime and appends the [clock journal](../results/lag83_and_progressive_form_20261027/CLOCK.jsonl). '
        'Four task-owned native search processes run per batch, four batches. Each receives 240 awake elapsed seconds under shared load; '
        'summed worker awake time is not the overall elapsed clock or summed CPU time. Per-process wake requests reset on exit.',
        '',
        'All files, temporary storage, caches and executables remain repository-local. No installation or download, '
        'private fixture/historical-answer access, game/saves/login/contact/external research post, '
        'other-process intervention, persistent settings change or power/event-log access occurs. '
        'One agent, no subagents. Requested commit/push is closeout. The exact-plaintext owner gate and all historical '
        'source/receipt bytes are preserved. [Scope](../results/lag83_and_progressive_form_20261027/SCOPE.json), '
        '[diagnostic protocol](../results/lag83_and_progressive_form_20261027/PROTOCOL.json).',
        '',
        '## Part 1: the 26 carrying pairs',
        '',
        'Times below are **zero-based from c1**, with c0 omitted. Thus t=40 means c1 column 41. '
        'Numeric labels are unchanged. All endpoints pass the old opening exclusions: first included times '
        '24/24/24/5/9/5/20/20/20 in E1/W1/E2/W2/E3/W3/E4/W4/E5 order. '
        'Every pair is unordered and counted once; 3 are within a body and 23 are cross-body. '
        'The [CSV](../results/lag83_and_progressive_form_20261027/LAG83_CARRIERS.csv) also supplies one-based c1 columns.',
        '',
        '| ID | Label | First body/time | Second body/time |',
        '| ---: | ---: | --- | --- |',
    ]
    short = dict(zip(f.NAMES,['E1','W1','E2','W2','E3','W3','E4','W4','E5']))
    for i,r in enumerate(carriers['carriers'],1):
        lines.append(f"| {i} | {r['label']} | {short[r['a']]} / {r['a_time']} | {short[r['b']]} / {r['b_time']} |")
    lines += [
        '',
        'The 26 pairs involve **17 labels**. Five duplicated relations disappear under the conservative '
        '(lower time, upper time, label) quotient: label 14 and label 44 each use both E1 and W1; '
        'labels 25 and 26 each use E2 and E4 against the same other endpoint; label 54 uses E4 and E5 '
        'against the same W3 endpoint. This leaves **21 effective carrier relations**. '
        '**21 is an operational dependence count and an upper bound on independent information, not a statistical estimate of an independent sample size.**',
        '',
        'E1/W1 have copied runs at t=28–31 and 36–48; E4/E5 have runs at 24–26, 28–30 and 37–39. '
        'No entire post-opening body pair is at least 50% identical, so a whole-body clustering sensitivity alone merges nothing. '
        'The conservative quotient explicitly absorbs local copied-body aliases and shared endpoint stars anyway. '
        'Every identity match at lag 83 is isolated within its ordered body pair: there is no contiguous lag-83 matching run of length two. '
        'An exhaustive descriptive scan finds **no** contiguous isomorph interval of length at least 12, with at least two repeated-label '
        'constraints, carrying two or more of these equality pairs. This rules out that specific block explanation, '
        'not every possible source dependence or short isomorph. '
        '[Exact dependence audit](../results/lag83_and_progressive_form_20261027/CARRIER_STRUCTURAL_AUDIT.json).',
        '',
        '### Secondary single-lag test and sensitivities',
        '',
        '83 is special before this audit because it is the deck size and the cycle length of the previously specified single-cycle alternative. '
        'This remains a **secondary, reused-data test** after seeing the old lag spectrum; it does not replace the frozen maximum-over-82 test '
        'or account for the entire history of exploratory ideas. All nine messages were previously exposed. '
        'No held-out or independent-discovery claim is made.',
        '',
        'The exact old 8,191 Euler suffix draws are regenerated with mt19937_64 seed **20261026240234**, '
        'using the unchanged frozen sampler. No RNG draws are added by the new statistics. Every suffix retains its opening, '
        'endpoint, directed bigram multiset and therefore frequencies/no-doubles. The pooled mean and standard deviation of '
        'the observed packet plus all surrogates reproduce the historical 83 moments. All ranks include ties and add one.',
        '',
        '| Statistic | Eye count | Null mean | Null ≥ Eye | Upper p |',
        '| --- | ---: | ---: | ---: | ---: |',
    ]
    for key,label in [('lag83','Opening-excluded raw lag 83'),('global83','Same-label/same-clock aliases merged'),
                      ('full83','All positions, including shared openings'),('merged83','Whole-body ≥50% clustering'),
                      ('blocks83','Contiguous identity runs merged')]:
        r = p1['summaries'][key]
        lines.append(f"| {label} | {r['observed']} | {r['null_summary']['mean']:.6f} | {r['null_ge']}/8,191 | {r['p_upper']:.12f} |")
    lines += [
        '',
        'All merging statistics use the identical deterministic procedure for every surrogate; body clusters are recomputed, '
        'not imposed only on the target. The alias-merged excess is modest and opening-sensitive. '
        '**Verdict: alive at low odds for synthetic feasibility work, with no robust discovery or cycle identification.** '
        '[Part 1 receipt](../results/lag83_and_progressive_form_20261027/PART1.json).',
        '',
        '## Part 2: adjacent-column coincidences and disturbance',
        '',
        'Let R be the read bank and Q the inverse common shuffle. A card clean since reset has position Q^t(card). '
        'If the same clean card appears in two reset bodies at times differing by one, their read sites obey Q(r)=r′ '
        '(or the reverse), contradicting Q(R)∩R=∅, equivalently S(R)∩R=∅. '
        'Thus **every cross-body adjacent-column equality needs at least one disturbed trajectory**, '
        'for every legal near-class shuffle, not just the generic and 83-cycle priors. '
        'This necessity alone does not predict the number of disturbed outputs.',
        '',
        'The old all-position observation is reproduced exactly: **79 body-pair witnesses at 59 distinct adjacent column/label cells**. '
        'Excluding all shared-opening endpoints leaves **64 body-pair witnesses**. '
        'At lag zero each unordered cross-body position pair is counted once; at nonzero lags both time orientations are eligible. '
        'Counts are divided by their actual opportunity totals, rather than comparing different overlap lengths directly. '
        'Define D = rate(d=1) / pooled rate(d=2..40); d=0 is reported separately and is never in that denominator.',
        '',
        f"The eyes have **83 at d=0**, **64/6,161 = {e['rates'][1]:.8f} at d=1**, and "
        f"**{sum(e['counts'][2:])}/{sum(e['opportunities'][2:])} = {sum(e['counts'][2:])/sum(e['opportunities'][2:]):.8f}** at d=2..40 pooled. "
        '**D = 0.819683716**, an 18.0% adjacent deficit. '
        f"The frozen Euler ratio null has lower-tail p = **{e['null_ratio_p_lower']:.12f}**. "
        'This is a weak deficit, not a complete absence of depression.',
        '',
        '| Packet population | Cases | Mean d=1 count | Mean D | Central 95% D interval |',
        '| --- | ---: | ---: | ---: | --- |',
        f"| Eyes | 1 | 64 | {e['ratio_d1_to_d2_40']:.6f} | — |",
    ]
    for key,label in [('frozen_generic_pooled','Frozen generic plants'),('frozen_cycle83_pooled','Frozen 83-cycle plants'),
                      ('fresh_generic_pooled','Fresh generic plants'),('fresh_cycle83_pooled','Fresh 83-cycle plants'),
                      ('ordinary_nulls','Usual opening/no-double nulls')]:
        r = p2['groups'][key]
        s = r['ratio_summary']
        lines.append(f"| {label} | {s['n']} | {r['d1_count_summary']['mean']:.3f} | {s['mean']:.6f} | {s['q025']:.6f}–{s['q975']:.6f} |")
    s = e['null_ratio_summary']
    lines += [
        f"| Frozen Eye Euler nulls | {s['n']} | {e['null_count_summaries'][1]['mean']:.3f} | {s['mean']:.6f} | {s['q025']:.6f}–{s['q975']:.6f} |",
        '',
        'These are empirical packet intervals, not confidence intervals for a mean. Language-separated results and each case are in '
        '[Part 2](../results/lag83_and_progressive_form_20261027/PART2.json). '
        'The complete **d=0..40** count/rate table for the eyes, both planted cohorts and both null populations is in '
        '[the compact spectrum CSV](../results/lag83_and_progressive_form_20261027/ADJACENCY_SPECTRUM.csv). '
        'The fresh cohort contains 64 English and 64 Finnish cases per shuffle prior, independent new draws from the same two development books '
        'and historical all-template/.12-edit source. This tests that specific key/source prior, not all English/Finnish text distributions.',
        '',
        'All **256 fresh physical plants / 262,912 characters** obey the exact clean-card prohibition, with **zero clean d=1 equality pairs**. '
        f"Clean emitted outputs average {pct(checks['fresh_clean_proof']['clean_output_fraction_post'])} after divergence and "
        f"{pct(checks['fresh_clean_proof']['clean_output_fraction_early40'])} in the first40post-divergence positions. "
        f"The eyes' 64 adjacent edges require only **{checks['minimum_dirty_output_endpoints']} dirty output occurrences** at minimum "
        'by the bipartite minimum-vertex-cover bound; the observation does not force every matched endpoint to be disturbed. '
        'The plants supply ample disturbance and the Eye D value is inside both empirical ranges. '
        '**Verdict: the adjacent diagnostic does not refute clean-card structure or force implausibly high disturbance under these controls.** '
        '[Independent count/proof checks](../results/lag83_and_progressive_form_20261027/DIAGNOSTIC_CHECKS.json).',
        '',
        '## Part 3: frozen synthetic ciphertext-only progressive search',
        '',
        'The conditional prerequisite is satisfied only in the modest Tier 1 sense above. '
        'The newly declared operational rule required raw single-lag p≤.01 and body-merge sensitivity p≤.05, '
        'and would stop if the Eye D exceeded both frozen cohorts’ 97.5th percentiles while lacking an Euler deficit at .05. '
        'The conservative same-clock sensitivity also remains below .05. These are new continuation rules, not a retrospective '
        'claim about the original discovery threshold.',
        '',
        'The compiled search holds a bijection phi:labels→Z83 with phi(0)=0 and a lambda bank of 27 or 30 distinct letters '
        'at pairwise nonadjacent coordinates. It predicts lambda(phi(c_t)+t). Sixteen tempered replicas use temperatures '
        '.4×80^(i/15), swaps of phi coordinates, legal read relocation and lambda letter swaps. '
        'Each mapped character contributes a capped noisy-fourgram log likelihood, with early-reset weight 1+2exp(−t/30). '
        'A missing read costs 4.5 nats, missing context is masked to space, and low-likelihood mapped contributions are capped at 5 nats. '
        'Selection is by maximum robust score. A separate final greedy projection fills only missing coordinates; '
        '**projected text is an approximation and does not establish a legal disturbed-card decode**. '
        '[Frozen source/settings/budget/input rule](../results/lag83_and_progressive_form_20261027/PROGRESSIVE_PROTOCOL.json).',
        '',
        'Two supplied-coordinate no-swap controls reproduce **2,054/2,054 characters exactly**. '
        'Two active-swap supplied-coordinate controls give 463/1,027 and 540/1,027 raw character agreement, '
        'demonstrating the approximation’s disturbance error even with oracle coordinates. '
        'Unknown-coordinate pure-progressive development controls reach only **35 and 40 raw**, **64 and 66 projected** '
        'correct characters after 60 seconds. There is **no evidence this search reliably solves even the clean special case**. '
        'The supplied clean states score −2,960.44 and −3,213.61, versus −4,989.70 and −5,009.38 found by search, '
        'so legal exact states have substantially better objectives than these selected states. '
        'The implementation is then frozen without score/move tuning. Its later failure is UNKNOWN for cipher-family exclusion. '
        '[Controls](../results/lag83_and_progressive_form_20261027/PROGRESSIVE_CONTROLS.json).',
        '',
        'After that freeze, eight new half-active single-83-cycle plants are generated, four per language. '
        'Each receives one independent Euler suffix surrogate preserving its exact local statistics/openings. '
        'The sixteen opaque packets are randomly interleaved into four equal-budget batches. '
        '**Every output is hashed before all sixteen answers are revealed**, '
        'with no intermediate answer inspection or tuning. Controller/evaluator share the OS user; this is disclosed input isolation, '
        'not an OS security boundary. The score model is trained on the same public development book as each synthetic source, '
        'so this is not new-book validation. '
        '[Inputs](../results/lag83_and_progressive_form_20261027/PROGRESSIVE_INPUTS.json), '
        '[all-output seals](../results/lag83_and_progressive_form_20261027/ALL_OUTPUTS_SEALED.json).',
        '',
        '| Language | Exact / cases | Raw accuracy | Projected accuracy | Raw first40after divergence | Projected first40after divergence |',
        '| --- | ---: | ---: | ---: | ---: | ---: |',
    ]
    for lang in ['en','fi','pooled']:
        g = p3['groups'][lang]
        lines.append(f"| {lang} | {g['exact_texts']}/{g['n_plants']} | {pct(g['raw_accuracy'])} | {pct(g['projected_accuracy'])} | {pct(g['raw_early40_accuracy'])} | {pct(g['projected_early40_accuracy'])} |")
    lines += [
        '',
        '“First40” means t from that body’s divergence cutoff through cutoff+39, **360 positions per case**. '
        'Missing raw coordinates count as wrong. The overall denominator is 1,027, including openings; '
        'post-divergence denominators and every case’s numerator are retained in '
        '[Part 3](../results/lag83_and_progressive_form_20261027/PART3.json).',
        '',
        '| Plant | Language | Raw /1,027 | Projected /1,027 | Projected early /360 | Missing coordinates | Character replacements needed |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: |',
    ]
    for r in p3['rows']:
        if r['type']=='plant':
            lines.append(f"| {r['id']} | {r['language']} | {r['raw_correct']} | {r['projected_correct']} | {r['projected_early40_correct']} | {r['missing']} | {r['required_character_replacements']} |")
    lines += [
        '',
        '| Language | Plant robust score: min / median / max | Matched-null score: min / median / max | Plant wins / pairs |',
        '| --- | --- | --- | ---: |',
    ]
    for lang in ['en','fi']:
        g = p3['groups'][lang]
        a,b = g['plant_scores'],g['null_scores']
        lines.append(f"| {lang} | {a['min']:.3f} / {a['median']:.3f} / {a['max']:.3f} | {b['min']:.3f} / {b['median']:.3f} / {b['max']:.3f} | {g['matched_score_wins']}/4 |")
    lines += [
        '',
        'These are small empirical score distributions; there is no predeclared readability cutoff or score-only recovery claim. '
        'The compact receipt records every null score and legal pure-progressive re-encryption check. '
        f"Across all sixteen searches there are **{p3['total_proposals']:,} proposals** and **{p3['native_awake_seconds']:.3f} summed native awake seconds**. "
        f"Maximum incremental cache error is {max(r['cache_error'] for r in p3['rows']):.3g}; "
        f"maximum independent final Python score error is {max(r['independent_score_error'] for r in p3['rows']):.3g}. "
        'Every selected phi/lambda passes its bijection/read-legality audit.',
        '',
        f"With the actual planted progressive coordinates supplied after sealing, raw accuracy is {pct(pc['oracle_accuracy'])} "
        f"overall and {pct(pc['oracle_early40_accuracy'])} early. "
        'Thus coordinate recovery and disturbance repair are both required. Exact recovery would need an accurate structural '
        'coordinate/read-bank stage, letter naming, then globally consistent repeated-letter swap explanations and a complete legal-key '
        'physical re-encryption. Per-character replacements above are Hamming distances to the truth, **not** counts of key swaps '
        'or a demonstrated repair algorithm. This run is far from the owner’s **at least 3/4 exact plaintexts** threshold: '
        f"English and Finnish each achieve {p3['groups']['en']['exact_texts']}/4 and {p3['groups']['fi']['exact_texts']}/4 respectively. "
        'It is a feasibility diagnostic, not an exact-gate attempt; there is **zero gate credit** and no frozen gate protocol is proposed. '
        '**No progressive search is run on the eyes.**',
        '',
        '## Model implications and closeout',
        '',
        'The prior corrected lag screen still challenges the tested generic-shuffle/source law; this secondary 83 audit does not undo that. '
        'A single 83-cycle remains a low-odds structural possibility, and the adjacent-column result leaves generic and other legal near-class '
        'variants possible under altered source/key priors. Neither is identified. A completely clean common-clock nonadjacent-read model '
        'cannot account for the observed adjacent-column collisions, but near-class perturbations can; '
        'this does not exclude unrelated stateful or differently reset cipher families. The present approximate solver supplies no exclusion '
        'because it fails the easier clean controls as well.',
        '',
        'The new Tier 1 rows and five-sentence daily summary are in [IDEAS](IDEAS.md). '
        'Research-map build/tests, artifact budget, local documentation links and preservation checks are recorded at closeout. '
        'There is no new research-map node or Tier 2 promotion. '
        '[Reproduction](../results/lag83_and_progressive_form_20261027/REPRODUCE.md) and '
        '[ignored generated manifest](../results/lag83_and_progressive_form_20261027/GENERATED_MANIFEST.json) preserve exact commands, seeds and bulk hashes.',
        '',
        '**NEXT:** '+NEXT+' New owner/orchestrator direction is required; it is not started here. The suppression counter stays retired.',
        '',
    ]
    path = ROOT/'notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md'
    with path.open('x',encoding='utf8',newline='\n') as h:
        h.write('\n'.join(lines))
    f.put(OUT/'REPORT.json',dict(report=f.pin(path),clock=f.clock('Report checkpoint')))


def manifest():
    f.clock('Before own generated manifest stage')
    paths = sorted(p for p in GEN.rglob('*') if p.is_file())
    f.put(OUT/'GENERATED_MANIFEST.json',dict(files=[f.pin(p) for p in paths],
        total_bytes=sum(p.stat().st_size for p in paths),
        regeneration='See REPRODUCE.md. Only this run-owned generated directory is enumerated; no historical/raw/scratch discovery.',
        clock=f.clock('Manifest checkpoint')))


def preservation():
    f.clock('Before preservation checks')
    mutable = {'AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json'}
    old = f.read(OUT/'SCOPE.json')['historical_pins']
    checks = [dict(path=p['path'],unchanged=f.pin(ROOT/p['path'])==p) for p in old if p['path'] not in mutable]
    assert all(p['unchanged'] for p in checks)
    protocol = f.read(OUT/'PROGRESSIVE_PROTOCOL.json')
    frozen = [dict(path=p['path'],unchanged=f.pin(ROOT/p['path'])==p) for p in protocol['pins']]
    assert all(p['unchanged'] for p in frozen)
    for p in ['scripts/lag83_and_progressive_form_20261027.py','scripts/lag83_closeout_20261027.py']:
        ast.parse((ROOT/p).read_text(encoding='utf8'))
    f.put(OUT/'PRESERVATION.json',dict(historical=checks,progressive_freeze=frozen,
        python_syntax='PASS',clock=f.clock('Preservation checkpoint')))


def docs():
    f.clock('Before ledger and current brief stage')
    p3 = f.read(OUT/'PART3.json')
    g = p3['groups']['pooled']
    counts = sum(r['projected_correct'] for r in p3['rows'] if r['type']=='plant')
    early = sum(r['projected_early40_correct'] for r in p3['rows'] if r['type']=='plant')
    summary = '\n'.join([
        'On October 27, we checked whether symbols repeated eighty-three positions apart support a cycle through all eighty-three cards.',
        'The twenty-six pairs reduce to twenty-one carrier relations, leaving a weak secondary lead that depends on how shared openings are treated.',
        'The real messages have fewer adjacent-column matches than chance, but they remain within the simulated changing-card model’s range.',
        f"A new search using only encoded symbols recovered {g['exact_texts']} of eight planted messages exactly, and no readable Eye text appeared.",
        'No Eye key was fitted, and the next proposed task separates coordinate recovery from the naming of letters on fresh simulated messages.',
    ])
    ledger = f'''## Lag 83 and progressive form — October 27

Owner/orchestrator Tier 1; start **2026-10-27 15:25:50 UTC**, four-hour measured awake cap including closeout. [Report](LAG83_AND_PROGRESSIVE_FORM_20261027.md), [diagnostic protocol](../results/lag83_and_progressive_form_20261027/PROTOCOL.json), [progressive freeze](../results/lag83_and_progressive_form_20261027/PROGRESSIVE_PROTOCOL.json). One agent, four task-owned native workers per benchmark batch, no subagents. All nine messages were previously exposed; this is a reused-data secondary audit. No actual unknown-key fit, readable Eye text, recovery-gate credit or Tier2 promotion. Historical sources/receipts and owner exact-plaintext gate preserved.

| Tier 1 hypothesis | Expected observation / test | Verdict / numerical line |
| --- | --- | --- |
| The a-priori-special lag83 excess survives dependence controls. | List every old carrier; identical8,191Euler nulls; secondary single-lag and opening/alias/block sensitivities. | **UNCLEAR / WEAK LEAD:**26raw,17labels,21same-clock/label carrier relations. Raw p=34/8,192=.004150390625; conservative merged p=245/8,192=.0299072265625; including openings p=.371337890625. Original max82 p=.175537109375 unchanged. No repeat-rich≥12interval with≥2repeat constraints carries≥2equalities; remaining dependence is not quantified as statistical Neff. |
| Adjacent cross-body equalities demand more disturbance than near-class plants provide. | Count d0..40 beyond openings; opportunity-adjusted D=rate1/pooledrate2..40; frozen128plants,256freshplants,8,191Euler and32ordinary nulls. | **NOTHING for refutation:**Eye64adjacent pairs,D=.819684; frozen generic/cycle83 meanD=.600103/.663555, fresh.614360/.673416, ordinary.978951, Euler.998387. Eye inside both plant distributions; Euler lower p=.0621337890625. Old all-position79witnesses/59cells reproduced. |
| Legal read banks forbid clean adjacent cross-body repeats for every shuffle. | Derive Q(R)∩R=∅ consequence; independently track touched cards on256fresh full-size physical plants. | **CALIBRATION PASS:**262,912characters,0clean d1equality pairs;161frozen packet spectra/6,601cells independently agree. Eye overlap graph needs≥53dirty output occurrences, a lower bound compatible with planted disturbance. |
| A compiled robust progressive search recovers text without a key. | Freeze phi bijection/rotation gauge, legal lambda bank,16-replica4gram search;8fresh83-cycle plants+8matchedEuler nulls,240awake seconds/case, all16sealed before reveal. | **NOTHING for this solver; UNKNOWN for family exclusion:**{g['exact_texts']}/8exact; raw{100*g['raw_accuracy']:.2f}%/projected{100*g['projected_accuracy']:.2f}%overall; first40after divergence raw{100*g['raw_early40_accuracy']:.2f}%/projected{100*g['projected_early40_accuracy']:.2f}%. Even clean development controls only64/66projected correct of1,027at60s; no tuning afterward. No Eye fit or gate credit. |

Numerical line: **26carriers/21relations;41lag columns;128frozen+256freshplants;8fresh recovery plants/8matched nulls;{counts}/8,216projected characters and{early}/2,880early characters correct;{g['exact_texts']}exact texts;0Eye fits/0gate credit/0new cipher SIGNAL.** Score/legality and independent physical checks pass; source/books and compute limits are explicit. All task/temp/cache writes repository-local; no private fixture/historical answer/game/saves/login/download/install/contact/external research post/other-process intervention/settings/power or event logs. **NEXT:** {NEXT} New owner/orchestrator direction required; not started here. Suppression counter stays retired.
'''
    p = ROOT/'notes/IDEAS.md'
    old = p.read_bytes()
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    prefix = (summary+'\n\n'+ledger+'\n## Previous daily summary: cycle view\n\n').encode('utf8').replace(b'\n',nl)
    p.write_bytes(prefix+old)
    p = ROOT/'README.md'
    old = p.read_bytes()
    marker = b'**Unsolved; no cycle-length candidate passes the frozen screen.**'
    assert old.count(marker)==1
    text = (f'**Unsolved; lag 83 is a weak secondary lead.** The [October 27 audit](notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md) reduces 26 pairs to 21 carrier relations. The secondary single-lag p is .00415, or .02991 after merging aliases; including shared openings gives .37134, and the original corrected screen remains .17554. Adjacent-column coincidences remain compatible with both planted near-class shuffle priors. A frozen synthetic progressive search reaches {g["exact_texts"]} of 8 exact plaintexts and {100*g["projected_accuracy"]:.2f}% projected character accuracy; it also fails clean development controls, so this is no family exclusion. No Eye key fit, readable Eye text or gate credit. Next proposed task: recover cycle coordinates separately from letter names on fresh pure-progressive synthetic controls, after new direction.\n\n## Earlier October 26–27 cycle view\n\n').encode('utf8')
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    p.write_bytes(old.replace(marker,text.replace(b'\n',nl)+marker,1))
    p = ROOT/'AGENTS.md'
    old = p.read_bytes()
    marker = b'# Completed: near-class cycle view,'
    assert old.count(marker)==1
    text = f'''# Completed: lag83 and progressive form, October 27, 2026.

Owner/orchestrator Tier1; start15:25:50UTC, four-hour measured awake cap.
Lag83:26raw pairs/17labels/21same-clock-label relations; secondary raw
p=.004150390625, conservative alias-merged p=.0299072265625;
openings-included p=.371337890625. Historical max82 p=.175537109375
unchanged. No repeat-rich shifted block under the declared scan; effective
relations are not a statistically estimated independent sample size.
Eyes64post-opening adjacent pairs, D=.819684 versus frozen generic/cycle83
mean.600103/.663555 and Euler.998387, lower p=.0621337890625;
inside both planted distributions, no clean-card refutation.256fresh physical
plants/262,912characters give0clean adjacent equalities;161packet spectra pass.
Frozen compiled16-replica progressive search on8fresh single83plants+8matched
Euler nulls, all16outputs sealed before reveal: {g['exact_texts']}/8exact, projected
{100*g['projected_accuracy']:.2f}%overall/{100*g['projected_early40_accuracy']:.2f}%first40after divergence.240awake seconds/case,
four own processes/batch; pure clean development controls also fail.
Approximation/search failure is UNKNOWN for family exclusion,0gate credit;
no gate protocol or Eye fit. Single83remains low-odds; other near-class/source
and unrelated cipher families remain open. All writes/temp/cache local;
no private fixture/historical answer/game/saves/login/download/install/contact/
external research post/other-process intervention/settings/power or event logs.
Historical/frozen sources/receipts and exact-plaintext owner gate preserved.
Report: notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md; compact receipts under
results/lag83_and_progressive_form_20261027/. Finish map/tests/artifact budget/
commit/push. Single proposed NEXT: {NEXT}
Requires new direction; do not start it here. Suppression counter stays retired.

'''.encode('utf8')
    nl = b'\r\n' if b'\r\n' in old else b'\n'
    # Preserve the exact owner-decision bytes before the insertion point.
    p.write_bytes(old.replace(marker,text.replace(b'\n',nl)+marker,1))
    f.put(OUT/'DOCUMENTATION.json',dict(pins=[f.pin(ROOT/p) for p in ['notes/IDEAS.md','README.md','AGENTS.md']],
        clock=f.clock('Ledger/current brief checkpoint')))


def final_checks():
    import re
    f.clock('Before final document/result checks')
    for p in [ROOT/'scripts/lag83_and_progressive_form_20261027.py',ROOT/'scripts/lag83_closeout_20261027.py']:
        ast.parse(p.read_text(encoding='utf8'))
    # Enumerate only this run's compact receipts, not historical result trees.
    compact = list(OUT.glob('*.json'))+list((OUT/'seals').glob('*.json'))
    for p in compact:
        f.read(p)
    for line in (OUT/'CLOCK.jsonl').read_text().splitlines():
        json.loads(line)
    report = ROOT/'notes/LAG83_AND_PROGRESSIVE_FORM_20261027.md'
    links = re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf8'))
    for link in links:
        if not link.startswith(('http:','https:','#')):
            assert (report.parent/link.split('#')[0]).resolve().exists(),link
    data = f.read(OUT/'PART3.json')
    assert len(data['rows'])==16
    assert sum(r['type']=='plant' for r in data['rows'])==8
    assert sum(r['type']=='null' for r in data['rows'])==8
    assert all(240<=r['awake_seconds']<241 for r in data['rows'])
    prefix = (ROOT/'notes/IDEAS.md').read_text(encoding='utf8').split('\n\n')[0]
    assert len(prefix.splitlines())==5 and all(x.endswith('.') for x in prefix.splitlines())
    owner = (ROOT/'AGENTS.md').read_bytes().split(b'# Completed: lag83')[0].replace(b'\r\n',b'\n')
    baseline = subprocess.check_output(['git','show','HEAD:AGENTS.md']).split(b'# Completed: near-class cycle view,')[0].replace(b'\r\n',b'\n')
    assert owner==baseline,'Owner exact-plaintext decision changed'
    diff = subprocess.run(['git','diff','--check'],capture_output=True,text=True)
    assert diff.returncode==0,diff.stdout+diff.stderr
    f.put(OUT/'FINAL_CHECKS.json',dict(status='PASS',compact_json_files=len(compact),local_report_links=len(links),
        five_sentence_daily_summary=True,owner_gate_bytes_lf_normalized_unchanged=True,benchmark_outputs=16,
        git_diff_check='PASS',python_syntax='PASS',clock=f.clock('Final document/result checks checkpoint')))


def map_checks():
    f.clock('Before research-map build and tests')
    rows = []
    for name,cmd in [('research_map_build',[sys.executable,'-B','scripts/build_research_map.py']),
                     ('research_map_tests',['node','tests/test_research_map.cjs'])]:
        v = subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        log = GEN/'tmp'/f'{name}.log'
        log.write_text(v.stdout+v.stderr,encoding='utf8')
        assert v.returncode==0,v.stdout+v.stderr
        rows.append(dict(name=name,command=cmd,returncode=v.returncode,log=f.pin(log),stdout=v.stdout[-3000:]))
    f.put(OUT/'MAP_CHECKS.json',dict(status='PASS',rows=rows,clock=f.clock('Research-map build/tests checkpoint')))
    print(json.dumps(dict(status='PASS',checks=[x['name'] for x in rows])),flush=True)


if __name__=='__main__':
    globals()[sys.argv[1]]()
