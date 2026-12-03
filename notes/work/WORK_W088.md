# W088 — Try the three missing words as a plaintext-autokey primer (Codex worker, GPT-6.2 Sol, 2026-12-03T12:04:13Z–2026-12-03T12:26:21Z UTC)

## Result

The three printed Kalevala phrases and their reversals yielded no readable Eye text under the specified plaintext-autokey rule.
Treating glyph 66 as an indicator, using the complete recovery couplet, and trying both Beaufort signs also yielded none. All 360 Eye outputs re-encrypted exactly.
With the W004 ranks, a common primer of any length fails if plaintext is limited to the tested uppercase letters, digits and ordinary punctuation. The wider alphabet that adds a–o leaves some lags unresolved.
The verse controls show how plaintext alone can force doubles. They leave individual passages at every required length in both editions.

## Test as fixed before running

Recorded at 2026-12-03T12:05:46Z. Use the canonical forward glyphs in the nine bodies of `data/derived/trigrams.csv`, in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Drop raw index 0 only. Body cell 0 (glyph 66) is an encrypted cell because W088 specifies W004's ranks and the queue's default framing. Rank the 83 distinct body glyphs in ascending numerical order. Use the W004 plaintext order A–Z, Å, Ä, Ö, space, then the first 53 unused printable ASCII characters in code-point order. Keep all output characters. [Queue framing](IDEA_QUEUE.md) · [W004 ranks](WORK_W004.md)

