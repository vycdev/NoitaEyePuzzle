# W828 — Let the previous word set part of the next word’s key (Codex worker, GPT-6, 2026-12-15 05:04:04–06:01:53 UTC)

## Result

**NOTHING.** None of 2,304 keyword settings decoded a complete panel. The longest prefix had nine characters.
Both searches ruled out every one of the 2,916 combinations of trace and nonzero multiplier by the third word.
Even if the next shift can depend on all earlier words and words can be empty, the [smallest alphabet](#follow-up-12-and-12a-results) needs **48 nonzero values**, against the proposed limit of 36.
The [wider mask test](#follow-up-9-and-11-results) also ruled out the previous-sum rule with a new multiplier at each word under the original length and alphabet bounds.
These are limits on additive word shifts in the tested frames. They leave the Eye Messages unsolved.

## Test as fixed before running

W828 only. The nine panels are public and previously studied. No held-out claim,
fitted Eye key, inferred reading from the decision test or recovery gate.
Targeted searches of notes/IDEAS.md and data/research-map.json for previous and
preceding words, word shifts, clocks, feedback, sums and W753/W828 found no
equivalent test. The October 12 Space-word-clock83 uses within-word position.
[W753](WORK_W753.md) uses shared shifts, [W741](WORK_W741.md) changes speed and
[W811](WORK_W811.md) tests edits. Here the last completed word changes the shift
separately in each panel. Even words of the same length can change it differently.

Use W753 frames.py and trial.py conventions and W735 shuffles. Cross-check
data/derived/messages.json and data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3
E4 W4 E5 order. Check results/work/W671/deck.json. Reset each panel. Start
234899046, multiply by 16807 mod 2147483647 before each draw, round i times the
state divided by the modulus to nearest and swap that position with i, descending
from 82. Stop after 9, 82 or 83 draws (last a singleton). Keep the panel label
at c0. Stable deletion (SD) omits the previous glyph from the deck and reads the
zero-based index y, beginning at c1 with previous deck top or c3 with previous
5. The moving deck starts unchanged at c1 (F3) or with 5 swapped to top at c3
(F2). Read slot y+1, exchange it with top and rotate the tail left zero (U0)
or y+1 (U1). At each body clock t starting at zero shuffle a fresh identity of
82 entries by 81 more draws from the matched stream. P[t] is the resulting list
or its inverse throughout. Compute z=P[t]⁻¹[y]. Check all 3×6×2 packets against
W753 certificate.py from base-five digits and by forward replay.

Work mod 82 with X(space)=0. Emit z=X(x)+k[w]+aH, including on the trailing
space. Each panel starts w=H=0. Only after a space advance w and replace H by
the sum of letter values since the last space. Literal menu uses EN27/FI30 and
the eight W709 keywords as in W753. Keyed order is distinct in-alphabet keyword
characters then remaining characters in alphabet order. Map index j to j or
floor(82j/A), then subtract the mapped space. Use cyclic Unicode keyword code
points for k, both signs a=±1. That gives 2,304 settings and 20,736 panel reads.
No word filters. Record first invalid event or completion, check by enumerating
forward columns and re-encrypt all accepted prefixes through the frame. Read
every complete output. Stop widening on credible sustained English or Finnish,
requiring independent exact re-encryption of all nine for a solution.

Decision only, no text or key output. For each of 36 packets and each a=1..81
allow every common digit independently by word number, and one shared set of
at most 36 nonzero letter values. Words have 1..32 letters, permitting a
terminal space or unfinished word. At a node try all 82 digits. The first
z equal to k+aH in each active panel must end the word. If absent take the
entire suffix. Reject bad lengths and accumulate the union of all nonzero
differences over all words. Compute H anew by summing those differences with
multiplicity. Cache a proved failure for a subset of used values only at
identical offsets and previous sums. Its extensions cannot shrink the union.
A complete path suffices since distinct differences can be named injectively
and unused letters assigned free values. Independently scan candidate endpoints
and check every digit at each rejection node. Test 26 and 29 by inclusion where
possible. Compare a=0 with W753 decision.py for all three limits.

Controls before Eyes. Enumerate legal tiny texts, charts and keys and compare
both decisions over entire small packet spaces including composite moduli.
Use Random(828) for 48 nine-panel practice packets balanced English/Finnish
from data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt with
W709 normalization and constructed openings. Cover all frames, nonunits,
wraparound, differing sums at equal lengths, unused letters and both endings.
Check positive decisions, literal round trips and budget sentinels. Limit
2,000,000 digit branches per trace and multiplier per route, 1,500 CPU seconds
per route on Eyes and 600 on comparisons. A cap, discrepancy or unverified
rejection stays UNKNOWN. NOTHING requires literal misses and checked rejection
of all 2,916 cells. Compatibility alone is UNCLEAR. No statistical selection.

<details>
<summary>Follow-up protocols and development corrections, each fixed before its own test</summary>

### Follow-up 1 — Separate length from alphabet

Fixed after the primary result. Keep the 36 packets and every fixed multiplier
including zero. Test (L) the 1..32 grammar with all 81 nonzero values allowed,
(G) no length constraints whatsoever, including leading and consecutive spaces,
with the global 36 limit, and (F) the same unrestricted grammar with a fresh
set of 36 nonzero values at **each word number**, shared across panels. In F
the next sum uses the numerical values of the last word as emitted. A failure
of F implies G. Run G directly too. No assumptions about names. Use independent
first-hit and endpoint traversals, finite checks, long and empty words and
positive practice packets under each relaxation. Report decisions and how many
word numbers are needed. Keep primary caps per cell and cumulative CPU caps.
No positive carries reading credit or changes the primary rule.

### Follow-up 2 — Vary the multiplier at every word, with memory and length

Fixed after L, G and F each failed throughout. Retain all matched packets.
Extend the common digit by **arbitrary new coefficients at each word** on
(i) the last sum, (ii) that sum and last length, (iii) the last two sums and
(iv) if tractable the separate sums of *every* prior word. Include zero.
Empty prehistory contributes nothing. In (ii) this also covers using a
nonzero space offset in the sum of letter codes, and in (iv) running totals
and any linear recurrence over past sums. Try F and L independently. If one
of these cannot be closed, also try the ordinary global 36 limit and 1..32.
A proof for a superset carries down. A cap on one relaxation stays UNKNOWN.

For fixed prior histories the allowed simultaneous space vectors are a linear
span modulo 82 of the all-ones vector and the columns in question. Remove
aliases when possible, checking equality by direct enumeration or independent
arithmetic modulo 2 and 41. Reject a partial choice if some panel has no legal
endpoint or the required union is too large. A verified partition of the
coefficient choices is allowed. Check by a second traversal or explicit branch
coverage. Keep the two million branch ceiling per packet and law on each route,
counting restricted search choices, and cumulative CPU caps. Use forward
tiny checks, including rank loss, and variable-coefficient practice cases.
No names or actual key recovery.

**Follow-up 2 replay correction.** The first F/all comparison stopped at two
positive decisions with different traversal counts (21 versus 117 nodes).
One row table lists codes numerically, the other in order of occurrence, so
the first complete path need not occur at the same depth. Sort both lists by
code and repeat the controls and run. No credit from the interrupted run.

### Follow-up 3 — How much can the mask choice matter?

Fixed before widening the mask menu. Use the exact W753 Follow-up 4 grid
with W828's previous sum. Deck stops after 9..83 draws, all six rules,
0..6,806 extra draws before the first mask, strides 81 or 82 (singleton),
fresh Q, cumulative Q_t∘…∘Q_0, or either inverse. At event t use mask index
t, t minus the number of earlier spaces, or the number of letters since the
last space. Include identity once per rank packet. Collapse equal rank traces
over overlapping draw intervals as W753 did. The opening mask clock agrees
across the three choices. Retain the primary grammar and 36-value global
limit. Test the stronger last-sum law with a **new multiplier per word**,
zero allowed. For any compatible or capped case try the original constant
multipliers without reporting a positive as a reading. Test all original
36 without gaps as a check. Run by ascending absolute draw. Try length-based
intersection of possible corrected digits versus an independent row scan
and distinct mask construction. Equal previous sums allow one common effective
shift, including at the first word. A rejected common prefix eliminates all
continuations. Count only branches surviving necessary endpoint intersections
against two million per trace per law. Allow at most 650 CPU seconds per route
from the remaining overall Eye allowance, reporting only paired complete scope.
Use planted bilingual cases, both gap ends, direct small checks, impossible cases
and independent mask replay. No new literal search or significance claim.

**Follow-up 3 development.** Before running the grid, a local sum variable hid
the launcher function, then the native input check rejected a practice passage
over 136 events after the added opening. Rename the launcher and take the
first 136 events at most for these controls, consistent with the mask library.
Repeat all checks. No change to the Eye inputs.

### Follow-up 4 — Nonlinear feedback and simultaneous length history

Fixed before testing these extensions. On the 36 original packets and the
primary grammar and shared 36-value alphabet, test arbitrary common linear
combinations of both the lengths and the sums of **all** earlier words at
once. Separately allow any polynomial in H of degree ≤2, then ≤3, and if
tractable any degree, all coefficients new at every ordinal. The last case
is equivalent to arbitrary tables of H mod 2 and H mod 41 for the two output
components independently. Also test any lookup table of H mod 82, updated
freely each word, the most general version depending just on H and w. If
that fails it implies every polynomial rejection. Conversely if compatible
it establishes no reading. Keep the two million branch ceiling per law,
paired projection calculations and cumulative time caps. Reserve at most
150 CPU seconds per route here. Try the simultaneous linear test and quadratic
first. Include finite polynomial image checks and controlled variable
coefficients. In a separate replay, check all complete negative conclusions
about the primary grammar made with the span test by independent endpoint
and coefficient constraint search.

**Follow-up 4 control correction.** On the first native practice run at
least one search returned the two-million-choice sentinel. The control driver
asserted every result was conclusive and stopped before the Eye tests.
Retain these controls, log all cutoffs as unknown and compare every conclusive
decision. Add an exact supplied-equation check on the planted output shifts
and one short forced four-word example for each law, so that a hard practice
case is never needed as evidence of correct arithmetic. No increase to any
branch budget and no search tuning on the Eyes.

### Follow-up 5 — A short contradiction that tolerates missing panels

Fixed after the F exclusions. Use only the original 36 packets, any **fixed**
multiplier 0..81 including zero as a control, the F relaxation (no grammar,
new shared 36-letter support at each ordinal) and common body horizon h
truncating each chosen panel to at most h events. Ask whether **any** of
the 2,952 cells is compatible for a given subset. One compatible cell suffices
to stop testing that subset. Incompatibility requires checked failure across
all cells. Removing panels and shortening the common prefix preserve feasibility,
including when truncating at a space or beginning a word with no more input.

Test every subset by increasing size, with monotone consequences allowed.
Find the smallest subset size admitting a uniform rejection, and the maximum
number of arbitrary panel deletions preserving a uniform rejection. For each
size with failures, minimize the common rejection horizon over subsets. Test
the all-subset worst case for sizes nine, eight and seven where possible.
For the smallest rectangular proof minimize size times horizon, breaking ties
by smaller size then smaller natural-order bit mask. Check both sides of any
reported boundary, using independent decision traversals. Include a small
standalone replay on the selected rectangle from W753 certificate.py.
Use tiny controls and F plants. Keep two million digit branches per subset,
horizon, packet and multiplier and at most 180 additional CPU seconds per Eye
route. If interrupted give only verified bounds. No statistical interpretation.

### Follow-up 3a — Hold the slope fixed in the uncovered interval

Fixed while the 3 scan is running, before its cap or any continuation. Its
timings project an incomplete grid. Keep the 650-second stop and every unknown
for the variable multiplier. For absolute starts from the first draw lacking
paired coverage through 6,889, test precisely the original **constant**
multiplier law, including zero, in both directions. Share the search while
all active panels have equal H. At the first unequal H commit to one multiplier
for the remainder, testing all 82 choices. As before, try each surviving common
digit. For matched-ranking aliases take the union of continuation intervals.
Validate with variable-versus-constant counterexamples on controls and the
original no-gap cases. Cap at 320 additional CPU seconds per route and the
same two million shared branch ceiling per setting. Pair any unfinished
ranges conservatively using the smaller verified absolute start bound.
This can settle the fixed law beyond a cap, never regrade the variable one.

### Follow-up 6 — Can *any* rule on earlier words supply the shifts?

Fixed before testing this relaxation. Use the original 36 packets, grammar
1..32 and one global chart of 36 nonzero letters. Permit an arbitrary
deterministic function of the complete sequence of earlier words to give the
current shift. This includes all functions of the previous word alone plus a
word-number key. The initial shift remains common. When two panels are at
the same word start, identical decoded histories imply identical z prefixes.
Conversely identical z prefixes give identical words by deterministic
decoding, until the panels split. For histories that differ, give the two
panels independent shifts forever, subject only to the global alphabet.
A complete path would define a function on its finite history tree.

Branch by shared histories, trying all legal first endpoints in each live
group. Split into new groups by the consumed words and retain one letter
union. Groups can be processed in any order. Allowed filters include removing
singletons which can finish with the values already used, pruning overfull
supports and checking that each unfinished panel can still finish using
at most the remaining budget of distinct new values. Check by a separately
constructed traversal and tiny forward enumeration including identical and
divergent histories. Test 26 and 29 by inclusion where possible and directly
if 36 remains undecided. Cap at two million branches per packet and limit,
and at most 180 additional CPU seconds per route on Eyes. A cutoff in this
stronger test does not affect a checked narrower decision. No text or word
path output.

### Follow-up 7 — Does the contradiction occur before histories separate?

Fixed after the two whole-history rejections used only 156 and 159 branches
in total. Relax the global letter requirement too. A distinct history may
now choose **any new injective chart, including a space value**, shared only
while earlier complete words agree. At a given start try all space values
and take each panel's first hit, or its entire remaining suffix. The union
of raw residues before those hits gives the exact letter cost of this chart.
The next history classes split by the observed word preceding each hit.
Once separated they never have to agree again. Compute the minimum possible
maximum cost anywhere below each node by minimizing over space choices the
maximum of current cost and child costs, infinity for no choice. Use the same
two endings and 1..32 letters. Also find the minimum permitted maximum word
length with capacity 36. If feasible at 32 this need not imply feasibility
with one alphabet. Otherwise find the shortest common prefix demonstrating
the obstruction. Compare a top-down recurrence with direct decision by a
second route using prefix groups bottom up. Verify that every original
history rejection left open by this relaxation also fails with one alphabet
by independent prefix-group enumeration. Include tiny cases and 48 positive
prose controls. Cap at 2 million branches per packet and law on each route,
100 CPU seconds per Eye route. No name or key inference.

### Follow-up 8 — Leave single panels free after a split

Fixed after 7. Repeat the global 36-value history test with unlimited
positive lengths, and separately with leading and consecutive spaces allowed
and no length limit. In each, also ask whether the contradiction still holds
when every panel is released as soon as its completed history differs from
all other active panels. Test that release with the original 1..32 rule too.
The word which separates a panel must still be paid for. A surviving
relaxation is inconclusive. Use a partition by identical words and an
independent grouping by common raw prefixes. Verify the empty-word and
release conventions on tiny examples and positive controls. No allowance
for a marker which collides with an ordinary letter. At most two million
branches per setting and 60 CPU seconds per route on Eyes.

### Follow-up 9 — Shared-history test across the extended grid

Fixed before applying a history filter to the wider grid. First cover the
unresolved changing-multiplier interval of 3, then the earlier interval
if budget permits. Use the same mask menu in 3 and the 1..32 grammar.
Keep the global 36-value bound and apply the release rule in 8. This
tests a superset of every deterministic choice of a shift for the next word.
In two panels with the same prior history, mask clocks up to their first
different event agree, so equality of their unmasked prefixes through
a boundary is equivalent to equality of their original rank prefixes.
Use this fact to test shared paths without exploring private tails.
Check by direct word comparison or eventwise prefix grouping on a separate
traversal. On any pass or cap, apply the variable last-sum rule to the entire
packet using the independent methods in 3. Count full rejections only if
both routes finish. A cap on the release test remains unknown for the
release law. No extension of the earlier variable-only scan. Keep the
two million branches per setting on each test, allowing 330 further CPU
seconds per route on Eyes, advance through each interval by absolute draw.
Retain input-control agreement with 8 and practice cases covering all three
clocks, including split histories and identical words at different offsets.
No reading, gate or null claim from mere compatibility.

### Follow-up 10 — Which word owns the space?

Fixed after the arbitrary-history test. Stay with the original 36 packets,
global 36, 1..32 letters, both endings, and each fixed a=0..81. On letters
use the W828 shift. Separately change (D) the digit, (S) the sum or (DS)
both **before emitting the space**. Thus a marker at j emits the old or new
common digit plus a times the old or just-completed sum. In D and DS the new
common digit is forced by each chosen marker, and must agree across the
panels which actually emit a marker. A suffix ending in letters contributes
no next-digit condition. In S only, choose a fresh digit at the next depth.
Test the W828 timing too for a cross-check.

A marker can coincide with an old letter, so consider every legal marker
position up to and including the first old-shift hit. Earlier mandatory
letters cannot have zero differences. Try all compatible endpoint tuples,
unite their letter supports, advance and retain every live sum. Cross-check
by independent endpoint generation and digit matching. Use direct finite
forward examples, including early marker coincidences, bilingual packets
and nonunits. Count all attempted digit branches and surviving endpoint
splits against two million per cell. Up to 80 CPU seconds per Eye route.
Compatibility is inconclusive, and these alternative timings change no
primary decision.

### Follow-up 11 — Can an alphabet reset help after the opening?

Fixed while 9 is running. Its first block timing projects a gap at the
end of the changing-multiplier grid. If so, cover only the absolute starts
still lacking paired adaptive decisions. Keep the 1..32 grammar and variable
multiplier. Allow a **fresh set of 36 letter values after every pair of
words**, independently of earlier pairs. A completed word's numerical sum
still determines the next correction across a chart change. This preserves
the first two words' capacity test while dropping long-range alphabet ties.
A failure implies failure with a global chart. Refine any survivor or cap with
the global chart separately. Use the paired digit methods of 3, check
against direct endpoint recursion on ordinary clocks and fresh two-chart
bilingual practice cases, including a forced chart change. Keep two million
branches per setting and test, at most 245 CPU seconds per route on Eyes.
A prior cap remains uncredited. The new claim, if verified, is the wider
common implication of the three different filters. It applies only under
the restrictions they share. No credit for unfinished or disputed cases.

### Follow-up 10a — Independent decision for the capped simultaneous update

Fixed after 10. Only the second DS search on s82/F3U1/W at a=7 hit the
branch cap. Leave its status unchanged. For DS, the observed preceding
marker itself is the current effective shift. At the initial word try all
common starting shifts. Later, keep every reachable word start **per panel**
for each common-digit prefix. Stop a candidate word at or before the first
zero letter. Subtract a times the current sum from each possible marker
to index its outgoing edge by the next common digit. Permit retirement on
a legal suffix. Intersect the panels' sets of possible next digits. This
is a necessary condition even with all 81 nonzero values allowed. If the
condition passes, keep possible cumulative supports per panel through each
digit prefix, checking by explicit support unions when needed. Test direct
tiny cases and positive prose. Use a separate two-million-branch proof
with at most 25 CPU seconds, no increase to the capped traversal. Only a
confirmed failure together with 10's completed first route resolves the cell.

### Follow-up 12 — How many nonzero values would let a private tail start?

Fixed after the universal empty-word rejections. On all 36 original packets
find the **smallest common capacity at which any packet can pass** the
released-history test with arbitrary shifts, empty words and no length limit.
This asks whether punctuation or extra character slots even have a chance.
Use the paired whole-history routines in increasing capacity from 37, stopping
at the first paired pass or disputed boundary. Stop on branch caps without
claiming a higher lower bound. Independently recheck the rejecting side at the
last fully closed capacity using only the CSV, testing legal prefix words
directly, dropping singleton tails and deduplicating only identical successors
with identical used values. Check refusals and a positive side on tiny
controls. Keep the two-million branch ceiling per cell per traversal and
at most 65 additional Eye CPU seconds per route. Use of a larger alphabet
does not assert that a real solution actually exists at that capacity.

### Follow-up 12a — Remove agreement before the first difference

Fixed after 12 stopped at 38 with one unknown (s82/c3/W). The earlier cap
retains no credit. Try an analytic reduction of the entire arbitrary-history,
empty-word, unlimited-length law. Here every private suffix can be emitted
using only empty words, giving its next z to the space at each new history.
Likewise before a shared group first differs, replacing each common event
by a space costs no letters. A word crossing the first difference can lose
its identical initial segment, the rest keeping the original effective
shift. Its mandatory set can only shrink. Any complete word wholly replaced
by these spaces has no effect on future options because the shift is a
free function of the full history. Earlier distinct histories cannot merge
since the emitted prefixes would then coincide. If shorter panels finish
within this common portion they can simply retire. The converse inserts
the skipped spaces. Thus for this relaxation only, trim every new group's
maximal common prefix and decide only at actual differences.

At each difference every child is strictly smaller. Independently of 12's
state enumeration, compute the minimum feasible capacity, bounded initially
by 81. Use a cost-ordered search or combine exact sets of required values
bottom up with supersets discarded. Verify by a second formulation. Require
agreement on small forward examples, including solvable borderline examples,
and check the earlier exclusions. Two million choices per packet per proof,
60 CPU seconds per Eye route. Give no higher lower bound unless both new
proofs complete. A positive in this law may rely on arbitrary numbers of
empty words and arbitrary history-specific shifts. It is not a W828 key,
a fitted word sequence or evidence for the rule.

### Follow-up 13 — Could different preceding words prime the panels?

Fixed after the 48-value minimum. All the previous-history proofs rely on a
common reset. Model an unseen preceding word by admitting up to two, then
three different **initial effective shifts**, with each panel free to take
any of them. There is no prescribed assignment to panels, so two covers,
for example, east versus west or one exceptional panel. At the second word
all panels continue with their own actual preceding sum and a common
arbitrary digit plus an arbitrary new multiplier each ordinal. This is a
relaxation for any fixed multiplier with that many different incoming
sums, even nonunits. Test 1..32 letters, both endings and the shared
36-value limit on all 36 original packets. No inference of actual initial
shifts, external words or text. If any two-shift cell is compatible,
skip three there. An unreached test is unknown.

Enumerate partitions by restricted growth or disjoint subset splits. Filter
possible initial codes by endpoint and alphabet, then check every surviving
continuation. Independently group by the chosen initial digits or order
panels differently, and recheck all subsequent transitions. Test small
comparisons against direct enumeration, positive packets with incompatible
initial groups and full bilingual practice cases. Limit two million
branches per packet and initial-count bound per route, at most 85 further
Eye CPU seconds per route and 65 comparison seconds. No claim beyond
the number of starting values actually ruled out.

### Follow-up 13a — Project the second word onto the four capped starts

Fixed after 13. Two distinct incoming shifts failed everywhere. At three,
s9/c1/W, s9/F3U0/W, s9/F3U1/I and s82/F3U1/W hit the branch cap on both
routes. Keep those cap outcomes. On just these four, eliminate candidate
first words if a panel cannot afford any legal second word even before
checking its common digit. In addition, at a completed first assignment
intersect the possible common digits after correcting each second-word
marker by a times the preceding sum, for all a. A legal continuation must
fit every affected row plus the already required values. Carry the exact
union when continuing. Check by independent generation of possible second
words and either row-first or subset-first traversal. Count at most two
million first-choice and subsequent feasible splits per packet and route,
75 additional CPU seconds per Eye route. Test the projection against the
earlier practice comparisons and new scattered-code controls. No raising
the cap on 13 and no extrapolation if the new proof also stops.

### Follow-up 14 — How many exceptional characters are unavoidable?

Fixed after the width bound and priming tests. Applying 48−36 forces at
least twelve distinct extra nonzero values on every matched packet even
under arbitrary history. This does not count how many times such values
are needed. Let the full nonzero alphabet be available under the 12a
assumptions, with a fixed set of K ordinary letter values and the rest
available for exceptional symbols (punctuation, digits or other additional
characters). All values stay unambiguous. For K=26,29,36 independently,
minimize the number of events charged to the extra symbols. This tests
whether rare extras can explain the alphabet gap. It does not model an
incorrect delimiter, a changed glyph perturbing later ranks or alternate
spellings sharing a value.

Use the same empty-word reduction. Removing common letters cannot increase
the number outside any ordinary set. At a chosen shift count **occurrences**
of each mandatory nonzero difference, counting each panel separately. Add
counts at descendants. For a fixed count vector subtract its K largest
counts from its total. This is the exact minimum over ordinary sets and
cannot decrease on adding events, so it bounds a partial traversal. Compute
by two independent enumerations of shifts and groups, checking small cases
against ordinary sets and all untrimmed words. Return only objective values
and search sizes. Keep two million branches per packet and K, 55 Eye CPU
seconds per route, or give only checked bounds. Even an exact minimum under
this relaxation cannot supply a key or readable passage.

### Follow-up 15 — Did feedback actually matter to the named reads?

Fixed after the primary failures. Reconstruct the recorded literal prefixes
only. Pair trials differing just in sign. Before the first nonzero previous
sum the signs give the same prediction. The predictions can first differ
only after a completed word whose doubled sum is nonzero mod 82, at an
event both trials actually attempted, including first failure. Count these
pairs and how many accepted lengths or accepted characters differ. Check
predictions against independent forward columns and recorded failure
positions. No new keys, selection or statistical claim. At most five
additional CPU seconds per route.

</details>

## What was run

Commands from the repository root, with assertions enabled. The shell's
system python3 lacks NumPy. I used the existing eyeloop Python 3.12.15
and NumPy 2.5.4. No installs, downloads, game, private inputs or answer files.
Only the [W828 scripts](../../scripts/work/W828/), this note,
[W828 receipts](../../results/work/W828/) and generated/work_W828/ are
work paths. No staging, commit or push.
For a quick check, `python3 -B scripts/work/W828/difference.py` reproduces the
48-value bound without NumPy, a compiler or generated files. For the full
run, execute the commands below sequentially. Native drivers start at most
two heavy processes. Timed scans can place their cutoff at different draws.
The recorded intervals and the final coverage audit specify what completed
here.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
s=scripts/work/W828
g=generated/work_W828
mkdir -p "$g" results/work/W828
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/modules"
python -B "$s/practice.py"
python -B "$s/run.py"
python -B "$s/relax.py"
python -B "$s/span.py"
for tool in wide poly cuts history prefix shared timing initial look extras
do
  clang++ -O3 -std=c++17 -Wall -Wextra "$s/$tool.cpp" -o "$g/$tool"
done
clang++ -DPAIRED -O3 -std=c++17 -Wall -Wextra "$s/shared.cpp" -o "$g/paired"
python -B "$s/wide.py"
python -B "$s/fixed.py"
python -B "$s/poly.py"
python -B "$s/cuts.py"
python3 -B "$s/proof.py" --save
python -B "$s/history.py"
python -B "$s/prefix.py"
python -B "$s/release.py"
python -B "$s/shared.py"
python -B "$s/timing.py"
python -B "$s/paired.py"
python -B "$s/simultaneous.py"
python -B "$s/margin.py"
python3 -B "$s/boundary.py" --save
python3 -B "$s/difference.py" --save
python -B "$s/initial.py"
python -B "$s/look.py"
python -B "$s/extras.py"
python -B "$s/signs.py"
python -B "$s/audit.py" --save
```

[model.py](../../scripts/work/W828/model.py) imports the W753 trial and
certificate helpers. One route uses W721 traces, W735 masks and a ring for
the moving deck's tail. The other computes individual draws by modular powers,
scans physical slots and decodes base-five triples from CSV. The two routes
rebuild all z rows identically. For literals one decoder subtracts the current
shift, the other tests every letter as an encoder would, calculating keyed
positions by first occurrences. Entire valid prefixes go back through word
encoding, masks, decks and retained fields.

The main decision uses the first match in a byte string and prefix sums. The
second builds a table for each row by taking every permissible delimiter end,
dropping repeats, and adding all absent residues if the suffix is short.
It indexes these options by the common digit after correcting for panel history.
[decision.json](../../results/work/W828/decision.json) lists cases in a=1..81
order. Each proof digest covers the depth-first tree in digit order, two bytes per
attempt. A terminal pair is zero-based panel index and reason 1 for length or 2
for letter capacity. The pair (255,0) enters a child. These are replay checksums.
Full verification comes from rebuilding the tree. The 82 outgoing digits at
each failed node cover the entire common shift range, even for a nonunit.

The quick read-only audit is `python3 -B scripts/work/W828/audit.py`.
It checks all compact result files and the script
inventory, plus generated inputs if present. The full command with
`--save` records a new inventory after regeneration.

## Results

[Original rule](#original-rule) · [Alphabet and length](#follow-up-1-results) · [Older words](#follow-up-2-results) · [Mask grid](#follow-up-3-and-3a-results) · [Nonlinear feedback](#follow-up-4-results) · [Five-panel proof](#follow-up-5-results) · [History](#follow-up-6-through-8-results) · [Extended coverage](#follow-up-9-and-11-results) · [Space timing](#follow-up-10-and-10a-results) · [Exact width](#follow-up-12-and-12a-results) · [Different starts](#follow-up-13-and-13a-results) · [Extra characters](#follow-up-14-results)

### Original rule

There are 1,036 glyphs and 1,027 or 1,009 body events after retaining one or
three initial glyphs respectively. All 36 unmasked packets differ.
[Literal first failures](../../results/work/W828/literal.json) are zero-based
event indices in natural panel order, grouped by mask and literal menu row.

| Characters accepted before failure | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Complete |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reads | 13,632 | 4,662 | 1,269 | 700 | 219 | 134 | 84 | 32 | 0 | 4 | 0 |

All 11,610 accepted events re-encrypted. I read the four longest outputs.
E3, E4, W4 and E5 each give `GJE BATHW` on s9/F3U0/W, FI30, TAIVAANNUPPI,
index, a=−1. They all fail on the tenth event. No complete panels and no
sustained reading. The EN maxima for +1 and −1 were seven and six, the FI
maxima seven and nine. Input checks plus literal trial took 0.370 CPU seconds.

| Nonzero values allowed | Multipliers | Checked impossible | Compatible | Unknown |
|---|---:|---:|---:|---:|
| 36 | 1..81 | 2,916 | 0 | 0 |
| 29 | 1..81 | 2,916 by inclusion | 0 | 0 |
| 26 | 1..81 | 2,916 by inclusion | 0 | 0 |

Each route visited 6,705 nodes and tested 549,810 digits. Length ruled out
523,296 branches, capacity 22,725 and the other 3,789 went to children.
All 2,916 proof digests agreed. The maximum was 492 branches in one cell.
No subset or equal-state shortcut was needed on these data. The deepest
word tried was the first for 648 cases, second for 1,820 and third for 448.
CPU times were 1.468 and 1.020 seconds. With literal testing and the a=0
control the whole primary script used 3.016 seconds. Zero feedback matched
W753 on all 108 decisions and branch counts (6,396 at each of 26 and 29,
6,806 at 36). Translation of the space into the free digit leaves this
control unchanged. It would change a fixed literal keyword.

[Practice](../../results/work/W828/practice.json) took 12.966 CPU seconds.
All 52 tiny menus of moduli 2, 3 and 4 agreed with forward enumeration on
26,872 compatible and 175,296 impossible packets. Constant runs straddling
the length boundary, joint capacity conflicts and forced budget stops passed.
All 48 practice packets (24 per language, 50,959 events) were accepted at
their actual 19..26 used nonzero values. Each of 1, 81, 2, 41, 40, 37, 80
and 57 was used six times. Half are nonunits. The forced openings FIRE/WIND
or TULI/VESI have equal lengths but different effective next shifts. A first
digit 81 forces wraparound. Q is unused. All 36 frames occur. Both literal
readers recovered all 13,824 planted panels, 1,630,688 events, and handled
64 deliberate long-word and repeated-space cases. These are implementation
controls with supplied rules, with no recovery-gate credit.

### Follow-up 1 results

All counts below include zero. [relax.py](../../scripts/work/W828/relax.py)
checks scalar first-hit recursion against a stack of row endpoint intersections.
Both methods agreed on all counts and on every negative's depth and branch
total. There were 5,835 compatible and 726 impossible exhaustive tiny cases,
plus 48 positive packets per law. G and F plants include consecutive spaces
and a 34-letter word. Controls used 11.204 CPU seconds.

| Law | Impossible | Digit attempts per route | Largest cell | Deepest word (one-based) | CPU seconds A / B |
|---|---:|---:|---:|---:|---:|
| [L](../../results/work/W828/L.json) | 2,952 | 595,566 | 820 | 4 | 0.23 / 0.65 |
| [G](../../results/work/W828/G.json) | 2,952 | 1,035,414 | 1,968 | 6 | 0.60 / 4.58 |
| [F](../../results/work/W828/F.json) | 2,952 | 1,052,224 | 1,968 | 6 | 0.70 / 4.07 |

Thus neither an unusual distribution of word lengths nor a new 36-value
alphabet at each word rescues fixed feedback. In F only s9/F3U0/W at
54 and 71 and single/c1/W at 57 need the sixth word.

### Follow-up 2 results

[span.py](../../scripts/work/W828/span.py) groups equal history rows and
intersects their possible space values. For different rows, consider the
set of attainable space vectors. It is generated by the common column of
ones and the chosen history columns. After fixing earlier coordinates,
the next coordinate varies over a residue class with stride 1, 2, 41 or
82. The search tries only allowed endpoints in that class. A direction with
that stride in this coordinate and zeros above it lets the traversal move
to the chosen value without changing any prior commitment.

A finds these directions by elimination over the two prime fields and lifts
using 41 and 42, which select one field each. B takes gcds directly modulo
82 and subtracts multiples of the direction to clear the coordinate. If
the stride is g, it retains (82/g) times the direction in the remaining
generators. This covers the full set of ways to leave that coordinate
unchanged, including the nonunit cases. The two routes use distinct endpoint
tables. They agree on all visited decisions and counts. The two routes used 18.329 and 20.869 CPU seconds
on the Eyes. The final controls took 8.233 seconds. Forward enumeration
checks all 111,666 image elements of 725 small matrices including dependent
columns. Both routes accepted 20 positive packets with varying coefficients.

| Features available with a new common digit at each ordinal | F compatible / 36 | L compatible / 36 | Original grammar and global 36 compatible / 36 |
|---|---:|---:|---:|
| Last sum | 0 | 8 | 0 |
| Last sum and last length | 9 | 10 | 0 |
| Last two sums | 7 | 9 | 0 |
| All past sums | 9 | 9 | 0 |

[span.json](../../results/work/W828/span.json) omits cases directly implied
by a stronger rejection. In particular only five all-sum and six sum-plus-length
cases needed the original grammar and capacity together. None passed. Even
with variable slopes, the last sum alone still fails F everywhere. The
positive relaxations describe algebraic compatibility only. They neither
supply text nor count as evidence for one of these masks.

### Follow-up 3 and 3a results

[wide.py](../../scripts/work/W828/wide.py) uses W753 gaps.py for its
independent rank replay. In [wide.cpp](../../scripts/work/W828/wide.cpp),
A generates forward shuffles and rotates bit sets of possible space values
to get candidate common digits. B uses inverse positions from absolute draws,
scans backward for first occurrences and expresses candidates relative to the
first active panel's shift. These reports index the 24 arms by
12 × (stride − 81) + 3 × orientation + clock, with the orientations fresh,
inverse fresh, cumulative and inverse cumulative. The clocks in order are t,
t−w and index within the word. Arm 24 is identity.

There were no top faults. The 450 raw rank settings yield 438 distinct traces
from 73 decks. The raw grid has 450 × (6,807 × 2 × 4 × 3 + 1) = 73,516,050
settings. For equal traces the allowed absolute continuations overlap.
Testing their union leaves **71,555,910** settings including identity once
per trace. These counts do not assume there are no other aliases.

[The first scan](../../results/work/W828/wide.json) let the multiplier change
after every space. A reached 56,207,526 settings in 648.009 CPU seconds,
B reached 59,529,318 in 648.089. The two seconds of headroom stopped them
at absolute draws 5,392 and 5,708 respectively, both exclusive. All finished
settings failed. Only the common range, identity and draws through 5,391,
counts here. A tried 1,494,650,650 branches, at most 18,535 per setting.
Both routes passed 288 checks (108 positive, 180 negative) and the original
36 no-gap checks. The controls include both languages, full mask comparisons
with independent Python shuffles, both gap ends and all clock conventions.

[The constant-slope check](../../results/work/W828/fixed.json) took draws
5,392 through 6,889 inclusive. A multiplier is immaterial as long as all
active sums are equal, since the free common digit can absorb it. At the
first unequal sums [fixed.py](../../scripts/work/W828/fixed.py) uses the
native traversal that commits each candidate multiplier for all subsequent
words. Twelve planted constant cases passed. Twelve changing cases passed
with a variable multiplier and failed with every fixed multiplier, as confirmed
individually by the Python endpoint procedure. The 36 no-gap cases failed.
Both routes rejected all 15,348,384 remaining settings in 74,972,296 nodes,
161,789,910 branches, at most 474 in one setting. CPU times 46.567 and
44.960 seconds. This covers the **fixed** rule with arbitrary digits and
all 82 multipliers throughout the wider grid, including 5,796,028,710
setting and nonzero-multiplier pairs by implication. These overlapping
settings supply no independent statistical sample. A repeat on a different machine can
split the intervals elsewhere. The second program reads that run's cutoff.

### Follow-up 4 results

[poly.py](../../scripts/work/W828/poly.py) uses projected directions as
in Follow-up 2. [poly.cpp](../../scripts/work/W828/poly.cpp) instead adds
equations for proposed marker positions in whichever panel has the fewest
remaining options, checking coefficient consistency separately mod 2 and
41. A polynomial must have the same output mod p on equal inputs mod p.
Conversely any compatible table on each field can be interpolated and the
two coefficient lists combined mod 82. Nine active panels need degree at
most eight per field. One method uses powers through degree eight, the other
uses field tables. An unrestricted table on H mod 82 is still more general.

| Free coefficients or table, changed every word | Checked impossible / 36 | A / B branches |
|---|---:|---:|
| All previous sums | 36 | 702 / 5,640 |
| Last sum and length | 36 | 905 / 8,022 |
| All previous sums and lengths | 36 | 7,762 / 20,156 |
| Quadratic in last sum | 36 | 618 / 5,680 |
| Cubic | 36 | 3,126 / 9,801 |
| Any degree | 36 | 3,274 / 10,045 |
| Any function of the last sum | 36 | 114,050 / 163,931 |

[Results](../../results/work/W828/poly.json). CPU 3.469 / 0.846 seconds.
No Eye cap. The mod-6 control gives the same 108 functions by field tables
and by polynomial enumeration. All 49 positive controls passed, including
forced 32-letter words. In the added supplied-equation check I initially
passed unreduced sums to the unrestricted table, caught an assertion and
reduced them mod 82 as in the actual traversal. The extra examples preserve
the earlier random stream. The other 70 comparisons gave 67 paired negatives,
one paired positive and **two UNKNOWN** at the native branch cap (table
examples 7 and 13). Final controls took 48.045 / 7.752 CPU seconds.

### Follow-up 5 results

[cuts.cpp](../../scripts/work/W828/cuts.cpp) compares interval bit sets and
cumulative sums with a direct scan in reverse panel order. No recurrence
state crosses a truncation. [cuts.py](../../scripts/work/W828/cuts.py) stops
a subset at its first compatible cell. Negative subsets require all 2,952
checks. There were 787 subset and horizon queries, 881,851 actual cell tests
and 459,108,245 attempted digits per route. Runtime 6.679 / 40.775 CPU seconds,
0.153 in Python. All 192 controls agreed (149 positive, 43 negative).

| Panels kept | Full subsets impossible / tested | Shortest rejecting horizon for some subset | Horizon rejecting every subset |
|---|---:|---:|---:|
| 1 through 4 | 0 / 255 | None | None |
| 5 | 32 / 126 | 83 | None |
| 6 | 63 / 84 | 75 | None |
| 7 | 36 / 36 | 64 | 100 |
| 8 | 9 / 9 | 64 | 77 |
| 9 | 1 / 1 | 64 | 64 |

[Subset decisions](../../results/work/W828/cuts.json). Any two panels can
be dropped. Three cannot be dropped arbitrarily under this relaxation.
For each size the search reduces the best horizon whenever a later subset
rejects at one event less. Monotonicity then supplies the lower bounds for
the other masks. The audit initially included full-length compatible subsets
as if one more event were available. That event does not exist. The minimum
is over subsets that can reject within the input.

The smallest uniform rectangle covers **415 events**. Keep the first 83 body
events in E1, E2, W2, W3 and W4. This uses the 36 matched masks separately,
always starting their body clocks at zero. The [standard-library replay](../../scripts/work/W828/proof.py)
uses only the receipt to select the rectangle and the shorter positive check.
It reconstructs the inputs from the CSV with W753 certificate.py, partitions
each remaining string at the proposed space, and sums the numerical differences
from scratch. All 1,162,760 branches fail to reach the end in 7.866 CPU seconds.
At 82 events s82/c3/W with a=35 remains compatible under F.
[Proof counts](../../results/work/W828/proof.json). The number 83 here
is an optimized horizon, with no significance claim.

### Follow-up 6 through 8 results

[history.cpp](../../scripts/work/W828/history.cpp) makes a decision tree
over groups of panels with identical complete earlier words. A groups newly
consumed words directly. B compares full prefixes and generates the possible
markers from first occurrences in one group member. Each search carries the
global set of mandatory differences and selects a live group with few legal
next options. If two choices have identical child groups, an existing subset
of the required values suffices. Every step consumes at least a delimiter,
even if the word is empty.

[The whole-history test](../../results/work/W828/history.json) rejected
all 36 at 36 nonzero values (hence 29 and 26 too) in just 156 / 159 branches,
0.089 / 0.073 CPU seconds. [history.py](../../scripts/work/W828/history.py)
checked 6,194 compatible and 21,264 impossible tiny packets against direct
enumeration of letters, words and history functions. All 48 forced-boundary
controls passed. Only two of 48 unconstrained prose searches passed both
routes within budget. **46 remain UNKNOWN** at the branch ceiling as searches
for a whole-history solution. Their planted paths are known by construction.
These runs illustrate why a quick rejection does not supply a practical
method to find text. Total control times were 22.22 / 10.89 CPU seconds
plus 0.50 in Python.

[The new-chart check](../../results/work/W828/prefix.json) separates two
sources of failure. [prefix.py](../../scripts/work/W828/prefix.py) evaluates
the best maximum cost over child groups. For the earliest impossible horizon,
each shift dies at its earliest local length or capacity violation or failed
child. The group fails when its last shift dies. [prefix.cpp](../../scripts/work/W828/prefix.cpp)
checks the boundary by bisection and bottom-up Boolean decisions. The two
agree on 1,522 tiny cases and 48 positive prose packets (18.282 / 0.707
CPU seconds), and on all 36 Eye packets (10.620 / 0.340).

* At 1..32 letters, 26 packets fail even with 81 nonzero values. Three others
  need 39, 44 and 49 in the most demanding history. These 29 fail within
  26..38 body events at 36, and none becomes possible by lifting the upper
  length bound alone.
* Seven can use fresh charts. Their minimum nonzero capacities are 23, 27,
  29, 30, 31, 31 and 33. At capacity 36 the minimum length ceilings for those
  seven are 15, 18, 19, 23, 23, 28 and 32. The independent Python check with
  one global chart rejects all seven in 516 total branches.

[Releasing private tails](../../results/work/W828/release.json) still rejects
all 36 with the original grammar, unlimited positive lengths, or **no length
rules at all**. With the last convention the two searches need 19,151 / 18,789
branches, maximum 10,615 / 8,673 per packet. The release includes the full
cost of the word where the histories separate. This proves a necessary
condition fails even if the remaining private tails cost nothing. The direct
no-grammar searches without release gave 32 paired rejections and four
unresolved searches (s82/c3/W, s82/F3U1/W, single/c3/I and single/F2U1/I).
The separate superset proof covers all four. Direct and release runs together
took 1.036 / 0.907 CPU seconds. [release.py](../../scripts/work/W828/release.py)
checked 4,374 small examples and nine positive long or empty-word cases per
convention (with and without release).

### Follow-up 9 and 11 results

There is complete paired coverage for a **new shared multiplier and digit
after every space** on the wider grid, with 1..32 letters and a single
36-value alphabet. The following intervals are disjoint. The table takes
the shorter verified extent of the two routes at each cutoff.

| Absolute continuation | Settings | Independently checked reason for rejection |
|---|---:|---|
| Identity and 9..5,391 | 56,207,526 | Follow-up 3 tested the changing multiplier directly |
| 5,392..6,010 | 6,506,928 | Follow-up 9 released private tails first and checked every survivor or cutoff by the changing-multiplier rule |
| 6,011..6,889 | 8,841,456 | Follow-up 11 even allowed replacement of the alphabet every two words |
| Total | **71,555,910** | Zero compatible under the common assumptions |

[shared.cpp](../../scripts/work/W828/shared.cpp) compares equal rank
prefix lengths on A with explicit comparisons of consumed words on B.
Within an identical history the mask indices are identical, including after
a restart. Distinct rank values at the first difference cannot be masked
to the same value. Once a group separates, only subgroups of at least two
matter to this preliminary check.

[Shared-history receipts](../../results/work/W828/shared.json). On A the
time stop was 6,117 exclusive, with 7,621,200 cases, 20,424 passes and 433
branch caps for this preliminary check. On B it was 6,011 exclusive, with
6,506,928 cases, 17,607 passes and 388 branch caps. The preliminary caps
remain UNKNOWN for the release law. All passes and caps on each route
independently failed the actual changing-multiplier test, using at most
3,762 further choices in a case. CPU 323.278 / 323.258 seconds. Of 300
controls, 114 passed both checks, 174 failed the first, and 12 with
impossible private constant runs passed only the first. The 36 matched
settings reproduced the earlier release decisions.

[Pairwise reset receipts](../../results/work/W828/paired.json). The last
interval needed 284,550,810 choices on each route, maximum 9,910 in one case.
No chart-reset case survived and no fallback was needed. CPU 134.003 /
148.221 seconds. The 48 bilingual controls with changing charts and 48
forced chart replacements passed the relaxed check and failed the shared
chart version. In the forced examples the first two words use 36 values in
opposite pairs and each sums to zero. The third uses 36 disjoint values.
All 48 small direct comparisons were negative. Both methods agree.
The three interval checks imply a single common exclusion. The stronger
allowances differ by interval and cannot be combined.

### Follow-up 10 and 10a results

[timing.cpp](../../scripts/work/W828/timing.cpp) compares forward letter
accumulation and early intersection of adjusted marker digits on A with
endpoint scanning, unshifted interval sums and sequential equality checks
on B. The marker may coincide with an earlier ordinary value. Only a
mandatory *letter* with zero difference blocks further progress. Each
line below covers 36 × 82 decisions, including the zero-sum control.

| Components updated before space | Paired failures in first pass | Branches A / B | CPU seconds A / B |
|---|---:|---:|---:|
| Neither | 2,952 | 592,734 / 593,393 | 1.61 / 1.58 |
| Digit | 2,952 | 35,144,689 / 420,556,072 | 9.21 / 22.20 |
| Sum | 2,952 | 8,512,798 / 8,573,486 | 2.39 / 2.58 |
| Both | 2,951 | 30,179,292 / 351,830,836 | 9.17 / 20.45 |

[Timing decisions](../../results/work/W828/timing.json). All 249,096
small comparisons (66,628 possible) matched direct encoding. Both routes
accepted 192 prose packets and the three explicit early-coincidence examples.
On s82/F3U1/W at a=7, A failed after 519,999 branches. B hit two million.
[The separate projection](../../scripts/work/W828/simultaneous.py)
uses the marker itself as the shift for the next word. For a common-digit
prefix, each panel independently retains all its possible starts and may
retire on an admissible final word. With no capacity coupling the product
of those sets covers all continuations. Even with all 81 nonzero values,
394 branches suffice for a contradiction in 0.172 CPU seconds.
[Receipt](../../results/work/W828/simultaneous.json) includes 13,122
tiny decisions and 48 positive packets. This resolves the last timing
cell independently. The initial capped run remains UNKNOWN.

### Follow-up 12 and 12a results

**The smallest possible alphabet in the arbitrary-history relaxation needs
48 nonzero letter values, plus space.** This result has a short independent
reproduction requiring only Python's standard library and the base-five CSV.

```sh
python3 -B scripts/work/W828/difference.py
```

[The untrimmed search](../../results/work/W828/margin.json) stopped at
38. All 36 failed at 37. At 38, 35 failed and s82/c3/W hit two million
choices both times. [boundary.py](../../scripts/work/W828/boundary.py)
rechecked 37 directly from the CSV with 193,519 branches in 0.478 CPU
seconds. That is a lower bound only.

The sharper argument uses a property of the **relaxation**, where empty
words are legal and every completed history can choose a fresh shift.
Until two active rows differ, each common event can be a space. This
replacement removes letters at no cost. Even a partially consumed word
can start at the first difference with the original shift. All choices of
future shifts remain available. Once two earlier words differ, later words
cannot make the complete histories identical again. Each private suffix
can therefore consist entirely of spaces as well. This argument would not
work if a shift were constrained to equal the preceding sum times a fixed
coefficient plus the common digit. It gives a lower bound for that narrower
rule because every solution of it must also pass the relaxation.

At an actual split, try every space value. Each group continuing after a
shared marker is strictly smaller than its parent. The direct computation
keeps the union of mandatory differences and stops extending a partial
choice when it cannot improve a known feasible cost. A separate computation
walks the tree of observed prefixes. For a proposed space it takes the union
of the differences on edges before that space, then combines every possible
support from the branches below the marker. It retains only inclusion-minimal
sets because union with further sets preserves inclusion. This gives
both the feasible and impossible sides of each minimum, with no text
or chosen shifts retained.

[difference.py](../../scripts/work/W828/difference.py) agreed on 23,674
tiny packets with untrimmed enumeration of all allowed sets. The two
[full computations](../../results/work/W828/difference.json) used 603
improving branches and 858,839 marker or support combinations respectively,
5.701 CPU seconds together. All 36 minima agree, range 48..75. The smallest
is single/c3/I. The two next smallest are 50 at s82/c3/W and 51 at s82/c1/I.
This also explains the earlier timeout at 38. The untrimmed method repeatedly
explored different ways to represent the same shared opening.

### Follow-up 13 and 13a results

[initial.cpp](../../scripts/work/W828/initial.cpp) partitions panels
into first-shift groups by subset splits on A and assigns possible digits
panel by panel on B. Only the first word has this freedom. Beginning at
word two, the multiplier and common digit can change each word.

| Initial shifts allowed | Direct paired rejections | Complete first assignments in those rejections | CPU seconds A / B including caps |
|---|---:|---:|---:|
| At most two | 36 / 36 | 57,067 | 0.26 / 0.41 |
| At most three | 32 / 36 | 6,375,921 | 17.14 / 32.17 |

[First decisions](../../results/work/W828/initial.json). Both searches
matched 90 reduced comparisons (30 compatible) and passed 48 bilingual
packets. Four three-shift cases needed another proof. In
[look.cpp](../../scripts/work/W828/look.cpp), A enumerates canonical
partitions in panel order, B successively takes subsets containing the
highest remaining panel. Both cover 1 + 255 + 3,025 partitions. For
each admissible first choice they discard second words that already
require too many values. A intersects rotated sets of surviving markers.
B tries a marker on one reference panel and checks the corresponding
relative shifts on all others. This is only a filter. The remaining
possibilities still have to meet the full joint test.

[Recheck](../../results/work/W828/look.json). Of 2,471,292 first assignments
checked by that projection, 580,591 entered the continuation test. All
failed. The largest completed proof used 1,596,830 branches. The four
cases took 7.104 / 14.675 CPU seconds. Both methods matched 15 negative
and 27 positive controls. Thus even three different initial shifts cannot
explain the original packets under the stated subsequent rule. This does
not assume any specific assignment of panels to the three starts.

### Follow-up 14 results

[Exceptional character counts](../../results/work/W828/extras.json).
The minimum over arbitrary complete histories can be computed without
specifying a letter name. Count each forced nonzero value once per occurrence,
including each copy shared by different panels. For a given vector of counts,
the cheapest ordinary alphabet uses the K most frequent values. The rest
are the positions charged to extra symbols.

| Ordinary values | Fewest extra positions across all masks | Largest per-mask minimum | Mask attaining the smallest minimum |
|---|---:|---:|---|
| 26 | 24 | 131 | s82/c3/W and single/c3/I |
| 29 | 20 | 118 | single/c3/I |
| 36 | 12 | 90 | single/c3/I |

[Row counts](../../scripts/work/W828/extras.py) and
[prefix-tree counts](../../scripts/work/W828/extras.cpp) give the same
108 minima in 4.056 / 0.517 CPU seconds. The latter weights each traversed
edge by the number of panels using it. Both matched untrimmed direct
enumeration in 13,746 tiny cases. A small number of extra characters
cannot absorb the mismatch. The bounds concern extra unambiguous rank
values only. They are not estimates of transcription errors.

### Follow-up 15 results

[Literal sign comparison](../../results/work/W828/signs.json). Of 10,368
pairs, just 185 reached an event after a space. In 36 of those pairs the
preceding sum was 41, where the signs coincide mod 82. Only 149 could
make different predictions. The accepted prefixes differed in 94 pairs
and their lengths differed in 77. In 33 pairs both signs accepted the first
event with different predictions. This explains why the much broader
decision test matters. The narrow keyword reads usually fail before the
proposal has any effect.

As a second zero-feedback check, [signs.py](../../scripts/work/W828/signs.py)
added the old space value to each keyword digit to compensate for the
translated chart. All 10,368 reads then agreed character for character
with W753's decoder, including its distribution of first failures.
The comparison took 0.300 CPU seconds.

### Verification and costs

[The audit](../../scripts/work/W828/audit.py) checked the literal counts,
tree sizes, all decision statuses, monotone subset bounds, wider interval
coverage and the implications used to close individual cutoffs. The timing
fields in the receipts sum to 1,269.24 / 1,359.51 Eye CPU seconds per route,
charging shared work on both sides. These are sums of the reported runs,
not process accounting for the entire job. The 1,500-second budgets also
had room for the interrupted span comparison, input setup and short replays.
Synthetic comparisons were within 600 CPU seconds per route, including the
interrupted development checks. At most two heavy processes ran together.
All native sources compiled with warnings treated as errors in the final
check. Replaying all seven native grid input checks matched the saved
non-timing lines on both routes. The system Python independently ran
the CSV-only width check in 4.804 CPU seconds plus 0.812 for tiny controls.

[Inventory](../../results/work/W828/inventory.json) records SHA-256 and
byte counts of the scripts, receipts and generated input packets.
The 27 compact results including the inventory total 1,180,136 bytes.
Largest file 433,041 bytes. The staged-only repository budget checker
saw zero staged files. The audit separately enforces both limits on the
W828 outputs. I removed the generated inputs, logs and local executables after verifying
all 72 inventory entries. The read-only audit rechecked the remaining 61
entries. The commands above regenerate the temporary files.

## Limits

The strongest 48-value bound concerns the 36 matched frames, an additive
shift constant through each word and its trailing space, **one common
initial history**, and a fixed unambiguous chart. A history can be described
by the sequence of decoded numerical words. Extending the same argument
to literal word identities requires that those identities be determined by
the numerical values. A larger alphabet passing this permissive calculation
may use whole runs of spaces and arbitrary shifts on private tails. It says
nothing about ordinary prose or a particular multiplier.

The wider mask grid retains the length bound. The alternate timings, extra
initial shifts and other relaxations were tested separately. The results
do not combine their freedoms. The wider release-only and paired-chart
extensions are bounded by their reported intervals. Earlier interrupted
or capped runs earn no exclusion credit. Separate completed decisions
cover every required W828 cell. Two nonlinear practice comparisons and
46 whole-history prose searches remained unresolved as searches. This
was a feasibility screen with named literal checks. No actual-input key
recovery, planted recovery gate or statistical discovery was attempted.

## Next

The previous-sum rule has no remaining cell in the requested menu.
One follow-up would combine W753’s multiple separators with W828’s previous
word sum. Allow two fixed separator values, both advancing the word count
and contributing zero to the next sum. Test the original 36 packets after
checking tiny examples. Estimated cost 60–90 minutes. This needs a new item.

WORK_SUMMARY id=W828 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
