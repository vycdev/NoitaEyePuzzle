# W002 — Test marker-selected collision-key phases (Codex worker, GPT-6.2 Sol, 2026-12-03T08:09:55–08:21:28 UTC)

## Result

The raw frame glyphs for E1, W1, and E2 give starts of `(2,0,0)`. The shared glyph 66 is the first body glyph.
All 564,898 settings for those starts failed the three-body intersection test, and independent replay verified every rejection.
The predeclared extension also rejected every setting across all 64 possible start tuples, including the historical equal-phase case.
This rules out the specified sparse-rank collision model on the trio. Other rank sets and cipher rules remain open.

## Test as fixed before running

Fixed at 2026-12-03T08:12:55Z before opening the Eye input or generating controls. Read only the forward `values` for `east1`, `west1`, `east2` from `data/derived/messages.json`. Treat index 0 as a separate marker and retain the whole body from index 1. Use the fixed ranks `Q={0,33,…,58}` in `Z83`, a shared unknown periodic key of period four, and arbitrary independent initial states. At body index `i` and start `d=marker%4`, the clock is `t=i+d`. The raw output is `a*(p_i+p_prev)+k[t%4]` modulo 83 and the collision rule adds one modulo 83 if the raw output equals the previous emitted glyph. The declared menu is all 82 nonzero scales and all `83²` ordered relative offsets, or 564,898 settings per start tuple.

Reuse the old local prefix construction. If `r_i=Σ_{j≤i}(-1)^j c_j`, let `e` range independently from minus the number of positive-sign bump opportunities through the number of negative-sign opportunities at indices `1..i`. Opportunities require `c_j=c_(j-1)+1 mod83`. With `s=a⁻¹`, place the entire set `s*(r_i+e)-(-1)^i*p`, `p∈Q`, on the common clock by multiplying it by `(-1)^d`. Intersect only clocks covered by all three bodies, subtracting independent body offsets with the E1 offset gauged to zero. This permits an arbitrary shared key integral at every common clock and drops consistency between corrections used at different clocks. It absorbs the first correction into the free offset. The calculation uses center membership only.

The prior sparse trio test already rejected equal phase. The research brief `~/eyeloop/RESEARCH_STATE.md` records a common leading glyph, so the prescribed raw-mod-4 rule is expected to be exactly that same constraint after a common clock translation and, if odd, a common negation. Reproduce the prescribed grid at its literal starts for its audit. The new twist tests the old note's open independent-phase variant on the same trio, ranks, rule, and menu. Cover all 64 start tuples in `{0,1,2,3}³` using the 37 representatives obtained by subtracting the minimum start without wrapping. Translating all starts by `d` translates the common clocks and multiplies all centers and offsets by `(-1)^d`, so every translated grid has the same feasibility. Use the literal prescribed grid as its representative when applicable. Thus the intended coverage is 36,153,472 settings with 20,901,226 enumerated for 37 grids. The targeted ledger and map check found I2145-1 as a gathered proposal, the older same-phase calculation, the separate I2157-2 inventory idea, and unrelated deck reset-marker tests. [Prior sparse trio test](../COLLISION_SPARSE_TRIO.md), [Idea check](../check/CHECK_2145.md)

Before opening the Eye input, check every first-rejection entry on literal no-double tiny streams of lengths 7, 8, and 9 over moduli 3, 5, and 7, with fixed ranks `(0,2)`, `(0,2)`, and `(0,3,5)`. Use all 64 start tuples per modulus and every nonzero inverse scale and offset pair. Seed `2145002` drives the streams. Independently enumerate raw prefixes via the actual bump rule and use ordinary modular set intersections and zero-based common-clock indices. Include an inconsistent two-clock center fixture over modulus 5. Generate four true marker-phase plants with seed `2145003`, lengths `(100,103,109)`, starts `(0,1,2)`, `(1,2,3)`, `(2,3,0)`, `(3,0,1)`, markers `28+start`, scales 1, 2, 12, 82 respectively, and four distinct shared key values per plant. Draw each plaintext and initial plaintext from `Q`, and choose independent initial ciphertext states, forcing a first bump in one rotating stream per plant. Compare whole menus on each true framing and on the same tapes framed at phase zero. The known offset in each true planted grid and the actual center at every planted tick must pass. Wrong-phase survival is reported as a diagnostic only. This is an exact falsification test with positive and mismatched-phase controls, with no statistical threshold.

For each Eye grid save first-rejection fingerprints and a covering prefix per scale, with a byte-per-candidate witness for the prescribed grid. Independently reconstruct reachable signed raw sums through the bump rule, then replay all Eye grids by constructing possible offsets from shared center witnesses. Match the first-rejection fingerprints and the prescribed witness bytes. Zero survivors with complete replay excludes the corresponding subfamily. A survivor establishes only that the relaxation passes. `NOTHING` requires zero survivors in all Eye grids and passing validation. Use `UNCLEAR` for surviving settings or incomplete validated coverage. Use `BLOCKED` if the validated Eye test cannot run. A cap is UNKNOWN. No plaintext or key search and no recovery gate.

