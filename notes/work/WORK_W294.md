# W294 — Batch affine crib forecasts and check late wrong openings

## Result

Neither fresh cohort qualified under W272's all-tickets completion
rule. Splitting capped disjunctions recovered all 644 single-cell
forecasts on the six matched development tickets. The separate-reset
side solver preserved the earlier forecasts and certified 274
additional cells across those matched present wires and clones.

One of the six late wrong bank openings admitted exact 1,027-cell
re-encryption under two schedules. Six incorrect letters stayed unanimous
even at full length, including one after cell 40. Four wrong openings
were excluded by cell 64, and one remained unresolved. The experiment
used synthetic inputs.

## Test as fixed before running

Fixed at 2026-12-04T20:27:04Z. Synthetic only. The inputs are the local
PG45046 text, the W272 protocol, bank and near-control receipts, and the
named W122/W240/W256/W272 dependencies of the staged solver. The Eye wires,
private fixture and historical answer files stay closed. The targeted ledger
search found the supplied affine action forecast (IDEAS 67), unknown affine
projection (IDEAS 30), and the fixed-insertion source screens. W240 and W256
used truth-seeded banks. W272 froze a bank, added independent and near-source
controls, and searched one forecast cell at a time (including the future-rank
follow-up). W294 changes the query to a disjunction and searches all legal
schedules for the six certified 40-cell wrong openings at later horizons.
W272's grades and caps stand.

- Restore the exact 32 W272 bank entries by deterministic regeneration and
  verify the committed per-entry and bank hashes. Retain the FI30 schedule
  law, 24-cell opening tree and the nine lengths
  `98,102,117,101,136,123,118,119,113`, without a frame action. Retain the
  paragraph splits (bank bins 1–2, continuations and absent sources bins 3–4),
  source draws with at most 128 attempts, uniformly selected deck and
  schedule, and the anchored separate-reset clone of each present plant.
  Keep the 24 fresh paired tickets `294010–294033`; independently draw one
  out-of-bank source per ticket and select the 24 distinct present indices
  from the W272 stream convention with seed 294000 and role `truth-index`.
  Separate stages prepare the packet, seal the training census, seal both
  holdout forecasts, then score. Score only after all fresh forecasts are
  sealed or their ticket cap is recorded. Withholding is procedural in the
  shared workspace.
- Enumerate all 32 × 24,645 bank/schedule settings per wire in both reset
  modes with W240's two training routes, and use W272's compiled literal
  replay for all accepted training bindings. For each training-legal common
  schedule and horizon 32, then 40, find one full legal extension. Use its
  tail as a reference and test whether a legal extension differs in at least
  one currently unproved cell. A verified counterexample removes all cells
  it changes from that setting's candidate forecast, and a checked
  exhaustion proves the remaining cells together. Reuse earlier checked
  exclusions and certified cells at the longer horizon. Keep the W272
  Follow-up 3 caps of 1,000,000 nodes per route for baseline and 250,000 per
  route for a disagreement. A capped proof leaves its pending cells blank.
  Every new exclusion requires both the original-slot and physical glyph
  representations to finish. A returned key must independently re-emit the
  supplied prefix and entire holdout, including any claimed difference.
- Under separate resets require a common schedule and independently legal
  panels, retaining W272's separate-deck representation and 25,000 nodes
  per route. Examine the baseline of every training-legal setting, even when
  no cells are still eligible for a whole-bank forecast. Check clone
  agreement under canonical glyph renaming. In both modes drop only
  checked infeasible settings. A bank forecast needs at least one proved
  legal extension and a unanimous certified letter across every still
  possible setting. A blank earns no credit. Record query caps and paired
  stage caps separately.
- Qualification keeps the original 75 aggregate process CPU seconds per
  paired ticket (preparation, training, both reset modes, all three arms,
  witness checks and scoring). All 24 tickets must finish. The present
  common-reset arm needs at least 18/24 correct sole openers and at least
  16/24 packets with eight correct horizon-40 forecasts across at least
  three bodies. The independently absent arm permits at most 2/24 false
  singletons at training. Neither primary common-reset arm may issue a
  wrong forecast at either horizon. The capped local queries follow
  W272's abstention rule. Report the stricter count of tickets with every
  individual continuation question settled as well. This qualifies only
  the supplied-bank crib prerequisite.
