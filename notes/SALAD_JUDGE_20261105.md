# Salad readability judge — step 1042, November 5, 2026

**LOW_POWER for English; FI_UNRESOLVED for Finnish. No judge is adopted.** No Eye ciphertext was opened, hashed or fitted. Readable material is confined to known synthetic/public-book controls and their retained recoveries; there is no new puzzle decryption.

The twelve frozen English pilot configurations all fail the declared salad limit. The selected diagnostic rule retains 30/32 real 1027-character controls but also accepts 14/32 word-bigram and 13/32 word-trigram salads. The selected Finnish rule retains 10/32 real controls and accepts 2/32 of each word-Markov class. The mandatory pilot stop rule therefore prevents all heldout candidate generation/scoring in both arms.

The requested entrypoint is [sj1042_judge.py](../scripts/sj1042_judge.py). It returns `status=LOW_POWER`, `certification_eligible=false`, `accepted=null`, and `null_clause_pass=null`. A caller must require certification eligibility; an unvalidated result cannot discharge the owner gate’s null clause. No owner gate, shared decoder, ledger, map or AGENTS rule was changed.

## Sources, scope and timing

Start 00:51:48 UTC. Stage 0 completed 01:02:07; Stage 1 completed 01:05:38; both Stage 2 freezes completed by 01:12:17; Stage 3 stop receipts at 01:13:35; retained Stage 4 finished 01:25:30. The report is written at 01:39:41 UTC, after 47.89 awake minutes. A conservative two-worker bound charges 95.78 machine minutes including all closeout, below 200. Intermediate clocks used a one-worker column; the explicit final 2×elapsed bound supersedes it and covers brief overlap in read-only CLI checks. Numerical training and beam phases use one single-thread worker.

Freshness uses the corrected 1035 protected-prefix filter before Git filename discovery. It covers 29,565 tracked metadata files across lane clones (3,126 unique blobs), every requested step 1004 and 1006–1041 including available commit b55e4a62d, used/reserved ID fields and a refreshed pushed-origin delta. The supplemental field audit adds 596 conservative IDs to 1,945 initial exclusions, and the selected-ID replay finds zero book-context collisions. Raw/normalized source hashes are also checked. Working copies may contain newer tracked reservations than their recorded HEADs; these are conservatively excluded as well.

The 20 chosen books split into 5 calibration and 5 test books per language, with no selected ID/hash collision. Within each calibration book, first 60% trains the word/tag/association model, next 20% supplies contrast references, last 20% supplies pilot windows and threshold calibration. Test books are downloaded/normalized/sealed but never judge-scored. This pilot uses held-out portions of calibration books; it is not book-disjoint validation. The ten test books remain reserved and unused for judge evaluation.

