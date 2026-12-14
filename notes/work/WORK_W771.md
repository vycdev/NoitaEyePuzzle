# W771 — Is the same-clock glyph excess tied to the clock? (Claude Opus agent, claude-opus-5-5, 20:05–21:18 UTC)

## Result
Tested whether the extra equal glyphs that unrelated messages show at the same position (W758F's post-hoc 75
against 43) belong to equal positions, by counting matches between messages at every offset from −30 to +30 against
a null that shuffles each message's own glyphs while keeping the shared openings, copied stretches and no doubles.
Counted once per group of identical messages and outside the near-copy windows, the same position has 46 matches in
2,874 comparisons against 36 expected (p = .06); offset ±7 is as high (scan-corrected p = .26) and offsets 1–3 are
slightly low, so the fixed rule gives **UNCLEAR**. The pre-registered power check failed: a cipher whose key really
follows the position, with an excess the size of the eyes', is recognised in only 12% (English) and 20% (Finnish) of
planted packets against the required 80%, so this test cannot say whether the eyes' small excess is tied to the clock.
Most of the post-hoc lead fades under the fixed counting: 12 of the 75 cells were in copy windows and the rest are
about 10 events above the matched null. Descriptively, W758F's shared-tape cursor raises offsets 1–3 as much as
offset 0, which the eyes do not show, but that comparison was not in the fixed rule. Nothing was decoded and no
cipher family is excluded.

## Test as fixed before running
Written about 20:15 UTC, before any code computed a lag profile, a permutation null or a plant on any data. Spec: `### W771`
in batch 48 of `notes/work/IDEA_QUEUE.md` (base commit fac608bf8) plus the batch 46–48 headers. Tier 1, structural
count test, no key, no decryption, no fitted recovery, no gate.

**Not independent (stated up front).** This is a pre-registered test of a post-hoc lead found on the same nine
messages: W758F's 75 same-clock equal glyphs between unrelated panels against 43 for uniform labels with the same
opening tree (p ≈ .004), and W765's 67 cells / 46 distinct (clock, glyph) events against 42.4 expected. Those numbers
were chosen after looking, so the lag-0 excess itself cannot be re-tested freshly here; its p against the new null is
reported but carries the earlier selection. What is new and was never computed before: (1) whether the excess is
specific to lag 0 or spread over small or all clock offsets, and (2) a structure-matched within-panel permutation
null (N1). Eye facts seen before this note: the published fork masks (batch 47 header), the panel lengths, the shared
opening lengths, the atlas passage coordinates, and the W758F/W765 lag-0 totals above. No lag ≠ 0 count has been seen.

**Inputs.** `data/derived/messages.json`, natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, every glyph re-derived from the
base-five digits of `data/derived/trigrams.csv` (W765's loader, unchanged); raw clock c = index into `values`
(c0 = dealt first symbol). `results/eye_passage_context_atlas_20261029/ATLAS.json` (18 passages; coordinates are
zero-based half-open in body `values[1:]`, so body index b is raw c = b + 1; offset = second start − first start).
D and the stops from `results/work/W671/deck.json`. Kalevala: `data/reference_texts/kalevala_english_pg5186.txt`
and `kalevala_finnish_pg7000.txt` through W758F's `w758flib.book` (Gutenberg START/END trimmed, NFC uppercase,
runs outside the alphabet → one space), alphabets EN27 = A–Z + space, FI30 = A–Z ÅÄÖ + space.

**Reproduction first.** Run W758F's `supp2.py` eye count and its uniform null code (seed 758011, 4,000 packets)
and W765's `desc_glyph.py` unchanged; they must give 75 of 3,575 cells / null mean 42.9 and 67 cells / 46 events /
expectation 42.4. If not, stop and report.

