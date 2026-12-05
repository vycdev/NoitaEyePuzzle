# W329 — Isolate the shared warmup filter in the bounded G5 naming search (Codex worker, GPT-6.2 Sol, 2026-12-05 00:21:18–00:51:06 UTC)

## Result

Both arms retained all 16 common-reset plants. The separate-reset arm recovered all 16 split plants and returned no shared witness for them.
The shared warmup hid genuine origin-zero depth on all 144 split-packet bodies. Removing just that filter recovered the six unchanged bodies per packet and exposed four to eight legal cells in the shifted bodies.
The full reset sweep found 491 perturbations where the planted name passed the warmup and the common-reset search still exhausted at depth 4–18. Fourteen of the 16 primary split warmup contradictions disappeared under arbitrary output naming.
This qualifies as a synthetic diagnostic for the supplied-word T1/G5 menu. The Eye wires and owner recovery gate were untested.

## Test as fixed before running

Fixed 2026-12-05T00:22:35Z. Synthetic only, with no raw frame. The only
text input is the repository's English Kalevala PG5186. The exact
implementation inputs are `scripts/naming951_{common,model,stage1,exactness}.py`
and `scripts/naming951_engine.cpp`. Step 951 defines T1/G5, validates the
four-cell shared-origin bank check, and reports attained depths subject
to that filter and body order. Its stage 1 uses an arbitrary naming
domain and its reduced fixed-name check keeps a shared reset. W294's
separate-deck arm ties an affine schedule in a different deck model.
The targeted IDEAS and map search found the step 2242 warmup-ablation
proposal and the historical step 951 correction. Neither measures this
paired, supplied-word T1/G5 census. Historical answer files and Eye data
are outside the input list. [Step 951](../NAMING_NONAFFINE_20261103.md) ·
[W294](WORK_W294.md)

- Use base933 T1, 83 cards, A27 `abcdefghijklmnopqrstuvwxyz `, the fixed
  supplied update word `[10,0,11,4,21,0]`, and the nine synthetic body
  lengths `98,102,117,101,136,123,118,119,113` in natural order. Keep the
  delay, history, reader bank and body reset clock identical throughout.
  G5 enumerates the inherited 729 raw descriptions in lexicographic
  pair order and retains the first representative of each distinct
  non-affine map, 718 expected. No additional affine parameters.
- Use packet seeds 329010–329025 to draw 16 distinct planted naming
  maps uniformly without replacement, using a separate seed 329000.
  Sample word-start windows without overlap across the 144 original
  draws from normalized text after the exact `RUNE I.` heading and
  before the Gutenberg end marker. Normalize non-ASCII-letter runs to
  one space after lowercasing. In each consecutive group of three, copy
  the first member's first 12 cells into its two siblings. Consider
  these three groups synthetic opening families. Use the same plaintext,
  word and map on both wires in a pair. The common wire starts each
  body at deck origin zero. The split wire sets origin one in family
  `pair_index mod 3` only. Origin `o` means `D_o[s]=D[(s+o) mod 83]`.
  The only split encoder change is this ordered one-site reset. Make
  16 nulls from the corresponding split wires, using seeds 329110–329125
  and independently shuffling each body's multiset until it has no
  adjacent repeated glyphs (limit 1,024 attempts per body). Fix the
  source-draw retry limit at 10,000 per window. Keep inputs and planted
  answers in separate files and seal the solver receipts before scoring.
- The common arm tests the step 951 joint first-four bank condition at
  origin zero for every G5 map. Record an inherited-order trace
  (`E3,E1,W1,E2,W2,W3,E4,W4,E5`) with first full decode failure stopping
  that map. As the unchanged-warmup comparator, exhaust each body
  independently under every map surviving the joint condition. This
  separates body-order effects from the filter.
