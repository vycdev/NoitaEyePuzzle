# Free-naming language beam — step 977, November 3, 2026

**No readable plaintext was recovered. No Eye packet was opened or hashed.**
All **12 rule/alphabet cells are BEAM_WEAK** at the widest tested beam.
The explicit weak-pilot stop ends this main line: **0 owner gates,0 Eye runs**.

Start **2026-11-03T15:55:24+00:00**. Documentation checkpoint **2026-11-03T16:23:54.768689+00:00**:
**28.513 awake minutes /240**,
**18.396 conservatively charged machine minutes /200**;
pilot **15.223 machine minutes /50**.
One serial numerical worker/thread throughout while `joint_long_964_20261103`
reports running. Status was checked at every recorded stage/cell boundary.
No helper is left running after delivery. No new search approaches the 3:15 cutoff.
The maximum checkpoint interval is 160.735 s; there is no unexplained
multi-hour gap and no power/event-log investigation.

## Frozen models and exact decoder

Order-four character models use interpolated smoothing: unigram add 0.1,
then total 10 pseudo-counts from each shorter suffix distribution. Every
conditional distribution normalizes; all stored log probabilities are finite.
English A27 trains on public PG2956 and PG4300; Finnish A30 on PG13745 and PG11967.
The Gutenberg body is lowercased and filtered to 972's exact alphabet; no
plant text, opening menu or answers train the models. MODELS.json pins the
book IDs, raw and normalized hashes and both model binaries **before any
plant decode**. SOURCE_FREEZE.json checks 178 published source/freeze registries
from 958–976, including the differently named 958/968 directories;976 reuses 972.
The four H books 10927/13850/13919/11296 were excluded by ID before training.
A supplementary normalized-hash check against 929's published manifest,
completed during this development pilot, also passes; **no H contents are read,
trained, decoded or scored**. The supplemental timing is not called a pre-pilot
hash audit. Registry hashes and normalizations constrain this disjointness claim.

The C++ core reuses pinned 972 physical ordering and backwards card-path formulas.
It extends plaintext in time-major order across the nine reset bodies, maintains
one global injection from 83 labels to initial card sites, and checks equal hidden
value iff equal ciphertext label. Missing six-letter word's action digits are bound lazily
only where a physical path needs them;972's proved action periods are preserved.
Crib letters are hard predicates at their events. Only completely legal prefix
children enter a beam; there is **no hard language floor**.

Cumulative language log probability ranks prefixes with separate context per
body. Equal-score ties use current parent order, ascending plaintext letter and
972's local-digit DFS order. A streaming frontier stops afterB+1 distinct legal
children because unvisited letter candidates cannot have a better language score.
Exact state-signature deduplication checks full prefixes, partial word commitments
and naming; hashes alone never identify states. Complete leaves bind any unused
word digits and complete the unseen-label permutation legally. Every returned
leaf is physically re-encrypted. Later known crib characters are not prepropagated:
a partial key can be discarded on a score tie before the later opening letters
would have rejected its competitors. This is a material limitation of this beam.

## Controls and setup corrections

**24/24 exact complete key/naming/text-set comparisons** agree with both 972 and
an independent tuple enumeration: **9,216 tuples** in total.
Reduced cases use N11/A3,N13/A4 and actual-alphabetN59/A27,N67/A30,
binary six-digit words and three freely permutable naming sites; remaining
naming sites are fixed. Wide beams are exhaustive on those controls. They do
not exhaust 83! full-size keys. Two additional finite language-on controls preserve
the exact leaf sets and follow an independently computed log-probability order;
replays with and without observational answers have identical selected ordering.

**24/24 original 972 plants retain their true path under legality**, with language
weight zero and all true letters **and true word digits supplied**. This isolates
legality; it is not unknown-key recovery or a beam-width success.
**3/3 injected faults are caught**: non-bijective naming, reversed physical rule
direction and missing body reset. These exercise independent physical leaf
validation and corrupted decoder paths, not claims of exhaustive C++ mutation testing.
No injected fault escapes detection.

SETUP_CORRECTIONS.json preserves an initial reduced fixture whoseN31/A27 reader
sites were adjacent. The beam and independent enumeration agreed on 96 keys;
972 returned 0 because its no-adjacent-output premise rejects that fixture.
The correctedN59/A27 andN67/A30 geometry is set before the pilot, with no core
change. Initial book-ID overlap checks and a wrong-language metadata candidate
were rejected before training those candidates. A pre-control build was replaced
with a bounded-memory streaming implementation; the final production core was
compiled once and remained unchanged through controls, freeze and pilot.
There is no post-answer solver or model tuning.

## Power pilot

The original **24 plants**, two per rule/alphabet, are reused read-only as a
**development** comparison. This is not a fresh or experimenter-blind owner gate.
Original 972 answers grade synthetic results and set observational diagnostic flags;
those flags are excluded from ranking, legality, signatures and comparison.
One-x is 151 letters:24/24/24/5/9/5/20/20/20. Zero-x supplies no letters.
Each width in **{1,024;16,384}** uses an **8 s call cap /20 million expansions**.
The 288 calls comprise **96 true calls,96 structural-null calls and 96 wrong-crib calls**.
Both original 972 structural nulls run at 0x; the first two preselected original 972
wrong-menu openings run at 1x. Their selection never uses a new solver outcome.
All original source, plant, null, witness and engine files remain pinned unchanged.