**Structure (a function of the packet's glyphs plus fixed declarations; applied identically to eyes, nulls and plants).**
- Groups and eligibility starts: G1 = {E1, W1, E2} after c55; G2 = {E4, W4, E5} after c42; every other pair after
  c2. Near-copy windows (W765): E1/W1 c25–55; E4/E5, E4/W4, W4/E5 c21–42.
- Slots: union-find on nodes (panel, c), c ≥ 1. Join (p, c) and (q, c) when p and q are equal on c1..c (opening
  tree), and, inside a declared window of the pair, when their glyphs at c are equal (copy positions). A slot is one
  structural glyph shared by its member panels. c0, c1, c2 are fixed (never permuted; c1 = 66 and c2 = 5 are common).
- Must-differ constraints: adjacent clocks within every panel (no doubles, including c2/c3); for every panel pair,
  their first difference after the common opening; inside every window, every unequal position.
- Permutation units: slots with c ≥ 3 grouped by member set (the exact set of panels containing the slot). Permuting
  inside a unit keeps every panel's glyph multiset, the opening tree and the copy windows.

**Cells, events, statistic.** For lag L ≥ 0, an ordered panel cell is (p at clock t, q at clock t + L), p ≠ q, both
clocks present, t ≥ 3, and t > start(p, q) and t + L > start(p, q). Each maps to the slot pair (a, b) =
(slot(p, t), slot(q, t + L)). Excluded: any slot pair contained in one panel (a same-panel comparison; at L = 0 this
is "identical through the clock"; at L ≠ 0 it removes within-panel comparisons inside shared openings). A cell is the
distinct slot pair (unordered at L = 0, ordered at L > 0); an **event** is a cell whose two glyphs are equal. So a
coincidence counts once per pair of classes, and copy-window duplicates count once. Counting both orders of every
panel pair makes the profile exactly symmetric, E(−L) = E(L); I compute L = 0..30 and treat the 61-lag profile as
the mirror image. **Atlas cells:** a cell is set aside (reported separately, not in the primary statistic) if some
panel pair (p ∋ a, q ∋ b) is an atlas passage pair aligned at that cell (p = X at body index i ∈ [a1, b1) and q = Y
at i + (a2 − a1), or the mirror). E(L) = events / cells at lag L, primary variant (atlas cells excluded).
- Z0 = (E(0) − mean of E(L) over the 54 signed lags 4 ≤ |L| ≤ 30) / their sample sd (ddof = 1).
- rank0 = 1 + #{L ≠ 0 among the 60 signed lags: E(L) ≥ E(0)} (ties count against lag 0); "first" means rank0 = 1.
- S3 = sum of E(L) over 1 ≤ |L| ≤ 3 = 2(E(1) + E(2) + E(3)).

**Nulls.**
- N1 (decision null), 9,999 draws: Markov swap sampler on the eyes' slot structure. Each of 9,999 independent chains
  starts at the observed arrangement and runs B = 20 sweeps (one sweep = one proposal per permutable slot). Proposal:
  a permutable slot i uniformly, then j uniformly among the other slots of i's unit (symmetric); accept iff every
  must-differ constraint touching i or j holds after the swap. The stationary law is uniform on the valid
  arrangements. **Mixing checks (must pass):** (i) on toy structures small enough to enumerate (two to three panels,
  shared opening, a window, 5–9 slots), the sampler's arrangement frequencies match exact uniform enumeration
  (chi-square p > .001 on each of 4 toys); (ii) 2,000 extra eye chains run to 2B sweeps: means of E(0), S3 and Z0 at
  B and 2B differ by < 0.1 null sd and two-sample KS p > .01 for each; (iii) the share of permutable slots holding a
  value different from the start is reported. If (ii) fails, B doubles (40, then 80) and the failure is reported.
- N3 (continuity), 9,999 draws: uniform labels on the same slot structure (Gibbs sampler, same sweeps: resample one
  free slot uniformly among the 83 values not used by its must-differ neighbours; stationary law uniform on valid
  labelings). Reported only.
- The header's 8 relabelled-glyph packets (`random.Random(7711)`) and 8 random-deck packets (`random.Random(7712)`;
  D[0:74] uniformly permuted) must give identical E(L) for all L (equality-only statistic; the deck is not used); code
  checks only.

