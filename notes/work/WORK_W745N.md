# W745N — Does the W745 two-reader swap-tape fit also fit null messages? (Claude Opus agent, claude-opus-5-5, 14:32–15:40 UTC)

## Result

**NOTHING: the W745 two-reader swap-tape fit is generic.** The identical pipeline (same code, menu, search order and
budgets, stop at the first verified witness) also found a verified two-reader witness for **19 of 19** null packets made
by randomly relabelling all the eye glyphs, and for **16 of 18** resolved packets that keep the real glyphs but use a
different random Park–Miller deal (two others were rejected at the pair filter, one hit the CPU cap). So the W745 fit says
nothing about the eyes or about deck D: almost any packet with the eyes' shared-opening structure fits. No stage of
the pipeline separates the eyes from the nulls. This does not exclude the swap tape as the real cipher; it shows that
compatibility with this flexible two-reader rule is not evidence for it.

## Test as fixed before running

Fixed at 14:41 UTC, before any null input was generated or run; the number of nulls per family was fixed after the eye
cost measurement (see the line marked *N fixed*), still before any null ran. Tier 1, W745N only.

**Question.** [W745](WORK_W745.md) found that the swap-tape model (the deal's 82 recorded swaps replayed as a cyclic tape,
a 37-slot reader bank {1+((lo−1+i·step) mod 82)}, emit the requested card's slot r, swap it with slot zero, then advance the
tape by a count chosen by the ordered pair (previous reader, current reader)) admits a verified witness for all nine
panels. W745 gives no null rate. This item measures how often the identical pipeline also fits matched null inputs.

**Pipeline (unchanged code, unchanged menu, unchanged budgets).** The W745 sources at origin/main c531cf108 (scripts/work/W700,
W724, W745) are copied and patched by `scripts/work/W745N/patch.sh` only where they hard-code eye facts: the generator state
234899046, the tape period of 4,484 turns, the eye-only receipt assertions (c0 = D[74..82], c1,c2 = 66,5, 198 blocks,
95,382 starts) and the intermediate paths. Every patched line is printed by patch.sh. With the real seed, period and
`W745N_NULL=0` the binaries are the W745 programs. Compiled with g++ -O3 -std=c++17 in WSL Ubuntu (x86-64, Ryzen 9 5950X);
W745 used clang++ on an ARM Mac, so split counts may differ while decisions must not. Stages, per input:

1. W700 shared-history viability for all 26,240 settings (2 directions × 40 steps × 82 lo × 4 frame/preload cells), every
   phase of the tape period. W724 rebuild CPU cap 1,470 s (its own deadline).
2. W724 pair filter, then its independent physical confirmation, each with W724's deadline 1,780 s minus the rebuild CPU.
3. W745 joint two-reader decision with the conflict-directed order and restart schedule (seed 745), remaining phase
   intervals shortest first then block index and low endpoint, ≤ 200,000 splits per interval, decide CPU cap 1,400 s,
   **stop at the first verified witness**. A witness counts only if the native forward replay and the independent Python
   replay (`verify()` from W745 decision.py, with seed and period as parameters, advances over an anonymous pipe, nothing
   written) both reproduce all nine panels, including frames, and every repeated ordered pair agrees.

**Outcome per input.** FIT = verified two-reader witness. NOFIT = proven at some stage: zero shared starts, or every start
rejected by the pair filter and confirmed physically, or every remaining interval proved impossible with a checked cover.
UNKNOWN = any stage reached its cap (rebuild, pair, confirmation, decide time) or an interval hit the split cap without a
later witness. The per-null CPU cap is exactly these W745 budgets (about 3,200 CPU s in all). Per-stage counts are
recorded for every input: independent and shared history blocks/starts, pair-filter group/single rejections, unresolved
starts and intervals, confirmation count, decide intervals visited, starts proved impossible, splits and outcome.

**Null families (each runs the full pipeline above with the same menu).**

* (a) **Relabelled glyphs.** Python `random.Random(7450001)`; null k uses the (k+1)-th `shuffle` of 0..82 as a permutation
  π and replaces every glyph of all nine panels by π(glyph), including c0 and the shared c1,c2 = 66,5 (both frames use
  them: c0 is the c1 preload card, 5 the c3 preload card). Deck D, its tape and period 4,484 are kept. Every isomorph,
  fork, rejoin, shared opening and the no-double property survive exactly; the glyph-to-deal link is broken.
* (b) **Other deals.** Real glyphs. Park–Miller states drawn in order by `random.Random(7450002).randrange(1, p)`, dealt by
  the same rounding rule (j = floor((i·s + floor(p/2))/p), i = 82..1). The tape is that deal's 82 swaps and the phase menu
  is that deal's full period 82·T (T = order of one tape turn), as W745's menu is the full period of D. A drawn state is
  replaced by the next draw only if the unchanged bitset code cannot represent its period (T divisible by 32, so the
  tick count is a multiple of 64, or T < 8); replacements are listed. T varies by deal (2,000 random states: median 1,504,
  90% below 19,380; D has 4,484), so the number of starting phases differs per null; it is reported per null.
