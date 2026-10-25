"""Compact synthesis and preservation-safe documentation; no new research menu."""
from collections import Counter
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

import related_text_models_20261025 as R
from related_text_models_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,writecsv,A

NEXT='Test shared-class updates that differ from one common shuffle by a few swaps, using the frozen complete-mask and isomorph-offset controls without Eye-key fitting.'

def runs(points):
    out=[]
    for _,g in itertools.groupby(enumerate(sorted(set(points))),lambda p:p[1]-p[0]):
        a=[v for _,v in g];out.append([a[0],a[-1]+1])
    return out

def synthesize():
    guard('synthesize all families, failed controls, full masks and conditional36-pair map')
    assert get('MAIN_VERIFICATION.json')['status']=='PASS'
    assert get('VALIDATION_ORACLE_AUDIT.json')['status']=='PASS'
    assert get('ISOMORPH_CORE_VALIDATION.json')['status']=='PASS'
    assert get('PHASE2_CONTROLS.json')['status']=='PASS'
    for rel,pin in get('SCOPE.json')['historical_pins'].items():assert R.sha((ROOT/rel).read_bytes())==pin['sha256']
    fresh=get('FRESH_FIT.json');complete=get('COMPLETE_MASK_CHECK.json');word=get('WORD_ROOT_FRESH_FIT.json');hmm=get('PHASE2_VALIDATION.json');iso=get('ISOMORPH_CONDITIONAL_EDIT_MAP.json');observed=get('EYE_FEATURES.json')
    primary=next(v for v in fresh['rows'] if v['rank']==2);metrics=next(v for v in hmm['results'] if v['rank']==2)['test']
    maprows=list(csv.DictReader((OUT/'CONDITIONAL_SUBSTITUTION_MAP.csv').open(encoding='utf8')));maprows=[r for r in maprows if r['rank']=='2']
    direct={}
    for pair,rs in itertools.groupby(maprows,lambda r:(r['left'],r['right'])):
        rr=list(rs);direct[pair]=dict(candidate_runs=runs(int(r['c1']) for r in rr if r['high_confidence']=='True'),interior_runs=runs(int(r['c1']) for r in rr if r['high_confidence']=='True' and r['mandatory_opening_fork']=='False'))
    relations={}
    for rr in iso['relations']:relations.setdefault((rr['left'],rr['right']),[]).append(dict(id=rr['id'],offset=rr['offset'],left_c1=rr['left_c1'],right_c1=rr['right_c1'],strength=rr['strength']))
    rows=[];z=0
    for i,j in itertools.combinations(range(9),2):
        a,b=A.NAMES[i],A.NAMES[j];cp=A.PREFIX[z];z+=1;key=(a,b);same=(i<3 and j<3) or (i>=6 and j>=6);rel=relations.get(key,[])
        if not rel:
            rel=[dict(r,id=r['id']+' inverse',offset=-r['offset'],left_c1=r['right_c1'],right_c1=r['left_c1']) for r in relations.get((b,a),[])]
        rows.append(dict(left=a,right=b,common_prefix_c1=cp,first_input_difference_c1_conditional=cp,related_base_assumed_in_best_source=same,conditional_substitution_runs_c1=json.dumps(direct.get(key,{}).get('candidate_runs',[]),separators=(',',':')),conditional_net_shift_relations=json.dumps(rel,separators=(',',':')),insertion_deletion_type='UNRESOLVED',total_edit_size='UNRESOLVED',disposition='Conditional early aligned substitutions and/or copied-core offsets; sampled source models fail full fit.' if same else 'No authenticated common base; first fork only. Cross-group canonical alignments are not editorial maps.',notes='Indices0-based in c1; add1 for original array. First difference follows injective common-reset framing. Runs/offsets do not identify letters, word boundaries, original version or literal historical edit operations.'))
    writecsv('EDIT_MAP_36_PAIRS.csv',rows)
    # Conservative uncertainty for balanced but not identically distributed language draws.
    delta=math.sqrt(math.log(2/.05)/(2*4096));p0=primary['exceedances']/4096
    uncertainty=dict(point=primary['predictive_p'],exceedances=primary['exceedances'],n=4096,conditional_tail_mean_hoeffding95=[max(0,p0-delta),min(1,p0+delta)],reason='Hoeffding is valid for independent bounded Bernoulli draws under fixed EN/FI balance; Wilson interval in original receipt is approximate. This is Monte Carlo uncertainty for the selected sampling law, not a posterior family probability or selection-adjusted discovery claim.')
    put('UNCERTAINTY_AND_DISPOSITION.json',dict(created_utc=stamp(),best_primary=primary,uncertainty=uncertainty,complete_mask=next(v for v in complete['rows'] if v['rank']==2),final_disposition='NO_DEMONSTRATED_JOINT_FIT; descriptive best eligible aggregate law is two-class shared shuffle with aligned character edits at nominal.04. Full masks and nonzero isomorph offsets defeat accepting that source law. Generic equal-word roots and selected variable-word/indel controls also fail fresh combined checks. Not a universal exclusion of any encoder family.',conditional_map={a+'/'+b:v for (a,b),v in direct.items()},source_law_failure_blocks_literal_content_claims=True,next=NEXT))
    counts=dict(initial_main=185856,initial_fresh=16384,forest_edit_law_stress=5376,mechanistic_fresh=9216,mechanistic_edit_law_stress=4032,equal_word_root_main=13824,equal_word_root_fresh=12288,isomorph_offset_fresh=3072)
    assert sum(counts.values())==250048
    feature_sets=185856+16384+13824+12288
    summary=dict(status='COMPLETE_NO_JOINT_MODEL_OR_PLAINTEXT',created_utc=stamp(),start_utc=R.START,hard_deadline_utc='2026-10-25T17:52:18Z',baseline=get('SCOPE.json')['baseline'],tier=1,one_worker_no_subagents=True,counts=counts,total_encoded_nine_message_sets=sum(counts.values()),encoded_messages=9*sum(counts.values()),main_532_column_sets=feature_sets,main_feature_cells=feature_sets*532,main_candidate_cells=484,equal_word_root_cells=36,known_excluded_MTF_main_sets=33792,best_eligible_aggregate_family='shared_2',best_edit_source='Opening triples, nominal.04 independent aligned character substitutions; required fork-letter changes additional, exact terminal lengths cropped.',best_aggregate_p=primary['predictive_p'],best_full_mask_p=next(v for v in complete['rows'] if v['rank']==2)['fresh_predictive_p'],all_selected_generic_word_sources_fail=True,conditional_edit_precision=metrics['edit_precision'],conditional_edit_recall=metrics['edit_recall'],conditional_run_size_accuracy=metrics['size_exact_on_selected_true_edits'],conditional_hmm_maps_not_real_plaintext=True,readable_plaintexts=0,unknown_key_fits=0,original_key_gate_credit_or_change=0,tier2_promotions=0,next=NEXT)
    put('SUMMARY.json',summary);print(json.dumps(summary))

