# W270 — Try the orb-room creation sequence as three running keys (Codex worker, GPT-6.2 Sol, 2026-12-04T06:38:04Z–2026-12-04T06:50:10Z UTC)

## Result

The eight BLOOD/WHITE/YOLK schedules and twelve controls produced no sustained English or Finnish in the nine Eye messages.
Both shuffle controls reached higher letter-and-space counts than the best Eye setting, and their selected outputs were unreadable.
Treating glyph 66 as an indicator still produced no readable text under the eight primary schedules. Every output re-encrypted and replayed the physical pupils exactly.
Even arbitrary register advances with the same lane assignments force 68–100 cells outside the tested mixed-case prose alphabet. Allowing digits removes that alphabet obstruction, leaving other cipher constructions open.

## Test as fixed before running

Recorded at 2026-12-04T06:39:18Z before opening either derived Eye file, generating plants or running the menu. The orb-room lore gives the English component names and the white-west/yolk-east contrast. Friedman’s cyclic-primary-key example motivates using separate clocks but supplies no particular register rule for Noita. W095 used the game's actual lines as substitution cribs. W004 tested distinct literal words under the printed one-seventh clock. Targeted ledger and research-map searches found no record of this three-register trial. [Queue](IDEA_QUEUE.md#w270--try-the-orb-room-creation-sequence-as-three-running-keys) · [F2213-48](../gather/GATHER_2213.md#information) · [F2257-50](../gather/GATHER_2257.md#information-session-4-additions) · [W095](WORK_W095.md) · [W004](WORK_W004.md)

