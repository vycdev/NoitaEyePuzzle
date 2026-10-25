"""Read completed matrices, verify rank arithmetic, and write compact scan receipts.

No simulation settings are changed here. The pre-target source hashes stay fixed.
"""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

import anomaly_scan_20261025 as A
import numpy as np


def summarize():
    A.guard('complete-matrix audit, exact rank arithmetic and descriptive fresh fit')
    schema=A.get('SCHEMA.json');names=schema['names'];groups=np.array(schema['groups']);m=len(names)
    lock=A.get('ANALYSIS_LOCK.json')
    for p,pin in lock['files'].items():assert A.sha((A.ROOT/p).read_bytes())==pin,(p,'changed after analysis lock')
    eye=np.array(A.get('EYE_FEATURES.json')['values']);confirmation=A.get('CONFIRMATION.json')
    flagged=confirmation['details'];candidates={r['index']:r for r in flagged};by={};fit=[];rows=[];language_rows=[]
    for f in A.FAMILIES:
        initial=A.get('generated/DISCOVERY_'+f+'.json');fresh=A.get('generated/FRESH_'+f+'.json')
        assert initial['names']==fresh['names']==names
        assert len(initial['rows'])==1024 and len(fresh['rows'])==16384
        x=np.array([r['values'] for r in fresh['rows']]);first=np.array([r['values'] for r in initial['rows']])
        assert x.shape==(16384,m) and first.shape==(1024,m) and np.isfinite(x).all() and np.isfinite(first).all()
        assert Counter(r['lang'] for r in fresh['rows'])=={'en':8192,'fi':8192}
        lo,hi,p=A.tails(eye,x)
        for j,n in enumerate(names):
            rows.append([f,n,float(eye[j]),float(lo[j]),float(hi[j]),float(p[j]),
                float(np.quantile(x[:,j],.01)),float(np.quantile(x[:,j],.99)),float(x[:,j].mean()),float(x[:,j].std()),float(x[:,j].max())])
        for lang in ['en','fi']:
            z=x[[r['lang']==lang for r in fresh['rows']]];ll,hh,pp=A.tails(eye,z)
            for j,n in enumerate(names):language_rows.append([f,lang,n,float(ll[j]),float(hh[j]),float(pp[j])])
        by[f]={}
        for j in candidates:
            low=int(sum(x[:,j]<=eye[j]));high=int(sum(x[:,j]>=eye[j]));exact=min(Fraction(1),2*min(Fraction(low+1,len(x)+1),Fraction(high+1,len(x)+1)))
            expected=candidates[j]['families'][f]
            assert low==expected['lower_count'] and high==expected['upper_count']
            assert abs(float(exact)-expected['p_two'])<1e-15
            by[f][j]=dict(p=exact,mean=float(x[:,j].mean()),sd=float(x[:,j].std()),maximum=float(x[:,j].max()),q99=float(np.quantile(x[:,j],.99)))
        mu=first[:256].mean(axis=0);sd=np.maximum(first[:256].std(axis=0),1e-9)
        def score(x):
            z=np.minimum(100,((x-mu)/sd)**2)
            return np.array([z[...,groups==g].mean(axis=-1) for g in range(12)]).mean(axis=0)
        distance=float(score(eye));scores=score(x)
        fit.append(dict(family=f,distance=distance,fresh_exceedances=int(sum(scores>=distance)),
            fresh_joint_p=float((1+sum(scores>=distance))/(len(x)+1)),
            fresh_mean_distance=float(scores.mean()),fresh_q99_distance=float(np.quantile(scores,.99)),
            caveat='Descriptive reuse of the frozen training metric on independent fresh sets; does not replace original split-conformal calibration.'))
    ps=[Fraction(1)]*m
    for j in candidates:ps[j]=max(by[f][j]['p'] for f in A.FAMILIES)
    order=sorted(range(m),key=lambda j:ps[j]);adjusted=[Fraction(1)]*m
    for k,j in enumerate(order):adjusted[j]=min(Fraction(1),max((m-i)*ps[order[i]] for i in range(k+1)))
    exact=[]
    for j,r in candidates.items():
        assert abs(float(adjusted[j])-r['global_holm'])<1e-15
        closest=min(A.FAMILIES,key=lambda f:abs(eye[j]-by[f][j]['mean']))
        exact.append(dict(name=names[j],global_p_fraction=str(ps[j]),holm_fraction=str(adjusted[j]),
            confirmed=adjusted[j]<=Fraction(1,20),closest_mean_family=closest,
            means={f:by[f][j]['mean'] for f in A.FAMILIES},q99={f:by[f][j]['q99'] for f in A.FAMILIES},
            maxima={f:by[f][j]['maximum'] for f in A.FAMILIES}))
    def csv(name,header,values):
        with (A.OUT/name).open('x',encoding='utf8',newline='\n') as out:
            out.write(','.join(header)+'\n')
            for row in values:out.write(','.join(format(x,'.12g') if isinstance(x,float) else str(x) for x in row)+'\n')
    csv('FRESH_PERCENTILES.csv',['family','statistic','eye','lower_add1','upper_add1','p_two','q01','q99','mean','sd','maximum'],rows)
    csv('FRESH_LANGUAGE_TAILS.csv',['family','language','statistic','lower_add1','upper_add1','p_two'],language_rows)
    d=json.loads((A.ROOT/A.EYE).read_bytes())['messages'];S=[d[n]['values'][1:] for n in A.NAMES];runs=[]
    for i in range(9):
        for j in range(i+1,9):
            cp=A.lcp(S[i],S[j]);bits=[a==b for a,b in zip(S[i],S[j])];k=cp
            while k<len(bits):
                if not bits[k]:k+=1;continue
                end=k+1
                while end<len(bits) and bits[end]:end+=1
                if end-k>=3:runs.append(dict(a=A.NAMES[i],b=A.NAMES[j],start_c1=k,end_c1=end,length=end-k,first_divergence_c1=cp))
                k=end
    A.put('RANK_ARITHMETIC_AND_FRESH_FIT.json',dict(status='PASS',created_utc=A.stamp(),statistics=m,
        exact_fraction_replay=exact,fit=fit,rejoin_events_ge3=runs,
        frozen_files_unchanged=True,full_matrices_checked=14,full_matrix_feature_cells=121856*m,
        languages_balanced=True,universal_claim='Only the seven specified mixtures and source law, not every key, algorithm variant or natural-text genealogy.'))
    summary=dict(status='COMPLETE_NO_PLAINTEXT_OR_UNIVERSAL_FAMILY_EXCLUSION',created_utc=A.stamp(),
        start_utc=A.START,deadline_utc='2026-10-25T17:07:55Z',families=7,discovery_sets=7168,fresh_sets=114688,
        main_nine_message_sets=121856,main_encoded_messages=121856*9,statistics=248,feature_cells=121856*248,
        per_family_sets=17408,per_family_per_language_sets=8704,additional_control_sets=56+128,
        initial_universal_percentile_flags=12,confirmed_statistics=3,linked_effect_groups=2,
        confirmed=[r['name'] for r in confirmation['confirmed']],adjusted_p=confirmation['confirmed'][0]['global_holm'],
        all_confirmed_fresh_upper_exceedances=0,best_overall_family='recency',
        best_interpretation='Closest by frozen clipped standardized joint distance; every family fails its original calibrated joint comparison. This depends strongly on source genealogy and sampled key priors.',
        counter=A.get('COUNTER_RESULT.json')['status'],counter_retired_from_next=True,
        unknown_key_fits=0,original_key_gate_credit_or_change=0,readable_plaintexts=0,
        tier2_promotions=0,next='Compare corpus-pinned minimally edited natural-text templates under fixed shared-class and finite-memory encoders, testing the joint two-triple rejoin curves without fitting Eye keys.')
    A.put('SUMMARY.json',summary)
    print(json.dumps(summary))