* No third family (none was both cheap and clearly matched).

**Success rule (per family, on resolved nulls = FIT or NOFIT; UNKNOWN excluded and reported).**
If at least half of the resolved nulls in a family FIT, the W745 fit is generic for that family: verdict NOTHING for W745
as evidence. If no resolved null in either family fits and each family has at least 19 resolved nulls, report a candidate
SIGNAL with the exact rank p-value 1/(n+1) per family (the menu is the full W745 menu of 26,240 settings × every phase).
Anything in between is UNCLEAR. Descriptive only (no verdict credit): the eye's rank among the nulls of each family for
shared starts, pair-filter survivors and decide outcome, to say where in the pipeline the eyes and nulls part, and the
fit rate in family (b) split by T ≥ 4,484 versus T < 4,484.

No plaintext, language, count table, schedule or reader string is produced or retained. No fitted recovery or gate run.

*N fixed* at 14:45 UTC after the eye run (349 CPU s: history 118.8, pair filter 208.9, confirmation 20.7, decide 1.1): **19 nulls per family** (relabel 0..18, deal 0..18), 15 run concurrently on 16 physical cores, each under the W745 budgets above. The 19 deal states (all accepted, none replaced) have T = 1040, 3416, 588, 630, 270, 462, 210, 396, 140, 2652, 228, 2530, 6042, 2145, 1404, 340, 125400, 1204, 3920.

## What was run

Reproduction: `bash scripts/work/W745N/reproduce.sh` (Linux or WSL with g++ and python3, from the repository root). It
extracts the W700/W724/W745 sources and inputs at c531cf108, applies [patch.sh](../../scripts/work/W745N/patch.sh)
(receipt of every changed line: [patch_receipt.txt](../../results/work/W745N/patch_receipt.txt)), builds with
[build.sh](../../scripts/work/W745N/build.sh), runs [run.py](../../scripts/work/W745N/run.py) on the eyes and
[launch.sh](../../scripts/work/W745N/launch.sh) on the 38 nulls, then [summarize.py](../../scripts/work/W745N/summarize.py).
run.py reproduces W724 prepare.py/prepare745.py and W745 decision.py stage by stage with the seed, period and file
locations as parameters; on the eye input it asserts every W700/W724/W745 receipt number.

* **Step 1, eye reproduction (alone on the machine).** All eight W700 history cells matched results/work/W700/history_{1,-1}.json;
  independent 1,192 blocks / 2,943,537 starts, shared 198 blocks / **95,382 starts**; pair filter 51,036 group and 391 single
  rejections (**51,427**), all confirmed physically; 43,955 starts left in 1,062 intervals of 116 blocks, widest 179. The
  decision visited (block 4, 61,380) no, (24, 154,946) no, (24, **338,790**) **yes** after 1,792 splits and 2 restarts, the same
  split count as W745 despite the different compiler. Witness: reverse order, c3, preload, lo 49, step 25; 1,009 emitted
  glyphs, 1,000 advances, 907 visits, 679 distinct ordered pairs, 321 repeated uses, 184 pair types repeated at distinct
  prefixes, 68 zero and 64 full advances, both replays exact. Cost (CPU s): history 118.8, pair filter 208.9 (W745: 114.7 on
  the Mac), physical confirmation 20.7, decision 1.1; 349.5 in all. The eye was rerun on the final binaries under full
  load: identical counts and witness, 495.9 CPU s.
* **Nulls.** 19 relabelled-glyph and 19 other-deal inputs, 15 at a time, each a full independent pipeline run. Total CPU for
  the 38 nulls: 17,068 CPU s (largest single null 1,780 s, the capped deal 16); about 50 minutes wall from first launch to the last result, including the two restarts below.
* **Two code corrections during the null runs (no rule, menu, budget or null input changed).** (1) The first launch was
  stopped after about two minutes: the other-deal binaries did not compile because an unused routine for the 79-swap
  reduced tape carries a static check tied to the real period (4,484·79 mod 64 = 60), and build.sh did not stop on the
  compile error. The check was made eye-only and build.sh now fails on any compile error; nothing from that launch was
  kept. (2) In the second launch seven nulls (deal 4, 6, 7, 8, 9, 10 and relabel 4) stopped with an assertion inside
  W745's native forward replay (forward.hpp), which rebuilds the frame glyphs as D[74+j], 66, 5 instead of reading them
  from the panel. That replay runs only after the search has found a witness. The two lines now copy the frame glyphs
  from the panel (identical for the eyes), and every run except deal 3 (already finished at the pair stage, which does not
  use that code) was rerun from scratch on the corrected binaries, the eye included.

## Results

**Eye reproduction.** Exact, on both builds (counts in *What was run*).

**Outcome by family** (each null a full pipeline run; *FIT* = verified witness with the native and independent Python
forward replays both exact on all nine panels including frames, and every repeated ordered pair agreeing).

