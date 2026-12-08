# Synthesis: the no-adjacent-repeat rule and the 83 trigram labels

Lane 2, step 2304. **Synthesis only.** Clock read with `date -u` at 2026-12-08 07:57:55 UTC;
screening to 08:06, receipts 08:06–08:10, note 08:10–08:30. No network fetch, no test, no formula,
no arithmetic at 83, 1,027, the window lengths or the panel counts, no code run, no Eye input read
or hashed. `ORCHESTRATOR.md` is not in this clone, so the sixth-pass review is used only as the
task quotes it; the lab's reports only as already quoted in `GATHER_2291`, `GATHER_2295`,
`GATHER_2297` and `GATHER_2298`. Receipts: `results/gather_2304_20261208/` (seven files). No
scratch was created.

## Answer

The record holds this property more thinly than it holds the windows, and it holds it **twice under
one name**. The no-adjacent-repeat rule is a one-line observation (zero equal neighbours) that the
record has never converted into a stated *scope*: three accepted readings coexist — adjacent only
(`fact 2`, `I2289-1`), a distance-two layer (`I2289-1`, bounded by `fact 27`), a window rule
(`I2295-4`) — and a fourth, the per-line anchor (`I2298-6`), which none of the three addresses. The
sharpest internal split is not about the glyphs but about the **null**: our own `FACT26` says even a
flat C0 packet passes zero doubles in English at this length, while `F2301-2`, `F2231-2` and
`F2233-34` use zero doubles as a discriminating encoder test. Both positions are in the record and no
row reconciles them.

The **83 trigram labels** are a settled observation with an unsettled inventory. What is settled: five
orientations combine into base-5 trigrams, the accepted reading order uses values 0–82 with no gaps,
and 83 = one zero + 82 nonzero, where the 82 cover all 31 projective rays of `F5^3` (`F2294-12`).
What is not: East 1's 27th triangle reads 82 **or** 86 (`F2291-21`), per-corner digits admit 432
numberings with glyph 66 alone carrying 27 labels (`F2291-22`), and the 42-orbit and 31-ray quotients
both close as decoders (`F2297-7`, `F2297-8`, `F2294-12`). The thinness is real: `DEV_STATEMENTS.md`
contains nothing on either half, and the label half is mostly lineage (`F2245-*`) and inventory
minima (`F2291-24`) rather than evidence about the glyphs.

## Five-line summary

1. **What was done:** screened the Information and Ideas tables of `GATHER_2161`–`GATHER_2302` plus
   `EYE_FACTS`, `IDEAS` and `DEV_STATEMENTS`; 108 accepted rows name the property and merge into
   twenty-one claims.
2. **The rule:** it is observed once (`fact 2`) and read four ways (adjacent, distance-two, window,
   per-line); its null is calibrated in three incompatible currencies (11.58% English, 0.087%
   Finnish, community p≈2.0e-4 on trigrams), and its unit — glyph or trigram — is stated differently
   by every carrier.
3. **The labels:** 125 trigrams, 83 used, 0–82 no gaps, 82 nonzero over 31 projective rays and 42
   reflection orbits; but the count is chart-dependent (82 or 86), the numbering is not unique (432),
   and every quotient built on the set closes as a decoder.
4. **Where it disagrees:** nine contradictions with both sides cited; the two that change conclusions
   are the null calibration against the rule's use as a cipher constraint, and the window reading
   against the adjacency reading (which `I2295-4` also misdescribes).
5. **What comes next:** twenty-six named tests ranked; the top three are the lag-two equality count
   (`I2237-9`, one hour), the L-L/D-D support check (`I2258-1`, fifteen minutes) and the equal-label
   distance profile (`I2295-4`, one hour). Nothing readable appeared and nothing was run.

## Stage 1 — the screen