def report():
    A.guard('write detailed report from verified receipts')
    s=A.get('SUMMARY.json');d=A.get('DISCOVERY.json');c=A.get('CONFIRMATION.json');r=A.get('RANK_ARITHMETIC_AND_FRESH_FIT.json');counter=A.get('COUNTER_RESULT.json')
    detail={x['name']:x for x in r['exact_fraction_replay']}
    table=[]
    for x in c['details']:
        v=detail[x['name']];mean_range=(min(v['means'].values()),max(v['means'].values()))
        table.append(f"| `{x['name']}` | {x['eye']:.9g} | {mean_range[0]:.6g}–{mean_range[1]:.6g} | {x['global_p']:.7g} | {x['global_holm']:.7g} | {'Confirmed ensemble deviation' if x['confirmed'] else 'Not confirmed'} |")
    fit=[]
    for x in d['fit']:
        f=next(v for v in r['fit'] if v['family']==x['family'])
        fit.append(f"| {x['family']} | {x['distance']:.6f} | {x['joint_p']:.7f} | {f['fresh_joint_p']:.8f} | {x['outside_central98']} | {x['self_test_rejections05']}/512 |")
    groups=Counter(A.get('SCHEMA.json')['groups']);schema=A.get('SCHEMA.json');grouprows='\n'.join(f"| {name} | {groups[i]} |" for i,name in enumerate(schema['group_names']))
    events='\n'.join(f"| {v['a']} / {v['b']} | {v['first_divergence_c1']} | [{v['start_c1']},{v['end_c1']}) | {v['length']} |" for v in r['rejoin_events_ge3'])
    text=f'''# Predictive anomaly scan and suppression-counter closeout — October 25, 2026

**Three of 248 declared statistics remain extreme in all seven supplied-key ensembles after fresh simulation and Holm correction (adjusted p={s['adjusted_p']:.8f}). They describe two linked, already known features: 37/240 post-divergence agreements within the opening triples, and one 13-symbol rejoin, counted both globally and within those triples.** This finds a gap in the specified encoder-plus-source ensembles. It does not establish that no surviving cipher model can explain the Eyes: shared-class updates already permit long rejoining outputs on related plaintexts, and the present source prior samples complete natural corpus windows rather than minimally edited documents. No plaintext, key, new independent structural fact or Tier 2 cipher SIGNAL is claimed.

**Recency is closest overall by the frozen joint distance, but every ensemble fits poorly. The native suppression integer's semantic name and save/reset/New Game+ lifecycle remain UNKNOWN. That recurring NEXT item is now closed as UNKNOWN and retired from recommendations.**

## Authorization, clock and input boundaries

The owner/orchestrator authorized this Tier 1 two-part task, documentation, artifact check, commit and push. Start **13:37:55 UTC**; hard deadline **17:07:55 UTC**, a 3.5-hour wall window. Baseline **{A.get('SCOPE.json')['baseline']}** was clean. One worker used the checkout; no subagents or delegated implementation. [Scope and preservation baseline](../results/anomaly_scan_20261025/SCOPE.json), [clock samples](../results/anomaly_scan_20261025/CLOCK.jsonl), [pre-target protocol](../results/anomaly_scan_20261025/PROTOCOL.json), [addendum](../results/anomaly_scan_20261025/PROTOCOL_ADDENDUM.json), [analysis lock](../results/anomaly_scan_20261025/ANALYSIS_LOCK.json).

This is a reused-data predictive check, not a blind or posterior-key fit. All nine Eyes and their lengths, opening trie, no-doubles, approximate flatness, isomorphs and mod-101 observations were already exposed. An initial orientation excerpt was also read before the new battery declaration; no blindness is claimed. Only **data/derived/messages.json**, SHA-256 **{A.EYE_SHA}**, supplies actual cipher values. No reserved raw input, private Finnish fixture, historical answer, saves or game process is accessed. The original exact-key recovery gate is unchanged and earns zero credit.

The previous [41-feature/four-encoder source comparison](PROSE_VS_COMMAND_STREAMS_20261024.md), [transition-conditioned lag-four and isomorph audit](LAG4_AND_ISOMORPH_PRECISION_20261024.md), [divergence profiles](DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md), and native placement report are the overlap baseline. This run adds the larger fixed battery, seven explicit key ensembles, natural unedited opening genealogy, broader recency ranks, a fresh all-family rank test and bounded two-build alias audit. It does not relabel the known 13-symbol rejoin or strong isomorphs as new discoveries, rerun a stopped key search or change any historical conclusion.

## Source and framing law

Each synthetic packet has nine c1 streams of lengths **98,102,117,101,136,123,118,119,113** in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. c0 is treated as opaque authored metadata and excluded from state and the primary battery. Thus the exact measured lengths are the nine c1 lengths, not a claim that the unproved role of c0 has been resolved. Common reset precedes c1; every subsequent event, including the conventional header, is ordinary encoder input.

Every plaintext is an **unchanged normalized contiguous corpus window starting at a real word boundary**. English uses the retained public Kalevala translation; Finnish uses the retained Finnish Gutenberg text. NFC uppercase retains A–Z plus SPACE, and adds Å/Ä/Ö for Finnish; other characters become spaces and whitespace collapses. Only the last word may be length-clipped. There are no random header characters, inserted matching ciphertexts, edited words or inserted repeated blocks.

A corpus prefix trie supplies the exact observed 36 pairwise common-prefix lengths. All nine starts share two characters. The early triple shares24; the other branch splits at5, then9, then20. Different next characters at each fork come from actual different source occurrences. Because every sampled encoder has injective next-letter emission, shared plaintext starts produce exactly the corresponding ciphertext opening geometry.

The English source has **142,552** eligible word starts, **78** natural24-character triforks, **179** natural20-character triforks and **17** complete qualifying roots. Finnish has **65,820 /6 /22 /3** respectively. This is a strong conditional and corpus-selection limit, especially in Finnish. Different keys and replacement source-window draws are fresh; the corpus and its small qualifying root pool are reused, not a held-out-document test. [Exact source pins and genealogy](../results/anomaly_scan_20261025/SOURCES.json). The prepared 2,048 source packets per language are a preflight/reproduction asset; main simulations draw directly from the same declared trie, with their own deterministic seeds.

## Seven supplied-key ensembles

All decks use83 labels. No key or parameter is fitted to the Eyes. Complete mathematical family exclusion is not attempted.

| Ensemble | Exact sampled model |
| --- | --- |
| Full XGAK | Independent complete per-letter permutations, conditional on distinct nonzero images at slot0; random initial deck; update then emit top. This is the surviving injective no-hold subensemble, not unconstrained permutations that can collapse opening forks. |
| Shared-class deck | Random balanced three-way letter partition; distinct read slots; random class permutations constrained to forbid every next-letter double; emit before update. |
| In-faro cut conjugate | Odd83 in42 permutation, distinct cut depths0..80 giving distinct read images; random initial deck; update then emit top. The ambiguous81/82 cuts are omitted as in the corrected prior generator. |
| Cuts plus swaps | Distinct cuts1..82 followed by1,2 or3 tail transpositions per letter; random deck. Tail swaps preserve each selected top image, so the read map stays injective and no-hold. |
| Move-to-front / recency | Distinct read ranks1..82 including82, random letter assignment and deck; read then move that card to front. This repairs the previous far-read-only limitation rather than repeating that inapplicable control. |
| Finite memory | Width1,3 or5; random input ranks, weighted preceding input ranks, offset and arbitrary output-label permutation; nonzero gap modulo83. Weights are independently half1/half uniform0..81. |
| Seeded recipes | Nine equally chosen recipes: MSVC15 modulo, scaled Park–Miller or MT19937 modulo, each driving constrained XGAK, shared-class or in-faro key generation with a random32-bit seed. This is a finite prior over recipes, not the earlier exhaustive seed menu or every possible RNG recipe. |

The exact algorithms, seed formula, source pins, dependencies and regeneration commands are preserved in scripts and receipts. Per-message reset, c0 treatment, natural-text genealogy, class partitions, recency ranks and RNG recipe weights remain assumptions. Full-support construction includes rank82 in recency; all legal key read maps are checked for injectivity and the relevant no-double predicate. No accidental no-double rejection sampling or ciphertext matching selection occurs.

## Fixed battery and statistical rule

| Statistic group | Columns |
| --- | ---: |
{grouprows}
| **Total** | **248** |

The [schema](../results/anomaly_scan_20261025/SCHEMA.json) names every column. The battery includes full and index49-onward repeat rates for each lag1–40; nearest-recurrence bins and gap summaries; frequency shape; maximal bijective isomorph strength/counts;40 post-fork agreement offsets; equality-run lengths and returns; position-decile label distributions; late transition-matrix numerical rank, joint/conditional entropy and mutual information; first/last symbols; within-message drift; cross-message alignment offsets−10..10; parity and residues modulo2,3,5,7. Numeric residue expectations account for the unequal residue-class sizes among83 labels. All248 columns are computed on every main and fresh set.

Initial batches contain **1,024 sets per family**, evenly English/Finnish. Each statistic's inclusive add-one lower and upper tail ranks are computed against each family mixture; the doubled smaller tail is its two-sided p. A statistic is flagged for confirmation only if it is beyond the empirical1st/99th percentile in **every** family. Twelve qualify.

The fresh batch contains **16,384 sets per family**, evenly English/Finnish, with fresh keys and source draws. All248 columns are remeasured; confirmatory inference is restricted to the initial12 flags. For each column, the global p is the **maximum** of its seven family two-sided p values: an intersection-union test of incompatibility with every specified mixture law. Holm correction includes **all248 original columns**, with unselected columns assigned p=1. This avoids claiming seven separate discoveries or treating dependent columns as independent. Family-specific discovery tables additionally use Holm over7×248 tests. [Initial percentiles](../results/anomaly_scan_20261025/PERCENTILES.csv), [all fresh percentiles](../results/anomaly_scan_20261025/FRESH_PERCENTILES.csv), [language-specific fresh tails](../results/anomaly_scan_20261025/FRESH_LANGUAGE_TAILS.csv).

These are conditional ensemble predictive ranks, not posterior probabilities of cipher families, probabilities of deliberate author intent, universal bounds over keys, or a correction for all historical community exploration. The known-feature selection is explicit. Values at the Monte Carlo resolution floor are not estimates of zero probability.

## Fresh confirmation: every initial all-family flag

| Statistic | Eyes | Fresh family-mean range | Global two-sided p | Holm248 p | Disposition |
| --- | ---: | ---: | ---: | ---: | --- |
{chr(10).join(table)}

Each of the three confirmed columns has **zero upper-tail exceedances in every fresh16,384-set family batch**. The add-one two-sided p is **2/16,385**; Holm's exact maximum factor yields **496/16,385 = {s['adjusted_p']:.8f}**. Independent rational arithmetic reproduces the correction exactly. The isomorph counts, isolated agreement spikes, number of short/long returns and zero-offset alignment fail the correction and remain unconfirmed. No numeric residue, transition rank, endpoint, drift or lag column becomes an all-family confirmed anomaly.

The three corrected columns are not three independent physical effects. The two maxima select the same13-symbol run. The triple agreement statistic is **37 matches /240 opportunities =15.4167%**, pooling six within-triple pairs at offsets1..40 after the first mismatch. This is much larger than the roughly1–3% family means, but its source prior lacks deliberately edited versions of one underlying document.

The complete exposed target equality runs of length≥3 after first divergence are:

| Pair | First mismatch, c1 index | Rejoined c1 interval | Length |
| --- | ---: | --- | ---: |
{events}

These coordinates are zero-based within c1; add1 to recover the original array index including c0. They are observations, not plaintext equality or a new decoding result.

## Interpretation and one concrete change per confirmed column

| Confirmed column | Mechanism detail suggested | Closest ensemble and concrete proposed change |
| --- | --- | --- |
| High post-divergence agreement inside both opening triples | The two groups may contain related versions of shared text; a model with unrelated continuations underpredicts their repeated alignment. Alternatively, letter changes may affect only part of the state or be compensated. | Recency has the nearest fresh mean, but still never reaches the target. Change the **source genealogy** to corpus-pinned minimal-pair templates within each opening triple, retaining ordinary random keys and never forcing output matches. |
| Global maximum rejoin13 | A discrepancy can cease affecting the observed readout for a long continuation. Same-class edits can preserve the whole subsequent deck state; short memory can eventually forget input differences; sparse state differences can also miss the read sites. | Recency is nearest in mean run length; shared-class and finite-memory mechanisms provide concrete alternatives already in the surviving model set. Change the **full-XGAK update law** to shared class updates while keeping distinct letter reads, then test natural minimal pairs without choosing edits from an Eye mask. This is a representative mechanism change, not a newly proposed family. |
| Within-triple maximum rejoin13 | The global return is localized within an opening-related group; this is the same event, not independent evidence for another mechanism. | Recency is nearest in mean here too. Change the **group assignment of the text prior** so related continuations are sampled within the two known opening triples, with independent solo messages, rather than treating all later source windows as unrelated. Do not count this as a second empirical event. |

These changes are proposals, not a new key search or a claimed solution. The earlier shared-class controls already prove that different letters can share an update and yield an identical later suffix. Therefore the corrected mismatch does **not** demonstrate that every current model is unable to explain the Eyes. It principally identifies source genealogy and localized edit propagation as the place where the present predictive ensembles are weakest. A new task should compare those alternatives jointly, rather than seek more arbitrary literal keys.

## Which family fits best overall?

The metric was declared before target measurement: use128 English and128 Finnish training sets per family; standardize each column with its training SD (floor1e−9); cap each squared z at100; average within12 statistic groups and then across groups. The next256 sets calibrate a joint upper-tail rank;512 further sets audit self-coverage. No target-selected weights are used.

| Family | Frozen joint distance, lower better | Initial joint p | Descriptive fresh joint p | Initial columns outside98% | Own held-out rejections at.05 |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(fit)}

**Recency is closest by the declared distance (5.9295 versus9.8633 for the next family), but every family is beyond every original calibration set**, so the original joint p is1/257 for each. The fresh comparison uses the same frozen training metric; it is a descriptive replication, not a refitted classifier. This ranking is conditional on the sampled source/key laws and the capped standardized metric. It cannot establish that recency is the intended encoder or contradict earlier shared-class compatibility under deliberately edited/repeated source regimes. No posterior family probabilities are reported.

## Public controls and independent verification

Before new target statistics, **56** bilingual supplied-key packets pass **504** full message round trips, all36 plaintext and ciphertext opening comparisons per packet, and **11,403** exhaustive two-letter round trips/no-double checks. The isomorph detector finds the planted strength7 relation and assigns strength0 to distinct-only strings; numerical rank controls give83 for identity and1 for an all-one matrix.

A separate Python physical-card encoder and independent NumPy/counter/run implementation reproduce **all248 columns** on those56 control packets,56 selected initial sets,56 selected fresh sets and the target. NumPy SVD independently checks the JS elimination rank; the previously source-validated Python isomorph scanner checks the JS detector. Across these **41,912 feature cells**, the largest absolute numerical discrepancy is below **7.4×10⁻¹⁴**. [Initial controls](../results/anomaly_scan_20261025/PYTHON_CONTROLS.json), [initial simulation audit](../results/anomaly_scan_20261025/SIMULATION_VERIFICATION.json), [fresh audit](../results/anomaly_scan_20261025/FRESH_VERIFICATION.json), [exact rank arithmetic](../results/anomaly_scan_20261025/RANK_ARITHMETIC_AND_FRESH_FIT.json).

A simple structure-matched random-message null supplies **128** no-hold trie packets with the exact opening geometry. Another128 common-label permutations leave every declared label-invariant feature unchanged to numerical tolerance; numeric coordinate/residue features are correctly exempt. [Null/relabel controls](../results/anomaly_scan_20261025/NULL_CONTROLS.json). These are implementation and model-context checks, not original-key gate passes or an additional Eye anomaly search.

## Part2: native suppression integer — UNKNOWN, retired from NEXT

The bounded static subtask took **{counter['elapsed_seconds']:.1f} seconds**, below its separate30-minute cap. It reads the two previously pinned retail PE files without executing or loading them as code. A new branch-following abstract-alias audit includes EBP locals and approximate pushed-argument propagation, extending the older linear heuristic. It visits **547,111** tracked states:238,138 distinct instruction starts in October and264,890 in the current build. These are bounded candidate visits, not complete def-use coverage.

| Binding | October retail | Pinned current retail |
| --- | --- | --- |
| Game singleton pointer global |0xe5371c |0x122374c |
| Getter / constructor |0x4371e0 /0x5bc6d0 |0x439bb0 /0x635c20 |
| Suppression integer |Game+0xb8 |Game+0xc0 |
| Constructor zero store |0x5bc846 |0x635da6 |
| Eye signed>0 gate |0x5a8dc0 |0x61ff00 |
| Additional tracked read |None resolved in this bounded pass |0x634382 inside0x6342e0, another unnamed selector |

Aligned entry-to-instruction windows and PE bytes confirm the constructor zeros and signed gate. The extra current read reuses the gate; its selector is not identified as a cipher operation. No semantic field name, named serializer, complete non-constructor writer or save-restore dependency is bound. Generic copies/restores, indirect calls, unsupported arithmetic, unknown returned aliases and depth-pruned paths remain unresolved. A drained heuristic frontier supplies **no whole-program absence claim**.

Pinned Lua `data/scripts/newgame_plus.lua` increments the separate named session number `NEW_GAME_PLUS_COUNT` and calls `BiomeMapLoad_KeepPlayer`. The old native session global0xe41138 is distinct from the Game object field; this does not exclude an unresolved dependency. Constructor initialization is known; save/load, reset dispatch and New Game+ lifecycle of the suppression integer remain **UNKNOWN**. [Scope](../results/anomaly_scan_20261025/COUNTER_SCOPE.json), [two-build candidate receipts](../results/anomaly_scan_20261025/COUNTER_CFG_current.json), [final disposition and Lua pins](../results/anomaly_scan_20261025/COUNTER_RESULT.json).

**Disposition: close the recurring counter task as UNKNOWN and stop recommending it as NEXT.** Historical notes/receipts, including their then-current recommendations, remain preserved; this result supersedes the current recommendation only.

## Artifacts, safety and reproduction

Main coverage is **121,856 nine-message sets /1,096,704 encoded messages /30,220,288 feature cells**, with60,928 sets per language. Each family has17,408 sets,8,704 per language. The56 initial control sets and128 matched-null sets are separate; selected verification replays earn no new simulation coverage. All bulk corpora, source packets, keys, ciphertext checks, feature matrices, packages and disassembly remain ignored under this task's `generated/`, with SHA-256/size manifests. Compact percentile tables, protocols, source code and receipts are committed. The original protocol's selected-column fresh-batch efficiency plan was amended **before target measurement** to compute all248 columns on every fresh set. Independent Python controls were added before the final analysis lock; no battery or key prior changed after target access.

NumPy2.3.4 was downloaded anonymously from public PyPI and installed only into `results/anomaly_scan_20261025/generated/python`; no global software installation. Existing repository-local Capstone and installed LLVM are read-only tools. Every research command uses Python−B and process-local TEMP/TMP/pip-cache roots under the task's ignored generated area. No private fixture, historical answer, saves, game process, Steam login, account-dependent download, contact, external post, unrelated-process intervention, power/event-log access, or persistent tool/system/power change occurs. No file outside the authorized roots is created, changed, moved or deleted. Git push is the requested repository closeout, not an external research post.

Reproduce only under fresh owner authorization and a new explicit UTC window/output root: set TEMP/TMP/PIP_CACHE_DIR to ignored repository paths; install the pinned local dependency; run `python -B scripts/anomaly_scan_20261025.py scope` and `prepare`; run Node stages `declare`, `controls`, `nullControls`; Python `controls`; write the recorded addendum/analysis lock before `target`; run `measure FAMILY discovery` for all seven families; Python `analysis` and `verify_simulations`; run `measure FAMILY fresh` for all seven if flagged; Python `fresh_analysis`; independently verify the selected fresh checks; run this closeout script's `summarize` and `report`. The committed absolute time guards deliberately refuse a future unapproved rerun. Exact seeds and combination formula are in the addendum. Native audit commands are the `cfg` and aligned `disasm` calls recorded in the counter receipts; do not continue that retired task automatically.

Required syntax, preservation, map, artifact-budget and Git closeout receipts accompany this report. The puzzle remains unsolved.

**NEXT:** Compare corpus-pinned minimally edited natural-text templates under fixed shared-class and finite-memory encoders, testing the joint two-triple rejoin curves without fitting Eye keys. This is a single proposed agent-only task requiring new owner/orchestrator direction, not started here.
'''
    p=A.ROOT/'notes/ANOMALY_SCAN_20261025.md';assert not p.exists();p.write_text(text,encoding='utf8',newline='\n')


