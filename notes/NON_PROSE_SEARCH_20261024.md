# Non-prose plaintext search — October 24, 2026

**No structured non-prose plaintext appeared.** All **13,774,680 procedure configurations** and **2,927,808 keyword configurations** finished, totaling **150,322,392 message trials**. There were zero complete messages, zero forced prefixes reaching the 48-symbol scoring minimum, zero above-threshold candidates and zero target decode caps. The longest forced prefixes are 13/13 symbols for procedures/keywords. This closes the stated literal menu only, not non-prose plaintext as a source class.

**Scorer limitation:** the strict threshold has **7/2,592 wrong-key packet alarms (0.270%)**, but only **18** wrong-key packets produce three scoreable prefixes. Conditional on those survivors, alarms are **7/18**. Thresholds have **zero planted power for both digit-record alphabets**. Low unconditional false-positive rates therefore do not establish useful conditional calibration. These limits were retained without weakening thresholds after seeing the Eyes.

## Authorization and clocks

Owner/orchestrator-authorized Tier 1, start **16:44:40 UTC**, hard deadline **20:14:40 UTC**, baseline **ad98b6e1689a803e7aafbc826b99c7b316062d8e**. One worker used the initially clean checkout, without subagents or concurrent implementation. Two independent target computations ran as child processes with separate outputs. Each stage, bank, variant and decode has its own timeout; absolute UTC guards, an outer watchdog and temporary idle-sleep inhibition supplement these caps. Persistent power settings are unchanged. TIMING receipts record actual wall and CPU time; the full allowance is not claimed as elapsed computation.

[SCOPE](../results/non_prose_search_20261024/SCOPE.json), [protocol](../results/non_prose_search_20261024/PROTOCOL.json), [pre-target source amendment](../results/non_prose_search_20261024/SOURCE_AMENDMENT.json), [calibration](../results/non_prose_search_20261024/CALIBRATION.json), [scorer lock](../results/non_prose_search_20261024/SCORER_LOCK.json), [totals](../results/non_prose_search_20261024/TOTALS.json), [audit](../results/non_prose_search_20261024/VERIFICATION.json).

The lock is dated **17:06:25 UTC**, before first procedure input access at **17:06:46 UTC** and keyword access at **17:08:52 UTC**. Sole target: **data/derived/messages.json**, SHA-256 **b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08**. All nine messages and structural observations were already exposed; there is no blind or fresh ninth-message claim.

No private fixture or historical answer contents were read, hashed or searched. No unknown-key fit, stopped recovery restart, original-key recovery/gate credit/change, game process, Steam login, login-dependent download, contact or external post occurred. Public dependency access was attempted, but no package download completed. Git push is requested repository closeout.

## Scorers and calibration

The [scorer](../scripts/non_prose_scorers_20261024.py) fixes thirteen generic features: zlib/lzma compression savings on one ordinal byte per symbol; unigram entropy deficit; bigram/trigram conditional-entropy deficits; repeated three/six-symbol substring fractions; longest non-overlapping repeat up to 32; maximum lag 1..32 equality excess over observed unigram coincidence; and digit-group, coordinate-pair, key=value and opcode/operand or verb/object grammar coverage.

Compression ratios are compared with **exact-length distributions**, including compressor overhead. Every length **48..136** and alphabet has 96 baseline draws: one quarter uniform independent symbols, one quarter randomly skewed frequencies and one half histogram-shuffled counters/codewords. Total: **76,896** baseline messages. Each feature uses its exact-length mean/standard deviation with a fixed 0.01 scale floor. Message score is maximum standardized feature; packet score is the third-highest message score. Three related messages are required, without claiming statistical independence.

Per alphabet, training has 256 full-length null packets and 96 wrong-parameter magician, 96 wrong-parameter classic and 96 wrong-key keyword packets, each of nine messages. Held-out tests use disjoint seeds and the same counts. Wrong-key decryptions use public planted non-prose sources under the same encoder/alphabet, then a different literal deck/procedure or keyword. Invalid slots stay invalid. Only the **forced common plaintext prefix** is scored; arbitrary ambiguous representatives and the unobserved final before-read symbol are excluded. Caps stay unknown.

Threshold is max(5, largest training packet score plus 0.00000001), fixed before test evaluation and Eye access. SOURCE_AMENDMENT pins fresh train/test/power seeds after the preserved control-assertion repair. Across final tests: **7/4,896** alarms overall, **7/2,592** wrong-key alarms and **0/2,304** full-length uniform/skew/histogram-shuffled alarms. These modest held-out samples cannot certify familywise accuracy across millions of target settings.