- Before the fresh suite, compare the original single-cell queries and
  batched queries against full enumeration of all 120 decks, all legal toy
  schedules and both reset modes on 24 fresh five-card, three-reader,
  three-body cases (294800–294823), alternating inclusion, with anchors
  and both holdouts. Check every batched route's Boolean answer directly
  against the oracle, including deliberately strict caps and target sets
  with more than one cell. Then compare both solvers on eight identical
  paired development inputs (294110–294117, index stream 294100), giving
  each arm its own equal 75-second budget with common staged preparation
  and training charged to both. Compare completions, logical answers and
  proved forecast counts, native queries/nodes, and stage CPU. A comparable
  complete no-cap proof must give the same cells. A cap can only cause
  abstention, and contradictory proved certificates fail the cross-check.
- In the separate stress arm select exactly the six rows in the committed
  W272 near receipt with a feasible common-reset membership at 40.
  Regenerate the same synthetic controls from the public tuple and source
  seeds, without reading historical answer files. Independently re-enumerate
  the full training menu and require the legal schedule lists to match the
  receipt. Extend every one of those schedules at 64 and full length,
  using the same two representations with sound future-rank bounds for
  long searches. Carry only checked exclusions and certificates forward.
  Give each case 120 aggregate process CPU seconds over both horizons
  and replay/verification. Reserve the last three seconds for grading a
  sealed shorter horizon if the full-length stage caps. Preserve every status and forecast sealed before
  grading. A horizon is proven empty only if all settings are independently
  exhausted. A complete literal replay suffices to prove a wrong opener
  still legal. Capped survivors are UNKNOWN. Score unanimously forecast
  cells against the actual synthetic source, including whether any first
  error occurs after 40 or 64. These selected hard negatives are distinct
  from the primary omitted-source control and carry no population rate.

## What was run

Python 3.9.6 on PATH and the system C compiler ran from the repository
root. W294 regenerated the frozen bank byte for byte. The independent
PG45046 parsers agreed on 514 normalized paragraphs and 462,377
characters, with quarter boundaries after paragraphs 98, 223 and 377.
The bank had 32 entries and the manifest pinned the 24,645 schedule
representatives, the source, dependencies, and native builds. All
preparation, training, holdout and scoring stages used at most two
CPU-heavy child processes. Each forecast worker received only the bank,
training seal, and ciphertext holdout. Answer scoring started after the
cohort's forecast stages were sealed or capped. The workers shared a
filesystem, so this was staged withholding with no permission isolation.
[Frozen protocol](../../results/work/W294/protocol.json)

Run from a fresh W294 output directory under the same checkout.

```sh
mkdir -p scripts/work/W294 results/work/W294 generated/work_W294/tmp
printf '*\n' > generated/work_W294/.gitignore
export TMPDIR="$PWD/generated/work_W294/tmp"
export PYTHONDONTWRITEBYTECODE=1
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W240/menu.c -o generated/work_W294/menu.so
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W272/fast.c -o generated/work_W294/fast.so
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W272/shared.c -o generated/work_W294/shared.so
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W294/continuation.c -o generated/work_W294/batch.so
cc -O3 -std=c99 -Wall -Wextra -Werror -fPIC -shared scripts/work/W294/separate.c -o generated/work_W294/separate.so
python3 -B scripts/work/W294/study.py run
python3 -B scripts/work/W294/lift.py
python3 -B scripts/work/W294/localize.py
python3 -B scripts/work/W294/followup.py
python3 -B scripts/work/W294/replay.py
python3 -B scripts/work/W294/long_forecasts.py
python3 -B scripts/work/W294/side_control.py
```

The first setup stopped when the in-memory paragraph coordinates used
tuples and the public receipt used JSON arrays. The second setup stopped
when the imported consensus helper was missing. Both were corrected
before the first development draw. The localization launcher initially
stopped at worker startup because of a missing import. That attempt ran
no search. The corrected launcher kept the same localization rule.

### Follow-up — Localize the end of the wrong-opening extensions

Fixed at 2026-12-04T20:37:56Z, while the development comparison was running
and before either longer stress horizon. Use the same six wrong openers and
all their training-legal schedules. Start with the checked 40-cell
survivors and the sealed stress endpoints. At common depth `h`, use the
first `min(h, body length)` cells from each body. Locate the last feasible
and first independently excluded depths by monotone bisection. Probe the
untested depth closest to the bracket midpoint, breaking ties toward the
earlier depth. Stop at an adjacent bracket, full feasibility, or twelve
new depth probes per schedule. UNKNOWN tests never tighten a bracket.

