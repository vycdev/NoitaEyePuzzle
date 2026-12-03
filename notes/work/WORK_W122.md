# W122 — Propagate affine insertion constraints across shared openings (Codex worker, GPT-6.2 Sol, 2026-12-03 15:24:02–16:01:55 UTC)

## Result

The exact common-deck filter qualified on eight synthetic Kalevala packets. Every planted schedule survived, with only one to three representatives per packet, and both prescribed wrong-crib controls were rejected in all eight.

Sharing the deck made the largest difference early in the openings. The next eight ciphertext tokens yielded 200 correct consensus predictions out of 576 possible cells.

Closer wrong cribs can still fit. Every deep-test packet admitted a wrong one-token crib, and the fresh nine-token screen failed its typo control.

Applicability to the Eye Messages and unknown-plaintext recovery remains unknown. The Eye inputs stayed unopened.

## Test as fixed before running

Fixed at 2026-12-03 15:26:22 UTC. Inputs are the two local Kalevala editions
PG5186 and PG7000, the W122 brief, the published opening-tree dimensions,
the affine insertion preflight and its two referenced Python implementations.
Entry 67 stopped before its action-menu scan after supplied-action projection
gave 0/4 useful controls. Entry 72 compared original-slot traces with a single
body for a different action family. Here the new test shares both map directions
across bodies and measures exact rejection and narrowing of the affine schedule
menu. All nine bodies in this work are synthetic.

Use the historical EN27 and FI30 orderings, 83 distinct cards and one shared
physical deck freshly shuffled per packet. At plaintext index p, emit and
remove rank (a*p+b) mod 83 and insert the card at fixed zero-based depth k.
Require k outside the full rank palette. The span filter requires both
endpoints for interior k, rank 82 for k=0 and rank 0 for k=82. Use a=1..41 as
the representatives of physical reversal. Count both representatives and
logical schedules. There is no metadata read or action before the first body
token and all bodies reset to the same deck.

Use four EN27 seeds 122010–122013 and four FI30 seeds 122020–122023, each
with independent source, deck, schedule and control streams derived from the
seed. Choose the schedule uniformly over the legal representatives before
sampling text. Use lengths 98,102,117,101,136,123,118,119,113. NFC-uppercase
each book's verse region, remove runo/rune headings and map other characters to
collapsed spaces. Sample the published-style nested start tree in natural
body order. All share 2 tokens. E1/W1/E2 continue together to 24.
W2/E3/W3/E4/W4/E5 continue together to 5, E3/E4/W4/E5 to 9, and E4/W4/E5 to 20.
Use natural book substrings for each edge and distinct fork tokens, matching
the longest available context from the preceding two characters, then one,
then none. The root starts at a word boundary. Supply exactly 24 known
tokens per body. The text sampler accepts the first of at most 128 draws
with an eligible class swap as defined below. Do not select on any cipher
screen result, actual number of emitted labels or held-out accuracy.

Use the same cipher packet in three arms. The truth uses its 24-token cribs.
The alternate natural tails control keeps the shared internal prefixes and
fork tokens and replaces each nonempty terminal crib tail with a distinct book
substring of the same length, matching the same longest available context.
The repeated-class control chooses a single body and exchanges two repeated
classes throughout its 24-token opening. Each class occurs at least twice and
only after that body's first unshared token, so the exchange preserves the
opening tree, the first-letter frequency, and the edited body's equality
pattern. Choose uniformly over all eligible body/class-pair triples. Keep the
first eligible source draw even if the wrong crib is hard to distinguish.

Track original-slot IDs only in the menu scan. A repeated slot must request
the same glyph, and a repeated glyph must request the same slot. Reject at
the first inconsistent pair in natural body/cell order, store its two
coordinates and which direction failed, and retain every survivor with its
partial bindings. An independent literal remove/insert replay must validate
each recorded conflict or survivor binding and recheck the complete survivor
sets. A tiny complete-key enumeration must agree including suffix checks and
both rejection directions. The toy uses 24 seeds 122000–122023, a five-card
deck, three readers and three bodies sharing two of four crib cells. Enumerate
all 120 initial decks for each legal representative under the truth and two
letter-edit controls, and check every projected token against each crib-fitting
complete key. For the main menu use one process, with a combined
1,200 CPU-second ceiling for the enumeration and its independent replay.
A cap leaves affected results UNKNOWN.