Held-out planted plaintext power is **852/1,824 (46.7%)** for the explicitly balanced artificial mixture, ranging 0..100% by cell:

| Alphabet | Threshold | Wrong-key alarms / 288 | Periodic | Codewords | Counter | Records |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D11 | 98.894371 | 0 / 288 | 0.0% | 0.0% | 0.0% | 0.0% |
| D17 | 99.022861 | 0 / 288 | 0.0% | 0.0% | 0.0% | 0.0% |
| HEX16 | 23.494974 | 2 / 288 | 100.0% | 97.9% | 85.4% | 0.0% |
| EYE5 | 5.000000 | 0 / 288 | 100.0% | 100.0% | 100.0% | 100.0% |
| BIN2 | 13.181849 | 0 / 288 | 22.9% | 0.0% | 100.0% | 0.0% |
| CMD8 | 5.000000 | 4 / 288 | 100.0% | 100.0% | 100.0% | 100.0% |
| CMD12 | 5.229408 | 1 / 288 | 100.0% | 100.0% | 100.0% | 100.0% |
| CMD16 | 47.322734 | 0 / 288 | 100.0% | 0.0% | 0.0% | 29.2% |
| EN27 | 94.704861 | 0 / 288 | 39.6% | 0.0% | 0.0% | 0.0% |

Each source/alphabet cell has 48 held-out packets. D17 coordinates and key=value each score **0/48**. Counters use each alphabet's ordinal digits, not decimal coordinates everywhere. Command sources use available roles; EN27 uses repeated verb/object records. Independent source motifs/vocabularies are sampled. Common 24/20-symbol prefixes are added within the two opening triples; this dependence does not reproduce the full Eye tree or equality mask.

A separate **1,296 known-encoder packet** sample detects **586 (45.2%)** after actual encode/decode, including ambiguity/caps in the denominator. It samples 48 cases per alphabet/group rather than certifying every bank/slot. Keyword plant samples cover the first 48 of 64 variants; source correctness checks cover all 64 and wrong-key sampling draws from all 64. Eligibility and per-group power remain explicit.

### Threshold-setting wrong-key controls

The [public control audit](../results/non_prose_search_20261024/THRESHOLD_CONTROL_AUDIT.json) reproduces a wrong D11 bank returning all zeros in nine messages, a wrong D17 bank returning all spaces, and an EN27 wrong procedure returning repeated codewords in four complete messages. None is the true source. Their repeat-six feature reaches about 95..99 standardized units. A single strict maximum-feature threshold then suppresses other useful grammar evidence. This is a calibration weakness, not recovered Eye text or evidence for a reliable scorer.

## Alphabets, procedures and overlap

| Alphabet | Exact order; SPACE shown as ␠ | Procedure configurations | Keyword configurations | Longest forced prefix: procedure / keyword |
| --- | --- | ---: | ---: | ---: |
| D11 | 0123456789␠ | 1,637,424 | 325,312 | 8 / 7 |
| D17 | 0123456789␠,;:=+- | 1,637,424 | 325,312 | 10 / 10 |
| HEX16 | 0123456789ABCDEF | 1,637,424 | 325,312 | 10 / 7 |
| EYE5 | UDLRC | 1,637,424 | 325,312 | 5 / 5 |
| BIN2 | 01 | 1,511,928 | 325,312 | 3 / 3 |
| CMD8 | MTUW01;␠ | 1,637,424 | 325,312 | 8 / 6 |
| CMD12 | MTUWSR0123;␠ | 1,637,424 | 325,312 | 8 / 7 |
| CMD16 | MTUWSR01234567;␠ | 1,637,424 | 325,312 | 10 / 7 |
| EN27 | ABCDEFGHIJKLMNOPQRSTUVWXYZ␠ | 800,784 | 325,312 | 13 / 13 |

U/D/L/R/C locally name up/down/left/right/center; no intended plaintext direction alphabet is authenticated. M/T/U/W/S/R locally mean move/turn/use/wait/set/read for source grammars. Missing roles are omitted in smaller alphabets; semicolon and SPACE are separators. No order, role, glyph value or symbol was altered to improve an output.