At an exact failure depth, keep all ciphertext through the last legal
depth and try deleting each newly disclosed cell once in natural panel
order. Drop a cell only with checked exhaustion under the remaining
constraints. A literal legal witness after dropping a cell proves it
necessary for the final subset by monotonicity. Report whether a single
new cell suffices or the conflict needs simultaneous disclosure across
bodies. Call the subset inclusion-minimal only if every retained cell
has a deletion witness. Recheck all new exclusions in both native
representations and every new key with a second Python pop-and-insert
trace. Give this localization diagnostic a separate 120 aggregate CPU
seconds per case, including checks. Preserve partial schedule records and
the original 64/full-length outcomes. This extra arm cannot change the
original stress or crib-prerequisite grade.

### Follow-up — Split capped batches and compress separate-reset search

Fixed at 2026-12-04T20:41:19Z after the development comparison. Six
paired forecasts finished per solver. Every overlapping cell agreed.
The original single-cell solver certified 516 cells left blank by the
first batched solver. Two development tickets capped in both methods.
One of those tickets had 40,669 separate-reset settings on each of the
present and clone wires. The fresh W294 suite retains its first protocol.

For common resets, keep the same baseline search and horizon
inheritance. Limit each multi-cell disagreement query to 16,384 nodes
per representation. If a disjunction remains unresolved, divide its
pending coordinates into equal halves in natural body/cell order.
Continue independently within each half. Keep the original 250,000
per-route cap for a singleton. A verified alternative knocks out every
cell it changes, including in its sibling half. Each checked exhaustion
certifies just the cells it tested. Keep capped singleton cells blank.

For separate resets, independently solve each body with two exact
representations. After each insertion, cards never yet read occupy
contiguous outside blocks. The exposed cards between those blocks and
the insertion depth form two ordered lists, with the most recently
emitted card at the insertion depth. A read from either side pushes
that current card onto the inner end of the read side. A new glyph can
take any readable rank in the unread block of its side. That choice
affects its letter but neither the subsequent exposed-card order nor
the number of free cards. For a requested disagreement, prefer a
different readable rank within the side whenever one exists. Thus
branching on side covers existence and the disjunction, while a
physical representation can choose a representative rank per side
and construct a deck. Verify exclusion with both representations and
replay each witness by literal remove and insert. Batch disjunctions
within a panel and retain the original 25,000 nodes per route.
Enumerate the baseline of every training-legal separate-reset setting.

Audit both changes on the 24 complete-deck toys and on direct
multi-target queries with both routes, including outputs whose fresh
rank can vary while the side stays fixed. Use the same eight sealed
development inputs with their own equal 75-second budgets and charge
preparation/training as before. Compare overlaps, supported cells,
membership statuses, caps and per-mode CPU. If the toy audit passes
and the development proofs contain no contradictory certificate,
test 24 new pairs `294210–294233` with present-index stream 294200,
retaining the original source, bank, controls, staged withholding,
paired CPU budget and qualification rule. Keep all earlier grades.

### Follow-up — Independently replay the sealed witnesses

Fixed at 2026-12-04T20:48:53Z after the first fresh forecasts and before
this replay. For finished fresh and split tickets and every sealed wrong
opening stress horizon, independently decode every saved common-reset
reference and alternative deck by locating each emitted glyph and
inverting the affine rank map. Use literal pop-and-insert on a complete
deck, check the entire crib and horizon, and check that all alternative
keys agree with every cell marked unanimous. Rebuild the union forecast
from the per-schedule statuses and compare it to the seal. Independently
replay all full planted paths and anchored clone keys for the scored
tickets and any prepared but capped tickets. Check all sealed training
menus against the frozen index draws. Count duplicate late-source
window coordinates across cases and report distinct full source-window
vectors. This is a read-back audit of already sealed artifacts. It does
not replace any in-budget proof or change a cap.

### Follow-up — Carry wrong cell certificates to full length

Fixed at 2026-12-04T20:50:55Z after the stress forecasts and scores were
sealed. For every stress opener with a full-length witness, take all
wrong forecast cells in its committed W272 horizon-40 grade. Test the
disjunction of disagreement with those letters at cell 40 under each
training-legal schedule still possible at full length. A checked exhaustion in both representations
proves that every full-length extension of the same schedule also has
the specified letters. Split a capped disjunction so any cell with a
settled proof remains credited. For a schedule already excluded at full
length, the full exclusion suffices to remove it from the union. Retain
UNKNOWN for every other capped setting. Reconstruct the plaintext of
each saved full-length alternative deck independently, verify the
claimed cells and exact re-encryption, and count its differences from
the plant by body. Keep this audit within the unused portion of the
original 120 aggregate CPU seconds per stress case. These are separate
historical certificates, with the original W294 broad-forecast blanks
and W272 grade preserved.