A58 has the closest earlier general proposal. Its arbitrary shared-position-key bound required a consecutive plaintext rank interval of at least 66 in its no-feedback scope. W270 fixes distinct East/West schedules, also tries plaintext feedback, and reads all 83 ranks in the existing W004 alphabet. [A58 ledger](../IDEAS.md) · [Earlier interval bound](../../REPORT.md#eliminated-hypotheses-and-useful-negative-results)

Use the two derived Eye files, in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Drop raw index 0 as a fixed separate frame per panel, retain body cell 0 (glyph 66) in arithmetic, and reset at that cell for every panel. Use increasing numeric trigram values from the full 83-glyph body inventory as ciphertext ranks. Use W004's exact 83-character plaintext alphabet, `A–Z` then `ÅÄÖ` then ordinary space, followed by unused printable ASCII in code-point order through 83 entries. Keep every output character unchanged.

The eight primary settings cross two assignments, two signs `s ∈ {+1,−1}`, and two step rules. The lore assignment uses BLOOD/WHITE/YOLK for West and BLOOD/YOLK/WHITE for East, and the exchanged assignment reverses their placement. Let `t` count from zero, `j=t mod 3`, and `k` be the current letter rank of the word at list position `j`. Decode `p=(c−s·k) mod 83` and advance just `j` by either one or `1+(p mod 5)`, reducing by its word length. All clocks start at zero. The controls are eight same-side settings (both sides use the same order, both choices of order, signs and steps) and four uninterrupted concatenations (both sides cycle the same 14-character concatenation, both orders and signs, taking one letter per cell). The 20 settings are literal and fixed. No phase, word, framing, alphabet, or parameter is estimated from decoded output.

Before Eye access, qualify each setting with three nine-body supplied-key packets on a nonidentity synthetic 83-glyph chart. Use the complete canonical lengths already published in W004 before its additional indicator removal. Include bilingual prose, all-rank coverage, and feedback-stress sequences. Require exact recovery of every character and wrapped access to every letter in each scheduled register or concatenation. Exercise both short tail lengths and selected-register-only advancement, with a hand-computed known-answer trace as well as a separate encoder that computes each lane's cursor from cumulative plaintext-derived steps. Rebuild the three physical pupils per emitted label using the separate column/residue coordinate map, retaining and replaying the raw frame. Validate all source CSV values/digits, JSON triangles, pupils and canonical order using the coordinate map and the existing corpus routines. Require independent all-nine forward replay of every Eye and null setting, including raw frame and every pupil coordinate, and abort on a failed check.

Draw 39 matched shuffled packets, using Python `random.Random(20261203270)` and consuming one 64-bit seed per whole-packet attempt. Fix each body's first 24 cells and raw frame. Shuffle each remaining suffix with the existing histogram/no-adjacent-double rejection sampler, keeping lengths, label counts and all within-body no-doubles, including across the prefix boundary. Reject the entire attempt on a bad boundary. Use at most 100 whole-packet attempts per null and the existing 10,000 attempts per suffix. Run the entire menu on each null. For each of the 20 settings choose the null packet with the greatest number of `A–Z/ÅÄÖ/space` characters over all bodies, first accepted draw winning ties. Count that fraction only to select nulls and describe the outputs. Read every complete Eye body and all nine bodies of each selected null in their original spacing and punctuation. This is a literal decryption trial without a statistical readability threshold or a p-value.

Success requires coherent English or Finnish in at least two complete bodies, coherent continuation of at least one full sentence or intelligible multi-clause passage in a third body, and independent exact all-nine replay under the same setting. An isolated word or phrase earns no credit. Apply the same reading criterion to the selected nulls. Stop widening if credible text appears, verify it and place it with the rule and settings at the top. With all checks passed and zero qualifying Eye settings, report NOTHING for these literal schedules. Failed qualification or a cutoff leaves affected settings unresolved. No fitted recovery or planted-case gate is part of this test.

Writes are limited to this note, `scripts/work/W270/`, `results/work/W270/` and `generated/work_W270/`. Use `corpus.py`'s read-only functions because its main routine rewrites the derived fixtures.

## Follow-up protocols

### Follow-up 1 — Preserve each of the three lane histograms in the shuffled tails

Fixed at 2026-12-04T06:42:55Z after the main run and before generating or reading any lane-matched null. The primary schedules read the three residue classes separately, while the initial null allows their glyph counts to move between lanes. Fix the frame, prefix 24, and each panel's three separate suffix glyph multisets. For each of 39 packets, independently shuffle the three lists per panel and weave them back in their original positions. Resample all three lists for that panel if weaving introduces an adjacent double, including at the boundary. Use `random.Random(20261203270 + 270)`, consuming draws in packet, panel, attempt and lane order, with at most 10,000 attempts per panel. Stop this comparison on a cap. Independently check fixed prefix, position-lane histograms and no-doubles from the full reconstructed packet, and independently forward-replay and place pupils for all 20 settings on all 39 packets. Check the sampler against an exhaustive tiny distinct-multiset null and a boundary-specific malformed case before drawing full packets.

Reuse the previously sealed Eye texts and their scores. Within the 20-setting menu report the observed maximum basic-alphabet count and both null ranges after maximizing over all settings separately per packet. Record the inclusive count of packet maxima at least as large as the Eye maximum descriptively. Select one setting and packet jointly at the largest null count, ties by earlier packet and then earlier setting, and read every body of that packet. An Eye maximum inside both ranges leaves the count unexceptional by this diagnostic. Even a separated count cannot certify readability. This follow-up adds a control for the same fixed reading test.

### Follow-up 2 — Bound prose-alphabet compatibility with arbitrary register advances

Fixed at 2026-12-04T06:42:55Z before evaluating any of these support bounds. Four nested plaintext repertoires use ranks from the unchanged W004 alphabet. Start with `A–ZÅÄÖ` and space, then allow ordinary sentence punctuation `.,!?'-:;"()`, then allow the available lowercase `a–o`, then add digits `0–9`. For each of the four interleaved assignments and each constant sign, allow any letter in each scheduled word at every visit, independently. This gives a necessary alphabet condition for arbitrary starting offsets, pauses, jumps or internal clock resets with that fixed route. Also allow any letter from the union of the three words irrespective of the route, under either constant sign or a sign that can vary cell by cell. Each relaxation is evaluated on the whole body, on body cells 1 onward, and on body cells 24 onward. Position parity and lane remain on the canonical clock for all slices. The route-free bound also applies after trimming and restarting.

Compute allowed ciphertext ranks by adding the allowed alphabet ranks to the relevant signed key-letter set modulo 83. For each scope and panel count glyphs outside this support and the longest consecutive compatible interval. A positive count certifies that a fully supported text in that scope is impossible. Zero means the condition admits the stream, with clock feasibility unknown. Keep every failure coordinate in the compact receipt for the scheduled-lane tests and route-free broadest sign relaxation. Independently enumerate the inverse relation for all 83 ranks, and check violations against finalized rank bitsets and the physical CSV digits. Qualify against exact encodings of supported synthetic texts and single-cell mutations with one known out-of-support glyph. This calculation relaxes the clock and reports only necessary conditions. It does not choose phases, keys or alternate plaintext. These alphabet conditions leave readable texts that permit symbols outside the specified repertoires to the original literal read.

### Follow-up 3 — Test W004's indicator convention as a fixed framing alternative

Fixed at 2026-12-04T06:45:40Z, after reading the primary and control outputs and before running this framing alternative. The other results did not produce text, and W004's rank convention was originally used with glyph 66 outside its cipher payload. Test exactly the eight W270 primary settings and the one alternate framing that preserves both raw index 0 and glyph 66 as passthrough cells and starts all registers at zero at raw index 2. Keep the chart from the full canonical 83-glyph body inventory. Verify independent forward emission, the two distinct leading triangles, and all pupils. Before Eye access for this follow-up, qualify one complete fresh nine-body supplied-key packet under each setting, exercising every register wrap and checking that the body-cell-0-as-data decoder does not recover the planted payload even if its first output is discarded. Use independent source-name and coordinate checks as in the main trial.

Use 39 full nulls, seed `20261203270 + 2·270` and the original shuffle method, keeping the first 25 canonical body cells (the indicator plus 24 payload cells). Replay both frames and every pupil on all settings, and read every Eye body and all bodies of the best null per setting with the original alphabet-fraction selector. The same coherent-text and exact all-nine requirements apply. Zero closes this alternate convention for the eight primary schedules. There is no search over where to start.

## What was run

Use Python 3.9.6 from the repository root. Start times are UTC. Each entry used one CPU process, with the two independent follow-ups running concurrently.

| Entry point | Start | Script seconds | Coverage |
|---|---|---:|---|
| `python3 -B scripts/work/W270/screen.py --qualify` | 06:41:53 | 1.36 wall | Two hand traces and 540 supplied-key bodies |
| `python3 -B scripts/work/W270/screen.py` | 06:41:57 | 6.28 | Repeated qualification, 20 Eye settings and 780 null settings |
| `python3 -B scripts/work/W270/followups.py lane-nulls` | 06:44:52 | 4.61 | Tiny sampler check and 780 lane-conditioned null settings |
| `python3 -B scripts/work/W270/followups.py support-bounds` | 06:44:52 | 0.57 | 160 supported plants, 308 single-cell faults, and 44 Eye support configurations |
| `python3 -B scripts/work/W270/indicator.py` | 06:46:35 | 2.20 | 72 supplied-key bodies, eight Eye settings and 312 null settings |

The canonical rank chart was exactly 0–82. The nine body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. The raw frames were 50, 80, 36, 76, 63, 34, 27, 77 and 33. All bodies began with glyph 66, kept in the main arithmetic. The read-only corpus routines and a separate coordinate grouping agreed on all 1,036 triangles, including all 3,108 pupil positions and orientations. The inverse clock used mutable per-word cursors. The independent forward replay used cumulative plaintext-derived advances on separate strided lanes and scattered the emitted base-five digits back to the original rows. [Main script](../../scripts/work/W270/screen.py) · [Replay](../../scripts/work/W270/replay.py) · [Main receipt](../../results/work/W270/screen.json)

The main qualification recovered all 540 planted bodies across the prose, all-rank and feedback-stress packets. Each of the 468 register instances in the stress packets visited every word position after wrapping. The 39 prefix-24 shuffles accepted after 45 whole-packet attempts, changed 784–799 of the 811 unfixed body cells, and preserved all per-body counts and no-doubles. The most attempts for an individual shuffled suffix was 18. The primary run replayed 7,200 Eye and null bodies, covering 821,600 body cells and 2,486,400 pupil positions including the frames. Full generated outputs are under `generated/work_W270/scratch/`, which the repository ignores. The receipt pins their digest and both input files.

## Results

I read all 180 Eye and 180 selected null bodies in the main menu. Zero bodies contained sustained readable English or Finnish. `+` denotes subtraction of the current key rank and `−` denotes addition on decryption. Counts below cover all 1,027 decoded cells, counting only A–Z, Å, Ä, Ö and space. Every setting passed independent all-nine replay. [Complete Eye and selected null outputs](../../results/work/W270/selected_outputs.json)

| Assignment | Sign | Advance | Eye count | Null count range | Selected null draw |
|---|:---:|---|---:|---:|---:|
| Lore | + | Unit | 367 | 335–377 | 3 |
| Lore | + | Plaintext feedback | 367 | 346–386 | 5 |
| Lore | − | Unit | 369 | 352–389 | 15 |
| Lore | − | Plaintext feedback | 378 | 356–388 | 25 |
| Exchanged | + | Unit | 358 | 344–380 | 1 |
| Exchanged | + | Plaintext feedback | 379 | 351–392 | 12 |
| Exchanged | − | Unit | 359 | 337–379 | 1 |
| Exchanged | − | Plaintext feedback | 380 | 348–387 | 19 |
| Shared WHITE then YOLK | + | Unit | 365 | 347–380 | 27 |
| Shared WHITE then YOLK | + | Plaintext feedback | 377 | 355–402 | 12 |
| Shared WHITE then YOLK | − | Unit | 365 | 343–382 | 21 |
| Shared WHITE then YOLK | − | Plaintext feedback | 375 | 345–384 | 4 |
| Shared YOLK then WHITE | + | Unit | 360 | 338–383 | 24 |
| Shared YOLK then WHITE | + | Plaintext feedback | 369 | 338–387 | 5 |
| Shared YOLK then WHITE | − | Unit | 363 | 354–394 | 6 |
| Shared YOLK then WHITE | − | Plaintext feedback | 383 | 351–404 | 10 |
| Concatenated WHITE then YOLK | + | Unit | 353 | 354–393 | 7 |
| Concatenated WHITE then YOLK | − | Unit | 366 | 351–389 | 28 |
| Concatenated YOLK then WHITE | + | Unit | 370 | 353–391 | 20 |
| Concatenated YOLK then WHITE | − | Unit | 343 | 349–386 | 39 |

### Follow-up 1 — Lane-conditioned shuffles

The seven-cell exhaustive control admitted two distinct sequences. Both appeared in the seeded sampler controls, and the explicit prefix-boundary fault was rejected. All 39 full draws preserved the three lane histograms and changed 764–789 suffix cells. The maximum was 25 tries for a panel. All 7,020 null bodies re-encrypted and replayed exactly.

| Selection across all 20 settings | Range of packet maxima | Packets matching or exceeding the Eye maximum of 383 |
|---|---:|---:|
| Prefix and panel histogram held | 372–404 | 26/39 |
| Prefix and each panel's three lane histograms held | 379–396 | 33/39 |

The larger null score came from lane-conditioned draw 16 with shared BLOOD/YOLK/WHITE, the negative sign and plaintext feedback. I read all nine bodies. None was readable. [Follow-up scripts](../../scripts/work/W270/followups.py) · [Lane null receipt and selected text](../../results/work/W270/lane_nulls.json)

### Follow-up 2 — Alphabet obstructions

The independent inverse bitsets and the forward rank sets agreed on all ranks and reproduced each violation from the raw CSV digits. All 160 supported plants passed, and each of 308 single-cell faults was located exactly. The scheduled-route rows give the minimum and maximum of the lower bounds over all eight combinations of the four interleaved assignments and two signs. Each combination uses the same assignment and sign across all nine bodies.

| Allowed plaintext | Scheduled-route violations, all cells | Violations after cell 23 | Longest compatible interval anywhere |
|---|---:|---:|---:|
| Uppercase, ÅÄÖ and space | 460–481 | 359–369 | 12 |
| Add ordinary sentence punctuation | 203–233 | 154–171 | 34 |
| Add lowercase a–o | 68–100 | 62–72 | 65 |
| Add digits | 0 | 0 | 136 |

Every panel has at least four forced off-repertoire cells in the mixed-case scheduled-route arm. If the only extra characters are digits, those positions require digits. With free choice of any of the key letters at every cell and a fixed sign, the punctuation-inclusive uppercase arm still has 47 or 23 incompatible cells for the `+` or `−` sign respectively. After dropping the first 24 cells, those counts are 44 and 23. Letting both the key letter and sign vary independently per cell leaves 63 incompatible cells for uppercase and space, and none when ordinary punctuation is added. Thus the broader relaxation loses its power on the more permissive alphabet. [Coordinate-level support receipt](../../results/work/W270/support_bounds.json)

### Follow-up 3 — Glyph 66 as an indicator

All 72 planted outputs recovered exactly and all 216 registers showed complete post-wrap visits. The canonical decoder recovered zero alternate-frame bodies after its first decoded character was removed. The 39 alternate shuffles accepted after 42 total attempts, changing 777–792 of 802 unfixed cells. The eight settings replayed 2,880 Eye and null bodies with the raw frame and indicator intact, including their separate pupils.

I read all 72 Eye bodies and 72 selected null bodies. None contained sustained readable English or Finnish. The Eye counts were 346–384 of 1,018 payload cells. The highest Eye count was the exchanged assignment with `+` and unit advance. Across the 39 shuffles, maxima over the entire eight-setting menu ran from 374 to 401. [Indicator trial](../../scripts/work/W270/indicator.py) · [Indicator receipt and reviewed outputs](../../results/work/W270/indicator.json)

## Limits

The literal result covers the declared 20 canonical settings and the eight primary settings with the alternate indicator convention. The alphabet proof assumes the W004 rank map and the same three literal words. Within scheduled routes it relaxes every clock update and starting phase. Digits admit all ciphertext ranks in the broadest tested repertoire, and the support test has no way to decide whether such a stream can be realized by one clock or read as language. Readability was judged by full inspection and the character counts are descriptive. No keys were fitted and there was no owner recovery-gate run.

The work ended before the hour after completing the fixed menu, a stricter shuffle, the arbitrary-advance support bounds and the one framing sensitivity grounded in W004. The literal settings have no unresolved cells. Additional resets, spells or keyword choices would need a new premise connecting them to the orb-room story.

## Next

If an independent source specifies how the three egg components advance a clock, replay its worked example and establish the expected rank sequence before any new Eye trial. Estimated cost 30 minutes.

WORK_SUMMARY id=W270 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
