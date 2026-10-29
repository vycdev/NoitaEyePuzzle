# T01 tracker follow-up — October 29, 2026

No readable Eye text appeared. The primary is **10/400 T01 versus 317–318/400 full XGAK**, one-sided Fisher **p≈1 under every remaining completion**. This is a conditional comparison under the unchanged manufactured source law, not key recovery or a cipher identification. The tracker has a proved conditional rotation law; **unconditional synchronization already fails in its tiny reductions**, and no unconditional 83-symbol bound is established. Stage 5 was not computed on the eyes because its frozen power pilot failed.

## Scope, clocks and frozen inputs

Owner/orchestrator Tier1, three-hour cap. Conservative start **2026-10-29 07:32:57.104605 UTC** includes 120 seconds charged before the first paired sample. Every stage/checkpoint uses `/Users/vycdev/eyeloop/venv/bin/python` and charges the greater of UTC elapsed and that interpreter's monotonic elapsed plus the initial charge. [Clock](../results/t01_tracker_followup_20261029/CLOCK.jsonl), [base](../results/t01_tracker_followup_20261029/CLOCK_BASE.json). Stage 1's already frozen native enumeration overlapped the independent Stage 2 pilot; this is disclosed in EXECUTION_SCOPE, not sequential completion claimed after the fact.

Isolated branch `codex/t01-tracker-followup-20261029`, launch e641296a. The main checkout supplies only the nine exact named/hash-pinned public books read-only. All plants reuse unchanged step76 `totalEye(.6)`, iteration58 detector, and length 8 lexical closure counter; English alphabet `ABCDEFGHIJKLMNOPQRSTUVWXYZ `, Finnish `ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ `, all 9 c1bodies, same resets/opening tree/forced30and35lags. No source replacement or parameter retuning. Stages1–4 use synthetic data only. The existing card and all-nine facts were historically exposed; no fresh target holdout is claimed.

[Initial protocol](../results/t01_tracker_followup_20261029/PROTOCOL.json), [feature freeze](../results/t01_tracker_followup_20261029/FEATURE_PROTOCOL.json), [paired-power supplement](../results/t01_tracker_followup_20261029/PAIRED_POWER_SUPPLEMENT.json). The paired supplement tightened the power gate before any Stage 3draw, after Stage 2 pilot inspection, without changing any encoder, source or threshold. The initial driver parse error was fixed before freezing or generating plants.

## Exact tracker and mechanism

Let N=83, V=8, a in 0..A-1, and space=A-1. Used key parameters are output permutation L, priority permutation P, injective pitches n[a], nonzero steps s[a] in 1..82 and initial phase h0. State is phase h, previous output y, time t, and voices (pitch p_i,age d_i,amplitude b_i). Initially h=h0,y=absent,t=0 and voice i=(n[i mod A],i,1).

Before emitting a, compute `E(x)=sum_i (b_i+1)*(41-min((x-p_i)mod83,(p_i-x)mod83))`. Sort x=0..82 by decreasing E, ties by P. Apply `L[(x+h)mod83]`, remove previous y, and emit entry a of the resulting order (83 entries on the first emission, 82 thereafter). Then increase every age, choose i=t mod8 for an ordinary letter or the oldest voice for space (lowest index tie), set voice i=(n[a],0,1+a mod7) for an ordinary letter or (n[space],0,0) for space, advance `h=(h+s[a])mod83`, set previous output to the emitted symbol, and increment t. Every message resets. Space still contributes weight1 to the energy: amplitude0 is not complete silence. Ordinary letters use cyclic replacement; only spaces use oldest-voice replacement.

**Conditional law, proved for arbitrary legal keys.** If two copies have equal voice states up to the cyclic voice renaming that aligns their clocks, phase difference delta, and previous outputs related by `sigma_delta(L[x])=L[(x+delta)mod83]`, then the same next letter gives outputs related by sigma_delta and preserves these conditions. Sorting is identical, phase addition commutes with this relabelling, and removing related previous symbols preserves the ranked bank. Distinct ages make oldest selection equivariant under the voice renaming. V consecutive ordinary letters overwrite every voice and align pitch/amplitude/age states; this alone does not align the previous outputs. Once one aligned emission occurs, the law persists for every common continuation, including spaces. Phase difference over a copied segment is the difference of the two keyed prefix sums; positional offset alone does not determine it.