def manifest():
    A.guard('generated artifact manifest and historical preservation verification')
    files=[]
    for p in sorted(A.GEN.rglob('*')):
        if p.is_file():files.append(dict(path=p.relative_to(A.ROOT).as_posix(),bytes=p.stat().st_size,sha256=A.sha(p.read_bytes())))
    index=A.GEN/'GENERATED_MANIFEST.json'
    with index.open('x',encoding='utf8') as f:json.dump(files,f,separators=(',',':'));f.write('\n')
    groups={}
    for r in files:
        part=Path(r['path']).relative_to(A.GEN.relative_to(A.ROOT)).parts[0];g=groups.setdefault(part,dict(files=0,bytes=0));g['files']+=1;g['bytes']+=r['bytes']
    code=['scripts/anomaly_scan_20261025.py','scripts/anomaly_scan_20261025.cjs','scripts/anomaly_counter_20261025.py','scripts/anomaly_scan_closeout_20261025.py']
    mutable={'AGENTS.md','README.md','notes/IDEAS.md'};preserved={}
    for p,pin in A.get('SCOPE.json')['preservation'].items():
        if p in mutable:continue
        b=(A.ROOT/p).read_bytes();assert A.sha(b)==pin['sha256'],p;preserved[p]=pin['sha256']
    A.put('MANIFEST.json',dict(status='PASS',generated_manifest=dict(path=index.relative_to(A.ROOT).as_posix(),bytes=index.stat().st_size,sha256=A.sha(index.read_bytes())),
        generated_files=len(files),generated_bytes=sum(r['bytes'] for r in files),groups=groups,
        source_pins={p:A.sha((A.ROOT/p).read_bytes()) for p in code},historical_allowlisted_files_unchanged=preserved,
        dependencies=dict(python=platform.python_version(),numpy=np.__version__,capstone='existing task-local5.0.7 API',node=subprocess.check_output(['node','--version'],text=True).strip()),
        commands='notes/ANOMALY_SCAN_20261025.md; PROTOCOL_ADDENDUM.json contains the exact random seed formula; CLOCK.jsonl records stages.',
        privacy='Only this task-owned generated tree is recursively inventoried. No private fixture, historical answer or other research bulk is hashed.'))
    print(json.dumps(dict(files=len(files),bytes=sum(r['bytes'] for r in files),preserved=len(preserved))))


