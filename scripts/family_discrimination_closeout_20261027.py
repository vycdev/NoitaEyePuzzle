"""Render the completed comparison and owner-assigned pending ledger only."""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import family_discrimination_20261027 as F

def write():
    F.clock('Before report and pending ledger stage')
    result=F.read(F.OUT/'RANK_SUMMARY.json');rows=result['ranking'];old={r['family']:r for r in F.read(F.OUT/'SUMMARY.json')['ranking']};target=next(r for r in rows if r['family']=='cycle83_anchor_site');assert target['survives']
    table=['| Family | Old distance | Original joint p | Rank joint p | Weak cycle maximum | High adjacency D | Lag83 excess | Pass |','| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
    for r in rows:
        table.append(f"| {r['family']} | {r['distance']:.4f} | {old[r['family']]['combined_p']:.4f} | {r['combined_p']:.4f} | {r['cycle_le_eye']}/1024 ({100*r['cycle_fraction']:.2f}%) | {r['adjacency_ge_eye']}/1024 ({100*r['adjacency_fraction']:.2f}%) | {r['lag83_ge_eye']}/1024 ({100*r['lag83_fraction']:.2f}%) | {'yes' if r['survives'] else 'no'} |")
    text='''# Family discrimination — October 27, 2026

**Single-83-cycle sparse models form the leading compatible group; the previous generic half-active one-swap winner no longer passes the more tail-sensitive check.** The leading rank-calibrated laws are all-active one-swap (p=.385965), fixed reader-anchored one-swap (p=.346979), and half-active four-cycle (p=.321637). Nineteen of41 sampled laws pass the declared joint, component and original-group checks. These are conditional predictive diagnostics, not posterior model probabilities or a recovered cipher.

**Recommended recovery target: the fixed reader-anchored single-83-cycle model.** It passes every specified check, belongs to the leading group, and has136 English /142 Finnish slot-valued key entries after gauge fixing, versus163/172 for the leading unrestricted all-active one-swap law. Its feedback structure also supplies a different, concrete recovery constraint. No unknown Eye key was fitted, no Eye input file was read or hashed, and no recovery gate was attempted.

## Scope, source and freeze

Owner/orchestrator-directed Tier1 side run on `side/familyfit`, dedicated `familyfit` worktree. Conservative UTC start **2026-10-27 19:28:00**, cap **12,600 measured awake elapsed seconds including closeout**. Kernel QueryUnbiasedInterruptTime records elapsed awake time, including shared-load waiting, rather than summed process CPU time. Four task workers; numerical library threads1; secondary Node V8 worker pool1. Own wake requests reset on exit. Checkpoints: [clock journal](../results/family_discrimination_20261027/CLOCK.jsonl).

The original declaration and source freeze precede all plants: [scope](../results/family_discrimination_20261027/SCOPE.json), [protocol](../results/family_discrimination_20261027/PROTOCOL.json), [freeze](../results/family_discrimination_20261027/FREEZE.json). All three requested reports were read. All nine messages and target features were already exposed; there is no held-out Eye message or new independent cipher SIGNAL.

The frozen source is `R.source`, cell25: all-template character edits at nominal .12 opportunities, the same nine c1 lengths98/102/117/101/136/123/118/119/113 and exact36-pair opening tree. Reset the same initial deck before c1; c0 is omitted. The later cycle-view public Gutenberg1400 English /11940 Finnish corpus objects are read by exact path from the main checkout. These are the books used for the newest observations' plant prior; the first hybrid report used earlier books, so historical .749106 is not a paired numerical baseline here. No additional books, downloads or installation were used. The new original-distance winner is still generic one-swap half-active, at.704716; aggregate distance alone is insufficient.

Languages alternate, equally within each split. Every family gets the same source draw at a given index and an independent supplied key. Source generation never consults an Eye mask or ciphertext score. The public corpus pair provides only **four English and one Finnish complete natural opening roots**. Conclusions are about this finite key/source mixture, not all English/Finnish texts, other genealogies, or every key in a broad algebraic family.

## Family menu and two added mechanisms

Twenty-four near-class laws cross generic legal S / a uniform legal single83-cycle with1/2/3 disjoint swaps, oriented3/4-cycles or cuts, each independently half-active or all-active by letter. Half-active means independent Bernoulli(.5), not an exact half-sized activity set. All perturbations are fixed per letter over all nine bodies. Preserve emit-before-update, distinct read slots, the historical legal-base prior `S(R) intersect R = empty`, and per-letter legal perturbation rejection. This is a restricted key prior, not every possible legal factorization.

The thirteen implemented baselines are pure1/2/3/5-class shuffles, constrained full letter-specific XGAK, in-faro, cuts-and-swaps, recency broad/far/pools, finite gap/local and seeded deck. Historical exclusions are preserved; approximate comparison scores do not revive fixed-rank move-to-front.

Two new mechanisms, each with generic and single83 bases, are:

* **Fixed reader-anchored swap (`anchor_site`)**: emit card c at read r_a, apply S, then swap its new slot Q(r_a) with a fixed destination z_a outside R, excluding Q(r_a). Here Q=inverse(S). Thus every emitted card is deliberately disturbed and ends at its letter's destination. This is a constrained all-active near-class one-swap law, with `T_a = swap(Q(r_a),z_a)`. It retains fixed right actions and sparse inter-message discrepancies, while destroying the unperturbed same-reader cycle-return premise immediately after an emission.
* **Output-card-dependent destination (`anchor_card`)**: the destination z_c is indexed by the emitted ciphertext card instead; choose it outside R union Q(R). This also moves only two sites and universally prevents doubles, but makes the action depend on the current deck/output. It was expected to interrupt the clean clock while possibly retaining sparse rejoins. The actual simulations reject that expectation: its original distances7.7744/8.2967 and rank joint p=.005848/.001949 fail the full checks. Small support per update does not ensure sparse discrepancies across related messages when outputs choose different updates.

The fixed-site addition succeeds conditionally for both S priors; the output-card-dependent addition does not. Neither was selected by an Eye key fit.

## Frozen checks and the disclosed aggregation correction

Retain the unchanged original532-column,14-group clipped-z-squared distance with fresh128-packet training. Keep the frozen18 isomorph-offset and14 burst features (564 columns), all six full masks, prior HMM loss, nearest-eight training-mask distance, position-binned order-three mask loss, and the32-column map/commutation audit. Seven old component scores feed the joint check. No feature or source definition changes.

Before plants, freeze these additional scalar checks:

1. **M, cycle maximum:** exact historical maximum studentized excess over L2..83, each counting unordered equal-label pairs at L and2L, within and across bodies. Opening cutoffs are24/24/24/5/9/5/20/20/20, with both endpoints included only at or beyond their cutoff. Each plant gets255 exact-uniform Euler suffix surrogates, using the unchanged Wilson last-exit-tree sampler and symmetric observed-plus-null moments. Eye M=2.99587797559; historical corrected p=.175537109375 stays unchanged. The reported direction is P(plant M <= Eye M), and corrected-p/detection sensitivities remain in the first-cohort CSV.
2. **D, adjacent-column ratio:** cross-body coincidence rate at absolute offset1 divided by the opportunity-weighted pooled rate at offsets2..40. Eye D=.8196837160096755. Report P(plant D >= Eye D).
3. **Z83, single-lag excess:** lag83 repeat count standardized by the same exact Euler moments. Eye Z83=2.99587797559, count26; its previously exposed secondary raw p=.004150390625 and conservative21-carrier quotient p=.0299072265625 are not new discoveries. Report P(plant Z83 >= Eye Z83). This is a raw packet statistic; the26 pairs are not26 independent trials.

M and Z83 are dependent, and Z83<=M identically. For the eyes they are equal. Consequently the simultaneous directional box `M<=Eye M AND Z83>=Eye Z83` has essentially zero probability under continuous simulated scores: it forces exact equality at the boundary. The first CSV's `all_three_directional` field is only descriptive and is **never** treated as a joint p-value. No marginal probabilities are multiplied.

**The original aggregation is preserved, with an explicit secondary correction.** Its ten-component maximum used absolute standardized deviations for the three new scalars. After inspecting first-cohort marginal counts, before the full ranking, I identified a power problem: a weak cycle maximum can be in a very rare lower tail yet look ordinary relative to a skewed distribution's long upper tail. The original rule actually passes generic half-active one-swap at joint p=.200000 despite only1/768 untrained plants having M as small as the eyes. This is low sensitivity of the chosen statistic, not a false claim that its calibration failed.

The [rank protocol](../results/family_discrimination_20261027/RANK_PROTOCOL.json) and [second source freeze](../results/family_discrimination_20261027/RANK_FREEZE.json) disclose that inspection and precede every second-cohort plant. They keep all41 laws, every generator, source, feature and target value unchanged. Use896 untrained first-cohort packets as a fixed rank reference: upper tails for the seven old scores, two-sided empirical tails for M/D/Z83. Take the maximum negative log rank, then calibrate on512 wholly fresh packets per family and audit on another512. Individual component and original-group diagnostics use all1,024 new packets. The maximum's calibration retains within-packet dependence. This fresh simulation validates predictive calibration, not an unseen Eye claim or an unconditional discovery.

Operational survival requires rank joint p>.05, ten-component Bonferroni p>.05 and the unchanged14-group Bonferroni p>.05. Some survivors have weak individual tails; survival means absence of a declared joint/veto rejection, not high probability of intention. Borderline p-values are not hard family boundaries. The original and secondary results are both retained in the table.

## Full ranking and fractions

All fractions below use the **1,024 second-cohort plants**,512 per language, without selecting a source/key by output. Higher joint p means more compatible under this diagnostic, not a likelihood or posterior ordering. Original distance and original joint p come from the first declaration. Source/seed details and every component are in [original results](../results/family_discrimination_20261027/FAMILY_RANKING.csv), [rank results](../results/family_discrimination_20261027/RANK_FAMILY_RANKING.csv), [components](../results/family_discrimination_20261027/RANK_COMPONENTS.json), and [language-specific fractions with Wilson95 intervals](../results/family_discrimination_20261027/RANK_DIRECTIONAL_INTERVALS.csv).

'''+ '\n'.join(table)+'''

The leading six are all single83-cycle sparse laws; exact perturbation type is not securely identified. Their order changes with the disclosed aggregation method: the original score led with half-active four-cycles, whereas rank calibration leads with all-active one-swap. The new top three p-values .386/.347/.322 are close; none is a model probability.

The original generic half-active one-swap law has only **2/1,024=.1953%** second-cohort cycle maxima as weak as the eyes, joint p=.027290 and component-corrected p=.039024, so it fails the new operational gate. This challenges that exact law, not every generic-S near-class model. Several stronger/all-active generic variants survive. Generic all-active four-cycle (p=.052632) and two-swap (.060429) are borderline. Generic half-active three-swap survives the joint check despite only1/1,024 Z83 exceedances; its component-corrected p=.068293 is also borderline, illustrating why unadjusted marginal tails and combined checks must both remain visible.

Nine of the ten ordinary single83-cycle sparse variants survive; all-active three-swap fails. The fixed reader-anchored subclass also survives. For generic S, surviving ordinary sparse variants are all-active one-swap; half/all-active two-swap; half-active three-swap; half/all-active three- and four-cycles, plus fixed reader-anchored one-swap. Cuts, pure class shuffles, XGAK, in-faro, recency, finite-memory, seeded-deck and both output-card-dependent destination laws fail at least one declared check. Pure legal one-class has the stronger exact adjacent-column contradiction D=0 under this framing; the target has64 adjacent cross-body coincidences.

## Recommended solver target and unknown parameters

**Target `cycle83_anchor_site`: a single83-cycle with an all-active fixed reader-anchored swap.** It is second in the rank ordering, has old distance1.081394, joint p=.346979, component-corrected p=.946341 and original-group-corrected p=.860488. The fresh three directional fractions are **138/1024=13.48%,539/1024=52.64%,74/1024=7.23%**. Their Wilson95 intervals are11.52–15.71%,49.57–55.68%,5.80–8.98%. English/Finnish fractions respectively are8.40/18.55% for M,48.83/56.45% for D,9.38/5.08% for Z83. These remain conditional on the limited book/root pool.

Absorb the initial deck by slot conjugation and fix the cycle coordinate of label0 to0. With alphabet size A=27 EN or30 FI, the unknown key consists of:

*82 remaining cycle-coordinate entries forming a bijection;
*A distinct read coordinates;
*A destination coordinates z_a, outside the read bank and unequal to Q(r_a).

There is no activity mask and no free second endpoint: it is Q(r_a). This is **82+2A=136/142 constrained slot-valued entries**. Destination sites need not be distinct. The legal named tuple space has log2 size **710.039007 EN /736.040800 FI**. The leading unrestricted all-active one-swap model needs163/172 coordinate entries and870.411973/916.622107 named-tuple bits. These are parameter counts after the83! slot gauge, not identifiable original keys, plaintext alternatives, or measured search complexity; further equivalent factorizations/text-specific ambiguities may remain. [Counts](../results/family_discrimination_20261027/PARAMETER_COUNTS.json), [general sparse counts](../results/family_discrimination_20261027/NEAR_CLASS_PARAMETER_COUNTS.json), [finite exhaustive audit](../results/family_discrimination_20261027/PARAMETER_COUNT_AUDIT.json).

**First recovery idea:** use two banks, the read sites r_a and post-emission destinations z_a. If the same card is emitted for known letters a then b at gap g, and no intervening auxiliary swap touches it, then `Q^(g-1)(z_a)=r_b`, or `x(r_b)-x(z_a)=g-1 mod83`. This replaces the old same-read cycle-multiple premise. First test robust bipartite modular constraints on fresh synthetic plants with plaintext and read sites supplied, then enforce globally fixed per-letter destinations and exact physical replay to explain disturbed paths. Do not assign independent repairs to repeated occurrences. If that prerequisite works, add letter naming and unknown-text recovery. No projected text or coverage-only fit counts as exact recovery.

## Validation, limits and closeout

The two cohorts total **83,968 supplied-key nine-message plants /86,235,136 encoded characters**, plus82 separate preflight packets. There are **21,411,840 conditional Euler surrogate packets**; these are not independent source texts or additional recovery cases. Full-size controls and sampled main/fresh oracles independently use card-to-slot updates versus slot-to-card production. Across the preflight and both cohorts, **246 packets /146,616 feature cells** replay within7.372e-14; each family also checks all generated no-doubles and exact opening geometry. Two later82-packet count replays independently match native lag83 counts and D within5.0e-14. Three sets of58,020 key-shape/legality checks pass. Original native max/p/Z83 outputs match the untouched historical executable on the same synthetic input and Euler stream. [Controls](../results/family_discrimination_20261027/CONTROLS.json), [first audit](../results/family_discrimination_20261027/AUDIT_main.json), [second audit](../results/family_discrimination_20261027/AUDIT_rank.json).

The fresh joint self-audit rejects934/20,992=4.45% at nominal.05 across the41 models. Rates range10/512–44/512; the rejected output-card-dependent83 model has the8.59% high end. For the leading one-swap and recommended reader-anchored models, the rates are19/512=3.71% and20/512=3.91%. This is finite Monte Carlo validation with rank ties and limited reference size, not a guarantee of exact nominal coverage for every family. Family estimates are coupled by shared source draws. Additional priors, untested source laws and unrelated families remain open.

No actual Eye plaintext/key fit, readable Eye output, recovery credit or Tier2 promotion occurred. The owner exact-plaintext gate is unchanged: at least3/4 exact fresh planted plaintexts under frozen settings, with matched nulls lacking readable outputs, before an actual Eye run. This study supplies zero gate credit. All historical inputs/receipts and shared AGENTS/README/IDEAS/research-map files are preserved. All writes, binaries, temp/cache and bulk outputs stay inside this worktree; no private fixture, historical answers, game/saves/login/download/install/contact/external research post, unrelated-process intervention, settings or power/event-log access occurred.

The owner assigned ledger/map integration to the orchestrator, so the41 Tier1 rows and two-sentence summary are in [pending rows](pending/familyfit_IDEAS_ROWS.md); no shared map builder is run. The existing read-only research-map suite passes11 tests. Exact commands, software, environment and byte manifests are in [reproduction](../results/family_discrimination_20261027/REPRODUCE.md), [generated manifest](../results/family_discrimination_20261027/GENERATED_MANIFEST.json), [preservation](../results/family_discrimination_20261027/PRESERVATION.json), and the final closeout receipt. Commit/push is confined to side/familyfit.

**NEXT:** Test two-bank repeat-gap recovery for fresh reader-anchored83-cycle plants with plaintext and read sites supplied; require exact physical replay. This is a recommendation requiring new owner/orchestrator direction, not work started here. The suppression counter remains retired.
'''
    text=text.replace('*82 remaining','* 82 remaining').replace('*A distinct','* A distinct').replace('*A destination','* A destination')
    for x,y in [('single83','single 83'),('reader-anchored83','reader-anchored 83'),('19 of41','19 of 41'),('Nineteen of41','Nineteen of 41'),('all41','all 41'),('the41','the 41'),('the32','the 32'),('the26','the 26'),('conservative21','conservative 21'),('Tier1','Tier 1'),('Tier2','Tier 2'),('Gutenberg1400','Gutenberg 1400'),('/11940','/ 11940'),('/142 Finnish','/ 142 Finnish'),('has136','has 136'),('versus163','versus 163'),('threads1','threads 1'),('pool1','pool 1'),('column,14','column, 14'),('with fresh128','with fresh 128'),('frozen18','frozen 18'),('and14 burst','and 14 burst'),('the32-column','the 32-column'),('L2..83','L=2..83'),('gets255','gets 255'),('cutoffs are24','cutoffs are 24'),('from the896','from the 896'),('Use896','Use 896'),('on512','on 512'),('another512','another 512'),('have M','have M'),('at.','at .'),('distance1.','distance 1.'),('needs163','needs 163'),('and870.','and 870.'),('52.64%,74','52.64%, 74'),('136/142','136/142'),('plus82','plus 82'),('later82','later 82'),('246 packets /146','246 packets / 146'),('Three sets of58','Three sets of 58'),('passes11','passes 11'),('least3/4','least 3/4'),('at nominal.05','at nominal .05'),('range10','range 10'),('model has the8.59','model has the 8.59'),('are19/512','are 19/512'),('and20/512','and 20/512'),('target has64','target has 64')]:text=text.replace(x,y)
    for x,y in [('cell25','cell 25'),('lengths98','lengths 98'),('exact36','exact 36'),('with1/2/3','with 1/2/3'),('oriented3/4','oriented 3/4'),('pure1/2/3/5','pure 1/2/3/5'),('only1/','only 1/'),('label0 to0','label 0 to 0'),('or30 FI','or 30 FI'),('EN /736','EN / 736'),('after the83!','after the 83!'),('within7.372','within 7.372'),('within5.0','within 5.0'),('rejects934','rejects 934'),('dependent83','dependent 83'),('intervals are11','intervals are 11'),('respectively are8','respectively are 8'),('%,539/','%, 539/'),('%,49.57','%, 49.57'),('%,5.80','%, 5.80'),('for M,48','for M, 48'),('for D,9','for D, 9'),('new operational gate','secondary diagnostic rule')]:text=text.replace(x,y)
    (F.ROOT/'notes/FAMILY_DISCRIMINATION_20261027.md').write_text(text,encoding='utf8',newline='\n')
    pending='''# Pending familyfit Tier1 rows — October27,2026

Across83,968 fresh supplied-key plants, the added cycle/adjacency/lag83 checks retain19 of41 sampled key/source laws and favor single83-cycle sparse variants, while the former generic half-active one-swap winner fails the fresh rank-based joint check. Recommend the fixed reader-anchored83-cycle subclass for the next synthetic recovery prerequisite because it remains in the leading group and reduces the key to136/142 constrained coordinate entries; no Eye key fit, recovery-gate credit or new cipher SIGNAL is claimed.

The original aggregation, its low lower-tail sensitivity, the declared correction and entirely fresh validation cohort are preserved in [report](../FAMILY_DISCRIMINATION_20261027.md) and [rank protocol](../../results/family_discrimination_20261027/RANK_PROTOCOL.json). Same frozen all-template/.12 source, nine lengths/opening tree, two public books, equal EN/FI. Each family has2048 new plants, plus2 separate preflight cases. Tail columns below use the second1024 plants. These are conditional prior screens, not universal family exclusions; UNCLEAR denotes compatibility, not identification. Zero readable Eye outputs, zero SIGNAL, zero gate credit. Shared map/ledger integration is reserved for the orchestrator.

| Date / Tier | Specific law | Test / trials | Outcome | Compact evidence |
| --- | --- | --- | --- | --- |
'''
    for r in rows:
        outcome='UNCLEAR: compatible sampled law' if r['survives'] else 'NOTHING: sampled law fails diagnostic'
        pending+=f"| 2026-10-27 / Tier1 | {r['family']} + frozen all/char/.12 | 2048 plants,255 Euler nulls/plant | {outcome}; joint p={r['combined_p']:.6f} | M {r['cycle_le_eye']}/1024; D {r['adjacency_ge_eye']}/1024; Z83 {r['lag83_ge_eye']}/1024; [full row](../../results/family_discrimination_20261027/RANK_FAMILY_RANKING.csv) |\n"
    pending+='\nNEXT: Fresh supplied-plaintext/read-site two-bank repeat-gap recovery for `cycle83_anchor_site`, followed by exact physical replay. Requires new direction; not started. Suppression counter remains retired.\n'
    for x,y in [('Across83','Across 83'),('retain19 of41','retain 19 of 41'),('19 of41','19 of 41'),('the41','the 41'),('single83','single 83'),('reader-anchored83','reader-anchored 83'),('family has2048','family has 2048'),('has2048','has 2048'),('plus2','plus 2'),('second1024','second 1024'),('to136','to 136')]:pending=pending.replace(x,y)
    p=F.ROOT/'notes/pending/familyfit_IDEAS_ROWS.md';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(pending,encoding='utf8',newline='\n')
    n=1
    checkpoint=F.OUT/'REPORT_CHECKPOINT.json'
    while checkpoint.exists():
        n+=1;checkpoint=F.OUT/f'REPORT_CHECKPOINT_{n}.json'
    F.put(checkpoint,dict(report=F.pin(F.ROOT/'notes/FAMILY_DISCRIMINATION_20261027.md'),pending=F.pin(p),ranked_families=41,survivors=len(result['survivors']),recommended='cycle83_anchor_site',clock=F.clock('Report/pending ledger checkpoint')))

if __name__=='__main__':write()
