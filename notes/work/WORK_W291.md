# W291 — Frozen eye run for W265 (Codex worker, GPT-6.2 Sol, 2026-12-04T20:16:18Z–2026-12-04T20:23:08Z UTC)

## Result

The one authorized W265 Eye run completed within budget and found zero legal routes among 14,400 order pairs.
Three support checks agreed on 648 out-of-palette cells among the 1,027 body glyphs, including the first glyph of every body.
The selector emitted no plaintext or key. The nine frames and all body ranks agreed across the two input reconstructions.
This closes W265's fixed ascending chart, palette, zero-origin clock and interleaved-rail model on the canonical bodies. Other clocks, alphabets and framings remain untested.

## Test as fixed before running

Recorded at 2026-12-04T20:17:45Z, before opening the two Eye inputs. W265 passed the owner gate with 4/4 exact synthetic recoveries and eight unreadable matched nulls. Targeted ledger and research-map checks found the motivating I2163-2 and I2151-4 ideas and no prior Eye execution of this exact test. W167 uses whole-body ragged column passes and occurrence tags. W004 removes glyph 66 for a different clock law. W291 is the held-back Eye transfer for W265, using W265's fixed framing and keeping 66. [W265](WORK_W265.md) · [W167](WORK_W167.md) · [W004](WORK_W004.md) · [Freeze](../../results/work/W265/freeze.json)

- Check the five frozen file pins, W265 protocol digest, Python version, source normalizations and splits, score table digest and both thresholds before invocation. If the generated table is absent, execute the exact W265 `audit.py restore-model` procedure in a mirror under `generated/work_W291/` to keep all writes in W291's owned paths. The original solver and frozen copy must match byte for byte. Preserve the frozen invocation flags, relative paths and stdin interface in the mirror.
- Construct a single opaque packet with only ID and ciphertext. From `data/derived/trigrams.csv`, read E1, W1, E2, W2, E3, W3, E4, W4, E5 by explicit zero-based index. Save and remove only each raw index 0 frame. Require all nine raw-index-1 glyphs to be 66 and keep them. Map the sorted union of the 83 body labels to ranks 0–82. From `data/derived/messages.json`, reconstruct the full physical sequence using alternating upward and downward triangles over paired rows. Independently build the body-only chart and rank rows. Require equality of every raw glyph and triangle record, every saved frame and every body rank. Check the nine frozen body lengths and retain every ragged tail.
- Invoke the frozen selector once. It starts the +1 clock at zero in each body, uses unpadded ten-cell blocks, interleaves two independently permuted five-column rails, and considers the same 14,400 order pairs and two language tables. The frozen CPU cap is 120 seconds. It may score a pair only when its inverse lies entirely in ranks 0–29. Since both rails permute cells after the clock is subtracted, one out-of-palette rank makes all 14,400 pairs infeasible. A candidate is a lead only if the frozen selection, read in full, has connected, meaningful English or Finnish across about 40 consecutive characters or more and independently re-emits every body and its raw frame. Read both distinct language bests in full if any are emitted, even on a threshold abstention. Use the existing literal encoder to verify every emitted best and its raw glyph/frame round trip. A completed abstention with no sustained text is a negative for these settings. A cap, replay disagreement or substantive readable text without the frozen selection is inconclusive. The already-sealed W265 nulls remain the controls for the frozen selection. This is a feasibility and readability decision without a p-value.
- **Follow-up audit.** Independently count the fixed palette violations both by clock subtraction and by constructing the forward images of the 30 allowed ranks at each clock position. Require exact agreement at every cell and with the solver census on a palette rejection. For each offending body, record the earliest offending physical triangle, with one full block and one ragged tail checked on synthetic controls. Before opening the Eyes, use a legal nine-body synthetic packet with unequal rail orders and the same lengths, then corrupt one wrapped full-block cell and one wrapped tail cell in separate copies. Require zero, one and one offending cells respectively and literal replay of all nine original bodies. Validate that positional support is complete by constructing its 30 forward ranks in three ways on the synthetic cases. On the Eye packet, count full-block and tail violations under the same mask and derive the exact minimum number of rank substitutions needed to reach support under the frozen framing. This is a distance certificate for the fixed model. It introduces no new key, frame or clock search, scoring run, or plaintext repair on the Eyes.

## What was run

`python3 -B scripts/work/W291/one_shot.py prepare` checked W265's protocol digest, all five pinned files, both source normalizations, the declared splits and Python 3.9.6. The scoring table was absent. The wrapper copied the unchanged W265 code into a task-local mirror and used read-only input links so that `python3 -B scripts/work/W265/audit.py restore-model` could write only inside W291. The restored 1,025,793-byte table matched SHA-256 `22c97982569fdbacbe9379982981135990021398521d26514cde8f24bcb598fc`. The English and Finnish cutoffs were −2,776,087,847,135 and −2,769,113,137,584, respectively, on the frozen integer scale. [Preflight receipt](../../results/work/W291/preflight.json)

Preflight finished at 2026-12-04T20:20:06Z in 1.772 wall seconds. The indexed CSV and physical reconstruction agreed on 3,108 eyes in 1,036 raw triangles. The saved frame values in natural order were `50, 80, 36, 76, 63, 34, 27, 77, 33`. The body-only chart was exactly 0–82 and each preserved opening glyph 66 mapped to rank 66. The packet contained one opaque ID and the 1,027 ranks in nine rows of lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113. [Preflight receipt](../../results/work/W291/preflight.json)

