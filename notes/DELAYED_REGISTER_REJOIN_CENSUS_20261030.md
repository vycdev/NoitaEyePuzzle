# Delayed register rejoin census — step 589, queue 621

**CERTIFIED finite census.** Under a common suffix, unequal states never
coalesce; a later equal output does not establish state rejoin. When further
unequal input pairs are permitted, legal six-state machines attain first state
coalescence at **every update 2–6**, including paths with **no equal output
before coalescence**. The latter are attained with **five labels and two
inputs**. No readable text was sought or produced; all machines and paths are
synthetic. This is not an Eye encoder or an origin test.

The independent reconstruction visits **34,590** reader/update tuples over
four faithful output-action representatives and certifies **570 legal tuples**.
It reproduces step 553's natural-plus-sign cell: **432 legal / 144 immediate
collision tuples**. Every depth-six count and selected witness rebuilds from
literal physical tables. The final independent consumer additionally agrees
with literal depth-four enumeration for **all 570 tuples** and checks **35
selected witnesses** and **17,100 ordered distinct-state observability pairs**.

## Definitions fixed before counting

The [protocol](../results/delayed_register_rejoin_census_20261030/PROTOCOL.md)
precedes the first new enumerator/path run. At tick t, emit E(g_t,x_t), then
update g_(t+1)=g_t h_x. Both paths begin at identity before tick 0;
their tick-0 inputs differ, hence their first outputs differ. K is the first
**positive** state-equality update; the equality at reset is excluded. R is
the first equal output at lag t>=1. These are different events. A third
predicate asks whether the states give equal outputs for **every common
continuation word**, rather than on one selected continuation.

Two source schedules are counted separately:

- **C, common suffix:** inputs at every tick t>=1 are common. First-output
  event prefixes through lag six have weight one. A prefix returning at r
  includes the fork and r common inputs. These different-length counts are
  also extended to a fixed lag-six horizon in m^(6-r) ways.
- **D, further divergence:** every input pair is allowed while the states
  differ, including common pairs. Stop a prefix on its first positive state
  coalescence K<=6; every subsequent input is common. Record R<K if an output
  match has occurred; otherwise R=K because the next common emission is
  forced equal. This forced probe has weight one, not m. **R=K is the stricter
  no-earlier-output-match condition**, rather than part of the definition of K.

Counts retain ordered inputs, readers and updates. Each finite event prefix
has integer weight one; no source probability is selected or inferred. The
tables below do not sum event prefixes of different lengths into a probability.
For censored paths, JSON keys named `inf` mean no event **within the stated
horizon**. Only C's K=`inf` has a proved infinite-horizon interpretation.
D's K=`inf` means K>6; its censored output flags inspect lags 1–5, because
there are six updates. C's censored R flag inspects lags 1–6.

## Common-suffix theorem and universal future outputs

Right multiplication is bijective: g h=q h implies g=q. Consequently,
after the tick-0 fork either g_1=q_1 and equality persists under every common
suffix, or g_1!=q_1 and g_k!=q_k for all k>=1. **Delayed state coalescence
under C is impossible at every positive delay beyond one**, not merely absent
through six. Different inputs can still have identical updates at tick 0;
that is the immediate collision counted in 496/553, not a delayed rejoin.

An output compares only the selected reader and may agree at different states.
For the globally covariant regular action, if two states have equal outputs
for every common word, the group element relating them fixes every future
label. Full future coverage and faithful output action force that element to
be identity. Thus universal future equality is exactly state equality here.
The independent physical checker verifies this by exhaustive paired-graph
observability, not by treating a finite matching word as proof.

The global lower bound remains qualified: a faithful nonabelian global group
with full future coverage acts freely on states, so its order is at least six.
At six states it is regular S3. The witnesses below attain six; this argument
does not concern disconnected generated-map groups, incomplete effective states,
unused-label symmetries or larger-machine exclusions.

## Independently reconstructed domain and multiplicities

