"""Render compact task report from sealed receipts, never read Eye labels."""
import csv
import json
from pathlib import Path
import run as R

R.clock('before report and delivery stage')
out=R.OUT
s0=R.read(out/'STAGE0.json');s1=R.read(out/'STAGE1.json');s2=R.read(out/'STAGE2.json');s3=R.read(out/'STAGE3.json')
pilot=R.read(out/'PILOT.json');run13=R.read(out/'RUN13.json')
deletions=list(csv.DictReader((out/'deletion_rank_tables.csv').open()))
drop=next(z for z in s3['profiles'] if z['cut']=='drop_pair_E1_W1')
protocol=(out/'PROTOCOL.sha256').read_text().strip()
pooled_n=sum(z['n'] for z in s1.values());pooled_extreme=sum(z['extreme_rank1'] for z in s1.values())
overall=s3['status'] if s3['status']=='PAIR-CARRIED' else s2['status'] if s2['status']=='OBSTRUCTION CONFIRMED' else 'SELECTION-EXPLAINED' if all(z['reading']=='SELECTION-EXPLAINED' for z in s1.values()) else 'UNCLEAR'
R.save('VERDICT.json',dict(overall=overall,selection=s1,shape=s2['status'],
    pair_rule=s3['status'],pair_attribution='NOT ESTABLISHED: uncut TB3 already central95 on all four marginals',
    pooled_self=dict(extreme=pooled_extreme,n=pooled_n,p_self=pooled_extreme/pooled_n,reading='UNCLEAR; descriptive pooling only'),
    readable_text=False,interpretation='Original D66 remains descriptively extreme after E1/W1 removal; independent marginal shape obstruction not confirmed.'))


def table(mode, deleted=False):
    text='| Cohort | F_early | F_late | log-rate slope | R_early/R_flat |'+(' D66 |' if deleted else '')+'\n'
    text+='|---|---:|---:|---:|---:|'+('---:|' if deleted else '')+'\n'
    for name in R.COHORTS:
        a=([z for z in deletions if z['cut']=='drop_pair_E1_W1' and z['cohort']==name and z['mode']==mode] if deleted else
           [z for z in s2['tests'] if z['cohort']==name and z['mode']==mode])
        text+='| '+name+' | '+' | '.join(str(z['lower_num'])+'/'+str(z['den']) for z in a)+' |\n'
    return text


text=f'''# Lag-shape red-team: template selection and pair influence — 29 October 2026

**Overall frozen-rule verdict: {overall}; obstruction not confirmed. No readable text appeared or was sought.** The requested pair rule is non-localizing here: 35/36 pair deletions put all four Eye marginals inside the unconditioned TB3 central95%, **but the uncut Eye is already inside on all four**. Therefore this operational PAIR-CARRIED label does not establish that E1/W1, or another pair, causes the D66 obstruction. D66 remains below every TB3/TB6 packet after dropping E1/W1. Selection alone explains TB6 under the requested cutoff; TB3 and independent step141 remain UNCLEAR.

Owner/orchestrator step155, lane4, Tier1; synthetic saved-packet analysis with the single authorised published-Eye statistic in Stage3. UTC start **2026-10-29T15:00:29Z**, measured-awake cap10,800s. UTC elapsed is charged conservatively on the owner-described never-sleeping Mac, with an anchored monotonic check. [CLOCK](../results/lag_shape_redteam_20261029/CLOCK.jsonl) checks each stage and records its checkpoint. Protocol frozen **2026-10-29T15:05:57Z**, SHA256 `{protocol}`, before any rank or pilot permutation. No new plants, encoder mechanism, substitution mixture, decoding or fitted key was attempted.

## Stage0: independent-counter gate PASS

The task-owned [counter](../results/lag_shape_redteam_20261029/counter.py) imports no historical statistic code. It implements the written contract: a nonempty common prefix; first mismatch d; every same-clock equality at d+k for k1..64, including returns after earlier returns; no mismatch tick, padding or first-return-only hazard. Opportunities are real positions available in each pair. Historical source was consulted, so this is a new implementation with shared definitions, not a source-blind audit.

**16/16 saved TB3 and16/16 O3 packets agree exactly** on all five bin counts/opportunities and S2; D66 agrees within1e-9. All64 saved TB3 lag integers also match. O3 is compared with step144's authenticated five-bin table, because its original score file has no64-lag table. The published counts alone reproduce **4/11/17/34/17 over144/144/288/576/1152**, S2=66 and **D66={s0['fixtures']['eye_D66']:.12f}**; the hand formula and exact-template zero agree. No discrepancy stop was triggered. [Gate receipt](../results/lag_shape_redteam_20261029/STAGE0.json).

The selected source files authenticate against step144's INVENTORY and the step141 generated manifest. All2,048 packets from8 separately reported cohorts have their36 synthetic pair tables independently recounted. No new census claim or fresh validation cohort is made.

## Stage1: self-selected templates

For every eligible j, set its early ratio to its own early rate divided by its pooled5–32 rate; fit one flat5–32 rate; normalize template weights by its opportunities. Compare j with all other eligible packets from its own cohort under that same template. The requested own-return scale is2*S2_j*KL; this common scale cancels from ranks. Rank1 requires a unique minimum, with inclusive ties counted against extremity. Packets with S2<20 are excluded from both candidates and peers.

The reading was frozen before evaluation: p_self≥.05 SELECTION-EXPLAINED, p_self<.01 EVIDENTIAL, otherwise UNCLEAR.

| Cohort | Original | Dropped | Eligible | Rank1 | p_self | Reading |
|---|---:|---:|---:|---:|---:|---|
'''
for name,z in s1.items():
    text+=f"| {name} |256|{z['dropped']}|{z['n']}|{z['extreme_rank1']}|{z['p_self']:.8f}|{z['reading']}|\n"
