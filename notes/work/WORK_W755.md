# W755 — Can vowel patterns or word boundaries explain the short returns? (Claude Opus agent, claude-opus-5-5, 14:11–14:29 UTC)

## Result
- Tested W744's question with merged rows: the secret table's row is chosen by a summary of the last d letters
  instead of the full history (vowel/consonant/space pattern **VC**; that pattern with the newest two letters exact
  **VC2**; the word's letters since the last space **SUF**; the last two letters plus distance to the last space
  **L2D**), d = 4, 6, 8, 12, under W735's per-clock shuffles. Can one such rule end the eyes' 4-glyph forks without
  table coincidences while producing no more repeated unmasked triples than the eyes show (2-6)? Menu: 16 rules,
  256 eye cells, 1,999 Kalevala packets per cell, 640 planted texts, 99 random decks, 99 shuffled-glyph controls.
- **By the rule fixed beforehand all 16 rules are UNCLEAR:** every eye cell has joint <= .001 (most exactly 0), but
  2-23 of each rule's 40 planted true-model texts are also <= .001, because a plant's own fork pattern is
  idiosyncratic. In every rule the eye's largest joint lies below 39-40 of its 40 plants.
- **Word boundaries do not explain the short returns (under W735's 13 masks).** Splitting the joint into its two
  factors (descriptive, after the result): SUF and L2D at every depth, and VC at d = 4-6 and VC2 at d = 4, fail the
  repeat side in every one of 1,999 packets in all 16 cells (fewest repeats 7-63 against the eyes' 2-6), while 0 of 40
  plants (1 for VC d6) fail it. Merging histories by word position makes Kalevala-like text repeat visibly; the eyes
  do not.
- **Only the pure vowel/consonant pattern at long depth survives, and only with class-keeping edits.** No sampled
  packet ends every fork for free (zero-merge frequency 0 in all 256 cells; fewest coincidences 1-9). A post-hoc
  supplement with edits that keep each changed letter's vowel/consonant class gives VC d = 12 a joint of .014-.048 in
  the D frames (d = 8 at most .001; D9 frames below 1e-10). It predicts: the two texts differ at exactly the unequal
  glyphs (E1/W1 c25-c28, c33-c36; E4/E5 c21-c24, c28), vowel for vowel and consonant for consonant, no changed space,
  and deck D rather than D9. Nothing can be decoded from it: the table is unknown and nothing beyond that is forced.
- Does not show: masks other than W735's 13 (the repeat side needs the true mask among them; the fork side does
  not), sources other than Kalevala, edit laws other than the three used, or any plaintext. No table or text was fitted.

## Test as fixed before running
Written at 14:17 UTC, before any W755 code ran (no W755 code has touched eye glyphs; the eye facts already known from
W744 are its unequal-rank clocks and W735's E(frame) = D9 c1 4, D9 c3 2, D c1 6, D c3 5). Queue spec: `### W755` in
batch 45 of `notes/work/IDEA_QUEUE.md` plus the batch 45 header. Orchestrator additions: fix the rule family, cost
accounting, matched nulls (random decks, shuffled glyphs, planted Kalevala EN and FI texts encoded under each rule)
and success rule first; report the menu size; respect W679's common start; if a rule fits cheaply say exactly what
it predicts and decode only what is forced. Builds on W744 (`scripts/work/W744/{w744lib,run,qual}.py`, reused
unchanged: COPIES, SITES, COMPARE, both edit laws, union/forbid cost, BFS replay, SD trace) and W735 (`w735lib.py`:
13 masks per frame, E(frame), SD encoder).

**Family G_{d,S} (W744's family with merged rows).** Payload letters x_t, clock t from 0 at the payload start, reset
per panel; window w = (x_{t-d}, ..., x_{t-1}), positions before t = 0 padded with one sentinel symbol (distinct from
space and every letter). A summary S(w) chooses the row; secret table: one independent uniform injection
T_s : alphabet -> {0..81} per distinct summary value s; z_t = T_{S(w)}(x_t). Common known mask M_t at each clock (W679),
y_t = M_t(z_t), glyph = entry y_t of B with the preceding glyph removed (SD; c0 outside; preceding glyph B[0] at t = 0
in frame c1, 5 in frame c3). At an aligned clock of two panels, SD ranks equal <=> z equal (any common mask).
Classes: vowel V (EN27: AEIOU; FI30: AEIOUYÅÄÖ), space S, sentinel #, consonant C (every other letter).
Four summaries (queue wording), each at depths d = 4, 6, 8, 12:
- **VC**: (class(w_1), ..., class(w_d)).
- **VC2**: (class(w_1), ..., class(w_{d-2}), w_{d-1}, w_d) — the class sequence with the newest two positions exact.
- **SUF**: the exact letters strictly after the last space in w (empty tuple if w_d is a space); the whole window
  w (sentinels included) if w contains no space.
- **L2D**: (w_{d-1}, w_d, delta), delta = t - (position of the last space in w) in 1..d, or d + 1 if w has no space.
Menu: 4 summaries x 4 depths = 16 rules; per rule 16 cells (language EN27/FI30 x deck D9/D x start c1/c3 x edit law
single/run) = 256 eye cells.

**Packets (fresh, rule-independent).** W744's `make_packets` with `random.Random(755)`, 1,999 packets per language and
start in the order EN27 c1, EN27 c3, FI30 c1, FI30 c3 (Kalevala, W720 normalisation, space last, sentinel = A):
nine uniform book offsets for the exact eye payload lengths, W744's copies (W1 c1..c49 := E1, E5 c1..c31 := E4,
E2 c1..c24 := E1, W4 c1..c20 := E4) and W744's two edit laws (single: W1 c25, c33, E5 c21, c28 replaced by uniform
other letters; run: W1 c25..c28, c33..c36, E5 c21..c24, c28). The same packets serve all 16 rules.

**Repeat screen.** Input at clock t = (S(w_t), x_t). R = number of unordered pairs of triple starts (p, t), (q, u) with
t != u (any panels, same panel allowed, overlaps allowed) whose three consecutive inputs are equal. Equal input triples
force equal unmasked z triples at unequal clocks, so under the true mask E >= R. Pass iff R <= E(frame), E(frame) =
W735's maximum over its 13 maps (3 generator stops x W/I/C/CI + identity U), recomputed and required to equal 4/2/6/5.

**Fork cost (W744 unchanged, applied to merged inputs).** Compared clocks = W744's COMPARE (all pairs in {E1,W1,E2}
at c <= 24, E1/W1 c25..c49, all pairs in {E4,W4,E5} at c <= 20, E4/E5 c21..c31). Vertices = distinct inputs (s, x)
of the packet at those clocks. Equal eye SD rank -> union; unequal -> forbid. Bound 0 if a forbid joins equal inputs
or one component, or a component holds two inputs of one row with different letters; otherwise
B = (83 - A)^(C - V). Same proof as W744 (rows independent uniform injections; each further component member matches
with conditional probability <= 1/(83 - A); identical inputs at two clocks merge once).