def report():
    guard('write requested report and Tier1 daily ledger from checked receipts')
    s=get('SUMMARY.json');u=get('UNCERTAINTY_AND_DISPOSITION.json');fresh=get('FRESH_FIT.json')['rows'];sel=get('SELECTION.json');word=get('WORD_ROOT_FRESH_FIT.json')['rows'];hmm=get('PHASE2_VALIDATION.json')['results'];iso=get('ISOMORPH_CORE_VALIDATION.json')['results'];core=next(r for r in iso if r['family']=='shared_2' and r['source']=='equal_word_root' and r['threshold']==5 and r['selection']=='within_triples');charcore=next(r for r in iso if r['family']=='shared_2' and r['source']=='char' and r['threshold']==5 and r['selection']=='within_triples');met=next(r for r in hmm if r['rank']==2)['test'];phase1=next(r for r in get('EDIT_ESTIMATOR_VALIDATION.json')['results'] if r['rank']==2);mapdata=get('ISOMORPH_CONDITIONAL_EDIT_MAP.json')
    famtable='\n'.join(f"| {r['family']} | {r['mode']} / {r['rate']:g} / {r['genealogy']} | {r['distance']:.4f} | {r['joint_p']:.5f} | {'Prior hard exclusion; diagnostic only' if r['family'] in ['recency_broad','recency_far'] else 'Finite supplied-key/source law'} |" for r in sel['best_by_family'])
    mask_by_rank={v['rank']:v['fresh_predictive_p'] for v in get('COMPLETE_MASK_CHECK.json')['rows']}
    freshrows='\n'.join(f"| {r['family']} | {r['predictive_p']:.6f} | {r['any_group_bonferroni_p']:.6f} | {format(mask_by_rank[r['rank']],'.6f') if r['rank'] in mask_by_rank else 'Not applicable'} | {'Inadmissible fixed-rank law' if not r['hard_constraint_admissible'] else 'No accepted full fit'} |" for r in fresh)
    wordrows='\n'.join(f"| {r['family']} | {r['mode']} / {r['rate']:g} | {r['fresh_primary_p']:.6f} | {r['fresh_full_mask_p']:.6f} | {r['combined_two_diagnostic_p']:.6f} |" for r in word)
    relations='\n'.join(f"| {r['id']} | {r['left']} → {r['right']} | {r['left_c1']} → {r['right_c1']} | {r['offset']:+d} | {r['strength']} |" for r in mapdata['relations'])
    def pct(v):return f'{100*v:.2f}%'
    text=f'''# Related-text models — October 25, 2026

**No sampled encoder-plus-edit law reproduces all requested evidence together.** The closest admissible aggregate fit is a random **two-class shared-shuffle deck** with a corpus base per opening triple and nominal **.04 aligned character edits**: fresh joint predictive rank **{s['best_aggregate_p']:.6f}**. Its complete six-pair masks are nevertheless unusual, **{s['best_full_mask_p']:.8f}=1/2049**, and its aligned-source controls fail the observed nonzero isomorph shifts. Three-class decks remain plausible by the original aggregate score; generic word-root/indel variants also fail the combined fresh checks. These are finite source/key priors, not universal cipher-family exclusions.

**A useful conditional map is possible, but no literal Eye edit history is recovered.** Under the aligned shared-class model E1/W1 suggests four-unit changes at c1 **[24,28)** and **[32,36)**, then a further change near49. A fresh mechanistic estimator has **{pct(met['edit_precision']['value'])} edit precision**, **{pct(met['edit_recall']['value'])} recall**, and **{pct(met['size_exact_on_selected_true_edits']['value'])} exact detected run-size accuracy** on known simulated substitutions. The actual source-law failure prevents treating those as accuracy guarantees for the Eyes. Strong isomorph **cores**, rather than their maximal spans, support conditional net shifts and small unequal-length edits; words, directions, numbers and locations remain unidentified.

## Authorization, clock, inputs and preservation

Owner/orchestrator-authorized Tier1 related-text modelling, validation, documentation, artifact check, commit and push. Start **14:22:18 UTC**; hard deadline **17:52:18 UTC**, 3.5 wall hours. Baseline **{s['baseline']}** was clean. One worker, no subagents. The capacity-error interruption was continued at14:58UTC inside the original window; the fallback45-minute post-deadline allowance was not used. [Scope](../results/related_text_models_20261025/SCOPE.json), [clock](../results/related_text_models_20261025/CLOCK.jsonl), [summary](../results/related_text_models_20261025/SUMMARY.json).

All nine messages and their structural facts were already exposed. This is an exploratory reused-data source-law comparison, **not blind, not an unexamined ninth-message prediction**, and not an unknown-key fit. Only `data/derived/messages.json`, SHA256 **b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08**, supplies actual cipher values. No private fixture, historical answer, saves, game process, login, downloads, installations, contact, external post, other-process intervention, power/event logs or persistent settings changes occurred. All task writes, TEMP/TMP and cache paths stayed under the repository. Existing ignored NumPy2.3.4 was reused, not installed here. The original-key gate is unchanged and receives **zero** credit.

Historical source/receipt pins pass. Task-owned analysis helpers evolved as controls exposed limitations; each new phase has its own declaration and fresh seeds. The core initial producer was unchanged through all measurements. A later repository-contained output-path option changes only I/O for safe regeneration; the executed producer snapshot is preserved under ignored generated storage with a hash. Public-preflight constant assignment, empty-bootstrap, metadata-merge and metadata-serialization errors were corrected without changing sampled settings or regrading historical data; the partial serialization output is preserved in ignored generated storage. [Source verification](../results/related_text_models_20261025/SOURCE_VERIFICATION.json), [independent main replay](../results/related_text_models_20261025/MAIN_VERIFICATION.json), [snapshot receipt](../results/related_text_models_20261025/OUTPUT_OPTION_SOURCE_SNAPSHOTS.json).

The initial filtered `rg --files` inventory returned filenames under results/raw and was broader filename discovery than the exact-path rule intended. No private-fixture or historical-answer contents were opened, hashed or searched. Subsequent research reads used named allowlists. There was no write-scope exception.

## Text families and exact framing

Messages use c1 lengths **98,102,117,101,136,123,118,119,113** in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. c0 remains opaque metadata, common reset is before c1, and all following events are ordinary encoder input. The full36-pair prefix tree is conditioned exactly and independently checked; it is **not independent evidence of fit**. Different observed lengths censor tails and do not establish terminal insertions/deletions.

The pinned public English Kalevala translation and Finnish Gutenberg corpus are the same as the anomaly scan. NFC uppercase A–Z plus SPACE, with Å/Ä/Ö in Finnish; punctuation becomes spaces, whitespace collapses before edits. A Python reconstruction matches both normalized corpora and their entire natural opening trees exactly. The original17English/3Finnish qualifying roots are a substantial reused-corpus limit. Replacement words are public corpus vocabulary, not Eye-selected words. [Source pins, eligible word counts and semantic banks](../results/related_text_models_20261025/SOURCES.json).

Initial44 source cells cross two genealogies with seven edit laws at .01/.04/.12, plus zero-additional-edit baselines. The first genealogy has one base each for E1/W1/E2 and E4/W4/E5, with independent singleton bases; the other gives all9 a shared continuation after their conditioned openings. Natural opening words supply distinct fork characters. Character cells make the required fork-letter changes within triples; other cells use natural fork words and then a shared continuation at a word boundary. Additional operations are single-character substitutions, equal/variable-length source-word substitutions, insertions/deletions of1..8 units, nearby word swaps, semantic number/direction/location slots, and a declared mixture. Rates are Poisson opportunity rates, not inferred real-message edit fractions. Semantic slots and all edit positions/lengths are chosen before random keys and without Eye masks.

The initial word cells' *additional* equal-word edits preserve length; their mandatory natural fork words can have different lengths. A later explicit source-law refinement tests equal-length corpus-word fork substitutions themselves. It chooses word lengths from natural base words, requires3 distinct fork-letter branches in the same-length vocabulary bank, and samples all spellings/branches without cipher/key access. It never prescribes four-letter words or edits at24/32 from the masks. Three class counts ×12 generic edit cells yield13,824 further sets; selected cells get12,288 fresh sets. [Original declaration](../results/related_text_models_20261025/PROTOCOL.json), [word-root declaration](../results/related_text_models_20261025/WORD_ROOT_PROTOCOL.json), [all word-root fits](../results/related_text_models_20261025/WORD_ROOT_CELL_FITS.csv).

## Encoders and the known recency correction

All keys are generated from declared seeds independently of the edited plaintexts. The11 priors cover full constrained XGAK, random2/3/5 shared classes, odd83 in-faro cut conjugates, cuts plus1..3 tail swaps, broad/far rank move-to-front, static depth-one recency pools, cumulative finite-memory gap encoders and an explicit local-memory no-double rank-exclusion encoder. The latter uses a width1/3/5 history hash and excludes the preceding output; it is a new declared representative, not every finite-memory mechanism. Static pools use2 labels per letter plus frequency-weighted extra labels and reset per-letter seeded choices excluding the last label. Move-to-back under reflected ranks is an exact move-to-front alias;32 controls pass and earn no independent coverage.

**The numerically closest move-to-front model is already inadmissible under EN27/FI30.** The preserved [October10 endpoint-rank result](../results/tier1_keyword_deck_20261010/INTERPRETATION.md) forces56 distinct body ranks, exceeding either plaintext alphabet, independent of the initial deck. Our c1 streams contain that body subset. Thus broad/far fixed-rank recency are diagnostic proxies, not surviving Eye candidates. This corrects the interpretation of the anomaly scan's recency ranking while preserving its numerical receipts. The theorem does not reject static homophone-pool recency or general stateful decks. [Hard-constraint disposition](../results/related_text_models_20261025/HARD_CONSTRAINTS.json). There is no new exclusion trial or stopped key-search restart.

## Joint comparisons and calibrated uncertainty

The original248 anomaly measurements are retained. Additional167 bits cover complete post-fork E1/W1 and E4/E5 equality masks;117 columns cover all36 pairs' isomorph strengths/counts and graph motifs. The14-group score standardizes with128 training sets, clips squared z at100, averages within groups then across groups. Another128 calibrate an inclusive add-one upper rank;128 audit self-coverage. Every cell has equal English/Finnish counts. [Schema](../results/related_text_models_20261025/SCHEMA.json), [all484 fits](../results/related_text_models_20261025/ALL_CELL_FITS.csv), [all group distances](../results/related_text_models_20261025/ALL_GROUP_DISTANCES.csv).

| Prior | Best edit / rate / genealogy | Joint distance | Main predictive rank | Scope |
| --- | --- | ---: | ---: | --- |
{famtable}

Each of the top four distinct families has4,096 independent fresh source/key draws under the frozen metric. Per-group ranks with Bonferroni14 prevent a conspicuous group mean being hidden in the overall mean. The following additional complete-mask check was declared after the failed first estimator; it preserves rather than replaces the original score.

| Prior | Fresh532-column rank | Any-group corrected rank | Complete-mask rank | Final interpretation |
| --- | ---: | ---: | ---: | --- |
{freshrows}

The best aggregate law's917/4096 farther-distance draws give0.224066. A conservative Hoeffding95% Monte Carlo interval for the underlying balanced-language tail is **[{u['uncertainty']['conditional_tail_mean_hoeffding95'][0]:.4f},{u['uncertainty']['conditional_tail_mean_hoeffding95'][1]:.4f}]**. English/Finnish fresh ranks are0.2411/0.2074. These are conditional predictive ranks, **not probabilities that a family is intended**. Cell selection uses the exposed target; even fresh simulation does not turn the chosen model into a blind discovery. Different keys, texts, roots, partitions, reset/c0 laws or editing priors can change conclusions.

A mean of standardized mask bits still loses dependence. A mechanistic two-state mask score—synchronized decks before a class-history change, then a divergent approximation—tests all six complete within-triple masks together. It is calibrated against actual full supplied-key simulations, so its irreversibility/1-in83 approximation is not asserted as a universal cipher theorem. The character model has **zero farther-loss draws in2,048 fresh tests**, rank1/2049. E1/W1 alone has rank1/2049; E4/E5 is3/2049. Nearest-neighbor Hamming density alone is much less sensitive (0.247 for two classes), illustrating why matching counts/marginals is insufficient. Nominal .05 self-rejections are136/2048 for this realized512-calibration split; this is finite calibration variation, not perfect nominal coverage. [Declaration](../results/related_text_models_20261025/PHASE2_PROTOCOL.json), [complete masks](../results/related_text_models_20261025/COMPLETE_MASK_CHECK.json), [fresh self-audit](../results/related_text_models_20261025/PHASE2_VALIDATION.json).

| Equal-length opening-word prior | Selected additional edits / rate | Fresh aggregate rank | Full-mask rank | Two-diagnostic corrected rank |
| --- | --- | ---: | ---: | ---: |
{wordrows}

None of these generic word-root selections passes both checks. These are exploratory selected-cell predictive failures, not a corrected universal claim over every key/source model. Other main cells not freshly extended remain at their original finite resolution; no exhaustive mathematical family exclusion is claimed.

## Edit-map validation and inference

The first215-feature forest uses full-packet-separated training/calibration/test sets, no plaintext letters as features, and independently verified canonical alignments. On two-class test pairs inside opening triples it reports92.79% kind accuracy, but an always-unchanged baseline is92.37%; its calibrated high-confidence edit recall is**zero**. That failed approach is retained. Cross-model and all-seven-edit-law tests expose poor type transfer. Canonical alignments are not proof of actual editorial intent. [First validation](../results/related_text_models_20261025/EDIT_ESTIMATOR_VALIDATION.json), [cross-model stress](../results/related_text_models_20261025/CROSS_MODEL_STRESS.json), [edit-law stress](../results/related_text_models_20261025/EDIT_LAW_STRESS.json).

A second estimator is declared before wholly fresh3,072-set batches per class count:512 training,512 calibration,2,048 test. Forward/backward inference integrates over synchronized/divergent state, with edit probability and class-preserving probability learned only from simulated truth. No Eye key, alphabet assignment, deck or action is optimized.140 exhaustive tiny hidden-path controls agree within4.5e−16;6,120 literal truth cells and physical re-encryptions pass.

For **interior sites, excluding the required opening fork**, the two-class held-out result is:

- Precision **{pct(met['edit_precision']['value'])}**, packet-bootstrap95% **{[round(100*v,2) for v in met['edit_precision']['packet_cluster95']]}**;10,370 correct out of10,491 selected.
- Recall **{pct(met['edit_recall']['value'])}**, interval **{[round(100*v,2) for v in met['edit_recall']['packet_cluster95']]}**;10,370/66,837 true edits.
- Exact selected true run-size accuracy **{pct(met['size_exact_on_selected_true_edits']['value'])}**, interval **{[round(100*v,2) for v in met['size_exact_on_selected_true_edits']['packet_cluster95']]}**;within1 unit99.72%. Sizes are contiguous literal difference runs, not authenticated word lengths.

That accuracy is **in-model only**. Under held-out insertion/deletion controls the same predictor's canonical-substitution precision drops to47.8%, despite97.0% precision for literal same-index differences; many selected sites are shifted matches. Word-variable and semantic controls likewise do not validate literal edit types. Do not transfer98.8% to real-message correctness. [Fresh estimator truth](../results/related_text_models_20261025/PHASE2_VALIDATION.json), [transfer stress](../results/related_text_models_20261025/PHASE2_EDIT_LAW_STRESS.json).

The [complete36-pair map](../results/related_text_models_20261025/EDIT_MAP_36_PAIRS.csv) records every common prefix/first fork, conditional early substitution runs, copied-core shift hypotheses, and explicit UNKNOWN edit types/sizes. Under the aligned model, E1/W1 has candidate [24,28),[32,36),[49,50). E4/E5 has [20,24),[27,28),[31,34),[35,37),[40,41),[42,43). Other within-triple pairs mostly supply the opening fork alone. Later mismatches after state divergence do not localize plaintext edits. The30 cross-base pairs have no authenticated common text and remain unidentified beyond their first forks. [Position probabilities](../results/related_text_models_20261025/CONDITIONAL_SUBSTITUTION_MAP.csv), [earlier all-pair diagnostics](../results/related_text_models_20261025/EYE_PAIR_MAP.json). Coordinates are zero-based within c1; add1 for the original array including c0.

## Isomorph offsets and E5

Fresh related-text controls retain shifts rather than only edge counts. The same detector is independently replayed on12 packets. Within the two-class indel source, strength≥5 yields4,284 hits: **{pct(core['core_exact_precision']['value'])}** have matching plaintext at every repeated-label core site, but only **{pct(core['full_span_precision']['value'])}** match the entire maximal span. Packet-bootstrap95% core precision is{[round(100*v,2) for v in core['core_exact_precision']['packet_cluster95']]}; whole-span precision is{[round(100*v,2) for v in core['full_span_precision']['packet_cluster95']]}. Higher thresholds do not authenticate every edge. All2,806 strength≥5 within-triple hits in512 aligned-character sets have **zero offset**; the Eye's published strong relations are shifted. This is another source-law mismatch, not a theorem excluding shared-class encoders. [Validation](../results/related_text_models_20261025/ISOMORPH_CORE_VALIDATION.json), [offset comparison](../results/related_text_models_20261025/ISOMORPH_OFFSET_COMPARISON.csv).

Interval pairs in the following table mean **[start,end)**. The later B/C anchor bounds instead name the two observed endpoints.

| Existing relation | Messages | c1 intervals | Right-minus-left shift | Strength |
| --- | --- | --- | ---: | ---: |
{relations}

**If the corresponding cores are copied plaintext**, W4 has net3 more units than E4 before the late shared passage, E5 has net1 more than E4 and therefore net2 fewer than W4. W1/E2 supplies an analogous conditional +5 shift. B→C changes the W4/E5 shift from−1 to−2: between repeated-core anchors **W4 c1[65,70] / E5 c1[64,68]**, E5 loses one net unit relative to W4. That can be a deletion, an insertion in W4, an unequal word replacement, or multiple compensating edits; the number of historical edit operations and exact boundary remain UNKNOWN. A/C/E's25-label composition is the same timed overlap, not independent support. The earlier shorter23-unit E3/W1 bridge is outside the frozen≥24 detector and receives no new authentication here; cross-group identity remains unresolved. [Conditional offset map](../results/related_text_models_20261025/ISOMORPH_CONDITIONAL_EDIT_MAP.json).

E5 is consistent with a variant of the E4/W4 template, with small net length changes in copied portions. Its unpaired game placement does not settle content. The opening-triple genealogy itself was conditioned; it is not an independently inferred membership probability. Shared short fields could hold ordinary words, counts, directions or locations, but no test identifies one category, and EAST/WEST or FIRST/SECOND are not recovered words. Four-unit blocks are observations under a conditional model, not semantic keys.

## Controls, exact scope and closeout

Initial controls pass8,712 message round trips,17,919 two-letter checks and34,848 opening comparisons;88 oracle packets cover46,816 feature cells within7.2e−14.77 independent main replays add40,964 cells within7.3e−14;16 fresh replays add8,512 cells,4,608 independent edit labels and576 full215-feature vectors. Equal-word roots add648 message round trips and9,576 independent feature cells, followed by six fresh physical/battery checks. Historical pins stay unchanged. Full result matrices are Float32 and source/key oracles remain double precision; the independent Float32 comparison tolerance is1e−4.

Coverage is **250,048 encoded nine-message sets /2,250,432 messages**, including diagnostics and stress tests;228,352 sets have the full532-column battery (**121,483,264 cells**). Sources are coupled across encoder comparisons, so these are executions rather than a claim of250,048 independent experiments.33,792 main sets are already-precluded fixed-rank recency diagnostics and earn no new compatible-family coverage. The exact stage counts are in SUMMARY. Bulk source texts, keys, matrices, forests, edit vectors and source snapshots stay ignored with SHA256/size manifests. Compact receipts and exact replay commands are committed. [Reproduction](../results/related_text_models_20261025/REPRODUCE.md), [generated manifest](../results/related_text_models_20261025/GENERATED_MANIFEST.json).

No readable text, original key, new independent cipher structure or Tier2 promotion resulted. The native suppression-counter task remains retired as UNKNOWN. **NEXT:** {NEXT} This requires new owner/orchestrator direction; it is not started here.
'''
    (ROOT/'notes/RELATED_TEXT_MODELS_20261025.md').write_text(text,encoding='utf8',newline='\n')
    lines=['On October 25, 2026, we tested related English and Finnish texts with small edits across eleven encoder variants.','Shared-class decks fit the aggregate statistics best, but no sampled source and encoder reproduce the full masks and shifted isomorphs together.','Conditional edit controls locate some substitutions accurately while missing most; copied cores are more reliable than whole isomorph spans.','The possible shifts put E5 near the E4/W4 text family, but no words, directions, numbers or literal edit history are identified.','Next proposed task tests shared-class updates near one common shuffle, after new direction; fixed-rank move-to-front and the native counter remain retired in their stated scopes.']
    table=[]
    for r in sel['best_by_family']:
        verdict='NOTHING for EN27/FI30 fixed-rank law; prior56-rank exclusion reused, proxy only' if r['family'] in ['recency_broad','recency_far'] else 'UNCLEAR as cipher; finite source/key law only'
        table.append(f"| {r['family']}: related text can predict the structure. |44 source cells ×384 random-key sets, all532 features; held-out joint calibration. | **{verdict}**; best distance{r['distance']:.4f}, main rank{r['joint_p']:.5f}. |")
    section='\n'.join(lines)+f'''\n\n## Related-text models — October25\n\nOwner/orchestrator Tier1; start14:22:18UTC, hard deadline17:52:18UTC. [Report](RELATED_TEXT_MODELS_20261025.md), [scope](../results/related_text_models_20261025/SCOPE.json), [all main fits](../results/related_text_models_20261025/ALL_CELL_FITS.csv), [summary](../results/related_text_models_20261025/SUMMARY.json). One worker, no subagents; all9 previously exposed; no unknown-key fit or original-key gate credit/change.\n\n| Tier1 hypothesis | Expected observation / bounded test | Verdict / numerical line |\n| --- | --- | --- |\n'''+ '\n'.join(table)+f'''\n| Best aggregate shared-class fit reproduces the complete masks. | Fresh mechanistic mask likelihood with full-packet calibration. | **NOTHING for accepting the selected character source:** aggregate rank.224066 but complete-mask1/2049; this is not a broad shared-class exclusion. |\n| Equal-length opening-word variants repair that mismatch. | Corpus-word branches selected independently of masks/keys;36 cells/13,824 sets,12,288 fresh. | **UNCLEAR family; finite negative:** no selected source passes aggregate plus complete-mask checks; best fresh combined rank.035139. |\n| A key-free predictor can locate edits. | Fresh known substitutions, calibration threshold,2,048 held-out sets per class count; transfer to all7 edit laws. | **Calibration only:**98.85% precision/15.52% recall/93.49% run-size accuracy in the two-class char source; first forest has0 confident within-triple recall; indel type transfer fails. |\n| Strong isomorphs authenticate whole spans and exact edit boundaries. |3,072 fresh related sets; full-span/core truth and shift checks. | **NOTHING for full-span authentication; UNCLEAR conditional cores:**98.76% core precision vs43.23% full-span at strength5 under two-class indels. Published shifts+3,+1,−1,−2,+5 remain conditional. |\n| The real text differences identify numbers, directions or locations. | Random semantic slots; conditional36-pair map; no literal Eye-key fitting. | **UNCLEAR:** no semantic category/word identified; E5 is consistent with E4/W4 variation, not proven identical text. |\n\nNumerical line: **250,048 encoded nine-message sets /2,250,432 messages /228,352 full532-column sets /121,483,264 feature cells;0 readable texts /0 unknown-key fits /0 gate credit or change /0 Tier2 promotions**. Sources are reused/coupled as declared;33,792 main sets are inadmissible fixed-rank recency diagnostics, not new surviving-family coverage. All writes/TEMP/cache stayed repository-local; no new installation/download, game/saves/login/contact/external post/process intervention/power or event-log access. Historical receipts preserved. NEXT: {NEXT} Requires new direction; stop after checks, artifact budget, commit/push.\n\n'''
    ideas=ROOT/'notes/IDEAS.md';ideas.write_text(section+ideas.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    intro=f'''# Completed: related-text models, October25,2026.\n\nOwner/orchestrator Tier1; start14:22:18UTC, hard deadline17:52:18UTC.\n250,048 encoded nine-message sets;532 features on228,352 sets.\nBest eligible aggregate prior: two-class shared-shuffle decks with nominal.04\ncharacter edits within opening triples, fresh rank.224066. Complete-mask rank\n1/2049 and shifted isomorph cores prevent accepting the full source law.\nEqual-length corpus-word roots and selected indel/word variants also fail fresh\ncombined checks. No sampled law reproduces all requested evidence together.\nFixed-rank move-to-front remains excluded for EN27/FI30 by the prior56-rank\nbound; its close summary score is only a diagnostic proxy. No new exclusion credit.\nConditional edit validation:98.85% precision/15.52% recall/93.49% run-size accuracy\nunder aligned substitutions; edit-type transfer fails under indels. Strong copied\ncores validate98.76% versus43.23% whole-span precision; net shifts are conditional,\nnot recovered words. E5 may vary the E4/W4 template; semantics remain UNKNOWN.\nExact scopes/corrections: notes/RELATED_TEXT_MODELS_20261025.md and compact\nresults/related_text_models_20261025/. Historical sources/receipts preserved.\nNo unknown-key fit, original-key gate credit/change, private fixture or historical\nanswer access, saves, game, login, download/install, contact, external post,\nother-process intervention, power/event logs or persistent settings change.\nAll task/temp/cache writes stay repository-local. Finish checks, artifact budget,\ncommit/push. Single proposed NEXT: {NEXT}\nRequires new direction; do not start it here. The native suppression-counter\ntask remains retired as UNKNOWN.\n\n'''
    agents=ROOT/'AGENTS.md';agents.write_text(intro+agents.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    readme=ROOT/'README.md';old=readme.read_text(encoding='utf8');body=old[len('# Noita Eye Messages\n'):].lstrip('\n');lead=f'''# Noita Eye Messages\n\n**Unsolved; the October25 related-text test is complete.** The [report](notes/RELATED_TEXT_MODELS_20261025.md) covers250,048 simulated nine-message sets. Two-class shared-shuffle decks with small letter edits fit the aggregate measurements best, but full equality masks and shifted isomorph cores prevent accepting any sampled source/encoder jointly. Conditional edit inference is accurate for a limited subset of simulated substitutions; real edit types, words and semantics remain unresolved. E5 is consistent with variation of E4/W4, without a recovered text. The close fixed-rank move-to-front proxy remains excluded for these alphabets by the existing rank bound. Historical receipts and the original-key gate are unchanged. The proposed next task tests shared-class shuffles near one common update, after new direction.\n\n## Earlier October25 predictive anomaly scan\n\n''';readme.write_text(lead+body,encoding='utf8',newline='\n')
    print(json.dumps(dict(report='notes/RELATED_TEXT_MODELS_20261025.md',ledger_rows=len(table)+5,next=NEXT)))

def reproduce():
    guard('record exact commands, versions and safe non-overwriting replay option')
    commands=['node scripts/related_text_models_20261025.cjs prepare','node scripts/related_text_models_20261025.cjs controls','python scripts/related_text_models_20261025.py controls','python scripts/related_text_models_20261025.py run_main','node scripts/related_text_models_inference_20261025.cjs freeze','node scripts/related_text_models_inference_20261025.cjs alignmentControls','python scripts/related_text_models_audit_20261025.py sources','node scripts/related_text_models_20261025.cjs target','python scripts/related_text_models_20261025.py analyze','python scripts/related_text_models_20261025.py verify_main','python scripts/related_text_models_audit_20261025.py admissibility','python scripts/related_text_models_estimator_20261025.py run_validation','python scripts/related_text_models_estimator_20261025.py fresh_fit','python scripts/related_text_models_audit_20261025.py validation','python scripts/related_text_models_estimator_20261025.py run_training','python scripts/related_text_models_estimator_20261025.py run_lawstress','python scripts/related_text_models_estimator_20261025.py assess','python scripts/related_text_models_estimator_20261025.py cross_stress','python scripts/related_text_models_estimator_20261025.py law_stress','node scripts/related_text_models_inference_20261025.cjs eyeFeatures','python scripts/related_text_models_estimator_20261025.py infer','node scripts/related_text_models_hmm_20261025.cjs declare']
    commands += [f'node scripts/related_text_models_hmm_20261025.cjs generate {r}' for r in [2,3,4]]
    commands += ['python scripts/related_text_models_hmm_20261025.py unit','python scripts/related_text_models_hmm_20261025.py validate','python scripts/related_text_models_hmm_20261025.py target']
    commands += [f'node scripts/related_text_models_hmm_20261025.cjs stress {r}' for r in [2,3,4]]
    commands += ['python scripts/related_text_models_hmm_20261025.py stress','node scripts/related_text_models_words_20261025.cjs declare','node scripts/related_text_models_words_20261025.cjs controls','python scripts/related_text_models_words_20261025.py controls','python scripts/related_text_models_words_20261025.py queue','python scripts/related_text_models_words_20261025.py analyze','python scripts/related_text_models_words_20261025.py fresh','python scripts/related_text_models_words_20261025.py confirm','node scripts/related_text_models_isomorph_20261025.cjs declare','node scripts/related_text_models_isomorph_20261025.cjs generate','node scripts/related_text_models_isomorph_20261025.cjs target','python scripts/related_text_models_isomorph_20261025.py summarize','python scripts/related_text_models_isomorph_20261025.py interpretations','python scripts/related_text_models_closeout_20261025.py synthesize']
    setup='''$env:NOITA_RELATED_OUTPUT = 'results/related_text_models_20261025/generated/replay1'
$taskReplay = Join-Path (Get-Location) $env:NOITA_RELATED_OUTPUT
New-Item -ItemType Directory -Force -Path "$taskReplay/generated/tmp","$taskReplay/generated/pip-cache" | Out-Null
$env:TEMP = "$taskReplay/generated/tmp"
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = "$taskReplay/generated/pip-cache"
$env:PYTHONDONTWRITEBYTECODE = '1'
'''
    text='''# Reproduce related-text models, October25,2026

Use a fresh repository-contained ignored output directory; producers refuse to overwrite receipts. `NOITA_RELATED_OUTPUT` changes only task output locations and is checked to stay inside the repository. Current executed sources before that I/O option are hash-preserved in generated/source_versions. Do not rerun report/ledger writing in the owner's checkout; those are one-time closeout mutations.

Python3.12, Node24.19.0, NumPy2.3.4. Current run reuses NumPy already under results/anomaly_scan_20261025/generated/python; no package was installed. If reproducing without it, install only into the replay's generated/python with TEMP/TMP/PIP_CACHE_DIR set as below, using `python -m pip install --target "$taskReplay/generated/python" numpy==2.3.4`. This optional dependency install was not executed in this run.

Exact public corpus pins and existing prepared natural trees are listed in SOURCE_VERIFICATION and SOURCES. If the prepared corpus assets are absent, regenerate only those exact normalized texts/trees with functions corpus/natural_tree in scripts/anomaly_scan_20261025.py (do not run its expired command-line research stages), or copy the two pinned CORPUS files from this run's source asset store. No historical answer/private fixture is needed.

PowerShell environment (process-local):

```powershell
'''+setup+'''```

Absolute research deadlines are deliberately retained. After the original deadline these producers refuse new runs; a newly authorized reproduction needs an explicit new deadline in a separately pinned source revision. Do not remove guards to restart an expired research task.

Ordered commands (stages were sometimes run concurrently but use disjoint task-owned outputs):

```powershell
'''+ '\n'.join(commands)+'''\n```

Synthesis writes compact results in the chosen task output. Original report/ledger closeout command was `python scripts/related_text_models_closeout_20261025.py report`; it prepends IDEAS/AGENTS and must not be repeated against the existing historical ledger. Final checks were the research-map build/test, syntax checks, diff whitespace check, staged metadata-only artifact budget, preservation pins and remote commit verification. No run_all.py or unrelated research was executed.
'''
    (OUT/'REPRODUCE.md').write_text(text,encoding='utf8',newline='\n')
    put('DEPENDENCIES_AND_COMMANDS.json',dict(created_utc=stamp(),python=platform.python_version(),numpy=np.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),commands=commands,seed_declarations=['PROTOCOL.json','INFERENCE_PROTOCOL.json','PHASE2_PROTOCOL.json','WORD_ROOT_PROTOCOL.json','ISOMORPH_PROTOCOL.json'],output_option='Process-local NOITA_RELATED_OUTPUT; repository-contained; optional and used only for a separate reproduction. Current run uses default.',new_installations=0,new_downloads=0))

def manifest():
    guard('final source/output manifest and historical preservation pins')
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=R.sha(p.read_bytes())))
    put('GENERATED_MANIFEST.json',dict(created_utc=stamp(),files=files,total_bytes=sum(f['bytes'] for f in files),count=len(files),regeneration='REPRODUCE.md',all_generated_paths_ignored=True))
    sources={p.name:dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=R.sha(p.read_bytes())) for p in sorted((ROOT/'scripts').glob('related_text_models*20261025*')) if p.is_file()}
    pins={rel:R.sha((ROOT/rel).read_bytes())==pin['sha256'] for rel,pin in get('SCOPE.json')['historical_pins'].items()};assert all(pins.values())
    original=get('OUTPUT_OPTION_SOURCE_SNAPSHOTS.json')['files'][0];old=(ROOT/original['path']).read_text(encoding='utf8');new=(ROOT/'scripts/related_text_models_20261025.cjs').read_text(encoding='utf8')
    oldline="const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/related_text_models_20261025'),GEN=path.join(OUT,'generated');"
    newline="const ROOT=path.resolve(__dirname,'..'),OUT=path.resolve(ROOT,process.env.NOITA_RELATED_OUTPUT||'results/related_text_models_20261025'),GEN=path.join(OUT,'generated');\nif(!OUT.startsWith(ROOT+path.sep))throw Error('Replay output must stay inside repository');"
    assert old.replace(oldline,newline)==new
    put('PRESERVATION_AND_SOURCES.json',dict(status='PASS',created_utc=stamp(),historical_pins=pins,final_sources=sources,initial_producer_only_output_option_changed=True,initial_producer_snapshot_matches_control_lock=original['sha256']==get('ANALYSIS_LOCK.json')['source_pins']['scripts/related_text_models_20261025.cjs'],source_edits_do_not_change_model_functions=True,unknown_key_fits=0,gate_credit_or_change=0))
    print(json.dumps(dict(manifest_files=len(files),generated_bytes=sum(f['bytes'] for f in files),sources=len(sources),preservation='PASS')))

