# Sparse eight-site handoffs under the frozen WH2 word timer — 29 October 2026

**Binding decision: STOP after the pilot. No readable Eye text appeared or was sought.** WH8 has 11/32 triangle-hit packets versus full-WH2 7/32, but the paired capability test fails: six gains, two reversals, exact one-sided p = **37/256 = 0.14453125**. Every WH8 structure floor and S2 containment passes. Screen128 and confirmation256 are **NOT_RUN**, not zero hits. This is a finite negative for the declared improvement under the frozen prior, not a cipher-family exclusion.

Owner/orchestrator step180, lane2, synthetic-only Tier1. Start **2026-10-29T16:02:02Z**; hard cap12,600 charged awake seconds, with1,200 seconds reserved for delivery. UTC elapsed is charged conservatively and checked against anchored monotonic time on the owner-described never-sleeping Mac. Protocol sealed **2026-10-29T16:12:56.053632+00:00**, SHA256 `1ccb4a348261d28be91f6d9da14c3236d9cd1e61b1ab5d2f9806d789ce38e093`, before the first fresh source/key draw. Final scientific validation passed at2026-10-29T16:13:10.242671Z, **668.243 seconds** from start; compact receipts finished at676.348 seconds. Delivery continues under the same cap. [Clocks](../results/wh2_sparse_handoff_20261029/CLOCK.jsonl), [protocol](../results/wh2_sparse_handoff_20261029/protocol.json), [final receipt](../results/wh2_sparse_handoff_20261029/FINAL.json).

The only model change is an accepted WH2 handoff. TC-m16-level3, c=.015673386, its original109 key salt, emit/update convention, reference clock, temporary reader guard, semantic SPACE, keyed parity pair, two-completed-word condition, eight-tick dwell, BE(3) source, nine resets and all36 opening relations remain fixed. Fresh extra-key/source streams use namespace180000000; allocation bases are180020000/180100000/180200000. WH8 and full-WH2 have the identical full WH2 key, apart from the arm identifier and deterministic site list; TB3 uses their identical TC base key. No additional random number selects restoration sites.

For each key, take the **first eight F sites encountered in the existing guard_order**, then sort those sites for processing. At each accepted handoff, after the normal gathered letter action and common-S reference-clock advance, process the same eight physical sites in ascending order. At site p, let q be the current inverse position of reference[p]; exchange deck[p] and deck[q], updating both inverse entries immediately. The initial timer values are previousWord=−1, wordlen=0, lastReset=−8. On SPACE at tick t, accept exactly when previousWord=p0, wordlen mod2=p1, and t+1−lastReset≥8, then set lastReset=t+1. Every SPACE records the current parity and zeroes wordlen, including consecutive SPACE; every other token increments wordlen. Full-WH2 restores the entire current reference deck at the same accepted ticks. TB3 is unchanged.

Each letter action and the reference action is a permutation. Each repair is a transposition or identity, so the deck remains a permutation. Once an ascending target is restored, a later target cannot displace it: reference labels are distinct, so the later desired label is not at an already restored site. Thus all eight targets agree with the reference at the end of a handoff, while unselected sites may change. This does **not** prove finite-time healing. The decoder starts from the known key and reset state; at each tick it reconstructs the temporary injective reader bank from the previous face and deck, finds the unique matching face, and then performs the same causal state update. Induction reconstructs every step even though a handoff can forget earlier state. No inversion of a past reset is required.

Preparation was completed before formal **PRECHECK_PASS**. The following checklist records the actual work, including the rehearsal correction; no scientific file changed after freeze.