- The separate arm runs the same first-four tests within each family at
  each of the supplied origins `{0,1}`, keeping a shared G5 map within
  and across families whenever joining. Report family-local depths and
  unanimous prefix cells separately even for a map that cannot join.
  Report also the all-families warmup join over a single G5 map, allowing
  each family its own origin. Run exact full common-origin replay on
  each map with complete local decodes for all three families before
  reporting a shared result. Any completed mixed-origin tuple requires
  one map and an exact full replay at its declared origins. Count those
  separately from shared results. No language-based pruning or choice.
- For each body retain the raw depth for every map and each origin,
  including cases failing before four. Compare the exact maximized
  depths for inherited trace, unchanged joint filter with independent
  body scans, family-local filter at origin zero, no warmup filter at
  origin zero, and separate family filter over `{0,1}`. Attribute the
  gain between the middle two filtered arms at origin zero solely to
  the warmup filter. Use the no-filter maximum to test whether that
  filter suppresses any true attainable depth on the same origin.
  Record the body-level count of hypotheses reaching each depth and
  whether all prefixes at that depth agree. Distinguish such agreement
  and exact re-encryption from agreement with the planted plaintext.
- Budget 60 process CPU seconds per packet per primary arm, including
  its unchanged-warmup/no-filter comparisons and rejoin certificate as
  applicable. On cap, record unfinished scopes as UNKNOWN. Audit with
  exhaustive reduced tests (all origins 0/1 on a fixed 12-map sub-menu
  including the truth, across four independently seeded controls) and
  a separate literal full-deck emitter/inverse on the full cohort. The
  independent audit gets up to 60 CPU seconds per packet. Require
  agreement of complete per-map depths, warmup masks and output sets.
  Cross-check step 951's original joint filter and supplied-word call
  on the reduced menu, including a mutation that fails only in the
  last body and a deliberate naming-direction fault.
- Qualification requires all 16 planted common truths survive both
  arms with exact re-encryption and plaintext, at least 12 of 16 split
  cases gain at least three cells on **each** disturbed-family body
  over the unchanged joint-warmup comparator, and zero split-reset
  candidates reported as shared without exact full replay. Also report
  the split gains over the unrestricted origin-zero body depths and
  any genuine ciphertext-equivalent shared solutions. The null control
  measures local warmup/depth inflation and false shared witnesses. A
  nonzero full null witness or a disagreeing audit prevents a clean
  TOOL result. No p-values are used for these exact finite certificates.
  Creditable output is a synthetic diagnostic, with the owner recovery
  gate unattempted.

At 2026-12-05T00:28:49Z the pre-plant transition audit caught a format
error in the new wrapper. The inherited `expand932` returns a pull
permutation. The wrapper's position tracker needs its inverse. Invert
once before use and audit the inherited array in its documented direction.
No packet had been generated. Preserve the first freeze as
`primary_protocol_initial.json` and renew the source hashes before the
reduced tests or primary generation. Reduced controls use seeds
329200–329203, 12 sampled G5 maps per seed, the first as truth, and
alternate common and split resets. The test and thresholds stay fixed.

At 2026-12-05T00:29:20Z the first reduced report hit Python 3.9's lack
of `int.bit_count` and `zip(strict=...)`. Use the equivalent singleton-bit
test and explicit length check. The transition and per-map literal
comparisons preceding the error had agreed. Preserve the intervening
freeze as `primary_protocol_transition_fix.json`. No primary packet
had been generated.

### Follow-up — Hide the reset phase and preserve late null prefixes

Fixed 2026-12-05T00:30:57Z after the sealed primary comparison. A
one-site rotation moves every possible first-card reader out of the
original bank because its circular gaps are at least three. The
primary design gave the separate arm both possible reset phases. Test
whether the correction and family localization still hold with every
phase `0..82` allowed for every name and family. Reuse the 48 sealed
packets. Add 16 paired late nulls that copy the split wire except for
one transposition in the last twelve cells of one disturbed-family
body. Pick that body by `pair_index mod 3` within the disturbed family.
Enumerate the unordered position pairs there, keep differing glyphs
with no-double preserved, and use seed `329300 + pair_index` to draw
one uniformly. Histograms and the first `length−12` cells stay exact.