The new code starts from r^3=s^2=e and srs=r^-1, with normal forms r^i s^j
and product (i,j)(k,l)=(i+(-1)^j k mod 3,j xor l). It enumerates all
faithful presentation actions on 1–5 labelled outputs, reducing by simultaneous
output conjugation. It imports no historical enumerator or classifier. The
literal simulator and product-state checker import no group/domain code.

There are no faithful actions on one or two labels; three labels give the
natural action, four give natural plus a fixed label, and five give natural
plus two fixed labels or natural plus sign. Here are all legal cells; the
[complete receipt](../results/delayed_register_rejoin_census_20261030/SUMMARY.json)
retains every empty cell and each reachability/coverage filter count.

| Action | Inputs | Visited | Reachable | Full coverage | Legal | Immediate-collision tuples |
|---|---:|---:|---:|---:|---:|---:|
| Natural, 3 labels | 2 | 216 | 108 | 108 | 18 | 0 |
| Natural plus sign, 5 labels | 2 | 720 | 360 | 216 | 120 | 0 |
| Natural plus sign, 5 labels | 3 | 12,960 | 10,080 | 9,072 | 432 | 144 |

All other nine cells have zero legal tuples. Every survivor has six reachable
states, future-label coverage from every state, a faithful nonabelian global
action, injective banks, universal no adjacent doubles, covariance,
observability and bijective same-input updates. These are physical table
checks in addition to the presentation filters.

Counts use **one canonical output-action representative**, fixed S3 state
labelling and identity reset. The numbers of conjugate labelled actions are
6, 24, 60 and 60 for the four representatives; the respective output
centralizers have sizes 1, 1, 2 and 2. Thus the natural-plus-sign three-input
cell would contain **25,920 legal / 8,640 collision action-tuples** if all
60 conjugate output actions were counted. These factors are not applied to
the main tables. Input renamings and repeated update entries are already
counted; group automorphisms and arbitrary state relabellings are not extra
quotients or multiplicative discoveries. Allowing all six reset choices
multiplies path counts by six by covariance; we count identity reset once.

## C: output return without state rejoin

There are 2,868 ordered initial forks across the 570 tuples: **288 immediate
state-collision forks**, and **2,580 whose states never merge under C**.
The immediate forks belong to 144 tuples, with R=1 for all common next inputs:
864 event prefixes, or 209,952 fixed lag-six prefixes. No C path has K=2..6.

For the noncoalescing forks, first equal outputs occur at every tested lag:

| First output lag R | First-event prefixes | Tuples admitting such a prefix | Fixed lag-six prefixes |
|---:|---:|---:|---:|
| 1 | 2,184 | 516 | 495,264 |
| 2 | 4,680 | 540 | 365,040 |
| 3 | 9,960 | 564 | 262,992 |
| 4 | 19,224 | 540 | 171,216 |
| 5 | 42,072 | 564 | 125,616 |
| 6 | 83,352 | 540 | 83,352 |
| No return through 6 | 193,800 | 570 | 193,800 |

Including immediate coalescence, the fixed-horizon partition totals exactly
**1,907,232** prefixes. Tuple-existence rows overlap. Delayed output return
after unequal lag-1 outputs has minimum R=2, attained at six states, three
labels and two inputs. It says nothing about later state equality.

One minimal output-only example uses the natural action, readers [0,1],
updates [r,s], and words **000 / 100**. Its outputs are **012 / 102**:
first equality at lag two. Before that equal emission its states are **4 / 5**;
after the common update they are **0 / 3**, still different. The common
continuation **0** emits **0 / 1**, distinguishing them. Each selected C
output-only certificate includes such a common distinguishing continuation.

## D: genuine delayed state coalescence

These are first-coalescence prefixes, not arbitrary paths ending at equal
states. The main state/output cross-table is exact; zeros are explicit.
R=K means no output match at any lag before the coalescence update.

