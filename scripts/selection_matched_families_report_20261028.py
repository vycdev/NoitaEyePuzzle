"""Compact report, ledger/map update, and exact owned-artifact inventory."""
import datetime as dt
import json
import sys
import re
from selection_matched_families_20261028 import ROOT, OUT, GEN, LAWS, read, put, pin, clock
from idea_marathon_5_20261028_report import format_prose

NEXT='Test a synthetic repeated-phrase source prior that can produce four distinct offsets in one message pair, using the unchanged detector and fresh supplied-key laws.'
def f(x):
    return f'{x:.6g}'

def clean(text):
    text=format_prose(text)
    for word in ['bound','extras','offsets','agreements','count','trial','repeat','Eye','Independent','support','requires','have','main','power','rejection','eligible','Rhat','strength']:
        text=re.sub(r'\b'+word+r'(?=\d)',word+' ',text)
    return text.replace('%and','% and ').replace('pair(1,4)','pair (1,4)').replace('offsets[','offsets [')

def report():
    c=clock('report before ledger/map closeout')
    eye=read(OUT/'EYE_SCORES.json');val=read(OUT/'VALIDATION.json');null=read(OUT/'NULL_SUMMARY.json');diag=read(OUT/'STAGE1_DIAGNOSTICS.json')
    source=read(OUT/'SOURCE_CAPACITY.json');audit=read(OUT/'INDEPENDENT_PLANT_AUDIT.json');fr=read(OUT/'FREEZE.json')
    five=read(OUT/'STAGE5.json');nd={x['endpoint']:x for x in null['endpoints']}
    compatible=[x['law'] for x in eye['P2'] if x['descriptive_classification']=='compatible']
    disfavored=[x['law'] for x in eye['P2'] if x['descriptive_classification']=='disfavored']
    interruption=''
    if (OUT/'CONTROLLER_RECOVERY.json').exists():
        recovery=read(OUT/'CONTROLLER_RECOVERY.json')
        interruption=f"The owner reported a transient model/network interruption after nine laws completed. The original controller session was unavailable on resumption; its last nonabelian output contained {recovery['interrupted_rows']:,} complete rows. Those rows and their log were preserved, and the same frozen case IDs/seeds were replayed. The entire interrupted prefix matches the completed replay byte-for-byte. The final two cohorts were launched directly and awaited; no cases were substituted or added to the distributions. All interruption time remains charged to the original four-hour cap. The worker-stop cause was not independently diagnosed. [Interruption](../results/selection_matched_families_20261028/CONTROLLER_INTERRUPTION.json), [prefix/recovery verification](../results/selection_matched_families_20261028/CONTROLLER_RECOVERY.json)."
    primary='\n'.join('| '+x['law']+' | unavailable | '+x['descriptive_classification']+' | '+f(x['raw_primary_p'])+' | '+f(x['corrected_primary_p'])+' | 18 / '+f(x['secondary']['passages']['median'])+' | 69 / '+f(x['secondary']['closures']['median'])+' |' for x in eye['P2'])
    secondary='\n'.join('| '+x['law']+' | '+' | '.join(f(x['secondary'][k]['median']) for k in ['extras','extras_strength5','max_offsets','off_overlap_agreements','R4'])+' | '+str([round(x['secondary'][k]['median'],6) for k in ['F3_forced','F3_rank','F3_conflicts','F3_commutators']])+' |' for x in eye['P2'])
    nulltable='\n'.join(f"| {r['endpoint']} | {r['observed']} | {r['exceedances']} / 16,384 | {f(r['raw_p'])} | {f(r['corrected_p'])} |" for r in null['endpoints'])
    diagnostics='\n'.join(f"| {k} | {f(d['rank_split_rhat'])} | {f(d['folded_split_rhat'])} | {f(d['bulk_ESS'])} | {f(d['tail_ESS'])} |" for k,d in diag['diagnostics'].items())
    sourcetable='\n'.join(f"| {r['book']} | {r['language']} | {r['complete_tree_roots']} | {r['eligible24_positions']} | {r['disjoint_case_upper_bound']} |" for r in source['books'])
    stage5='Stage 5 did not run.'
    if five['status']=='COMPLETE' and five['P2']:
        stage5='\n'.join('| '+x['law']+' | '+str(x['matching_plants'])+' | '+f(x['source_repetition']['post_opening_aligned_agreement']['median'])+' | '+f(x['source_repetition']['longest_cross_message_repeat']['median'])+' | '+str(x['four_or_more_offsets'])+' | '+str(x['exact_W1E2_offset_set'])+' | '+'; '.join(str(o['offsets'])+' ('+str(o['count'])+')' for o in x['richest_offset_sets'][:3])+' |' for x in five['P2'])
        stage5='''| Compatible P2 law | Typical plants | Median aligned source agreement | Median longest exact source repeat | Richest pair has ≥4 offsets | Exact [-25,5,10,40] set | Most common richest sets (counts) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
'''+stage5
        exact=[x for x in five['P2'] if x['exact_Eye_passage_closure_count_matches']]
        if exact:
            stage5+='\n\nA narrower descriptive subset matches both observed primary counts exactly (18 passages and 69 closures):\n\n| Law | Exact-count plants | Median aligned source agreement | Median longest source repeat |\n| --- | ---: | ---: | ---: |\n'
            stage5+='\n'.join('| '+x['law']+' | '+str(x['exact_Eye_passage_closure_count_matches'])+' | '+f(x['exact_count_match_repetition']['post_opening_aligned_agreement']['median'])+' | '+f(x['exact_count_match_repetition']['longest_cross_message_repeat']['median'])+' |' for x in exact)
        else:
            stage5+='\n\nNo compatible P2 law contains a plant matching both primary counts exactly (18 passages and69closures); the typical-plant summaries above are not exact Eye-count matches.'
    elif five['status']=='COMPLETE':
        stage5='No completed law/prior has a compatible descriptive classification, so there is no matching-law repetition cohort to summarize.'
    if (OUT/'SECONDARY_OFFSET_OUTLIER.json').exists():
        stage5+='\n\nA separate descriptive check of the frozen max-offset endpoint finds **1/45,056 main packets** with at least four distinct offsets. It is cycle4 trial1063, Gutenberg1342: richest pair(1,4), offsets[0,22,24,46], **40 passages /2,190closures**, versus Eye18/69. Its source agreement is82.185%and longest exact cross-message repeat28characters. It is outside the frozen typical subset and does not reproduce the Eye offset set. This is a secondary diagnostic, without a new p-value, source choice or model ranking. [Outlier receipt](../results/selection_matched_families_20261028/SECONDARY_OFFSET_OUTLIER.json).'
    text=f'''# Selection-matched families — October 28, 2026

**No readable Eye text appeared, and no Eye key or plaintext was fitted. No law is singled out.** The independent block-null diagnostics **{'PASS' if diag['pass_rule'] else 'FAIL'}** on 16,384 retained samples from eight dispersed chains. The extra-count raw/corrected p-values are **{f(nd['extra']['raw_p'])} / {f(nd['extra']['corrected_p'])}**; the selection-adjusted W1→E2 four-offset cluster gives **{f(nd['max_offsets']['raw_p'])} / {f(nd['max_offsets']['corrected_p'])}**. “Certified” here means passing the frozen empirical mixing rule, not a proof of finite-time stationarity.

The requested complete two-prior comparison cannot be supplied under disjoint excerpt draws: the unchanged natural prior P1 has an exhaustive **upper bound of 38 cases**, versus 4,096 requested. All P1 p-values and classifications remain **unavailable**. P2 completed **45,056 main plants** (11 laws × 4,096), plus **18 power / 40 control cases**, with all **{read(OUT/'STAGE2_SEAL.json')['P2_decoded_characters']:,} characters** exactly decrypted under supplied keys. Available power is **{val['power_successes']}/18**; own-law raw false rejection is **{val['false_rejections']}/40 ({100*val['false_rejection_measured_rate']:.1f}%)**. Another 18 power and 40 control cases are missing because P1 is impossible. The full validation **does not pass**, so all P2 compatible/disfavored labels below are descriptive. They do not exclude any law overall while P1 is unavailable.

## Freeze, clock and source failure

Owner/orchestrator Tier 1; recorded start **2026-10-28T19:42:56Z**, cap **14,400 measured awake seconds**, including delivery. The protocol was hashed at **{fr['utc']}**, about **205 seconds** after start, before new statistics. SHA-256: `{fr['protocol_sha256']}`. [Protocol](../results/selection_matched_families_20261028/PROTOCOL.json), [freeze receipt](../results/selection_matched_families_20261028/FREEZE.json), [monotonic clock](../results/selection_matched_families_20261028/CLOCK.jsonl). Python uses a persistent monotonic baseline; Node checks charge UTC conservatively on this owner-declared never-sleeping Mac. No power/event logs or settings were inspected. This report checkpoint charges {c['elapsed_awake_s']:.1f} seconds; delivery continues under the same cap.

{interruption}

Only the nine pinned books were read. P1 uses the unchanged natural-tree construction and `R.source(c,R.cells()[25],rng)`; it does not manufacture forks. Every P1 case needs three different naturally occurring 24-character-prefix occurrences with different next characters. Disjoint source excerpts cannot reuse those occurrence starts. Summing `floor(union of eligible at24 starts / 3)` over books therefore supplies a rigorous upper bound even before considering interval overlap or the other branches:

| Book | Language | Complete natural roots | Eligible at24 starts | Disjoint-case upper bound |
| --- | --- | ---: | ---: | ---: |
{sourcetable}

Total upper bound **38**, not an estimated acceptance rate. Three Finnish books have no complete natural tree at all. No larger corpus, reused P1 excerpt, manufactured P1 fork, altered source law or substitute P1 benchmark was introduced. [Source-capacity receipt](../results/selection_matched_families_20261028/SOURCE_CAPACITY.json).

The initial protocol also reserved **every hypothetical P1 support interval**, including its 700-character read horizon, before allocating P2. That executor-added restriction blocked P2 in three English books, although no P1 draw could be made. A dated, hashed [allocation clarification](../results/selection_matched_families_20261028/P2_ALLOCATION_CLARIFICATION.json) removed that unnecessary reservation **before any plant generation**. The original protocol and failing inventory are preserved unchanged. All actual P2 draws occupy distinct 200-character slots, shuffled without replacement within each of the same nine books; source cases are paired across laws and disjoint across main/power/control splits. This sampling-frame correction is disclosed, not described as an untouched full-campaign freeze. It changes neither P2's edited-source mechanism nor its books, tree, 12% substitutions, counts, endpoints, key laws or thresholds. The impossible P1 arm and incomplete validation already limit the entire family result to descriptive evidence.

P2 follows iteration 59: a 200-character natural window copied into nine variants, exact opening tree constructed before independent 12% substitutions beyond each opening and fork. This is a deliberately repetitive edited-source prior, not P1's naturally occurring opening-tree prior. Natural plaintext shown in supplied-key controls is known planted public text, never an Eye decryption candidate.

## Stage 1: independent block-preserving null

The new sampler does not import the iteration 59 sampler. It independently constructs an allowed bipartite graph: source-label → output-label edges must satisfy all nine per-message protected-count demands and opening/block boundary inequalities. There are 2,587 allowed edges. Identity and seven seeded maximum-weight legal matchings differ in at least 67/83 assignments. Each chain burns **65,536 proposals**, then retains **2,048 samples every 256 proposals**. Proposals are 15/16 output transpositions and 1/16 arbitrary-length source cycles. Every move is symmetric; alternating cycles connect all feasible perfect matchings, and self-loops make the chain aperiodic. Thus the ideal proposal kernel has uniform feasible-bijection stationary law. This is a stationary-target argument, not a mixing-time bound.

Conditional on each retained common block relabeling P, the sampler uniformly shuffles exact residual per-message multisets and rejects adjacent doubles. It verifies exact counts, all 36 opening relationships, no doubles and common-P consistency on every A–E position. The target first selects uniform legal P and then a uniform allowed residual **conditional on P**; it is not uniform over all final packets. No failed draw was replaced. [Design proof and starts](../results/selection_matched_families_20261028/NULL_DESIGN_AUDIT.json), [completion](../results/selection_matched_families_20261028/NULL_COMPLETION.json).

| Diagnostic | Rank split R-hat | Folded split R-hat | Bulk ESS | Tail ESS |
| --- | ---: | ---: | ---: | ---: |
{diagnostics}

Pass requires maximum R-hat <1.05 and both ESS values ≥400 for **both** changed-position and extra counts, plus all samples within 75 minutes. Result: **{'PASS' if diag['pass_rule'] else 'FAIL / UNCERTIFIED'}**. Sampling took {diag['duration_sampling_s']:.3f} seconds. These diagnostics cannot exclude every undetected slow mode. [Full diagnostics](../results/selection_matched_families_20261028/STAGE1_DIAGNOSTICS.json).

| Endpoint | Eye value | Null exceedances | Raw p | Bonferroni 3 p |
| --- | ---: | ---: | ---: | ---: |
{nulltable}

Inclusive upper add-one tails use denominator 16,385. Zero exceedances give a Monte Carlo resolution floor, not a zero tail probability. The cluster test uses the **maximum over all message pairs**, not a retrospectively fixed W1/E2 pair. Its named observed offsets are −25,+5,+10,+40. The 13 extras and those offsets were historically known; these are retrospective conditional screens, not fresh independent cipher evidence. The earlier final 28-way extra-count value .0598108 remains a valid historical receipt under its old sampler/menu and is not regraded. This new three-endpoint test has its own predeclared multiplicity. [Summary and distribution hash](../results/selection_matched_families_20261028/NULL_SUMMARY.json).

Only **after independent production completed**, a separate audit loaded the historical sampler: 16 paired 4,096-proposal traces agree exactly on P, residual packet and endpoint counts; 1,024 mutated permutations agree between the allowed graph and direct protected-demand/boundary checks. The production chain includes the newly frozen cycle proposals; historical code supplied zero production draws. [Independent comparison](../results/selection_matched_families_20261028/INDEPENDENT_NULL_AUDIT.json).

## Stages 2–4: plants, validation and the single saved-value scoring

The unchanged iteration 58 detector and iteration 59 groupoid enumerator run on **every P2 plant**. Empty-passage packets remain zeros. All nine message lengths, exact opening tree, no doubles and supplied-key decryption pass in every main and validation packet. The pure-rotation control uses one common independent-bank 83-cycle with no letter-dependent perturbation; the nonabelian control is the unchanged `full_xgak` law. [Sealed distributions](../results/selection_matched_families_20261028/STAGE2_SEAL.json).

There are **eight endpoint families**, with the F3 vector counted as one. The primary statistic uses only passage and timed zero-offset closure counts: reference draws 0–511 provide inclusive two-sided marginal tails; the maximum negative-log tail is calibrated on independent draws 512–4095. Its raw p-value has denominator 3,585; correction remains **22** for 11 laws × 2 priors even though P1 is missing. Compatible means corrected primary p≥.05 under the named prior. The other endpoints are descriptive, without secondary rejection claims or feature deletion. All-nine Eye data and prior windows were already exposed historically; this is not a holdout experiment.

The full validation requires ≥24/36 own-law ranks strictly above the median of ten competing laws and ≤8/80 own-law raw p<.05 control rejections. Only the P2 halves are available: **{val['power_successes']}/18 power**, **{val['false_rejections']}/40 raw false rejections**, **{val['corrected_rejections']}/40 corrected rejections**. Missing cases are not counted as measured successes, failures or zero false positives. **Incomplete validation does not pass.** [Every power/control rank](../results/selection_matched_families_20261028/VALIDATION.json).

Stage 4 scores the saved Eye values once, after sealing and validation. **No raw Eye file is read, hashed or redetected.** The saved packet supports the block null; saved passages/statistics support scoring. The only new selected F3 computation uses the saved 18 maps, with one shift variable per detected map, and compares identically selected synthetic maps. Its observed vector is {eye['observed']['F3_forced'],eye['observed']['F3_rank'],eye['observed']['F3_conflicts'],eye['observed']['F3_commutators']}. It does not substitute the old fixed-A–E F3 values or fit a key. [Single-score receipt](../results/selection_matched_families_20261028/EYE_SCORES.json).

| Law | P1 | P2 descriptive label | Raw primary p | Corrected primary p | Eye / median passages | Eye / median closures |
| --- | --- | --- | ---: | ---: | ---: | ---: |
{primary}

P2 descriptive compatible: **{', '.join(compatible) or 'none'}**. P2 descriptive disfavored: **{', '.join(disfavored) or 'none'}**. An unavailable P1 prevents overall disfavor for every law; incomplete validation and the disclosed allocation correction prevent family-selection claims. **No law is singled out.** Timed closure is a positional identity; its abundance can be compared but each closure is not independent evidence.

The frozen reference statistic has finite resolution: observations beyond the 512 reference values can share the same marginal tail floor and tie in nonconformity. The large median gaps therefore matter descriptively even when the corrected test does not reject. No tail extrapolation, threshold change or secondary-endpoint reranking was introduced after observation.

Secondary table gives **plant medians**; full means, 2.5%/97.5% quantiles and inclusive ranks are in the single-score receipt. Observed values are extras13, strength5 extras3, max offsets4, off-overlap agreements17, R4 count119, and the selected F3 vector above. Map validity is forced by detector selection, so the F3 conflict coordinate is zero by construction.

| Law (P2) | Extras | Strength5 extras | Max offsets | Off-overlap agreements | R4 | Selected F3 vector |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
{secondary}

## Stage 5: repetition and richest offset sets

{stage5}

The Stage 5 “typical” subset is the frozen own-law corrected-primary-p≥.05 subset, not a recovered source or a claim of matching every Eye endpoint. The receipt separately records exact passage/closure matches and all richest-pair offset-set frequencies. P1 versus P2 repetition cannot be compared because P1 supplies no legal cohort. The aligned source equality and repeated-substring lengths describe the deliberately copied P2 source; they do not show such repetition is necessary for the Eyes. [Source/offset receipt](../results/selection_matched_families_20261028/STAGE5.json).

## Independent checks and delivery

An independent card-to-slot implementation replays **{audit['physical_packets']} packets / {audit['physical_characters']:,} characters** against the production slot-to-card encoder. A separate full `83 + number_of_maps` modular linear system verifies **{audit['F3_full_linear_system_cells']} F3 cells**, maximum error {audit['F3_max_error']}; the positive common-rotation control has zero forced collisions and commuting maps. All **4,154 source cases** have disjoint 200-character excerpts and identical source draws across laws. [Audit](../results/selection_matched_families_20261028/INDEPENDENT_PLANT_AUDIT.json), [historical preservation](../results/selection_matched_families_20261028/PRESERVATION.json).

No recovery gate run/credit/change, Eye key/plaintext fit, language scoring, readable Eye candidate or Tier 2 promotion occurred. No private fixture/historical answer, scratch search, game/saves/login, download/install, contact/external research post, unrelated-process action, power/event log or persistent setting change occurred. No subagents. At most two single-worker Node computations ran concurrently, each V8 pool1, with numerical-library threads1 in Python; the controller waits for its own child and every helper is awaited on completion. All new temporary/cache/bulk storage stays under this task's ignored generated directory.

The ledger receives Tier 1 rows and a five-sentence non-specialist daily summary. The existing selection-matched research-map node is updated, preserving historical report links; AGENTS.md receives no Completed section. [Reproduction](../results/selection_matched_families_20261028/REPRODUCE.md), [generated manifests](../results/selection_matched_families_20261028/GENERATED_MANIFEST.json), [checks](../results/selection_matched_families_20261028/CHECKS.json). Publication and artifact checks are charged to the same cap.

NEXT: {NEXT}
'''
    put(OUT/'REPORT_CHECKPOINT.json',c)
    note=ROOT/'notes/SELECTION_MATCHED_FAMILIES_20261028.md';note.write_text(clean(text))
    scorelines=['law\tprior\tclassification\traw_primary_p\tcorrected_primary_p\tEye_passages\tmedian_passages\tEye_closures\tmedian_closures\tqualification']
    for x in eye['P2']:
        scorelines.append(x['law']+'\tP1\tunavailable\t\t\t18\t\t69\t\tnatural-source disjoint support insufficient')
        scorelines.append('\t'.join(map(str,[x['law'],'P2',x['descriptive_classification'],x['raw_primary_p'],x['corrected_primary_p'],18,x['secondary']['passages']['median'],69,x['secondary']['closures']['median'],'descriptive only; validation incomplete; allocation clarification'])))
    (OUT/'EYE_SCORE_TABLE.tsv').write_text('\n'.join('\t'.join(v if v else 'NA' for v in line.split('\t')) for line in scorelines)+'\n')
    controls=['prior\tkind\tcase_index\ttrue_law\tstatus\town_raw_p\tother_median\tpower_success\traw_false_rejection']
    for kind,count in [('power',18),('control',40)]:
        for i in range(count):
            controls.append('\t'.join(map(str,['P1',kind,i,LAWS[i%11],'unavailable','','','',''])))
    for kind,rs in [('power',val['power']),('control',val['controls'])]:
        for r in rs:
            controls.append('\t'.join(map(str,['P2',kind,r['case_index'],r['true_law'],'measured',r['raw_p'],r.get('other_median',''),r.get('success',''),r.get('false_rejection','')])))
    (OUT/'POWER_CONTROL_TABLE.tsv').write_text('\n'.join('\t'.join(v if v else 'NA' for v in line.split('\t')) for line in controls)+'\n')
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();body=old.split('\n\n',1)[1]
    sentences=[
      'On October 28, 2026, an independent random sampler checked whether the extra repeated passages survive while the known blocks, symbol counts and openings are preserved.',
      f"Its eight chains {'passed' if diag['pass_rule'] else 'failed'} the frozen mixing checks on sixteen thousand three hundred eighty-four retained packets, and the four-offset cluster had corrected probability {f(nd['max_offsets']['corrected_p'])} under that conditional model.",
      'Eleven cipher laws were also tested on forty-five thousand fifty-six artificial packets drawn from disjoint windows in the same nine public books.',
      f"The unchanged natural-source rule can supply at most thirty-eight disjoint cases, so its arm is unavailable and the available power check found {val['power_successes']} successes in eighteen cases with {val['false_rejections']} false rejections in forty own-law controls.",
      'No readable Eye text appeared, no law is singled out, and the next task is to test a repeated-phrase source that can create several offsets in one message pair.'
    ]
    rows=[f"| 2026-10-28 / Tier 1 / SMF-null | Extra passages and the richest offset cluster persist beyond a mixed block-preserving null. | Independent8chains,65536burn-in,256thinning,16384draws; three frozen upper-tail endpoints, Bonferroni3. | **UNCLEAR / conditional retrospective evidence:** diagnostics {'PASS' if diag['pass_rule'] else 'FAIL'}; extra p={f(nd['extra']['raw_p'])},adj={f(nd['extra']['corrected_p'])}; strength5 p={f(nd['extra5']['raw_p'])},adj={f(nd['extra5']['corrected_p'])}; global offset cluster p={f(nd['max_offsets']['raw_p'])},adj={f(nd['max_offsets']['corrected_p'])}. | Empirical mixing is not finite-time stationarity proof; [report](SELECTION_MATCHED_FAMILIES_20261028.md). |",
      '| 2026-10-28 / Tier 1 / SMF-source | Nine pinned books support4,096disjoint natural-tree source cases without changing the prior. | Exhaustive eligible24-prefix occurrence count; every case requires3distinct starts. | **NOTHING / prerequisite impossible:** upper bound38/4096across9books; three books have0natural roots. P1 main/power/control unavailable. | No source substitution or P1 family exclusion; [capacity](../results/selection_matched_families_20261028/SOURCE_CAPACITY.json). |']
    for x in eye['P2']:
        rows.append(f"| 2026-10-28 / Tier 1 / SMF-{x['law']} | This supplied-key law matches selected passage and closure abundance under P2. | 4096paired disjoint edited-source plants; unchanged detector/groupoid; frozen joint two-sided primary, Bonferroni22. | **UNCLEAR / descriptive {x['descriptive_classification']}:** corrected p={f(x['corrected_primary_p'])}; Eye/median passages18/{f(x['secondary']['passages']['median'])}, closures69/{f(x['secondary']['closures']['median'])}. | P1 unavailable; full validation incomplete; source-allocation clarification disclosed; no text/key fit or gate credit; [report](SELECTION_MATCHED_FAMILIES_20261028.md). |")
    section='## Selection-matched families — October 28, 2026\n\nP1 upper bound38versus4096; P2 main45056; full validation incomplete. Available power'+str(val['power_successes'])+'/18, raw own-law false rejection'+str(val['false_rejections'])+'/40. All labels descriptive; no law singled out or Tier2promotion.\n\n| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits / comparison |\n| --- | --- | --- | --- | --- |\n'+'\n'.join(rows)+'\n\nNEXT: '+NEXT+'\n\n'
    pending=ROOT/'notes/pending';folded=[]
    if pending.exists():
        for p in sorted(pending.glob('*_IDEAS_ROWS.md')):
            section+='\n'+p.read_text()+'\n';folded.append(str(p.relative_to(ROOT)));p.unlink()
    ledger.write_text('\n'.join(sentences)+'\n\n'+clean(section)+body)
    mp=ROOT/'data/research-map.json';m=read(mp);m['updated']='2026-10-28'
    m['scope']+=' The owner requested the October 28 selection-matched family follow-up; its existing detector node now records independent-null diagnostics, the finite disjoint-source obstruction and descriptive P2 comparisons.'
    node=next(n for n in m['nodes'] if n['id']=='isomorph-selection-matched')
    node.update(title='Selection-matched families: natural source impossible; edited-source comparison descriptive',
      description='Preserve the18-passage detector replay, independently mix its block null, and compare11supplied-key laws on disjoint windows of9pinned books.',
      status='inconclusive',entryCondition='Iteration58replayed18canonical passages/13extras but the16-book simulation was blocked. New owner direction fixes9books, two source priors, and4096disjoint draws/law/prior.',
      rule='Freeze eight endpoints and joint two-sided passage/closure score; Bonferroni22. Independent block-null8chains,65536burn-in,256thinning,16384samples; Rhat<1.05and bulk/tailESS>=400. Full validation needs24/36power successes and<=8/80own-law false rejections.',
      observed=f"Null diagnostics {'PASS' if diag['pass_rule'] else 'FAIL'}; extras corrected p{f(nd['extra']['corrected_p'])}, global four-offset cluster{f(nd['max_offsets']['corrected_p'])}. P1 disjoint-case upper bound38/4096; P2 main45056with exact supplied-key verification. Available power{val['power_successes']}/18 and false rejection{val['false_rejections']}/40; full validation incomplete. No readable Eye text or fit.",
      limits='All historical target/windows exposed. Mixing diagnostics are empirical, not proof of finite-time stationarity. P1 is unavailable for all11laws, so no overall family exclusion. Executor-added hypothetical P1-support reservation removed before P2plants; original freeze/capacity failure preserved. P2 labels descriptive only; no law singled out, recovery credit or Tier2promotion.',
      next=NEXT,revisitWhen='A source-feasible, fully frozen comparison has adequate known-law discrimination power without reusing source excerpts or conditioning synthetic windows differently from target windows.')
    for field in ['title','description','entryCondition','rule','observed','limits','next','revisitWhen']:
        node[field]=clean(node[field])
    for e in [dict(path='notes/SELECTION_MATCHED_FAMILIES_20261028.md',label='Independent null, source obstruction and descriptive11-law table'),dict(path='results/selection_matched_families_20261028/PROTOCOL.json',label='Original protocol freeze and source-allocation disclosure'),dict(path='results/selection_matched_families_20261028/STAGE1_DIAGNOSTICS.json',label='Eight-chain split R-hat and effective sample sizes'),dict(path='results/selection_matched_families_20261028/EYE_SCORES.json',label='Single saved-value scoring and all secondary quantiles')]:
        if e['path'] not in {x['path'] for x in node['evidence']}:
            node['evidence'].append(e)
    mp.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
    put(OUT/'HOUSEKEEPING.json',dict(folded_pending=folded,pending_directory_initially_absent=not pending.exists(),five_full_sentence_summary=True,AGENTS_modified=False,existing_map_node_updated=node['id']))
    print(json.dumps(dict(report=str(note.relative_to(ROOT)),compatible=compatible,disfavored=disfavored,clock=c)))