**Decision on the eyes (fixed now, the queue's rule; empirical N1 percentiles, numpy linear quantiles).**
- CLOCK-TIED (a SIGNAL candidate under the Tier 2 rules): E(0) > N1's 99.9th percentile of E(0), rank0 = 1, and S3
  inside N1's [2.5%, 97.5%] range of S3 (inclusive).
- else CURSOR-LIKE: S3 + E(0) > N1's 99.9th percentile of S3 + E(0), and rank0 > 1.
- else NOTHING for a clock tie: rank0 > 1 and Z0 < 2; also report whether the excess over N1 is flat across lags.
- else UNCLEAR.
- **Power gate:** if the power check below fails, the verdict is UNCLEAR whatever the eyes show.
In every case list the clocks and panel pairs carrying the lag-0 events.

**Scan and variant correction.** The primary decision uses one variant and one pre-named lag (0); "rank0 = 1" already
requires lag 0 to beat all 60 other signed lags. Also reported: p0 = (1 + #{N1 E(0) ≥ eye E(0)})/10,000 (carries
the earlier selection), and a scan-corrected p_scan = share of N1 draws whose largest standardized lag excess
max_L (E(L) − N1 mean(L))/N1 sd(L) over L = 0..30 is ≥ the eyes' largest. Two secondary variants are descriptive
only, with Bonferroni × 3 on their lag-0 p: (i) atlas cells included; (ii) raw panel-pair cells (no class
deduplication, W758F-style).

**Plants and power check (fixed now).** 200 packets per arm and language (EN27, FI30). Each has the eyes' lengths,
the eyes' c0, c1, c2 verbatim (frame c3; letters from c3), the eyes' opening tree in the plaintext (W765's
`plant_letters` rule: copy the tree parent's letters before the first-difference clock, redraw the own excerpt until
the letter at that clock differs from every panel sharing exactly that opening) and the copy runs W1 ← E1 c29–32,
c37–49 and E5 ← E4 c25–27, c29–31, c38–40; bodies are independent Kalevala windows (`w758flib.book`).
- (a) Homophonic, no shared state: per packet a random assignment of the 83 glyphs to the A letters with natural
  (frequency) sizes (`w758flib.natural_sizes`), spelling uniform per occurrence among the letter's glyphs other than
  the previous glyph; shared-opening and copy positions copy the source's glyph; a packet with a forced double is redrawn.
- (b) Clock-synchronous, W772's G arm: κ a random balanced class function of the previous printed glyph with c
  classes; per (clock, class) a fresh random injection of the A letters into SD ranks 0..81; the glyph is the SD
  read on D (the deck with the previous glyph removed). **Class count:** for each language separately, c is chosen
  from {2, 3, 4, 6, 8, 12, 16, 24, 41, 83} by a 40-packet pilot per c, as the c whose mean lag-0 excess over the N1
  mean matches the eyes' excess most closely (excess = E(0) − N1 mean of E(0), as a rate; the plant N1 mean in the
  pilot is the unconstrained-permutation expectation, computed exactly per cell from the unit glyph counts).
- (c) Cursor: W758F's T1 tape (every proposal advances Park–Miller and reads B[R(83)]; a letter takes the first
  proposal in its pool other than the bar), B = D, natural pools of the A letters with a random card-to-pool
  assignment, one uniform seed per packet, all nine panels starting from the same state at c3 with bar 5.
- Each plant gets its own structure (same derivation), its own N1 (200 chains, B sweeps) and the same rule; with only
  200 draws its 99.9th percentile and 95% ranges use the normal approximation (mean + 3.0902 sd; mean ± 1.96 sd).
  On the eyes I report the normal-approximation values beside the empirical ones.
- **Pass iff, in each language, (b) is called CLOCK-TIED in ≥ 80% of plants and (a) in ≤ 5%.** Report the mean
  profile of (c) (excess over the plant N1 mean at L = 0, 1..3, 4..30) and its verdict shares.

**Generator subtest (descriptive; run only if the eyes are CLOCK-TIED).** For each lag-0 event (t, g) and each stop
s0 ∈ {1465118639 (D9), 278659395 (D), 1914101305 (poro extra draw)}: s = s0 · 16807^t mod p, r = R(83) =
floor((82 s + floor(p/2))/p); hit if g = r or g = D[r]. Compare total hits with 9,999 random clock shifts (t → t + k,
k uniform in 1..10^6), p = (1 + #{null ≥ eye})/10,000.

**Amendment 20:27 UTC (before any eye statistic, lag profile or null was computed).** Check (i) failed for the pure
swap sampler: on toy 3 the valid arrangements are not connected by single transpositions (a window pair needs two
simultaneous swaps, a panel needs several), so the chain stayed at its start (chi-square p = 0). N1 is therefore a
**penalised swap chain**: the same symmetric proposal, accepted with probability min(1, exp(−3·Δ)), Δ = change in
the number of violated must-differ pairs; its stationary law ∝ exp(−3·violations) is uniform when restricted to
valid arrangements. Each chain starts at the observed arrangement, runs B = 20 sweeps, and is kept only if it is
valid at that fixed time (exactly uniform on the valid set at stationarity); chains are added until 9,999 are kept.
The valid share is reported. Same for the plants' N1. With this change all four toys pass (p = .13–.90 for N1;
N3 Gibbs p = .002–.90, all > .001). Nothing else changes.