Verify the three literal lines against the local Gutenberg Finnish Kalevala, then uppercase and delete whitespace and punctuation without changing the order. The keys are UUPUIKOLMEASANOA, SAINSANATSALASTAILMI and JULKILUOTTEHETLOVESTA. These lines describe the missing words and their recovery. Their use as keys is the hypothesis. For each phrase, the only decoy is its exact normalized reversal. Under all six settings, restart the primer for each body: subtract its rank at t for t < L, and otherwise subtract the decoded plaintext rank at t−L, modulo 83. [F2253-16](../gather/GATHER_2253.md#information) · [Finnish Kalevala](../../data/reference_texts/kalevala_finnish_pg7000.txt#L6633)

Before opening the Eye CSV, recover whole authored Finnish and English plant bodies under each of the six settings on a nonidentity 83-glyph chart. Also round-trip an alphabet exercise containing all 83 ranks, including the last rank, and check that every other setting changes each plant's output. Use a forward encoder based on prefixing the plaintext rank stream with the primer and summing it pointwise with the plaintext. Check against a second CSV read that computes base-5 values from the digit triples independently and reattaches the recorded raw frame. Exhaust 99 bodywise shuffled packets, using the next 64-bit draw of master seed 20261203088 for each packet and the existing per-body rejection shuffle (10,000 attempts). Preserve each body's exact histogram and lack of adjacent doubles, allowing its opening to move. Run the same six settings and re-encrypt all outputs on Eye and null packets. A failed implementation control blocks interpretation.

Read all 54 full Eye outputs in their literal renderings. A printed phrase qualifies if two entire bodies read as coherent Finnish or English and at least a third contains a full intelligible sentence or multi-clause continuation, with independent exact re-encryption of all nine. Isolated words do not qualify. If credible readable text appears in either arm, stop widening and verify it before reporting. Zero qualifying printed settings after all controls closes this six-setting literal menu. On the nulls, manually review the packet per setting with the longest contiguous run of A–Z, Å, Ä, Ö or space in any body, then use the fewest filler characters and earliest packet index to break ties. This triage only chooses controls to read. It does not grade the Eye output or generate a p-value. There is no unknown-key recovery fit or gate run.

Targeted searches of the idea ledger and research map found the direct mod-83 feedback equation in the October 11 Kalevala crib screen. That work used lags 1–10 and derived primers from opening cribs, while W088 uses complete longer lines as supplied primers. Earlier literal lore-word feedback used an 82-slot repeat-free difference carrier. W004 tested an interrupted cyclic keyword with a leading indicator. The checked I2244-1 entry motivates supplied drivers but proposes a different opening statistic. No exact earlier run of the stated W088 menu was found. [Ideas ledger](../IDEAS.md#L26847) · [Literal feedback precedent](../IDEAS.md#L28454) · [I2244-1 check](../check/CHECK_2244.md#L78) · [Research map](../../data/research-map.json)

## What was run

The primary trial finished by 2026-12-03T12:07:23Z. The first invocation read the CSV and stopped at a Python 3.9 incompatibility with `zip(strict=True)`, before decrypting a body. The retry replaced the keyword argument with explicit length checks and used the same protocol and seed. [Primary script](../../scripts/work/W088/autokey.py) · [Receipt](../../results/work/W088/trial.json)

| Run | Script and receipt | Execution time |
|---|---|---:|
| Literal trial | [autokey.py](../../scripts/work/W088/autokey.py) · [trial.json](../../results/work/W088/trial.json) | 1.32 s |
| Physical replay, indicator and recovery couplet | [indicator.py](../../scripts/work/W088/indicator.py) · [indicator.json](../../results/work/W088/indicator.json) | 4.34 s |
| Primer-independent additive bound | [shape_bound.py](../../scripts/work/W088/shape_bound.py) · [shape_bound.json](../../results/work/W088/shape_bound.json) | 9.51 s |
| Beaufort literal trials and bounds | [beaufort.py](../../scripts/work/W088/beaufort.py) · [beaufort.json](../../results/work/W088/beaufort.json) | 20.82 s |
| Verse census, phrase lengths and written numeric lags | [verse_doubles.py](../../scripts/work/W088/verse_doubles.py) · [phrase lengths](../../results/work/W088/verse_doubles.json) · [numeric lags](../../results/work/W088/verse_listed_lags.json) | 37.29 s and 37.37 s |

Commands, input and implementation pins, settings, seed draws and transcript hashes are in the receipts. Runs used Python 3.9.6. Bulk transcripts and the first verse receipt and script snapshot are in ignored W088 scratch storage.
All six protocol and artifact pins verified. The compact receipts total 2,011,795 bytes, with a largest file of 817,957 bytes.

### Follow-up 1 — The fixed indicator and the complete recovery couplet

Fixed at 2026-12-03T12:08:27Z before running this arm. The main six outputs were inspected first. Check the two smallest extensions supported by the source and W004. First apply the three original phrases and their reversals with body cell 0 treated as a fixed indicator, starting the primer at body cell 1 and restoring 66 on replay. Also concatenate the adjacent recovery lines into exactly SAINSANATSALASTAILMIJULKILUOTTEHETLOVESTA. Try this 39-letter primer and its whole-stream reversal under both frames. This gives ten additional settings. Use the same chart, alphabet, reset, subtraction, literal display and readability rule. Read all 90 full Eye renderings. Zero readable settings closes this additional menu.

Use the 99 seeds starting at draw 100 of the same master RNG stream to build a second control suite. For each packet keep canonical cells [0,24) fixed in every body and shuffle the remainder under the same histogram and no-double constraints. Reject the entire packet if any body acquires a double at the frozen join, use the next seed, and allow at most 100 packet attempts per retained null and 10,000 attempts per body. Run all ten settings on all retained packets. Apply the same control-reading triage to the output at body cells 24 onward so the frozen opening contributes no score. Review the full selected control packets.

Before the new Eye runs, use the authored bilingual and alphabet controls under all eight distinct primers. Reconstruct raw glyph streams from the physical rows in `data/derived/messages.json`, with `scripts/corpus.py`'s triangle routine, and independently compare all glyphs to the CSV. Replay both the original and new Eye menu by expanding the recurrence separately along each residue class modulo L, using the signed ciphertext sum and primer term. Recreate both frame variants from whole plaintext with the independent forward sum. Use the same residue-class inverse to verify all follow-up control outputs.

### Follow-up 2 — Eliminate the primer from a fixed-alphabet test

Fixed at 2026-12-03T12:11:35Z after reading the literal outputs and before computing any shape tests. A different longer primer can change the literal decryption. Test what even an arbitrary common primer could do under the same recurrence and both starts. Use the canonical chart and W004 character ranks. Use three nested plaintext inventories: (A) A–Z, Å, Ä, Ö and space, (B) A plus digits 0–9 and the literal signs `.,!?;:'"-()/`, and (C) B plus the available lowercase a–o. Include the full 83-character alphabet as a vacuous control. Run every lag from 1 through the longest encrypted body in each frame, with the final lag representing every greater lag because no feedback can be reached. This is 271 frame–lag combinations per inventory. Keep the assumed plaintext inventory fixed and do not choose a primer or generate plaintext.

For elapsed clock `t = r + jL`, form `u[t] = c[t] - c[t-L] + c[t-2L] - ... + (-1)^j c[r]` in rank units. The forward law implies `u[t] = p[t] + (-1)^j k[r]` modulo 83. Group the cells by r and j parity over all bodies. Each observed set of u residues in a group must be contained in some circular translate of the chosen plaintext support, since all its cells differ from plaintext by one common translation. Test the shape with rotated support bitmasks, recording only pass/fail, never a successful rotation. Independently compute each u by a streaming recurrence from the original CSV digit triples and check translation containment by anchoring one residue at each admissible support point. Keep the first failed group in phase order, even before odd, as a witness per rejected setting and also count all failed groups. The groups partition the packet, so each rejected group requires at least one off-inventory plaintext cell. A single replayed group certifies incompatibility with wholly in-inventory text for that frame, lag and model. A surviving setting only passes the necessary condition, since neither the even/odd coupling nor language was tested. The published short-memory interval bounds are the closest precedent. Here the exact plaintext-autokey form fixes the post-primer tap, covers all lags and checks two specified nonconsecutive supports. [Previous additive bounds](../../REPORT.md#eliminated-hypotheses-and-useful-negative-results)

Before the real test, check shape membership by exhaustive subset pairs modulo 3, 5 and 7. Check 56 matched-length synthetic positives using the same stable RNG seed 20261203088, in inventory, frame, then lag order (1, 15, 19, 20, 39, 83 and the longest encrypted body). Independently draw one common uniform primer for each packet, then sample from the stated inventory per cell, excluding any choice that would create a ciphertext double. Check the alphabets, the exact u-minus-plaintext identity and every group. For an incompatible control use the ciphertext ranks 0 through 82 cyclically for 165 cells at lag 1. Its even group contains all 83 ranks, which must fail under A, B and C and pass under the full alphabet. This is a deterministic legality test. The two independent 99-packet control suites above apply to literal readability.

### Follow-up 3 — Test the two Beaufort sign conventions

Fixed at 2026-12-03T12:14:48Z before evaluating either sign. Keep the three original phrases, reversals, both frames, ranks and per-body reset. Replace the additive forward law by `c = p-k` (variant Beaufort) or `c = k-p` (Beaufort), with k defined by the same primer/plaintext rule as before. These are 24 new literal settings. The historical reciprocal screen used lags 1–10 and derived primers from cribs. The W088 supplied phrases have longer lags. The substitution of signs can change the whole feedback chain, so it is a separate literal check under the same readability requirement. [Prior reciprocal-autokey screen](../IDEAS.md#L26891)

Recover the authored plants under every signed literal setting. For the Eyes, compare chronological inversion to independent signed prefix sums along each lag lane, then verify the exact physical raw glyph sequence with the corresponding forward rule. Run all 24 settings on the same 99 opening-conditioned control packets as Follow-up 1, regenerating and verifying their draws. Read all 216 Eye bodies in full and the complete selected control packets using the same tail triage. Zero readable settings closes this additional literal menu.

Repeat the primer-free obstruction on the four inventories and all 271 frame–lag combinations per sign. In both signed laws plaintext equals the primer plus a cumulative sum of ciphertext ranks along a lag lane: use positive ranks for variant Beaufort and negated ranks for Beaufort. Thus the grouping is by phase alone, with both parities sharing the same translation. Compare direct summation to a streaming sum from the CSV digit triples, and replay every shape verdict with anchoring as in Follow-up 2. First confirm 112 matched-length positive packets in sign, inventory, frame, then lag order, using the same seed and no-double sampling principle. Use a single 83-cell negative control per sign with initial ciphertext 0 and later ciphertext +1 (variant) or −1 (Beaufort), so its cumulative residues contain all 83 values. This deliberate doubled-ciphertext control checks the set calculation. It is not a matched Eye null. Reject a setting only on a replayed incompatible shape. No primer recovery, candidate extraction or statistical interpretation.

### Follow-up 4 — Which source passages force adjacent doubles under any ranks

Fixed at 2026-12-03T12:18:38Z before counting. This checks an assumption the previous bounds needed. Use runos 16–17 from the same Finnish Gutenberg text (verse between lines 6516/6934/7568) and the cached English Crawford translation (verse between 8451/8953/9579, omitting the two English title lines after the headings). Keep runos separate. NFC-uppercase the verse and retain A–Z, Å, Ä, Ö, with whitespace either deleted or collapsed to a single space. Scanning contiguous passages of the nine published encrypted lengths, use both frame conventions. Use lags 15, 19, 20 and 39. In each text window compare the adjacent output pair ending at local clock t only for t ≥ L+1, where both outputs use plaintext feedback.

Write the consecutive plaintext transitions as `a→b` and `x→y` separated by L cells. For addition, the output ranks at the pair are `a+x` and `b+y`, so a double is forced if both transitions stay on their respective letter or if the transitions are exact reversals. In both Beaufort variants, equality is forced by two stays or by identical directed transitions. These witnesses survive any consistent, injective letter ranking. Count them in every eligible window using prefix sums, and reproduce the frequency table by rolling windows using an independent mark array derived from sums and differences of distinct powers of 8. Also replay the marked positions for the sampled text and shuffle packets using the corresponding printed primer at each of the four lengths. Use both the W004 ranks and a uniform permutation of the 83 ranks drawn from a separate RNG initialized with the same master seed. The direct shapes under addition and under the two signs give eight distinct lag–mechanism settings.

For each language, normalization and frame, draw 99 nine-body packets uniformly from available starts in the two runos, rejecting overlaps within each packet in body order. Allow up to 10,000 draws for each body. Use the same master seed 20261203088 from a fresh stream in language (Finnish then English), normalization (letters then spaces), frame (0 then 1) and packet order. Pair each packet with independently shuffling the characters of each body to keep its exact histogram and length. Run all eight settings on every genuine and shuffled packet, recording all joint-zero counts and total forced doubles. These are descriptive controls for the finite source sampling law. With the known Eye no-double property, any forced equality precludes that particular source window. A model setting is incompatible with the hypothesis that all nine messages are contiguous verse fragments under a stated normalization if a required length has no surviving window in either runo. Zero witnesses for a window or sampled packet establish only passage of this condition. The result can qualify or weaken the source hypothesis and cannot exclude plaintext-autokey on other texts. [English Kalevala](../../data/reference_texts/kalevala_english_pg5186.txt#L8451)

### Follow-up 4 replay — Predeclared numeric lags

Correction recorded at 2026-12-03T12:22:28Z. I miscounted the printed primer lengths in the prose. The three lengths and the couplet length are 16, 20, 21 and 41. All literal Eye arithmetic used the full exact strings, and the structural Eye scripts enumerated every lag. The prior receipts' fields labelled “literal lags” or “primer lengths” summarize their written numeric checkpoints. Use the full case rows for the actual phrase lengths. The first verse run followed the exact printed lengths in code, while the written numeric menu specified 15, 19, 20 and 39. Preserve the first result and repeat the verse test at the written numeric lags, with the same window and shuffle draws, methods and decision rule. For its supplied-key arithmetic check only, use the prefixes of the corresponding phrases truncated to 15, 19, 20 and 39. This correction requires no new Eye run. Keep both verse menus and identify the protocol discrepancy in the results.

## Results

### Literal decryptions and controls

The three Gutenberg lines at 6633, 7555 and 7556 normalize to the three requested strings, with lengths 16, 20 and 21. The complete recovery couplet is 41 characters. The ascending glyph chart was already 0–82. After dropping the raw frame, the body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. Treating glyph 66 as an indicator shortened each by one. The second framing read reconstructed 1,036 raw trigrams from the physical eye rows and matched the independent CSV read at every cell.

| Literal menu | Settings | Eye bodies read and replayed | Null bodies replayed | Selected null bodies read | Readable Eye settings |
|---|---:|---:|---:|---:|---:|
| Printed phrases and reversals, canonical frame | 6 | 54 | 5,346 | 54 | 0 |
| Indicator and recovery-couplet extension | 10 | 90 | 8,910 | 90 | 0 |
| Two Beaufort signs, both frames | 24 | 216 | 21,384 | 216 | 0 |

I read all 360 Eye outputs and all 360 selected null outputs in full. None contained a coherent complete body or a sustained sentence. Under the primary menu, the longest letters-and-space runs were 5–7 characters, and 658–689 of the 1,027 decoded cells per setting came from the 53 appended ASCII slots. The 99 primary null packets ranged from 4–13 characters on that run diagnostic and 613–695 appended-slot cells. These are display counts. The six selected primary null packet IDs were 31, 31, 74, 97, 84 and 77 in menu order. Follow-up selection IDs and all seed draws are in the receipts.

The primary plants passed 18/18 exact inversions and 90/90 wrong-setting inequalities. The indicator suite passed 24/24 inversions and 30/30 framed plant replays. The 99 opening-conditioned shuffles took 108 packet draws, with nine join-double redraws. The signed suite reproduced those draws, passed all 72 framed plants and checked the opposite sign on each. Every Eye body passed independently computed inversion and physical forward replay including its frame, and all 35,640 null body decodes passed forward replay.

### Obstruction independent of the primer

The chronological and expanded calculations agreed on 64,668 group shapes across three forward laws and 813 frame–lag combinations. All 17,472 exhaustive small-modulus shape decisions, 168 no-double synthetic packets and 12 incompatible-control inventory decisions agreed with their expected outcomes. The full 83-character control passed every Eye setting because it contains every possible residue.

| Forward law | A, letters and space | B, plus digits and ordinary punctuation | C, plus available lowercase a–o |
|---|---:|---:|---:|
| Additive | 271/271 rejected | 271/271 rejected | 88/271 rejected |
| Variant Beaufort | 271/271 rejected | 271/271 rejected | 182/271 rejected |
| Beaufort | 271/271 rejected | 271/271 rejected | 184/271 rejected |

At the actual primer lengths 16, 20, 21 and 41, the additive law forced at least 27, 24, 25 and 1 off-inventory cells respectively under C, in either frame. The corresponding bounds under B were 32, 40, 41 and 66. At the three signed-menu phrase lengths, all phase groups failed under C, giving respective bounds of 16, 20 and 21 in either frame. Each lower bound counts disjoint failed groups, with at least one off-inventory cell in every failed group.

For example, when the additive primer is at least as long as every body, canonical cell 20 is entirely within the primer segment. Its observed set of distinct ranks is `{10,12,14,29,33,60,77}`. No circular translate of B contains all seven ranks. The same witness is at encrypted clock 19 if glyph 66 is an indicator. This refutes the fixed-alphabet version even when the unused tail of the primer may have any length. Shorter lags have their own witnesses in the case rows.

### Verse double check

The phrase-length and numeric runs each checked 14,775,568 setting–window combinations by two independent counting routes. The phrase-length rerun reproduced the first receipt's counts exactly. Both menus used the same 792 paired nine-body draws. Every required body length retained some windows free of forced doubles in each tested stratum. For the longest body, the fraction of surviving windows in the phrase-length menu ranged from 16.8% to 64.6% across editions, runos, frames, normalizations and settings. These are counts of overlapping windows in two specific editions.

| Verse menu | Language | Joint-zero checks under addition, verse / shuffle | Joint-zero checks under either Beaufort sign, verse / shuffle |
|---|---|---:|---:|
| 16, 20, 21, 41 | Finnish | 6 / 1 | 0 / 1 |
| 16, 20, 21, 41 | English | 39 / 6 | 3 / 1 |
| 15, 19, 20, 39 | Finnish | 4 / 1 | 0 / 2 |
| 15, 19, 20, 39 | English | 23 / 2 | 8 / 1 |

Each count is out of 1,584 packet–setting checks for that arm, with the same packets reused across lags. The marked adjacent pairs also replayed under the W004 ranks and a permuted rank order. Source packets with zero forced doubles can still have rank-dependent doubles. The verse result gives conditional frequencies and leaves contiguous verse viable through this test for every length.

## Limits

The literal result covers the printed phrases and their reversals, the stated couplet, the W004 chart and the declared resets and signs. The broader shape result assumes one common reset primer, one fixed rank order and entirely in-inventory text. A wider encoding, a different rank order, a different reset or an altered feedback operation remains open. Surviving shape settings provide neither a text nor a verified key. A rank-free forced double eliminates only the particular source window and lag under the assumed forward law. Every shape and verse inference is deterministic or descriptive for its fixed inputs. Readability was assessed by inspection, and the null review was a prespecified selection from the full decoded control suites.

## Next

Further primer lists would only extend the same finite menu. If an independent source specifies a different glyph-to-rank mapping, test that one chart against the primer-independent support condition before a new literal run. Estimated cost 30–45 minutes.

WORK_SUMMARY id=W088 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
