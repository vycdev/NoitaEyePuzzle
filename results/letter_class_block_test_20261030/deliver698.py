"""Summarize the stopped, frozen pilot without further scientific trials."""
from common698 import *
from final698 import distribution,rate
from stats698 import components
from markdown_it import MarkdownIt
from collections import Counter
import shutil,sys,re

def main():
    clock('delivery_before',True)
    rows=json.loads((G/'pilot_ROWS.json').read_text());by={(r['block'],r['id']):r for r in rows}
    packets=[json.loads(s) for s in (G/'pilot_packets.jsonl').read_text().splitlines()]
    ranks={};books=Counter()
    for q in packets:
        r=by[q['block'],q['id']]
        if not q.get('FAIL'):ranks[q['block'],q['id']]=83-len(components(83,q['H'],r['x']['selected']))
        if q['id']=='DP24':books[q['language'],str(q['book']['id'])]+=1
    census={}
    for arm in ('DP24','K0','R_6_3','DP24_NULL'):
        for lang in ('all','en','fi'):
            for j5 in (False,True):
                rs=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang) and (not j5 or r['J5'])]
                ok=[r for r in rs if not r.get('FAIL')];key=f'{arm}/{lang}/'+('J5' if j5 else 'all')
                vals=dict(X_lower=[r['x']['lower'] for r in ok],X_upper=[r['x']['upper'] for r in ok],X32_lower=[r['x32']['lower'] for r in ok],X32_upper=[r['x32']['upper'] for r in ok],Q_searched_raw=[r['q']['restricted']['value'] for r in ok],Q_unrestricted=[r['q']['unrestricted']['value'] for r in ok],selected_label_join_rank=[ranks[r['block'],r['id']] for r in ok],ARI_X=[r.get('ari_x') for r in ok],ARI_Q=[r.get('ari_q') for r in ok],ARI_unrestricted=[r.get('ari_unrestricted') for r in ok],Q_inflation=[r['q']['unrestricted']['value']-r['q']['restricted']['value'] for r in ok])
                census[key]=dict(n=len(rs),failures=len(rs)-len(ok),X_exact=sum(r['x']['exact'] for r in ok),X32_exact=sum(r['x32']['exact'] for r in ok),only_true=rate(sum(r.get('only_true') is True for r in ok),sum(r.get('only_true') is not None for r in ok)),empty_selected=sum(r['selected_empty'] for r in ok),**{k:distribution(v) for k,v in vals.items()})
    save(P/'CENSUS.json',dict(scope='Excluded pilot only; nearest-rank empirical quantiles; raw Q includes incumbent-conditioned estimates and is not the conservative decision score',strata=census,book_blocks={f'{lang}/{book}':n for (lang,book),n in sorted(books.items())},prototypes=dict(en=16,fi=16,fresh_per_block=True),stop='Gate a failed; no main, runtime planning or power simulation followed'))
    gate=json.loads((P/'PILOT_GATE.json').read_text());v=json.loads((P/'VALIDATION.json').read_text())
    table=['|Arm|X feasible score min / Q50 / max|X upper Q50|X exact|Raw Q Q50|Unrestricted Q Q50|J5|','|---|---|---:|---:|---:|---:|---:|']
    for arm in ('DP24','K0','R_6_3','DP24_NULL'):
        c=census[arm+'/all/all'];x=c['X_lower'];q=c['Q_searched_raw']['median'];u=c['Q_unrestricted']['median'];j=census[arm+'/all/J5']['n']
        table.append(f"|{arm}|{x['min']} / {x['median']} / {x['max']}|{c['X_upper']['median']}|{c['X_exact']}/32|{q:.6f}|{u:.6f}|{j}/32|")
    dp=census['DP24/all/all'];report=f'''# Letter-class block test — step 698

**STATISTIC_WEAK. No unknown readable text appeared or was sought.** The fixed-route class projection is proved for all five requested machines. The frozen bounded output-only detector failed its excluded 32-block pilot gate: conservative one-sided exact paired sign-flip **p=1 for X and p=1 for Q**. The main, runtime-selection gate and whole-rule power simulation were therefore not run, as the gate explicitly requires stopping without a report-only continuation. This is a failure of this frozen, computationally bounded test; it does not establish that optimal class detection is impossible at 1,027 characters.

UTC start **2026-10-30 12:08:37Z**; three-hour awake cap, with20minutes reserved for delivery. On this owner-described never-sleeping Mac UTC elapsed is conservatively charged as awake. The lemma, controls/freeze, pilot, validation and delivery checkpoints are in [CLOCK](../results/letter_class_block_test_20261030/CLOCK.jsonl). One computing worker and one numerical/CP-SAT thread were used. Synthetic-only input and exact dependency/public-book pins are in [INPUT_PINS](../results/letter_class_block_test_20261030/INPUT_PINS.json) and [AUTHENTICATED_CLOSURE](../results/letter_class_block_test_20261030/AUTHENTICATED_CLOSURE.json). No raw Eye, Eye receipt, private fixture, later-step research content, game, login, external post/contact, other process intervention or system/power change was used. Shared ledgers/maps/README/AGENTS were not edited.

## Lemma and its exact reach

For the fixed label bijection D, put every label D(x) in the block of coordinate x. The factory assigns each letter one permanent route and reader. Emission D(offset_j+g_j*r_a) is in that voice's block at every state, so **class(ciphertext_t)=route(plaintext_t)**. Updates, forks, reset state, and removal of DICE's parity restrictions do not change this statement. Exact blocks are DICE24 and DP24:24+24+24+11; HARP83:27+24+32; DUET83:41+42; LOCK18:18+18+18+18+11. These are output-coordinate counts, not input-letter counts.

[THEORY](../results/letter_class_block_test_20261030/THEORY.md) gives the proof from the pinned factory/codec and the input counts. Exhaustive two-cyclic-voice toy controls cover **30,480 word/initial-state cases and154,080 characters** at N7/8/9, every binary word through length6. Ten full-size EN/FI carriers cover **10,270 characters**, with independent physical decode/re-encryption and every possible local-state/letter block-membership check. Toy enumeration is not an enumeration of the native nonabelian state product.

Escaping this lemma requires eliminating the state-independent quotient emission under any fixed output partition. State-dependent routing may do that, while injective banks and a next-bank exclusion condition can preserve decodability and no doubles. Continuation covariance additionally requires a fixed output bijection intertwining every common continuation; arbitrary rerouting generally breaks it. Equivariant routing under a block-moving output action could preserve covariance, but needs its own proof. No new arm was designed or run.

## Frozen statistics and controls

**X and Q are not662's parity/OCT statistics or638's filtered-arrow component statistic F.** X maximizes the sum of aligned lengths over a compatible subset of canonical passages; overlaps count again in each passage. Selected passage arrows force equal class at their endpoints. Primary partitions have exact sizes24/24/24/11. Report-only X32 permits any blocks of at most32, represented without loss by five capacity32 bins. Every row retains the checked feasible X score and certified upper bound; a capped incumbent is never called optimal.

The frozen primary CP-SAT cap is .40wall seconds and .075deterministic time per group; X32 uses .12/.020. Both use one thread. Two fixed greedy initializers provide feasible certificates. Q is directed empirical adjacent-class MI in bits, pooled over **within-body** transitions, including openings. It uses24,000 exchange proposals over four temperature cycles, seeded only from the output hash. Selected passages become indivisible components, with exchanges preserving exact block sizes. An unrestricted search receives the same initial partition and budget. All reported Q values are searched maxima, not globally proved optima. If X is unproved, the restricted search is explicitly **incumbent-conditioned**, not X-optimal-set-conditioned.

For conservative decisions, X's candidate lower score is compared with calibration upper bounds. A Q decision is usable only when X is exact; otherwise candidate score0 and calibration score2bits are used. The pilot sign-flip test uses DP24 lower minus K0 upper, giving an upper bound on the one-sided p-value over unresolved X values: the tail is the fraction of sign-flipped subsets whose difference sum is nonpositive, which is nonincreasing in each difference. These bounds were frozen before any pilot carrier, not introduced to explain its failure.

The known bridge fixture has exact X=19, confirmed by full partition enumeration;40 additional tiny random instances match a separately written exhaustive oracle. Independent checks catch a wrong block size and a mis-scored bridge. A cross-body adjacency fault changes the hand-derived1bit fixture to .251629bits and is caught. A balanced iid transition fixture has exact MI0; a separately drawn iid sequence has known-partition MI .000759bits and unrestricted searched MI .025189bits. These show finite-sample optimization inflation. The actual production serializer/finalizer and Markdown renderer pass all five verdict branches, including precedence and the power-failure override, in one frozen arm order.

One missing explicit Counter import was caught during controls. The import was added, the entire suite rerun, and the sole logic/execution repair allowance conservatively consumed; the original failure and correction remain in [CONTROL_FAILURE_1](../results/letter_class_block_test_20261030/CONTROL_FAILURE_1.json) and [CONTROL_REPAIR](../results/letter_class_block_test_20261030/CONTROL_REPAIR.json). No second logic fault or formatting repair occurred. The [PROTOCOL](../results/letter_class_block_test_20261030/PROTOCOL.json), actual code, controls and pins were sealed before the pilot.

## Excluded paired pilot and stop

There are32 fresh paired blocks,16EN/16FI, each with DP24,K0,R_6_3 and DP24's unchanged protected-block null: **128 groups**, each of1,027 output characters. Source, copied factories/detector/null and within-language book rotation follow662, with fresh698000000+ seeds. The three EN and six FI books are balanced round-robin. DP24 has a **fresh public prototype in every block**,16distinct prototypes per alphabet, rather than662's four fixed prototypes. Arms share source text and have their own keys. Nulls preserve detected kernels, openings/forks, histograms and no doubles; their transposition feasibility conditioning is not a mixing-certified law.

{chr(10).join(table)}

Q50 denotes the frozen nearest-rank empirical median. Raw Q estimates above include unproved-X incumbents and supply no gate credit. DP24's X interval gap has Q50={dp['X_upper']['median']-dp['X_lower']['median']} by difference of marginal Q50 values (not the median gap); the production report separately retains each interval and its gap distribution. Only3DP24,0K0,9R_6_3 and3null X optima were certified. For X32 the corresponding exact counts are2,0,5,0. The conservative X differences are negative in every pair, summing to−32,880; conservative Q differences sum to−63.806917bits. Both exact inclusive sign-flip tails are2^32/2^32=1. **Gate(a) fails, so no fresh main is authorized by this frozen rule.**

The previously specified main would have required256–512 fresh blocks, two block-heldout calibration folds at the pooled K0/R_6_3 upper1%, exact detection intervals, all language/J5 strata, doubled component runtime forecasts, and whole-rule power≥.80. None of those main/power claims is made from this pilot. The real finalizer's pilot-only exploratory tables are preserved in [FINAL/REPORT](../results/letter_class_block_test_20261030/FINAL/REPORT.md); they must not be presented as a main calibration. Their primary X thresholds2137/1872 and Q thresholds2/2 yield0/32DP24 detections, exact95% interval[0,.108881]. Unrestricted Q, report-only, detects1/32DP24,0/32K0,4/32R_6_3 and0/32null; this fails the3% reference false-alarm limit.

DP24 J5 count is25/32 (EN14/16,FI11/16); J5 is the five passage/extras/closure/noncommutation/triangle floors with known closure and zero conflicts, not the six-floor card with an offset floor. K0/R_6_3/null have17/20/27J5 groups. All primary pilot detections remain zero within J5 and each language. Raw searched Q and unrestricted Q, ARI, X32, intervals, selected-set purity and language/J5 distributions are fully reported in [CENSUS](../results/letter_class_block_test_20261030/CENSUS.json) and compact arm rows.

DP24 Q-partition ARI has Q50={dp['ARI_Q']['median']:.6f}, range[{dp['ARI_Q']['min']:.6f},{dp['ARI_Q']['max']:.6f}]. **0/32 selected passage sets contain only token-identical true passages**, and none is empty. This is a supplied-key synthetic diagnostic, not a property observable on an unknown cipher. A same-class but unequal-letter alignment may be legitimately block-compatible. Only3/32 sets are certified X-optimal, so the result is stated for all returned sets with exactness flags retained. Unrestricted-minus-restricted Q has DP24 Q50={dp['Q_inflation']['median']:.6f}bits. That increase measures search/partition freedom, not language recovery; local search does not certify the unrestricted optimum.

The252repeat constraints cited in the motivation must not be treated as252independent constraints on83 label classes. We retain the actual selected label-join rank83−number_of_components in every stratum in CENSUS. Repeat-map names also differ:661's R/J/M mean constrained positions, nontrivial components and rank;662's table uses rank, position-pair count and largest component under those same letters. X/Q use neither notation.

## Validation, reproducibility and limits

All96 original pilot carriers independently re-encrypt/decode **98,592 characters**, and all32 nulls satisfy their physical preservation receipts. All128 reported partitions and MI values receive separate literal checks against positions/passages. Sixteen distinct balanced blocks,64carriers, pass the slow independent detector and separate X checker. Eight balanced blocks regenerate all32 carriers **from fresh seed-derived prototypes and public source seeds**, matching canonical complete packets. The full final table/Markdown/HTML rebuild byte-for-byte in an empty directory. Every pre-pilot pin remains unchanged;28external code/protocol paths in the actual read closure authenticate exactly. [VALIDATION](../results/letter_class_block_test_20261030/VALIDATION.json) records these counts.

No readable unknown output, Eye reading, key fitting, recovered key bits, family-weight move, cipher SIGNAL, Tier2 promotion or recovery-gate credit. The owner98%-plus-proven-equivalence gate is unchanged. Numerical solver caps leave substantial uncertainty; the result is about this bounded frozen method, not an intrinsic impossibility of detecting the proved projection. Bulk, copied public books and retained caches are under ignored generated storage with a hash/size manifest and [reproduction instructions](../results/letter_class_block_test_20261030/REPRODUCE.md).

An eventual reading would require the exact frozen detector,24/24/24/11partition model, budgets, interval handling and **freshly validated main-calibrated thresholds**; those thresholds are unavailable because this pilot stopped. A fitted partition, selected identities and class sequence must be discarded after computing X/Q. No Eye reading is proposed here; the lead decides any future authorization.

NEXT: Develop and validate a faster synthetic-only exact passage-subset solver that closes the X bounds before another frozen class-detection pilot.
'''
    # Avoid claiming a marginal-quantile subtraction is an actual interval gap.
    report=report.replace(f"DP24's X interval gap has Q50={dp['X_upper']['median']-dp['X_lower']['median']} by difference of marginal Q50 values (not the median gap); the production report separately retains each interval and its gap distribution.","DP24's actual per-group X interval gaps have nearest-rank Q50=912; each interval and the complete gap distribution remain in the production report.")
    report=report.replace('No second logic fault or formatting repair occurred.','No second logic fault occurred. One post-delivery formatting pass added prose spacing, with all numerical values unchanged; the pre-pilot controls and frozen production renderer were not altered.')
    unformatted=report
    report=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',report)
    report=report.replace('EN14','EN 14').replace('FI11','FI 11').replace('MI0','MI 0')
    assert re.findall(r'\d+(?:\.\d+)?',unformatted)==re.findall(r'\d+(?:\.\d+)?',report)
    (G/'NOTE_before_spacing.md').write_text(unformatted)
    note=ROOT/'notes/LETTER_CLASS_BLOCK_TEST_20261030.md';note.write_text(report)
    save(P/'FORMATTING_ONLY_1.json',dict(change='Prose spacing only after numbered tokens; no frozen code, values, production rows or renderer changed',before_sha256=sha(G/'NOTE_before_spacing.md'),after_sha256=sha(note),identical_ordered_numeric_tokens=True,formatting_repairs_used=1,remaining=2))
    (G/'NOTE_RENDER.html').write_text(MarkdownIt('commonmark').enable('table').render(report))
    pending='''# Step 698 — lane 3 handoff

Fixed letter routes provably project output labels to plaintext letter classes for DICE24, DP24, HARP83, DUET83 and LOCK18. The frozen synthetic 32-block pilot stopped STATISTIC_WEAK because broad certified X bounds and unproved X-optimal sets prevented either X or Q from passing the conservative paired gate; no main or Eye reading followed.

|ID|Tier|Idea / scope|Result|Evidence / limit|
|---|---|---|---|---|
|698-LCLASS|1|Fixed-route disjoint-voice output class projection|PROVED, synthetic|30,480 exhaustive toy word/state cases; ten full-size EN/FI carriers; exact blocks24/24/24/11,27/24/32,41/42,18/18/18/18/11. State-independent quotient leakage, not a plaintext decoder or key-bit reduction.|
|698-XQ|1|Best compatible passage subset X and passage-conditioned adjacent-class MI Q|STATISTIC_WEAK, pilot stop|32fresh paired blocks,128groups; fresh DP24 prototype per block; conservative sign-flip p=1 for both. X exact DP24/K0/R_6_3/null=3/0/9/3of32; DP24 J5=25/32; unrestricted-minus-restricted Q Q50=.116813bits. No main/power/Eye fit/weight move or recovery credit.|

Report: [LETTER_CLASS_BLOCK_TEST_20261030](../LETTER_CLASS_BLOCK_TEST_20261030.md). Compact protocol, pins, certificates, arm rows and validation are in results/letter_class_block_test_20261030/. X/Q differ from662's parity/OCT and638's F;661/662 repeat-map letter names have different meanings. NEXT: develop a faster exact synthetic passage-subset solver to close X bounds before another frozen pilot.
'''
    pending=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',pending)
    (ROOT/'notes/pending/step698_IDEAS_ROWS.md').write_text(pending)
    # Relocate startup bytecode generated before the child environment took
    # effect. No scientific code/values change; future commands set it outside
    # Python startup. All retained caches are now in ignored generated storage.
    cache=P/'__pycache__'
    if cache.exists():shutil.move(str(cache),str(G/'startup_bytecode'))
    save(P/'DELIVERY.json',dict(verdict='STATISTIC_WEAK',stage='pilot gate a',main_ran=False,power_simulated=False,all_required_executed_stage_checks_pass=True,validation=v,python=sys.version,versions={name:__import__(name).__version__ for name in ('numpy','scipy','ortools','markdown_it')},note_sha256=sha(note),render_sha256=sha(G/'NOTE_RENDER.html'),cache_placement='Initial task-local startup bytecode relocated to generated/startup_bytecode; subsequent invocations set PYTHONDONTWRITEBYTECODE before startup',no_unknown_readable_text=True,owned_paths=[str(P.relative_to(ROOT)),'notes/LETTER_CLASS_BLOCK_TEST_20261030.md','notes/pending/step698_IDEAS_ROWS.md']))
    files=[]
    for f in sorted(G.rglob('*')):
        if f.is_file():files.append(dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f)))
    save(P/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files)))
    clock('delivery_checkpoint',True)

if __name__=='__main__':main()
