# W015 — Test and read the capped pupil-run format (Codex worker, GPT-6.2 Sol, 2026-12-03 08:24:45–08:29:21 UTC)

## Result

All 15 choices for the count slot and the digit for five failed on the nine marker-stripped Eye bodies.
Every slot had adjacent equal-payload pairs that required different digits to mean five.
The planted controls behaved as expected, and all 199 matched shuffle packets also failed.
The counterexamples close the fixed-slot, shared-cap format in the published traversal. Other traversal and encoding rules remain open.

## Test as fixed before running

Fixed 2026-12-03 08:26:28 UTC, before opening the Eye CSV or JSON. Use `data/derived/trigrams.csv` in published index order and cross-check its values and base-5 triples against `data/derived/messages.json`. Follow `data/README.md` and the established marker framing: remove raw index 0 from each of E1, W1, E2, W2, E3, W3, E4, W4 and E5. Retain the shared opening beginning at body index 0. Use the same positions in the published up and down triples and compare each forward neighbor within its own body, including across physical row pairs. Do not compare across bodies.

Use the 15 choices in [I2146-1](../gather/GATHER_2146.md#ideas): pick one count slot (1, 2 or 3) and one digit (0–4) meaning five, shared by all nine bodies. Preserve the order of the other two slots as the payload. Canonical encoding takes the largest possible chunk of each maximal source run until it is exhausted. For consecutive equal payloads the first count must therefore be five. Eliminate each choice at its first violation in natural body and index order. Report the full count of applicable neighbor pairs per slot, per-body counts and each first counterexample. An independent check will project the published JSON digit triples directly and confirm the contacts and first violations.

Before opening the Eye data, check all 15 choices on separately assembled tagged `5+1` and `5+5` positives, an illegal `4+2`, and a boundary control with `4` and `2` in separate bodies. Also compare the pair rule to expansion and canonical recoding on all two-trigram streams (125² × 15). `5+5` is legal for canonical counting and intentionally has a repeated full trigram. The matched null is 199 packets of separate within-body, full-glyph multiset shuffles, rejecting any proposal with adjacent equal full trigrams. Use Python `random.Random(20261203015)`, a fresh copy for each proposal, and a cap of 10,000 proposals per body per packet. Record per-choice survival and the fraction of complete null packets with any of the 15 choices surviving. This null preserves body lengths, trigram histograms and no doubles, and breaks opening and other order structure. A capped sample gives UNKNOWN for the null comparison.

For every surviving Eye choice, assign lengths 1–4 to the remaining digits in ascending 0–4 order. Interpret the ordered payload as the zero-based rank `5*a+b` in `ABCDEFGHIKLMNOPQRSTUVWXYZ` and expand all nine bodies. Read the expansions as printed, without dropping letters or fitting any mapping. Independently recode maximal equal-letter runs in chunks of five plus the final residual and require exact body-by-body trigram replay. Grade zero survivors as NOTHING for this format. A survivor with vacuous support or unreadable expansion retains only the necessary condition and is UNCLEAR. A SIGNAL requires sustained, coherent Finnish or English in multiple bodies under one setting and exact replay of all nine bodies. Mere null rarity supplies no readable lead. Failed controls or input validation block the screen. No fitted key or recovery gate is part of this test.

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found no prior test of this predicate. [CHECK_2146](../check/CHECK_2146.md) distinguishes it from A24, which read lengths of runs of binary classes, and the [October image screen](../RAPID_FIRE_MARATHON_20261025.md), which used literal color/count pairs to fill a rectangle. I2144-2 concerns separate visits, while W015 compares consecutive payloads in a single fixed traversal.

## What was run

Ran `python3 -B scripts/work/W015/capped_pupil_runs.py` with Python 3.9.6. The screen reused the published CSV loader and marker trim in `scripts/fa2101_glyphs.py`. The call ran from 08:28:31 to 08:28:36 UTC on 2026-12-03, with 4.637 seconds measured in the script. It took 3.573 seconds for controls, 0.032 seconds for the Eye screen and replay, and 1.033 seconds for shuffles. The [JSON receipt](../../results/work/W015/capped_pupil_runs.json) records every equal-payload Eye contact, all 15 first violations and the outcomes of all 199 null packets.

## Results

All 15 planted settings accepted `5+1` and `5+5`, rejected `4+2`, and accepted `4` and `2` in separate bodies. The pair rule agreed with independent expansion and canonical recoding in all 234,375 two-trigram cases, of which 226,875 were canonical.

The Eye screen covered 1,027 body trigrams and 1,018 within-body neighbors. The independent JSON projection agreed on all 1,036 raw trigrams, every applicable contact and every first violation.

| Count slot | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 | Applicable neighbors | Leading digit counts for 0, 1, 2, 3, 4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 1 | 4 | 2 | 2 | 3 | 4 | 5 | 5 | 4 | 30 | 13, 7, 8, 2, 0 |
| 2 | 1 | 3 | 4 | 6 | 8 | 5 | 3 | 2 | 6 | 38 | 6, 4, 11, 11, 6 |
| 3 | 4 | 1 | 5 | 6 | 5 | 8 | 7 | 4 | 7 | 47 | 9, 12, 7, 10, 9 |

The first violation for each nominated digit is listed below. Both indices in each pair are zero-based body indices. Add one to get the corresponding CSV indices.

| Count slot | Nominated digit for five | First violating pair | Trigrams | Equal payload | Actual leading digit |
| --- | --- | --- | --- | --- | --- |
| 1 | 0, 2, 3, 4 | E1 63–64 | `110`, `010` | `10` | 1 |
| 1 | 1 | W1 31–32 | `000`, `100` | `00` | 0 |
| 2 | 0, 1, 2, 4 | E1 96–97 | `133`, `143` | `13` | 3 |
| 2 | 3 | W1 48–49 | `144`, `134` | `14` | 4 |
| 3 | 1, 2, 3, 4 | E1 24–25 | `310`, `312` | `31` | 0 |
| 3 | 0 | E1 77–78 | `131`, `133` | `13` | 1 |

The entire 15-choice menu had a survivor on 0/199 null packets. Null counts of applicable neighbors ranged from 16–46, 23–61 and 32–71 for slots 1–3 respectively. All 1,791 body draws completed in 7,215 proposals, with a maximum of 36 for one body draw. The literal-read stage had zero eligible candidates.

## Limits

The rejection follows from the equal-payload condition alone. It covers any assignment of the shorter lengths and any fixed naming of payload pairs under one shared count slot and one shared digit for five. Traversals other than published order, orientation-dependent fields and noncanonical chunking remain open. The shuffle comparison is descriptive and conditions only on body lengths, per-body trigram histograms and no doubles.

## Next

If an independent clue gives a reason to use different count fields for up and down triangles, screen the 225 pairs of orientation-specific settings with orientation-preserving shuffles. About 20 minutes.

WORK_SUMMARY id=W015 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