For each G5 map and each phase enumerate the family-local warmup masks
and exact depths. At `4,8,12,16,24,32,64,full`, join family hypotheses
under a single map with either a shared phase, exactly one family at
a distinct phase, or unrestricted phases. Shorter bodies must be read
in full once the horizon exceeds their length. Also compute the exact
maximum shared horizon at single-cell resolution and audit the G5
rotation-equivalence classes by canonicalizing the ordered deck around
glyph zero. Seal the census before grading. Rebuild the warmup masks
via initial-site/reader differences and recheck all surviving prefixes
and full witnesses with the literal pull model. Limit solving and
audit to 60 CPU seconds each per packet. Qualification for this follow-up
requires all 16 exact common truths, a unique disturbed family at full
length in at least 12 split cases with the planted tuple recovered,
and zero full shared split witnesses or full late-null witnesses under
any reset join. Report early ambiguity and every exact alias even when
those conditions fail. This follow-up cannot change the primary grade.

### Follow-up — Sweep resets that the shared warmup can miss

Fixed 2026-12-05T00:30:57Z before drawing the fresh sensitivity cohort.
Use the same book normalization, lengths, 12-cell family openings,
T1 word and G5 menu on 16 disjoint new draws (source seeds
329410–329425, naming sample seed 329400). Exclude overlap with all
144 original source windows. For each packet and each family test
every nonzero phase `1..82` on that family alone. This is a complete
16 × 3 × 82 sweep, with one common paired reference per packet. The
two-origin arm gets `{0,delta}` for that perturbation. Cross-check
the exact same-origin comparisons and shared rejoin on the whole G5
menu. Classify each shift as warmup-transparent at the planted name
if the three disturbed bodies all pass the zero-origin four-cell test
at that name. Independently predict this class using reader-site
addition modulo 83 for the source family's first four letters. The
transparent class must include at least one shift for each cohort
packet to support the planned contrast.

For transparent and nontransparent cases, report whether any common
naming passes the shared warmup or produces a full common witness,
the exact maximum common same-origin depth, the paired differences
attributable to the filter with origins held fixed, and the added
depth from allowing the second origin. Compile a separate distribution
for the disturbed-family bodies and their unchanged siblings. Recheck
all per-map masks and depths with the independent pull model. Reuse
unchanged family computations once per packet in both routes. Replay
each complete plaintext tuple. Caps are 60 process CPU seconds per
counterfactual packet per route, with any unfinished cells kept
UNKNOWN. A case where the true naming passes warmup but the shared
solver is exhaustively empty at full length refutes warmup rejection
as a sufficient explanation for that case. A fully re-encrypted alias
instead demonstrates an actual ambiguity. This is a deterministic
sensitivity table conditional on the word and source sample, not a
significance test or revision to the primary grade.

### Follow-up — Count legal late edits after a unique opening

Fixed 2026-12-05T00:37:34Z after the phase audit. Its late control
`late_06` passes full replay at the planted split tuple. For the
16 common and 16 split plants, require the independent phase census
to have certified exactly one unrestricted tuple at 16 cells in
each body, with the same tuple also complete at full length. A
mutation confined to cells 17 and later cannot admit any other
tuple in this menu, since its 16-cell prefix is unchanged.

Independently enumerate every one-body transposition of two different
labels in the final 12 cells, and every such transposition among
one-based cells 17–28. Keep only swaps that preserve the histogram
and no-double rule. Include all nine bodies one at a time. At the
proved unique tuple, check all candidates by a full compiled position
decode and an independent physical deck pull. Replay every complete
changed body and the nine-body baseline. For accepted edits compare
the plaintext changes and the remaining suffix length. The exact
control count is conditional on these windows and one swap, and cannot
change the phase or primary grade. Budget 60 CPU seconds per packet
per route and mark any unprocessed edits UNKNOWN. No p-values or
readability selector.