These relabellings compose exactly: `sigma_c o sigma_a = sigma_(a+c)`. On an aligned timed triangle the prefix differences telescope, giving C o A=E. This is a conditional state relation; the detector's timed triangle is also a positional identity and supplies no independent proof of the tracker.

**Reduced counterexample to unconditional synchronization.** An independently implemented7-symbol,2-voice oracle finds two legal initial states differing only in previous output (absent versus0), both voices pitch0,ages0/1,clock0,phase0,step1,priority0. Reading `(space,0,0,0)` repeatedly gives an exact paired-state preperiod3 and period56. The repeating output cycles are incompatible with any fixed bijection. Therefore no eventual fixed relabelling exists for this pair. [Exact witness](../results/t01_tracker_followup_20261029/PERIODIC_WITNESS.json).

## Stage 1: exhaustive reduced cases

The explicitly reduced legal key family has fixed notes0/1, every common nonzero phase step, every cyclic priority order, and arbitrary common output labelling. Initial states include every binary pitch/amplitude configuration, every distinct age order, every cyclic clock position, every previous coordinate or reset, and every initial phase. Phase/output-label conjugacy removes redundant computation exactly; TINY_RESULTS gives both normalized and expanded phase-weighted distributions. This does not enumerate every full83-key or every 40-letter word.

Each of the 16 binary words of length 4 is repeated to produce 40 emissions. Synchronization is the earliest suffix admitting a fixed relabelling with at least 16 remaining observed outputs; unresolved tails after onset24 are censored. Both arbitrary bijections and cyclic shifts are measured separately. Their histograms coincide in every declared tiny case, a finite observation rather than a general theorem.

| N / voices | explicit reduced keys | normalized states/key | trajectories | phase-expanded censored pairs | latest observed onset |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7 / 2 | 42 | 128 | 86,016 | 6.418% | 6 |
| 11 / 2 | 110 | 192 | 337,920 | 3.991% | 6 |
| 13 / 3 | 156 | 2016 | 5,031,936 | 7.068% | 8 |

Total **5,455,872 trajectories**, **8,716,800 phase-covariance transitions**, **996,480 overwrite checks**, and **3,871 triangle identities**, no failed law/overwrite checks. Full onset histograms, pair denominators and restricted key/state definitions are in [TINY_RESULTS](../results/t01_tracker_followup_20261029/TINY_RESULTS.json) and TINY_PROTOCOL.

On 32 fresh full-size synthetic packets, **975/996** copied-segment pairs reach the predicted phase relabelling with 8 or more positions remaining; most onset8, observed finite onsets0–11. These correlated pairs are not996 independent packets. Only **5/219** whole detected passages are pure supplied-key cyclic maps; **5/66** exact-plaintext passages are pure over their entire detected span. The law explains washed-out tails, not every complete isomorph or the whole fingerprint. The unchanged source caps the planted motif at 30 positions; losing8leaves22, below the detector's24-position minimum. This suggests why shorter voice memory improves the structure rates, but is not a proof about every detected window or a new source experiment. [Mechanism receipt](../results/t01_tracker_followup_20261029/MECHANISM.json).

## Stage 2: pilot and ablations

Seven variants,32 paired plants each, plus 32shuffled controls. Frozen pilot is two-sided Fisher with **Bonferroni84=7variants x6items x2controls**, a conservative correction that includes the requested variant correction. Only a variant separating from T01 or shuffled on at least one item proceeds. Baseline T01,16 voices and fixed cyclic replacement with release retained stop at this pilot; their main ablations are not silently run. Baseline T01 remains independently eligible for the separately specified Stage 3/4comparison.

Structure order below is passages/extras/max offsets/closures/noncommutation/triangle. Main requires at least 13/128 for each, and zero triangle failures. Scalar/hard failures are also listed.

