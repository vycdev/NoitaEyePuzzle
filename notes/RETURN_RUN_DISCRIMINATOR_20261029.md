# Contiguous return runs and support size — 29 October 2026

**Verdict: NON-DISCRIMINATING under the frozen rule. No readable Eye text appeared or was sought.** None of the ten saved reference cohorts is RUN-EXCLUDED. The run statistic strongly separates TB3 from Q4, but the available cohort sizes cannot resolve a two-sided central98% exclusion after four-statistic Holm correction. Removing E1/W1 also removes the Eye's long-run extremity against TB3/TB6/141. These are finite, source-and-key-prior comparisons, not universal cipher-family acceptances or exclusions.

Owner/orchestrator step164, lane4, Tier1. Conservative UTC start **2026-10-29T15:17:41Z**, measured-awake cap12,600seconds. UTC elapsed is charged as awake on the owner-described never-sleeping Mac, with an anchored monotonic check. Every stage has a before/checkpoint entry in [CLOCK](../results/return_run_discriminator_20261029/CLOCK.jsonl). [Protocol](../results/return_run_discriminator_20261029/PROTOCOL.json) and its [SHA256](../results/return_run_discriminator_20261029/PROTOCOL.sha256) were written at15:19:47UTC, before any synthetic run statistic. Scientific analysis and independent validation finished at15:26:36UTC, **535.76 charged awake seconds**; reproduction and delivery remain inside the same cap.

## Frozen definitions and the table gate

The statistic family contains exactly **Lmax, N4, N8, RF**. Each pools all36 pairs, lags1..64 following the first mismatch, using step155's counter conventions. Lmax is the longest equal run; N4/N8 count maximal runs of length at least4/8; RF is the fraction of all return positions belonging to runs of length at least2. Maximality is within the64-lag window, missing opportunities break runs, and runs never join across pairs. RF is undefined with no returns, with its omission reported. The fixed E1/W1 deletion is also applied to every synthetic packet. S2 is the number of returns in lags1..32, recomputed after deletion.

The sole authorised Eye input was the already committed `results/lag_shape_redteam_20261029/EYE_PAIR_TABLE.json`, SHA256 `5a29e551a9808029ce9b2ada90524dbe289d8d70c25375d69c3de2cd696aa7a5`. No raw Eye file was opened, hashed or decoded. All36 pair identifiers, bin totals4/11/17/34/17 and opportunities144/144/288/576/1152 reconcile exactly. **Gate PASS.**

| Reading | Lmax | N4 | N8 | RF | Returns, lags1..64 | S2 |
|---|---:|---:|---:|---:|---:|---:|
| Full |13|2|1|26/83 = .3132530120|83|66|
| Without E1/W1 |3|0|0|9/64 = .140625|64|48|

Hand check: E1/W1 first mismatches at body index24. Lags1..3 are unequal,4..7 equal,8..11 unequal, **12..24 equal**, and25 unequal. Thus24−12+1=13; adding the24-position prefix and mismatch tick reconstructs `24=,4≠,4=,4≠,13=`. Its complete within-window runs are4..7,12..24,30,61. [Gate receipt](../results/return_run_discriminator_20261029/STAGE0.json).

The requested run features were chosen with knowledge of the historical13-run. Taking the maximum across pairs/windows corrects that particular selection within the frozen summary; it does not correct selection across the entire research history or prove common plaintext during the run.

## Binding pilot

First32 saved TB3 confirmation packets versus first32 saved noncontrol Q4 screen packets;99,999 label permutations of absolute centered pooled midrank sums, inclusive ties and add-one p. Seed164000001. Every statistic has **p=1/100000=.00001**, so the requested “at least one p<.01” gate passes. O3 fallback was not used; all four statistics remain in the family. These32 packets are reused in the saved census and are not a fresh validation cohort.

| Statistic | TB3 median | Q4 median | Permutation p |
|---|---:|---:|---:|
| Lmax |2|8|.00001|
| N4 |0|26.5|.00001|
| N8 |0|1|.00001|
| RF |.1056985294|.6559335721|.00001|