### Follow-up — Seek newly certified wrong cells after 40

Fixed at 2026-12-04T20:54:09Z after the five lifted certificates passed.
For each full-length stress survivor, compare the saved full-length
witnesses to fix reference letters where all those witnesses agree.
Use cells 41–48, 49–64 and 65–80, testing each group against the
ciphertext through the end of its own block. Each remaining schedule
must independently exhaust the disagreement query before its reference
letters can contribute to the full-length forecast. Split capped groups
in natural order. Use 16,384 nodes per route for groups, 25,000 for
singletons and future-rank bounds in both representations. A legal
truncated extension differing at a cell makes it uncertifiable by this
test. Count it as ambiguous at full length only if the same deck legally
continues to the end. Require a full witness and independently replay all
new witnesses. Seal the case before comparing any new letters with the
plant. Use only the time remaining from the same 120 aggregate CPU
seconds after the stress and lift, with two seconds reserved for scoring.
If capped, preserve the earlier seals and grade completed blocks only.

### Follow-up — Replay a wrong separate-reset forecast

Fixed at 2026-12-04T21:16:33Z after scoring the split cohort. For every
independently absent case that issued a wrong separate-reset forecast,
repeat the two scored horizons with the original W272 one-panel
slot and literal-deck queries. Reuse its sealed training membership
and ciphertext. Compare all candidate schedule dispositions, the
unanimous forecasts and the erroneous cells, with no second chance
after a cap. Charge this replay to the remaining 75 CPU seconds of
that ticket. The result can corroborate an ablation failure and
cannot change the frozen common-reset qualification grade.

## Results

### Initial batch and matched development comparison

The 24 exhaustive toy cases agreed on 9,216 training decisions, 234
continuation decisions and 4,500 direct disjunction checks. This
included 800 multi-target queries, 200 forced-cap checks, and 50
variable-length stress checks. The independent enumeration tested
1,658,880 panel-deck combinations. [Toy receipt](../../results/work/W294/toys.json)

Both development solvers finished the same six of eight paired tickets.
Tickets 294113 and 294115 capped in their forecasting stages. On the six
paired completions, 128 common-reset forecast cells overlapped and their
letters all agreed. The single-cell method certified 516 additional
cells. The one-cell and whole-disjunction forecasts used 164.272 and
27.037 aggregate forecast CPU seconds, respectively, and made 2,003 and
248 common-reset native queries. The speed gain came with a loss of
coverage. A cap on one broad disagreement query blocked every cell still
in its target set. [Matched receipt](../../results/work/W294/comparison.json)

### First fresh cohort

Training finished on all 24 paired tickets. Each common-reset present
wire had its correct sole bank member. All 24 independent absent wires
and 24 anchored clones had empty common-reset banks. In the separate
mode, the present and clone menus matched. Each had 23 sole correct
openers and one menu with multiple bank members. Three absent menus had
multiple members, and 21 were empty. Neither mode made an absent false
singleton at training.

Twenty tickets finished scoring in 265.010 aggregate CPU seconds.
The forecast stages of tickets 294017, 294024, 294025 and 294033 capped.
Each census route checked 56,782,080 training settings on the 72 wires,
with 47,318,400 on the 60 scored wires. The in-budget full-key replay
checked 61,620 body cells per
orientation. The common-reset present forecasts were all correct, but
only 6 of the planned 24 cases had enough forecast cells at horizon 40.
Four scored tickets had every asked common-reset continuation question
settled, and one had every asked separate-reset question settled.
[First fresh receipt](../../results/work/W294/fresh_batch.json)

| Wire and reset assumption | Correct at 32 | Correct at 40, cells 25–32 / 33–40 | Supported at 32 / 40 |
| --- | ---: | ---: | ---: |
| Present, common deck | 270 | 360 / 301 | 5 / 6 |
| Present, separate decks | 156 | 133 / 0 | 9 / 7 |
| Clone, common deck | 0 | 0 / 0 | 0 / 0 |
| Clone, separate decks | 156 | 133 / 0 | 9 / 7 |
| Independently absent, either deck mode | 0 | 0 / 0 | 0 / 0 |

I inspected complete synthetic forecast spans, including the 16 cells
`TULLA SISÄLLE SI` in 294020 W3 and `N HUOMASI SIINÄ ` in 294028 E4.

### The six W272 late wrong openings