| Variant | pilot hits /32 | pilot | fresh main hits /128 | failed full-card items |
| --- | --- | --- | --- | --- |
| T_v2 | 26/27/26/26/17/26 | PASS | 87/92/83/86/59/83 | b |
| T_v4 | 17/18/16/17/8/16 | PASS | 62/72/58/64/41/58 | flatness, b |
| T01 | 7/10/4/7/6/5 | STOP | not run | pilot stopped this ablation |
| T_v16 | 0/0/0/0/0/0 | STOP | not run | pilot stopped this ablation |
| T_no_steal | 8/10/4/8/6/5 | STOP | not run | pilot stopped this ablation |
| T_no_amp | 8/12/4/10/4/6 | PASS | 27/37/13/29/11/14 | flatness, b, noncommuting |
| T_no_space | 11/14/8/11/7/6 | PASS | 23/33/10/25/11/18 | flatness, b, max_offsets, noncommuting |

Two and four voices retain all six sampled structure thresholds. No-amplitude misses noncommutation; no-space-release misses offset multiplicity and noncommutation. This does not establish population necessity: those misses are small counts, source-conditional and not fresh tests of a universal theorem. Oldest-space selection itself is unresolved because its pilot failed. Sixteen voices show no pilot structure hits but do not get a fresh main estimate. Definitions are exact in PROTOCOL; no-amplitude sets all energy weights1, while no-space treats space as an ordinary cyclic replacement with ordinary amplitude.

All variants have the same valid, non-sharp nominal used-parameter encoding upper bound `2log2(83!)+log2(83!/(83-A)!)+Alog2(82)+log2(83)`: **1171.074320 bits EN / 1207.490578 bits FI**. Voice count is fixed, and amplitudes/ages are deterministic, not extra key bits. Disabling deterministic amplitude or release does not add key bits; equivalences/unused priority entries can reduce the actual entropy. No recovered bit bound is inferred.

## Stage 3: confirmation power

64 fresh plants each T01/full/m8, balanced32EN/32FI and source-paired. Use observed success proportions as plug-in truth for exact independent-binomial power of the requested two-sided Fisher test at n400 per law and alpha .05/6. Also preserve paired dependence with 100000multinomial draws from the64observed paired outcomes; its99%Wilson lower bound must exceed.8 for the same qualifying item. No population power guarantee is inferred from a64-plant pilot.

| Item | T01 | full | independent power at 400 | paired power99%lower |
| --- | ---: | ---: | ---: | ---: |
| passages | 6/64 | 55/64 | 1 | 0.999934 |
| extras | 8/64 | 56/64 | 1 | 0.999934 |
| max_offsets | 5/64 | 57/64 | 1 | 0.999934 |
| closures | 7/64 | 53/64 | unknown | unknown |
| noncommuting | 4/64 | 55/64 | 1 | 0.999934 |
| triangle_agreements | 6/64 | 58/64 | 1 | 0.999934 |

Power gate **PASS**. One closure count capped, so that item has no pilot power estimate. The other five items justify Stage 4; roundoff in near-one exact power is at most about 4e-16. Independent Fisher rejection integration agrees with 441 direct scipy cells within 4.45e-16. [Power](../results/t01_tracker_followup_20261029/CONFIRMATION_POWER.json), [validation](../results/t01_tracker_followup_20261029/VALIDATION.json).

## Stage 4: paired400confirmation

400 fresh packets per law,200EN/200FI, identical source hashes within each four-law trial. No parameter changes after viewing outcomes. The primary is **10/400 T01 versus 317–318/400 full XGAK**, one-sided Fisher **p≈1 under every remaining completion**. The primary asks specifically whether T01 is higher; a large primary p does not establish equivalence. The requested Fisher test treats rates as independent binomials; paired discordances and their exact sign tests are reported descriptively because sources are paired.

Every scalar row below reports Eye value, empirical central95%, counts <=/>= Eye among400, and the inclusive two-sided add-one p corrected over the four laws for that item. Corrected attainable floor **8/401=0.019950125<.05**. Central95% card compatibility is separate from corrected rank significance. The six scalar items are separate reported families; no across-all-card omnibus significance is claimed.