**Seeds and caps.** numpy `default_rng(771)` for N1/N3 on the eyes, `random.Random(7713)` + `default_rng(7714)` for
plants. At most two CPU processes. No search, no fit; all counts are finite.

## What was run
Windows 11, Python 3.12, numpy 2.5, at most two worker processes at a time (no solver, no child left running).
Inputs exported from origin/main fac608bf8. Scripts in `scripts/work/W771/` (they read the repository paths when
placed there; `plants.py` and `repro.py` import W758F's `w758flib`, `supp`, `supp2` from `scripts/work/W758F/`):

```sh
python -I scripts/work/W771/repro.py          # W758F's 75/43 with its own code (+ where the 75 cells lie)
python -I scripts/work/W765/desc_glyph.py     # W765's 67 cells / 42.35 (run with W765_DATA pointing at the data)
python -I scripts/work/W771/checks.py         # toy samplers vs exact enumeration (4 toys)
python -I scripts/work/W771/eyes.py 9999 20   # eye profile, N1 9,999 kept, mixing, N3 9,999, decision (280 s)
python -I scripts/work/W771/plants.py pilot EN; python -I scripts/work/W771/plants.py pilot FI   # class count for (b)
python -I scripts/work/W771/plants.py main a EN 0 200   # likewise a FI, b EN 16, b FI 12, c EN, c FI (~540 s each)
python -I scripts/work/W771/compact.py        # results/work/W771/plants_summary.json
```
`w771lib.py` holds the structure derivation (union-find slots, must-differ pairs, units, lag cells, atlas
exclusion), the vectorised counts, the penalised swap chain (N1), the Gibbs sampler (N3) and the exact
unconstrained-permutation expectation used in the pilot. Changes after the note was fixed: the sampler amendment
above (before any eye number); a code fix that drops must-differ pairs between two fixed slots (c0/c1 can coincide
in a relabelled packet, which only tripped an assertion; fixed slots never move, so no statistic changes). The
plant N1 chains were seeded through Python's salted `hash`, so plant packets replay exactly but plant N1 draws
replay only in distribution. The first `plants.py main a EN` call was meant as a 3-packet smoke test but ran the
full 200 packets with the fixed seed; that run is the reported (a) EN arm (no other (a) EN run exists).

## Results
**Reproduction (passed).** W758F: 75 equal cells of 3,575, uniform-label null mean 42.87, P(≥ 75) = .0042 (seed
758011, 4,000 packets). W765: 67 of 3,514 other cells, expectation 42.35, 46 distinct (clock, glyph) events. Of
W758F's 75 cells, 12 lie inside the near-copy windows that this test excludes by its spec (E1/E2 and W1/E2 c46,
c49; E1/W1 c55; E4/E5 c35, c38–40, c42; E4/W4 c24; W4/E5 c22); 63 remain.

**Structure.** 896 slots, 885 free (c ≥ 3), 883 permutable in 15 units (e.g. E1/W1/E2 c3–24: 22 slots; E1/W1
copies: 18; E4/E5 copies: 11; single panels 56–127), 955 must-differ pairs. Cells: 2,874 at lag 0 (unordered),
4,485–5,688 at each lag 1–30 (ordered). Atlas alignments remove 281 cells (lags 1, 2, 3, 5, 9, 10, 12, 25), which hold
1 event (lag 12). The 16 header packets give identical profiles (code check passed).

**Checks.** Toys: N1 chi-square p = .13, .90, .33, .86; N3 p = .90, .85, .002, .21 (all > .001). Eye mixing: means of
E(0), S3, Z0 at 20 and 40 sweeps differ by .008, .014, .012 null sd; KS p = .99, .39, .86; 97.1% of permutable
slots hold a new value; 56% of chains are valid at the recording time. Passed.