Seal the survivor sets and partial bindings before prediction. Open only
withheld ciphertext cells 25–32, replay each survivor from its crib state, and
emit a token only when the glyph is already bound to a slot and that slot's
current rank is in the palette. A survivor abstains from the first blocked
cell through the end of that body. A cell gets a consensus prediction only if
every sealed survivor gives the same concrete token. Seal these predictions
before opening the planted continuation and score coverage and correctness
separately. Empty survivor sets give no predictions. Leave unknown deck
slots unassigned throughout the full-size scan and projection.

Qualification is fixed as all eight true schedules surviving, at least
six plants retaining at most 1% of their legal menu, and no more than one
packet with a survivor in either wrong-crib arm. This is a supplied-opening
component check. Held-out coverage is descriptive and independent of that
threshold.

## What was run

Run with Python 3.9.6 on PATH and its standard library. The main entry point
uses the historical menu and physical encryptor, and the W122 slot-only
implementation has a separate literal oracle. The source and code pins and
the SHA-256 of the fixed test are in the primary receipt. All bulk output is
under `generated/work_W122/`. The solver opened only the prefix packet
before sealing the schedule results, and the predictor opened only the
prefix and next ciphertext before sealing its predictions. This is
procedural withholding within a shared workspace.

Run the following from the repository root in order, with
`python3 -B scripts/work/W122/` as the command prefix for each path.
The stages create new outputs and refuse to overwrite their seals.

| Stage | Script and arguments | CPU seconds |
| --- | --- | ---: |
| Primary | `run.py prepare`, `run.py scan`, `run.py predict`, `run.py score` | 38.59 for menu scan and replay |
| Shared deck attribution | `attribution.py` | 187.90 |
| Close edits | `near_edit.py` | 86.17 |
| Forced continuation | `continuation.py prepare`, `continuation.py predict`, `continuation.py score` | 0.79 for prediction and audit |
| Surviving wrong cribs | `wrong_extension.py glyph`, `wrong_extension.py revealed` | 24.74 |
| Minimum crib evidence | `minimum_prefix.py` | 129.26 |
| Fresh short crib | `short_crib.py prepare`, `short_crib.py scan`, `short_crib.py score` | 286.52 for preparation and scan |
| Constant-letter probes | `probes.py` | 67.84 |
| Held-out ambiguity | `hold_ambiguity.py` | 13.53 |
| Natural-tail library | `natural_library.py` | 21.60 |
| Used-letter aliases | `active_alphabet.py` | 5.61 |

These stages account for 862.56 measured CPU seconds on the menus and
associated checks. All menus finished within the 1,200-second aggregate
cap. The eleven compact receipts total 159,430 bytes. The fixed protocol,
code, source and primary bulk hashes verified. The report, scripts and
receipts are ready for the job's commit step.

### Follow-up 1 — What the shared deck adds

Fixed at 2026-12-03 15:33:02 UTC after the primary result. Reuse its sealed
menus and the same three arm inputs. At depths 2, 5, 9, 20 and 24, count
representatives fitting each body under an independent deck and one common
schedule, then count the subset fitting a single reset deck. Count which
actual wrong-arm rejects require the shared map at 24. For the true arms,
enumerate all 511 nonempty body subsets at 24 and record the smallest subsets
that reach the full nine-body survivor count. Report these as diagnostics for
this cohort.

Add a structure-matched reset control per packet. Independently permute the
glyph names in each body, fixing every glyph through the first token after
its deepest shared start. This fixes all opening forks and preserves every
body's glyph equality pattern. Use stream role `split-reset:<body index>`.
The planted schedule must fit the nine independent decks. The common reset
is discriminating on this control if at most one of eight relabeled packets
has any common-deck survivor. Independently verify all final common survivor
sets, all body-subset frontier candidates used downstream and the depth
profile on 32 seeded candidate samples per arm. The follow-up has a 300 CPU
second cap, counted separately within the 1,200-second aggregate menu budget.

### Follow-up 2 — How close can a wrong crib be?