def ledger():
    A.guard('update Tier1 ledger, five-line English summary and current brief')
    daily='''On October 25, 2026, we compared seven stateful encoders using 121,856 simulated sets of nine messages and 248 measurements.
Three corrected measurements remain unusual, describing heavy agreement after the openings split and one thirteen-symbol return counted in two ways.
These are known similarities that the chosen source texts underpredict; no cipher family is excluded and no message is decoded.
Recency is closest in this comparison but still fits poorly; the native suppression counter remains unknown and its recurring task is now closed.
The next proposed task compares minimally edited natural texts under shared-class and finite-memory encoders without fitting Eye keys.
'''
    rows=[]
    for v in A.get('DISCOVERY.json')['fit']:
        rows.append(f"| {v['family']}: a supplied-key stateful encoder with natural text predicts the exposed structure. | Exact lengths/opening trie; 17,408 bilingual sets; fixed 248-column battery and held-out joint calibration. | **UNCLEAR as a cipher claim:** joint distance {v['distance']:.4f}, initial joint p=1/257; {v['outside_central98']} initial columns beyond central98%. Finite prior only. |")
    entry=f'''## Predictive anomaly scan and counter closeout — October 25

Owner/orchestrator-authorized Tier 1; start **13:37:55 UTC**, hard deadline **17:07:55 UTC**. [Full report](ANOMALY_SCAN_20261025.md), [declared protocol](../results/anomaly_scan_20261025/PROTOCOL.json), [schema](../results/anomaly_scan_20261025/SCHEMA.json), [summary](../results/anomaly_scan_20261025/SUMMARY.json), [fresh confirmation](../results/anomaly_scan_20261025/CONFIRMATION.json), [counter disposition](../results/anomaly_scan_20261025/COUNTER_RESULT.json). One worker, no subagents; all nine messages already exposed. No key fitting, original-key gate credit/change or Tier 2 promotion.

| Tier 1 hypothesis | Expected observation / bounded test | Verdict and numerical line |
| --- | --- | --- |
{chr(10).join(rows)}
| At least one declared measurement is extreme under every sampled encoder-plus-source law. | Initial1st/99th-percentile screen, independent fresh16,384 sets per family, max-family two-sided rank followed by Holm over all248 columns. | **Confirmed ensemble discrepancy; UNCLEAR as a new cipher lead:** 12 flags,3 corrected columns, adjusted p=496/16,385=.03027159. They are two linked known features, not independent discoveries. |
| The three corrected columns identify a missing mechanism. | Read the actual equality events and compare closest means; retain the text-source prior as an assumption. | **UNCLEAR:** triple agreement37/240=15.4167%; maximum rejoin13, globally and within opening triples, selects the same E1/W1 event. Related source templates and class-preserving or synchronizing updates can explain the type of effect; none is fitted or identified. |
| Strong isomorph counts, individual agreement spikes or zero-offset alignment supply additional universal anomalies. | Fresh recheck with the complete248-column penalty. | **NOTHING after correction:** remaining9 all-family percentile flags do not survive; no confirmed all-family lag, residue, rank, endpoint or drift anomaly. |
| The simulator, detector and statistic computations are faithful. | Physical Python encoder; independent NumPy/counter/run battery; planted rank/isomorphs; exact opening geometry; simple no-hold null and common-label controls. | **PASS for implementation only:** 11,403 two-letter round trips; 504 initial full-message round trips;41,912 independent feature cells agree within7.4e-14;128 matched nulls and128 relabelings. |
| The native suppression integer and complete lifecycle can be named within30 minutes. | Two pinned binaries; CFG/stack aliases and aligned constructor/gate windows; exact cached New Game+ Lua. | **UNKNOWN, recurring task closed:**547,111 tracked states; constructor zero and signed>0 gates rebound in both builds; semantic name, complete writers, save/reset/New Game+ lifecycle remain unresolved. Bounded phase513.5 seconds; no absence claim. |

Numerical line: **7 families /121,856 main nine-message sets /1,096,704 encoded messages /248 statistics /30,220,288 feature cells;12 initial universal percentile flags /3 corrected columns /2 linked known-feature groups /0 readable plaintexts or family exclusions.** Each family has8,704 English and8,704 Finnish sets. Recency is closest by the declared joint distance,5.9295 versus9.8633 for the next family; all seven fit poorly. The exact-natural-opening source law has17 English qualifying roots and only3 Finnish roots, and excludes deliberately edited-document genealogies. This is a predictive ensemble limitation, not a posterior probability or evidence that every surviving key/model fails. Bulk remains ignored with hashes; historical sources and receipts are preserved.

The counter is **retired from NEXT as UNKNOWN**; historical recommendations below are superseded, not rewritten. Temporary/package writes stayed repository-local; NumPy was installed only in the ignored task directory. No private fixture, historical answer, saves, game process, login, contact, external research post, unrelated-process intervention, power/event-log access or persistent setting change occurred. The requested Git push is closeout.

Single proposed next agent-only task: **compare corpus-pinned minimally edited natural-text templates under fixed shared-class and finite-memory encoders, testing the joint two-triple rejoin curves without fitting Eye keys**. Requires new owner/orchestrator direction; no further research starts here.

## Previous daily summary: second persona-driven marathon

'''
    p=A.ROOT/'notes/IDEAS.md';old=p.read_text(encoding='utf8');assert '## Predictive anomaly scan and counter closeout' not in old
    p.write_text(daily+'\n'+entry+old,encoding='utf8',newline='\n')
    header='''# Completed: predictive anomaly scan and counter closeout, October 25, 2026.

Owner/orchestrator-authorized Tier 1; start13:37:55 UTC, hard deadline17:07:55 UTC.
Seven supplied-key stateful ensembles produce121,856 nine-message sets,
balanced English/Finnish, with248 predeclared statistics on every set.
Twelve all-family percentile flags are rechecked with114,688 fresh sets;
three columns survive Holm248 at496/16,385=.03027159. They describe
37/240 post-divergence triple agreements and the same13-symbol rejoin
counted globally/within triples: two linked known features, not new independent
structure or a universal family exclusion. Exact natural corpus windows supply
all36 opening relationships;17 English/3 Finnish qualifying roots limit the prior.
Recency is closest by frozen joint distance5.9295, but every ensemble fits poorly.
41,912 independent feature cells agree within7.4e-14;11,403 pair controls pass.
The bounded native phase takes513.5 seconds/547,111 tracked states: both
constructor zeros and signed suppression gates pass; field name and complete
save/reset/New Game+ lifecycle remain UNKNOWN. CLOSE this recurring NEXT item
as UNKNOWN; do not recommend it again. Historical recommendations stay preserved.
No unknown-key fit, original-key gate credit/change, private fixture, historical
answer, saves, game, login, contact, external post, unrelated-process intervention,
power/event-log access or persistent settings change occurred. NumPy is installed
only under ignored repository generated storage; TEMP/TMP/cache stay local.
Exact scope, priors, finite limits and receipts: notes/ANOMALY_SCAN_20261025.md
and results/anomaly_scan_20261025/. Three corrected ensemble deviations supply
no new cipher SIGNAL or Tier2 promotion. Finish checks, artifact budget, commit/push.
Single proposed next agent-only task: compare corpus-pinned minimally edited
natural-text templates under fixed shared-class/finite-memory encoders against
the joint two-triple rejoin curves, without Eye key fitting. Requires new direction;
do not start it here. The suppression-counter task is retired, not NEXT.

'''
    p=A.ROOT/'AGENTS.md';old=p.read_text(encoding='utf8');p.write_text(header+old,encoding='utf8',newline='\n')
    p=A.ROOT/'README.md';old=p.read_text(encoding='utf8');heading='# Noita Eye Messages\n\n';assert old.startswith(heading)
    brief='''**Unsolved; the October 25 predictive anomaly scan is complete.** The [report](notes/ANOMALY_SCAN_20261025.md) compares seven stateful ensembles across 121,856 bilingual nine-message simulations and 248 declared statistics. Three corrected columns describe known post-divergence agreement and the same thirteen-symbol rejoin counted twice. They expose a gap in the sampled source/key laws, without excluding a cipher family. Recency is closest under this comparison, but every ensemble fits poorly. The bounded native suppression-counter audit closes as **UNKNOWN** and is retired from NEXT. The proposed next task compares minimally edited natural texts under shared-class and finite-memory encoders, after new direction. Historical receipts and the original-key gate are unchanged.

## Earlier October 25 second idea marathon

'''
    p.write_text(heading+brief+old[len(heading):],encoding='utf8',newline='\n')
    report=A.ROOT/'notes/ANOMALY_SCAN_20261025.md';text=report.read_text(encoding='utf8')
    replacements={'all248':'all 248','all36':'all 36','all83':'all 83','the56':'the 56','the128':'the 128','the13':'the 13','with60,928':'with 60,928','has17,408':'has 17,408','sets,8,704':'sets, 8,704','width1,3':'width 1,3','modulo2,3':'modulo 2,3','offsets1..40':'offsets 1..40','per family;512':'per family; 512','within12':'within 12','mean here too':'mean here too','first mismatch':'first mismatch','random32-bit':'random 32-bit','depths0..80':'depths 0..80','ambiguous81/82':'ambiguous 81/82','cuts1..82':'cuts 1..82','by1,2':'by 1,2','ranks1..82':'ranks 1..82','including82':'including 82','input ranks1':'input ranks 1','half1/half':'half 1/half','uniform0..81':'uniform 0..81','first2':'first 2','contains83':'contains 83','use83':'use 83','uses83':'uses 83','have17':'have 17','has17':'has 17','has3':'has 3','shares24':'shares 24','at5, then9, then20':'at 5, then 9, then 20','share24':'share 24','natural24':'natural 24','natural20':'natural 20','among83':'among 83','each lag1':'each lag 1','all12':'all 12','initial12':'initial 12','seven family two-sided':'seven family two-sided','over7×248':'over 7×248','factor yields':'factor yields','family batch':'family batch','run13':'run 13','triple agreement37':'triple agreement 37','within30':'within 30','at.05':'at .05','at100':'at 100','next256':'next 256','comparison,5':'comparison, 5','by the roughly1':'by the roughly 1','roughly1–3%':'roughly 1–3%','family means':'family means','short memory can eventually forget input differences':'a synchronizing finite-memory rule can eventually forget input differences (the sampled cumulative-gap rule need not)','**13-symbol':'**13-symbol','common-prefix lengths':'common-prefix lengths','read ranks':'read ranks','offsets−10':'offsets −10','in every fresh16,384':'in every fresh 16,384','the same13':'the same 13','run is1/257':'run is 1/257','p is1/257':'p is 1/257','from9.8633':'from 9.8633','with its training SD':'with its training SD','use128':'use 128','and128':'and 128','Both13':'Both 13','every original calibration':'every original calibration','NumPy2.3.4':'NumPy 2.3.4','Python−B':'Python -B','separate30-minute':'separate 30-minute','visits **547,111**':'visits **547,111**','counter task':'counter task'}
    for x,y in replacements.items():text=text.replace(x,y)
    report.write_text(text,encoding='utf8',newline='\n')
    # Correct one summary field label; no new numerical inference or independence claim.
    p=A.OUT/'SUMMARY.json';summary=json.loads(p.read_bytes())
    if 'independent_effect_groups' in summary:
        before=A.sha(p.read_bytes());summary['linked_effect_groups']=summary.pop('independent_effect_groups')
        p.write_text(json.dumps(summary,separators=(',',':'))+'\n',encoding='utf8')
        A.put('DOCUMENTATION_CORRECTIONS.json',dict(created_utc=A.stamp(),prior_summary_sha256=before,
            correction='Renamed independent_effect_groups to linked_effect_groups. The two maxima are the same event; no stochastic independence is asserted. Numerical results unchanged.',
            additional_owned_script='scripts/anomaly_scan_closeout_20261025.py',
            prose='Spacing and finite-memory interpretation clarified after report generation; frozen scientific code and matrices unchanged.'))
    print('Updated IDEAS daily summary/Tier1 rows, AGENTS and README current brief; report prose clarified.')