[Pilot](../results/return_run_discriminator_20261029/PILOT.json), [authenticated selections and input pins](../results/return_run_discriminator_20261029/INPUTS.json). TB3/TB6 use step121 confirmation;141 is its independent confirmation; O3/O1 use124 confirmation; Hb uses119 w1.6; TC uses126 level3; UR uses101 confirmation. Q4 has128 saved screen packets and TS4 has256 saved confirmation packets, both from unchanged step148. Stages and control arms are not pooled. **No Q4/TS4 regeneration was needed.**

## Inclusive ranks and corrected decisions

Each rank below is the **inclusive lower add-one rank**, `(1 + number synthetic ≤ Eye)/(n+1)`, in statistic order **Lmax,N4,N8,RF**. A lower rank of1 or a high inclusive rank is not itself a corrected rejection; upper ties are also counted. [All160 rows](../results/return_run_discriminator_20261029/rank_tables.csv) include both inclusive tails, two-sided p and corrections.

Unconditioned:

| Cohort | Full: Lmax, N4, N8, RF | Without E1/W1: Lmax, N4, N8, RF |
|---|---|---|
| TB3 |257/257,255/257,257/257,248/257|233/257,233/257,257/257,166/257|
| TB6 |257/257,255/257,257/257,242/257|234/257,234/257,257/257,156/257|
| 141 |257/257,256/257,257/257,247/257|228/257,228/257,257/257,174/257|
| O3 |257/257,257/257,257/257,256/257|256/257,256/257,256/257,252/257|
| O1 |257/257,257/257,257/257,256/257|257/257,257/257,257/257,248/257|
| UR |257/257,257/257,257/257,257/257|257/257,257/257,257/257,246/257|
| Hb |257/257,257/257,257/257,237/257|257/257,257/257,257/257,205/257|
| TC |257/257,218/257,257/257,162/257|174/257,174/257,256/257,51/257|
| Q4 |118/129,1/129,87/129,1/129|1/129,1/129,49/129,1/129|
| TS4 |257/257,257/257,257/257,256/257|254/257,254/257,257/257,239/257|

Restricted to S2 in[40,100], independently recomputed in each reading:

| Cohort | Full: Lmax, N4, N8, RF | Without E1/W1: Lmax, N4, N8, RF |
|---|---|---|
| TB3 |116/116,116/116,116/116,113/116|101/112,101/112,112/112,68/112|
| TB6 |68/68,67/68,68/68,66/68|52/60,52/60,60/60,30/60|
| 141 |106/106,105/106,106/106,101/106|80/99,80/99,99/99,61/99|
| O3 |18/18,18/18,18/18,17/18|16/17,16/17,16/17,15/17|
| O1 |12/12,12/12,12/12,11/12|11/11,11/11,11/11,10/11|
| UR |3/3,3/3,3/3,3/3|3/3,3/3,3/3,3/3|
| Hb |104/104,104/104,104/104,85/104|100/100,100/100,100/100,68/100|
| TC |107/107,99/107,107/107,90/107|92/122,92/122,122/122,42/122|
| Q4 |NA,NA,NA,NA (n0)|NA,NA,NA,NA (n0)|
| TS4 |9/9,9/9,9/9,9/9|8/8,8/8,8/8,5/8|

The two-sided p is twice the smaller inclusive add-one tail, capped at1. Holm correction covers the **four frozen statistics separately within each cohort, S2 mode and reading**. RUN-EXCLUDED requires corrected p≤.02 on at least one statistic in both readings in a common mode. The unconditioned minimum Holm p values, full/dropped, are TB3 .031128/1; TB6 .031128/1;141 .031128/1; O3 .031128/.093385; O1 .031128/.062257; UR .031128/.062257; Hb .031128/.529183; TC .031128/1; Q4 .062016/.062016; TS4 .031128/.404669. No conditioned comparison passes either. A global160-test Holm sensitivity gives p=1 throughout.

**RUN-EXCLUDED: none. Survivors: TB3, TB6,141, O3, O1, UR, Hb, TC, Q4, TS4.** “Survivor” means not rejected by this rule; Q4 has no S2-conditioned reference packets and substantially more short-run clustering than the Eye.