### Follow-up — Certify minimum warmup contradictions

Fixed 2026-12-05T00:37:34Z, before running a conflict census. Use the
16 common and 16 split primary plants. For each packet consider the
36 first-four constraints, keeping the first natural-order occurrence
of each repeated `(glyph, clock)` as its representative. Enumerate all
subsets of the resulting at-most-12 constraints. At origin zero and
at all 83 origins, find the smallest subset whose bank tests exclude
every inherited G5 naming and origin in scope. Count all subsets of
that size and list the union of affected families and the occupied
clocks. If the full conjunction has a witness, report no contradiction
and give one exact key/phase. Use one witness per single deletion of
the first minimum subset to demonstrate its irreducibility. Also
measure whether deleting each whole family restores a common-phase
witness, since an empty conjunction alone need not isolate a unique
family. Match masks and minimum subset sets with a second route that
uses the deck value at reader-advanced positions. Charge 60 process
CPU seconds per packet per route, cap as UNKNOWN. These are exact
warmup certificates, with no claims about later legality or the Eyes.

### Follow-up — Distinguish a reset change from a naming change

Fixed 2026-12-05T00:40:57Z. A family with a different G5 naming can
produce the same kind of local success that motivated the reset
ablation. Use 16 fresh nonoverlapping book draws (329510–329525,
naming sample seed 329500), excluding the primary and phase-sweep
source windows. For each main naming choose the distinct G5 naming
with the smallest Hamming distance between their phase-zero decks.
Break ties by inherited menu order. Generate three matched wires per
source and base naming. Keep the common reference. On one wire rotate
family `i mod 3` by one site under the same name. On the other wire
keep phase zero and change only that family's name to the nearest
alternative. Keep the update word supplied to every arm.

At horizons `4,8,12,16,24,32,64,full`, join all 718 × 83 local
candidate pairs under three laws. All families may share a name and
phase, exactly one family may use a different phase with the name
shared, or exactly one family may use a different name with the phase
shared. For the latter two, the unaffected families must share the
other component. The common truth, phase truth, and nearest-name
truth must each replay in the correct arm. Count crossed witnesses
before and after full replay. Report any exact alias under another law.
Audit name and phase joins and verified text against the independent
pull decoder. Each route keeps the phase census's 60 CPU seconds per
packet. This tests a specific reset confound and does not change any
earlier grade.

### Follow-up — Determine which contradictions depend on the G5 menu

Fixed 2026-12-05T00:43:05Z after the minimum-subset census. In the
first four emissions, an arbitrary shared bijection for initial
labels is legal precisely when each observed label can be assigned a
distinct initial site from the intersection of its allowed reader-site
translates. This is the step 951 warmup invariant. A global phase can
be absorbed into the unrestricted initial bijection. Test it on the
48 primary packets and all completed sensitivity counterfactuals.
Check feasible cases by a literal 83-card deck, and blocked cases by
a Hall subset of observed labels whose union of allowed sites is
smaller than the subset. Independently rebuild the allowed sets via
advancing a test card through the four warmup positions. For main
split packets also retest after dropping each family. Count exact
warmup failures that survive widening the naming menu, separating a
single incompatible label from multi-label matching conflicts. An
arbitrary warmup witness certifies only four cells per body and gives
no full-decode or recovery credit. Use 60 CPU seconds per packet for
the census and verification.

### Follow-up — Hide which three bodies share the changed reset