142 gather notes, `EYE_FACTS` (189 numbered facts), `IDEAS` (46,033 lines) and `DEV_STATEMENTS`
(502 lines). The first pass used repeat / double / adjacent / trigram / label / 83 / 82 / 42 /
orientation / flat / histogram / alphabet and returned about 230 candidate ids; a second pass widened
to "0–82", "no gaps", "five orientations", "83 symbols", "second lag" and the label-inventory terms.
The inclusion rule was: the row's **claim** must quantify over the rule's scope or calibration, or
over the trigram set's size, definition, inventory or decomposition. Rows that merely *use* a
no-double control or an 83-way relabelling were excluded. That leaves **108 rows** (48 no-repeat, 44
labels, 8 both, 4 neither-adjacent-but-cited for the label set's lineage or read order), listed with
verdicts in `source_rows.tsv`. This is not thin, but it is thin *in evidence*: only about a dozen of
the 108 report a measurement of the eyes; the rest are definitions, nulls, provenance or ideas.

One finding worth recording separately: `DEV_STATEMENTS.md` has **nothing** on either half — no
developer statement mentions repeats, doubles, trigrams, orientations or an 83-label inventory.
Everything the record holds is our own measurement or a community/lab claim quoted in a gather note.

## Stage 2 — the merged claims (full table in `merged_claims.tsv`)

| # | Claim | Rows |
|---|---|---|
| M1 | The rule itself: no label equals its immediate predecessor | fact2, F2205-20, F2251-16, F2298-33, F2245-55, I2211-2, I2234-1 |
| M2 | The unit is contested: trigram (community) vs glyph (ours) | F2245-19, F2245-69, F2245-55, F2205-20, fact2 |
| M3 | The null calibration: 11.58% EN / 0.087% FI; .0573064 exact EN; Finnish doubles 8.381% of bigrams | F2291-29, fact26, F2247-26, I2247-8, I2291-8 |
| M4 | Scope, adjacent only: an immediate ban gives a lag-two *excess*, so a deficit needs a second layer | I2289-1, I2298-4, fact27, I2237-9 |
| M5 | Scope, distance two: a universal two-move stay-away is impossible (positive gap-2 returns) | fact27, I2289-1, I2237-9 |
| M6 | Scope, window: a hard floor below the window, then chance (Z340, window 17) | I2295-4, F2298-34, F2298-50 |
| M7 | Scope, per line or per segment: re-casting moves the count (7 → 11 → 9) | I2298-6, F2298-34, F2298-50, I2301-20 |
| M8 | What the rule costs: (56/83)^27 of keys, 15.33 bits; 0.0175 bans per position against Enigma's 0.0566 | fact26, I2244-17, I2234-5, I2234-1 |
| M9 | What the rule excludes: homophonic Finnish, move-top-to-k XGAK, arithmetic replacement, rank decoders | F2288-14, F2231-2, F2233-34, F2297-6, F2297-9 |
| M10 | What it implies for a reading: a doubling convention and a small residual class | I2295-3, I2298-3, I2257-18, I2212-3, I2247-8, I2291-8 |
| M11 | The trigram set's definition: five orientations, base 5, 125 values, 0–82 used with no gaps | F2245-4, F2245-11, F2205-18, F2205-22, F2219-30, F2219-42, F2258-1, F2298-33, F2219-43, F2219-12 |
| M12 | Its size: 83 distinct values in 1,036 groups; a rejected rival grouping gives 85 | F2291-21, fact3, F2245-11, F2219-18, F2219-3, F2219-58 |
| M13 | The decomposition: 1 zero + 82 nonzero; 31 projective rays (2/3/4 reps); 42 reflection orbits | F2294-12, F2297-7, F2297-8 |
| M14 | The set is not canonical: 82 or 86 at East 1 triangle 27; 432 numberings; glyph 66 carries 27 labels | F2291-21, F2291-22, F2219-12, F2294-13 |
| M15 | Shape constraints: 23 seen / 60 permitted / 42 excluded; minimum Hamming distance 1; 85 or 53 classes | F2291-21, F2294-16, F2297-4, I2258-1 |
| M16 | Inventory minima under named rules: 65/66 defaults, 79 homophone, 38 bag, 62 ranks, wheel 49–69, alphabet 22 | F2291-24, F2300-3 |
| M17 | The statistical ceiling: near-flat is descriptive; the 60–83-label barrier; re-derivation required | fact3, F2301-8, F2301-20, F2301-29, F2294-12 |
| M18 | The five orientations and their naming: center 0 … left 4 + newline 5; "neutral"; centre = newline on training | F2258-1, F2219-30, F2245-4, F2294-13, F2298-33 |
| M19 | Lineage: no trigram or 83 in 2021; "83" and trigrams enter 2022-12-30; Reddit 2021-02-07 | F2245-1, F2245-4, F2245-30, F2245-57, F2245-58, F2215-72, F2215-76, F2219-43, I2245-1 |
| M20 | What the label set did in decoding: every quotient and rank decoder closes | F2294-12, F2297-7, F2297-8, F2297-9, F2294-13, F2297-6 |
| M21 | What the labels do carry that is not the cipher: digit chain 8/9, marker echo, four middle classes, primitivity | F2291-23, F2251-13, F2297-1, F2294-17, F2294-14 |

## Stage 3 — the contradictions (full table in `contradictions.tsv`)

Nine, none smoothed. Two change conclusions.

- **C1, the null against the constraint.** `F2291-29` calibrates zero doubles as a *chance* outcome in
  English (median 11.58%, range 1.1–45.7%) and a rare one in Finnish (0.087%); `fact26` adds the exact
  English figure .0573064 and reports C0 packets with zero doubles and "even C0 is not rejected".
  Against this, `F2301-2` requires the no-doubles "reproduced as consequences", and `F2231-2` /
  `F2233-34` score encoders by whether they produce zero doubles at all. What would settle it: the
  expected double count under the actual plaintext language, stated as a number rather than a verdict.
- **C4, window against adjacency — with a misdescription.** `I2295-4` proposes a window rule and says
  the record "has only ever treated the eyes' property as adjacent (I2289-1)". `I2289-1` does not say
  that: it says an immediate-only ban produces a lag-two *excess*, and that the observed *deficit*
  requires a distance-two constraint. `fact27` then forbids a universal two-move stay-away because
  positive gap-2 returns exist. So the record already carries a third position that neither side of
  `I2295-4` names. What would settle it: the equal-label distance profile — a cutoff, chance
  immediately above adjacency, or a deficit that decays.

The other seven: **C2** the unit (trigram vs glyph, two different "0/1027" claims); **C3** the per-line
anchor (`I2298-6`, Moustier 7/11/9) against the global statement of `fact 2`; **C5** the fixed 83
against `F2291-21`'s 82-or-86 and `F2291-22`'s 432 numberings; **C6** five orientations against a
six-member enum and the "neutral" naming, with centre and newline identical on training; **C7** a
scope difference, not a contradiction (`I2295-3`'s repetition sign vs `F2297-6`/`-9`'s negative
replacement and rank tests); **C8** the same Finnish doubles counted twice, once as an alias budget
(`I2291-8`, struck) and once as a repetition-sign saving (`I2295-3`); **C9** provenance
(`F2245-19` says no carrier states the glyph version; `fact 2` states it).

## Stage 4 — what the property does not decide (`limits.tsv`)

It gives no letter value or reading (`F2291-25`: 570 question marks, only East 3 raw 69–75 forced);
no cipher family or deck (`I2295-3`); no intent (`F2291-29`, `fact26`); no scope — adjacent,
distance-two, window or per line (`I2295-4`, `I2298-6`, `I2289-1`); no label count (`F2291-21`,
`F2291-22`); no plaintext inventory (`F2301-8`, `F2301-29`, `F2294-12`); no glyph-versus-element
level (`I2295-2`); no trigram geometry or band order (`F2219-25`, `F2219-12`, `F2291-21`); no
transcription ranking (`I2289-3`, `I2291-6`, both struck because the glyphs are machine-rendered);
no evidence of design rather than by-product (`F2297-9`, `F2301-2`); no anchor between panels
(`I2298-6`, `F2298-50`); and no transfer to another corpus's inventory (`F2301-29`).

## Stage 5 — the ranked tests (`ranked_tests.tsv`, 26 entries)

| Rank | Test | Question | Cost |
|---|---|---|---|
| 1 | I2237-9 | How many positions have x_i = x_{i+2}, against the memory-1 chain (mean 12.30, P(0) = (81/82)^1,009)? | ~1 h |
| 2 | I2258-1 | Does the 83-value support contain L-L or D-D trigrams at components 1-2, 1-3, 2-3? | 15 min |
| 3 | I2295-4 | Is the equal-label distance profile chance-like above adjacency, or floored? | ~1 h |
| 4 | I2237-10 | Is each published no-double count pooled or per body (per-body p ≈ 0.31)? | 30–45 min |
| 5 | I2298-6 | Do repeats cluster on row starts, and does the count move when re-cast? | ~1 h |
| 6 | I2295-3 | Is there a small label class at the doubled-letter rate next to its twin? | ~1 h |
| 7 | I2244-17 | What is the rule worth as a scoring filter at 83 labels? | ~1 h |
| 8 | I2237-17 | Flat, alternating or zero lag-correlation profile? | 45–60 min |
| 9 | I2237-18 | Any equal-multiset adjacent blocks at half-length 2–8? | 20–30 min |
| 10 | I2234-1 | Is the adjacent-equal count inside the binomial band around 12.4? | 30 min |

Ranks 11–26 are in the receipt. **Why the top three:** rank 1 is the only named test that separates
all three live scopes in one counting pass, needs no key and no naming, and the record already holds
the ingredients (`fact27`'s deduplicated G2 = 5) without ever comparing them at lag two. Rank 2 is
the cheapest named test in the record — a support membership check on 83 values and ten predicted
absences — and a 2023 design claim stands or falls on it. Rank 3 reads tables the record already has
and yields the maker's parameter if a window rule is true; it is third only because at the smallest
distance it partly duplicates rank 1. The four struck or restating entries (`I2301-20`, `I2291-6`,
`I2291-8`, and `I2234-1`'s calibration half) are ranked and marked, not dropped, so the list can be
audited.

## Stage 6 — new ideas

Three, each from two accepted rows and each checked against `notes/IDEAS.md` by its key noun; they
are in `notes/pending/step2304_IDEAS_ROWS.md` and are not folded here.

1. **I2304-1 — the repetition-sign budget against the flat histogram.** `I2295-3` accepts a
   repetition sign for doubled letters; `F2291-29`/`I2247-8` say a Finnish text carries about 86
   doubles in 1,027 letters, an English one about 19. Under the near-flat histogram (`fact 3`) no
   single label occurs at that rate, so a one-label sign is nearly excluded and the sign must be a
   class — which contradicts the "small class" the same idea predicts. No row multiplies these two
   budgets. Cost: bookkeeping on published rates.
2. **I2304-2 — the unit confusion is a lag question.** The community's trigram no-double
   (`F2245-19`) and our glyph no-double (`fact 2`) differ only in lag: a repeated trigram is a glyph
   repeat at lag three, a repeated glyph at lag one. Neither row says so, and no row has read the
   equality count at lag three. Cost: one counting pass, positions only.
3. **I2304-3 — the 2023 shape claim may already be answered.** `I2258-1` predicts ten absent trigrams
   (no L-L, no D-D); `F2291-21` records 42 excluded shapes of which none appears in 716
   observations. Comparing the two lists decides whether the 2023 rule is a sub-case of the recorded
   shape census or is already refuted. Cost: 15 min of list comparison.

## Stage 7 — the correctness check

Ten rows re-read against their source note with line numbers: `F2291-29` (621), `F2294-12` (502),
`F2297-4` (384), `F2297-9` (389), `F2298-33` (608), `F2298-50` (626), `F2301-2` (1185), `F2245-19`
(808), `F2205-20` (74), `I2289-1` (1132). All ten matched on id, note, line and claim
(`spotcheck.tsv`). One convention note: the step in an id is the gather step that recorded the row,
not the date of the source it quotes (for example `F2291-29` quotes a 2026-11-23 report).

## Counts and limits of this note

108 rows screened and merged into 21 claims; 9 contradictions; 12 limits; 26 tests ranked; 3 new
ideas; 0 sources and 0 information items credited (synthesis step). The screen covers the Information
and Ideas tables of the gather notes, not their stage prose, so a claim stated only in a Stage
section and not promoted to a row would be missed; the sibling 2303 synthesis made the same choice.
Nothing was fetched, run, fitted or measured, and no Eye input was read.