def inventory():
    files=[pin(str(p.relative_to(ROOT))) for p in sorted(GEN.glob('*')) if p.is_file()]
    put(OUT/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),scope='Only direct owned generated files; no recursion into publication checkout,caches or historical input directories.'))
    scripts=[pin(str(p.relative_to(ROOT))) for p in sorted((ROOT/'scripts').glob('selection_matched_families*20261028*')) if p.is_file()]
    put(OUT/'IMPLEMENTATION.json',dict(scripts=scripts,
        prose_formatting_dependency=pin('scripts/idea_marathon_5_20261028_report.py'),
        prose_dependency_role='Only format_prose is called; no historical experiment or clock function is executed.',
        protocol_unchanged=pin('results/selection_matched_families_20261028/PROTOCOL.json')['sha256']==read(OUT/'FREEZE.json')['protocol_sha256']))

def outlier():
    rows=[]
    for law in LAWS:
        for line in (GEN/f'P2_{law}.jsonl').read_text().splitlines():
            r=json.loads(line)
            if r['v'][3]>=4:
                rows.append((law,r))
    assert len(rows)==1 and rows[0][0]=='cycle83_cycle4_50'
    rep={r['trial']:r for r in read(GEN/'SOURCE_REPETITION.json')}
    put(OUT/'SECONDARY_OFFSET_OUTLIER.json',dict(
        description='Descriptive follow-up of the already-frozen max-offset endpoint; no new p-value, law ranking, source choice or matching definition.',
        P2_all_law_four_offset_packets=1,P2_all_law_main_packets=45056,law=rows[0][0],
        packets=[dict(row=r,source_repetition=rep[r['trial']]) for _,r in rows],
        qualification='Outside the frozen typical subset; matches four-or-more-offset count, not the Eye passage/closure vector or offset set. No Eye plaintext or recovered mechanism.',
        clock=clock('stage5 descriptive four-offset outlier receipt')))

if __name__=='__main__':
    {'report':report,'inventory':inventory,'outlier':outlier}[sys.argv[1]]()