| Preparation requirement | Result |
|---|---|
| Producer and dependency authentication | 171 protocol/hash and all72 original module/source pins authenticated; specified producer receipts and saved pilot packet/score manifests checked. |
| Actual historical adapters | 8 WH2 +8 TB3 saved packets reproduce complete source/key/ciphertext/trace/measurement packets exactly; all scalar, card hit/status,64-lag/opportunity, onset, D66 and additional historical score fields match, floats≤1e−9. |
| Independent physical decoder | Separate Python label→position scatter simulator; JavaScript producer uses gathered deck arrays. No producer codec imported by decoder. |
| Restoration trace cases | 83-site fixtures check every pre/post state; direct eight-target chain displaces unselected site82 through eight swaps with updated inverse positions. |
| Timer and guard traces | Consecutive SPACE accepts at completed ticks2,10,18; exact eight-tick boundary and intervening dwell rejections checked. Guarded emission and multiword fixtures pass. |
| Complete saved-source rehearsal | 8 saved source/key groups ×3 arms =24 packets,24,648 characters, all independently decoded, redetected and recounted. All8 groups replay exactly; inference and16-record final-receipt path rehearsed. |
| Material alternative fixture | One independently checked saved legal group is WH8-pass/full-WH2-fail; another is both-fail. Their .30/.70 deterministic fixture mixture attains the planning alternative, with zero reverse probability. This is a control mixture, not an estimate of the fresh natural prior. |
| Planning and resolution | n32, one-sided exact discordance test at.05; at least5 gains and0 reverse can reject (p=1/32);4 gains cannot (p=1/16). Smallest attainable p=2^−32. |
| Power and runtime | Declared .30 gain/.00 reverse alternative has power Pr[Binomial(32,.30)≥5]=.9811209336. End-to-end saved rehearsal forecast with4× margin plus600s was 1635.12555s;1200s delivery reserve retained. |
| Overlap and inputs | IDEAS/map reviewed read-only. This is a WH2 partial-restoration extension, with sparse repair precedents, not a new cipher family. Only authenticated synthetic packets and pinned public books enter computation. |
| Preparation repairs | Shell python alias absent: used supplied venv executable. nice request denied: inherited priority, no escalation. Additional independent slope checker initially summed five responses for a four-bin regression; assertion caught it before PRECHECK. Restricted checker to declared first four bins, then reran full16 final-receipt checks. Primary scorer/model/source/timer/site law unchanged. |
| Formal gate | All discrepancies resolved before PRECHECK_PASS;107 frozen runtime/source/preparation pins. No post-draw scientific repair, tuning, replacement seed or rescue. |

[Authentication](../results/wh2_sparse_handoff_20261029/INPUT_AUTHENTICATION.json), [saved replay](../results/wh2_sparse_handoff_20261029/SAVED_REPLAY.json), [hand traces](../results/wh2_sparse_handoff_20261029/HAND_CHECKS.json), [rehearsal](../results/wh2_sparse_handoff_20261029/REHEARSAL.json), [additional receipt rehearsal](../results/wh2_sparse_handoff_20261029/PREPARATION_EXTRA.json), [repair log](../results/wh2_sparse_handoff_20261029/PREPARATION_REPAIRS.json), [planning](../results/wh2_sparse_handoff_20261029/PLANNING.json), [PRECHECK](../results/wh2_sparse_handoff_20261029/PRECHECK.json). Historical multinomial-selector booleans were checked only to reproduce historical saved fields; that reference was never adopted as a packet-v5 box or a new gate.

The nine public books are1400,1342,5186 (English) and11940,13691,13920,36190,7000,45046 (Finnish), at their exact171 pinned paths and hashes. Complete trial IDs, per-trial book/path lists and balanced language counts for every planned stage are sealed in protocol.json. The pilot has16 EN and16 FI groups, hence48 packets per language across the three paired arms. All arms retain the same manufactured opening tree, natural background, substitutions and copied motif blocks. BE(3) edits select one child at each increasing fork and use a uniform three-letter same-book block immediately after it; descendants overwrite ancestors, with whole-plan rejection only for exact opening-tree consistency. This source prior is intentionally structured, not unedited prose or evidence that the real messages share those blocks.

Semantic SPACE remains the final alphabet token in every arm. Guard order and parity pair are shared by the paired WH laws; their accepted handoff counts agree body by body. The temporary bank-only guard changes neither stored deck nor source. Full-WH2 is the material mechanism control and TB3 is the unchanged reference. There is no shuffled-SPACE diagnostic or exchangeable/null claim: shuffling that marker would change the source-relative prior.

The complete paired triangle contingency is below. A triangle hit requires at least25 agreements and zero timed failures.

| Full-WH2 \ WH8 | Fail | Pass | Total |
|---|---:|---:|---:|
| Fail |19|6|25|
| Pass |2|5|7|
| Total |21|11|32|

Conditional on eight discordances, the inclusive one-sided tail is Pr[Binomial(8,.5)≥6]=37/256. The paired hit-rate difference is+.125; a conservative exact95% interval from Bonferroni97.5% marginal binomial intervals is[−.1689593,.3841015]. The conditional gain probability among discordances has Clopper–Pearson95%[.3491442,.9681460]. WH8 triangle-hit95% is[.1857191,.5319310], full-WH2[.0927715,.3997283]. These are finite packet-level binomial summaries, qualified by the deliberately balanced book/language prior; correlated pairs/ticks are not independent trials. The planning power concerns the stipulated alternative, not the observed6/2 discordance distribution.