| Family | Runs | FIT | NOFIT | UNKNOWN | Decided at |
|---|---:|---:|---:|---:|---|
| (a) relabelled glyphs, deck D | 19 | **19** | 0 | 0 | decision 19 |
| (b) real glyphs, other deal | 19 | **16** | 2 | 1 | decision 16; pair filter 2 (deal 3, deal 17); pair-filter cap 1 (deal 16) |

By the fixed rule, at least half of the resolved nulls fit in **both** families (19/19 and 16/18), so the W745 fit is
generic: **verdict NOTHING for W745 as evidence**. No rank p-value applies. Family (b) by period: 15 of 17 resolved deals
with T < 4,484 fit, and the 1 resolved deal with T ≥ 4,484 (T = 6,042) fits; the UNKNOWN deal has T = 125,400 (10,282,800
phases), its pair filter stopping at W724's 1,780 CPU s deadline with 1,200,638 shared starts.

**Where the eyes and nulls differ: nowhere.** All numbers are per packet, over the full 26,240-setting menu.

| Stage | Eyes | Relabelled nulls (19) | Other-deal nulls (19) |
|---|---:|---|---|
| Shared history starts | 95,382 | 42,730–195,358; 10 above the eye, 9 below | 147–1,200,638; 6 above, 13 below |
| Shared starts per tape phase | 0.259 | 0.116–0.531 (same D) | 0.0015–8.48 |
| Left after the pair filter | 43,955 | 20,965–103,127; 12 above, 7 below | 0–284,902; 6 above, 12 below |
| Intervals to first witness | 3 | 1–9 (median 2) | 1–15 (median 1) |
| Splits to first witness | 1,792 | 152–200,230 (3 needed more) | 149–7,962 (2 needed more) |
| Distinct ordered pairs in witness | 679 | 652–717 | 665–712 |
| Repeated pair uses, all agreeing | 321 | 283–348 | 288–353 |

The eye lies inside every null range at every stage. Its witness took more splits than most nulls (16 of 19 and 14 of 16
needed fewer); this is descriptive, not a test. The two deal NOFITs are the two packets with the fewest shared history starts
(206 and 147); the pair filter rejected all of them. One relabelled null (relabel 9) hit the 200,000-split cap on its first
interval and found a verified witness on the second, which counts as FIT under the fixed stop rule. The per-null table is
[runs.csv](../../results/work/W745N/runs.csv) and the rule evaluation [summary.json](../../results/work/W745N/summary.json);
the eye receipts are [eye.json](../../results/work/W745N/eye.json) (final binaries, under load) and
[eye_solo.json](../../results/work/W745N/eye_solo.json) (the timed solo run). Only aggregate witness counts are kept: no
advances, count table, schedule or reader string was written.

## Limits

* The rule and both null families were fixed before any null ran, but two code faults surfaced during the runs and were
  fixed (see *What was run*); neither touched the menu, the budgets or any null input, and every affected run was redone
  from scratch on the corrected binaries.
* Family (b) is only loosely matched in menu size: a random deal's tape period is usually shorter than D's (median T of
  these 19 deals 1,040 versus 4,484), so most other-deal nulls had fewer starting phases than the eyes and still fit.
  Family (a) is exactly matched (same deck, tape, period and all structural properties of the glyphs).
* Each run stops at the first verified witness, as W745 does, so this measures whether a fit exists, not how many starts
  fit. With 35 of 37 resolved nulls fitting, the eyes cannot stand out on existence however many more nulls are run.
* The result is about the W745 family only (two readers choose a free 0..82 count, 37-slot banks of this arithmetic form,
  the deal tape, c1/c3 frames, preload or not). It says nothing about smaller count laws, other tapes or other ciphers,
  and it does not exclude the swap tape; it removes the W745 fit as evidence.
* g++ on x86-64 instead of clang++ on ARM. The eye run reproduced W745's decisions and split count exactly; CPU per stage
  differs (pair filter 208.9 s here against 114.7 s on the Mac). The W745 CPU deadlines were kept unchanged, so the one capped
  null (deal 16) might have finished on a faster machine.
* No plaintext, language or readability was involved or claimed; no fitted recovery or gate run.

## Next

* W745's own smaller family, count = previous-reader term + current-reader term mod 83 (83+83 unknowns instead of up to
  1,406 free cells), on the same menu **with the relabelled-glyph null built in from the start** (eye plus 19 relabels).
  run.py and patch.sh here make the null side cheap: about 400–800 CPU s per null on this machine, about 30 minutes wall
  on 15 cores, plus the 60–90 minutes W745 estimates for the new decision stage. Not run.
* Before any further compatibility-only result in the swap-tape line (W700/W724/W745 descendants) is read as evidence, run
  at least 8 relabelled-glyph nulls through the same code (about 10 minutes wall on 15 cores with these scripts).

WORK_SUMMARY id=W745N verdict=NOTHING readable=no gate=none eye_data=yes minutes=68