The finite-resolution limitation was frozen in advance. At n256, the minimum possible two-sided add-one p is2/257; Holm's first factor4 makes this **8/257=.031128>.02**. At n128 it is8/129=.062016. Even perfect separation cannot pass. At least399 reference packets would be needed to reach the first Holm cutoff under the inclusive≤.02 rule, before accounting for ties or conditioning. Thus the pilot demonstrates TB3/Q4 separation, not adequate power for the requested corrected Eye-tail decision. No tail extrapolation or extra draws were substituted. [Census verdict](../results/return_run_discriminator_20261029/CENSUS.json).

## Any-pair, any-window13-run frequency

This counts whether **some pair has some run≥13 within lags1..64**, rather than reusing the selected E1/W1 lags12..24 window. The unconditioned counts happen to be unchanged by deleting E1/W1 in every cohort.

| Cohort | Unconditioned, full and dropped | S2[40,100], full | S2[40,100], dropped |
|---|---:|---:|---:|
| TB3 |0/256 =0%|0/115|0/111|
| TB6 |0/256 =0%|0/67|0/59|
| 141 |0/256 =0%|0/105|0/98|
| O3 |1/256 =.390625%|1/17 =5.88235%|1/16 =6.25%|
| O1 |0/256 =0%|0/11|0/10|
| UR |0/256 =0%|0/2|0/2|
| Hb |0/256 =0%|0/103|0/99|
| TC |0/256 =0%|0/106|0/121|
| Q4 |15/128 =11.71875%|NA, n0|NA, n0|
| TS4 |0/256 =0%|0/8|0/7|

These are saved-cohort frequencies, not zero population probabilities. The full Eye's13-run is absent in all saved TB3/TB6/141 packets even after pair/window selection is included, but the E1/W1-dropped Eye has Lmax3 and all TB3/TB6/141 four-statistic Holm p values1. The robust deletion rule therefore also prevents exclusion independently of the full-reading tail resolution. [Rates](../results/return_run_discriminator_20261029/run13_rates.csv).

## Support size: conditional analytic reading

The frozen planted control passes first: **16/16 supplied single-transposition relative states** produce long runs, with longest runs164–378 across4096 shared emissions per pair. The common action is identity and the83 read sites are iid uniform, so equality is exactly avoidance of the two moved sites. Across65,536 emissions, equality .97572327 agrees with81/83=.97590361 (z=−.3011). Across5,040 independent disjoint13-blocks, all-equal frequency .72341270 agrees with(81/83)^13=.72826602 (z=−.7745). Every physical equality matches support avoidance, and support stays2. This tests the stated iid relaxation; an odd transposition is a supplied relative state, **not a legal TB3 single-fork plant**, whose relative permutation must be even. [Control](../results/return_run_discriminator_20261029/PLANTED_CONTROL.json).

For **independent global mixing with a shared reader**, a prespecified L-window has

`P(all L equal | k) = (1 − k/83)^L`.

Solving `(1 − k/83)^13 ≥ .05` gives real threshold17.08278321 and largest integer **k=17**: probability .05082249 at17 versus .04167335 at18. This is a probability criterion under that approximation, not a deterministic support bound, confidence interval or inferred Eye support. Common plaintext throughout the Eye run is also unproved. Fixed keyed actions, reader classes, repeated source letters and later differing letters can invalidate the iid product.

Every saved TB3 physical deck was reconstructed before emission; all262,912 synthetic characters re-encrypt exactly. The general identity `Delta(r(b))=r(a)` passes589,824 pair-position checks; the shared-reader support-avoidance identity passes259,080 shared-token checks. [Support summary](../results/return_run_discriminator_20261029/SUPPORT.json).

| TB3 support sampling point | n | k range | Median k | k≤17 |
|---|---:|---:|---:|---:|
| Immediately after first fork, every pair |9,216|34–54|45|0/9,216|
| Start of every maximal run≥4 |32|37–77|45.5|0/32|

The32 runs have lengths **22×4,9×5,1×7**. Thirty-one have identical plaintext throughout their observed run; one contains a differing plaintext tick. Seven touch the lag1 boundary; none touches lag64. The [per-run support table](../results/return_run_discriminator_20261029/support_table.csv) records k, support in the41-site reader region, every run's support range, source differences, clipping and exact path counts. [All first-fork supports](../results/return_run_discriminator_20261029/fork_support_table.csv), [histogram](../results/return_run_discriminator_20261029/support_histogram.csv).

The9,216 pair states share256 packet keys and are not independent draws. No pair-level population confidence interval is inferred from these counts.