Fixed at 2026-12-03 15:36:15 UTC. Reuse the primary eight as a diagnostic
cohort. For a fresh, range-matched cohort take the first four EN27 seeds in
122100–122227 and first four FI30 seeds in 122300–122427 whose full synthetic
wire uses all 83 labels. Keep the primary source and key generator, with
range as the only added selection rule. Build their exact 24-token
single-body omission frontiers before evaluating the wrong openings.

Exhaust three edit menus in each cohort. In a single body and strictly after
its deepest fork token, try every single-token substitution, every exchange
of two different tokens, and every eligible two-class exchange from the
primary rule. The two-position exchange preserves the individual crib's
literal histogram. Count distinct edited cribs per edit family, how many
retain any legal schedule, how many retain the true schedule, and how
results vary by final changed position. Judge robustness for a family by
at most one of eight packets admitting any wrong variant, in each cohort.
Do not use these results to change the primary qualification.

Only schedules fitting the other eight unchanged openings can survive.
Recheck every evaluated conflict and witness by physical replay. As a second
route, transport the original slot trace through the relative permutation
formed by each changed remove/insert action. Between edits both traces
apply the same sequence of positional moves, so that permutation stays
fixed. At the final crib cell, also check the exact true-schedule condition:
once the other 215 events have been bound, a different rank can emit the
same glyph iff the target is unbound and the glyph is unbound. Record the
reproducible partial binding for the first surviving case in each nonempty
family per cohort. Cap this follow-up at 300 CPU seconds within the same
aggregate budget.

### Follow-up 3 — Forced continuation without a deck guess

Fixed at 2026-12-03 15:38:27 UTC. Use only the 24 crib cells and the next
eight ciphertext cells from the primary and range-matched cohorts. Replay
the sealed true-arm schedules, and let every body advance while its next
glyph's original slot is already bound. At each stalled body, its next
glyph may occupy only unused initial slots that now fall on legal read
ranks. Intersect these domains where a glyph is stalled in more than one
body. Require an injective assignment among the stalled glyphs and bind
only glyphs whose supported domain is a singleton. Repeat to a fixed point.
Every emitted token must then be supported by all prefix schedules left
consistent with these necessary constraints and all their remaining deck
completions. This follow-up may reject a prefix schedule on a sound
withheld-ciphertext contradiction. Keep the primary no-discard forecast
unchanged.

Compare crib-only projection, forcing independently per body with the
common prefix bindings supplied, and joint forcing with shared new
bindings. Both forcing arms must have zero incorrect forecasts and retain
all planted schedules. Count a material joint gain only if joint forcing
adds at least 10 percentage points over crib-only coverage in each
cohort. Compute support by Hall-tight subsets and independently by
edge-conditioned matching. Recheck all resulting tapes with literal
remove/insert and the true decks after sealing predictions, and check
the logical rule by enumerating complete five-card keys. Cap at 120 CPU
seconds.

### Follow-up 4 — Can the next cells refute the closest wrong openings?

Fixed at 2026-12-03 15:42:24 UTC. Independently rebuild the full schedule
frontiers for removing each editable body in both cohorts by literal
remove/insert scanning. Require exact agreement with Follow-up 2's
per-packet counts of surviving crib variants and schedules. For each
variant surviving at 24, apply the joint head rule to the next eight
ciphertext cells, with no supplied letters. The held-out filter resolves
the close-crib ambiguity only if it rejects every wrong variant. Record
the number of packets and variants remaining in each edit family.

On exactly the same variants, separately supply the planted continuation
as an oracle through 32, 40, 64 and all original body cells. A surviving
oracle setting is an exact ciphertext-equivalence witness within that
horizon. Require agreement of the physical remove/insert replay and
the relative-permutation replay. Verify all implied bindings by literal
re-encryption. Keep unused deck slots unknown. Seal the glyph-only
verdicts before scoring the oracle arm. Use a 330 CPU-second cap across
both phases and count it within the aggregate menu budget.

### Follow-up 5 — Minimum distinct crib evidence

Fixed at 2026-12-03 15:45:57 UTC. On the true cribs in both cohorts, find
the smallest number of distinct opening-tree cells whose prefixes retain
exactly the full 24-per-body survivor set. Count a shared cell once.
Selecting a node requires every preceding node on that branch. Use all
allowed prefix lengths 0–24, including empty bodies, with no change to
the action menu. This is retrospective evidence attribution. It gives
an existence bound on synthetic crib supply, independent of whether the
best shape could be chosen in advance.

