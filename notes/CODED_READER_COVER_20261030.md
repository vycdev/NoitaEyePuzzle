# Digit-coded decks with reader-covering actions — step717, lane3

**FAILED_CONTROL. No readable unknown text appeared or was sought.** The repaired
705 audit passes without a numerical disagreement, but the717 full-size
control rehearsal hits its **third crash**, activating the frozen stop rule.
**Pilot0; main0.** There are no fresh per-arm occupancy, S2, J, corner or E
estimates, no power result, weight update, ciphertext-only rung, Eye key fit,
cipher SIGNAL, family exclusion or recovery-gate credit. Missing counts are
unmeasured, not zeros.705's historical FAILED_CONTROL label stays unchanged.

UTC start **2026-10-30 13:10:43**, three-hour conservative awake cap with1,200s
reserved for delivery. UTC elapsed is charged on the owner-described nonsleeping
Mac. Stage1 completes13:15:23, Stage2 freezes13:25:45, prime controls finish
13:25:45, and full-size rehearsal starts13:27:09. The controller stops at its
first full-size COVERL key after20,000 unsuccessful constructive attempts.
[Clock](../results/coded_reader_cover_20261030/CLOCK.jsonl),
[stage status](../results/coded_reader_cover_20261030/STAGE_STATUS.json),
[binding failure](../results/coded_reader_cover_20261030/CONTROL_FAILURE.json).

## 705 sealed-cohort closeout

The owned fixed adapter calls `RED.independent(S,H)` with the actual pinned
opening default. It changes no705 file. **All4,096 originals /4,206,592
characters** independently re-encrypt and decode; **2,103,296 coded ticks**
also pass the separate prefix parser/re-encoder. All256 protected nulls pass.
The16 distinct blocks are8EN/8FI, with every present original/null arm:

`705200004,705200000,705200005,705200001,705200006,705200002,705200013,705200003,705200014,705200007,705200015,705200008,705200022,705200009,705200023,705200010`.

Each matches the independent slow detector, floors, lag counters, R/J/M and
scalar recount. The first eight IDs truly regenerate from seeds with full
packet-object identity. MAIN_SUMMARY, MAIN_TABLE, MAIN_VERDICTS and
MAIN_VERDICTS Markdown rebuild byte-for-byte in an empty directory. There are
**zero numerical disagreements**, so FACTORY_FAULT does not fire.
[Audit](../results/coded_reader_cover_20261030/STAGE1_VALIDATION.json).

Across all2,048 sealed paired blocks, realized intended-donor copy coverage is
**455,914 P5 body ticks versus480,047 K0**, or **.21676169 versus.22823559**
of framed ticks. Ratio **.94972784** is inside.80–1.25: **no source rescale**.
The measure unions body ticks verified against a donor present in at least two
planned occurrences; pair-duration runs retain overlap and truncation effects.
Contiguous donor-correct pair-run median/central95% is **27/[1,32] P5** versus
**30/[24,30] K0**. Joint donor-correct pair ticks/opportunities are
1,628,788/1,736,606 P5 and1,769,323/1,773,647 K0. Tree conditioning changes
**421/16,745 events=2.51%**, alters1,733 desired letter slots, and loses1,656
previously donor-correct slots. P5 has15,310 intact events versus K0's16,427.
The EN/FI coverage ratios are.95187186/.94758897. The audit is descriptive,
not evidence that the adapted source is identical to the unencoded source.
[Full duration histograms and definitions](../results/coded_reader_cover_20261030/STAGE1_SOURCE_AUDIT.json).

The exposed P5/K0 median-J gain is **82−61=21**. P5-null92 versus the supplied
nearby K0-null65 gives **27**, or128.57% of that gain. These separate exposed
null medians are not a newly paired significance test and do not establish a
mechanism. Historical descriptive baselines remain:

|705 scope/arm|n|early occupancy|S2 median|J median|corners, exact95 rate|E, exact95 rate|
|---|---:|---:|---:|---:|---|---|
|Pooled K0|2048|.118679|78|61|64,[.0241477,.0397320]|2,[.0001183,.0035232]|
|Pooled P5|2048|.265734|80|82|0,[0,.00179959]|0,[0,.00179959]|
|Pooled P5 own null|256|.112684|38|92|2,[.0009475,.0279349]|1,[.0000989,.0215709]|