| Law | item | Eye | central95% | <= / >= | corrected4 p | card compatible |
| --- | --- | ---: | --- | --- | ---: | --- |
| T01 | flatness | 155.447 | 84.0039–149.305 | 396/4 | 0.0997506 | no |
| full | flatness | 155.447 | 85.9435–156.093 | 389/11 | 0.239401 | yes |
| m8 | flatness | 155.447 | 106.31–214.767 | 221/179 | 1 | yes |
| G02 | flatness | 155.447 | 85.6203–151.891 | 392/8 | 0.179551 | no |
| T01 | b | 110.904 | 58.6027–105.409 | 397/3 | 0.0798005 | no |
| full | b | 110.904 | 55.5708–103.703 | 399/1 | 0.0399002 | no |
| m8 | b | 110.904 | 64.4772–125.116 | 334/66 | 1 | yes |
| G02 | b | 110.904 | 53.6758–103.135 | 396/4 | 0.0997506 | no |
| T01 | bc | 92.269 | 54.8822–106.003 | 335/65 | 1 | yes |
| full | bc | 92.269 | 54.8032–105.139 | 346/54 | 1 | yes |
| m8 | bc | 92.269 | 67.8069–132.311 | 204/196 | 1 | yes |
| G02 | bc | 92.269 | 55.3587–103.165 | 354/46 | 0.937656 | yes |
| T01 | T_b | 7116.51 | 6614.1–7461.91 | 338/62 | 1 | yes |
| full | T_b | 7116.51 | 6582.7–7038.01 | 396/4 | 0.0997506 | no |
| m8 | T_b | 7116.51 | 6724.01–7540.41 | 249/151 | 1 | yes |
| G02 | T_b | 7116.51 | 6582.7–7022.31 | 396/4 | 0.0997506 | no |
| T01 | T_bc | 6863.09 | 6616.71–7245.8 | 209/191 | 1 | yes |
| full | T_bc | 6863.09 | 6579.63–7048.27 | 284/116 | 1 | yes |
| m8 | T_bc | 6863.09 | 6712.5–7753.98 | 49/351 | 0.997506 | yes |
| G02 | T_bc | 6863.09 | 6598.4–7053.71 | 278/122 | 1 | yes |
| T01 | EW_b | 0.088 | -0.204021–0.217603 | 315/85 | 1 | yes |
| full | EW_b | 0.088 | -0.223729–0.205461 | 317/83 | 1 | yes |
| m8 | EW_b | 0.088 | -0.159407–0.28618 | 229/171 | 1 | yes |
| G02 | EW_b | 0.088 | -0.236042–0.200165 | 328/72 | 1 | yes |

The structure table gives numbers reaching the fixed Eye threshold; at least 40/400 is the card frequency rule. These thresholds are acceptance rules, not p-values against the Eye.

| Item | Eye threshold | T01 /400 | full /400 | m8 /400 | G02 /400 |
| --- | ---: | ---: | ---: | ---: | ---: |
| passages | 18 | 81 | 330 | 337 | 260 |
| extras | 13 | 101 | 340 | 340 | 291 |
| max_offsets | 4 | 42 | 345 | 337 | 200 |
| closures | 69 | 85 | 325 +1 unknown | 325 | 266 |
| noncommuting | 119 | 40 | 337 | 338 | 278 |
| triangle_agreements | 25 | 48 | 340 | 333 | 288 |
| all six jointly | all thresholds | 10 | 317–318 | 303 | 166 |

| Comparison | T01 hits | full hits | raw Fisher p | corrected6 p (primary unadjusted) | paired T-only/full-only | paired sign p, descriptive |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| passages | 81/400 | 330/400 | 4.80613e-74 | 2.88368e-73 | 7/256 | 2.20993e-66 |
| extras | 101/400 | 340/400 | 7.6082e-69 | 4.56492e-68 | 9/248 | 1.04799e-61 |
| max_offsets | 42/400 | 345/400 | 5.09042e-114 | 3.05425e-113 | 3/306 | 9.42993e-87 |
| closures | 85/400 | 325–326/400 | 4.27096e-69–1.76348e-68 | 2.56257e-68–1.05809e-67 | 7/247 | 4.54977e-64–8.85078e-64 |
| noncommuting | 40/400 | 337/400 | 1.97902e-109 | 1.18741e-108 | 4/301 | 1.09917e-83 |
| triangle_agreements | 48/400 | 340/400 | 7.95667e-105 | 4.774e-104 | 3/295 | 1.73226e-83 |
| joint | 10/400 | 317–318/400 | 1 | 1 | 2/309 | 1 |

All four confirmation cohorts have zero adjacent doubles in all 400 packets.

