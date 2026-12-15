# W826 — Use the last few letter classes to choose a shuffled row (Codex worker, GPT-6, 2026-12-15 04:41:41–05:40:26 UTC)

## Result

**NOTHING.** None of the 2,304 literal settings completed even one panel. The longest readings stopped after seven letters.
Of the 48 ways of building and using the rows, 36 fail at a shared opening. In the other 12, E1 alone rules out every two-, three- and four-bit rule even if each letter can change its bit on every visit.
Adding a multiple of the remembered number to the supplied digits fails at **every** register length. The short [independent verifier](../../scripts/work/W826/certificate.py) needs only the public trigrams through raw column 25.
With the supplied digits, even an arbitrary table of offsets for the last four bits fails. With the original arithmetic, even an arbitrary shared digit at every clock fails at depths two through five.
These are separate relaxations of the rule. Other row sets and combinations of changes remain open. No text was recovered.

[What was run](#what-was-run) · [Results and proof](#results) · [Limits](#limits)

## Test as fixed before running

Tier 1, W826 and batch 57 with batches 46–47. All nine panels and returns are exposed.
Targeted searches of notes/IDEAS.md and data/research-map.json for the job IDs, class bits, binary history,
row alphabets, shuffled rows and registers found a related three-bit reader swap (IM19-GC4).
[W756](WORK_W756.md) had a second alphabet and [W790](WORK_W790.md) exhausted the supplied-digit
previous-letter rule. [W811](WORK_W811.md) studied class histories with independent tables and edited words.
Here the integer built from those bits selects an actual generator row with a shared digit and affine adjustment.
Only decision counts and contradiction checks for unspecified bits. No fitted Eye text, key selection or recovery gate.

* Use data/derived/messages.json and trigrams.csv, checking every base-five value in E1 W1 E2 W2 E3 W3 E4 W4 E5 order.
  Replay results/work/W671/deck.json from 234899046, multiplying by 16807 mod 2147483647 before each draw R(n)
  rounded to nearest on 0..n−1. Check deck slots 74..82 against c0, then 66,5 and the two 24/20 body openings.
  Use W756's 48 cells in order. D9 after nine descending swaps or D after 82, also D after its singleton call.
  States 1465118639, 278659395 and 1914101305. Reset at raw c1 or c3, keeping earlier fields intact.
  SD is the zero-based index in fresh B with predecessor deleted, initially B[0] or the retained c2 respectively.
  Reject a barred read. For A = 27 or 30 use A–Z, also ÅÄÖ in Finnish, space last.
  Shuffle A+1 fresh lists 0..81 with 81 descending swaps each, all direct or all inverse.
  Use column C(j) = j or floor(82j/A). Draw d[t] = R(A) after all lists, consuming but skipping d[0].
* Start h=0. At t=0 use one common row a, later (d[t]+u h+v) mod A. Emit rank Q[row][C(j)],
  then set h=(2h+b[j]) mod 2^m. Use m=2,3,4. Literal menu has a=A, u=1, v=0, each of eight W709
  distinct-letter keyed orders and b[j] indicating membership of that letter in the keyword or in the language's
  vowels (AEIOU or AEIOUYÅÄÖ). 2,304 settings per packet, all panels. Compare inverse lookup with physical
  forward lists, re-encode every prefix, read every complete panel. Require sustained English or Finnish throughout
  and independent exact regeneration of all nine including frames to claim a solution.
* Decision menu frees all A column bits, a=0..A, u=1..A−1 including nonunits and v=0..A−1. Recompute W756 splits
  for each packet, independently by physical lists. Require exact agreement with results/work/W756/split.json
  including 36 exclusions on the Eyes. Equal rank prefixes force identical decoded columns by induction,
  so one row must support all outgoing observations. Search surviving cells only. First route intersects viable
  history sets backward on the shared prefix tree, allowing unassigned bits either value, then branches only
  on unseen bits and checks all branches with a common assignment. Second route uses forward row lists, advancing
  possible states from reset and independently covering both choices of new bits where needed. A contradiction
  even with bits locally free covers every completion. Verify any anonymous witness physically in memory.
  Cap each route at two million binary splits per mechanical setting, 1,500 CPU seconds total on Eyes and 600
  on comparisons. Log first failures and aliases. NOTHING requires literal misses and checked negatives in
  every cell at all three depths. Compatibility alone is UNCLEAR. Caps, discrepancies and unchecked cases are UNKNOWN.
* Run controls first. Python Random streams labelled from 826. Reuse W756 w756lib.py, eyes.py and plants.py
  via W790 inputs.py, with W720/W721, W709 keywords and W790 controls.py's five-fork practice construction.
  Check exhaustive tiny registers, then 48 full practice packets, one per generating cell, with both languages,
  leading zeros, different histories ending with one letter, shared splits, nonunit u and late bit conflict
  companions. Test the decision with planted arithmetic and free bits as well as independent true-path replay.
  Repeat the literal and full decision menus on eight common uniform relabellings from c1 and eight uniform
  shuffles of slots 0..73 shared by both decks, retaining the tail. Descriptive only, no statistical selection.
* Batch 47 X₄ prediction. On a copied continuation the rank paths agree after m more letters at latest.
  SD can add delay when the preceding glyphs still differ. Expect longer forks for deeper registers and
  for longer edits, with a short component when edits preserve bits. Per language and k=1..4 use 2,000
  paired whole-book Kalevala passages with 20 common letters, k substitutions from a second excerpt (all k
  changed) and common continuation. Cycle cells and depths, fair permanent bits, uniform legal a,u,v.
  Report median and share X₄ ≤ 4 from first difference to last difference before four equal glyphs,
  censored at 40. Use data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt,
  uppercased after NFC normalization, runs outside language letters reduced to a space and edges trimmed.
* Own only notes/work/WORK_W826.md, scripts/work/W826/, results/work/W826/ and generated/work_W826/.
  No other outputs or input data. No independent statistical or gate claim.

Fixed 2026-12-15 04:44:20 UTC before computation.

<details>
<summary>Follow-up rules, timing and correction for a shared starting history</summary>

### Follow-up 1 — Can a longer register help even a single panel?

Fixed before Eye decisions, while comparison packets run. The two-way branching per clock can be tested
without permanent bits. On each surviving cell use **each panel alone**, with any reset row and a new bit
of either value on every visit. Keep d, h initially zero, and permit every u,v including u=0. Check
every positive m and no truncation. For each panel and (u,v) first find the first impossible clock K
with no truncation (length if it never fails). All widths m≥K have exactly the same reads through K since
there are only t prior bits at t. Check 1..K−1 directly. Compare exact first failures from sets of reachable
integers with a second route using forward row lists and binary suffixes. Check tiny words by enumeration
and true paths on the 48 full controls first. Repeat on the same comparison survivors. A failure at every
width and pair for even one panel per cell excludes this relaxation. Report how many panels suffice
individually and the worst failure clocks. If there is a path the relaxed result for it stays inconclusive.
No change to the primary verdict. Count work against the original route budgets.

Fixed 2026-12-15 04:48:19 UTC.

### Follow-up 2 — Is the particular clock tape essential?

For m=2,3,4 keep Q, SD, u=1..A−1 but **free the common digit independently at each clock**.
This absorbs v. First attempt a stronger contradiction on just raw c25 through c98 inclusive
(the last split through the end of the shortest message). Allow arbitrary incoming histories
and either new bit at each read, even across repeated columns. The three panels E1,W1,E2
must have one incoming state at c25 because they have identical prefixes. Intersect their
allowed rows there. Other panels start independently. Search common digit choices forward
with sets of reachable low m−1 bits per panel. Discard empty sets and merge identical
tuples at the same clock. A second implementation using forward row lists must independently
check every negative. Distinct signs u and −u can be paired by complementing all m history
bits and shifting the free digit, since incoming states are arbitrary here. c1 and c3 give
the same window if their traces match. Count aliases explicitly. Require agreement with
exhaustive tiny windows and survival on true paths through all 48 practice packets before
the decision. Repeat on the same comparisons, only after the split filter. A complete
rejection implies the same for any common tape in this cell, whereas a path in the
relaxation or a cap gives no full-packet conclusion. No key or text output. Allow at most
two million branching decisions per mechanical setting and use the balance of the original
CPU allowances. This diagnostic cannot change the primary verdict.

Fixed 2026-12-15 04:49:58 UTC.

### Follow-up 3 — Put the repeated-column constraint back into the clock test

Some comparison windows admit arbitrary fresh bits. Before the free-tape Eye run, fix this
separate test of the actual permanent-bit condition with arbitrary common digits. Keep the
same c25–98 window, common triple start, arbitrary incoming states, sign pairing and frame
aliases. Test all cases not already conclusively rejected by Follow-up 2, including any
unvisited after a cap. No retest of a capped fresh-bit decision. For each partial digit sequence
discard it if a column must append both bits. Route A computes viable histories backward from
current observations, recording forced transitions. Route B propagates intersections of the
required bits of incoming paths forward. Each is a necessary test and may miss conflicts.
Explore all next common digits not excluded this way. Require both routes to reject before
claiming impossibility. A remaining path proves nothing about permanent bits. Check no
false rejection against exhaustive tiny assignments and pinned true paths on the 48 full
packets. Include all comparisons. Separate two-million split limit per cell and route for this
changed decision. Charge CPU to the same total budgets. No fitted Eye key or text.

Fixed 2026-12-15 04:53:30 UTC.

### Follow-up 4 — What if the four bit positions have unrelated weights?

Return to supplied d. Let the row after reset be d[t]+v+Σ wᵢ b[t−1−i] mod A
with i=0..3, including arbitrary zero, repeated or nonunit weights. This includes
reversing the bit order and all shorter linear rules. Free the bit at every read
and even give each panel any incoming four bits at its second clock. Ignore t=0
in this relaxation. Test the panels in natural order, intersecting viable constants
v over panels until none remain. Check all A⁵ tuples per surviving cell.
Pair w with −w by complementing all histories and replacing v by v+Σwᵢ.
Use a vector of possible v at each history, propagated both forward and separately
backward from forward row lists, with exact agreement per tuple. No bit branching.
Before target decisions check exhaustive small alphabets and independent random
weights with arbitrary initial histories on all 48 practice cells. Use both comparison
groups. If no vector survives, these weights cannot repair the rule even with changed
bits and arbitrary initials. A survivor would be inconclusive. Keep the existing CPU
budgets and do not combine this relaxation with the free clock.

Fixed 2026-12-15 04:57:36 UTC.

### Follow-up 5 — Could a nonlinear three-bit lookup rescue the supplied tape?

The supplied-digit linear tests can fail because sums tie the row offsets together.
Use **any** one table F on the eight three-bit histories with entries in 0..A−1,
including repeats. This contains all shorter lookups by ignoring old bits. Use
d[t]+F(h) mod A after the arbitrary common initial row. Start with zero history,
but free the appended bit at every distinct prefix edge. This is a relaxation of
any permanent column assignment. Test existence on the merged opening tree.
An observation node has an allowed set of offsets given by intersecting the
admissible offsets for all of its next glyphs. Adjacent history states must
overlap in two bits. Propagate both restrictions, branch on unresolved states
or offsets, and never require F to be injective. For a second implementation
derive the admissible sets from forward row lists and check the branch cover by
tree reachability or independent enumeration. Recheck positives on actual rows
anonymously. Check tiny trees by complete table enumeration, positive full
practice paths before Eyes, and use the same comparisons. Require two complete
negatives per exclusion. Keep this separate from the free clock and linear tests.
Per route and cell cap at two million splits. Use up to 600 CPU seconds per route
on Eyes and 100 on comparisons within the original cumulative allowances. Any
incomplete comparison is UNKNOWN. A feasible relaxed table is inconclusive.

Fixed 2026-12-15 04:59:36 UTC.

Implementation choice before running Follow-up 5. Try a short necessary prefix
ending at raw c40 inclusive first. A rejection there suffices. If a prefix
admits a table, check the full tree within the same budget. Derive first-clock
children from the two possible appended bits at reset. For comparison coverage
give each remaining cell an equal share of remaining time per route, in packet
order, with no transfer of Eye time to controls. Inspect only feasibility and
counts. Include supplied-path checks on the full tree even if a practice search
would cap.

Fixed 2026-12-15 05:00:17 UTC.

### Follow-up 6 — Can an arbitrary four-bit lookup be decided?

First do synthetic development only. Extend the three-bit projection to all
16 histories with arbitrary F, initially still with unconstrained bits per
distinct edge. At most two million splits per cell. Before any four-bit Eye
decisions, measure cost on the five-fork practice trees with a separately
random legal row per prefix, plus supplied four-bit positive controls. No
negative assumed on random trees. Test a permanent-bit condition instead if
the independent-bit relaxation is too expensive. Fix the final four-bit
menu and budgets before comparisons or Eyes.

Fixed 2026-12-15 05:02:45 UTC.

Follow-up 6 development continuation. The six random cases at four CPU seconds
per route all capped. Keep the same inputs to measure two necessary conditions.
In the first, group observations with a forced history and check whether each
possible lookup entry demands contradictory bits, propagating bits implied by
all remaining entries. In the second, reason directly from possible columns
and child parities, pruning by singleton rows and repeated forced bits. Use
an arbitrary but single reset row. Test both on additional small complete
enumerations and on genuine full practice paths. The cap still means UNKNOWN.

Fixed 2026-12-15 05:04:07 UTC.

Final four-bit decision fixed before comparisons. Some synthetic checks still
cap at ten seconds, so add pairwise support between forced lookup entries.
Two candidate entries cannot coexist if they force opposite bits on the same
column. Iterate that necessary condition with the preceding bit tests.
Keep the depth-four supplied d, unrestricted F and common reset, no arbitrary
tape. Use the same c40 projection then full if necessary. Check both decision
routes against small exhaustive truth and the 48 full supplied paths again.
Run the two routes separately. Share at most 130 CPU seconds per route equally
over remaining comparison cells and 900 over remaining Eye cells, within the
original cumulative budgets. Two million branching nodes per cell per route
across both projections. Only two complete rejections give an exclusion.
Anonymous compatibility, disagreement or a cap stays UNKNOWN for the permanent
four-bit lookup. Do not select or report any candidate bits.

Fixed 2026-12-15 05:06:56 UTC.

### Follow-up 7 — Does freeing the tape also rescue longer histories?

The arbitrary-tape calculation can test the first omitted width m=5 and
one untruncated binary integer. Keep the shared c25 triple and c25..98
projection of Follow-up 3, with necessary permanent-bit conflicts checked
by both routes. Test the untruncated law first. With q=A/gcd(A,u), the
untruncated history need only be known mod q. Subtract the initial triple
residue times 2^l at window offset l from **every** history and absorb it
in the common digit. Thus the initial triple can start at zero without
restricting any panel. Other initial residues are free. The normalized
update is still 2h+b mod q. At m=5 instead allow arbitrary incoming
five-bit histories with the triple equal. Use both u signs via complementation
as before, using 2^l−1−h mod q for the untruncated normalized case.
A checked contradiction by raw column c in the untruncated test also covers
all widths m≥c−frame because no truncation has happened through that read
from the actual zero start. Report the coverage gap explicitly. Validate
against exhaustive small windows and 48 positive practice packets per law.
Repeat on the same comparison survivors, with shared c1/c3 window aliases.
Allow 2 million branches per cell and route over the two laws, 300 CPU
seconds per route on Eyes and 40 per route for comparisons, within the
original cumulative budgets. Divide remaining CPU and split allowances
equally over remaining decisions. A cap, a relaxed path or incomplete
verification gives no additional exclusion. Do not change the main verdict.

Fixed 2026-12-15 05:09:28 UTC.

### Follow-up 8 — How much of the packet does the all-width proof need?

Compress Follow-up 1's supplied-tape proof. Score all 511 nonempty subsets of
panels. For cells rejected at a split use just the **first** recorded failed
event, and check if the subset retains a contradiction there. For each of
the original survivors and each (u,v,m), take the earliest failure among
retained panels with per-read bits, free resets, h initially zero, and retain
the worst such raw column across all parameters and cells. For each (u,v)
the largest untruncated first failure among panels covers all higher widths.
A barred read can reject only a subset containing it. Rank certificates by
fewest panels, then shortest common raw prefix and lowest natural-order bit
mask. Separately report the shortest depth with all nine. Prove minimality
only within these recorded tests. Check all comparison packets and verify
the selected Eye certificate independently from the public trigrams and
the generator constants alone, with physical forward rows. No statistical
claim or additional changes to the decision. Include the cost in route B.

Fixed 2026-12-15 05:12:36 UTC.

### Follow-up 9 — What if both the row offsets and the clock are wrong?

At two bits combine the arbitrary lookup of Follow-up 5 with the free clock
of Follow-up 2. A constant can be absorbed in the common digit, so enumerate
all A³ offset tables (0,x,y,z), with repetitions, and all common digits,
including non-generator schedules. Use the same c25–98 window and split
gate, a common incoming state for E1/W1/E2 at c25, other states arbitrary
and a free bit on every read. Require two complete rejections. Compare a
search that propagates potential digits from live histories with one that
tries digits against forward row lists, caching identical reachable sets.
Use tiny exhaustive clock words, then supplied true paths with arbitrary
repeated offsets in 48 practice packets. Repeat on the same comparison
survivors. Retain the frame aliases. Limit each cell to two million
branching nodes per route across its tables. Allow 20 CPU seconds of
comparison work per route and 120 CPU seconds for Eyes per route, inside
the original cumulative budgets. An incomplete result stays UNKNOWN and
a compatible trajectory is not a permanent-bit witness.

Fixed 2026-12-15 05:15:16 UTC.

### Follow-up 2 implementation correction

The first fresh-bit run intersected the triple's states at c25 but distributed
the union of possible successors to each panel separately. That is a valid
upper bound but can mix distinct initial states across the three continuations.
The forward Python check had the same weakness. Preserve those receipts as
bounds. They give valid negatives, and Follow-up 3 had already rejected
every remaining Eye case and comparison for permanent bits. Before using
any positive as a true relaxed witness, recheck every positive with both
routes, conditioning on a single shared low m−1 bit suffix at c25 and verifying
each returned digit word backward to one common initial state. The lost high
bit has no further effect after c25. Check exhaustive tiny shared starts and
all 48 true paths again. Retain the remaining split budgets per original
cell, 20 extra CPU seconds per route on comparisons within the original
cumulative allowance and 60 on Eyes. Skips and caps stay UNKNOWN. The same
distinction is used in Follow-up 9 before its first test. The negative
results in Follow-ups 3 and 7 need only a superset, with no positive Eye
witness there. Independently validate the small references and supplied
paths there as well.

Recorded 2026-12-15 05:17:00 UTC.

### Follow-up 10 — Which multipliers can work at any remaining width?

For the free tape, test the six newest bits at each clock separately as
a necessary condition for **every** m≥6. At clock t>0 put k=min(t,6).
Each group that shares its prefix through t−k reads (exclusive of the next
read) has a common older contribution. Base rows across those groups must
match mod gcd(A,u·2^k), whatever the older class bits. Inside each group,
assign a fresh bit after each outgoing rank and add u times its binary
weight. At the final level require one row supporting every observed
outgoing rank. Free all ties to other clocks. A dead level for any clock
suffices for rejection. If none dies, draw no conclusion from this filter.
Test every multiplier up to sign, verify by independent full-row supports
and modular set intersections, and compare the plain necessary same-residue
condition mod gcd(A,u). Validate with small complete enumerations and 48
full positive paths at widths ≥6. Reuse the same 16 comparison survivors.
Spend at most ten additional CPU seconds of comparisons on route A and
60 on route B, inside the original cumulative budgets. Keep the two frames
distinct until their results are checked. Separately tighten the no-wrap
bound algebraically if the discarded initial bits are common to every
message, since their contribution can be absorbed in the common digit.

Fixed 2026-12-15 05:20:21 UTC.

### Follow-up 11 — Stress the two implementation boundaries

Synthetic and verification only. Use three distinct initial glyphs on a
three-letter toy whose common first row allows histories 0 and 3, then
force different incoming histories on two continuations. Check the original
upper bound accepts the pinned digits and the stricter routes both reject.
Recheck the long-register controls with explicit common starts. For the
four-bit lookup, compare both permanent-bit filters with exhaustive truth
on 256 independent two-letter packets, covering all 65,536 lookup tables,
three initial rows and four permanent-bit assignments per packet. Require
no false rejection and verify all surviving relaxed tables. Check upper
register bits by including true starts with runs long enough to visit
states above 7. These are checks on code already used. No new Eye decision.

Fixed 2026-12-15 05:22:44 UTC.

### Follow-up 12 — Full-size controls with no single lookup entry supplied

Final synthetic check of the four-bit result. Use the 48 positive development
packets. Offer two possible offsets at each of the 16 histories, one true
and one independent distinct alternative. Thus each run has 65,536 lookup
tables, unknown bits and unknown reset. Also change just the last W2 rank
to one outside the two rows possible from the preceding true history under
either appended bit. Do not assume the edit makes the packet impossible.
For both packets check all tables at once with a separate 65,536-bit mask
per history, allowing fresh bits on distinct edges. Every returned relaxed
table must belong to this set. A positive original must never be rejected.
An empty mask proves impossibility even before bit consistency. Give each
route 0.05 CPU seconds per packet. Check with integer and array guards in
the compiler. No extra Eye decisions or setting choices.

Fixed 2026-12-15 05:32:58 UTC.

### Follow-up 12a — Check the remaining tables by direct bit decisions

Fourteen changed endings admit at least one table in the fresh-bit test.
Independently decide the permanent-bit version on every fresh-bit survivor,
originals as well as changes. Try all compatible common starting rows and
both bits at each first use, reusing those choices thereafter across panels.
A changed packet with a legal witness would invalidate the four-bit filter.
Require agreement on feasibility for all 96 packets. Allow two million
branches and two CPU seconds per packet. Synthetic only.

Fixed 2026-12-15 05:34:06 UTC.

</details>

## What was run

### Quick independent check

From the repository root run `python3 -B scripts/work/W826/certificate.py 511 25`.
Mask 511 selects all nine panels, bit 0 first. Column 25 is inclusive, with the dealt
card at c0. This program only needs the standard library and
`data/derived/trigrams.csv`. It rebuilds the two decks and the rows by taking
out cards, tries columns forward against physical deletion lists, then enumerates
possible bit strings up to the first contradiction. It reports 36 split failures
and rejects IDs 6, 7, 12, 13, 20, 21, 22, 23, 38, 39, 46 and 47 in about
1.15 CPU seconds. This is sufficient to check the main result and all widths
with the supplied tape. The more general follow-ups need their own checks.

### Reproduction

Python 3.9.6 and the system C++17 compiler with `-O3`. Run from the repository root.
All W826 programs are under `scripts/work/W826/`. The only copied inputs are
the two public message files, W671 deck reference and two local Kalevala books.
`model.py` redirects W790's import paths to `generated/work_W826/` and
`results/work/W826/`, including W756's temporary input directory. It uses W790's
deck check, W756's swap and removal checks, and independently jumps to each
generator call to build forward row lists for both languages. W709 supplies
the eight keywords. Python Random uses slash-separated seeds beginning with
826 and the arm name. No downloads or extra packages.

```sh
set -e
w=scripts/work/W826
sh "$w/build.sh" clock strict force weights lookup wide binding pairs joint recent
export TMPDIR="$PWD/generated/work_W826" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W826/modules"
clang++ -O3 -std=c++17 -Wall -Wextra -fsanitize=undefined -fsanitize-trap=undefined \
    "$w/pairs.cpp" -o generated/work_W826/guarded
run826() { python3 -B "$w/$1.py" "${@:2}"; }
run826 controls
run826 forks
run826 run
run826 widths compare
run826 widths eyes
for stage in free forced lookup
do
    run826 "$stage" compare
    run826 "$stage" eyes
done
run826 weights
run826 wide
run826 binding
PYTHONPATH="$w" python3 -B -c 'from model import prepare; prepare(True)'
run826 pairs 0 controls
for arm in compare eyes
do
    run826 pairs 0 "$arm"
    run826 pairs 1 "$arm"
done
run826 longer
run826 subset
run826 strict
run826 joint
run826 recent
run826 stress
run826 domains
run826 ends
run826 audit
run826 verify_build --new-timings
run826 certificate 511 25
run826 manifest
```

These commands regenerate the W826 results in place. Use a separate
copy of the repository to keep the original timings. This is a serial
reproduction in bash or zsh. The two `pairs` processes
ran concurrently here, both comparison runs before either Eye run. Other
programs also used at most two CPU-intensive processes. `wide` and `binding`
are the synthetic development runs only. The final C++ sources support both
the earlier cases and the later generalizations. Processor speed can affect
the capped comparison cells. Decisions use process CPU time. The 130-second
comparison allowances for the last four-bit searches ended within 0.001 s
of their internal limits. A stopped branch stays unknown.

The [regression check](../../results/work/W826/verification.json) replayed
24 three-bit lookup decisions and 122 permanent-bit decisions after
extending the two programs. All outcomes and branch counts matched.
It checked the 12 cutoff rows, four edit rows and 13 cost rows in this
note. On a new run the flag skips matching CPU seconds to the original
table. For a check without recalculation, use
`python3 -B scripts/work/W826/manifest.py --check` on the saved files.
The [manifest](../../results/work/W826/manifest.json) records sizes and
SHA-256 digests, including the temporary input copies and binaries.
After removing these copies, executables and console logs I checked the
14 inputs and dependencies, 37 source files and 54 result files against
the manifest. Including the manifest, the 55 result files take 1,550,399
bytes. The largest uses 292,735 bytes.

In the free, strict, forced and long results, each `cases` row gives
`[m,u,A,B]`, with m=0 for no truncation. Each route gives status,
splits, visits, steps, reused states or conflicts, last depth and CPU
seconds. Lookup and pair checks instead give status, splits, visits,
passes, depth and CPU seconds. Zero means exclusion, one means the
test allowed a path, −1 means capped and −2 means skipped for budget.

### Decision costs

The [accounting](../../results/work/W826/audit.json) charges shared preparation
inside the decision loops to both routes. Times below are CPU seconds per route,
rounded. The standalone certificate adds about 1.15 s on Eyes. The regression
check ran twice, first on its own and then including the worked examples.
Together these add 0.62 and 0.24 s plus 1.50 s shared. Synthetic controls,
compilation, receipt checks and reporting are separate. The two-million split
limit is per cell and route for each distinct decision. One split means a node
branching over bit, history or digit alternatives. Deterministic enumeration of
the arithmetic menu is separate.

| Calculation | Eye A | Eye B | Comparison A | Comparison B |
|---|---:|---:|---:|---:|
| Main, including literals and splits | 16.76 | 0.64 | 266.67 | 10.36 |
| All widths | 2.01 | 3.31 | 31.17 | 48.89 |
| Free digits, initial bound | 1.45 | 2.63 | 41.68 | 80.71 |
| Shared-start correction | 1.63 | 1.71 | 17.15 | 17.79 |
| Permanent bits with free digits | 0.64 | 0.43 | 13.83 | 7.12 |
| Independent weights | 0.71 | 0.77 | 11.37 | 12.60 |
| Three-bit lookup | 0.43 | 0.43 | 7.17 | 7.12 |
| Four-bit lookup | 121.19 | 134.77 | 136.79 | 137.22 |
| Longer registers with free digits | 10.59 | 1.79 | 40.17 | 22.20 |
| Subset certificate | 0 | 2.22 | 0 | 31.58 |
| Free two-bit lookup and digits | 0.76 | 0.75 | 10.83 | 10.92 |
| Six newest bits | 0.11 | 0.15 | 2.04 | 2.64 |
| **Total before standalone verifier** | **156.27** | **149.59** | **578.86** | **389.14** |

## Results

The clock gives every panel the same digit at the same position. The
remembered bits choose a number to add to that digit. Keeping the same
rows and reset convention, the following failures hold across all 48
settings. Each row of the table is a separate test.

| Clock digits | Number added | Register widths ruled out |
|---|---|---|
| Supplied | A multiple of the register plus a constant | Every positive width, also no truncation |
| Supplied | Separate weight for each bit plus a constant | 1–4 |
| Supplied | Any table indexed by the register | 1–4 |
| Any common digits | A multiple of the register plus a constant | 1–5, 33 and above, also some cases between |
| Any common digits | Any table indexed by the register | 1–2 |

The last row also covers the one-bit case in the preceding row. In
each table test a shorter register can ignore the extra older bits.

### Main test

All 1,036 glyphs agree with the base-five digits. Slots 74–82 give
50, 80, 36, 76, 63, 34, 27, 77, 33 in order. The common 66,5 and the
24/20 body openings agree. The two frames have 1,027 and 1,009 reads.
There was no barred first read. Both physical and inverse routes agreed on
every literal prefix, including the first failed position. All legal prefixes
re-encrypted exactly with their retained fields.

| Legal letters before failure | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Complete |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Panel trials | 15,408 | 3,960 | 630 | 434 | 261 | 36 | 5 | 2 | 0 |

I read both longest prefixes. In ID 39, four bits and the Finnish vowels,
W3 gave `YÅTMGKJ` with LUMIKKI and `YÅSRDID` with KORTITRIIMUJA.
There was no complete panel to read and no sustained passage. The 16 named
order/class choices give 13 distinct bit vectors per alphabet. They remain
16 different named choices. See [literal.json](../../results/work/W826/literal.json)
for the first failures, with each row giving ID, keyword, rule, depth and
the nine legal lengths.

At any identical opening, the first row is common and each allowed rank
identifies a unique column. Repeating this argument forces a common history
right up to the first difference. Thus a single row must be able to print all
the differing ranks. Every W756 event and row count matched. First failures at
raw c3, c6, c10, c21 and c25 removed **2, 14, 4, 14 and 2** cells respectively.
These cover every EN27 cell and 12 FI30 cells, regardless of the clock tape.
All 12 remaining FI30 cells have at least one row at each split.

For example, IDs 24 and 25 use the same inverse English rows and different
resets. At c3 remove the preceding glyph 5 from deck D. Glyph 48 then has
rank 49, available in rows 5, 6, 9, 13, 15, 20 and 21. Glyph 49 has rank
6, available in rows 3, 8, 16 and 22. No row occurs in both lists. In ID
24 all panels have just read 66 and 5, so they must agree on the row.
In ID 25 they must agree because this is the starting row.

There are 3,357,072 descriptions (cell, m, a, u, v) before assigning the bits.
The 12 cells leave 970,920 descriptions and 232,290 after checking the common
first row. Grouping by cell, m, u and v gives 31,320 tests covering all resets
and all 2³⁰ bit vectors. In FI30, u=15 sees only the newest bit at every depth.
Comparing the coefficient vectors, 2,610 triples (m,u,v) per FI30 cell give
2,550 different functions of four bits. EN27 gives 2,106 from 2,106. These
counts precede coincidences such as all column bits being zero.

**Backward check.** `decide.py` gives each prefix a set of histories before
the next read. Leaves accept every state. At a node keep h only if its row
can emit every outgoing rank and each corresponding child accepts at least
one of (2h+b) mod 2ᵐ. Use the fixed bit for an assigned column. An unresolved
column can take either value here. At reset the common row must emit all
first ranks with a possible successor 0 or 1. This covers all permanent
assignments. Where needed the tree walk binds one new column at a time,
tries both values and recomputes suffix support under those bindings.

**Forward check.** Independently try the forward lists, temporarily allowing
each panel its own bit choices at every read. After the first read the
possible registers are 0 and 1. At each later clock throw out registers
whose rows cannot print the observation, then append either bit. If one
panel loses every register, even the relaxed problem is impossible. A
nonempty result would still have to pass a chronological search over
unassigned columns shared across panels. **Every Eye test failed before
either route had to branch on a column bit.** The two checks in
[eyes.json](../../results/work/W826/eyes.json) reached the same negative
in each group. A backward cut is a dead subtree in traversal order.
The forward cuts below are the latest first failures across u,v on E1
alone, in body clocks t starting at zero. Add the frame to get raw c.

For example, in ID 6 take m=4, u=1, v=0. E1 begins with ranks
65, 5, 47, 61, 13. After rank 65 the register is 0 or 1. The next
digit 12 gives rows 12 and 13, of which only 13 can print rank 5.
Append either bit to 1, giving 2 or 3. Digit 20 gives rows 22 and 23,
of which only 23 can print 47. Digit 28 then gives rows 4 and 5, of
which only 5 can print 61. The register must now be 14 or 15. Digit 3
gives rows 17 and 18, neither of which can print 13. This choice fails
at t=4. The table gives the latest such failure over *all* choices.

| ID | Legal initial rows | m=2 | m=3 | m=4 | Latest failure, any width and panel |
|---:|---:|---:|---:|---:|---:|
| 6 | 13 | 13 | 13 | 17 | 31 |
| 7 | 2 | 19 | 18 | 20 | 39 |
| 12 | 12 | 20 | 21 | 25 | 40 |
| 13 | 2 | 17 | 21 | 20 | 30 |
| 20 | 11 | 18 | 17 | 24 | 41 |
| 21 | 8 | 19 | 19 | 19 | 34 |
| 22 | 8 | 13 | 18 | 24 | 35 |
| 23 | 2 | 17 | 22 | 17 | 45 |
| 38 | 15 | 13 | 16 | 14 | 29 |
| 39 | 7 | 17 | 14 | 13 | 29 |
| 46 | 6 | 13 | 15 | 16 | 39 |
| 47 | 3 | 10 | 17 | 13 | 40 |

### Main controls

The two decisions agreed with all 7,032 enumerated cases, including all
5,832 settings of two toy messages of lengths three and two, three depths,
two further digits and two constants. The remaining 1,200 use 3–6 letters,
longer paths, mutations and some supplied choices. Exactly 5,677 were
feasible and 2,522 had one legal assignment including the reset. Zero time
or zero splits gave each route a cap on a toy requiring a decision.

[practice.json](../../results/work/W826/practice.json) covers 48 full
packets with the five forks, 24 per language, 16 per depth, 48,864 letters.
Two initial zero bits were forced. A later common last letter followed
different histories whose row shifts differ by 2u, nonzero by construction.
Twenty-four multipliers were nonunits. These are tests of the mechanics,
with the true u,v supplied. Both routes accepted 48/48 with the true entries,
with one entry free and with all bits and the reset free, and accepted the
physical keyed literal controls. All returned witnesses replayed.

In W2 alone, using the opposite bit at the penultimate read gives a changed
final rank outside the original row. Nothing earlier changes. The same
column occurs earlier in E1. All 48 changed packets pass the split filter.
Both routes rejected all 48 with the true entries, all but one supplied,
and with bits and reset free. In the latter search the positive cases took
1,269 and 2,641 splits in total, the changed cases 3,026 and 14,512.
The main tiny and full controls used about 1.66 and 13.66 CPU seconds.

The comparison packets used the identical 48-cell split screen **on each
packet**. R0–R7 left 12, 11, 14, 10, 6, 12, 20, 14 cells. H0–H7 left
18, 12, 8, 20, 8, 20, 20, 10. None of their 331,776 literal panel readings
completed. All 525,366 post-split groups failed, again on E1 alone.
No cap in the main test or these comparisons. This is ordinary behaviour
on the controls too. There is no statistical claim about the 12 Eye survivors.

### How fast do practice edits disappear?

In [forks.json](../../results/work/W826/forks.json) the medians are in glyphs.
Each percentage uses 2,000 edited pairs, with 672, 672 and 656 trials at
m=2,3,4. The 16,000 pairs took 7.30 CPU seconds. Forward deletion and
skipping the removed slot agreed, as did the two ways of finding the first
run of four equal glyphs. No censoring at 40 was needed.

| Changed letters | English median | English X₄ ≤ 4 | Finnish median | Finnish X₄ ≤ 4 |
|---:|---:|---:|---:|---:|
| 1 | 3 | 1,529 (76.45%) | 2 | 1,585 (79.25%) |
| 2 | 5 | 996 (49.80%) | 4 | 1,078 (53.90%) |
| 3 | 6 | 489 (24.45%) | 5 | 535 (26.75%) |
| 4 | 7 | 203 (10.15%) | 6 | 220 (11.00%) |

With four changes the short counts at increasing depths were 124, 52, 27
in English and 102, 80, 38 in Finnish. The four replacement bits matched
the originals in 129 and 163 pairs. Even then only 79 and 114 returned
within four glyphs. The next **rank** agrees, but deleting two different
predecessors can still give different glyphs at that rank. Quick returns
are possible in practice. These frequencies do not score the known Eye
windows or establish how many letters changed there.

### Follow-ups 1 and 8 — A short proof covering all widths

For an untruncated history, replacing h by its residue mod A preserves
both the row and its next residue. For finite m the first t bits cannot
overflow if t≤m. Thus if the first dead untruncated read is K, it covers
every m≥K, while m=1 through K−1 need separate checks. In particular,
losing a path at one small m does not by itself exclude a larger m.

`widths.py` compared reachable integers with binary suffix strings,
including the exact first failure for each case. The two computations
agreed on 1,440 small problems and 432 practice paths. With supplied d,
each of **108 individual panel/cell pairs** failed for every width even
with fresh bits at each step, any reset and u=0 allowed. The 280,204
finite or untruncated checks had latest failure t=45. On the comparisons
4,421,278 checks likewise failed, latest t=59. See
[width_detail.json](../../results/work/W826/width_detail.json).

For a fixed (m,u,v), a subset fails as soon as its earliest failing panel
does. Maximize that clock over the parameters. `subset.py` gets those
maxima for 511 subsets by sorting the failures and propagating maxima
from supersets to subsets. When the packet has already failed a split,
it keeps only that first obstruction. All nine panels together suffice
through **c25**. The first 36 split proofs need their particular participants.
Only the full subset retained a certificate for every cell under this rule.
For the other 12 the individual panel failures together suffice by **c12**
or earlier. The raw per-cell bounds are in
[subset.json](../../results/work/W826/subset.json). A shorter proof that
uses different obstructions remains possible. All 16 comparison certificates
end by c25 as well.

### Follow-ups 2, 3 and 11 — Does a common but unknown clock help?

Only here and in the related free-clock windows is an arbitrary digit
available at every step. At c25..98 the two frames have identical SD ranks,
leaving six different FI30 windows. For a register of size M=2ᵐ, complement
the bits and replace h by M−1−h, u by −u, and the digit by d+u(M−1).
This preserves all rows when incoming histories are free. The sign of 15
is an alias of itself. Hence 6 × 15 = 90 cases per depth.

`clock.cpp` uses low-bit masks and sets of common digits in one route.
The other starts with full registers and looks up forward lists while
visiting digits in reverse order. A dead tuple of sets at a given clock
can be reused, since new bits are independent in this calculation.

**Correction and its size.** In the first pass, the c25 intersection
allowed more than one common history and then gave every panel the union
of their successors. This can mix two incompatible starts. The original
upper bound in `free_eyes.json` left 61 possible paths. For positives
`strict.cpp` separates every possible shared suffix of m−1 bits before
the three continuations. The old high bit disappears and any common
starting value with this suffix now works at c25. `strict.py` checks
each returned digit word backward to one common start. Both routes
agreed on all 180 small windows and 48 true paths. Exactly one Eye
case changed, ID 38/39, m=3, u=±4. The final counts use the correction.

| m | Excluded even with fresh bits | Feasible with fresh bits | Feasible with permanent column bits |
|---:|---:|---:|---:|
| 2 | 90 | 0 | 0 |
| 3 | 89 | 1 | 0 |
| 4 | 31 | 59 | 0 |

A concrete check has three forward rows (0,1,2), (0,2,3), (1,2,4),
m=2, u=1, digits (0,0) and rank pairs (0,3), (1,4), (2,2). Only row
0 can start all three. Initial h=0 allows next rows 0,1. Initial h=3
allows next rows 2,0. Printing 3 and 4 needs different starts. Both
original routes accepted this toy and both corrected routes rejected it.

**Permanent bits.** `force.cpp` already covered all 61 original
candidates, including the one subsequently removed. For each partial
digit word, the backward route finds states on possible paths to the
last read. When every viable transition at an edge forces the same
(column,bit), that pair must hold elsewhere too. The other route carries
the bit requirements of paths forward, keeping only requirements common
to all paths merged into one history. A contradiction in these necessary
conditions excludes the whole digit prefix. The forward relaxation can
also give the three continuations extra paths. Rejecting that superset
still excludes every common start. Both routes exhausted every case
with no surviving digit word, in 52,195 and 23,999 branching nodes.
Neither needs to select the unknown columns' names.

On 300 tiny exhaustive problems 200 were feasible. Both routes kept all
200, rejecting 94 and 97 of the other 100. Both kept 48/48 true full
practice windows. These are one-sided tests. Passing them alone would
not prove a common bit assignment.

Comparison windows had 108 distinct descriptions, with 107 frame aliases
across the 215 cells. Per depth there were 1,548 sign representatives.
The original fresh-bit upper bound left 0, 80 and 575 candidates, plus
122 capped or unrun cases at m=4. After the stricter start replay,
confirmed fresh-bit windows numbered 0, 72 and 515, with 0, 6 and 164
still unknown. Both permanent-bit checks rejected all 777 cases needing
that step, including every initial cap. Thus permanent bits fail in all
comparison windows too. The separate fresh-bit caps remain unknown.

### Follow-ups 4, 5 and 6 — How much does the mapping from bits to rows matter?

**Independent weights.** `weights.cpp` carries a mask of possible constants
v over each three-bit overlap of successive histories. One route joins the
two oldest-bit alternatives, the other works backward over the two
newest-bit choices. Complementing the history gives the same row under
negated weights and v increased by their sum. Each FI30 cell has 405,008
weight representatives including the 16 self-negating ones. The full count
with constants and signs is 24,300,000 per cell. Both routes agreed for
every representative. **E1 after the reset alone** excludes all 291,600,000
tuples across the 12 cells, even with arbitrary incoming histories. It also
excludes the 4,517,972,397 comparison tuples. The controls covered 13,272
tiny tuples, plus 48 full practice packets with a checked true path.

**Nonlinear tables.** At each noninitial prefix i, form Sᵢ, the set of
offsets x such that row (d[t]+x) mod A emits every outgoing rank. Let Hᵢ
be its possible register values. A state h at i needs F(h) in Sᵢ. A child
must be one of 2h, 2h+1 reduced to width m. A unique h restricts the
domain of F(h) simultaneously everywhere. The children of the reset can
only have histories 0 and 1. Route A in `lookup.cpp` updates neighbors
through a queue. Route B builds prefixes by depth from the forward rows,
computes support bottom up, then restricts by reachability from reset.
At a branch both cover all remaining histories of the chosen node.

With four bits, for each fixed parent history, try each surviving offset
across **all** its uses. The column on an edge follows from that offset
and the observed rank. If its child's parity is fixed, this forces the
appended bit. Delete offsets that demand conflicting bits, including
offsets without a compatible partner in some other table entry. Route A
seeks a partner for each value separately. Route B constructs both
projections of each pair. The arbitrary common reset gets its own domain.
These checks in `binding.h` relax unresolved assignments, so a rejection
is conclusive even though the converse need not hold.

| Supplied-tape decision | Eye cells excluded by both | Branching nodes A / B | Comparison cells excluded by both |
|---|---:|---:|---:|
| Any 3-bit lookup, fresh bits on distinct edges | 12/12 | 3,000 / 3,859 | 215/215 |
| Any 4-bit lookup, permanent column bits | 12/12 | 5,456,734 / 6,082,084 | 42/215 |

Every paired rejection above already holds through **raw c40**. There
was no Eye cap. In the four-bit comparisons both routes capped on 171
cells and one capped on two more. All 173 stay unknown.

In development, six synthetic random-row trees all capped without
permanent bits at four seconds per route. Three finished under both
first permanent-bit checks at ten seconds per route. The final checks
also require pairwise support. Small controls for the three-bit version
counted 49,114 tables on 360 trees, with 161 feasible. Both four-bit
filters kept all 116 feasible cases among 450 smaller problems and
rejected 326 and 323 of 334 impossible ones. All supplied-table practice
checks passed on 48 packets per width. These positive controls fix F.

The full-width stress check in [stress.json](../../results/work/W826/stress.json)
used a bit for each of the 65,536 possible tables on a two-letter alphabet.
With all resets and class assignments this covers 201,326,592 tuples on
256 packets. All 128 unchanged draws reached a register value above 7.
Both unrestricted routes kept all 197 feasible packets and rejected
all 59 impossible ones. During development the toy inverse list had to
include an unused rank that a mutation could introduce. This was corrected
before completing the check and had no effect on Eye inputs.

### Follow-ups 12 and 12a — Can a different last rank fool the filter?

Each of 48 full practice packets had two choices for every table entry.
Neither permanent-bit filter knew which was correct. With fresh bits,
41 originals allowed just one table and seven allowed two. After changing
only the last W2 rank, 34 allowed none, 13 allowed one and one allowed
two. All 14 changes that passed this test still allowed the original
table, despite the new rank being impossible from the true prefix.

Both permanent-bit filters kept all 48 originals and rejected all 48
changes. An independent walk tried each surviving table with a common
starting row and both bits at first use of a column. It found legal bits
for 52 of 55 original tables across all 48 packets and **0 of 15** changed
tables. It made 2,933 and 4,988 splits respectively. This isolates what
requiring the same column bit on every visit adds to the decision.

The first practice driver sent the time and split bounds in reverse order.
The reader stopped on its input check before deciding a case. After fixing
the order, both instrumented routes finished without warnings in 1.925
and 1.972 CPU seconds. The [table mask driver](../../results/work/W826/domains.json)
and [direct replay](../../results/work/W826/ends.json) took 8.355 and
3.001 CPU seconds respectively.

### Follow-ups 7 and 10 — Longer histories under a free tape

Both necessary tests reject **90/90** five-bit cases and **90/90** cases
with no truncation. For the latter, use q=A/gcd(A,u). The register
update mod q preserves every contribution to the row. At offset l from
c25 subtract 2ˡ times the initial triple residue from each register.
One change to the digit absorbs the difference for every panel and the
normalized registers obey the same update. The common triple now starts
at zero. For the sign reversal at offset l the new history is 2ˡ−1−h mod q.
Complementing the next bit preserves this relation.

The latest read inspected by either untruncated rejection is c36. At
frame c3 that is t=33, so **every width m≥33** gives the same observations
through the contradiction. At c1 up to two older bits could be lost, but
those first two bits are common because c1 and c2 agree. Their entire
contribution can be absorbed in each clock digit. The same bound follows
there. The actual last clock inspected varies by multiplier and cell.

For any width, rows at one clock all have the same residue mod gcd(A,u).
Intersect these residues over the possible rows at that clock, keeping
one row at each split. The intersection is empty somewhere for **104/348**
cell/multiplier pairs in the 12 cells, counting both signs. The rejected
multipliers are ±6, ±10, ±12 and 15 throughout, plus ±5 except in IDs
22 and 23. `recent.cpp` also enforces the six newest contributions,
using rotations of admissible row sets on the prefix tree and independently
grouping sorted panels by common prefix length. At m≥6 this adds no
Eye exclusions. It increased comparison rejections from 1,658 to
1,842 of 6,022 pairs. There were 344 tiny checks and 48 true packets.

The long-register controls kept all 95 feasible small cases of 120,
and 96 full positive windows. The small reference and supplied paths
were rechecked with a common start. On the comparisons, 1,527/1,548
untruncated and 945/1,548 five-bit cases have paired rejections.
The other 21 and 603 remain unknown.

### Follow-up 9 — Free offsets and digits together at two bits

Subtract the offset of history 0 from every entry of F and add it to
each digit. This leaves 30³ tables per surviving FI30 window. At the
c25 split, separate the possible common low bit of the history before
letting the continuations proceed. Route A intersects digit masks for
the competing histories. Route B tries each digit using the panels
supported by each forward row and retains exact failed states.

Both rejected all **162,000** tables across six distinct windows even
with fresh bits. This covers one-bit rules as well, by ignoring the
older bit. On 2,283 small tables the same answers as full clock-word
enumeration were obtained, including 1,778 positives. All 48 supplied
practice paths survived. The comparisons completed 91/108 windows
on both routes and rejected at least 2,381,927 of 2,652,588 tables
on both. The remaining coverage is unknown.

## Limits

* These are deterministic incompatibilities with specified shuffles,
  SD, columns, frames and reset rules. A new deck, column selection
  or dependence on a different earlier message is outside the proof.
  The similar comparison failures do not identify a real cipher.
* With supplied d the all-width proof concerns the arithmetic register
  rule. The arbitrary nonlinear lookup proof goes through four bits.
  With free digits and **both** the lookup and bits unspecified, the
  joint proof goes through two bits. The separate relaxations cannot
  simply be combined at higher depths.
* With free digits and arithmetic offsets, parts of m=6..32 remain open.
  For each signed multiplier use the larger of the two untruncated last
  raw columns minus three as its sufficient width. After also removing
  failed residue tests, 5,452 of the 9,396 (cell,u,m) triples in this
  interval remain unclassified. This is a conservative count, before
  collapsing frame and sign aliases. A surviving filter alone provides
  no evidence of a working cipher.
* No unprovided Eye text or fitted key was selected. All nine panels
  were known. The practice and comparison results have no recovery-gate
  status. No literal output was readable.

The original menu has no undecided setting. Further tests would have to
change its rule or spend more time on comparisons already at their limits.

## Next

1. Test the remaining free-clock widths by carrying the discarded bit
   from its actual earlier occurrence. Start with m=6 and the c21 and
   c25 splits together. Estimated 60–90 minutes for a bounded decision.
2. Allow an arbitrary three-bit table and arbitrary common digits
   together. First bound the 30⁷ normalized tables by transitions at
   consecutive split windows. Estimated 60 minutes for a feasibility pilot.

WORK_SUMMARY id=W826 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
