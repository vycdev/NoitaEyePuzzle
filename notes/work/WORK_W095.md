# W095 — Try the orb-room creation lines as opening cribs (Codex worker, GPT-6.2 Sol, 2026-12-03T12:29:44Z–2026-12-03T12:41:21Z UTC)

## Result

Neither of the two shipped Finnish creation clauses fit any of the 252 fixed placements.
Both clauses require at least one doubled letter under a fixed substitution, and all 1,018 adjacent pairs in the nine canonical bodies are unequal.
The separate Rune I comparison had zero fits in 711 in-bounds placements, including the duck lines without adjacent doubles.
A single mistranscribed glyph or a single internal chart restart cannot account for any fixed-span mismatch.
No readable output or key was recovered. Alternate spellings and encodings remain open.

## Test as fixed before running

Protocol recorded 2026-12-03T12:32:33Z before opening or hashing either Eye input or running controls.

Use only the two complete game clauses from F2213-48, `KESKIKESÄN KUIKKA LENTELI SUON YLLÄ` and `VESILINTU MUNI KOLME MUNAA`. F2213-49 documents a Volume VII number-display correction and supplies no variant of these clauses. Use nine canonical bodies E1,W1,E2,W2,E3,W3,E4,W4,E5 by removing index zero from each stored numeric stream. Cross-check `data/derived/messages.json`, `data/derived/trigrams.csv`, and the numeric values and coordinates reconstructed by the repository's `corpus.triangles` from the physical rows in that same JSON. Test zero-based body starts 0, 1, 4, 8, 19, 23, 24. A frame that extends beyond the body is counted separately and cannot qualify. NFC, uppercase, NFC again, and keep ordinary spaces as a mapped token in one arm or delete all spaces in the other. Keep Ä and Ö as distinct letters. The primary menu has 2 clauses × 2 space arms × 7 starts × 9 panels = 252 nominal placements. [Queue](IDEA_QUEUE.md#w095--try-the-orb-room-creation-lines-as-opening-cribs) · [Game quotes and correction](../gather/GATHER_2213.md#information) · [Body conventions](../../data/README.md)

Keep the contrast separate. From F2216-32 verify three contiguous quote units in Crawford PG5186, the duck arrival line before the ellipsis, the three contiguous shoulder/knee/nest lines after it, and the two egg-count lines. Freeze their three Finnish PG7000 counterparts by the same episodes in local Rune I. The corresponding starts and ends are `Tuli sotka, suora lintu;`, `nosti polvea merestä,` through `sotkalle pesän sijaksi,`, and `kuusi kultaista munoa,` through `rautamunan seitsemännen.`. Preserve the two editions' different line order and vocabulary. Join verse lines with one space and discard verse punctuation, retaining only letters and word spaces before the same NFC/uppercase and space arms. Quoted fragments on either side of the duck ellipsis remain separate. The earth and sky lines concern the aftermath and are left out. This is 6 units × 2 × 7 × 9 = 756 nominal contrast placements. Allow transfer within an edition in the same arm. Score the two editions together as a separate contrast menu. [F2216-32](../gather/GATHER_2216.md#information) · [Crawford PG5186](../../data/reference_texts/kalevala_english_pg5186.txt) · [Finnish PG7000](../../data/reference_texts/kalevala_finnish_pg7000.txt)

For a row of normalized length L, train only on the first floor(2L/3) tokens. A local exact fit requires a one-to-one partial substitution on the entire row, so equality and inequality must agree for all positions. Use the prefix chart to predict every suffix occurrence of an already seen letter. Report space predictions separately and require at least three eligible **letter occurrences**, all correct, for that row to originate a lead. Unseen suffix letters can extend the exact-fit chart. Independently replay full exact rows forward and backward. A directed transfer must link its exact qualifying origin to a full exact row from the same source group and space arm in a different body, at any declared start. Transfer tests the unchanged origin prefix chart on the destination and requires at least one destination letter covered by it. Any new symbols must extend a single injective chart shared by both entire spans. Report fully prefix-predicted destinations separately. The statistic is the number of such directed transfers. Two spans in different bodies are disjoint by construction. Whole-menu nulls retain the actual panel structure, including shared starts.