text+=f'''
Descriptive pooling gives **{pooled_extreme}/{pooled_n}={pooled_extreme/pooled_n:.8f}**, with75/768 packets dropped; the frozen per-cohort readings remain primary. None meets EVIDENTIAL. The self-template effect makes rank1 substantially more frequent than the naive1/257 reading, but the threshold does not justify calling all three cohorts selection-explained. It is a within-saved-cohort calibration, not a universal selection correction over every possible statistic. [Receipt](../results/lag_shape_redteam_20261029/STAGE1.json), [all self ranks](../results/lag_shape_redteam_20261029/self_ranks.csv).

## Stage2: four shapes chosen with knowledge of the Eye

These choices were frozen before ranks, **with knowledge of the published Eye profile**. They are not independently predicted or prospective Eye tests. F_early=C1/S2; F_late=C4/S2. Slope is opportunity-weighted OLS of log((C_i+.5)/O_i) at bin midpoints2.5/6.5/12.5/24.5; the half-count convention applies to all four bins. R_early/R_flat uses the exact unsmoothed ratios from step140. Undefined0/0 values are omitted and their denominators reduced; positive/zero ratios remain+infinity.

Binding pilot: first32 file-order TB3 and32 O3 packets,99,999 label permutations, two-sided pooled-rank-sum separation, fixed seed15520261029. **PASS**, so all four frozen statistics proceed. Pilot packets remain in the saved main cohort; no held-out replication is claimed.

| Statistic | Pilot permutation p | TB3/O3 valid n | Eye value |
|---|---:|---:|---:|
'''
for z in pilot['tests']:
    text+=f"| {z['statistic']} |{z['p']:.8g}|{z['n_TB3']}/{z['n_O3']}|{s2['eye_statistics'][z['statistic']]:.12g}|\n"