## What was run

Run from the repository root with Python 3.9.6 and the standard library. The producer imports the prior sparse-trio prefix and intersection routines. The replayer reconstructs the raw options by directly evaluating `raw + [raw == previous]` modulo the modulus. It propagates possible signed sums, then propagates E2 offsets for each W1 offset by enumerating the possible E1 center witnesses. This takes a different route through the constraints from the producer's center rotations. [Producer](../../scripts/work/W002/screen.py), [independent replayer](../../scripts/work/W002/replay.py)

```sh
python3 -B scripts/work/W002/screen.py controls
python3 -B scripts/work/W002/screen.py eye
python3 -B scripts/work/W002/replay.py
```

The frozen `F` condition follows by telescoping the plaintext terms. In the common clock, the actual center is `b_m + F(t)`, where `F(t)=s*Σ_{u=0..t}(-1)^u*k[u%4]` and `b_m=(-1)^d*(p_prev+s*epsilon_0)-F(d-1)`. The ordinary per-clock intersections keep all such centers. Each true plant separately checked the literal emissions and this identity at all 312 body positions.

## Results

The three implementations matched every first-rejection entry on 768 tiny grids and 26,368 settings. Of these settings, 4,438 survived. The inconsistent two-clock fixture rejected all 25 offsets. Controls ran in 35.434 seconds before Eye access.

| True starts | Plaintext scale | Bumps, including first | True-phase survivors | Phase-zero survivors | Phase-zero survivors at true scale |
|---|---:|---:|---:|---:|---:|
| (0,1,2) | 1 | 6 | 230 | 77 | 0 |
| (1,2,3) | 2 | 4 | 2,580 | 910 | 0 |
| (2,3,0) | 12 | 3 | 12 | 0 | 0 |
| (3,0,1) | 82 | 2 | 99 | 0 | 0 |

Each plant retained its true offsets at the true scale. The eight full control menus covered 4,519,184 settings. [Control receipt](../../results/work/W002/controls.json)

The corpus corrected the pre-run reading of the research brief. Index 0 is the visible frame and index 1 is the shared body opener. The derived CSV agreed with all three JSON value sequences in index order in a post-run format cross-check. The prescribed starts differ from the historical common start, so the primary result is new. The predeclared independent-start extension ran as written. [Corpus JSON](../../data/derived/messages.json), [trigram CSV](../../data/derived/trigrams.csv)

| Body | Raw frame | Start | First body glyph | Body length |
|---|---:|---:|---:|---:|
| E1 | 50 | 2 | 66 | 98 |
| W1 | 80 | 0 | 66 | 102 |
| E2 | 36 | 0 | 66 | 117 |

| Eye test | Settings enumerated | Survivors | Common ticks per grid | Prefix covering rejections per scale |
|---|---:|---:|---:|---:|
| Prescribed `(2,0,0)`, clocks 2–99 inclusive | 564,898 | 0 | 98 | 25–43 |
| Equal-start check `(0,0,0)` | 564,898 | 0 | 98 | 33–73 |
| All 37 translation representatives, including both rows above | 20,901,226 | 0 | 95–98 | 8–73 |

Translation extends the last row to 36,153,472 settings across all 64 start tuples. The producer took 145.486 seconds. Independent replay took 58.361 seconds, matched all 564,898 prescribed witness bytes, and matched every first-rejection grid fingerprint for all 20,901,226 enumerated settings. The equal-start row reproduces the older 33–73 prefix range. No candidate plaintext was generated. The four receipts total 797,157 bytes, and the largest file is 564,898 bytes. [Eye receipt](../../results/work/W002/eye.json), [prescribed witness file](../../results/work/W002/marker-first-rejections.bin), [replay receipt](../../results/work/W002/replay.json)

## Limits

The exclusion fixes the forward corpus values, a separate frame, the ranks `Q={0,33,…,58}`, the adjacent-plaintext sum, the stated collision-bump rule, and starts in `0..3`. It allows arbitrary initial states and any common key integral on the aligned clocks. Other rank sets, different relative delays or traversals, and different emission rules remain open. The planted cases validate the necessary condition and its clock convention. They carry no recovery-gate credit.

## Next

Apply the independent-start check to the previously tested consecutive ranks `0..38`, using the prior common-start result as a regression check. Allow about 30 minutes for controls and replay. [Consecutive-rank test](../COLLISION_PERIOD.md)

WORK_SUMMARY id=W002 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