| Pilot item | WH8 | Full-WH2 | TB3 |
|---|---:|---:|---:|
| passages hits /32 | 16 | 7 | 31 |
| extras hits /32 | 23 | 10 | 32 |
| max_offsets hits /32 | 14 | 7 | 32 |
| closures hits /32 | 16 | 7 | 30 |
| noncommuting hits /32 | 18 | 10 | 32 |
| triangle_agreements hits /32 | 11 | 7 | 20 |
| S2 central95 | [20,83] | [23,196] | [14,71] |
| E8 central95 | [0.0714285714,0.673469388] | [0.0357142857,0.768115942] | [0.208333333,0.746478873] |
| Corner / triple / onset-corner | 23/17/2 | 18/18/5 | 19/17/2 |
| Guards / accepted handoffs / sparse swaps | 156/998/7848 | 498/998/0 | 0/0/0 |

Each pilot structure floor is4/32; all WH8 floors pass, as does S2=66 containment in[20,83]. There are zero doubles, mechanical failures or unresolved structure statuses. WH8 triangles are4/16 EN and7/16 FI; full-WH2 is2/16 and5/16; TB3 is10/16 in each language. WH8 guards/handoffs/swaps are83/530/4156 EN and73/468/3692 FI. Full-WH2 shares530/468 handoffs and has263/235 guards; TB3 has none. **Only the primary paired triangle contrast fails the binding pilot gate.** No change to the timer, eight-site count, threshold or seeds follows.

All six WH8 scalar targets happen to lie inside pilot central95 ranges, as do the E8 target and all four155 marginal targets. Those broad n32 containments are descriptive; they do not supply the unrun independent screen or candidate credit. Full-WH2 misses bc, T_b and T_bc here; TB3 contains all six. The frozen screen would have required all six scalars, S2 AND E8, all six13/128 floors, zero doubles and all four155 marginals. Confirmation would use26/256 floors plus at least5/256 onset corners for a task-specific provisional joint label. Both planned stages remain NOT_RUN after pilot failure.

| Scalar target / pilot central95 | WH8 | Full-WH2 | TB3 |
|---|---|---|---|
| flatness = 155.446933 | [126.675755,725.051607] | [147.04187,1077.90263] | [111.643622,670.741967] |
| b = 110.90411 | [84.9429224,574.984018] | [99.3447489,839.143836] | [63.1506849,514.155251] |
| bc = 92.2690058 | [83.1304348,499.604938] | [109,781.343137] | [70.1541582,397.355556] |
| T_b = 7116.50865 | [6802.50634,8152.71626] | [7163.609,11057.2376] | [6598.40484,8074.21569] |
| T_bc = 6863.09312 | [6748.57404,8089.96503] | [7237.13527,11178.5664] | [6646.85558,7713.84422] |
| EW_b = 0.0878255704 | [-0.0461990897,0.733381586] | [-0.0808922053,0.826016714] | [-0.194840907,0.713787391] |

Occupancy and shape tell a separate story from the structure counts. WH8’s pooled rates **decrease** across the first four lag bins; its171 bin-index log-rate slope is−.39445324, versus full-WH2−.04962056 and TB3−.50012793. The earlier171 WH2+.03624 estimate is preserved as historical evidence and is not regraded by this fresh cohort. WH8 S2 median34 and mean40.0625 are lower than full-WH2 median56 and mean75.15625. No S2 change or broad containment is interpreted as triangle capability.

| Lag bin | WH8 count / opportunity (rate) | Full-WH2 | TB3 |
|---|---:|---:|---:|
| 1–4 | 299/4608 (0.0648871528) | 304/4608 (0.0659722222) | 306/4608 (0.06640625) |
| 5–8 | 251/4608 (0.0544704861) | 321/4608 (0.0696614583) | 243/4608 (0.052734375) |
| 9–16 | 333/9216 (0.0361328125) | 679/9216 (0.0736762153) | 250/9216 (0.0271267361) |
| 17–32 | 399/18432 (0.0216471354) | 1101/18432 (0.0597330729) | 300/18432 (0.0162760417) |
| 33–64 | 735/36864 (0.019938151) | 1752/36864 (0.0475260417) | 556/36864 (0.0150824653) |

Step155 uses count fractions c1/S2 and c4/S2, and opportunity-weighted log((c+.5)/o) regression at centres2.5,6.5,12.5,24.5. The fourth statistic is early/flat, where early=(c1/o1)/(sum(c2:c4)/sum(o2:o4)) and flat=(c4/o4)/(sum(c2:c3)/sum(o2:o3)). These differ from171’s rate-ratio fractions and bin-index regression; all are labelled separately. Published counts4/11/17/34/17 and opportunities144/144/288/576/1152 are constants only, not a read of Eye arrays or pair tables.