def inference_audit():
    A.guard('independent seeded-RNG vectors and stratified zero-exceedance bound')
    seeds=[0,1,5489,0xffffffff];bounds=[4294967296,83,2,3,82,4294967296,41,27,30,83,4294967296]
    program="const a=require('./scripts/anomaly_scan_20261025.cjs');const seeds="+json.dumps(seeds)+",bounds="+json.dumps(bounds)+";let out=[];for(let kind of ['msvc','park_miller','mt19937'])for(let seed of seeds){let r=a.legacyRng(kind,seed);out.push({kind,seed,values:bounds.map(n=>r.below(n))});}process.stdout.write(JSON.stringify(out));"
    rows=json.loads(subprocess.check_output(['node','-e',program],cwd=A.ROOT,text=True));checked=0
    for row in rows:
        state=row['seed'];values=[]
        if row['kind']=='park_miller':state=state%2147483646+1
        if row['kind']=='mt19937':mt=np.random.RandomState(state)
        for bound in bounds:
            if row['kind']=='msvc':state=(214013*state+2531011)&0xffffffff;v=((state>>16)&32767)%bound
            elif row['kind']=='park_miller':state=state*16807%2147483647;v=int(state/2147483647*bound)
            else:v=int(mt.randint(0,4294967296,dtype=np.uint32))%bound
            values.append(v)
        assert values==row['values'],row;checked+=len(values)
    A.put('SEEDED_RNG_VECTOR_CHECK.json',dict(status='PASS',created_utc=A.stamp(),independent_draws=checked,
        seeds=seeds,bounds=bounds,rows=rows,oracle='MSVC/Park-Miller independent integer arithmetic; MT NumPy RandomState standard19937 single-u32 draws, followed by exact modulo. Post-target implementation audit; no change to scientific settings.'))
    n=16384;m=248
    A.put('INFERENCE_LIMITS.json',dict(status='CONFIRMED_ZERO_EXCEEDANCE_BOUND_VALID_FOR_BALANCED_MIXTURE',created_utc=A.stamp(),
        balanced_design='Fresh sets alternate English/Finnish: independent samples with n/2 from each law, not iid language coins.',
        zero_tail_proof='For one family let F,G be EN/FI CDFs, H=(F+G)/2 and n=2k. Strict upper-zero event probability is integral F(t-)^k G(t-)^k dH(t) <= integral H(t-)^(2k) dH(t) <=1/(n+1), by FG<=H^2 and the left Riemann bound. The lower-zero event is symmetric. Union both tails and248 columns <=496/(n+1). Requiring the event in all families is an intersection-union test: any true specified family bounds it. Independent discovery selection can only remove events.',
        exact_confirmed_bound=str(Fraction(2*m,n+1)),confirmed_bound=float(Fraction(2*m,n+1)),
        holm='The three primary confirmations all have the same zero-count minimum rank, so Holm equals this conservative Bonferroni bound. No nonzero-count flag passes the declared threshold.',
        other_rank_tables='Nonzero-tail ranks and balanced-language joint calibration are descriptive Monte Carlo ranks; a general distribution-free split-conformal guarantee is not established for the stratified design. Original protocol terminology is qualified here, without changing its metric or decisions.',
        language_nuisance_sensitivity='If English/Finnish are separate nuisance laws and the maximum14-cell tail is used instead of the declared equal mixture, the zero-count correction floor is496/8193 >.05. The current sample resolution cannot confirm a language-uniform nuisance claim.',
        nuisance_floor=str(Fraction(496,8193)),historical_selection='Within-battery control only; the known similarities were selected in earlier research. No new independent structural discovery or Tier2 cipher SIGNAL.'))
    p=A.ROOT/'notes/ANOMALY_SCAN_20261025.md';text=p.read_text(encoding='utf8')
    marker='## Part2: native suppression integer — UNKNOWN, retired from NEXT'
    addition='''## Stratification, inference limit and RNG-port audit

The fresh design has exactly half English and half Finnish samples, rather than independent language coins. For the **confirmed zero-exceedance events**, a conservative bound still follows directly. Let F and G be the two source-law CDFs, H=(F+G)/2, and n=2k. A target drawn from the declared equal mixture exceeds all n simulated values with probability

`integral F(t-)^k G(t-)^k dH(t) <= integral H(t-)^(2k) dH(t) <= 1/(n+1)`.

The first inequality uses FG<=H²; the second is the left Riemann bound and remains conservative with ties. The lower-zero event is symmetric. Union over both tails and all248 columns gives **496/16,385**, exactly the reported corrected bound. Requiring the anomaly in all seven families remains conservative under any one true specified family law; the independent initial screen can only discard events. All three primary confirmations are zero-count events, and Holm coincides with this Bonferroni bound. The other nonzero-tail ranks remain descriptive.

The protocol's term “split-conformal” should therefore be read as a **calibrated predictive rank**, without a general distribution-free guarantee for the deliberately stratified language design. The held-out self-checks describe empirical calibration. If language were instead an unknown nuisance and English/Finnish were tested as14 separate family/language laws, the zero-count correction floor would be **496/8,193=.06053948**: no language-uniform nuisance claim can be confirmed at this resolution. The primary conclusions are explicitly conditional on the declared equal language mixture. [Inference audit](../results/anomaly_scan_20261025/INFERENCE_LIMITS.json).

After target measurement, an additional implementation-only check compares **132 seeded-RNG draws**, across four seeds including0 and2³²−1, with independent integer arithmetic and NumPy's standard MT19937 draws. All match. This verifies the named MSVC15/Park–Miller/MT ports; it changes no key prior, source law, statistic or result. [Vector receipt](../results/anomaly_scan_20261025/SEEDED_RNG_VECTOR_CHECK.json).

'''
    assert addition not in text and marker in text;text=text.replace(marker,addition+marker)
    text=text.replace("run this closeout script's `summarize` and `report`", "run this closeout script's `summarize`, `report`, `ledger`, `inference_audit` and `manifest` stages")
    p.write_text(text,encoding='utf8',newline='\n')
    print(json.dumps(dict(rng_draws=checked,zero_tail_bound=str(Fraction(496,16385)),nuisance_floor=str(Fraction(496,8193)))))


if __name__=='__main__':
    {'summarize':summarize,'report':report,'manifest':manifest,'ledger':ledger,'inference_audit':inference_audit}[sys.argv[1]]()
