"""Render descriptive delivery artifacts exclusively from the sealed study."""
from common_253 import *
import csv, shutil, sys
import scipy

def publish():
    checkpoint('publication_before')
    for x in read(OUT/'OUTPUT_SEAL.json')['files']:check_pin(x)
    assert read(OUT/'VALIDATION.json')['status']=='PASS' and read(OUT/'CLEAN_REGENERATION.json')['status']=='PASS'
    replay=[]
    if (GEN/'replay_full/generated/main').exists():
        for n in ['rows.jsonl','tests.json','BOOK_TABLE.json','COHORT_TABLE.json']:
            x=digest(GEN/'replay_full/generated/main'/n);assert x['sha256']==digest(GEN/'main'/n)['sha256'];replay.append(x)
        dump(OUT/'FULL_NUMERICAL_REPLAY.json',dict(status='PASS',worker_exit=0,files=replay,log=digest(GEN/'full_replay.log'),same_saved_study=True,new_draws=0,change='fresh replay clock and output paths only'))
    for n in ['BOOK_TABLE.json','COHORT_TABLE.json','tests.json']:shutil.copyfile(GEN/'main'/n,OUT/('ALL_TESTS.json' if n=='tests.json' else n))
    book=read(OUT/'BOOK_TABLE.json');cohort=read(OUT/'COHORT_TABLE.json');pilot=read(OUT/'PILOT.json');inventory=read(OUT/'DESIGN_INVENTORY.json');units=read(OUT/'UNIT_RECEIPT.json');validation=read(OUT/'VALIDATION.json')
    with (OUT/'BOOK_RATES.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(book[0]),lineterminator='\n');w.writeheader();w.writerows(book)
    # Explicit language totals, separately from the complete book and cohort tables.
    language=[]
    for t in cohort:
        for e in t['language_effects']:language.append(dict(cohort=t['cohort'],response=t['response'],**e,p=t['p'],holm_p=t['holm_p']))
    dump(OUT/'LANGUAGE_RATES.json',language)
    fmt=lambda x:f'{x:.7g}'
    def label(c):
        s=c.split('|')
        if s[0]=='tc_late_onset':return '121 '+s[2]
        if s[0]=='tc_be3_redteam':return '141 TB3'
        if s[0]=='tc_leak_m_screen':return '134 '+s[2]
        if s[0]=='tb3_fresh_shape_marginals':return '166 TB3'
        if s[0]=='tb3_fresh_onset_baseline':return '234 TB3 V2'
        return '148 '+s[1]+' '+s[2]+' '+s[3]
    pairs={c:{t['response']:t for t in cohort if t['cohort']==c} for c in sorted({t['cohort'] for t in cohort})}
    full=['| Cohort | n | Corner | Raw p (method) | Holm40 p | Onset | Raw p (method) | Holm40 p |','| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for c,v in pairs.items():
        a,b=v['corner'],v['onset'];method=lambda t:'E' if t['method'].startswith('exact') else 'M'
        full.append(f"| {label(c)} | {a['n']} | {a['events']} | {fmt(a['p'])} ({method(a)}) | {fmt(a['holm_p'])} | {b['events']} | {fmt(b['p'])} ({method(b)}) | {fmt(b['holm_p'])} |")
    lead=['| Predeclared TC cohort | Corner / n | Corner raw p / Holm p | Onset / n | Onset raw p / Holm p |','| --- | ---: | ---: | ---: | ---: |']
    for c in read(OUT/'PROTOCOL.json')['leading_TC_subset']:
        a,b=pairs[c]['corner'],pairs[c]['onset'];lead.append(f"| {label(c)} | {a['events']}/{a['n']} | {fmt(a['p'])} / {fmt(a['holm_p'])} | {b['events']}/{b['n']} | {fmt(b['p'])} / {fmt(b['holm_p'])} |")
    power=['| Effect book probability; other books .01 | 121 TB3: rejections/512 (power; one-sided 95% lower) | 234 V2: rejections/512 (power; one-sided 95% lower) | Matched homogeneous controls |','| --- | ---: | ---: | ---: |']
    for effect in [.10,.20,.35,.60]:
        cells=[x for x in pilot['summary'] if x['effect']==effect and not x['control']];controls=[x for x in pilot['summary'] if x['effect']==effect and x['control']]
        power.append('| '+str(effect)+' | '+' | '.join(f"{x['rejections']}/512 ({x['power']:.4f}; {x['one_sided_95_lower']:.4f})" for x in cells)+' | '+', '.join(f"{x['rejections']}/512" for x in controls)+' |')
    tbrows=['| Language | Book | n | Corner | Onset | Onset rate after leaving this book out, within language |','| --- | ---: | ---: | ---: | ---: | ---: |']
    for b in [x for x in book if x['cohort']==TBID and x['response']=='corner']:
        y=next(x for x in book if x['cohort']==TBID and x['response']=='onset' and x['book']==b['book'])
        tbrows.append(f"| {b['language']} | {b['book']} | {b['n']} | {b['events']} | {y['events']} | {y['leave_one_book_out_events']}/{y['leave_one_book_out_n']} = {y['leave_one_book_out_rate']:.4%} |")
    closure=read(OUT/'INPUT_CLOSURE.json');clock=list(lines(OUT/'CLOCK.jsonl'))
    note=f'''# Saved corner and onset rates by source book — step 253

**No book-associated heterogeneity is detected at familywise alpha .01: 0/40 Holm rejections. No readable text appeared or was sought.** This is conditional saved-synthetic inference, not evidence of homogeneous books. The smallest raw p is .0045775354 for the 148 TS4 shuffled screen's onset response; its Holm40 p is **.1831014147**. Every other adjusted p is 1, including all corner tests. No bookwise winner, new mixture, family weight, Eye probability, encoder conclusion or recovery-gate claim is made.

The separate completed **234 V2 TB3** cohort has **194/256 corners and 11/256 onsets**. Corner Pearson T=8.05801, Monte Carlo p=.3323898315; onset T=4.75071, exact conditional p=.7006914838. Both adjusted p-values are 1. The minimum corner raw p across the complete menu is .04262542725 (134 m24-L2), also adjusted to 1. Sparse onset non-rejection is not homogeneity or an equivalence result.

## Authenticated rows, units and reuse

The exact closure contains **{len(closure['files'])} files / {closure['bytes']:,} bytes**, pinned in [INPUT_CLOSURE.json](../results/onset_book_heterogeneity_20261029/INPUT_CLOSURE.json). It includes the task-named 172 inventory/pins/manifest/reuse summary and its three authenticated ignored bulk files, precisely six original packet/score pairs named in 172's pins, and 234's completed V2 jobs/packets/scores with their matching closed-output and generated manifests and frozen protocol. Manifests were parsed as metadata; their other output entries were not opened. No broad results/scratch/raw/truth traversal, forbidden-task output, Eye input or private fixture was used.

There are **3,200 canonical rows: 1,600 EN/1,600 FI, in 19 cohorts**, plus **256 new 234 V2 rows: 128 EN/128 FI**, in a separate twentieth cohort. Thirteen cohorts have n=128 and seven have n=256. Every book is joined from authenticated packet metadata, cross-checked against 172's row/cohort inventories or 234's exact source/key jobs and protocol. No new modulo-based book assignment is inferred. [DESIGN_INVENTORY.json](../results/onset_book_heterogeneity_20261029/DESIGN_INVENTORY.json) gives every cohort/book/language denominator.

Units are connected components under shared semantic key, exact plaintext, baseline source, or available source/key trial identity **within cohort**. All **3,456 units are singleton**; no within-cohort duplicate source/key identity was found. Across cohorts, the preserved 1,024 reuse groups comprise **256 semantic-key groups/512 rows**, **512 exact-plaintext groups/2,176 rows**, and **256 baseline-source groups/512 rows**. All original reuse identities and memberships agree. Across the combined inputs there are 3,200 distinct semantic-key hashes and 1,792 distinct exact-plaintext hashes. 234 contributes no repeated identity under these checks. Hash uniqueness does not prove independent source windows or pseudorandom streams. [UNIT_RECEIPT.json](../results/onset_book_heterogeneity_20261029/UNIT_RECEIPT.json) and ignored identity/unit files retain the joins; cross-cohort arms are never pooled as new independent draws.

The null is **exchangeability of whole paired (corner,onset) outcome vectors across authenticated book slots within each cohort and language, conditional on book margins and event totals**. It is an assumed conditional null, not randomized book assignment. Exact source/key reuse is preserved; Holm40 accommodates cross-cohort dependence without requiring independent tests. Source book is associated with source selection and deterministic streams, so any association would not identify a causal book effect.

## Predicates, preparation and capability

Current corner is `b >= 13863/125 AND S2 <= 66`. Current onset adds `C6 >= 81272831/2500000 AND S2 > 0 AND 1000*early <= 227*S2`. For all rows, b and C6 are reconstructed from integer label histograms after the fixed opening mask, and all 64 lag counts/opportunities are independently reconstructed from ciphertext. The first EN and FI row by fixed identity in every cohort, plus every threshold tie, pass a second direct Fraction/cell/position counter: **61 rows, including all 21 S2=66 ties**; there are no other positive threshold ties. Authenticated non-target structure-hit fields are reused without rerunning the census. [PREDICATE_AUDIT.json](../results/onset_book_heterogeneity_20261029/PREDICATE_AUDIT.json) records selectors and comparisons.

[HISTORICAL_LABELLED_COUNTS.json](../results/onset_book_heterogeneity_20261029/HISTORICAL_LABELLED_COUNTS.json) preserves producer-float counts separately. In particular, 134's historical onset omits C6 and uses 15/66; the current onset uses C6 and 227/1000 throughout. Those old counts are never silently harmonized or used in the study tests.

The full production exporter/finalizer was rehearsed before inference with written PASS, absent-book, duplicate-row, missing-row, corrupt-count, corrupt-hash, injected exit-7 worker, deadline, missing-footer and missing-test fixtures. Rejections produce explicit INCOMPLETE/DISCREPANCY receipts. **79 exhaustive small labelled-row oracle cases**, zero/one/tie/one-book fixtures, language-confounding and duplicated-unit negatives pass; a 65,536-draw joint sampler check matches the enumerated tiny law. Duplicated units are rejected rather than split. [PREPARATION.json](../results/onset_book_heterogeneity_20261029/PREPARATION.json) records every route.

The pre-pilot seal fixes both designs, book selectors, all probabilities, seeds and output routes. There are **512 Bernoulli replicates per design/effect/control cell**, selecting the lowest numeric book ID per language (EN 1342; FI 7000), with .01 elsewhere. Controls are homogeneous within language at the corresponding expected language event rate. These are count-level sensitivity instruments, not physical source simulations. Cutoff is the conservative **.01/40=.00025**. Exact conditional tails are used for <=10,000 count allocations; otherwise each cached conditional table uses **16,383 permutations**, plus-one p and floor **1/16,384=.00006103515625**. Cache reuse is conditional on design and event totals, without selecting study outcomes.

{chr(10).join(power)}

Thus .35 and .60 effects pass the >=.80 lower-bound capability requirement in both designs; .10 and .20 do not. The grid locates a detectable range, not a minimal detectable effect. At .60 the lower bound is **.994166**, and matched controls give **0/4,096** rejections overall; 512 controls per cell cannot establish calibration at .00025. The pilot took **{pilot['elapsed_seconds']:.3f}s**, with 248 exact and 1,357 Monte Carlo conditional-cache calculations. The actual paired 131,071-draw engine benchmark took {pilot['main_engine_131071_seconds']:.3f}s; the conservative main/validation forecast was {pilot['forecast_main_and_validation_seconds']:.1f}s. [PILOT.json](../results/onset_book_heterogeneity_20261029/PILOT.json), [PREPILOT_SEAL.json](../results/onset_book_heterogeneity_20261029/PREPILOT_SEAL.json) and its pin audit retain the complete range and controls.

## Frozen 40-test study

Two omnibus statistics per cohort sum language-stratified book-by-event Pearson contingency contributions. All-zero/all-one and one-book strata contribute zero. Statistic comparisons use a common rational scale and overflow-checked integer arithmetic; ties use `>=`. No bookwise tests or winner selection occur. [PROTOCOL.json](../results/onset_book_heterogeneity_20261029/PROTOCOL.json) and [FROZEN.json](../results/onset_book_heterogeneity_20261029/FROZEN.json) were sealed **before** study p-values, at 18:58:49 UTC; the namespace is 253000000.

Exact weighted allocation enumeration is used where the joint language allocation support is <=250,000 states: **26 tests / 305,174 enumerated allocation states total**, including 14 fully degenerate tests. These are exact conditional probabilities. The remaining **14 tests** use **131,071 uniformly sampled conditional permutations**, with the same whole paired-vector permutations reused for the two responses within a cohort. Twelve cohorts require simulation (1,572,852 paired draws); exact marginal tails remain exact even when their companion response needs simulation. The reported Monte Carlo probability is `(1+exceedances)/131072`, attainable floor **1/131072=.00000762939453125**. Simulated tails are explicitly labelled Monte Carlo, with exceedance counts and 95% Clopper–Pearson intervals on the exceedance probability; they are not exhaustively computed probabilities. Holm uses all 40 tests, including degeneracies, at familywise .01.

The readable **predeclared TC subset** below comes from the same complete menu; it was not chosen by this study's p-values.

{chr(10).join(lead)}

All 20 cohorts follow. **E** means exact weighted allocation enumeration; **M** means Monte Carlo. Counts use the common current predicates.

{chr(10).join(full)}

The [complete cohort table](../results/onset_book_heterogeneity_20261029/COHORT_TABLE.json) includes every statistic, raw/adjusted p-value, degeneracy, language total, book-rate range and descriptive normalized magnitude `sqrt(T/n)`. [ALL_TESTS.json](../results/onset_book_heterogeneity_20261029/ALL_TESTS.json) also retains exact numerators/denominators and Monte Carlo counts/uncertainty. The [complete book table](../results/onset_book_heterogeneity_20261029/BOOK_TABLE.json) ([CSV](../results/onset_book_heterogeneity_20261029/BOOK_RATES.csv)) has all **360 book/language/cohort/response cells**, numerator, denominator and raw/adjusted omnibus p. [LANGUAGE_RATES.json](../results/onset_book_heterogeneity_20261029/LANGUAGE_RATES.json) has all 80 language/response totals. Book rates and within-language leave-one-book-out rates are descriptive; no book mixture is selected.

## Separate 234 V2 descriptive book table

{chr(10).join(tbrows)}

Leaving out one book changes the denominator and source mixture, so these rates are descriptions of saved rows, not proposed replacements. The full table supplies the same calculation for every other cohort and for corners.

## Validation, exposure qualifications and delivery

The independent implementation recounts **360 contingency margins**, all 40 exact Fraction Pearson statistics and all Holm decisions (maximum statistic error **{validation['max_statistic_error']:.3g}**). It independently enumerates all **26 production exact tails**, audits **72 fixed production permutation allocations** and their rational tail decisions with a separately implemented replay sampler, and repeats small labelled-subset tail oracles. Every frozen input/code pin, identity and footer passes; the inference and validator processes exit zero. No post-freeze discrepancy occurred and no scientific code/procedure changed after seeing tests.

All writers were closed before [OUTPUT_SEAL.json](../results/onset_book_heterogeneity_20261029/OUTPUT_SEAL.json). A fresh task-local directory regenerated both final tables from sealed rows and tests, byte-identically: [CLEAN_REGENERATION.json](../results/onset_book_heterogeneity_20261029/CLEAN_REGENERATION.json). The dedicated full numerical-replay command was also exercised after sealing: it independently rebuilt the same saved rows, pilot, 40 tests and validation in 17.47s, and original row/test/table hashes match exactly; [FULL_NUMERICAL_REPLAY.json](../results/onset_book_heterogeneity_20261029/FULL_NUMERICAL_REPLAY.json) retains the receipt. This is deterministic replay of the same study, with no new cases or additional study credit. [VALIDATION.json](../results/onset_book_heterogeneity_20261029/VALIDATION.json) retains the independent checks. No inferential stage is incomplete. Scientific rejected attempts are deliberately injected rehearsal routes; an initial shell inspection found no `python` alias and was rerun via the explicit venv interpreter.

This is informed saved-data work. The previous aggregate outcomes and 172/234 notes were known before the freeze. Upstream 172's documented wrong-note access deviation remains part of its history; this run uses no 173 output. Upstream 234's quarantined interrupted original attempt, pilot, clean duplicates and T0 scientific comparisons are excluded. The shared completed V2 containers necessarily include T0; an initial schema probe displayed the first T0 packet metadata and score fields, but **no T0 row enters the identity inventory, reconstruction, design, pilot or study**. 234's post-run seed-allowlist qualification and T0-only exact-rank qualification are preserved, not retroactively repaired. No blinding or fresh population replication is claimed.

Start **2026-10-29 18:50:24 UTC**; hard awake cap **22:20:24 UTC**. Authentication/unit inventory finished 18:54:07; predicate reconstruction 18:58:00; pilot 18:58:12; study 18:58:51; validation 18:58:59; clean summary regeneration 18:59:07. Scientific work therefore finished after **523.16 charged awake seconds**, well inside the cap; publication continues under the same clock. The owner-described non-sleeping Mac is charged conservatively by UTC elapsed. One foreground worker at a time and numerical pools one were used; scientific computation inherited scheduling priority. A publication-only `nice -n 10` request was denied by the sandbox, so inherited priority continued. There was no install, network research, new physical cohort, source draw, Eye fit, game/save/login/contact, external research post, process intervention or system/power change. The 98% plus proven-equivalence recovery gate is unchanged and unattempted.

[REPRODUCE.md](../results/onset_book_heterogeneity_20261029/REPRODUCE.md) gives exact regeneration commands and dependencies. Ignored bulk stays task-local with sizes and SHA-256 in [GENERATED_MANIFEST.json](../results/onset_book_heterogeneity_20261029/GENERATED_MANIFEST.json); compact scripts/receipts and this report are the only additions. Shared ledgers/map and other pending files are untouched; the task handoff is [step253_IDEAS_ROWS.md](pending/step253_IDEAS_ROWS.md).

NEXT: Develop a conditional sparse-onset power design for moderate book differences using the frozen book margins and count-level instruments only, without new physical cohorts or Eye access.
'''
    (ROOT/'notes/ONSET_BOOK_HETEROGENEITY_20261029.md').write_text(note)
    pending='''# Step 253 — Tier 1 handoff

Across 3,200 canonical synthetic rows and 256 completed fresh-TB3 V2 rows, all 3,456 within-cohort source/key units are singleton while the documented cross-cohort reuse remains explicit. The frozen language-stratified book-exchangeability study finds no Holm40 rejection at familywise .01, despite passing strong-effect count-level capability; sparse onset non-rejection does not establish homogeneity or a causal book effect.

| Tier | Idea/test | Result | Evidence and limit |
| --- | --- | --- | --- |
| 1 | Authenticate book/source/key units for the 19 canonical cohorts plus completed 234 V2 TB3 | COMPLETE: 3,456 rows/units, 20 cohorts; 256 shared-key, 512 shared-plaintext and 256 shared-baseline groups preserved across cohorts | [Report](../ONSET_BOOK_HETEROGENEITY_20261029.md); exact 32-file closure; no guessed trial-modulo book labels or pooled reused arms |
| 1 | Rehearse exact conditional book-heterogeneity instruments and power | PASS: 79 small exhaustive cases, ten exporter routes; .60 versus .01 gives 512/512 per design, lower95=.994166; .35 gives 511/512 and 510/512; .20 only 393/512 and 370/512 | Count-level Bernoulli instrument, 512 replicates/cell; cutoff .00025; matched controls 0/4,096; not physical source power |
| 1 | Two omnibus saved corner/onset book tests per cohort, conditional on language and margins | NO DETECTED HETEROGENEITY: 0/40 Holm rejections at .01; minimum adjusted p=.1831014; 234 corner/onset adjusted p=1/1 | 26 exact tails; 14 MC tails at 131,071 draws, floor 1/131072; complete 360-cell table and descriptive within-language leave-one-book-out rates; nonsignificant sparse onset is not homogeneity |
| 1 | Independent recount and sealed-table regeneration | PASS: 360 margins, 40 statistics/Holm decisions, all 26 exact tails and 72 production-permutation samples; byte-identical clean summaries | No post-freeze discrepancy; upstream 172/234 qualifications and T0 schema exposure retained; no Eye access, family weights, causal or recovery claim |

NEXT: Develop a conditional sparse-onset power design for moderate book differences using the frozen book margins and count-level instruments only, without new physical cohorts or Eye access.
'''
    (ROOT/'notes/pending/step253_IDEAS_ROWS.md').write_text(pending)
    dump(OUT/'RUNTIME.json',dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,workers=1,numerical_pools=1,scheduling_priority='scientific computation inherited; publication-only nice -n10 attempt denied setpriority by sandbox',scientific_worker_exits=dict(inventory=0,outcomes=0,rehearse=0,pilot=0,freeze=0,main=0,validate=0,regenerate=0),initial_shell_alias_probe_exit=127,initial_T0_schema_probe=True,forbidden_study_rows=0))
    dump(OUT/'FINAL_STATUS.json',dict(status='COMPLETE_CONDITIONAL_SAVED_STUDY',rows=3456,units=3456,cohorts=20,tests=40,rejections=0,minimum_Holm_p=min(t['holm_p'] for t in cohort),TB3_234=dict(corner=194,onset=11,n=256,corner_Holm=1,onset_Holm=1),readable_text=False,Eye_access=False,physical_draws=0,science_changed_after_freeze=False))
    dump(OUT/'GENERATED_MANIFEST.json',dict(files=[digest(p) for p in sorted(GEN.rglob('*')) if p.is_file() and '__pycache__' not in p.parts],regeneration='See REPRODUCE.md; replay_253.py --full rebuilds into a clean task-local replay directory.'))
    checkpoint('publication_checkpoint',status='PASS')

if __name__=='__main__':publish()