For each schedule compare all pairs of distinct opening nodes: a
certificate pair has equal slots and different glyphs, or different
slots and equal glyphs. A mandatory rejected schedule must lose on at
least one such pair. The least-cost certificate closure of each
rejected schedule supplies a lower bound. Branch on every undominated
closure for one remaining rejected schedule at a time, checking all
lower budgets. Validate returned witnesses with a complete literal
schedule pass and test exact minima on exhaustive small prefix trees.
Report bounds if search caps. The menu work plus search has a 360 CPU
second cap, with at most ten CPU seconds for optimization per packet
after building the certificate masks.

### Follow-up 6 — Confirm a shorter fixed crib in fresh packets

Fixed at 2026-12-03 15:48:56 UTC. To distinguish an advance rule from
retrospective selection, take 16 fresh range-matched packets per language
from the first qualifying seeds in EN27 123000–123255 and FI30
123300–123555. Fit the shared reset to the first nine tokens per body,
which supply exactly 24 distinct opening-tree nodes. Compare the same
schedule menu with separate decks under those same nine-token cribs,
and with the first 24 tokens of E1 alone as an equal-size crib.

Use two wrong nine-token controls that preserve the opening topology.
For each depth-nine group, retain its fork token and resample the
remainder from the book as in the original alternate control. For the
closer arm, change the ninth token of one uniformly chosen group to a
uniformly chosen different inventory token and apply it to the whole
group. Use the independent seed roles `short-natural` and `short-typo`.
Shortening passes only if all 32 planted schedules survive, at least
28/32 retain at most 1% of the menu, and no more than 4/32 in either
wrong arm admit a survivor. Verify every decision by literal replay.
The cap is 350 CPU seconds, including the matched preparations.

### Follow-up 7 — Are the remaining schedules genuine aliases?

Fixed at 2026-12-03 15:51:17 UTC. For the primary packets with multiple
survivors, test them with all true crib prefixes through 25, 32, 40, 64
and full body lengths, using independent literal and slot-pattern replay.
Separately test theoretical separability with chosen constant-letter
synthetic probes. On a common reset deck a repeated read at rank r
cycles across the interval between r and k, inclusive. The cycle length
gives its distance from k. Two such intervals share only the pivot when
their readers lie on opposite sides, so the first two inventory symbols
give the two signed offsets up to reversal. Canonicalizing a fixes its
orientation and determines a and (b−k) mod 83. The span rule leaves a
finite set of possible depth cuts. Periods of further constant-letter
probes distinguish cuts and can bisect the remaining set.

Require every legal EN27 and FI30 representative to reconstruct by
these probes, independently measuring each used cycle with physical
remove/insert replay and checking the analytic periods. Check all
complete five-card toy decks as well. This is a chosen-plaintext
identifiability check for this exact menu. It carries no recovery-gate
or natural continuation credit. Use at most 120 CPU seconds and keep
the combined menu work within 1,200 CPU seconds.

### Follow-up 8 — A logical limit on the next eight tokens

Fixed at 2026-12-03 15:53:42 UTC. In the 16 primary and range-matched
packets, keep the planted schedule and all true cribs. Supply every
other continuation token as an oracle while trying every other
inventory symbol at each of the 72 withheld cells in turn. First
check compatibility through 32 and then replay all body cells for
the alternatives that pass. Count distinct ambiguous cells as well
as alternatives, and require no ambiguity at a cell certified by the
crib-only projection. A positive is a partial binding that literally
replays the observed horizon without guessing an unused slot. A
negative leaves multi-token changes and other schedules open.
Compare the relative-permutation replay and literal physical replay
for every check. Cap at 120 CPU seconds.

### Follow-up 9 — Search the matched natural-tail library

Fixed at 2026-12-03 15:55:51 UTC. The main alternate arm changed several
tails at once. In both eight-packet cohorts, keep eight full true cribs
and keep the ninth crib through its deepest fork token. For every
body with remaining crib cells, exhaust the distinct wrong tails of
the required length from its own Kalevala edition at the longest
available two-, one- or zero-token matching context. Count corpus
offsets separately from distinct tails. Require the exact omission
frontier from independent literal replay, preserving the fork and
first-letter frequency. Only the single body's still-private tail can
change. A local natural-tail screen is robust if at least seven packets
per cohort reject their entire libraries.