Fixed 2026-12-05T00:46:54Z. Reuse the sealed 64 all-phase inputs. Keep
the single G5 map and two-phase law, but enumerate all 84 three-body
subsets instead of the three supplied families. At each earlier phase
horizon require the selected three bodies to share one phase, the
other six to share a different phase, and every body to reach that
horizon. Count feasible subsets, and count common-phase settings in
the same scope. The true subset is recoverable only if it is the sole
one after full replay and no common-phase setting remains. Verify
every accepted body-phase prefix with an independent physical deck
and replay every complete tuple. The 60 CPU-second per-packet caps
per route and UNKNOWN rule stay in force. This test measures reliance
on knowing the opening families, without changing primary screening.

## What was run

`protocol.py` rebuilt the G5 menu from 729 raw descriptions. Three
affine descriptions and eight duplicate descriptions left 718 maps.
The primary scan traversed 103,392 map-origin rows across 48 packets
and both arms. The update word had six A27 symbols and was supplied
throughout. With the stable column order fixed by that word, `search.cpp`
used the inherited T1 update tables and tracked card positions.
`audit.py` used the step 951 Python model to pull physical decks and
checked the old engine's original warmup and search on the reduced menu.
The full primary census charged 1.721 CPU seconds for the common arm,
2.397 for the separate arm and 18.477 for the independent audit.
[Primary protocol](../../results/work/W329/primary_protocol.json) ·
[Menu aliases](../../results/work/W329/menu.json) ·
[Primary seal](../../results/work/W329/primary_seal.json)

| Follow-up | Entry point under `scripts/work/W329/` | Exact menu and sample | Process CPU seconds, primary / audit |
| --- | --- | --- | ---: |
| Free phase and late nulls | `phases.py` | 64 packets × 59,594 map-phase pairs | 31.02 / 32.18 |
| Every one-family reset | `sweep.py`, `sweep.cpp` | 16 fresh sources × 3 choices of family × 82 shifts, 718 names × 2 origins per shift | 97.37 / 167.60 |
| Interior and terminal swaps | `terminal.py` | 32 paired wires, nine bodies, all eligible pairs in each of two 12-cell windows | 19.24 / 31.48 |
| Minimum warmup contradictions | `conflicts.py` | 32 plants, all constraint subsets at origin zero and over all phases | 4.33 / 40.95 |
| Competing branch naming | `naming_controls.py` | 48 fresh packets × 59,594 map-phase pairs, three join laws | 23.70 / 30.96 |
| Arbitrary naming at warmup | `hall.py` | 48 primary packets plus 3,936 sweep cases, with literal deck or Hall witnesses | 6.33 including verification |
| Hidden three-body partition | `regroup.py` | 64 packets × 59,594 map-phase pairs, all 84 three-body subsets | 21.51 / 25.95 |

The primary command sequence was `protocol.py freeze`, `audit.py reduced`,
`protocol.py prepare`, `run.py scan`, `audit.py primary`, then `run.py grade`,
using `python3 -B` from the repository root. The phase, sweep and competing
naming scripts use `freeze`, `prepare`, `scan`, `audit`, `grade` in order.
The conflict, terminal and regroup scripts use those stages without
`prepare`. The Hall check uses `freeze`, `run`. Both C++ files were built
with `c++ -O3 -std=c++17 -dynamiclib`, outputting `search.dylib` and
`sweep.dylib` under `generated/work_W329/` with a task-local compiler
temporary directory. `closeout.py` checks the pinned inputs, archives
the frozen note versions and records the generated file hashes and sizes.
Runtime values exclude compiler setup and most file preparation. The
execution used at most two heavy processes. [Frozen note versions](../../results/work/W329/frozen_note.json) ·
[Generated manifest](../../results/work/W329/generated_manifest.json)

## Results

### Primary fixed-origin comparison

| Wires | Packets with a common warmup survivor | Common full witnesses | Separate full witnesses with differing origins | Exact planted tuples retained |
| --- | ---: | ---: | ---: | ---: |
| Common | 16/16 | 16 | 0 | 16/16 |
| Split | 0/16 | 0 | 16 | 16/16 |
| Histogram-preserving shuffle | 0/16 | 0 | 0 | — |