| First state update K | R=1 | R=2 | R=3 | R=4 | R=5 | R=6 |
|---:|---:|---:|---:|---:|---:|---:|
| 1, immediate baseline | 288 | 0 | 0 | 0 | 0 | 0 |
| 2 | 1,020 | 2,256 | 0 | 0 | 0 | 0 |
| 3 | 5,328 | 7,524 | 15,024 | 0 | 0 | 0 |
| 4 | 24,144 | 31,104 | 37,692 | 78,960 | 0 | 0 |
| 5 | 199,968 | 160,368 | 211,632 | 256,644 | 509,712 | 0 |
| 6 | 1,352,928 | 1,309,440 | 987,984 | 1,357,248 | 1,521,180 | 3,109,968 |

| K | All prefixes | Earlier output match | No earlier output match | Tuples with any / strict prefix |
|---:|---:|---:|---:|---:|
| 2 | 3,276 | 1,020 | 2,256 | 414 / 408 |
| 3 | 27,876 | 12,852 | 15,024 | 570 / 552 |
| 4 | 171,900 | 92,940 | 78,960 | 570 / 552 |
| 5 | 1,338,324 | 828,612 | 509,712 | 570 / 552 |
| 6 | 9,638,748 | 6,528,780 | 3,109,968 | 570 / 552 |

The K>6 censored row has first-output counts at lags 1..5 of respectively
8,183,664 / 7,610,688 / 6,455,808 / 5,528,160 / 5,075,592, and 27,336,204
prefixes without an output match through lag five. Every tuple admits some
censored path. This is not a proof of never coalescing under D. Full per-cell
counts and every R-specific tuple-existence count are in SUMMARY.json and
[verification](../results/delayed_register_rejoin_census_20261030/verification.json).

Delayed state coalescence has minimum K=2 and is attained at **6 states,
3 labels, 2 inputs** if earlier output equality is allowed. The two distinct
involutions control aa=bb=e becomes a legal machine here: its output paths
are **02 / 12**, with states **0,5,0 / 0,1,0**. Its output match at lag one
precedes state coalescence after update two. The abstract group equation alone
would not have certified its readers, coverage or no doubles.

The stricter condition also has minimum K=2, attained at **6 states,
5 labels, 2 inputs**. Within the full stated six-state domain no smaller
output/input setting attains it through six. There is also a structural reason
for the three-label failure at every delay: the successor bank has two
distinct labels; universal no doubles forces both incoming emissions to be
the single omitted label. Therefore any state coalescence has an earlier
output match at lag K-1. A four-label faithful S3 action has a fixed label;
coverage would require a reader for it, which immediately violates no doubles.
One input cannot generate a nonabelian regular register. These are conditional
six-state minima, not output/input lower bounds for all larger machines.

## Short strict witnesses and complete physical tables

Use canonical S3 states 0=e, 1=s, 2=r, 3=rs, 4=r^2, 5=r^2s.
For the five-label action, r cycles (2 3 4) and s swaps (0 1)(3 4).
Both machines have readers [0,2]. Machine A has updates [s,rs]; machine B
has [s,r]. Each row gives the full output bank and both successor banks.

| State | Output bank, both | Successors A | Successors B |
|---:|---|---|---|
| 0 | [0,2] | [1,3] | [1,2] |
| 1 | [1,2] | [0,4] | [0,5] |
| 2 | [0,3] | [3,5] | [3,4] |
| 3 | [1,3] | [2,0] | [2,1] |
| 4 | [0,4] | [5,1] | [5,0] |
| 5 | [1,4] | [4,2] | [4,3] |

| K | Machine | Left word | Right word | Left outputs before coalescence | Right outputs before coalescence |
|---:|---|---|---|---|---|
| 2 | A | 00 | 11 | 01 | 23 |
| 3 | B | 000 | 101 | 010 | 203 |
| 4 | B | 0010 | 1101 | 0120 | 2304 |
| 5 | B | 00000 | 10001 | 01010 | 20103 |
| 6 | B | 000010 | 100101 | 010120 | 201304 |

