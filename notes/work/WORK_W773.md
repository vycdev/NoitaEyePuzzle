# W773 — Which remaining families reproduce all the eyes' statistics at once? (Claude Opus agent, claude-opus-5-5, 20:59–21:18 UTC)

## Result
- Tested seven cipher families that earlier items left open (two first-hit tapes, two clock keys that also read a little
  history, three card decks), all started from the deal D with one common reset, against six eye statistics at once: the
  four fork returns, same-clock coincidences between unrelated panels, repeated glyph triples, distinct glyphs per body,
  isomorphic copies at the 18 atlas passages, and the 13-glyph equal run. 32,000 Kalevala plants (1,000 per family,
  language and version), one Fisher/Brown joint p per family. Menu: 7 families + 1 control x 2 languages x 2 versions.
- **Verdict UNCLEAR by the fixed rule.** With the atlas copy premise, the tapes (T1, T4), the single-swap deck U6 and the
  clock-only control are excluded; the half-active near-class swap deck NC50 is compatible (p = .14); the two clock keys
  (G8, HB3) and move-to-front (U2) are only "poorly supported" (p = .003-.04), not excluded. Without the premise the
  clock-only control escapes exclusion (p = .02), so that version fails its own control.
- Plain findings: first-hit tapes print repeated glyph triples at different clocks in every one of their 8,000 plants
  (at least 4, usually dozens to hundreds) while the eyes have none; clock keys can never print the copied passages as
  non-trivial isomorphs; move-to-front almost never gives the 13-glyph equal run; only card decks make the 18 isomorphs.
- The fixed joint rule cannot exclude a family that fails one statistic, however badly (a statistic outside all 1,000
  plants gives only p = .002), which is why the verdict is UNCLEAR. Post hoc, near-class decks with 75-100% of letters
  active fit all six statistics (p = .24-.28). Nothing was decoded; this does not show that the eyes use any of these.

## Test as fixed before running
Written 21:05–21:07 UTC on 2026-12-14 (before the timing smoke run), before any code computed any statistic on the eye glyphs or on any plant.
Eye facts known beforehand, all already published: the equality masks of E1/W1 and E4/E5 (batch 47 header, so the
fork values X = 4, 4, 4, 1 with Q = 4, 13, 3, 3 and the 13-glyph equal run are known), W765's 67 cells / 46 events and
W758F's 75 same-clock coincidences (on slightly different cell sets), the atlas coordinates (S5 = 1 for the eyes by
construction). Not known: S3 (repeated raw triples) and S4 (distinct glyphs per body). Queue spec: `### W773` in batch 48
of `notes/work/IDEA_QUEUE.md` plus the batch 46/47/48 headers. Tier 1 structural test on synthetic plants plus six
numbers from the eyes. No decryption, no fitted key, no gate.