The 16 common plants each had one common warmup survivor. The split
packets with no joint warmup survivor all gave zero in the inherited
trace and the unchanged-filter comparator. The unrestricted true
common horizon was one cell in nine split packets and two cells in
seven. The per-body maxima are a different quantity. At the same
origin zero, family-local filtering recovered the full lengths on all
96 unchanged bodies and depths 4–8 on all 48 disturbed bodies, exactly
matching their unrestricted body maxima. Thus all 144 body gains in
this comparison came from relaxing the filter alone, and zero came
from changing body order. Allowing the second origin then restored all
48 disturbed bodies at full depth, a gain of 98–136 cells over the
unchanged-filter comparator and 90–132 over the unrestricted
origin-zero body maxima. The three-cell requirement held in 16/16
packets. No shuffled control had a family warmup survivor at either
origin. Its unrestricted origin-zero body depths ranged from 2 to 10.

The disturbed bodies at origin zero produced just 54 unanimous
positions when conditioned on the local four-cell filter and on
reaching the position. Fifty-one disagreed with the planted text.
With both origins and the common-name join, 5,440 of the 5,452
disturbed-body positions were unanimous and correct. Twelve remained
ambiguous in that conditional prefix table. The unique full replay
resolved them all. These counts keep finite-menu prefix agreement
separate from complete re-encryption. [Per-body depths, prefix counts and witnesses](../../results/work/W329/primary_results.json) ·
[Summary and true common horizons](../../results/work/W329/primary_summary.json)

The transition audit matched 2,241 T1 positions. On four reduced
packets it matched 864 per-map/body depths and 35,280 old-route bank
checks, including the last-body fault test. The naming-direction
fault also changed the known answer. The full independent pull audit
matched all 620,352 per-map/body depth and warmup dispositions, all
336,857 returned prefix cells, 2,592 body summaries and 32,864
re-encrypted full-body cells. No primary or audit cap fired.
[Reduced audit](../../results/work/W329/reduced_audit.json) ·
[Full audit](../../results/work/W329/primary_audit.json)

### Free phase, late edits and hidden membership

The 718 phase-zero decks occupy 718 different rotation classes, so
the 718 × 83 menu consists of 59,594 distinct physical reset decks.
The all-phase audit matched 102,537 family-local name/phase prefixes.
All 16 common packets retained their exact shared tuple. All 16 split
packets retained their exact tuple and uniquely localized the disturbed
family by cell 8 when membership was supplied. The maximum shared
horizon was two cells in nine split packets and three cells in seven.
Neither the split wires nor either null collection had a complete
shared witness. At horizon 64 all 16 late nulls still had an exact
split prefix. One, `late_06`, retained a complete split witness. The
all-phase follow-up therefore misses its separate late-null requirement.
[All-phase results](../../results/work/W329/phase_results.json)

Hiding which three bodies shared the shifted phase still left the
correct subset unique by cell 8 and at full length in all 16 split
plants. Common plants admitted 21–84 competing subsets at cell 4,
and zero by cell 24, while their shared witnesses remained exact. The
same single late-null witness survived. Releasing membership thus
changes short-depth counts while preserving the full primary split
classification on these wires. [All 84 partitions](../../results/work/W329/regroup_results.json)

I read the full nine-body `late_06` witness. The E1 swap at zero-based
cells 92 and 95 changed five decoded letters and left the other eight
bodies exact. The E1 ending changed from `wanders o e` to `wandecg czr`.
This is a synthetic near-copy with a corrupted tail. At the unique
16-cell tuple the exhaustive swap check found 1,317 of 9,123 terminal
edits legal and zero of 8,984 interior edits legal per paired wire.
Every accepted terminal edit changed 2–11 plaintext cells. The
common and split swap dispositions matched trial for trial across all
16 pairs, so the two totals describe the same 16 sources. A reset
rotation renames the physical cards within a body, which commutes
with a transposition of ciphertext positions. The same label
renaming commutes with T1's label-independent state updates.
[Swap census](../../results/work/W329/terminal_results.json)

