# Independent language premises audit — step 445

Tier 1; synthetic data only. The independently reconstructed order-5 model scores **1.127957368 bits per token**, versus the v4 body-0 uniform marginal **1.584962501**, a gain of **0.457005132** bits/token. This is not a coupled packet-likelihood comparison, a recovered message, or owner-gate credit. The saved model and split values agree; maximum held-out BPC difference is 1.57e-11 and maximum log-probability difference is 0.

## Normalization and held-out tables

Raw byte lengths and SHA-256 pins match the nine-book source design and committed round-5 manifest. The UTF-8/BOM, NFC then uppercase, Gutenberg wrappers, regex and three-symbol map were independently implemented; splits use floor(0.60n), floor(0.75n), floor(0.80n). Count windows never cross books. Each complete 52-token validation window resets its context; lower-order tables handle startup. All counts use additive 1/2 smoothing. The total is 17635 windows and 917020 scored tokens.

| Book | Train tokens | Validation tokens | Windows | Scored tokens | Order 1 | Order 2 | Order 3 | Order 4 | Order 5 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1400 | 571035 | 142759 | 2745 | 142740 | 1.516397657 | 1.355679251 | 1.280019149 | 1.254759546 | 1.254794031 |
| 1342 | 415492 | 103874 | 1997 | 103844 | 1.489212178 | 1.325047772 | 1.236968916 | 1.219166604 | 1.224455926 |
| 5186 | 471568 | 117892 | 2267 | 117884 | 1.481426774 | 1.334082110 | 1.259647460 | 1.228798989 | 1.219543075 |
| 11940 | 360960 | 90240 | 1735 | 90220 | 1.441474550 | 1.231605891 | 1.083806933 | 1.062122944 | 1.040653547 |
| 13691 | 459884 | 114971 | 2210 | 114920 | 1.441941317 | 1.242812442 | 1.111960621 | 1.098056116 | 1.081627713 |
| 13920 | 486231 | 121558 | 2337 | 121524 | 1.452479593 | 1.246440648 | 1.113845273 | 1.095665268 | 1.076438437 |
| 36190 | 311667 | 77916 | 1498 | 77896 | 1.437904090 | 1.232255088 | 1.106843633 | 1.090037340 | 1.068130990 |
| 7000 | 312885 | 78222 | 1504 | 78208 | 1.435070981 | 1.198907539 | 1.093171767 | 1.053373408 | 1.027887901 |
| 45046 | 279229 | 69808 | 1342 | 69784 | 1.448048001 | 1.221846332 | 1.079409790 | 1.049479284 | 1.028021265 |
| Pooled | 3668951 | 917240 | 17635 | 917020 | 1.464846257 | 1.274567646 | 1.164227089 | 1.140929162 | 1.127957368 |

For book training length T the order-n count total is T−n+1; pooled totals subtract 9(n−1) from pooled training tokens. Exact per-gram dictionaries and log tables are sealed in generated storage; per-book scores, token totals and full-precision values are in TABLE.JSON. SPLITS.JSON records each raw pin, book ID, normalized length and endpoints.

## Exact substring scope

The two seed-replayed synthetic inputs matched the original input-seal SHA-256 hashes exactly. Their source books and rejection counts are 436100000: book 13691, 5 attempts, 436100001: book 7000, 2 attempts. The independent KMP search found **0/324** whole-body matches (18 bodies × nine books × training/validation spans). All nine split-coordinate checks show disjoint train, validation and plant intervals. A whole-body result does not exclude short coincidences, statistical leakage, deliberate motif copies, or shared book ancestry.

## Prefix induction and support

For one fixed key, both bodies begin in the same reset state. If states agree and emitted labels agree, injective readers force the inputs to agree; the same deterministic input-indexed update preserves equal states. Induction gives equality of both prefixes; at their first unequal emissions, equal states force unequal inputs. Independent initial states, non-injective readout, nondeterministic or body-specific updates, and comparisons across different keys do not follow from this proof.

The original floor(N/2) constructor cannot place three distinct readers into two region sites at N=5: support is empty. The historical scaling helper explicitly enlarges the region for N=5; that extension is a different support and was not silently substituted. The broader physical-machine check covered all 120 decks, 60 ordered reader banks, and nine input pairs (64,800 checks), plus all 120 common permutations for every deck (14,400 transitions). This is not v4 key sampling. Separately 32 feasible N=6/A=3 v4 keys checked all 121 words through length four, 232,320 distinct word pairs. Neither supplies a crib-bit or unicity law.

## Controls, provenance and replay

Mandatory controls passed before the pilot and code freeze: wrappers/BOM, uppercase expansion, whitespace and windows; independent brute-force counts, absent contexts and smoothing mass; book boundaries and context reset; predictable versus uniform source; 52- and 60-token injected exact matches and short coincidences; and mutations of counts, split, book ID and report prose. Semantic payload hashes are checked against the fixed expected payload, including when a changed payload is rehashed. The two-book pilot covered all orders and the prefix controls; the measured 7.860 seconds forecast 141.5 seconds for doubled nine-book model and rebuild, before the separate substring checks and 1,200-second delivery reserve. Actual elapsed time stayed well within the cap.

The own model and inputs were sealed before opening the saved language table and entropy fields. Empty storage rebuilt exact counts, splits, source inputs, prefix certificates, leak checks and numerical prose byte-for-byte; probability normalization was checked across every context and BPC comparison used 1e−9. Generated bulk hash/size manifest, frozen code, pilot, tables and receipts are alongside this report. No historical evaluator answers, pilot truth, Eye inputs, native search, new corpus, or running step 448 data were opened.

Rebuild from repository root (choose an empty repository-local path):

```sh
P=results/language_premises_independent_audit_20261030
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python "$P/audit445.py" rebuild "$P/generated/rebuild2"
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python "$P/audit445.py" compare "$P/generated/rebuild2"
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python "$P/audit445.py" prose "$P/generated/rebuild2"
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python "$P/audit445.py" verify "$P/generated/main" "$P/generated/rebuild2"
```

Rebuild needs the pinned public books and the lane-3 saved model, not historical answer artifacts. Clock checkpoints and ignored bulk hashes are in CLOCK.json and GENERATED_MANIFEST.json.