| Alphabet | Role | Register | Gutenberg book | Title |
|---|---|---|---:|---|
| A27 | calibration | narrative | [79092](https://www.gutenberg.org/cache/epub/79092/pg79092.txt) | The lavender dragon |
| A27 | calibration | dialogue | [79091](https://www.gutenberg.org/cache/epub/79091/pg79091.txt) | Picture plays |
| A27 | calibration | instructions | [53139](https://www.gutenberg.org/cache/epub/53139/pg53139.txt) | Maxims and Instructions for the Boiler Room Useful to Engineers, Firemen & Mechanics; Relating to Steam Generators, Pumps, Appliances, Steam Heating, Practical Plumbing, etc. |
| A27 | calibration | poetry | [79344](https://www.gutenberg.org/cache/epub/79344/pg79344.txt) | The eternal laughter, and other poems |
| A27 | calibration | aphorisms | [74916](https://www.gutenberg.org/cache/epub/74916/pg74916.txt) | Weather proverbs |
| A27 | heldout | narrative | [79160](https://www.gutenberg.org/cache/epub/79160/pg79160.txt) | The man in the dark |
| A27 | heldout | dialogue | [79825](https://www.gutenberg.org/cache/epub/79825/pg79825.txt) | The idealists |
| A27 | heldout | instructions | [71395](https://www.gutenberg.org/cache/epub/71395/pg71395.txt) | A guide to modern cookery |
| A27 | heldout | poetry | [79380](https://www.gutenberg.org/cache/epub/79380/pg79380.txt) | Collected poems of Alice Meynell |
| A27 | heldout | aphorisms | [73661](https://www.gutenberg.org/cache/epub/73661/pg73661.txt) | Maxims and counsels of St. Francis de Sales for every day of the year |
| A30 | calibration | narrative | [78863](https://www.gutenberg.org/cache/epub/78863/pg78863.txt) | Valitut kertomukset |
| A30 | calibration | dialogue | [78868](https://www.gutenberg.org/cache/epub/78868/pg78868.txt) | Pikku Suometar |
| A30 | calibration | instructions | [75715](https://www.gutenberg.org/cache/epub/75715/pg75715.txt) | Kaunolukemisen opas |
| A30 | calibration | poetry | [78271](https://www.gutenberg.org/cache/epub/78271/pg78271.txt) | Sonetteja |
| A30 | calibration | aphorisms | [20021](https://www.gutenberg.org/cache/epub/20021/pg20021.txt) | Suomalaisia sananlaskuja |
| A30 | heldout | narrative | [78867](https://www.gutenberg.org/cache/epub/78867/pg78867.txt) | Suokukka |
| A30 | heldout | dialogue | [78042](https://www.gutenberg.org/cache/epub/78042/pg78042.txt) | Ihmisvihaaja |
| A30 | heldout | instructions | [76326](https://www.gutenberg.org/cache/epub/76326/pg76326.txt) | Onkikalastuksen opas |
| A30 | heldout | poetry | [77381](https://www.gutenberg.org/cache/epub/77381/pg77381.txt) | Lauluja rakkaudesta |
| A30 | heldout | aphorisms | [26179](https://www.gutenberg.org/cache/epub/26179/pg26179.txt) | Filosofiset mietelmät |

## Frozen classes and judge design

Class definitions, seeds, lengths, model/binary pins and success rules were frozen and pushed before new judge design. A27=`abcdefghijklmnopqrstuvwxyz SPACE`; A30=`abcdefghijklmnopqrstuvwxyzäöå SPACE`. Normalize NFC/lowercase, replace every nonalphabet run by one space, collapse spaces; preserve repeated letters. Length includes spaces. Primary synthetic candidates are single bodies of110, 300 or 1,027 characters, with complete-word starts and potentially clipped final words. No punctuation, book sentence markers, register label, or word repair is supplied to the judge.

P is a contiguous real-book window. S1 shuffles its internal complete words while preserving edge fragments. S2 / S3 use empirical word bigram/trigram chains, half from the same source-book phase and half from the pinned decoder-training books, with ordinary backoff and no forced corruption. S4 samples the exact 1013 character-order 5 table. S5 beam-maximizes that same table under fixed random per-position letter sets (K=8,16,A−1,A; beam 64/128); P1 uses the identical table, and its 6×depth term is constant at fixed length. These restrictions approximate local legality pruning and are not a full wrong-key decoder. S6 evenly mixes sorted/shuffled word lists, spelled numerals and repeated table cells. S7 permutes contiguous original sentence units and is report-only readable.

V5 learns five-word and seven-tag interpolated models, content associations at distances 3–15 words, and recurrence at distances 4–100, only from calibration training portions. Function-word identities and two-letter suffix tags are fixed; features include long-context gains/increments, associations, repetition/order, lexical coverage and diversity. These are grammar/coherence proxies, not a semantic parser.

At each length, features are centered/scaled against 32 S4 +32 S5 reference emissions. A class-balanced L2 logistic contrast is fitted on separate reference P versus S1 – S6 ; twelve predeclared combinations use three feature families and L2 =.001,.01,.1,1. Pilot thresholds retain the third-lowest P score and require exceeding the third-highest decoder-reference score (empirical tail rank≤3/65), plus≥8 closed tokens. The selected rule is the full linear feature family with L2 =.1 in both languages. These empirical ranks are not calibrated semantic p-values. Pilot thresholds are fitted on calibration data, so the pilot rates are optimistic calibration rates.

Pilot eligibility at 1027 is P≥30/32 and every S1 – S6 ≤1/32; zero of twelve configurations pass in either language. A passing arm would next require, on separate test books, P≥95%overall and in each register and≥99%rejection for each S1 – S6 . No such heldout claim is made.

## Acceptance and rejection counts

All cells below are accepted/32. S7 counts as readable and is not a negative. Rejection rate for a salad class is 1−acceptance. The full Wilson intervals follow in the appendix and JSON receipts.

| Arm/rule | Length | P | S1 | S2 | S3 | S4 | S5 | S6 | S7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A27 v3 | 110 | 23 | 10 | 29 | 28 | 19 | 13 | 10 | 27 |
| A27 v3 | 300 | 29 | 5 | 32 | 28 | 19 | 13 | 8 | 29 |
| A27 v3 | 1027 | 27 | 2 | 11 | 9 | 0 | 8 | 0 | 24 |
| A27 v5 | 110 | 23 | 8 | 22 | 16 | 2 | 6 | 8 | 30 |
| A27 v5 | 300 | 26 | 0 | 16 | 19 | 0 | 4 | 4 | 32 |
| A27 v5 | 1027 | 30 | 0 | 14 | 13 | 0 | 1 | 0 | 26 |
| A30 v3 | 110 | 26 | 23 | 29 | 26 | 25 | 13 | 14 | 30 |
| A30 v3 | 300 | 31 | 26 | 32 | 30 | 30 | 14 | 15 | 32 |
| A30 v3 | 1027 | 3 | 2 | 1 | 1 | 0 | 6 | 1 | 5 |
| A30 v5 | 110 | 13 | 1 | 9 | 6 | 0 | 0 | 3 | 25 |
| A30 v5 | 300 | 15 | 1 | 4 | 7 | 0 | 0 | 0 | 26 |
| A30 v5 | 1027 | 10 | 0 | 2 | 2 | 0 | 0 | 0 | 27 |

V3 is the literal 917 rule in both alphabets, not an adopted Finnish 929 rule. Its original thresholds were frozen for nine bodies totaling 1027 characters; single-body and short-length transfer here is descriptive. This new anatomy does not replace the historical 512/512 word-Markov acceptance finding.

## Heldout stop and retained decoder wiring

Both `HELDOUT_A27_1042.json` and `HELDOUT_A30_1042.json` say `NOT_RUN_BY_PILOT_STOP_RULE`: zero heldout packets generated and zero heldout judge scores. The exact blocker is the owner-specified failed-pilot stop rule, not missing data/code, a timeout, or an unavailable helper. The implementation for frozen heldout validation is included but barred by those failed freezes.

Read-only retained checks preserve nine-body framing and physically replay every complete emitted key against its synthetic packet; all 14 re-encrypt exactly. No evaluator-answer file, Eye packet or decoder menu is needed. Forty wrong/null calls emit zero complete texts, so they provide zero complete negative-text trials for this judge.

| Decoder | Alphabet | Known recoveries | Diagnostic passes | Diagnostic disagreements |
|---|---|---:|---:|---:|
| 1019 | A27 | 4 | 0 | 4 |
| 1019 | A30 | 3 | 0 | 3 |
| 1031 | A27 | 3 | 0 | 3 |
| 1037 | A27 | 4 | 1 | 3 |

Every full-text disagreement is listed here; each is a known recovery rejected by the diagnostic rule:

- `1031:gate_positive1:0` (A27, contrast-0.01301889).
- `1031:gate_positive2:0` (A27, contrast-0.59049213).
- `1031:gate_positive3:0` (A27, contrast-0.11504952).
- `1037:gate_positive1:0` (A27, contrast-0.56390522).
- `1037:gate_positive2:0` (A27, contrast0.04203299).
- `1037:gate_positive3:0` (A27, contrast-1.00400347).
- `1019:gate_A27_p0_plant_anneal:0` (A27, contrast-0.68921264).
- `1019:gate_A27_p1_plant_anneal:0` (A27, contrast-0.92350067).
- `1019:gate_A27_p2_plant_anneal:0` (A27, contrast-0.59419114).
- `1019:gate_A27_p3_plant_anneal:0` (A27, contrast0.39504994).
- `1019:gate_A30_p0_plant_anneal:0` (A30, contrast-0.15383389).
- `1019:gate_A30_p1_plant_lds:0` (A30, contrast0.10844259).
- `1019:gate_A30_p3_plant_anneal:0` (A30, contrast-0.04647073).

All unique states in every retained 1025 pilot-null and 1029 armBnull frontier are scored, across all recorded waves. LDS visit traces are not beam emissions and are excluded. These partial prefixes are outside the 1027-character acceptance target.

| Step/call | A | Prefix states | Diagnostic accepted | Character range |
|---|---:|---:|---:|---|
| 1025/pilot_0_null_grow | 27 | 17,140 | 0 | 9–27 |
| 1025/pilot_1_null_grow | 27 | 17,140 | 0 | 9–27 |
| 1025/pilot_2_null_grow | 30 | 9,122 | 0 | 9–21 |
| 1025/pilot_3_null_grow | 30 | 9,122 | 0 | 9–21 |
| 1029/arm_B_0_null | 27 | 426,248 | 357,241 | 9–148 |
| 1029/arm_B_1_null | 27 | 470,358 | 176,551 | 9–176 |
| 1029/arm_B_2_null | 30 | 539,177 | 141,702 | 9–187 |
| 1029/arm_B_3_null | 30 | 379,652 | 181,626 | 9–129 |

Total 1,867,959 partial null states; 857,120 diagnostic accepts. All individual decisions, including every positive diagnostic on a null prefix, are in the sealed ignored score stream pinned by `RETAINED1042.json` and the generated manifest. These correlated partial states are not independent readability trials, full messages, certified readable nulls, or gate credit. There is no missing retained input.

## Failure anatomy and limits

All English S2 / S3 accepts are from the same calibration books:14/16 and 13/16; decoder-book variants are 0/16 and 0/16. Their longest copied source runs are at most 92 and 269 characters, so long literal copying does not explain away the English failure. This points to source/style recognition rather than adequate prose coherence. Finnish source-book S3 has 11/16 windows with a≥half-length literal run and one exact 1027-character source window; the class can contain real prose and should not be equated automatically with unreadability. These observations are posthoc and do not change labels or frozen rates.

A posthoc reset-only check splits the existing 1027 pilot strings into 98,102,117,101,136,123,118,119,113 characters without changing a character or refitting. English v5 P becomes 31/32 but S2 / S3 become 15/32 each; Finnish P becomes 13/32 and S2 / S3 become 4/32 each. Thus resets alone do not repair the failure. Retained sources also have normalization/seam differences:1037 collapses repeated characters, while 1019 filters away nonalphabet characters rather than replacing all punctuation/newlines by spaces. No spelling/spacing repair was applied to retained outputs. Corpus/register and exact decoder normalization/framing transfer remain unvalidated.

This is failure of a finite, calibration-only feature family under these sources and adversaries. It is not an exclusion of all readability methods, a cipher-family result, or a new recovery gate. No 1040 new prior was used.

## Reproduction, independent checks and frozen hashes

Independent scalar recount passes 1,871,045 baseline/selected/retained decisions; the separate balanced-loss grid replay passes 18,432 decisions across 24 configurations, for 1,889,477 total. Maximum selected scalar-score discrepancy is 1.78e-15 ; exact-threshold Float 64 boundary rows are preserved. Legacy reference equations agree on 72 cases. All 768 generator log scores agree with an independent decoder-table sum within printed-score rounding, and 8 finite seed replays match. Both compressed judge models rebuild byte-for-byte in a new ignored directory. Posthoc class counts and the operational CLI’s unknown/null behavior are also recounted/checked.

Bulk corpora, models, numerical arrays, compiler output and per-text scores remain ignored. `GENERATED_MANIFEST1042.json` records every size/hash and the original command order; `sj1042_regenerate.py` rebuilds only frozen judge assets in a separate ignored directory. The runtime entrypoint can read its pinned model asset from this lane without retraining.

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/sj1042_judge.py --alphabet 27 --input candidate.json
```

Input is an exact lowercase A27/A30 string, list of body strings, or `{"text": [...]}`; no punctuation stripping, word repair, or candidate fitting occurs in the entrypoint. Current results are diagnostic only; `accepted` and `null_clause_pass` are null.

| Frozen artifact | SHA256 |
|---|---|
| `results/small_key_longjob_20261102/READABILITY_V3.md` | `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69` |
| `results/finnish_readability_v4_20261102/DESIGN_V4.md` | `66edf1027005bc907d74528b173c5a854237d59acf0975b60f2dda8b2d6e07dd` |
| `results/salad_judge_1042_20261105/CLASSES_FREEZE1042.json` | `c6b6de2175192358a29eaffd4546a4e63edb704216b4d596a246c882a982b4f4` |
| `results/salad_judge_1042_20261105/DESIGN1042.json` | `fc26e0858b81976595e407ac6745045404490398383ff4cb696cac50ee39b28c` |
| `scripts/sj1042_judge.py` | `d35694b341721c86d44b30e0d93f534397327470451bff359ff1ca204f47bf20` |
| `results/salad_judge_1042_20261105/FREEZE_A27_1042.json` | `96bc1ea64c9a4168f63958d915959841497364d2e26c8b28cc90cc89e6806da0` |
| `results/salad_judge_1042_20261105/FREEZE_A30_1042.json` | `4d22b2543316f9f31b8cde5f80d77c421dd1f34ffa85a46329f6a385c86280cc` |

Checkpoint commits before final closeout:

- `8317dfd40a68ad4910c06e318ff2ae0894b27cbd step1042 closeout recount readability failures and preserve unscored test books`
- `27654cb5158c2dc4596e37a19ce8efe9b1e1d8b9 step1042 stage4 audit retained puzzle decoder emissions without adoption`
- `f2e26d9744446e725e37962e619428eec8d04922 step1042 stage3 preserve heldout books under failed-pilot stop rule`
- `c236ea10bacab3256594893b91f373ebd4f22d0c step1042 stage2 freeze failed long-context readability pilots`
- `f8cbc0430c82566487e64e8f256fff18958b13a9 step1042 stage1 replay v3 on frozen decoder-shaped salad classes`
- `580c654b21092c55ac42e499042a9f565287d122 step1042 freeze salad classes before new judge design`
- `dfca4e2630c928183da5dd97a9d5b1ad80724763 step1042 stage0 pin readability sources and reserve fresh books`

Scope corrections: the initial helper filename inventory exposed an unrelated historical helper with the generic protected alias in its filename; no content/hash/execution followed. A later step-number filename glob also matched the date20261029and listed unrelated committed filenames; no such data was opened or hashed, and exact known paths replaced that discovery. The active protected job namespace was excluded before Git listing and was never read/hashed/written/signaled. No private fixture, game, save, login, settings/power/event-log access, other-process intervention, other-clone write, or shared-ledger/map edit occurred. These corrections are preserved in `SCOPE1042.json`.

## Wilson appendix

Intervals are nominal 95%Wilson intervals per synthetic draw, as requested. They are descriptive: windows overlap and each register has only one book per arm, so they do not establish population-wide register coverage. Rejection intervals are complements of acceptance intervals.

### A27 v3

| Length | Class | Accepted/n | Acceptance, Wilson95% | Rejection, Wilson95% |
|---:|---|---:|---|---|
| 110 | P | 23/32 | 71.88%; 54.63–84.44% | 28.12%; 15.56–45.37% |
| 110 | S1 | 10/32 | 31.25%; 17.95–48.57% | 68.75%; 51.43–82.05% |
| 110 | S2 | 29/32 | 90.62%; 75.78–96.76% | 9.38%; 3.24–24.22% |
| 110 | S3 | 28/32 | 87.50%; 71.93–95.03% | 12.50%; 4.97–28.07% |
| 110 | S4 | 19/32 | 59.38%; 42.26–74.48% | 40.62%; 25.52–57.74% |
| 110 | S5 | 13/32 | 40.62%; 25.52–57.74% | 59.38%; 42.26–74.48% |
| 110 | S6 | 10/32 | 31.25%; 17.95–48.57% | 68.75%; 51.43–82.05% |
| 110 | S7 | 27/32 | 84.38%; 68.25–93.14% | 15.62%; 6.86–31.75% |
| 300 | P | 29/32 | 90.62%; 75.78–96.76% | 9.38%; 3.24–24.22% |
| 300 | S1 | 5/32 | 15.62%; 6.86–31.75% | 84.38%; 68.25–93.14% |
| 300 | S2 | 32/32 | 100.00%; 89.28–100.00% | 0.00%; 0.00–10.72% |
| 300 | S3 | 28/32 | 87.50%; 71.93–95.03% | 12.50%; 4.97–28.07% |
| 300 | S4 | 19/32 | 59.38%; 42.26–74.48% | 40.62%; 25.52–57.74% |
| 300 | S5 | 13/32 | 40.62%; 25.52–57.74% | 59.38%; 42.26–74.48% |
| 300 | S6 | 8/32 | 25.00%; 13.25–42.11% | 75.00%; 57.89–86.75% |
| 300 | S7 | 29/32 | 90.62%; 75.78–96.76% | 9.38%; 3.24–24.22% |
| 1027 | P | 27/32 | 84.38%; 68.25–93.14% | 15.62%; 6.86–31.75% |
| 1027 | S1 | 2/32 | 6.25%; 1.73–20.15% | 93.75%; 79.85–98.27% |
| 1027 | S2 | 11/32 | 34.38%; 20.41–51.69% | 65.62%; 48.31–79.59% |
| 1027 | S3 | 9/32 | 28.12%; 15.56–45.37% | 71.88%; 54.63–84.44% |
| 1027 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S5 | 8/32 | 25.00%; 13.25–42.11% | 75.00%; 57.89–86.75% |
| 1027 | S6 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S7 | 24/32 | 75.00%; 57.89–86.75% | 25.00%; 13.25–42.11% |

### A27 v5

| Length | Class | Accepted/n | Acceptance, Wilson95% | Rejection, Wilson95% |
|---:|---|---:|---|---|
| 110 | P | 23/32 | 71.88%; 54.63–84.44% | 28.12%; 15.56–45.37% |
| 110 | S1 | 8/32 | 25.00%; 13.25–42.11% | 75.00%; 57.89–86.75% |
| 110 | S2 | 22/32 | 68.75%; 51.43–82.05% | 31.25%; 17.95–48.57% |
| 110 | S3 | 16/32 | 50.00%; 33.63–66.37% | 50.00%; 33.63–66.37% |
| 110 | S4 | 2/32 | 6.25%; 1.73–20.15% | 93.75%; 79.85–98.27% |
| 110 | S5 | 6/32 | 18.75%; 8.89–35.31% | 81.25%; 64.69–91.11% |
| 110 | S6 | 8/32 | 25.00%; 13.25–42.11% | 75.00%; 57.89–86.75% |
| 110 | S7 | 30/32 | 93.75%; 79.85–98.27% | 6.25%; 1.73–20.15% |
| 300 | P | 26/32 | 81.25%; 64.69–91.11% | 18.75%; 8.89–35.31% |
| 300 | S1 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 300 | S2 | 16/32 | 50.00%; 33.63–66.37% | 50.00%; 33.63–66.37% |
| 300 | S3 | 19/32 | 59.38%; 42.26–74.48% | 40.62%; 25.52–57.74% |
| 300 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 300 | S5 | 4/32 | 12.50%; 4.97–28.07% | 87.50%; 71.93–95.03% |
| 300 | S6 | 4/32 | 12.50%; 4.97–28.07% | 87.50%; 71.93–95.03% |
| 300 | S7 | 32/32 | 100.00%; 89.28–100.00% | 0.00%; 0.00–10.72% |
| 1027 | P | 30/32 | 93.75%; 79.85–98.27% | 6.25%; 1.73–20.15% |
| 1027 | S1 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S2 | 14/32 | 43.75%; 28.17–60.67% | 56.25%; 39.33–71.83% |
| 1027 | S3 | 13/32 | 40.62%; 25.52–57.74% | 59.38%; 42.26–74.48% |
| 1027 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S5 | 1/32 | 3.12%; 0.55–15.74% | 96.88%; 84.26–99.45% |
| 1027 | S6 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S7 | 26/32 | 81.25%; 64.69–91.11% | 18.75%; 8.89–35.31% |

### A30 v3

| Length | Class | Accepted/n | Acceptance, Wilson95% | Rejection, Wilson95% |
|---:|---|---:|---|---|
| 110 | P | 26/32 | 81.25%; 64.69–91.11% | 18.75%; 8.89–35.31% |
| 110 | S1 | 23/32 | 71.88%; 54.63–84.44% | 28.12%; 15.56–45.37% |
| 110 | S2 | 29/32 | 90.62%; 75.78–96.76% | 9.38%; 3.24–24.22% |
| 110 | S3 | 26/32 | 81.25%; 64.69–91.11% | 18.75%; 8.89–35.31% |
| 110 | S4 | 25/32 | 78.12%; 61.25–88.98% | 21.88%; 11.02–38.75% |
| 110 | S5 | 13/32 | 40.62%; 25.52–57.74% | 59.38%; 42.26–74.48% |
| 110 | S6 | 14/32 | 43.75%; 28.17–60.67% | 56.25%; 39.33–71.83% |
| 110 | S7 | 30/32 | 93.75%; 79.85–98.27% | 6.25%; 1.73–20.15% |
| 300 | P | 31/32 | 96.88%; 84.26–99.45% | 3.12%; 0.55–15.74% |
| 300 | S1 | 26/32 | 81.25%; 64.69–91.11% | 18.75%; 8.89–35.31% |
| 300 | S2 | 32/32 | 100.00%; 89.28–100.00% | 0.00%; 0.00–10.72% |
| 300 | S3 | 30/32 | 93.75%; 79.85–98.27% | 6.25%; 1.73–20.15% |
| 300 | S4 | 30/32 | 93.75%; 79.85–98.27% | 6.25%; 1.73–20.15% |
| 300 | S5 | 14/32 | 43.75%; 28.17–60.67% | 56.25%; 39.33–71.83% |
| 300 | S6 | 15/32 | 46.88%; 30.87–63.55% | 53.12%; 36.45–69.13% |
| 300 | S7 | 32/32 | 100.00%; 89.28–100.00% | 0.00%; 0.00–10.72% |
| 1027 | P | 3/32 | 9.38%; 3.24–24.22% | 90.62%; 75.78–96.76% |
| 1027 | S1 | 2/32 | 6.25%; 1.73–20.15% | 93.75%; 79.85–98.27% |
| 1027 | S2 | 1/32 | 3.12%; 0.55–15.74% | 96.88%; 84.26–99.45% |
| 1027 | S3 | 1/32 | 3.12%; 0.55–15.74% | 96.88%; 84.26–99.45% |
| 1027 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S5 | 6/32 | 18.75%; 8.89–35.31% | 81.25%; 64.69–91.11% |
| 1027 | S6 | 1/32 | 3.12%; 0.55–15.74% | 96.88%; 84.26–99.45% |
| 1027 | S7 | 5/32 | 15.62%; 6.86–31.75% | 84.38%; 68.25–93.14% |

### A30 v5

| Length | Class | Accepted/n | Acceptance, Wilson95% | Rejection, Wilson95% |
|---:|---|---:|---|---|
| 110 | P | 13/32 | 40.62%; 25.52–57.74% | 59.38%; 42.26–74.48% |
| 110 | S1 | 1/32 | 3.12%; 0.55–15.74% | 96.88%; 84.26–99.45% |
| 110 | S2 | 9/32 | 28.12%; 15.56–45.37% | 71.88%; 54.63–84.44% |
| 110 | S3 | 6/32 | 18.75%; 8.89–35.31% | 81.25%; 64.69–91.11% |
| 110 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 110 | S5 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 110 | S6 | 3/32 | 9.38%; 3.24–24.22% | 90.62%; 75.78–96.76% |
| 110 | S7 | 25/32 | 78.12%; 61.25–88.98% | 21.88%; 11.02–38.75% |
| 300 | P | 15/32 | 46.88%; 30.87–63.55% | 53.12%; 36.45–69.13% |
| 300 | S1 | 1/32 | 3.12%; 0.55–15.74% | 96.88%; 84.26–99.45% |
| 300 | S2 | 4/32 | 12.50%; 4.97–28.07% | 87.50%; 71.93–95.03% |
| 300 | S3 | 7/32 | 21.88%; 11.02–38.75% | 78.12%; 61.25–88.98% |
| 300 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 300 | S5 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 300 | S6 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 300 | S7 | 26/32 | 81.25%; 64.69–91.11% | 18.75%; 8.89–35.31% |
| 1027 | P | 10/32 | 31.25%; 17.95–48.57% | 68.75%; 51.43–82.05% |
| 1027 | S1 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S2 | 2/32 | 6.25%; 1.73–20.15% | 93.75%; 79.85–98.27% |
| 1027 | S3 | 2/32 | 6.25%; 1.73–20.15% | 93.75%; 79.85–98.27% |
| 1027 | S4 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S5 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S6 | 0/32 | 0.00%; 0.00–10.72% | 100.00%; 89.28–100.00% |
| 1027 | S7 | 27/32 | 84.38%; 68.25–93.14% | 15.62%; 6.86–31.75% |

NEXT: Standardize readability normalization and nine-body framing across P1 /CL/GROW 2, then freeze a matched same-book salad benchmark before another judge.