### Full reset sweep and minimum contradictions

The 3,936 split sweeps all had their exact planted two-origin witness
and no full common witness or extra two-origin witness. In 491 cases
the planted G5 name passed the origin-zero warmup. These cases had
maximum shared depths of 4–18, including 389 reaching past cell 4.
The old body order masked still more depth on 984 disturbed and 1,796
unchanged bodies in that stratum. Relaxing the shared filter alone
raised the exact same-origin maxima on 513 disturbed bodies and zero
unchanged bodies there. In the 3,445 nontransparent cases an alternate
G5 name passed the joint warmup just 24 times. The independent physical
route matched every warmup mask, depth and full witness in the sweep.
[Sensitivity tables](../../results/work/W329/sweep_results.json)

At origin zero the sizes of the smallest warmup contradictions were
2, 4 and 5 constraints in 2, 7 and 7 split packets. Over all phases
the respective sizes were 2, 7 and 8 in 2, 11 and 3 packets. Both
routes checked 120,832 subsets at each origin scope. Removing the
disturbed family restored a warmup witness in every split packet.
Removing an undisturbed family never did so at origin zero and did
so in 27 of 32 deletions over unrestricted phases. Thus warmup
failure can localize the disturbed family under a known reference
phase while leaving multiple possible deletions under a free phase.
[Minimum constraint census](../../results/work/W329/conflicts_results.json)

An unrestricted initial bijection admitted a common warmup on all
16 common plants and on 14 of 16 split plants. The two remaining
split packets had one repeated glyph observed at consecutive clocks
in different families. No initial reader site can serve both
occurrences since the reader bank has no adjacent sites. Those two
contradictions therefore survive every output naming. Across the
reset sweep, G5 admitted origin-zero warmup on 515 cases. The
unrestricted initial bijection admitted 2,609 additional cases, while
812 still had a single incompatible label. No multi-label Hall
obstruction was needed for these wires. All 16 primary shuffled
controls still failed. These are exact first-four placement claims.
[Arbitrary naming certificates](../../results/work/W329/hall_results.json)

### Phase changes versus naming changes

The nearest distinct phase-zero G5 naming differed in 50–53 deck
sites for these 16 fresh base names. Each of the 48 new packets had
its sole expected full witness, with zero crossed witnesses. At cell
4 the changed-name controls admitted 42 shared settings and 2,283
phase-only settings across the cohort. At cell 8 both totals were
zero. This is a distinction within the finite G5 naming menu. A
separate unrestricted naming can always absorb the effect of rotating
a family's ordered deck, so local full legality without a common-name
join cannot distinguish those two mechanisms.
[Competing naming and phase results](../../results/work/W329/naming_results.json)

## Limits

All results condition on T1, the supplied six-symbol word, the frozen
G5 menu, and English Kalevala sources with copied 12-cell openings.
Only the arbitrary-naming check relaxes G5, and it stops before the
delayed action can affect an emission. The shared warmup is a valid
necessary condition for a common reset. Its removal can reveal depth
on separate bodies without making the joint reset hypothesis viable.
The historical step 951 depth numbers use an unknown word and the
actual Eye data, neither of which was tested here. The legal late
null shows the limit of exact syntactic replay as a source check.
No readable Eye output was produced or sought, and exact synthetic
recovery earns no owner-gate credit. The completed finite censuses
cover all warmup, reset-phase and family-placement alternatives in
this protocol. Further work needs a changed word or source design.

## Next

- Freeze a second supplied T1 word with a different stable-column
  order and repeat the one-site and warmup-transparent comparisons.
  Estimated 60 minutes.

WORK_SUMMARY id=W329 verdict=TOOL readable=no gate=none eye_data=no minutes=30