**Statistic and rule (fixed now).** Per cell: joint = mean over the 1,999 packets of B x 1[R <= E(frame)];
also repeat-alone = mean 1[R <= E], fork-alone = mean B, zero-merge frequency = fraction of packets with C - V = 0 and
no rejection, rejection frequency. **Plants:** per rule (summary, depth) and language, 20 fresh forward plants
(`random.Random(7554)` for EN27, `random.Random(7555)` for FI30, so the two languages can run as separate processes), plant i using law (single, run)[i % 2] and frame [(D9,c1),(D9,c3),(D,c1),(D,c3)][(i // 2) % 4]:
one W744-law packet, a fresh random table T (rows keyed by summary value), a mask drawn from W735's 12 generator maps,
forward SD encryption; its own E (max over the 13 maps) and rank pattern; its joint in its generating cell
(same 1,999 test packets). **Flag rule (summary, depth) as poorly supported by these sampled sources iff all 16 eye
cells have joint <= .001 AND at most one of its 40 plants has joint <= .001 in its generating cell.** A rule with every
eye cell <= .001 but more than one low plant is UNCLEAR (the procedure cannot separate it). A rule with any eye cell
> .001 "fits cheaply in that cell": then report what it predicts (which source features the contributing packets
share) and decode nothing beyond what is forced. Conditional Monte Carlo bounds, not discovery p-values.

**Matched nulls (descriptive, not part of the rule).** (a) 99 random-head decks: W744's `control_decks` with seed 744
(the first 99 of W744's 199) in place of D9/D, recomputing E(frame) and the rank pattern; report how many of the 99
would meet the eye clause (all 16 cells <= .001) per rule and where the eye joint falls. (b) 99 shuffled-glyph
controls: W744's construction (seed 7443, payload glyphs outside the compared spans permuted, no adjacent doubles),
which keeps every fork and changes only E(frame). (c) The 640 plants above. Descriptive extra: the eye's maximum joint
per rule against its 40 plants' generating-cell joints.

**Checks before the eye cells count.** (1) E(frame) recomputed equals W735's eye.json; SD ranks re-derived by physical
deletion lists (W744 qual). (2) Summary codes: the vectorised code equals a scalar reference summary function as a
bijection on sampled positions (2,000 positions per rule, language, start). (3) R by the vectorised counter equals an
independent per-packet sort of explicit input tuples built by the scalar function on 50 packets per (rule, language,
start, law). (4) Components: union-find equals BFS on every eye packet; the costs from scalar-built codes equal the
vectorised ones on 50 packets per cell. (5) Tiny exact probabilities: exhaustive enumeration of injective tables on
inputs produced by the four summaries from tiny random texts: probability = 0 on every rejection and <= the bound
otherwise. (6) Forward plants of every rule, depth, language, start, law and deck: SD trace + unmasking returns z; the
true inputs never reject; the planted table satisfies every union and forbid; R_true <= the plant's own E (the forced
consequence). If any check fails, the eye run does not count.

## What was run
Python 3.12 with numpy, no installs or downloads, at most two processes. Scripts in `scripts/work/W755/`:
`w755lib.py` (the four summaries, vectorised and as a scalar reference; dense input codes; triple-repeat counter;
forward encryption; imports W744's `w744lib.py`, W735's `w735lib.py`, W720's `w720lib.py` from the sibling folders
`scripts/work/W744`, `W735`, `W720`), `qual.py` (checks), `run.py` (one language: packets, repeat counts with the
independent check, eye cells, BFS and scalar replays, both nulls, 20 plants per rule), `merge.py` (both languages,
the fixed rule), `supp.py` (post-hoc class-preserving supplement). Inputs: a folder holding copies of
`data/derived/messages.json`, `data/derived/trigrams.csv`, both Kalevala files, `results/work/W671/deck.json` and
`results/work/W735/eye.json` saved as `w735_eye.json`, given as `W720_IN` (or `scripts/work/W755/in/`):

```
python -I qual.py out                 # 16 s
python -I run.py out EN27 & python -I run.py out FI30   # 185-187 s each, in parallel
python -I merge.py out
python -I supp.py out EN27 & python -I supp.py out FI30 # about 1 minute each
```
Order: note section above written 14:17 UTC; qualification 14:17-14:18 (one change before any eye use: the tiny-table
check drew too many trivial rejections, so equal-input comparisons were made equal-rank; re-run, all passed); a
40-packet smoke run 14:19 (its output file was not read); full run 14:19:33-14:22:40; merge 14:22 (main result seen);
supplement declared 14:24 and run. Rule, packets, laws and nulls were not changed after the eye cells were computed.
Plant seeds were split by language before the run (7554 EN27, 7555 FI30) so the two languages run as two processes.
Compact results in `results/work/W755/` (`qual.json`, `run_EN27.json`, `run_FI30.json` with all 256 eye cells, null
summaries and per-replicate maxima, all 640 plants; `summary.json` with the rule; `supp_*.json`).

**Post-hoc supplement (declared at 14:24 UTC, after the main result was seen; descriptive only, not part of the
rule).** The main result shows the vowel-pattern rule VC loses only through the uniform edit law (a changed letter
of another class stays in the class window for d clocks). Supplement: the same eye-cell computation for all 16 rules
under a third edit law "class-preserving run": W744's run-law sites, each replacement uniform over the other letters
of the original letter's class (vowel/consonant), a space replaced by a uniform other letter (its class cannot be
kept); same base packets (Random(755) offsets and copies), edits from Random(7556). Report eye joint, repeat-alone,
fork-alone and zero-merge per cell; no plants, no flag.

## Results
**Checks (all passed before the eye cells were read).** E(frame) recomputed with W735's code = W735's `eye.json`
(D9 c1 4, D9 c3 2, D c1 6, D c3 5); SD ranks of all compared clocks re-derived from physical deletion lists. Summary
codes: vectorised code and scalar reference agree as a bijection on 299,520 sampled positions (all rules, depths,
languages, starts, laws). Repeat counts: vectorised R = an independent sort of explicit scalar input tuples on 6,400
packets (50 per rule, depth, language, start, law). Tiny exact probabilities: 600 instances (150 per summary, inputs
made by the summaries from tiny texts with 2-3 letters, d = 2-3), every injective table enumerated: all 100 rejections
have probability exactly 0, all other probabilities are <= the bound (largest ratio 1.0, tight); union-find = BFS.
Forward plants (256: every rule, depth, language, start, law, deck): SD trace + unmasking returns z exactly, true
inputs never reject, the planted table satisfies every union and forbid, scalar-built codes give the same cost, and
R_true <= the plant's own E (the forced consequence). Union-find = BFS on all 511,744 eye-cell packets; scalar-built
codes give the same cost on 12,800.

**Main result, per rule (16 cells each; EN27 factor 1/56, FI30 1/53 per coincidence).**

| rule | eye max joint | eye max repeat-alone | fewest R in any packet (eye E <= 6) | eye max fork-alone | fewest coincidences | plants <= .001: joint / repeat-alone | plant median joint | plants above the eye's max joint |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| VC d4 | 0 | 0 | 63 | 8.0e-5 | 1 | 7 / 0 | .024 | 40 of 40 |
| VC d6 | 0 | 0 | 15 | 5.2e-11 | 4 | 5 / 1 | .034 | 39 of 40 |
| VC d8 | 1.5e-19 | .012 | 1 | 5.1e-11 | 4 | 3 / 0 | .039 | 40 of 40 |
| VC d12 | 1.6e-14 | .700 | 0 | 9.1e-13 | 5 | 2 / 0 | .067 | 40 of 40 |
| VC2 d4 | 0 | 0 | 12 | 1.3e-8 | 3 | 7 / 0 | .023 | 40 of 40 |
| VC2 d6 | 2.9e-21 | .012 | 1 | 5.4e-18 | 8 | 2 / 0 | .040 | 40 of 40 |
| VC2 d8 | 3.2e-22 | .167 | 0 | 1.9e-19 | 9 | 6 / 0 | .035 | 40 of 40 |
| VC2 d12 | 3.7e-19 | .772 | 0 | 8.7e-19 | 9 | 7 / 0 | .040 | 40 of 40 |
| SUF d4 | 0 | 0 | 21 | 6.8e-5 | 1 | 13 / 0 | .0057 | 40 of 40 |
| SUF d6 | 0 | 0 | 19 | 3.7e-5 | 1 | 17 / 0 | .0010 | 40 of 40 |
| SUF d8 | 0 | 0 | 18 | 3.7e-5 | 1 | 16 / 0 | .0013 | 40 of 40 |
| SUF d12 | 0 | 0 | 18 | 3.7e-5 | 1 | 23 / 0 | .00055 | 39 of 40 |
| L2D d4 | 0 | 0 | 30 | 3.6e-9 | 3 | 4 / 0 | .039 | 40 of 40 |
| L2D d6 | 0 | 0 | 18 | 9.3e-13 | 5 | 9 / 0 | .012 | 40 of 40 |
| L2D d8 | 0 | 0 | 10 | 1.0e-13 | 6 | 10 / 0 | .0046 | 40 of 40 |
| L2D d12 | 0 | 0 | 7 | 1.0e-13 | 6 | 9 / 0 | .0099 | 40 of 40 |

**Rule (fixed beforehand): no rule is flagged poorly supported; all 16 are UNCLEAR** (eye clause met in all 16, plant
clause failed: 2-23 low plants each, the cutoff allows 1). Zero-merge frequency is 0 in all 256 eye cells. Plants'
own repeat counts: median R_true 3-4 (VC/VC2 d12) up to 200-250 (VC d4, SUF), always <= their own E as forced.
Repeat counts in the test packets (median per cell): SUF 80-529, L2D 60-284, VC d4 176-256, VC d6 64-80, VC d8 27-30,
VC d12 3-7, VC2 d4 63-140, VC2 d12 3-5.

**Descriptive split (after the result).** Repeat factor: for 11 rules (SUF and L2D at all depths, VC d4 and d6, VC2 d4)
no packet in any of the 16 cells has R <= E (P < 1/1,999 per cell), while 39-40 of 40 plants have repeat-alone
> .001; this factor barely depends on the 13 edited letters. Fork factor: what makes plants low (their fork patterns
are specific, e.g. a word-suffix fork lasts until the next space), so the joint rule cannot separate. For VC d8/d12 and
VC2 d6-d12 the repeat side passes in 1-77% of packets and the fork side decides: 4-9 coincidences under the uniform
edit laws (fork-alone <= 5e-11).
**Which forks cost.** Hand argument (not machine-checked), D frames: for SUF, L2D and VC2 the one-glyph E4/E5 c28 fork
with exact return at c29 needs at least one coincidence for any letter differences: each summary keeps the newest
letter (or the word suffix containing it), so a change at c28 also changes the row at c29, and making c28 differ
through an earlier letter instead changes an equal-rank clock among c25-c27. VC alone can be free: if every changed
letter keeps its class, no row changes and a fork lasts exactly as long as the run of changed letters.

**Post-hoc supplement (class-preserving run edits; 9,377 EN / 6,886 FI of 51,974 edit sites were spaces and changed
class).** VC d12: joint .0135-.014 (EN) and .037-.048 (FI) in the D frames (fork-alone .022-.115 = the packets with no
changed space; repeat-alone .42-.69); D9 frames <= 1.2e-10 (D9's unequal E4/E5 c25 needs a fifth changed letter, so
31-48% reject). VC d8: <= .001 (repeat-alone <= .012). VC d4/d6: 0 (repeats). VC2, SUF, L2D: every cell <= 5e-14
(four-letter runs keep the exact newest letters different at the return).

**Matched nulls (descriptive).** (a) 99 random-head decks: all 99 meet the eye clause in every rule (their E(frame)
median 3, max 7-23); (b) 99 shuffled-glyph controls (same forks, E median 3-4): all 99 meet it. As in W744 the
verdict comes from the eyes' glyph equality pattern and small unmasked repeat counts, which any deck shares.
(c) Plants: see the table; the eye's largest joint is below 39-40 of 40 plants in every rule.

## Limits
- Conditional on the family as specified: one stationary table with an independent uniformly random injective row
  per summary value, a mask common to all panels at a clock (W679), stable deletion from D9 or D, the c1/c3 frames, and
  the four summaries at d = 4, 6, 8, 12 only (other summaries, depths or class sets are untested).
- The repeat side needs the true mask among W735's 13 per frame; with another common mask the eyes' unmasked repeat
  count is unknown and only the fork side applies. The fork side holds for any common mask.
- Source law: Kalevala EN27/FI30 with W744's copies and its two edit laws (the rule), plus a post-hoc class-preserving
  run law (descriptive only). Edits that are not letter-for-letter substitutions at fixed positions (insertions,
  deletions, shifted words) and two-letter changes inside four-glyph forks (which VC2 and L2D could use) were not
  sampled. Nothing about E4/E5 c38-c40 or the other atlas passages is assumed.
- The fixed joint rule could not separate any rule because plant fork patterns vary; the descriptive repeat-factor
  split was chosen after seeing the result. The fork lower bound for SUF/L2D/VC2 is a hand argument.
- Monte Carlo averages of upper bounds; conditional model statements, not discovery p-values. Necessary-condition test
  on previously exposed input; no fitting, no gate credit. Usage stayed at 19% of the weekly cap.

## Next
1. Literal VC-row trial: rows = successive Park-Miller shuffles assigned to vowel/consonant/space patterns of the last
   12-16 letters in first-use order (or seeded by the pattern code), under W735's masks and deck D; known-key decodes
   of all nine panels judged by readable text and re-encryption (about 60 minutes).
2. Test VC's sharp prediction on the other aligned passages (W726's atlas, E4/E5 c38-c40): under VC a fork must be as
   long as its run of changed same-class letters, so every aligned unequal run must be followed by an exact return
   with no lag; count runs whose rank pattern breaks this (about 30 minutes).

WORK_SUMMARY id=W755 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=18