Share rank trajectories along identical library prefixes, using the
common-deck bindings from the other eight bodies and the fixed stub.
A first inconsistent edge rejects all of its descendants. Verify
each such edge and every accepted leaf by direct physical replay.
For accepted tails report edit distances and the number of schedules.
Keep this result separate from the primary randomized alternate arm.
Use at most 210 CPU seconds.

### Follow-up 10 — Identify aliases on the letters the source actually uses

Fixed at 2026-12-03 15:58:17 UTC after the chosen-probe result showed four
alternate schedules fitting all natural tokens of two packets. For each
of the 16 packets scan the same legal menu for schedules with the same
vector of signed offsets r_p−k on its used letters, up to simultaneous
sign reversal. This is the exact universal chosen-word equivalence
condition on that subalphabet. The cycle probes from Follow-up 7 give
necessity. Sufficiency follows because mapping coordinates by their
signed displacement from the pivot, or reversing that mapping,
conjugates every remove/insert move on the accessible interval.

Check whether this condition explains every nonplanted schedule that
survived full known text. Transform only the accessible interval of the
physical deck, leave inert positions unspecified, and replay the nine
bodies plus 32 seeded mixed words per equivalent schedule. Require
coverage of all 83 glyphs to imply a trivial representative class under
this criterion, and distinguish that conclusion from finite-input
schedule matching. Cap at 60 CPU seconds.

## Results

### Primary qualification

The EN27 menu has 21,168 representatives and the FI30 menu has 24,645.
The corresponding logical counts are 42,336 and 49,290. The exact menu
scan and literal replay agreed on all 549,756 case–arm–representative
decisions, including both directions of all 549,744 rejected settings.
The eight true keys replayed all 8,216 body tokens in both physical
orientations. The five-card oracle checked 103,680 complete-key trials
and 271 projected cells against matching toy keys. [Primary receipt](../../results/work/W122/primary.json)

| Seed | Inventory | True representatives | Alternate tails | Class swap | Correct next-eight predictions |
| --- | --- | ---: | ---: | ---: | ---: |
| 122010 | EN27 | 1 | 0 | 0 | 40/72 |
| 122011 | EN27 | 1 | 0 | 0 | 21/72 |
| 122012 | EN27 | 1 | 0 | 0 | 24/72 |
| 122013 | EN27 | 1 | 0 | 0 | 24/72 |
| 122020 | FI30 | 3 | 0 | 0 | 22/72 |
| 122021 | FI30 | 1 | 0 | 0 | 24/72 |
| 122022 | FI30 | 1 | 0 | 0 | 22/72 |
| 122023 | FI30 | 3 | 0 | 0 | 23/72 |

All eight planted schedules survived and all eight true arms were at or
below 1%. Both wrong-crib arms had survivors in 0/8 packets. The fixed
qualification passed. The alternate natural tails changed 49–55 supplied
cells and the selected two-class exchanges changed 4–6. The synthetic
continuation projections were read and scored cell by cell, with every
blank preserved. No output was selected as recovered readable text.

### Depth and attribution

At depth nine, the shared-deck test kept 1–95 schedules (median 29).
Requiring one schedule with independently chosen decks kept 3–11,992
(median 11,367). At depth 24, sharing the deck removed one additional
true-arm candidate in one packet. It also rejected the class-swap arm
in two packets where separate decks could fit it. Every glyph-per-body
reset control fit the true schedule with separate decks, and none fit
with a shared deck. Five packets reached their final counts using one
body's 24 tokens, and the other three could do so with two.
[Attribution receipt](../../results/work/W122/attribution.json)

Across the 16 primary and range-matched packets, the exact optimum
used 9–30 distinct prefix cells out of 107. These are minima for
retaining the entire 24-token survivor set. Complete literal replay
confirmed each witness, and 696 exhaustive small-tree prefix subsets
agreed with the optimizer. In the 32-packet fresh check, the fixed
nine-token plan met the narrowing requirement in 29/32 packets.
At equal crib size, it narrowed more than E1 alone in 16, less in 13
and tied in 3. All 32 schedules survived. The natural-tail arm retained
none and the one-node typo arm retained candidates in 14/32, so the
fixed short-crib rule failed. [Minimum prefixes](../../results/work/W122/minimum_prefix.json),
[fresh short-crib receipt](../../results/work/W122/short_crib.json)