Intervals are exact two-sided95% rate intervals, with displayed rounding; the705
[main summary](../results/coded_input_deck_20261030/MAIN_SUMMARY.json); these
are not717 estimates or a regrading of705.

## Parser-conditioned theorem and proof kill

Under emit-before-right-update, common digit runs have exact **s=0 label
covariance**, including mid-codeword. If parser states after a fork are q,q',
replace685/709's union over every word by the union of U_w(r_c) for **w c legal
from both states**, with|w|<L and joint frame availability. Absence of returns
is iff this set lies in the relative fork permutation's support. Its first
layer can be smaller thanA or empty; the unrestricted|Q|>=A lower bound must
not be transferred blindly. Equal future letters at unequal phases need not
be common digit words. The support upper bound4m still applies.

COVER1 requires pairwise distinct U_d(x) across digits at every reader x,
certifying lag1 suppression. COVERL maximizes attained Q2/Q3/Q4 coverage over
32 legal constructive candidates per key; **global optimality is not proved**.
All keys additionally require the exact universal no-double condition,
invertible physical decoding, and a transitive83-site action group.
Reader-forced swaps and rejection **change the K0 key prior**; this is a biased
constructive subset, not uniform conditioning of K0. These constraints have
only prime-toy verification before the full-size failure.

For a strict tower B0=R,...,BH with U_d(Bj)=B(j+1), the rightmost action is
evaluated first, but every factor advances a band, so a g-step reader address
lies in Bg. Consequently **within-body equal-label gaps1..H are forbidden
for every plaintext**, and fork lags1..H are suppressed. Designed onset
ell=H+1 must also have an actual reachable exit fixed point. The gap kill is
stronger than a generic conveyor certificate and carries no weight.

The frozen **within-body gaps2..12** are:

|Gap|2|3|4|5|6|7|8|9|10|11|12|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Eye equal-label pairs|5|9|26|11|12|12|11|18|11|10|7|

Thus **every strict tower onset>=3 is GAP_KILL**, already at gap2. Onset2
survives, certifying only lag1 suppression. COVER1/COVERL have no further
proven forbidden gap from their definitions and are not killed by this table.
The64-block per-arm synthetic gap comparison was not reached.

The initial fallback loader opened raw JSON once but used display `E1` instead
of standard `east1`; it failed before extracting the first body or statistic.
**No second raw read was made.** The existing committed anomaly-scan receipt
already contains the required full-body lag rates. Each integer count above is
reconstructed exactly from that rate times1027−9g, with residual below1e−9.
Only requested gaps are exposed; no raw body/hash is saved and no further Eye
statistic is computed. The failed-loader source, initial seal and addendum are
preserved. [Table/provenance](../results/coded_reader_cover_20261030/EYE_GAPS.json),
[initial protocol](../results/coded_reader_cover_20261030/GAP_PROTOCOL.json),
[receipt addendum](../results/coded_reader_cover_20261030/GAP_RECEIPT_ADDENDUM.json).

Nearest closed rows are490 T1–T3 (weighted reader/support costs and full-rail
counterexample),504's sufficient conveyor condition,552's distinction between
all-word and one-suffix conveyors,650-BATCH's cross-phase failure, and701's
aggregate closure. Reader-covering immediate right actions extend the first
three; they do not introduce650/701's delayed phase or aggregate memory.
Noncommuting toy actions and full length-two product collisions are reported;
they do not prove absence of longer or local aggregate rejoining. Random Latin
squares are generated as quasigroup tables, not assumed to remove that risk.
[Theory](../results/coded_reader_cover_20261030/THEORY.md),
[552](CONVEYOR_THEOREM_WITNESS_AUDIT_V2_20261030.md),
[701](CONTENT_CLOCKED_BATCH_20261030.md).

## Frozen menu and failed full-size rehearsal

