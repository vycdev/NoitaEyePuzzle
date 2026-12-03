# W026 — Test the 42-codeword reused-additive condition (Codex worker, GPT-6.2 Sol, 2026-12-03 08:38:04–08:43:26 UTC)

## Result

The nine Eye bodies have no common legal translation into the fixed 42-word codebook at 99 of 136 body clocks.

All eight synchronized plants fit at every clock, and all eight asynchronous controls have empty clocks.

The Eye count falls within the 91–104 range of the 99 random codebooks, with a lower-tail reference rank of .87.

The first empty clock alone rules out the exact synchronized model with this codebook. Other codebooks and reuse alignments remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03 08:39:49 UTC, before loading the Eye data or generating controls. The inputs are [trigrams.csv](../../data/derived/trigrams.csv), independently cross-checked against the published sequences in [messages.json](../../data/derived/messages.json). Fix natural panel order E1,W1,E2,W2,E3,W3,E4,W4,E5 and the published digit order. Strip the first stored trigram once per panel. Body lengths are (98, 102, 117, 101, 136, 123, 118, 119, 113). Body clock 0 is the first glyph after this frame. At clocks 0–135 use all panels that still have a glyph. Retain the shared body openings, and give repeated glyphs at a clock the same membership test. The already published frame, body lengths and opening geometry inform framing. The new prediction is the existence of a common translation at each clock.

Pre-score validation correction at 2026-12-03 08:42:12 UTC. The initial note assigned 66 to the stripped glyph. The loader's check failed before any Eye scan. CSV and JSON agree that index 0 varies by panel and index 1 is 66 everywhere, consistent with the body convention in [ROWLAYOUT](../ROWLAYOUT_20261126.md). The predeclared slice still drops only index 0.

Let `B = {0, 3, 6, ..., 123}`, with each integer interpreted in canonical three-digit base five. For each clock, exhaust the 125 triples `m` and count those for which every observed glyph `c` at that clock satisfies `c - m ∈ B`, subtracting each digit independently modulo five. The divisibility check applies to the resulting whole integer. Allow a fresh mask at each clock. The only score is the number of empty clocks. The menu is one framing, one digit order and one proposed codebook, with 125 translations per clock. Record counts without choosing an Eye mask or translating any Eye output into text.

Before loading the eyes, generate eight paired synthetic packets with the published body lengths from Python `random.Random(26160)`. Each packet draws a fresh uniform tape of 144 three-digit masks. In the synchronous arm, panel `i` uses tape entry `t` at clock `t`. Its asynchronous partner uses entry `t+i`, with `i` the zero-based natural panel index. Use the same plaintext in each pair. Draw words uniformly from the 42-word book, rejecting a draw if it would repeat the previous ciphertext glyph in either arm. Check that the encoder replays both arms exactly, that the true common masks survive every synchronous clock, that all eight synchronized packets have zero empty clocks, and that at least seven of eight asynchronous packets have an empty clock. Also cross-check every count in both arms by enumerating forward codebook translates. A failed control prevents Eye scoring.

For comparison, draw 99 independent uniform size-42 subsets of the 125 possible triples using `random.Random(26161)`. Each book is fixed across all clocks and scored on exactly the same Eye columns, preserving lengths, occupancy, repeats, openings and adjacency. Report the lower-tail reference rank `(1 + number of random books with at most as many empty clocks as the fixed book) / 100`, including ties. One empty clock refutes the exact synchronized codebook and mask premise and is NOTHING. Zero empty clocks is local feasibility only. Under the Tier 1 rule it is a structural SIGNAL if the reference rank is at most .05, otherwise UNCLEAR. The contrast is specific to the uniformly sampled books and supplies no independent alignment evidence. No phase score, offset menu or recovered-text trial is in scope.

The targeted ledger and research-map check found no prior test combining this codebook, one shared mask and this alignment. Step 1145-DIGIT_ADD used independent quinary pads. The research-map entry with a 42-word bound concerns an injective codebook for global blocks under a different model. The gathered premise and audit are [I2160-2](../gather/GATHER_2160.md#ideas), [CHECK_2160](../check/CHECK_2160.md), and the previous pad work is in [FAMDIV](../FAMDIV_20261106.md).

## What was run

Run `python3 -B scripts/work/W026/screen.py` from the repository root. The completed run used Python 3.9.6 and took 1.791 seconds. It cross-checked the 1,036 CSV glyphs against the JSON, discarded the nine frame glyphs, and scored 1,027 body glyphs. The inverse-mask intersections agreed with direct enumeration of forward translates on all 15,776 clock counts across the 16 synthetic packets, the fixed Eye codebook and the 99 random books. The synthetic replay checked all 16,432 glyphs under their supplied masks. The two initial loader failures stopped before any Eye score. The corrections used the stored panel names and checked 66 at index 1. The script and per-clock receipt are [screen.py](../../scripts/work/W026/screen.py) and [screen.json](../../results/work/W026/screen.json).

## Results

| Input | Empty clocks |
|---|---:|
| Eight synchronized plants | 0 in each |
| Eight paired asynchronous controls | 113, 115, 115, 116, 116, 115, 114, 111 |
| Eyes, fixed codebook | 99 of 136 |
| Eyes, 99 random codebooks | 91–104, median 97 |

Eighty-three of the 98 clocks with all nine panels present are empty. The first empty clock is 2 (zero-based body index). E1, W1 and E2 carry 48 (`143` in base five) and the other six carry 49 (`144`). Subtracting any common mask keeps the first two digits equal across these two glyphs. The second resulting integer differs from the first by either 1 or −4, depending on wraparound of the last digit, so both cannot be divisible by three. This gives a direct certificate for that clock, independently of the random controls.

Of the 99 random books, 86 have at most 99 empty clocks, including seven ties. The frozen lower-tail reference rank is therefore .87. The scan read no candidate text and selected no Eye masks.

## Limits

The contradiction assumes canonical digit order, one mask shared at each equal body index, and the particular multiples-of-three codebook. The 99 random books provide a reference for that comparison. Compatibility with other fixed or changing codebooks, shifted reuse, or other operations is unknown. This screen does not exercise the unknown-key recovery gate.

## Next

If independent evidence specifies a different reuse alignment, freeze that single alignment and repeat the same exact check with matching controls (about 15 minutes after the offsets are supplied).

WORK_SUMMARY id=W026 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
