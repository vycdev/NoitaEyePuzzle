# Finnish A30 readability v3.2 and gate-package boundary — step925

**READABILITY_FAILS** at the frozen calibration reachability pilot. No Eye input or raw ciphertext was read, no cipher search ran, and no readable recovery appeared. The gate package, supplied-key pilot, kill/resume test, cost benchmark and REQUEST_DRAFT.json were not produced because DESIGN_V32.md requires stopping before H if no grid point meets the calibration limits. This is a completed negative reachability result, not a missing build or an external-data blocker.

Start:2026-11-02T17:57:20Z. Limits:3.5awake hours,50numerical machine minutes,at most2workers. Actual numerical work before closeout:7.918machine minutes, one worker. CLOCK.jsonl records stage boundaries and final closeout. All writes are in lane2; lane3 inputs were read-only. Shared ledgers/maps/AGENTS and the running longjob were untouched. No live or draft longjob request was written.

The v3.1 cause is confirmed by64/64 stored H decisions and exact feature replay, including all17 rejected Juha packets:12 word-cost failures,6 order-floor failures,1 overlap. Both64-A30 validation failures were in PG13173 at word costs1875.232562219338 and1926.3793724062318, above1860.125972130717. These historical diagnostics motivated the test; they were not regraded under v3.2. The broader experiment shows that replacing only those two terms cannot meet the stricter per-book natural limit while the904 four-gram floor stays fixed.

The ten-book pool spans rural/dialogue fiction,19th-century literary prose,journalism/memoir,essays and translation. T remains PG13662/13691 exactly. The preselected fresh H books10927,13850,13919 were downloaded and hash-pinned after design freeze but never scored. The design SHA256 is `f36c27cd7bef496e80147178de5f28d3b58737a7b0e1e7c396f6425b499c3eb1`. Exact book URLs,raw/normalized hashes and the historical Finnish exclusion list are in BOOKS_V32.json and PINS.json.

The frozen32-point grid uses shared q in{0,.001,.005,.01} and margin in{0,.05,.1,.25,.5,1,2,4}, with per-book extrema of empirical quantiles; add100*margin to cost and subtract margin from order. Thresholds for each left-out book use only the other nine. Eligibility requires<=2/256 natural rejections in EACH book. C has2560 natural packets and512 each of five adversaries, all unchanged918 framing/generators with fresh925 seeds. **0/32 points are LOBO-eligible;0/32 meet all mandatory limits. No thresholds were selected for deployment.**

| Pool book | Rejected by fixed terms alone | Fixed reasons | Closest grid LOBO rejects |
|---|---:|---|---:|
| 10481 | 0/256 | none | 0/256 |
| 10863 | 0/256 | none | 0/256 |
| 11940 | 4/256 | ngram: 4 | 4/256 |
| 11967 | 4/256 | ngram: 4 | 4/256 |
| 12612 | 0/256 | none | 0/256 |
| 13580 | 3/256 | ngram: 3 | 3/256 |
| 13593 | 0/256 | none | 0/256 |
| 13663 | 0/256 | none | 0/256 |
| 48387 | 0/256 | none | 0/256 |
| 60049 | 1/256 | ngram: 1 | 1/256 |

The fixed four-gram floor -1987.1203090223626 alone rejects3/256 Helsinkiin,4/256 Seitsemän veljestä and4/256 Sanomalehtimiesajoiltani packets. These lower bounds exceed the2/256 allowance independently of both adjustable thresholds; even unlimited word-cost and order relaxation cannot make this pool eligible. Minimum scores by those books are-2043.007906996,-2092.635584749,-2166.210689444. Lehtisiä mietekirjastani adds1/256 fixed rejection.

Closest diagnostic grid point (NOT eligible):q=0.01,margin=2.0;word ceiling=2416.444051524340,order floor=-6.318054628037. Other terms are fixed:repetition<=0.07290076335877863,ascending<=0.7201550387596899,numeric<=0.3;word alpha1,H3 morphology alpha100,beta4. Its C accepted counts are `{"DICTIONARY": 0, "NONE": 18, "NUMBERS": 0, "REFRAIN": 0, "WORD_SALAD": 473}` against Gibbs0/512 and at most1/512 for each other class. CALIBRATION.json stores all32 points,term failures and natural/null feature ranges. The closest null class is WORD_SALAD:473/512 pass this diagnostic rule. Across C,natural order scores range from -4.785377 to 1.663665 and salad scores from -7.147874 to -3.818792; their ranges overlap. Salad word costs1028.192–1211.474 lie below the natural maximum2246.674,so relaxing an upper word-cost ceiling cannot remove this overlap by itself. These range summaries are descriptive C diagnostics,not a universal identifiability claim. These calibration numbers are not H estimates. The diagnostic rule file and FREEZE.json explicitly say `ready:false`.

H class counts against limits:NOT RUN for natural(<=10/512 rejected),salad(<=1/512 accepted),Gibbs(0/512 accepted),dictionary/refrain/numbers(each<=1/512 accepted),and report-only Markov. H natural rejections per book10927/13850/13919:unmeasured,0packets each. Validation retention:unmeasured/64;required63. HELDOUT.json and VALIDATION.json preserve these distinctions. No invented zero counts or gate credit.

The separately written scorer imports no production feature or acceptance function. It recounts all5120 C packets under the diagnostic rule and all32 grid-point LOBO/null counts from raw packet text and pinned T data. RECOUNT.json reports exact decisions and maximum floating feature difference5.46e-12. H/validation recounts contain0rows because the earlier frozen stop rule applies. The grid evaluator initially repeated the same per-book threshold sort for each packet; it was interrupted through its own exec session and optimized to compute each threshold once. The complete5120 scored rows were reused without regenerating or rescoring packets; GRID_OPTIMIZATION.json records the unchanged source hash and conservative time charge. The initial replay harness had an insertion-order comparison bug; BUILD_REPAIRS.json records its correction,after which the actual feature difference is0. No scientific control mismatch occurred.

Loosening cost pruning leaves stable-order key counts unchanged and can only increase native decoding work. Stored904 A30 pilots cover11,473,868–19,039,723 keyword checks per plant; historical full-count forecast baseline is748,788.0767910157checks/s. The stored full-null probe's1word prune among472,977,408checks is A27 and cannot quantify A30 inflation. CALIBRATION.json states that limitation. Two-worker A30 runtime forecast:NOT MEASURED, because gate construction/timing is prohibited after this failure. Pilot2plants/2nulls and kill/resume:NOT RUN. No GATE_A30 or REQUEST_DRAFT.json exists, and no job is requested.

This supplies no B2 exclusion,unknown-key recovery credit,cipher SIGNAL or Eye authorization. The finite source-window samples overlap within books and do not estimate an unrestricted Finnish language population. Historical sources and receipts remain byte-identical; PRESERVATION.json records the check. An initial filename-only discovery over results/scripts/notes was broader than the exact-path preference; no private fixture,raw Eye input or historical-answer content was opened,hashed or inspected. Subsequent reads used exact named paths.

NEXT: Test a frozen multi-book calibration of the Finnish four-gram floor,with fresh synthetic nulls and held-out books,before rebuilding the A30 gate.