### Wrong cribs and the withheld cells

| Wrong crib family | Primary viable / tested | Range-matched viable / tested | Packets with a viable variant |
| --- | ---: | ---: | ---: |
| One substitution | 262/12,980 | 438/12,980 | 8/8 and 8/8 |
| Exchange two cell positions | 13/3,040 | 22/3,013 | 6/8 and 6/8 |
| Exchange two repeated classes | 0/48 | 0/62 | 0/8 and 0/8 |

The corpus library extended the alternate-arm test to 320,498 distinct
wrong local tails. Sixty-seven survived, in 4/8 primary and 6/8
range-matched packets. Every survivor differed in only one or two tokens.
Literal replay verified 5,694 rejected trie edges, whose descendants
inherit the same conflicts, and all 77 surviving tail–schedule settings.
[Near-edit receipt](../../results/work/W122/near_edit.json),
[natural-tail library](../../results/work/W122/natural_library.json)

The eight new ciphertext tokens left 437 of the 700 viable single edits
and 18 of 35 viable position exchanges unresolved by joint propagation.
Supplying the actual continuation through cell 32 still gave exact
alternative bindings for 108 single edits and 5 exchanges. Through
cell 64 only seven single edits survived. With all synthetic body
tokens supplied, none of these wrong openings survived while keeping
the remaining text fixed. [Wrong continuation receipt](../../results/work/W122/wrong_extension.json)

The crib-only forecast got 200/576 and 174/576 in the two cohorts,
with zero errors. Joint forcing stayed at 200 and rose to 177 in the
range-matched cohort, missing the fixed material-gain rule. The Hall
support implementation agreed with 4,096 exhaustive domain matrices
and the complete-key harness. Separately, among 31,680 possible single
changes at withheld positions under the true schedules, exact bindings
proved that 32 primary and 45 range-matched cells could differ even with
every other token through 32 fixed. None of those alterations survived
the full known remainder. [Continuation receipt](../../results/work/W122/continuation.json),
[held-out ambiguity](../../results/work/W122/hold_ambiguity.json)

### Schedule identifiability

Four alternate representatives remained feasible with all body text
supplied in seeds 122020 and 122023. Their offsets from the pivot are
identical to the planted offsets on the letters used in those packets.
Their accessible intervals have 72 and 66 slots. Translating each
interval and leaving its outside positions unassigned reproduced
every body and all mixed-word replay probes. All 11 of the 16 packets
emitting the full 83 labels had trivial representative classes under
this criterion. Over the complete legal rank palettes, physical replay of
two to seven chosen constant-letter probes identified every one of
the 45,813 representatives. These probes are a synthetic identifiability
check with supplied words. [Probe receipt](../../results/work/W122/probes.json),
[active alphabet receipt](../../results/work/W122/active_alphabet.json)

## Limits

The primary success is conditional on exact supplied cribs, an affine
rank palette, one fixed off-palette depth and a common initial deck.
A consistent partial bijection witnesses feasibility of the crib lengths
only. The unobserved slots have 29!–45! possible assignments per
surviving primary setting. Full-range conditioning was applied to the
later cohorts and three of the original eight packets happened to
emit all 83 labels. The natural source is normalized verse stitched
at specified forks. Source priors beyond those two editions remain
unmeasured. Logical ambiguity is evaluated on the specified finite
horizons, with either exactly one altered token or the declared edit
menu. Several simultaneous changes and other cipher families remain
open. No owner recovery gate was run.

The supplied-opening question has a finished filter, exact witness
replay, and bounded failure cases for random, close and natural wrong
cribs. A longer repetition of these menus would leave the main unresolved
dependency untouched. A justified crib source or a new unknown-crib
recovery method would be a different test.

## Next

If a specific crib source is proposed, freeze its entire candidate bank
and test bank-level false survivors on independent prose and structure-matched
nulls before using the filter for selection. Estimated cost 45–60 minutes.

WORK_SUMMARY id=W122 verdict=TOOL readable=no gate=none eye_data=no minutes=38