Conditioning on already observing four equalities, the independent global approximation predicts continuation to8/13 with residual factors `(1−k/83)^4` / `(1−k/83)^9`. Across the32 observable run starts their means are .03946279 / .00093342, versus observed0/32 at both thresholds. Only5 starts have an entirely shared eight-tick source horizon, and **none has an entirely shared13-tick horizon**. These selected starts and changing future source schedules do not support an iid goodness-of-fit test. The proxies are descriptive, not an accepted TB3 run-length law. [Comparison table](../results/return_run_discriminator_20261029/support_run_law.csv).

### Exact path count and the first-moment limitation

For shared actions `U_q`, let `K_t=supp(Delta_t)`. Then `K_(t+1)=U_q^−1(K_t)`. For a fixed shared token path, transport each current reader back to the start: `P_0=id`, `P_(t+1)=P_t∘U_q`, visited site `P_t(r(q))`. If these readers visit h distinct start-sites, the exact number of uniformly oriented initial size-k support sets avoiding the entire path is

`binom(83−h,k) out of binom(83,k)`.

All31 shared observed runs have the integer numerator/denominator saved, and the actual saved support avoids every transported reader. Their uniform-orientation path probabilities range .00038909–.12494422. For example the first saved run has length5,k48,h5: **3,439,076,061,765,682,117,780 / 307,583,652,416,968,363,617,090 = .01118095**, compared with iid proxy .01333367. A separate exhaustive seven-site check verifies48 path/support counts over1,456 support paths. This integrates a uniform starting support orientation conditional on a fixed path; it is not the saved key's conditional prior after selecting a run.

For an iid shared source with probabilities pi, the exact fixed-key joint law instead sums over paths:

`sum_(q0,...,qL−1) prod_t pi(qt) * prod_t 1{r(qt) outside K_t}`,

with the support transformed along each path. With source memory, that state must also be retained. Step122's83-state first moment does not replace this killed subset/path process. When a plaintext pair differs, use `Delta_next=U_a^−1 Delta U_b`; support size need not stay constant and the shared-path count does not apply. **No exact population13-run probability for the quenched natural-source TB3 prior, or for an Eye key, is claimed.**

## Verification and delivery

An independent regex/string counter checks both readings on **all2,432 packets /34,048 statistic fields**, without importing155's counting implementation for that calculation. All160 rank-tail rows and40 Holm4 groups agree; scalar list-based reconstruction independently verifies all32 long-run supports and shared-path counts. The support bound is independently inverted with logarithms. Frozen inputs, protocol and sealed scientific code remain byte-identical. A complete serial replay reproduces11 scientific outputs byte-for-byte in9.22seconds, with no new experimental credit. [Validation](../results/return_run_discriminator_20261029/VALIDATION.json), [replay receipt](../results/return_run_discriminator_20261029/REPLAY_CHECK.json).

One serial worker and numerical pools1 were used. The `nice -n10` request was denied with `Operation not permitted`; the command continued at inherited priority, with no bypass or other-process action. Initial Python bytecode under this task's result directory was moved into its ignored generated directory; subsequent commands disable bytecode writes. Source clones were read-only. No helper remains. No package install, download, game/save/login, contact, external research post, power/event-log audit, system setting change, private fixture or scratch traversal occurred. No fitted key, decoding, recovery-gate credit, cipher SIGNAL or Tier2 promotion follows.

All new research files are task-owned. Shared IDEAS/README/AGENTS/map files and other pending handoffs were not edited; the map build was not run. [Pending lane1 rows](pending/step164_IDEAS_ROWS.md), [reproduction instructions](../results/return_run_discriminator_20261029/REPRODUCE.md), [bulk manifest](../results/return_run_discriminator_20261029/GENERATED_MANIFEST.json). The owner's98%-plus-certified-equivalence recovery gate and historical receipts are preserved.

`git diff --cached --check` and `python scripts/check_artifact_budget.py` pass. The largest newly staged results blob is241,202bytes, and all results together remain below0.4MiB; ignored generated data is not staged.

NEXT: Build a source-memory killed-support calculation for shared continuations under saved TB3 keys, separating fixed-key reader-path dependence from later plaintext edits. Requires new direction; not started here.