`python3 -B scripts/work/W291/one_shot.py run` launched the pinned `python3 -I -B -S scripts/work/W265/solver.py generated/work_W265/scoring.json < packet.json` command once at 2026-12-04T20:20:17Z inside the mirror. It returned exit code 0 in 0.260 wall seconds and used 0.221 process CPU seconds against the 120-second cap. The frozen menu contained 120 orders per rail, or 14,400 pairs, and used a common palette for both language tables. The solver accounted for all pairs with one support rejection and performed zero language scores. `python3 -B scripts/work/W291/one_shot.py certify` independently checked the result in 0.317 wall seconds. [One-shot runner](../../scripts/work/W291/one_shot.py) · [Decision receipt](../../results/work/W291/decision.json)

`python3 -B scripts/work/W291/verify_certificate.py` completed the follow-up at 2026-12-04T20:21:59Z in 0.137 wall seconds. It used the read-only row-to-triangle function and 270 literal emissions to reconstruct the fixed mask for every body. The task saved three result files totaling 13,811 bytes. [Independent verifier](../../scripts/work/W291/verify_certificate.py) · [Literal certificate](../../results/work/W291/literal_certificate.json)

### Follow-up — Verify the certificate from physical rows and literal emission

Fixed at 2026-12-04T20:21:20Z, after the frozen run and before the additional check. Verify the decision using the repository corpus parser in read-only mode and the pinned literal encoder, without the archived packet, table, selector or W291's first reconstruction. For each frozen body length, emit all 30 constant plaintexts through one legal pair of unequal orders. Their positionwise union is the full legal support for any order pair, since a constant body is invariant under every rail permutation and every input cell may take any palette rank. Derive a bit mask of unsupported positions directly from physical rows, compare it against the indexed CSV, and require the resulting body counts, tail counts and earliest witnesses to agree with the first audit. Count the unsupported cells beyond the original 24-cell prefix and on either side of the clock wrap at index 83, keeping the original clock position at every site. As adverse controls, change one raw eye in the first downward triangle of a cloned panel and separately swap its first two numeric trigrams, including the frame, in a CSV clone. Require the independent comparison to pinpoint exactly the changed triangle or the two swapped indices. The check verifies the certificate and the significance of the frame alignment without a second Eye invocation.

## Results

| Body | Length | Outside palette | Full-block violations | Tail violations / cells |
|---|---:|---:|---:|---:|
| E1 | 98 | 59 | 55 | 4 / 8 |
| W1 | 102 | 60 | 60 | 0 / 2 |
| E2 | 117 | 76 | 74 | 2 / 7 |
| W2 | 101 | 69 | 68 | 1 / 1 |
| E3 | 136 | 86 | 82 | 4 / 6 |
| W3 | 123 | 77 | 75 | 2 / 3 |
| E4 | 118 | 75 | 68 | 7 / 8 |
| W4 | 119 | 79 | 76 | 3 / 9 |
| E5 | 113 | 67 | 66 | 1 / 3 |
| **Total** | **1,027** | **648** | **624** | **24 / 47** |

At body index zero the clock adds zero, so the first emitted rank must be in 0–29. Each panel's raw index 1 is the downward triangle at `[(1,2), (1,1), (0,2)]` with digits `(2,3,1)`, giving rank 66 under the ascending chart. This single cell per body contradicts every pair of orders. The literal audit also found 503 violations at or after body index 24 and 174 at or after the wrap at index 83, counting all nine bodies. [Decision receipt](../../results/work/W291/decision.json) · [Literal certificate](../../results/work/W291/literal_certificate.json)

For a fixed body index `i`, the allowed ciphertext ranks are exactly `{(i+r) mod 83 : 0 ≤ r < 30}`. Any legal ciphertext must replace each of the 648 ranks outside its own position's set. Those 648 substitutions suffice for palette feasibility because every within-block order pair is a bijection on the cells it reads, including partial tails, and each plaintext cell can independently take any palette rank. This is the exact minimum to reach palette support under the frozen framing and clock.

The legal synthetic control re-emitted 9/9 bodies with zero violations. Separate one-cell corruptions at indices 83 and 135 of the length-136 control registered exactly once each, including the corruption in its ragged tail. The follow-up detected the cloned physical change at raw index 1 and the swapped-frame corruption at raw indices 0 and 1. W265's four exact plants and eight clean nulls are the prior gate evidence. [Preflight controls](../../results/work/W291/preflight.json) · [Literal controls](../../results/work/W291/literal_certificate.json) · [W265 gate](WORK_W265.md#fresh-planted-gate)

The actual selection status was `no_legal_route`, with no legal best output in either language and no selected text to read. The independent raw-frame and rank replay matched all nine panels. Keyed plaintext re-encryption was inapplicable because the legal candidate list was empty.

## Limits

The outcome is an exact support failure for the body-only ascending chart, A–Z/Å/Ä/Ö plus space palette, zero-origin +1 clock, and all registered rail orders. The substitution count is a distance to palette feasibility. Readability and the W265 cutoff would still need separate evaluation on a palette-compatible packet. Changing the chart, body boundary, clock or alphabet would define a different test. W291 used the previously passed gate and ran no new owner gate.

## Next

The fixed menu and the independent physical and literal support checks are complete. Every key fails before scoring, so further ranking or replay under W265's settings would leave the decision unchanged. There is no remaining follow-up within this item.

WORK_SUMMARY id=W291 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