|Rule|A27|A30|B / cap|
|---|---|---|---|
|T1|BEAM_WEAK|BEAM_WEAK|16,384 /8 s|
|H2|BEAM_WEAK|BEAM_WEAK|16,384 /8 s|
|H3|BEAM_WEAK|BEAM_WEAK|16,384 /8 s|
|B3|BEAM_WEAK|BEAM_WEAK|16,384 /8 s|
|L1|BEAM_WEAK|BEAM_WEAK|16,384 /8 s|
|B2|BEAM_WEAK|BEAM_WEAK|16,384 /8 s|

**0/288 full legal calls;0 full legal leaves;0/96 true calls recover 98%or any complete
plaintext;0/96 structural controls and 0/96 wrong cribs produce a full legal decode.**
Statuses are{'BEAM_EMPTY': 205, 'CAPPED': 83}. BEAM_EMPTY means the retained beam died, **not**
an exhaustive cipher impossibility. A cap is unresolved. With no returned leaf,
characters-correct and truth-leaf rank are **null/unmeasured**, not fabricated zeros.
There are no null text samples to call readable or unreadable; there is simply
no complete legal control output. Per-call timings, correctness fields and all
selected outputs/hashes are in PILOT_ROWS.json and the ignored output packets.

## Where truth leaves, and width cost

At B = 16,384 the planted **plaintext** first leaves at zero-based body positions
**2–3 at 0x /5–6 at 1x**; the stricter original canonical-key path leaves at
**2–3 /5–6**, respectively. TRUTH_DEPARTURES.csv/JSON gives every first
position, body, event, ciphertext label and whether that label is new across all
bodies. A text path may survive after the original key path is lost because other
partial keys still yield the same letters. All first-loss frontier rank reports
that stop streaming are lower bounds, generally **at least 16,385**, rather than
exhaustive ranks of unvisited text/key alternatives.

The successful width is **UNKNOWN**. Keeping more than 16,384 of the same recorded
first-loss frontier would be needed to preserve that planted path under this
ordering; this is not a global monotonic-width theorem. WIDTH_PRICE.json prices
an **unrun B262,144** comparison at 16 times the widest pilot's observed work:
**188.22 machine minutes for its 144 calls**,
with a linearly scaled 128 s cap. Two raw prefix/key arrays alone would consume at
least 558 MiB, plus about 120 MiB of letter-choice records at A30, before state hashes,
scores, allocators, action caches and models. This planning extrapolation is not
a sufficient-width estimate, completion bound or recovery claim. No widening,
fresh full study or search extension follows the all-weak pilot.

## Independent closeout, ledger and scope

A separately written decoder tracks each initial card's current physical position,
using inverse pulls rather than the C++ backwards paths. It replays **4,847
saved leaves/witnesses /178,349 characters**, including every
original 972 returned witness, all 977 control leaves, all 24 planted full keys and any
pilot leaves. Every label is recounted globally and per body; exact re-encryption
passes. It independently rebuilds all 12 BEAM_WEAKlabels and verifies every frozen
source, model, binary and historical pin. RECOUNT.json gives the exact scope.

Stage 3 and 4 are **not eligible**, not missing implementation: noBEAM_0Xcell exists,
noBEAM_1X-onlycell needs a draft, and no gate permits an Eye freeze or packet access.
The 98%plus proven-equivalence owner rule is unchanged. There is no actual-input
fit, Eye read/hash, new cipher SIGNAL, family exclusion or Tier 2 promotion.

Lane 1 folds all published pending handoffs at start/close, preserving 975's claims
and limits;976 is included only if its published handoff arrives. new1332 records
this test. The 973 NEXTfor pure repeated-passage ties is **held low**: ties bite
late in a left-to-right search and its current tie rule also loses planted truths.
Historical recommendations are retained; this status does not restart them.
The daily summary and existing free-naming research-map node are updated;
AGENTS.md gains no completed section. Map tests, staged artifact budget and Git
delivery follow. Bulk books, models, binaries and packets stay ignored with a
committed SHA/size manifest and exact regeneration commands.

Only owned 977 paths and authorized ledger/map housekeeping are edited. No 973/976
ignored output, private fixture, historical Eye answer, game/save/login, unrelated
process, long-job copy, settings, power/event logs, external contact or research
post is accessed. Public training books were downloaded without login; no package
or global software was installed. Ordinary Git integration may install published
other-lane changes but does not execute their experiments or edit their artifacts.

NEXT: Propagate all 151 opening letters exactly before language-beam truncation, then measure truth retention on fresh synthetic free-naming keys.

Delivery checkpoint: **2026-11-03T16:26:35.907928+00:00**, **31.198 awake minutes**, **18.396 charged machine minutes**. All 11 research-map tests and the staged artifact budget pass. The only published pending handoff is 975, already folded; 976 has not published a handoff. No research helper remains running.