text+='''
Ranks below are **inclusive lower add-one ranks**, (1+#synthetic≤Eye)/(n+1). For late fraction and slope, high ranks point toward the Eye's flatter later profile. All are descriptive finite-reference ranks, not independent pair-position probabilities.

Unconditioned:

'''+table('all')+'''
Restricted to each packet's S2 in[40,100]:

'''+table('S2_40_100')+'''
Holm correction is one family of64 tests (4 statistics×8 cohorts×2 modes), using two-sided inclusive add-one tails. **No test survives the central98% requirement; no statistic in TB3 or TB6 has corrected p≤.02.** Their corrected p values are all1. Even before correction the unconditioned TB3/TB6 tests are all inside central95%; conditioning makes some raw tails smaller but none below.02. Full p values and undefined counts are in [rank tables](../results/lag_shape_redteam_20261029/rank_tables.csv).

The confirmation rule is therefore **NOT MET**. It also has a finite-resolution limitation: the smallest possible two-sided empirical p with256 packets is2/257=.0077821, which cannot cross Holm's first .02/64 cutoff. This was recorded before ranks, not used to substitute another test. Conditional O3/O1/UR have only17/11/2 packets; those tails have especially little power. The pilot demonstrates separation of TB3 from O3, not power for the much stronger corrected Eye-tail criterion.

## Stage3: one published pair-count pass

The published `data/derived/messages.json` was read **once**, using c1..end in engine order. A one-use marker was created before access. The same byte buffer supplied its provenance hash; there was no second hash read. Only the36-pair lag counts/opportunities and mismatch indices were retained, no labels, key fit or decoded text. They reconcile exactly with all published totals. [Full64-lag pair table](../results/lag_shape_redteam_20261029/EYE_PAIR_TABLE.json), [five-bin CSV](../results/lag_shape_redteam_20261029/pair_table.csv).

E1/W1 contributes **1/3/5/9/1** returns, including18 of66 primary returns (27.27%). Dropping it leaves:

| Bin |1–4|5–8|9–16|17–32|33–64|
|---|---:|---:|---:|---:|---:|
| Returns |3|8|12|25|16|
| Opportunities |140|140|280|560|1120|

S2=48; F_early=.0625, F_late=.5208333333, slope=.009719684948, R_early/R_flat=.4977777778; **D66=.601768240363**. Every synthetic packet receives exactly the same pair deletion before scoring. D66 retains the original14/31 template and66 scale; the deletion is not used to refit it.

E1/W1-dropped unconditioned ranks:

'''+table('all',True)+'''
E1/W1-dropped S2[40,100] ranks, with S2 recomputed after deletion:

'''+table('S2_40_100',True)+'''
All36 leave-one-pair and9 leave-one-message profiles and all3,600 rank comparisons are retained in [Stage3 profiles](../results/lag_shape_redteam_20261029/STAGE3.json) and [deletion ranks](../results/lag_shape_redteam_20261029/deletion_rank_tables.csv). The CSV also supplies a diagnostic Holm correction across all3,600 deletion comparisons; the requested PAIR-CARRIED classification uses unconditioned, uncorrected central95% marginal containment.

**35/36 pair deletions satisfy that containment criterion**, including E1/W1; E4/W4 is the sole exception. This is the frozen operational **PAIR-CARRIED** verdict. **It is not evidence of single-pair influence:** all four uncut TB3 marginals were already central95%. No deletion can be credited with moving an initially excluded marginal inside in the unconditioned baseline. Meanwhile D66 stays rank1/257 for34/36 TB3 pair deletions,36/36 TB6 and30/36 step141. Across message deletions its lower numerator ranges1–6 forTB3,1–3 forTB6 and1–4 forstep141. Thus the fitted-template extremity itself survives removing E1/W1.

### The13-position re-sync run and the first-moment law

The c1-body E1/W1 mask begins24=,4≠,4=,4≠,13=; the final equal run is body indices36..48, lags12..24 after mismatch24. **Under a shared-plaintext continuation**, equality requires the common reader r(q) to avoid supp(Delta) at each of13 consecutive emissions, with Delta conjugated by the shared keyed action after each tick. With further differing plaintext letters, the general two-reader condition Delta(r(b))=r(a) applies instead. Ciphertext equality alone does not prove identical plaintext at those positions.

Step122's p_t=wᵀM^(t−1)v1 is an exact **one-time occupancy expectation** under its iid shared-source assumptions. It does not give the probability of13 consecutive equalities by multiplication: the run needs the dependent support-path process (or a direct path count).

The frozen direct comparison checks that exact fixed13-position window in every saved TB3 key/source pair: **0/256 all-equal runs; direct finite-cohort frequency0**. The reader avoids relative support at all13 positions in0/256 paths. Physical decks independently verify equality⇔reader-outside-support at every shared-token position. Only **1/256** saved windows has identical plaintext in both messages throughout; it also has0 runs, so the shared-background conditional count is **0/1** and is too small to estimate a stable shared-continuation probability. These are direct saved-population counts, **not an exact population probability, an iid p^13 estimate, or a probability under an inferred Eye key**. Natural-source substitutions and later edits must accompany any comparison. [Run receipt](../results/lag_shape_redteam_20261029/RUN13.json).

## Audit, scope and delivery

Post-analysis independent vectorized comparison checks all64 integers on16 fixed saved packets (2 per cohort; TB3/O3 overlap Stage0), weighted least-squares slope by a separate matrix solve, and D66 by expected-count deviance. All pass; deletion conservation identities pass exactly (the sum of36 pair deletions is35×uncut;9 message deletions sum to7×uncut). Every frozen source/code/input pin remains unchanged. [Validation](../results/lag_shape_redteam_20261029/VALIDATION.json).

One serial worker, numerical pools1. `nice -n10` was attempted but the sandbox denied setpriority; the serial task ran at inherited priority with no bypass or other-process intervention. Shell `python` was absent, so the explicit authorised venv interpreter was used. No helper remains. Initial filename-only discovery under data included raw/generated names; no contents from those paths were opened, and subsequent reads were exact-path allowlisted. No scratch traversal or private fixture access occurred.

All task/temp/cache/bulk writes remain repository-local. No corpus generation, download, package install, game/save/login, contact, external research post, system/power/event-log access or setting change occurred. No shared ledger/map/README/AGENTS edit or research-map build was made. Historical receipts and the98%-plus-certified-equivalence recovery gate are unchanged; no gate credit, Eye recovery authorization, new cipher SIGNAL or Tier2 promotion follows. [Reproduction](../results/lag_shape_redteam_20261029/REPRODUCE.md), [bulk manifest](../results/lag_shape_redteam_20261029/GENERATED_MANIFEST.json), [pending lane1 handoff](pending/step155_IDEAS_ROWS.md).

NEXT: Calibrate longest contiguous return runs, correcting for pair and window selection, on fresh TC+BE(3) packets with source-matched controls. Requires new direction; not started here.
'''
(R.ROOT/'notes/LAG_SHAPE_REDTEAM_20261029.md').write_text(text)
pending='''The Eye's fitted-template D66 extremity is not confirmed by the four requested marginal shape statistics, and removing E1/W1 preserves its rank1/257 D66 against TB3/TB6. The requested PAIR-CARRIED rule formally fires for35/36 deletions, but the uncut Eye is already inside all four TB3 central95% intervals, so this does not identify a carrying pair; no readable text appeared.

| Date / Tier / ID | Hypothesis | Test / expectation | Result | Receipt |
|---|---|---|---|---|
|2026-10-29 /1 /155a|Independent lag conventions reproduce saved profiles|16 TB3+16 O3; full5 bins, opportunities,S2,D66; TB3 all64 lags|PASS, all32; Eye published-count S2=66,D66=.568639415451; no discrepancy|[report](../LAG_SHAPE_REDTEAM_20261029.md), [gate](../../results/lag_shape_redteam_20261029/STAGE0.json)|
|2026-10-29 /1 /155b|Own-template selection explains D66 rank1|Self-derived early/flat template; S2>=20; rank1 versus same-cohort peers|UNCLEAR overall: TB3 11/239=.046025; TB6 13/221=.058824 SELECTION-EXPLAINED;141 9/233=.038627; drops17/35/23|[selection](../../results/lag_shape_redteam_20261029/STAGE1.json)|
|2026-10-29 /1 /155c|Non-Eye-fitted marginals confirm shape obstruction|Frozen F_early,F_late,weighted log slope,R_early/R_flat;99,999-permutation pilot;8 cohorts,2 S2 modes;Holm64|UNCLEAR, obstruction NOT CONFIRMED; pilot p=.00007/.00048/.00001/.00001; uncut TB3 all4 raw central95;no corrected central98 exclusion|[ranks](../../results/lag_shape_redteam_20261029/rank_tables.csv)|
|2026-10-29 /1 /155d|One pair carries the shape obstruction|One authorised published pair-count pass;36 pair+9 message deletions matched on all synthetic packets|Formal PAIR-CARRIED35/36 under requested rule, non-localizing because baseline already central95; drop E1/W1 counts3/8/12/25/16,S2=48,D66=.601768 still1/257 TB3/TB6|[profiles](../../results/lag_shape_redteam_20261029/STAGE3.json), [deletion ranks](../../results/lag_shape_redteam_20261029/deletion_rank_tables.csv)|
|2026-10-29 /1 /155e|E1/W1's13 equal ticks behave like flat independent occupancy|Direct saved TB3 fixed-window count, relative-deck support identity on shared tokens|UNCLEAR:0/25613-equal windows and0/25613-step reader-avoidance paths;only1 shared-plaintext window(0/1),so no stable shared-source probability;one-time p_t law is not a run probability|[run receipt](../../results/lag_shape_redteam_20261029/RUN13.json)|

NEXT: Calibrate longest contiguous return runs, correcting for pair and window selection, on fresh TC+BE(3) packets with source-matched controls. Not started.
'''
(R.ROOT/'notes/pending/step155_IDEAS_ROWS.md').write_text(pending)
bulk=[R.pin(p) for p in sorted((out/'generated').iterdir()) if p.is_file()]
R.save('GENERATED_MANIFEST.json',dict(files=bulk,regeneration='See REPRODUCE.md; only synthetic pair tables and one-use access marker are ignored. Published labels are never saved.'))
R.clock('report checkpoint')