All six matched their original synthetic packet hashes and sole
wrong-opening training menus. Eleven training-legal schedules were
checked in each horizon. The two stress stages and verification
used 163.076 aggregate CPU seconds across the six cases. Four cases
had no 64-cell extension and hence no full-length extension. One
remained unresolved. One had full witnesses under two schedules.
The initial broad disjunction released zero forecasts at both horizons.
[Stress receipt and keys](../../results/work/W294/late_openers.json)

| W272 case | Training schedules | At 64 | Full length |
| --- | ---: | --- | --- |
| 272314 | 5 | 4 feasible, 1 excluded | 2 feasible, 1 excluded, 2 UNKNOWN |
| 272315 | 1 | Excluded | Excluded |
| 272321 | 1 | Excluded | Excluded |
| 272322 | 1 | UNKNOWN | UNKNOWN |
| 272324 | 2 | Both excluded | Both excluded |
| 272327 | 1 | Excluded | Excluded |

For case 272314 the two legal keys re-emitted all 1,027 cells exactly.
The bank opener has `T` at W2 cell 24, where the plant has `K`.
Their plaintexts differed from the intended source at 153 (14.90%) and
180 (17.53%) cells. A separate lift accounted for every training-legal
schedule. Four checked horizon-40 exhaustions proved that all still
possible full extensions preserve the five historical forecast letters.
The other schedule was already excluded at full length. The five
synthetic letters are wrong in every full extension of this bank opener,
including the complete witnessed keys. Lift and initial stress on this
case cost 73.253 aggregate CPU seconds. [Lift receipt](../../results/work/W294/lift.json)

The final row below is the additional cell certified by the later-block
check.

| Body and cell | Certified letter | Planted letter |
| --- | --- | --- |
| W1 26 | T | E |
| E2 31 | T | H |
| E2 33 | Q | N |
| E3 30 | T | H |
| E3 35 | Q | N |
| E4 43 | T | K |

The later-block check compared 30 replayed full witnesses. In cells
41–48 they agreed at 43 positions and showed ambiguity at the other
29. Across every still-possible full schedule, two-representation
exhaustion through cell 48 certified seven reference letters at full
length. One of those seven was wrong, at E4 cell 43. The block cost
14.603 CPU seconds. The targeted 49–64 stage consumed the remaining
search allocation and capped. The 65–80 block was unavailable. The five
earlier wrong letters and the new one remain separately certified.
[Later forecast receipt](../../results/work/W294/long_forecasts.json)

I read both full synthetic alternatives across all nine bodies. They
preserved recognizable Finnish words and phrases amid disrupted words.
The same schedule used to make the plant, `(28, 25, 11)`, admitted the
153-difference alternative.

### Failure depths on the late controls

The localization run finished four case searches in 153.456 aggregate
CPU seconds and retained partial results for the two capped cases.
It located five adjacent feasible/infeasible boundaries. Four had
a single newly revealed cell sufficient for exclusion with the entire
preceding depth held fixed. The other boundary retained two cells,
with one deletion question unresolved. [Boundary receipt](../../results/work/W294/localization.json)

| Case and schedule index | Last legal depth | First excluded depth | Newly revealed cells retained |
| --- | ---: | ---: | --- |
| 272315 / 3482 | 46 | 47 | W4 and E5, minimality UNKNOWN |
| 272321 / 23398 | 50 | 51 | E4 |
| 272324 / 24253 | 55 | 56 | E5 |
| 272324 / 24306 | 43 | 44 | W4 |
| 272327 / 7908 | 42 | 43 | E2 |

The localization budget capped on 272314 and 272322. The first
retained both full-length legal schedules, while the latter retained
its cell-40 lower bound with no new exclusion. The one-cell subsets
are conditional on retaining all bodies through the preceding depth.

### Split batching and the separate-reset continuation

The second exhaustive toy check agreed on 192 bank-level forecasts,
200 continuation decisions and 6,308 direct side-query decisions.
It included 418 forced splits, 788 multi-target side checks, 288
deliberate adjacent-repeat controls, and 104 toy coordinates with
different legal first-read ranks on the same side. The two compressed
representations matched complete-deck enumeration on the separate
mode. [Split toy receipt](../../results/work/W294/split_toys.json)

