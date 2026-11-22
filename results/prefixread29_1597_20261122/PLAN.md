# PREFIXREAD29 frozen plan

Use the four already-seen W4 practice plants, with all 1,027 plaintext letters
supplied. The nine messages reset independently to the same unknown permutation.
Read the FI0 and suffix-shuffle packets from `generated/fr1587/packets`, the
three remaining packets from `generated/lf1591/packets`, and the answer files
from `generated/wr1580/answers` for independent witness checks and grading.
The actual puzzle and all sealed gate packets are outside this experiment.

## Projection and scoring

Pin the most frequent letter's reader to slot zero as in step 1594, even if
that letter has yet to appear in the prefix. Leave all other readers free and
injective. Start enumeration at the first depth at which any equal-length
opening differs in either stream. The native prefix relation still includes
every earlier emission. Extend its text trie one layer at a time. Later
projections can only extend reader maps that satisfy all earlier clauses.
Only the per-depth and per-group enumeration blocks are deactivated.

The solver uses one shared reset deck and one shared move row per letter.
It blocks projected reader choices with CaDiCaL and uses the frozen library
seed. No whole-text learned clause restricts a prefix: such clauses can reject
maps that are legal on that prefix. Stage 0 rechecks 20 equally spaced step
1596 clauses without injecting previous blocks. The whole-text checker is the
step 1596 rotation-fixed lean formula, with fresh assumptions per candidate.

A unique terminal use of a free move row with up to two distinct observations
can satisfy those observations for every pair of distinct destination readers.
The desired card placement is a partial permutation of at most two sources
onto two destinations. It extends on their union of at most four slots.
Remove eligible terminal states from deepest to shallowest for counting.
Any reader that occurred only in removed states is independently free over
the unoccupied slots. The exact relation still contains all those states.
Count the core projection and multiply by the falling factorial of vacant
slots over the removed readers. Materialize the complete map tuples only
when the joint set fits the cap. The toys compare the lifted map sets with
physical enumeration at every depth and compare the certified rotations
with the full oracle. A separate supplied-key child checks each planted
reader map at every depth. A false answer on a true map stops the run.

## Caps and pilot rule

Stop FI0 at the first exact depth or lower bound over **100,000 joint
partial reader maps** by prefix depth 30 or 900 awake seconds. At the last
affordable depth in this horizon, also stop with PREFIX-WIDE if witnessed
maps prove less than 99% exclusion of the rotation-fixed universe over
those letters. An unresolved count supplies bounds only. It can prove
width by its lower bound and cannot count as a refutation. The same width
test applies to the other packets. Use up to 110 awake seconds on each
joint projection, within the case and power-check deadlines. The core
enumeration cap is min(100,000, max(1,000, floor(100,000 / multiplier))).
Above the joint cap or when incomplete, count marginal support in groups
of two letters in first-appearance order, up to 1.5 seconds per group and
12 seconds overall. Retain exact groups where available and bounds where
unresolved. Retain explicit joint tables only through 1,024 maps in receipts.

A completed projection can be handed to the whole-text checker when it
covers all 27 letters or when two consecutive exact depths have the same
letter set and count with at least 99% exclusion. A final-depth exact
projection also goes to the checker. Stream the finite survivors in sorted
order and leave any as-yet unseen readers free in the checker. Give each
candidate up to 60 awake seconds or 2 million conflicts, capped by the
remaining case budget. Log unresolved queries. Stop at the first exact
whole-text certificate and replay it independently. After a width stop
still run the whole-text root check, without assuming any particular map.

FI0, FI1, EN0 and EN1 have up to 1,800 awake seconds each. Run FI1, EN0
and EN1 only if FI0 certifies. Run the frozen FI0 suffix shuffle for up
to 300 seconds and require zero certificates. Re-encrypt FI0 with a uniform
W4 row draw and injective random readers from Python seed 1597007. Use
up to 900 seconds on the fresh control and 300 seconds on its supplied-key
check. Call common-depth exact counts similar when within a factor of two.
If FI0 certifies, block its map and ask for another legal map in a single
600-second query. Apply the same control to any later certified plants
as time permits. Drop EN1 first, then second-map queries, then the
random-key control if the three-hour deadline requires it.

Each native run is in one timed, reaped, one-thread child under a 4 GiB
resident watchdog and MallocSpaceEfficient=1. Launch only above 6 GiB
free disk and keep 120 awake seconds for closeout. Report awake and CPU
times. A shuffle certificate, pruned true map or failed physical replay
is PREFIX-UNSOUND. All results are Tier 1 practice with zero recovery-gate
credit.
