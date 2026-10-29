No readable Eye plaintext appeared. C3 is another thin-edge synthetic compatibility pass: C3-16 repeats the full card-v2 plus S2 pass, but has only 1/256 corner hits and 0/256 triple-corner hits; C3-12 has 0/256 of either. Both receive the frozen **LIKE-m16** reading. This is not a family exclusion, an Eye key fit, a new independent cipher SIGNAL, or recovery-gate credit.

The owner/orchestrator start is **2026-10-29 11:50:58 UTC**, with a hard 10,800-second measured-awake cap including delivery. The never-sleeping Mac charges the maximum of UTC elapsed and monotonic elapsed plus setup; no power/event logs are used. [PROTOCOL.json](../results/c3_shape_replication_20261029/PROTOCOL.json) froze at 2026-10-29T11:54:39.941346+00:00 before any new plant, SHA-256 **152ca6b31e17423c88381a2e8c85dc33190fe0406b9b4f360b48a479dc7fc279**. Namespaces are 100,010,000 for pilots and 100,100,000 for main plants.

All historical components are imported unchanged: marathon9 C3 key/encoder/decoder and adjacent cycle-count mixture, step90 base-key factory, step76 `totalEye(trial,.6)`, all nine original public books from lane1, card-v2 scorer (SHA 151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb), iteration58 detector, S2 implementation, and step93 C6 code read from lane1. Card masks remove opening positions [24,24,24,5,9,5,20,20,20], leaving 876 positions. Only the permitted stored Eye card values, b=110.9041095890411, C6=32.5091324, S2=66/1,152 and drop-48=48/1,120 were accessed. No raw/cached Eye arrays were read or hashed.

**Saved-packet oracles and descriptive screen.** Four saved marathon9 C3 complete packet lines regenerate byte-for-byte, with every card field, six IEEE float hex values, and all S2 fields exact. Step93 C6 exactly matches its stored step96 computation on two saved step92 m16 packets. The historical packet/score files authenticate against their original manifests; no reference packet is redrawn. [ORACLES](../results/c3_shape_replication_20261029/ORACLES.json), [SAVED_SCREEN](../results/c3_shape_replication_20261029/SAVED_SCREEN.json).

| Saved law | n | C6 median | Corner | Triple corner |
| --- | ---: | ---: | ---: | ---: |
| C3 | 128 | 4.463470 | 0/128 | 0/128 |
| BR | 128 | 1.621005 | 0/128 | 0/128 |
| AT | 128 | 2.189498 | 0/128 | 0/128 |
| RG | 128 | 1.621005 | 0/128 | 0/128 |
| LC | 128 | -1.410959 | 3/128 | 1/128 |
| CH8 | 128 | -0.273973 | 0/128 | 0/128 |

This table is descriptive and has no verdict. Corner means b≥110.904109589 and S2≤66 in the same packet; triple corner additionally requires C6≥32.5091324. Saved arm-A step94 m12, step94 m16 and step92 m16 each have **0/256** corner hits (each CP95 [0,1.4306%]). Their b upper-tail counts are step94_m12: 15/256, step94_m16: 6/256, step92_m16: 9/256. The saved step96 receipts put m8 C6 at median 11.664384, central 95% [-10.127854,49.184932], Eye rank 232/256 (24≥Eye); m16 at median 2.378995, central 95% [-19.413242,28.529680], Eye rank 252/256 (4≥Eye). Thus the old C3 card/S2 pass never established the three-dimensional corner.

**Calibration and pilot.** All 256 saved step94 m12 keys regenerate with exact key/source hashes; two complete packet lines replay byte-exactly. Their 7296 letter actions displace 153331 points, mean **21.015762**. C3-12 mixes seven/eight disjoint 3-cycles (21/24 points), with eight-cycle probability 0.005254020467837073 before the historical billion-cell PRNG rounding. Size is held fixed during reader-legality rejection. C3-16 keeps marathon9’s exact mean 26.62280701754386 and eight/nine-cycle mixture. No output statistic is used for calibration. [CALIBRATION](../results/c3_shape_replication_20261029/CALIBRATION.json).

At 64 fresh packets per arm, C3-16 versus saved main 128 C3 gives two-sided KS b D=0.140625, p=0.35805840984143505; S2 D=0.148438, p=0.2954277934560625. Both exceed .01. Two-sided asymptotic Mann-Whitney S2(C3-12,C3-16), ties/continuity corrected, gives U=3371.000000, p=2.9171241873212035e-10 <.01. Both arms proceed. Pilot S2 medians are 145 and 103; all 128 packets round-trip exactly with zero doubles. [PILOT](../results/c3_shape_replication_20261029/PILOT.json).