| Step155 marginal, published target | WH8 pilot central95; pooled | Full-WH2 pilot central95; pooled | TB3 pilot central95; pooled |
|---|---|---|---|
| count_fraction_early = 0.0606060606 | [0.0256410256,0.541666667]; 0.233229329 | [0.02,0.420289855]; 0.126403326 | [0.0256410256,0.533333333]; 0.278434941 |
| count_fraction_late = 0.515151515 | [0.120481928,0.757575758]; 0.311232449 | [0.0724637681,0.786885246]; 0.457796258 | [0.0985915493,0.625]; 0.272975432 |
| midpoint_log_rate_slope = 0.0104731084 | [-0.114903815,0.0508349828]; -0.0491619457 | [-0.142416566,0.0796839912]; -0.00793967349 | [-0.125421775,0.0201135014]; -0.0608455537 |
| early_over_flat_ratio = 0.495888678 | [0.205977011,22.054321]; 4.1552236 | [0.100574713,47.3666667]; 1.22658313 | [0.472334683,32.2222222]; 5.91848676 |

Inclusive inverse-empirical central95 endpoints were frozen at ranks1/32,4/125 and7/250. No interpolation or zero filling is used. Undefined/infinite values are reported and finite-only descriptive quantiles report their denominator; any missing or nonfinite packet makes that binding containment fail. counter.py’s undefined/infinity conventions are preserved (infinity serialized as a labelled string). There are no missing/infinite155 values here. No packet-v5 region is adopted, and171’s multinomial geometry does not enter any decision.

D66 remains descriptive. Its packet median is41.70129 WH8,30.10819 full-WH2 and54.50710 TB3; pooled-profile D66 is27.73363,4.43500 and41.28154 respectively. These are normalized profile geometry, not iid goodness-of-fit probabilities or a first-return hazard. All four155 **packet-distribution** containments can pass while WH8’s **pooled** fractions and slope are far from the published profile; they answer different questions.

The164 run definitions use maximal equal runs within lags1..64 after each first mismatch: Lmax, N4/N8 (numbers of maximal runs≥4/8), and RF (fraction of return positions in runs≥2). Missing opportunities break runs; no runs join across pairs. WH8 medians are2/0/0/.0906394, full-WH2 8/4/1/.4021277, TB3 2/0/0/.0710681. The64-tick Lmax maxima are4/27/5. The separately labelled171 whole-overlap maxima are5/31/5, with medians2/10/2; they can include lags beyond64. These saved synthetic summaries supply no run-rarity test, first-return hazard or Eye claim.

Validation passes on all96 fresh packets / **98,592 supplied synthetic characters**. Every packet is physically decoded by the scatter implementation before advancement; ranges, lengths, all36 openings, zero doubles, shared sources/base keys and identical WH handoff times are checked. The first eight complete groups (24 packets) are independently redetected and rescored before the pilot decision. The predetermined final16 records span all arms/languages and independently reproduce detector windows, six scalars, C6, all64 lags/opportunities, structure counts/statuses, D66, all155 marginals and both run conventions. Maximum numeric error is1.1937118e-12. Eight complete final-stage groups (24 packets) replay exact source/key/ciphertext/scalar/status/lag fields. All107 pins remain unchanged; six runtime IO traces contain no unpinned runtime/source read. These checks overlap by design and are not40 distinct independent packets. A final replay of all32 frozen groups reproduces all96 packet records byte-for-byte and every score/status field, with zero additional experimental credit; see [reproduction receipt](../results/wh2_sparse_handoff_20261029/REPRODUCTION.json). [Validation](../results/wh2_sparse_handoff_20261029/VALIDATION.json), [individual cases](../results/wh2_sparse_handoff_20261029/CASES.csv), [pilot tables and language splits](../results/wh2_sparse_handoff_20261029/PILOT.json).

Only one serial worker and numerical/Node pools1 were used. The idle controller waits for its single child; no agents or other-process intervention occurred. nice -n10 was attempted, denied by the sandbox, and continued at inherited priority without escalation. No helper remains. All writes/temp/cache/bulk are task-local under the repository; cross-clone public books/C6 code and the completed155 counter were read-only with bytecode disabled. No package installation, download, Eye array/pair table/cache, private fixture, historical answer, running173–177 output, game/save/login, contact, external research post, setting or power/event-log access occurred. No Eye fit, solver, recovery-gate credit, SIGNAL or Tier2 promotion follows. The98%-plus-proven-equivalence owner gate is untouched.

Shared IDEAS/README/AGENTS/map files and other pending files were not edited; no research-map build ran. Own pending rows are in [step180 handoff](pending/step180_IDEAS_ROWS.md). Bulk remains ignored with a size/SHA256 [manifest](../results/wh2_sparse_handoff_20261029/GENERATED_MANIFEST.json); [reproduction](../results/wh2_sparse_handoff_20261029/REPRODUCE.md) gives exact commands and dependencies. Staged diff/artifact-budget results are recorded in DELIVERY.json after staging.

NEXT: Audit the eight saved WH8/full-WH2 triangle-discordant trial groups at their accepted handoffs, without new draws or parameter changes. Requires new owner/orchestrator direction; not started here.