The prior [magician](MAGICIAN_PROCEDURES_20261024.md) and [classic](ELMSLEY_AND_CLASSIC_PRINCIPLES_20261024.md) operations are unchanged: 70+128 recipes with only symbol index 0..A−1 and index+1 maps. **3,564 declarations** reduce through 36 unsupported forward returns and 1,083 internal aliases to **2,445 distinct banks**. Retain 18 literal decks, 83 slots, before/after reading and c0 ignored versus numeric-c0 initial cut. Reset the same literal deck per message; read c1 forward, retain all fifteen header events and carry state without a body reset.

**140 historical English banks /836,640 configurations** are skipped by hash-pinned earlier receipts with maximum prefix 15 and zero ambiguity caps, below the new minimum 48. English index-zero SPACE 26 is a new map. HEX16/CMD16 share numerical decoding and receive separate scores: **12,137,256 numerical configurations** serve **13,774,680 alphabet-specific configurations**. This reuse supplies no independent evidence.

Exact reachable-orbit/full 83 support and no-fixed-read-site predicates pass for **6,485,472** procedure configurations. Structural failures remain diagnostics. No universal family exclusion or reopening of stopped cut-fitting/sparse-code work follows.

## Keyword scope

The cached English/Finnish frequency lists are alternated, deduplicated and stopped at **3,000 literal keys**; exact order/hashes stay retained. **64 variants** cover cyclic GAK, fixed insertion, keyword XGAK, Chaocipher83, Solitaire83, held out-faro/in-faro/Gilbreath and inverse pull. Only passphrase usage is included. Other usages and older extension families are not swept.

Dense rank=index+1; spread=1+floor(81*index/(A−1)), on the unchanged 83-card carrier. Unicode key spellings are retained. Per alphabet: 384,000 declarations, 40,280 exact aliases skipped, 18,408 constructor-unsupported declarations and **325,312 executed configurations**. Unsupported named-shuffle/Solitaire schedule keys are not repaired. [Variant accounting](../results/non_prose_search_20261024/DICTIONARY_VARIANT_RESULTS.json).

The frames start at c1 or c16 with a cold deck/clock reset. Cyclic/gap rules use preceding observed c0/c15 as predecessor; nongap rules ignore it. Stop at first invalid intended slot; never delete invalid events, restart a failed stream or search arbitrary interior records.

The NumPy/Numba cache was inaccessible and a public wheel attempt failed with blocked sockets. [Failure receipt](../results/non_prose_search_20261024/PRETARGET_RUNTIME_FAILURE.json). A stdlib adapter reuses exact AST-selected historical definitions, with 1,728 source encryption/round-trip/invalid-update comparisons passing across every alphabet/variant. LC4/Mirdek/Gromark and letter-specific class constructors are omitted rather than silently assigned new rules. This is not all 35 historical dictionary mechanisms.

## Reading, verification and preserved failures

Zero above-threshold candidates exist. All **90 selected configurations /810 displays**, including **469 nonempty prefixes**, were additionally read as diagnostics, without a structured multi-message plaintext. The minimum length prevents short accidental runs from becoming hits; it does not rule out weak or interior structure under different framing.

Independent checks pass **2,430 numerical feature values**, four exact grammar fixtures, every calibration/threshold count, all bank/variant accounting, **256 selected physical procedure replays** and **405 keyword reference replays**. Preflight checks 17,516 signed physical classic actions, 3,888 tiny decoder cases and 2,445 known-procedure controls. Twenty-five preflight controls cap and receive no complete-recovery credit; target message decodes have zero caps.

The first calibration stopped on an assertion equating a unique capped prefix with the whole source. Only the assertion was corrected; decoder, features and threshold rule were unchanged. Failed source/log/timing bytes are preserved, and fresh final control packets precede any Eye access. SOURCE_AMENDMENT records this correction.

Banks, keys, baselines, control rows, displays and failed source versions stay ignored with hashes and regeneration commands. The full new bank table is preserved under generated and represented by [compact CSV](../results/non_prose_search_20261024/PROCEDURE_BANK_RESULTS.csv). Historical notes/sources/receipts remain unchanged. Map and staged artifact checks are recorded at closeout.

**Verdict:** NOTHING for the finite searches; UNCLEAR for a reliable general non-prose scorer. No Tier 2 promotion or solution.

**Single next proposed agent-only task:** Calibrate separate record-grammar thresholds on surviving wrong-key decryptions, including constant-output and structure-preserving controls. New owner/orchestrator direction is required; no next experiment starts here.