**Main results.** Each arm has 256 fresh packets, 128 English/128 Finnish, all nine books; source draws are paired across arms. Every draw is retained. All scalar central95 intervals use inclusive inverse-ECDF ranks 7/250; each structure item requires 26/256, triangles require zero failures, and doubles kill. JOINT requires the full card and S2=66 containment. C6 is an additional frozen reading condition, not an item silently added to JOINT. [MAIN](../results/c3_shape_replication_20261029/MAIN.json).

| Arm | b≥Eye | S2 median [central95] | C6 median [central95] | Eye C6 rank (≤/256; ≥Eye) | Corner | Triple | JOINT | Frozen reading |
| --- | ---: | --- | --- | --- | ---: | ---: | --- | --- |
| C3-12 | 16/256 | 149 [78, 235] | 6.926941 [-13.159817, 34.593607] | 248/256; 8 | 0/256 | 0/256 | FAIL | LIKE-m16 |
| C3-16 | 8/256 | 104 [45, 181] | 2.000000 [-18.844749, 23.602740] | 255/256; 1 | 1/256 | 0/256 | PASS | LIKE-m16 |

Eye C6 is inside C3-12’s interval and outside C3-16’s. Eye rank means the number of plants ≤ the stored Eye value; the `ge` field reports the opposite tail. The JSON also records insertion brackets, which are empty integer intervals when the Eye lies between distinct observed values.

| Arm | Corner CP95 | Triple CP95 | b tail CP95 | Spearman(b,S2) | Spearman(C6,S2) | Actual mean displacement |
| --- | --- | --- | --- | ---: | ---: | ---: |
| C3-12 | [0.0000%, 1.4306%] | [0.0000%, 1.4306%] | [3.6143%, 9.9514%] | 0.187007 | 0.174733 | 21.016036 |
| C3-16 | [0.0099%, 2.1571%] | [0.0000%, 1.4306%] | [1.3586%, 6.0644%] | 0.025939 | 0.068194 | 26.629112 |

Two-sided Fisher exact comparisons of each fresh corner count with each of saved arm-A m12/m16 (step94) and m16 (step92) give p=1.0; these comparisons are descriptive. They provide no positive separation from those rare-corner references. The frozen readings are RESOLVES only at corner≥10, triple≥5, JOINT pass and C6 containment; LIKE-m16 at corner≤4; WEAK otherwise.

| Card-v2 scalar | C3-12 central95 | C3-16 central95 |
| --- | --- | --- |
| flatness | [94.995131, 187.612463] PASS | [92.570594, 180.015579] PASS |
| b | [63.719178, 116.778539] PASS | [58.792237, 111.472603] PASS |
| bc | [61.905245, 114.505051] PASS | [58.525547, 112.007449] PASS |
| T_b | [6661.205306, 7242.109573] PASS | [6629.805075, 7132.208766] PASS |
| T_bc | [6643.569132, 7336.836025] PASS | [6635.642202, 7205.855234] PASS |
| EW_b | [-0.169943, 0.247607] PASS | [-0.184820, 0.249669] PASS |

| Structure item | C3-12 hits/256 | C3-16 hits/256 | Required |
| --- | ---: | ---: | ---: |
| passages | 205 | 210 | 26 |
| extras | 211 | 216 | 26 |
| max_offsets | 208 | 216 | 26 |
| closures | 200 | 208 | 26 |
| noncommuting | 206 | 211 | 26 |
| triangle_agreements | 206 | 208 | 26 |

Both full cards pass, with no UNKNOWN structure decision or doubles. C3-12 fails JOINT solely on S2; C3-16 passes JOINT on a b tail of 8/256. The descriptive drop-48 result is C3-12 median 147 [75,233], FAIL; C3-16 median 101 [45,177], PASS. The old saved C3 drop-48 failure [51,185] does not replicate, illustrating the thin-tail sensitivity rather than rescuing the corner.

**Language and leave-one-book-out b tails.** These are descriptive subsets using ceil(.025n)/ceil(.975n) ranks. A flip compares subset b containment with the corresponding pooled b containment. [LOBO](../results/c3_shape_replication_20261029/LOBO.json).