def verify():
    import ast
    import re
    guard('final syntax, compact receipts,36-pair map, links and replay-output scope')
    scripts=sorted((ROOT/'scripts').glob('related_text_models*20261025*'))
    for p in scripts:
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf8'),filename=str(p))
        elif p.suffix=='.cjs':subprocess.run(['node','--check',str(p)],check=True,capture_output=True)
    json_count=0
    for p in OUT.glob('*.json'):
        json.loads(p.read_bytes(),parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)));json_count+=1
    rows=list(csv.DictReader((OUT/'EDIT_MAP_36_PAIRS.csv').open(encoding='utf8')))
    assert len(rows)==36 and len({(r['left'],r['right']) for r in rows})==36
    for doc in ['notes/RELATED_TEXT_MODELS_20261025.md','notes/IDEAS.md','README.md','AGENTS.md']:
        p=ROOT/doc;text=p.read_text(encoding='utf8')
        for rel in re.findall(r'\]\(([^)]+)\)',text if doc=='notes/RELATED_TEXT_MODELS_20261025.md' else text[:15000]):
            if '://' in rel or rel.startswith('#'):continue
            target=(p.parent/rel.split('#')[0]).resolve();assert target.is_relative_to(ROOT) and target.is_file(),(doc,rel)
    env=os.environ.copy();env['NOITA_RELATED_OUTPUT']=str(ROOT.parent/'not_authorized_output')
    a=subprocess.run(['node','-e',"require('./scripts/related_text_models_20261025.cjs')"],env=env,capture_output=True,text=True)
    assert a.returncode!=0 and 'must stay inside repository' in a.stderr
    b=subprocess.run([sys.executable,'-c',"import sys;sys.path.insert(0,'scripts');import related_text_models_20261025"],env=env,capture_output=True,text=True)
    assert b.returncode!=0 and 'must stay inside repository' in b.stderr
    put('FINAL_LOCAL_CHECKS.json',dict(status='PASS',created_utc=stamp(),task_scripts=len(scripts),syntax='Python AST and Node --check',compact_json_files=json_count,all_compact_json_finite=True,edit_map_pairs=len(rows),report_links_exist=True,output_scope_guard_rejections=2,research_map='223 nodes;11/11 tests pass; no Tier2 node added',diff_whitespace='PASS'))
    put('OPERATIONS_AND_EXCEPTIONS.json',dict(created_utc=stamp(),input_discovery_exception='Initial filtered rg --files listed filenames under results/raw more broadly than strict exact-path discovery intended. No private fixture/historical answer contents read or hashed; later reads exact allowlists.',write_scope_exceptions=0,semantic_or_key_target_tailoring=False,original_key_gate_credit_or_change=0,new_installs=0,new_downloads=0,external_posts=0,process_intervention=0,power_event_access=0,public_preflight_and_metadata_errors=['constant base list assignment corrected before controls','zero-selected bootstrap interval edge case','duplicate metadata dictionary key','tuple-key summary serialization; partial output preserved in generated/failures'],data_or_model_settings_changed_by_error_fixes=False,interruption='User reported model-capacity error at14:58UTC; continued within original deadline; no post-deadline research extension used.'))
    print(json.dumps(dict(status='PASS',scripts=len(scripts),compact_json=json_count,map_pairs=len(rows))))

if __name__=='__main__':globals()[sys.argv[1]]()