**Eyes, primary variant (atlas excluded, one event per pair of classes).**

| quantity | eyes | N1 (9,999 kept) | note |
|---|---|---|---|
| lag-0 events / cells | 46 / 2,874 = .0160 | mean 36.0 (.01253), sd 5.95 events | p0 = .060 (Bonferroni over 3 variants .18) |
| N1 99.9th pct of E(0) | | .01914 = 55 events (normal approx .01893) | eyes below |
| rank of lag 0 among 61 lags | 3 | first in 8.0% of N1 draws | lag ±7: 90 / 5,609 = .01605 |
| Z0 | 2.15 | 95th pct 2.43 | P(N1 ≥ 2.15) = .071 |
| S3 (lags ±1..3) | .0694 | 95% range [.0656, .0849] | inside; lags 1–3 slightly below N1 (mean −.0010) |
| S3 + E(0) | .0854 | 99.9th pct .1042 | p = .67 |
| largest standardized lag | lag 7, z = 2.42 (lag 0: 1.68; lag 4: −2.90) | | scan-corrected p_scan = .26 |
| far lags 4–30 | mean excess over N1 .0001, z = .33 | | flat |

N3 (uniform labels on the same structure): mean 34.5 lag-0 events, p = .037. Secondary variants (descriptive):
atlas cells included, lag 0 unchanged (no atlas cell at lag 0), p = .060; raw panel-pair cells without class
merging, 63 / 3,452 against an N1 mean of 44.4, p = .049 (Bonferroni .15).