The four slots useA5 to pair exactly with705 P5_BASE's code/source, include
each surviving shape, compare at705'sm8, and spend the fourth slot onm12
COVERL. A3/4/6 andm4 are catalogue-only, with no negative coverage. A2 remains
barred by arity3; no fixed-width arm reopens. All coded arms share the same
fresh-child-labelled P5 code and source at each717 trial; duration divisor is
unchanged. The machine is chosen **post hoc** after all task constants and705
counts above, including null92/65, were exposed.

|717 arm|A /m|Status|Early occupancy /S2 /median J|Corners /E /own null|
|---|---|---|---|---|
|C1_A5_m8|5/8|Full cohort not run|Not measured|Not measured|
|CL_A5_m8|5/8|First full-size constructor capped|Not measured|Not measured|
|CL_A5_m12|5/12|Full cohort not run|Not measured|Not measured|
|TW_A5_m8_L2|5/8|Only onset2 survives gap kill|Not measured|Not measured|

The first controls cover12 declared toy keys at primes7/11,A3,m4 and all
three shapes. There are364 words per key (length0..5), separately physically
encoded through inverse card positions, independently enumerated full-word
Q/coverage,6,264 physical return comparisons, and1,296 unequal-parser cases
including inside-codeword forks.
Actual wrong composition and extra tower-gap consumers are caught; selected
parser and truncated-code checks are limited mechanical controls. The serialized
classifier covers all11 verdict branches,2,144 exact paired-tail boundaries and
768 quantile boundaries. **These do not certify the unfinished full pipeline**,
nor every requested faulty reducer/kill consumer. The full finalizer/Markdown
and every main validation adapter were to be rehearsed on the physical rows;
that rehearsal never completed.
[Toy controls](../results/coded_reader_cover_20261030/TOY_CONTROLS.json),
[classifier controls](../results/coded_reader_cover_20261030/FINALIZER_CONTROLS.json),
[menu](../results/coded_reader_cover_20261030/MENU.json),
[protocol](../results/coded_reader_cover_20261030/PROTOCOL.json).

The two allowed crash repairs were already used: an unmatched parenthesis
before source-audit execution, and the failed gap loader replaced with the
committed receipt route. The next crash is the full-size COVERL constructor:
**zero accepted keys in20,000 attempts at seed717020000**. Node exits1 and the
controller raises CalledProcessError. The explicit third-crash rule requires
**FAILED_CONTROL, stop**. No repair/retry, pilot, selection, planning simulation,
main or scientific post-failure recount follows. The partial physical output
is retained and hashed only for preservation; it is not scored as a cohort.
This is a factory/control failure, not a proof-based COVERL kill, and does not
answer whether small-A support buys the desired natural onset.
[Repairs](../results/coded_reader_cover_20261030/REPAIRS.json),
[verdict](../results/coded_reader_cover_20261030/VERDICT.json).

## Preservation and delivery

The task uses one serial numerical worker/thread, absolute
`/Users/vycdev/eyeloop/venv/bin/python`, inherited nice10 and explicit BLAS/Node
thread caps. Redundant nice requests were denied by the sandbox while the
commands still ran; inherited priority was then read as10, and the redundant
wrapper was removed. No other process or setting was changed; no helper remains.
All writes, temporary data and caches are repository-local.705 is read-only;
its copied dependency closure lives under the717 path, with an explicit local
read-boundary adaptation. Nine public-book hashes and the sealed705 main bulk
match their committed receipts. No other clone was needed.

No prohibited running-step notes/results, private fixture, historical answer,
game/save/login, network fetch/install, contact/external research post, power
setting/event log or unrelated process is accessed. IDEAS/README/AGENTS/research
maps and other pending files stay untouched. The owner98%-plus-equivalence gate
remains unchanged and untested. Nominal descriptions in the protocol remove no
Eye key bits. Delivery supplies the717 pending rows, compact receipts and
regeneration code, keeps bulk ignored, and runs the staged artifact budget
before own-file commit/push. [Inputs](../results/coded_reader_cover_20261030/INPUTS.json),
[reproduction](../results/coded_reader_cover_20261030/REPRODUCE.md).

NEXT: Repair and rehearse the full-size COVERL constructor and every717 validation adapter on seed717020000 before any new cohort.
