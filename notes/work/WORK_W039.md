# W039 — Try the previous word’s initial as the next key (Codex worker, GPT-6.2 Sol, 2026-12-03T09:05:39Z–2026-12-03T09:11:47Z UTC)

## Result

The three literal primers produced no coherent English or Finnish under previous-word-initial feedback or the final-letter decoy.
All 54 Eye decodes and 5,346 matched shuffle decodes independently re-encrypted exactly.
The longest Eye run of prose-compatible characters was 17. The shuffles reached 32, and inspection found no sustained passage in any Eye output or selected shuffle output.
This closes the six fixed settings. Other ways a previous word could select the next word’s key remain open.

## Test as fixed before running

Recorded 2026-12-03T09:07:38Z before opening the Eye input. The Eye input allowlist is `data/derived/trigrams.csv`. Use forward trigram order and the natural packet order E1, W1, E2, W2, E3, W3, E4, W4, E5. Drop raw CSV index 0 from each panel. Body cell 0 is glyph 66 and is processed by the cipher. W039 imports W004’s alphabet and sorted-chart conventions. W004’s additional indicator skip was specific to its clock hypothesis. Rank the full inventory of 83 canonical glyphs by increasing numeric value, from zero. The plaintext alphabet is A–Z, Å, Ä, Ö, space, then unused printable ASCII in code-point order through 83 entries. Preserve every character verbatim. [Queue framing](IDEA_QUEUE.md) · [W004](WORK_W004.md)