**Decision on the eyes (as fixed): UNCLEAR.** Not CLOCK-TIED (E(0) is below N1's 99.9th percentile and ranks 3rd);
not CURSOR-LIKE (S3 + E(0), p = .67); not NOTHING only because Z0 = 2.15 ≥ 2. The excess over N1 is flat across
lags apart from lag 0 (+10 events) and lag ±7 (+18 events over twice as many cells), both inside the scan's noise.

**Lag-0 events (clock: glyph, classes).** c10: 42 E1W1E2/W2; c13: 48 W2/W3; c14: 67 E3/W3; c20: 47 E3/E4W4E5,
W2/E3, W2/E4W4E5; c22: 21 W2/W4E5; c24: 1 E1W1E2/E4W4; c25: 18 W3/E4E5; c29: 81 E1W1/W3; c31: 19 E1W1/W4; c33: 9
W2/W3; c35: 54 W1/E4E5; c38: 48 E3/E4E5; c41: 19 E2/E4; c42: 47 E2/W3; c52: 45 E3/E4; c55: 30 W4/E5; c56: 79 W1/E4;
c58: 26 W4/E5; c59: 49 E1/W2; c61: 57 E3/W4; c63: 6 E3/W3, 50 E4/W4; c64: 71 W4/E5; c66: 34 E2/E5; c68: 47 W2/W3;
c70: 15 E2/W3; c71: 56 E1/E4; c72: 5 W4/E5; c73: 23 W2/E5; c74: 19 E1/W4; c81: 72 E1/E2; c82: 57 W1/E2; c84: 62
W1/E5, 40 W3/E4; c86: 15 E1/W1, 65 E2/E3; c88: 11 W3/W4; c94: 26 E2/E4; c97: 43 E1/W1; c101: 40 W3/E5; c107: 39 W3/E4;
c110: 25 E2/E4, 63 E3/E5; c111: 42 W4/E5 (46 events; 12 involve a shared-opening or copy class).

**Power check: FAILED.** Pilot (40 packets per c, exact unconstrained N1 mean): the eyes' lag-0 excess over N1 is
.00348; EN c = 16 gives .00358 (c = 12: .00475), FI c = 12 gives .00372 (c = 16: .00308), so (b) uses c = 16 (EN)
and c = 12 (FI). 200 plants per arm and language, each with its own N1 (200 chains, 75–89 minimum and about 108 median
valid draws kept):

| arm | language | CLOCK-TIED | CURSOR-LIKE | NOTHING | UNCLEAR | lag-0 excess over N1 (L0 / L1–3 / L4–30) | lag 0 first | median lag-0 z |
|---|---|---|---|---|---|---|---|---|
| (a) homophonic | EN | 1 (0.5%) | 0 | 184 | 15 | .00003 / −.00010 / .00002 | 5.5% | 0.03 |
| (a) homophonic | FI | 1 (0.5%) | 1 | 182 | 16 | −.00000 / .00001 / .00002 | 7% | 0.07 |
| (b) clock, c = 16 | EN | 24 (12%) | 0 | 74 | 102 | .00359 / −.00010 / −.00004 | 55% | 1.71 |
| (b) clock, c = 12 | FI | 40 (20%) | 0 | 71 | 89 | .00397 / −.00015 / −.00003 | 57.5% | 1.84 |
| (c) T1 cursor on D | EN | 1 | 18 | 145 | 36 | .00135 / .00118 / .00031 | 14.5% | 0.60 |
| (c) T1 cursor on D | FI | 4 (2%) | 26 | 138 | 32 | .00173 / .00137 / .00036 | 17% | 0.74 |

(a) stays within the 5% bound, but (b) reaches only 12% and 20% against the required 80%. **So the test cannot tell
a clock-tied excess of the eyes' size from chance, and the verdict is UNCLEAR whatever the eyes show.** For
comparison, a typical (b) plant (median lag-0 z 1.7–1.8, lag 0 first about half the time) looks much like the eyes
(z 1.68, rank 3), and so do a few percent of (a) plants; the profile does not separate them at this size. The cursor
arm (c) shows its own pattern: its lag-0 excess (.0013–.0017) is matched by each of lags ±1..3 (.0012–.0014), with far lags at
.0003–.0004, so a fixed shared tape raises the whole small-offset band rather than lag 0 alone, and 9–13% of its
plants are called CURSOR-LIKE. Descriptive only, not part of the fixed rule: the eyes' lags ±1..3 sit below N1
(S3 excess −.0058). That level is reached by 14–16% of (a) and (b) plants but by only 2.5% (EN) and 1% (FI) of
T1 cursor plants, a hint against W758F's frequency-weighted T1 tape (one model, chosen comparison).
The generator subtest was not run (the eyes are not CLOCK-TIED).

## Limits
- Not independent: the lag-0 excess was found post hoc on the same nine messages (W758F, W765); only the lag profile
  and the within-panel permutation null are new. The lag-0 p = .06 carries that earlier selection.
- Power: at the eyes' excess (about 10 events over 36 at lag 0) a clock-tied plant is detected 12–20% of the time,
  so a clock tie of that size is neither shown nor excluded. Lag 0 has half as many cells as the other lags (one
  unordered pair against two orders), so its rate is noisier and Z0 exceeds 2 in about 10% of null draws; 8% of the
  homophone plants land in UNCLEAR for that reason alone.
- Counting choices: one event per pair of classes (panels identical through the clock, plus equal positions inside
  the declared near-copy windows); eligibility after c55 in E1/W1/E2, after c42 in E4/W4/E5, after c2 otherwise; atlas
  cells set aside. W758F's raw-cell count with W758F's spans differs mainly through the 12 window cells.
- N1 keeps each unit's glyph multiset, the opening tree, the copy windows and no doubles. Its sampler is a
  penalised swap chain (the pure swap chain was shown reducible on a toy); mixing passed the fixed checks, but
  irreducibility on the full eye structure is assumed, not proved.
- Plants: one model per arm (W772's G with one class count, W758F's T1 with natural pools on D), Kalevala text,
  W765's opening tree and copy runs (the eyes' extra window equalities at E1/W1 c55, E4/E5 c35, c42 are not copied).
  Plant thresholds use a normal approximation from about 100 kept N1 draws; the eyes' empirical and normal 99.9th
  percentiles agree to .0002.
- No decryption, key, fit or gate. Usage stayed at 32–35% of the weekly allowance.

## Next
1. Power curve for the lag profile: rerun arm (b) at c = 4, 6, 8 (100 plants per language) to find the lag-0 excess
   at which this test reaches 80%; any clock-tied model predicting less cannot be tested by offsets. About 20 minutes.
2. Retire the same-clock glyph excess as a stand-alone lead: counted once per class outside the copy windows it is
   46 against 36 (p = .06, scan-corrected .26, with lag ±7 as high). Use model-specific same-clock floors instead
   (W772's history arms), which need no lag profile. No extra cost.

WORK_SUMMARY id=W771 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=73