| Arm | Subset | n | b upper tail | b central95 | b containment | Flips pooled b |
| --- | --- | ---: | ---: | --- | --- | --- |
| C3-12 | en | 128 | 6/128 | [64.098174, 112.609589] | PASS | descriptive language |
| C3-12 | fi | 128 | 10/128 | [63.719178, 116.778539] | PASS | descriptive language |
| C3-12 | omit 1342 | 214 | 13/214 | [63.719178, 116.778539] | PASS | no |
| C3-12 | omit 1400 | 213 | 13/213 | [63.719178, 116.589041] | PASS | no |
| C3-12 | omit 5186 | 213 | 16/213 | [63.719178, 117.726027] | PASS | no |
| C3-12 | omit 7000 | 235 | 13/235 | [63.719178, 116.589041] | PASS | no |
| C3-12 | omit 11940 | 234 | 13/234 | [63.529680, 116.778539] | PASS | no |
| C3-12 | omit 13691 | 234 | 13/234 | [63.719178, 117.726027] | PASS | no |
| C3-12 | omit 13920 | 235 | 16/235 | [63.529680, 117.726027] | PASS | no |
| C3-12 | omit 36190 | 235 | 16/235 | [63.529680, 117.726027] | PASS | no |
| C3-12 | omit 45046 | 235 | 15/235 | [64.098174, 117.726027] | PASS | no |
| C3-16 | en | 128 | 7/128 | [58.792237, 113.367580] | PASS | descriptive language |
| C3-16 | fi | 128 | 1/128 | [58.792237, 104.271689] | FAIL | descriptive language |
| C3-16 | omit 1342 | 214 | 7/214 | [58.034247, 112.609589] | PASS | no |
| C3-16 | omit 1400 | 213 | 8/213 | [58.792237, 112.609589] | PASS | no |
| C3-16 | omit 5186 | 213 | 2/213 | [58.792237, 104.271689] | FAIL | yes |
| C3-16 | omit 7000 | 235 | 7/235 | [58.792237, 111.472603] | PASS | no |
| C3-16 | omit 11940 | 234 | 8/234 | [58.792237, 112.609589] | PASS | no |
| C3-16 | omit 13691 | 234 | 8/234 | [58.034247, 112.609589] | PASS | no |
| C3-16 | omit 13920 | 235 | 8/235 | [58.034247, 112.609589] | PASS | no |
| C3-16 | omit 36190 | 235 | 8/235 | [58.034247, 112.609589] | PASS | no |
| C3-16 | omit 45046 | 235 | 8/235 | [58.792237, 112.609589] | PASS | no |

C3-12 has 0/9 LOBO b flips; C3-16 has 1/9, omitting English Kalevala pg5186. C3-16’s English b tail is 7/128 versus Finnish 1/128; only English retains b containment. Nine books are a finite pinned prior, not an unconditional source population. No extra book, alternate source arm, displaced-text arm, or new transposition-deck sweep is introduced.

**Validation and limits.** All 640 fresh packets (pilot 128/main 512), totaling 657,280 characters, pass supplied-key round trips, lengths/range/opening geometry and zero doubles. A separate physical-position Python decoder exactly recovers 16 random main packets per arm, 32 packets/32,864 characters. The same seeded-random 32 packets independently reproduce b by direct Pearson summation, C6 by pooled-minus-within-message deviation, and S2/drop48 by direct pair comparisons; maximum scalar difference is 1.4921397450962104e-13 <1e-9, and all S2 counts/opportunities are exact. Source pairing, 128/128 language balance, all 9 books per cohort and distinct key hashes are checked. All source/model/frozen pins remain unchanged. [VALIDATION](../results/c3_shape_replication_20261029/VALIDATION.json).

Validation completes at 314.989 measured-awake seconds; delivery continues under the same three-hour cap in [CLOCK.jsonl](../results/c3_shape_replication_20261029/CLOCK.jsonl). One controller plus one awaited single-thread worker is used, with numerical/UV pools 1; all helpers exit. Task/temp/cache/bulk writes remain in the owned lane3 task directory. No shared ledger/map/README/AGENTS, other pending file or other clone is edited. No private fixture, historical Eye answer, scratch search, game/saves/login/download/install, contact/external research post, other-process intervention, system/power settings or power/event logs are accessed. The owner 98%-plus-certified-equivalence recovery gate is unchanged and unattempted. [Bulk manifest](../results/c3_shape_replication_20261029/GENERATED_MANIFEST.json), [reproduction](../results/c3_shape_replication_20261029/REPRODUCE.md), [lane1 pending rows](pending/step100_IDEAS_ROWS.md).

NEXT: Derive and test action-word conditions for high cross-message covariance together with low post-divergence returns in C3 decks on fresh synthetic packets.