The unmodified exact counter can cap. Original null counts and statuses remain in CONFIRMATION and PACKET_STATISTICS; none becomes an invented exact count. As explicitly allowed by the initial protocol, a separate finite certificate establishes only >=69 when needed:69distinct legal elementary cycles, independently replayed with the same length 8/zero-offset/timed-intersection/lexical representative rules. The certificate code was pinned before Stage 4outcomes were examined, after a Stage 3cap was seen;32earlier packets match min(69,exact counter). Four of five capped confirmation packets get certificates; one full-XGAK threshold remains unknown. Every possible Boolean completion is propagated through the frozen Fisher/sign tests, so its uncertainty cannot be hidden by a chosen completion. See [certificates](../results/t01_tracker_followup_20261029/CLOSURE_CERTIFICATES.json) and [final comparison with p bounds](../results/t01_tracker_followup_20261029/CONFIRMATION_COMPARISON.json). Count/p ranges in the tables reflect this uncertainty; the primary p rounds to1 for both completions. Paired discordances show known outcomes only when one is unresolved.

## Stage 5: one frozen discriminant

Before any feature pilot or Eye access, freeze the exact definition and SHA256 of `t01_tracker_feature_20261029.py` and the unchanged detector. Remove the first8 aligned positions of every canonical detected passage; form its tail partial bijection. For each unordered map pair sharing any nonidentity arrow, count disagreements on their common domain. Sum these counts. Powers of a common83cycle sharing an arrow must coincide, motivating lower T01 values. Space behavior and incidental passages invalidate universal application, so a single-packet power gate is mandatory.

Fresh64 plants per T01/full/m8; planned fresh512 references per law,256EN/256FI, with three-law corrected two-sided rank floor6/513=0.011695906. The frozen power rule is the plug-in probability that an independent T01 packet rejects the full reference at corrected5%, integrating binomial reference-count variation exactly over the64-plant empirical distributions. **Power=2.91227e-11**, reverse direction=0.829416; required ≥ .8. The descriptive two-sample Mann–Whitney p=1.67687e-20 does not substitute for packet-level power.

**NOT_COMPUTED**: Frozen packet-level power pilot below80%; no Eye input read or new Eye value computed. No fresh512-reference cohort, no raw Eye read/hash and no new Eye statistic were computed. The guarded target adapter was never invoked. [Power distributions](../results/t01_tracker_followup_20261029/FEATURE_POWER.json), [result](../results/t01_tracker_followup_20261029/FEATURE_RESULT.json). Failure to separate does not prove the families equivalent.

## Verification, limits and delivery

2,720 scored supplied-key packet roundtrips plus 32mechanism packets; every production T01 packet additionally matches the historical codec; zero unshuffled adjacent doubles. 7 exact-counter caps across the scored cohorts remain explicitly recorded. Every packet's native and JS passage counts agree; all four laws share exact source hashes by trial. Three hand feature oracles pass. Historical sampler/detector/encoder/counter/card and AGENTS bytes match launch; all nine public source pins match. No unknown-key inference, Eye plaintext recovery, owner-gate credit, new cipher SIGNAL or Tier2promotion.

No private fixture or historical plaintext answer was read, hashed or searched. No scratch traversal, game/saves/login, network source fetch, installation, contact, external research post, other-process intervention, persistent settings, power/event-log access or AGENTS growth occurred. Retained task outputs and all driver-controlled temp/cache writes stay repository-local. One direct tiny clang compilation omitted an explicit TMPDIR override; its compiler-internal transient-file location was not audited. Later builds and subprocesses use the repository-local environment. This limited temp-scope uncertainty is not omitted.

At most the tiny native process plus one sequential controller/compute child overlapped; numerical and Node pools are1, no busy-waiting or subagents, all owned helpers awaited. [Source audit](../results/t01_tracker_followup_20261029/SOURCE_AUDIT.json), [bulk manifest](../results/t01_tracker_followup_20261029/GENERATED_MANIFEST.json), [reproduction](../results/t01_tracker_followup_20261029/REPRODUCE.md). Pending idea rows are folded/deleted, the five-sentence daily ledger is updated, and the existing fingerprint map node is updated. Map build/test, staged artifact check and delivery clock are recorded in CHECKS and Git history.

NEXT: Compare the two-voice tracker and full XGAK across frozen copy-length and spacing doses on fresh paired synthetic packets.