The common next input may be 0 in every row; it emits equally because the
states have coalesced. All earlier aligned outputs differ. The
[witness export](../results/delayed_register_rejoin_census_20261030/WITNESSES.json)
contains full legal tables, states and literal traces for **every attained
(K,R) event**, as well as lexicographic word certificates for common-suffix
events. Witness selection minimizes tuple ID first, then the ordered sequence
of input pairs, under the frozen enumeration order. For D's earlier output
matches it gives a distinguishing common word from the unequal pre-emission
states; the actual matching inputs need not have been common.

## Pilot, rebuild, clock and preservation

The archived 553 physical witness and four fresh legal fixtures pass literal
enumeration versus both DPs at every depth 1..4. Expected fixture outcomes
were recorded before running. Unreachable, unused-label, abelian-image,
covariance, identity/no-double and same-input-merge controls fail their
intended checks. Direct output-permutation products agree with all 394 tested
update words. JSON round trips and an empty-storage pilot rebuild agree.
Altered emission timing and altered first-return flags are detected; the
independent receipt consumer also rejects two changed output flags and one
changed state flag. **No scientific control failed; no harness fix was used.**

The doubled full-depth/full-domain forecast passed with the 20-minute delivery
reserve. The [pilot receipt](../results/delayed_register_rejoin_census_20261030/pilot.json)
contains measured timings. Domain, source schedules, prefix weights, counting
equivalence and stopping rules were frozen before counting; the
[source pins](../results/delayed_register_rejoin_census_20261030/FREEZE.json)
also precede the certified census. Adding distinguishing-word certificate
fields did not change any domain or finite count. Initial count agreement was
checked before removing task-local certificate-format intermediates.

The full census was rebuilt in empty owned storage with the separate physical
state-pair engine, matching all counts, witness words, legal tuples and summary
fields. The final consumer independently composes serialized output
permutations to recover physical transitions and reconstructs every depth-six
count again. Count conservation checks extend first-state-hit prefixes only
as a partition identity, without changing the reported D source schedule.
The future reproduction entry point was also exercised end to end in another
empty owned directory. [Reproduction and input allowlist](../results/delayed_register_rejoin_census_20261030/REPRODUCE.md)
and the [hash/size manifest](../results/delayed_register_rejoin_census_20261030/MANIFEST.json)
cover the compact receipts and ignored bulk.

Original start **2026-10-30T08:05:41Z**, hard deadline **11:05:41Z**;
UTC elapsed is charged as awake on the owner-described never-sleeping Mac.
[CLOCK](../results/delayed_register_rejoin_census_20261030/CLOCK.jsonl) records
before/after stage checkpoints. Entries explicitly scoped `reproduction` use
the replay's own clock; original-task delivery is charged from 08:05:41Z.
One serial worker, numerical pools one, standard library only, no detached
helper. The finite domain made computation much shorter than the 60–90-minute
planning allowance. Delivery timing and staged checks are recorded in
`DELIVERY.json` beside the receipts.

Targeted duplicate checks in IDEAS and the research map found the historical
failed step-544 audit row, not this delayed-return census. The completed 496
and 553 notes supplied definitions and reference expectations; their code was
not imported. No step-582 running result was read. No N83 encoder, reader/tape
grid, Eye input read/hash/fit, unknown text, fitted recovery, gate change,
scoreboard change, cipher SIGNAL or Tier2 promotion occurred. No network,
package installation, game/save/login, external contact/post, other-process
intervention, power/event-log access or settings change occurred. All writes
are within the three task-owned paths; shared ledgers/maps and historical
sources remain unchanged. The lane-1 handoff is
[pending step589](pending/step589_IDEAS_ROWS.md).

NEXT: Determine whether strict first-coalescence delays are unbounded in the certified two-input S3 machines using exact paired-graph cycles.