**Inputs (exported from origin/main by exact path).** `data/derived/messages.json` (natural order E1 W1 E2 W2 E3 W3
E4 W4 E5; glyphs re-derived from the base-five digits of `data/derived/trigrams.csv` and compared), `results/work/W671/deck.json`
(D replayed from identity with S = 234899046 and checked), `results/eye_passage_context_atlas_20261029/ATLAS.json`
(18 rows; coordinates zero-based half-open in values[1:], so raw c = index + 1), the two Kalevala texts (batch 46
normalisation, EN27 / FI30, space last), `scripts/work/W758F/w758flib.py` (T1, T4 step code), `scripts/work/W767/w767lib.py`
(U2, U6, NC50 encoders and keys), `scripts/work/W735/w735lib.py` (repeated-triple counter), `scripts/work/W721/w721lib.py`,
`scripts/work/W679/w679.py`, `scripts/work/W766/w766lib.py` (imported by W767's init).

**Families (menu fixed; all start from D at c1 with one common reset for all nine panels, c0 external).**
1. T1 — W758F's tape with replacement on D: every proposal advances s (uniform random start in 1..p−1) and reads
   D[R(83)]; a letter takes the first proposal in its pool other than the previous glyph.
2. T4 — W758F's deck cursor on D: a pointer (uniform random start) walks cyclically through D to the next card in the
   letter's pool other than the previous glyph.
   T1/T4 pools: frequency-weighted ("natural" allocation of W758F, A = K = 27 EN / 30 FI), card-to-pool assignment
   uniformly random per packet. A doubled singleton-pool letter makes the packet impossible; it is redrawn (counted).
3. G8 — clock and predecessor-class key (W772's G arm, c = 8): κ = a uniformly random balanced class function of the 83
   glyphs into 8 classes (sizes 10/11), drawn per packet; at payload clock t the rank is y = Tab[t][κ(g_prev)][x_t],
   Tab[t][class] a fresh uniform injection of the K letters into SD ranks 0..81; the glyph is read by stable deletion on
   D (y-th card of D with the previous glyph removed; first predecessor D[0]).
4. HB3 — per-clock table on the letter and three letter bits: each letter gets one permanent uniform bit per packet;
   y = Tab[t][b(x_{t−1}), b(x_{t−2}), b(x_{t−3})][x_t] (missing history = 0), injective into SD ranks, SD read on D.
5. U2 — W767/W679 move-to-front (print S[r] at the letter's slot r, move that card to slot 0).
6. U6 — W767/W679 single swap (print S[r], swap slots r and r+1 mod 83).
7. NC50 — W767's half-active near-class swap law (`make_key("NC50")`).
   U2/U6/NC50: letter-to-slot table uniform per packet (W767's make_key), start deck D. A key giving an adjacent double
   glyph in any panel is redrawn (up to 200 times, then the plaintext is redrawn; counted).
8. Control d0 — clock-only key: y = Tab[t][x_t], a fresh injection per clock into SD ranks, SD read on D. Must be
   excluded (by the same rule as the families) or the test is broken.
Family classes: clock-synchronous = {G8, HB3}; cursor = {T1, T4}; card deck = {U2, U6, NC50}. Menu: 7 families + d0,
× 2 languages, × 2 versions (with / without the atlas copy premise) = 32 cells; 16 of them are families × language
per version.

**Plants (fixed).** Per family, language and version: n = 1,000 packets (the queue says 500; raised for p-value
resolution, decided now; if a timing smoke run shows the full run would exceed 25 minutes on two processes, n falls
back to 500 before any eye statistic is computed). Nine plaintext bodies with the eyes' payload lengths (len(values) − 1),
built by union-find over (panel, c) positions:
- Opening tree: (p, c) ~ (q, c) for c ≤ s(p, q), the eyes' literal shared prefix length from c1 (all nine share c1–c2).
- Copy runs and forks (W758F supp convention): W1 ~ E1 at every c ≤ 49 outside two edits, edit 1 at c25 and edit 2 at
  c33; E5 ~ E4 at every c ≤ 31 outside edit 3 at c21 and edit 4 at c28. Edit lengths k uniform in 1..4 for edits 1–3
  and k = 1 for edit 4 (k ≤ the eye fork length L = 4, 4, 4, 1). Each edit is a random Kalevala span of length k whose
  first and last letters differ from the reference panel's letters there (header edit model); edit positions are their
  own components.
- Version P (copy premise): the 18 atlas passages are planted as shifted copies, (A, a0 + i + 1) ~ (B, b0 + i + 1) for
  i < length. Version N (no premise): no atlas links.
- Letters: panels are processed in natural order; each gets an independent uniform Kalevala excerpt of its length; a
  position whose component is already assigned (earlier panel or edit) takes that letter, otherwise the excerpt's.
- Required differences (redraw the panel's excerpt up to 50 times, else the packet): for every pair with eye shared
  prefix s < both lengths, the letters at c = s + 1 differ; E1/W1 at c50 and E4/E5 at c32 differ (final partings).
  If a required difference is forced equal by the links, that link set is reported and the packet construction fails
  loudly (no silent repair).
- All nine bodies are encoded from one common state (one key per packet), frame c1.

**Statistics (one code path for eyes, plants, null packets).** Raw c with c0 at index 0; bodies c1..end.
- S1, joint fork probability (W767's T with the packet's own fork lengths): forks f = (E1/W1 from c25, Q = 4),
  (E1/W1 from c33, Q = 13), (E4/E5 from c21, Q = 3), (E4/E5 from c28, Q = 3), windows ending at c49 (E1/W1) and c31
  (E4/E5). X_f = smallest r ≥ 1 with offsets r..r+Q−1 all equal inside the window, else censored. Per family and
  language, F̂_f(x) = share of that family's plants with X_f ≤ x (censored → F = 1). S1 = Π_f F̂_f(X_f). Eyes: X = 4, 4, 4, 1.
- S2, same-clock coincidence events between unrelated panels (W771's lag-0 definition): at each c, panels identical on
  c1..c form one class; a pair (p, q) is eligible at c iff c > 55 when both are in {E1, W1, E2}, c > 42 when both are in
  {E4, W4, E5}, else c > 2. An event is a pair of distinct classes at c with equal glyphs and at least one eligible
  cross pair. (Atlas alignments have nonzero offsets, so none is a lag-0 cell.)
- S3, repeated raw glyph triples outside same-clock copies: W735's count, the number of unordered pairs of triple starts
  (p, t), (q, u) with t ≠ u and equal raw glyph triples (w735lib.pair_count_direct; same-clock pairs, including the
  shared openings and aligned copy runs, are not counted).
- S4, mean number of distinct glyph values per body (c1..end).
- S5, share of the 18 atlas rows whose two glyph windows are isomorphic over the full row length (equality kernels
  equal; literal copies count as isomorphs). Eyes: 1 (by construction).
- S6, longest run of equal aligned glyphs that follows a difference, inside E1/W1 c25..c49 and E4/E5 c21..c31 (eyes: 13).

**Joint rule (fixed).** For family A in language ℓ, with its n plants: per statistic a two-sided simulation p,
p = min(1, 2·min(p_lo, p_hi)), p_lo = (1 + #{plants ≤ s})/(n + 1), p_hi = (1 + #{plants ≥ s})/(n + 1). Fisher
X² = −2 Σ ln p_i over the statistics (S1–S6 in version P; S1–S4, S6 in version N). Calibration on the family's own plants
(Brown's method for dependent p's): each plant's X² is computed with leave-one-out p's against the other n − 1 plants;
X² ~ c·χ²_f with c = var/(2·mean), f = 2·mean²/var from those n plant values; joint p = upper tail of that scaled χ².
A statistic that is constant over a family's plants contributes p = 1 to every plant and its true eye p to the eyes.
Family p = max over the two languages (an exclusion must hold in both; a compatibility needs one). **Excluded iff
p < .001; compatible iff p ≥ .05; poorly supported in between.** The empirical rank of the eyes' X² among the plants'
is reported too (floor 1/(n + 1)).

**Power check (fixed; computed and reported before the eye joint p's).** Confusion matrix per version and language:
the share of family B's plants with joint p < .001 under family A's rule (B's plants scored against A's plants and A's
Brown calibration). The test is informative only if, at .001, every family (and d0) keeps at least 99% of its own plants
(own false-exclusion ≤ 1%) and excludes at least half of some other family's plants. Otherwise the verdict is UNCLEAR
whatever the eyes show.

**Nulls (fixed).** S1–S6 depend only on glyph equalities (and the atlas coordinates), so relabelling the glyphs or
changing the deck cannot change them: the header's 8 relabelled-glyph packets (Random(773)-seeded bijections of 0..82 on
every body glyph from c1, c0 kept) and 8 random-deck packets (D[0:74] uniformly permuted, D[74:83] fixed, Random(7730);
the eyes are kept, so the statistics are identical by construction) are run through the same statistic code as code
checks and must reproduce the eye values exactly. Generic reference: 99 N3 packets (W758F's uniform labels with the
eyes' opening tree): uniform glyphs without adjacent doubles, with every eye equality inside each pair's shared opening
and inside E1/W1 c1..c49 and E4/E5 c1..c31 copied and every eye inequality there kept unequal; Random(77399). Reported:
the share of the 99 N3 packets each family admits (p ≥ .001) and finds compatible (p ≥ .05).

**Decision (fixed), applied separately to version P (with S5) and version N (without S5).**
- LEAD if exactly one family class has a compatible member (p ≥ .05) and every member of the other two classes is
  excluded (p < .001); name the deciding statistics.
- NOTHING if every family is excluded; state which statistics each one fails (the smallest per-statistic eye p's).
- Otherwise UNCLEAR.
- d0 must be excluded in both versions and the power check must pass, else UNCLEAR.
The verdict line uses version P (the queue's main rule); version N is reported alongside.

**Seeds.** Python `random.Random(f"773/{version}/{family}/{lang}")` per cell; nulls as above.
**Caps.** At most two CPU processes; all own processes stopped before finishing. No decoding, no fitted key, no gate.

**Assumptions.** One common start state for all nine bodies (W679); Kalevala stands in for the plaintext; the forks
are aligned same-length substitutions at the eye fork positions; in version P the atlas passages are copied plaintext at
the stated offsets; random pools, tables, keys and stream starts stand in for the unknown real ones. A negative closes
only these seven families, these parameter draws and this plaintext model.

## What was run
Windows 11, Python 3.12 (standard library; `w721lib.py`, imported by W767's `init`, loads numpy). At most two of my
processes at a time; none left running. Inputs exported from origin/main at 21:00 UTC into `src/` (exact paths:
`data/derived/messages.json`, `data/derived/trigrams.csv`, `results/work/W671/deck.json`,
`results/eye_passage_context_atlas_20261029/ATLAS.json`, `scripts/work/{W758F/w758flib.py, W767/w767lib.py,
W721/w721lib.py, W679/w679.py, W766/w766lib.py}` and the two Kalevala texts as `kal_en.txt`, `kal_fi.txt`; SHA-256 in
`results/work/W773/manifest.json`). `w735lib.py` itself imports W720's library, so its `pair_count_direct` is copied
verbatim into `w773lib.py` and used as the independent S3 route. Scripts in `scripts/work/W773/`:

```
python -I smoke.py                          # timing smoke run (no statistic on eye glyphs): 0.045 s/packet -> n = 1,000 kept
python -I run.py 1000 generated             # 32 cells x 1,000 plants, two processes, 103 s
python -I eyes.py n3 generated              # 99 N3 packets
python -I analyze.py pre generated generated/pre.json        # confusion matrix / power check, N3 shares (no eye p)
python -I eyes.py eyes generated            # eye S1..S6, S2 event list, 16 header packets as code checks
python -I analyze.py eye generated generated/eyes.json generated/eye_decision.json   # fixed decision
python -I checks.py                         # independent S2/S3/isomorph routes, plant opening tree
python -I posthoc.py generated              # POST HOC: near-class activity .25/.75/1.0
python -I posthoc2.py generated             # POST HOC: replay the 32 cells, stricter isomorph share S5s
python -I posthoc3.py generated             # POST HOC: S5s for the near-class activity cells
```

Compact outputs in `results/work/W773/`: `pre.json` (plant bands, Brown parameters, confusion matrices, N3 shares),
`eye_decision.json`, `eyes.json` (eye statistics, the 53 S2 events, header checks), `n3.json`, `checks.json`,
`posthoc_nc.json`, `posthoc_s5s_joint.json`, `posthoc_nc_s5s.json`, `manifest.json` (SHA-256 and sizes of the 45 bulk
per-packet files kept outside the repository; all seeds are fixed strings, so they regenerate byte for byte).

## Results
**Code checks (all pass).** Trigram rebuild = `messages.json`; D replay ends at 278659395 with D[74:83] the dealt nine.
The S2 class/event count agrees with an independent brute-force route on the eyes (53) and on 192 plants (8 families x
2 versions x 2 languages x 6); S3 agrees with W735's direct pair counter on the eyes, all 99 N3 packets and those 192
plants; the isomorph test agrees with an equality-kernel route on all 3,456 plant windows; memory-0 (d0) plants
reproduce the eyes' full opening tree exactly; every planted atlas copy has equal letters. The 8 relabelled-glyph and 8
random-deck packets give exactly the eye statistics (all six depend only on glyph equalities). Replaying the 32 cells for
the post-hoc S5s reproduced all 32,000 packets (S2 and S5 identical).
Plant construction: under the copy premise the atlas chains force W1 c33 (the first letter of E1/W1's second fork) to
equal E1 c61 (W1 c33 = E2 c73 by P05, E2 c73 = E1 c61 by P01); the edit then takes that letter. No link forces an equality
where the eyes differ. Redraws: T1/T4 plaintexts with a doubled one-card letter 2,096-6,000 per 1,000 kept (W758F's rule);
U2 keys 372-404 and U6 keys 11,303-19,513 per 1,000 kept (adjacent doubles).

**Eye statistics.** X = 4, 4, 4, 1 (S1 per family); S2 = 53 events (all listed in `eyes.json`); S3 = 0 repeated raw
triples at unequal clocks; S4 = 62.0 distinct glyphs per body; S5 = 18/18 (none of them a literal copy); S6 = 13.

**Power check (before the eye p's): passes in both versions.** Own false exclusion at .001 is 0-0.4% for every family
and the control in both languages; every family's rule excludes at least half of some other family's plants (e.g. T4's
rule excludes 100% of G8 plants; NC50's excludes 100% of T1/T4 plants). Clock keys G8 and HB3 are hard to tell apart
(each excludes 1-30% of the other's plants).

**Plant bands, version P, English (median [2.5%, 97.5%]; Finnish similar, in `pre.json`) and the eyes:**

| family | S2 events | S3 triples | S4 distinct | S5 isomorphs | S6 run |
|---|---|---|---|---|---|
| eyes | 53 | 0 | 62.0 | 1.00 | 13 |
| T1 tape | 43 [30, 60] | 139 [53, 259] | 59.8 [57.6, 62.0] | .17 [0, .56] | 8 [2, 16] |
| T4 cursor | 62 [42, 86] | 918 [716, 1284] | 47.3 [43.0, 51.3] | .72 [.44, .94] | 14 [7, 16] |
| G8 clock+class | 55 [39, 75] | 1 [0, 4] | 62.2 [60.3, 64.3] | 0 [0, 0] | 7 [0, 16] |
| HB3 clock+bits | 60 [42, 87] | 1 [0, 4] | 62.4 [60.3, 64.2] | 0 [0, 0] | 12 [9, 16] |
| U2 move-to-front | 47 [33, 68] | 2 [0, 10] | 62.0 [48.9, 72.7] | 1 [1, 1] | 3 [1, 8] |
| U6 single swap | 116 [93, 144] | 202 [129, 331] | 35.0 [31.9, 37.8] | 1 [1, 1] | 5 [2, 12] |
| NC50 near-class | 103 [66, 171] | 1 [0, 11] | 60.8 [55.6, 63.9] | 1 [1, 1] | 10 [4, 16] |
| d0 clock only | 172 [139, 210] | 0 [0, 4] | 62.3 [60.4, 64.2] | 0 [0, 0] | 14 [12, 16] |

Fork returns as fast as the eyes (share with X_f ≤ L_f, forks 1-4, EN P): T1 .46/.33/.44/.28, T4 .68/.69/.66/.49,
G8 .22/.23/.19/.10, HB3 .41/.41/.39/.31, U2 .18/.01/.30/.10, U6 .42/.02/.59/.33, NC50 .83/.32/.91/.78, d0 .91/.93/.91/.64.

**Decision values (family p = max over EN/FI; per-statistic eye p's that are ≤ .01 in both languages in brackets).**

| family | version P (copy premise) | version N (no premise) |
|---|---|---|
| T1 | .00013 excluded [S3, S5; S4 FI .002] | .0063 poorly supported [S3] |
| T4 | .00042 excluded [S3, S4, S5] | .0020 poorly supported [S3, S4] |
| G8 | .0081 poorly supported [S5; S1 .03-.06] | .22 compatible [S1 .02-.03] |
| HB3 | .037 poorly supported [S5] | .83 compatible [none] |
| U2 | .0033 poorly supported [S1, S6] | .0029 poorly supported [S1, S6] |
| U6 | 3.5e-7 excluded [S2, S3, S4] | 2.8e-7 excluded [S2, S3, S4] |
| NC50 | .14 compatible [S2 .002/.010] | .12 compatible [S2 .006] |
| d0 (control) | .00021 excluded [S2, S5] | .022 poorly supported [S2] |

Classes, version P: cursor excluded (T1, T4); deck has a compatible member (NC50); clock neither compatible nor
excluded (G8, HB3 poorly supported) → **UNCLEAR**. Version N: d0 is not excluded, so the version fails its control;
clock (G8, HB3) and deck (NC50) both have compatible members → **UNCLEAR**. Empirical ranks of the eyes' X² among the
family's own plants agree in direction (e.g. P: T1, T4, U6, d0 above all 1,000 plants; NC50 .049/.136; HB3 .028/.034).

**N3 (99 uniform-label packets with the eyes' opening/copy tree).** Admitted (p ≥ .001) / compatible (p ≥ .05),
version P: T1 71%/0, T4 0/0, G8 96%/30%, HB3 99%/68%, U2 0/0, U6 0/0, NC50 51%/0, d0 92%/0; version N: T1 65%/2%,
T4 6%/0, G8 93%/15%, HB3 99%/66%, U2 64%/0, U6 0/0, NC50 100%/64%, d0 95%/0. So "compatible" in version N is generic
for HB3 and NC50. Descriptive: the eyes' S2 = 53 lies above all 99 N3 packets (22-52, median 36), in line with W758F's
post-hoc excess (W771 tests it); the eyes' S3 = 0 is ordinary for N3 (median 1, range 0-19).

**What the single statistics say (descriptive, not the fixed decision).**
- Repeated triples: the first-hit tapes T1 and T4, read by all nine panels from one common start, print the same glyph
  triple at different clocks in every one of their 8,000 plants (T1: at least 4-6 without copies and 13-29 with them;
  T4: at least 180-624), against the eyes' 0. U6 likewise (at least 53). This holds with or without the copy premise.
- Isomorphs: under the copy premise card decks print every copied passage as an isomorph (W766's σ argument); clock keys
  never do (at most 1 of 18, always a trivial all-distinct pair, in all 4,000 premise plants); tapes do so mostly by
  merging into literal copies, which the eyes do not show.
- Fork returns and the 13-glyph run: move-to-front fails both (13-run in 1-5 of 1,000 plants per cell).
- Coincidences: NC50 gives too many (eye p .002-.010); U6 and d0 far too many; tapes, clock keys and U2 fit.

**Post hoc (not part of the decision; chosen after seeing NC50's S2 failure and U2's version-N isomorphs).**
- Near-class activity rate (same plants and rule, 1,000 per cell): version P joint p NC25 .022, NC75 .24, NC100 .28;
  version N NC25 .031, NC75 .22, NC100 .28. More active letters lower the coincidence count (S2 band EN: NC25 90-222,
  NC75 54-131, NC100 46-110), and NC100 has no statistic below p = .16. NC100 is a law W767 found strained post hoc by
  E4/E5's 13 moved cards (0-6 of 160,000 single-edit plants).
- Trivial isomorphs: S5 as fixed also accepts two all-distinct windows, which is how U2 reaches up to 15/18 in version N
  without any copies. A stricter S5s requires each window to carry at least the eye row's repeat count (3-7, equal to
  the atlas `repeat_constraints`). Without the copy premise, **no plant of any family has even one such isomorph at the
  atlas coordinates (0 of 16,000)**, so under all seven families the eyes' 18 isomorphs need copied plaintext (or some
  other mechanism). With the premise, 18/18 strict isomorphs occur in U6 72-75%, U2 7-9%, NC50 2%, NC75 1-2%, NC100
  2-3% of plants, never for tapes or clock keys. Version P joint p with S5s: NC100 .10, NC75 .08, NC50 .047, HB3 .036,
  G8 .0078, U2 .0021, T1 .00007, T4 .00018, U6 6e-7, d0 .0002.

## Limits
- The fixed joint rule (two-sided simulation p's, Fisher with Brown calibration) has a floor of 2/1,001 per statistic,
  so a family that misses on a single statistic by any margin gets X² of only about 12 from it and cannot reach
  p < .001 unless other statistics also deviate. This is why the clock-only control d0 (eyes 53 events vs plants
  131-210, the count W765 already used to exclude clock-only keys) escapes exclusion in version N, and why the clock keys
  (which fail only the isomorphs) are "poorly supported" rather than excluded under the premise. A per-statistic
  (min-p) rule with more plants would have excluded both; that was not the fixed rule, so the verdict stays UNCLEAR.
- S5 as fixed accepts trivial isomorphs (two all-distinct windows); the post-hoc S5s fixes this but is post hoc.
- One parameter draw per family: G8 with c = 8 classes, HB3 with 3 bits, NC50 with activity .5, pools frequency-weighted
  with A = 27/30, letter tables uniform. Other class counts, bit depths, activity rates (beyond the post-hoc three),
  read-slot rules and alphabets are untested. Every family starts from D at c1 with one common reset (W679); the deal
  plays no real role in any statistic (random decks would give the same bands, not run).
- Plaintext model: Kalevala excerpts; forks as same-length substitutions at the eye fork positions with k ≤ L; the
  atlas passages as exact shifted copies (version P). T1/T4 plants are conditioned on no doubled one-card letter and
  U2/U6 keys on no adjacent double glyph, as in W758F/W767.
- S2 follows W771's lag-0 event definition literally (classes = panels identical through the clock), which counts some
  coincidences with E1/W1 copy-run glyphs twice; plants and eyes are counted the same way. W771 (published while this
  note was being written) reports 46 lag-0 events under its own implementation against 36 expected; this note's 53 is
  the same eyes under the literal reading. W771 also notes that a shared-tape cursor raises offsets 1-3 as much as
  offset 0, which fits the repeated-triple failure of the tapes here. No eye rerun after the fixed
  decision; nothing decoded; no fitted key; no gate.

## Next
1. Near-class swap decks are the only class that reaches every statistic under the copy premise. Sweep the activity rate
   (.5-1.0) and the read-slot rule with a per-statistic exclusion rule fixed in advance (min-p over S1-S4, S6, strict
   S5s and W767's 13-moved-card count M18; 10,000 plants per cell so one decisive statistic can exclude). About 60 minutes.
2. Clock keys fail only because copies at other clocks cannot be isomorphs. Test the obvious hybrid: a per-clock table
   composed with a slowly changing card relabelling (a deck under the clock key), which can print copies as isomorphs;
   check it against S2, S3, S6 and strict S5s with the same min-p rule. About 60 minutes.

WORK_SUMMARY id=W773 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=19