Try exactly six settings in order. Use IOVE, SAMPO and KOLMISILMÄ in that order, each with initial feedback first and final feedback second. Reset independently in every body to the zero-based rank of I, S or K respectively. Emit plaintext rank `(ciphertext rank − shift) mod 83` at each cell, including the space that ends a run. Immediately after emitting U+0020, set the shift to the first A–Z/ÅÄÖ rank seen since the prior space, or the last such rank in the decoy. Leave the shift in place for runs without an A–Z/ÅÄÖ character, including empty and punctuation-only runs. Lowercase ASCII, digits and punctuation pass through as alphabet symbols and never supply a shift. A space is the only delimiter. The encoding adds the same shift modulo 83. Bellaso’s IOVE example supplies the direction of memory between words. Its within-word tableau progression is outside this fixed additive adaptation. Sampo and Kolmisilmä supply the two lore initials. [F2143-5](../gather/GATHER_2143.md#information) · [Checker 2143](../check/CHECK_2143.md) · [F2253-19](../gather/GATHER_2253.md#information)

Before opening the Eye input, test three authored bodies under every setting on an increasing nonidentity synthetic 83-glyph chart. Use an English passage, a Finnish passage and the edge-case string ` !?  Ä7B  ... ÖZ A o ` with leading, repeated and trailing spaces, a punctuation-only run, rank-zero feedback and lowercase-only `o`. Check hand-computed IOVE vectors for both feedback directions. Require exact recovery of each planted body and exact encoding by a separate implementation that splits the known plaintext at literal spaces, chooses feedback by word slice and encrypts the delimiter with the preceding shift. All other menu settings must change each planted text. For the Eye input, independently parse numeric ranks from the CSV’s base-5 digit strings and verify exact replay against those glyphs. Replay every null body the same way using its shuffled glyph sequence as reference.

Generate 99 null packets in draw order from Python `random.Random(20261203039)`. Use successive 64-bit draws as packet seeds for the existing `constrained_shuffle` routine, preserving per-body lengths, glyph multisets and no adjacent doubles. Keep shared body-leading 66 fixed by shuffling the remainder and redrawing the entire packet if any shuffled remainder begins with 66. Keep the 10,000 attempts per body in the existing routine and at most 100 packet seeds per replicate. Other opening alignments are free to change. Run the entire six-setting menu on each null. For a descriptive comparison, take the longest contiguous string from A–Z/ÅÄÖ, ASCII `a`–`o`, space and `.,!?;:'"-` in any body of a setting. Report the per-setting Eye value and range of null values, and compare the maximum across the whole menu across all 99 packets. For each setting, read the full nine-body null output with the largest descriptive value, breaking ties by earliest draw. This character-set diagnostic does not grade readability or supply a p-value. [Existing no-double sampler](../../scripts/latin_homophonic_search.py)

Read all 54 full Eye outputs at literal spacing and punctuation. A setting qualifies with two complete coherent English or Finnish bodies, at least one full coherent sentence or multi-clause passage in a third body, and exact independent replay of all nine canonical bodies. Read any text claimed as readable. A credible readable lead stops any widening and triggers verification. Zero readable leads with completed controls is NOTHING for the six-setting menu. An incomplete or mixed trial is UNCLEAR. No unknown-key fit or planted recovery gate runs here.

The targeted prior check found I2148-3’s silent word-length deck action, a reciprocal Bellaso tableau trial (958-BE), a word-initial vowel stencil (1032-CASESTENCIL), a prefix word-initial sum (1204-PFXWORD7) and the earlier Space-word-clock83 trial. These use a length, tableau row, vowel class, accumulated sum or within-word position, respectively. The map also records a space-triggered transport test on supplied practice decks. No exact test of this menu surfaced. W039 tests literal previous-word letter ranks as a constant additive shift without a fitted parameter. [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json)

## What was run

One Python 3.9.6 process ran from 2026-12-03T09:10:06Z to 2026-12-03T09:10:08Z, with 1.612 seconds of measured script time. Regenerate from the repository root with `python3 -B scripts/work/W039/trial.py`. The receipt records the input and protocol digests, exact alphabet and chart, seed draw order, and all per-setting diagnostics. The generated transcripts were moved to the repository’s ignored `scratch/` convention within the W039 output directory after the run. Their bytes and digest stayed the same. [Trial](../../scripts/work/W039/trial.py) · [Independent replay](../../scripts/work/W039/verify.py) · [Receipt](../../results/work/W039/receipt.json)

The sorted chart was numerically 0–82. The primer shifts were I = 8, S = 18 and K = 10. The nine canonical bodies had lengths 98, 102, 117, 101, 136, 123, 118, 119 and 113, totaling 1,027. Each length includes the leading 66. The dropped raw frame glyphs were 50, 80, 36, 76, 63, 34, 27, 77 and 33. Reading the CSV numeric values and independently reconstructing them from base-5 digits agreed at every position.

All 18 planted setting–body combinations recovered exactly. Both hand-computed ciphertext vectors matched, and all 90 wrong-setting decodes changed the expected text. The 99 retained shuffles required 109 packet draws and changed 984–1,008 cells per packet. Each preserved all per-body glyph counts and lengths, kept the leading 66 and had zero adjacent doubles. Exhaustive replay covered 6,162 Eye cells and 610,038 null cells across all settings.

## Results

I read all 54 full Eye outputs at literal spacing and punctuation. There were zero coherent complete bodies and zero sustained passages. I also read all nine bodies under each of the six setting–shuffle pairs picked by the predeclared rule. None of those 54 outputs had a coherent body or sustained passage.

| Primer | Previous-word letter | Eye spaces in 1,027 cells | Eye longest run | Shuffle longest-run range | Shuffle read |
|---|---|---:|---:|---:|---:|
| IOVE | Initial | 12 | 17 | 9–20 | 14 |
| IOVE | Final | 10 | 14 | 9–24 | 97 |
| SAMPO | Initial | 16 | 14 | 10–27 | 72 |
| SAMPO | Final | 16 | 16 | 10–27 | 44 |
| KOLMISILMÄ | Initial | 6 | 13 | 9–21 | 77 |
| KOLMISILMÄ | Final | 6 | 13 | 8–32 | 72 |

Across the six-setting menu, the longest Eye run was W2 under IOVE with initial feedback, `SPYX;PÄY-niRA XTC`. The corresponding maxima across the matched packets ranged from 11 to 32, with 51 of 99 reaching at least 17. Initial and final feedback gave identical complete texts on three IOVE bodies and five KOLMISILMÄ bodies because no space occurred under the primer in those bodies. The two SAMPO outputs differed in all nine bodies.

## Limits

The result covers the six deterministic settings with one fixed alphabet, one sorted chart and canonical forward framing. Other plaintext alphabets, chart orders, start ranks, delimiter conventions and within-word progression remain untested. The shuffle comparison preserves the leading glyph, body counts and adjacency constraint, with later shared openings free to change. Human null inspection covered the six selected setting–shuffle pairs. The run-length comparison is descriptive and carries no statistical significance or recovery-gate credit.

## Next

Replay Bellaso’s published IOVE example against its printed rows, then measure whether the documented per-letter progression permits full-length no-double ciphertexts on supplied English and Finnish synthetic text. Estimated cost 45 minutes.

WORK_SUMMARY id=W039 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