The split solver finished the same six development pairs. Its 644
common-deck forecast cells exactly matched the single-cell solver.
This restored all 516 cells lost by the first broad batching method.
The separate-reset solver preserved the earlier 278 cells and added
274 across the present wires and their relabelled clones. All six
scored separate-reset tickets settled every continuation query. The
split variant used 149.628 forecast CPU seconds on those tickets,
including 0.111 seconds in the side representation itself. The
single-cell comparator used 164.272 seconds for the same scored
tickets. Both solvers still capped on 294113 and 294115.
[Matched split receipt](../../results/work/W294/split_comparison.json)

### Fresh split cohort and independent replay

The split solver finished 21 of 24 paired tickets in 539.102 aggregate
CPU seconds on the scored tickets. Forecasting capped on 294218, 294231
and 294233. The present common-reset forecasts were all correct, and
16 of the planned 24 tickets met the 40-cell support threshold. All 24
present wires had the correct sole training opener. All 24 absent
wires and 24 clones had empty common-reset training banks. The
separate-mode training counts across all tickets were the same as in
the first fresh cohort. The separate solver settled every continuation
question on all 21 scored tickets and used 0.500 CPU seconds in its
forecast function across them. The common forecast function used
328.495 seconds, and three tickets had every common-reset question
settled. Node or CPU limits left the rest partially unresolved.
[Split protocol](../../results/work/W294/split_protocol.json) [Fresh split receipt](../../results/work/W294/split_fresh_batch.json)

| Wire and reset assumption | Correct at 32 | Correct at 40, cells 25–32 / 33–40 | Supported at 32 / 40 |
| --- | ---: | ---: | ---: |
| Present, common deck | 874 | 837 / 420 | 19 / 16 |
| Present, separate decks | 237 | 263 / 213 | 15 / 17 |
| Clone, common deck | 0 | 0 / 0 | 0 / 0 |
| Clone, separate decks | 237 | 263 / 213 | 15 / 17 |
| Independently absent, common deck | 0 | 0 / 0 | 0 / 0 |
| Independently absent, separate decks | 0 correct, 1 wrong | 0 / 0 | 0 / 0 |

The separately reset absent plant 294224 had nine legal bank members
at training. Two of its 63 settings extended to cell 32 and jointly
forecast `Z` at W3 cell 28, where the plant has `A`. Every setting
was excluded through cell 40 by the side solver. An independent replay
using W272's full deck states reproduced both horizon forecasts and all
63 membership dispositions at cell 32. At cell 40 it independently
excluded 61 and left two UNKNOWN. The same absent case had an empty
common-deck training bank. This control error occurred outside the
common-reset qualification rule. [Separate-reset replay](../../results/work/W294/side_control.json)

The second literal interpreter reconstructed 120 baseline keys and
1,598 alternative keys across the fresh and late stress seals. It
decoded 597,378 continuation cells, rebuilt 3,062 released common-reset
forecasts, and replayed all 147,888 planted ciphertext cells, including
the prepared but capped tickets. Both arms had 48 distinct full source
window vectors and 432 distinct component windows within each arm.
The 864 component windows were also distinct across the two arms.
The read-back audit used 3.291 CPU seconds. I inspected the split
cohort's synthetic forecast spans, including all 16 cells
`ILMILLÄ JA KYYNE` in 294217 W2. [Independent replay](../../results/work/W294/replay.json)

The fixed note sections, pinned source files and native libraries
verified against their recorded digests. The 18 compact JSON
receipts total 964,254 bytes. The largest is 296,543 bytes.

## Limits

The cohorts condition on the fixed 32-tree bank, the PG45046 source
and splice rules, and the FI30 insertion model with the stated menu.
Training specificity and forecast coverage apply to those draws.
The six late alternatives were selected for an existing 40-cell
witness, so their survival rates describe those cases only.
Even an exact full forecast can agree on the wrong source if the bank
omits the intended opening. The separate-reset side proof relies on
each body having its own unnamed initial cards. Common resets tie
those original slots across all bodies. Local search caps leave proof
questions UNKNOWN, and whole-ticket caps prevent qualification.
The Eye data and owner unknown-key recovery gate remain untested.
Further work on the unresolved settings needs a different common-reset
search or an independently frozen control design.

## Next

- Test an omitted-opening veto that checks one-letter bank neighbours
  under the same affine law. Measure how often the veto catches new
  hard negatives and how often it abstains on fresh correct openers.
  Estimated 75–90 minutes.
- Test shared side constraints across all bodies before assigning
  still-unread cards to exact slots. Compare the resulting common-reset
  proof cost on fresh capped-style tickets with exhaustive toy checks.
  Estimated 90 minutes.

WORK_SUMMARY id=W294 verdict=TOOL readable=no gate=failed