Before opening the Eye inputs, plant each of the sixteen normalized forms under a legal injection. Require a clean exact fit, exact replay, and every eligible suffix prediction to succeed. Split one of exactly two occurrences of a letter to an unused glyph for an exact one-pair conflict, and check a reverse-direction one-pair conflict on a small all-distinct fixture. Also plant same-chart and disjoint-chart pairs in different panels. Require transfer for qualifying same-chart plants and reject it for disjoint charts even when both spans fit individually. An independent set-of-equations implementation must agree on every local and transfer comparison and direct pairwise checks must verify single-conflict controls. Stop before Eye access on a failed control.

Use 199 null draws from Python `random.Random(20261203095)`. Within each replicate independently shuffle the letter list of each source unit, keeping spaces at the same indices in the spaced arm. Use the identical shuffled letter order in its joined arm. Keep all draws, including accidental duplicates and untouched patterns. For each menu compare its observed transfer count T with its own 199 whole-menu null counts using the inclusive tail (1 + # null T ≥ observed T)/200. Primary SIGNAL requires T > 0, tail ≤ .05 and agreement with independent replay. Primary exact fits without a passing transfer criterion give UNCLEAR. Zero primary exact placements gives NOTHING for the two literal cribs under the declared frames. A contrast observation is reported separately. A failed implementation check yields no scored outcome. A fixed source quote that round-trips is consistency evidence. Only newly obtained sustained text could count as readable and would require independent replay and exact re-encryption. This is a supplied-crib structure screen with no recovery gate.

Prior overlap. The ledger lists I2228-2 as a proposed pattern dictionary and earlier Kalevala trials under periodic shift, autokey, Hutton, and compact-ring rules. The research map's `kalevala-single` screens **whole first-eight bodies** against contiguous windows from the same books under a stationary decoder that allows homophones. W001 and W053 validate comparable fixed-quote equality checks on other sources. None of those tests run the two shipped game clauses with fixed starts and prefix-to-suffix and cross-panel prediction. The book comparison here asks about short spans at named openings, which the full-body negative does not decide. [Ideas ledger](../IDEAS.md) · [Full-body screen](../HOMOPHONIC_KALEVALA_SCREEN.md) · [Research map](../../data/research-map.json) · [W001](WORK_W001.md) · [W053](WORK_W053.md)

Owned writes are this note and `scripts/work/W095/`, `results/work/W095/`, and `generated/work_W095/`. Read only the named inputs, research notes, and exact reusable scripts. No raw-data resynthesis is needed.

## What was run

All commands used Python 3.9.6 with bytecode writes disabled.

| Entry point | Start UTC | Wall seconds | Work |
|---|---|---:|---|
| `python3 -B scripts/work/W095/screen.py --controls` | Before the primary run | <1 | 16 clean plants, 16 single repeat-split plants, 16 same-chart pairs, 16 disjoint-chart pairs, and one reverse conflict |
| `python3 -B scripts/work/W095/screen.py` | 2026-12-03T12:34:28Z | 12.799 | Repeat controls, rebuild 1,036 physical trigrams, and run the fixed menus once with 199 source shuffles |
| `python3 -B scripts/work/W095/transfer_controls.py` | 2026-12-03T12:37:15Z | 90.636 | 64 planted packets and 6,368 conditioned-null packet scores |
| `python3 -B scripts/work/W095/obstructions.py` | 2026-12-03T12:38:03Z | 4.146 | Replay 963 fixed spans and exhaust 5,460 tiny binary cases |

The main implementation uses the repository's existing bidirectional partial-map check, direct equality-relation checker, pairwise comparator, and physical triangle reader. It checks the complete map and prefix predictions against a separate set-of-equations route. Every observed placement also received a direct pairwise check, covering 1,078,281 within-window pairs. Reproduction inputs, source origins, observed rows and null draws are in the receipts. [Main script](../../scripts/work/W095/screen.py) · [Main receipt](../../results/work/W095/screen.json) · [Planted controls receipt](../../results/work/W095/transfer_controls.json) · [Obstruction receipt](../../results/work/W095/obstructions.json)

## Results

| Game clause and spacing | Length | Eligible held-out letters in a clean plant | Valid Eye placements | Exact Eye fits |
|---|---:|---:|---:|---:|
| Loon, spaced | 35 | 8 | 63 | 0 |
| Loon, joined | 31 | 9 | 63 | 0 |
| Eggs, spaced | 26 | 6 | 63 | 0 |
| Eggs, joined | 23 | 6 | 63 | 0 |
| Total | | | **252** | **0** |

No Eye prefix even admitted a training chart in either menu. Both observed transfer counts were zero and both inclusive whole-menu tails were 200/200. All 199 source-shuffled packets had zero training fits, exact fits and transfers for both menus. This null comparison adds no evidence beyond the exact contradictions. No selected outputs were available to read.

| Rune I edition and excerpt | Nominal | Overhang | Tested | Exact |
|---|---:|---:|---:|---:|
| Crawford duck arrival, line 1322 | 126 | 0 | 126 | 0 |
| Crawford nest preparation, lines 1344–1346 | 126 | 45 | 81 | 0 |
| Crawford egg count, lines 1361–1362 | 126 | 0 | 126 | 0 |
| Finnish duck arrival, line 278 | 126 | 0 | 126 | 0 |
| Finnish nest preparation, lines 296–298 | 126 | 0 | 126 | 0 |
| Finnish egg count, lines 310–311 | 126 | 0 | 126 | 0 |
| Total | **756** | **45** | **711** | **0** |

The 45 overhangs were 36 in the 105-character spaced Crawford nest excerpt and nine in its 87-character joined form. Neither edition's duck arrival has an adjacent double in either spacing arm. All four of those forms still fail in all 63 placements each.

### Follow-up 1 — Transfer with adversarial planted panels

Protocol recorded 2026-12-03T12:36:27Z after the fixed screen and before generating or scoring these plants.

Run the unchanged primary menu on synthetic panels only. Use both space arms, eight independent seeded shapes per arm, and four conditions per shape. Each packet has the canonical body lengths reported by the main run. Build each background from independent uniform glyph draws rejecting immediate repeats, sharing its first two glyphs across the bodies before inserting the cribs. Use Python seed 202612039501 plus the shape index, starting at zero, with independent seeds by arm using an offset of 100. Place the loon clause in body index i and the eggs clause in body index (i+3) mod 9 at starts in menu order indexed by i and i+4 modulo 7. A single random injection on their union supplies the reference chart. Reserve unused labels for corruptions.

The shared-chart condition must give exactly two directed transfers and fully replay both different clauses. In the late-chart conflict condition change the egg clause's O assignment to an unused glyph everywhere. Its full window and the loon window must still fit individually. The loon prefix has no O, so every forecast it can make for the egg clause still agrees. The union must fail, giving zero transfers. In the single-occurrence conflict condition split the later occurrence of the first egg letter occurring exactly twice with its first instance in training and its second instance in the suffix. This must preserve both training fits and destroy only the egg fit, yielding zero transfers. In the copy condition replace the egg placement with a second instance of the loon clause under exactly the same chart. It must score two directed transfers, showing that the statistic can register correlated copies of a single supplied line.

Use a second null preserving the quoted letter counts, exact space positions, and the complete adjacent-equality layout in both space arms. Freeze the original doubled-letter positions and their characters, shuffle the remaining letters, and reject proposals with any extra adjacent equality in either arm. Start the two independent source draws from one Python `random.Random(202612039599)` stream, continue until 199 whole-menu draws or a cap of 50,000 proposals per draw per unit, and keep duplicates. Under the uniform proposal law this is conditional uniform sampling over the remaining multiset permutations. Run all 199 through the same full primary menu for each of the 16 shared and 16 copy packets, using the same null draw bank for both. Calculate the same inclusive tail separately for each packet. Power check requires every true shared packet to clear .05 while preserving exactly two transfers, and reports the copy tails as a dependence diagnostic. Failures are method limits. This follow-up supplies neither additional Eye evidence nor recovery-gate credit.

| Planted condition | Packets | Exact rows per packet | Directed transfers per packet | Inclusive tail |
|---|---:|---:|---:|---:|
| Two different clauses under a shared chart | 16 | 2 | 2 | 1/200 each |
| Full local fits with a late O conflict across charts | 16 | 2 | 0 | |
| Single held-out occurrence split | 16 | 1 | 0 | |
| Ciphertext copy of the first planted clause | 16 | 2 | 2 | 1/200 each |

The null bank took 1,931 proposals for the loon clause and 920 for the egg clause, at most 73 for one unit in one draw. Its 6,368 full-menu scores were all zero. The late O control passed the tested loon-prefix predictions at the destination in 16 of 16 packets, and the full two-span chart caught every conflict. The copied span gave the same transfer score and tail as two different clauses in every packet. A transfer count by itself cannot establish independence when panels copy literal material. [Script](../../scripts/work/W095/transfer_controls.py) · [Receipt](../../results/work/W095/transfer_controls.json)

### Follow-up 2 — Obstruction certificates at the fixed spans

Protocol recorded 2026-12-03T12:36:27Z before running the diagnostics.

Keep precisely the in-bounds rows of the fixed menu and the same complete quotes. Rebuild the glyph slices from the archived CSV independently of the primary screen. For each row construct the position pairs where character equality differs from glyph equality. An arbitrary single wrong pairing or mistranscribed glyph cannot explain a row if no one position belongs to every conflict pair. Check that incidence intersection against a fresh exact bidirectional chart test on each row with each single position omitted. This is a sensitivity bound on the exact placements, with no revised crib accepted.

Also count how many internal chart boundaries would be necessary if each resulting interval could have its own fixed one-to-one chart. Every conflict with endpoints i < j requires a cut between i and j. Sort by increasing right endpoint and use the minimum interval-stabbing rule, recording the ordered cuts and the conflicts that force them. Independently compute the minimum number of legal intervals by dynamic programming on prefix-pattern equivalence. Cross-check both against exhaustive partition enumeration for every equal-length pair of binary sequences of lengths 1–6. Compare the one-internal-cut alternative to these lower bounds. No charts are recovered and the outputs cannot promote any placement. For the two primary clauses, record mandatory adjacent-equality positions in each arm and independently count adjacent equal glyphs throughout all nine canonical bodies. This gives an all-start implication only if neither the ciphertext adjacency premise nor the normalized-double premise fails.

Every fixed-span contradiction reproduced from the CSV base-5 digits. Across the 1,027 canonical glyphs, there were zero equalities in 1,018 adjacent pairs. The loon clause requires KK and LL in both arms, and the eggs clause requires AA in both arms. These doubled letters imply zero exact placements at any in-bounds start in any of the nine canonical bodies under the fixed one-character rule. The wider implication follows from the adjacent-pair count and the literal source strings.

| Fixed span | Internal cuts required across placements | Compatible after disregarding one position |
|---|---:|---:|
| Loon, spaced | 7–9 | 0/63 |
| Loon, joined | 7–8 | 0/63 |
| Eggs, spaced | 4–6 | 0/63 |
| Eggs, joined | 3–5 | 0/63 |
| Rune I, all forms | 2–20 | 0/711 |

For the least obstructed primary span, the joined egg clause at E3 offset 23, quote positions 8 and 10 put U on glyphs 35 and 40, positions 12 and 17 put I and E on glyph 2, and positions 21 and 22 put A on glyphs 56 and 67. These three separate conflict intervals force at least three chart boundaries. The script certifies that cuts before quote positions 10, 17 and 22 suffice for that span to be compatible in four separate pieces. That calculation bounds a hypothetical segmentation and produces no decoder. Both cut algorithms agreed with exhaustive tiny partition enumeration, and the single-position check agreed with the two-direction map test. [Script](../../scripts/work/W095/obstructions.py) · [Receipt](../../results/work/W095/obstructions.json)

## Limits

The deterministic result covers the two literal cribs in the declared one-character frames. The adjacent-double argument uses canonical order and the actual spellings in both spacing arms. It leaves other source wording, different units of text, or encoders that can give successive copies of a letter different glyphs open. The Rune I comparison covers only the six named excerpts at the seven named starts. The 45 overhangs are outside the comparison. The transfer sensitivity results describe constructed packets and offer no independent evidence about Eye plaintext.

The fixed menus, independent replay, adjacency-conditioned plant controls, and one-error and one-restart checks exhausted the useful work inside this screen. The exact doubled-letter obstruction makes more offsets redundant. Broader source or cipher changes would be a different test, so this item ended before the hour.

## Next

If a later item authorizes a different cipher rule, specify one stationary homophonic decoder and the same two clauses before running it. Require a held-out shared glyph-to-letter prediction that crosses between the different clauses so a copied span cannot satisfy it by itself. Estimated cost 35 minutes.

WORK_SUMMARY id=W095 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
