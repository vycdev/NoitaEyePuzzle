# Near-class forward solver — October 26, 2026

**The forward rebuild does not make crib recovery viable.** Each knowledge rung recovers **0/8 legal complete keys and exact plaintexts at 120 awake seconds per case**, including supplied S plus reads. The paired lazy S/read search also recovers 0/8 at 30 seconds. All are UNKNOWN, with no complete-key leaf. Complete-key verification is now 1–3 milliseconds. The proposed next-output formula is correct only while all earlier swaps are known; its nonforcing case leaves thousands of swaps that can affect later outputs. No Eye input is read, hashed or fitted; this diagnostic earns zero exact-plaintext gate credit.


## Scope and frozen experiment

Owner/orchestrator Tier 1 direction; conservative start **19:29:00 UTC**,
**14,400 measured awake elapsed seconds**, including preparation and closeout.
Windows QueryUnbiasedInterruptTime and UTC are recorded before/after native
runs and at stage checkpoints. The first reliable sample conservatively charges
all UTC elapsed since that start; subsequent accounting excludes suspend gaps.
The diagnosis finishes after 583.589 awake seconds, with the component-release
confirmation finished after 1,171.164 seconds, both inside its 45-minute cap.
No power/event logs are consulted. Temporary per-process wake requests reset on
exit; only an own-child awake watchdog is permitted. No watchdog termination is
needed. [Scope](../results/near_class_forward_solver_20261026/SCOPE.json),
[clock](../results/near_class_forward_solver_20261026/CLOCK.jsonl).

The final source, native binary, controller, source law, seed, geometry, budgets,
knowledge ladder and success rule are frozen before drawing eight new cases:
four English and four Finnish, 83 cards, 27/30 letters, nine reset bodies of
lengths 98/102/117/101/136/123/118/119/113, totaling 1,027 symbols. These are
declared geometry constants; no Eye file is opened or hashed. The unchanged
all-template character/.12 Poisson substitution source uses exact allowlisted
public development corpora. These are fresh draws, not new-book validation.
Output precedes update, c0 is excluded and the initial deck is identity after
the single slot gauge is absorbed.

The ladder uses the same eight cases at each rung. The main sequence is serial:
S+reads/eager 120s per case; its paired lazy alternative 30s; S-only/eager 120s;
reads-only/lazy 120s; neither/lazy 120s. Each rung receives its completed result
and characterization before the next starts. Some short component diagnostics
overlap the first rung; times are awake elapsed under shared system load, not
process CPU. A timeout remains UNKNOWN. Equivalent keys are accepted whenever
they reproduce the entire supplied plaintext/ciphertext pair exactly.

Unsupplied fields in the benchmark hint files are replaced by dummy values.
The solver receives only its explicit packet and supplied components. Each
native output is sealed before evaluator inspection. The controller owns the
fresh answers; this supervised diagnostic is not an all-case-blind recovery
gate or technical isolation of the agent. Zero gate credit follows.
[Protocol](../results/near_class_forward_solver_20261026/PROTOCOL.json),
[input commitments](../results/near_class_forward_solver_20261026/INPUTS.json),
[independent seed/hint replay](../results/near_class_forward_solver_20261026/INPUT_REGENERATION.json).

## Diagnosis: the proposed inference is conditional, but deferral loses D

The declared model is unchanged:

```
output = D[read[b]]
Dnext = D o S o T_b
Q = inverse(S)
p_next(L) = T_b(Q(p(L)))
```

If **all earlier transpositions are already known**, then D is known and the
next output c indeed yields

```
T_b(read[next_b]) = Q(D^-1(c)).
```

Unequal arguments force the unique swap. Equal arguments allow identity **or
every legal swap avoiding the queried position**. Choosing identity is a search
decision; merely postponing the alternatives does not preserve a known full D.
Those alternatives can move other cards that later shuffles bring to reads.
Nine reset bodies provide more observations, but do not remove this logical
ambiguity after each nonforcing update.

On 83 cards, a fixed-point query permits `1 + choose(82,2) = 3,322`
identity/swap choices. With S and reads supplied under this legality rule,
the remaining forbidden pairs are the `alphabet_size - 1` swaps connecting
`Q(read[b])` to another read site. Thus exactly 3,296/3,293 choices remain
for EN/FI after a single nonforcing query. The counts below follow this
calculation; they are not evidence of near-unique recovery.

A complete six-card counterexample satisfies the unchanged legality rules:

```
S = [4,2,3,5,0,1]
reads = [5,0]
plaintext = [0,1,0,1,1,0,0,1]
all T identity:           ciphertext = [5,4,2,4,0,1,2,4]
only T_0 = swap(1,2):     ciphertext = [5,4,3,4,0,5,3,4]
```

The first update's swap avoids both read sites. The next output agrees, while
the third output differs. Thus equal next-output constraints cannot justify
discarding the swap or carrying a single supposedly known deck forward.

The two new full-size diagnosis cases quantify this conditional oracle:

| Diagnostic | English | Finnish |
| --- | ---: | ---: |
| Letters present in the full supplied plaintext | 27/27 | 30/30 |
| First uses whose next output forces their swap, with earlier true T supplied | 1/27 | 1/30 |
| Legal choices after each nonforcing first-use query | 3,296 | 3,293 |
| Active planted swaps never hit by any immediate-next-read query | 9/10 | 11/14 |

These counts use the true earlier deck only as a diagnostic oracle, not as
recovered inference. They are conditional on these two source/key draws, not a
population hardness claim. [Formula replay and counterexample](../results/near_class_forward_solver_20261026/DIAGNOSIS.json).

### What the previous programs actually spend their time doing

Task-owned instrumented copies of the historical sources run on the same two
new cases with Q and reads supplied, 30 awake seconds each:

| Solver / language | Variables | Root unresolved T/F rows | Propagator calls | Search nodes | Complete-key leaves |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct / EN | 68,400 | 2,240/2,241 | 43,286,529 | 1,311 | 0 |
| Composed / EN | 39,660 | 2,240/2,241 | 14,439,425 | 118 | 0 |
| Direct / FI | 71,518 | 2,484/2,490 | 44,335,105 | 1,249 | 0 |
| Composed / FI | 41,849 | 2,484/2,490 | 26,259,457 | 876 | 0 |

All four time out. Q and reads are fixed, but long trajectories still couple
almost entirely unresolved letter actions. Generic element domains and
allDifferent/matching passes do millions of operations while exploring relatively
few abstract branches. The composed solver additionally branches on state-label
correspondences; neither follows a single fully determined deck through all
unknown updates. The root/end snapshots are identical because ordinary unwind
restores the root; the max-depth/node/call counters record the intervening search.
[Runs/builds](../results/near_class_forward_solver_20261026/DIAGNOSIS_RUNS.json).

Both historical implementations insist that every Q/read/action row is singleton
before attempting a complete-key replay. This can cause needless completion of
observationally undetermined entries. **It is not the terminal event in these
controls:** neither program ever reaches a candidate leaf, and every letter is
used. The new lazy solver completes unqueried entries directly yet still encounters
the coupled search failure. An unused-letter explanation alone is refuted here.

A stronger release control supplies every component except 1/2/4/8 selected
active-letter swaps. Both older solvers solve all **16/16** such cases by root
propagation, without any search branch: direct **0.105–0.648s**, composed
**0.443–1.546s**. With the same additional information, eager forward search solves
one released swap in **0.009–0.015s**; at two released swaps it solves FI in
**0.102s** but EN caps at 5s; four and eight cap for both languages. This isolates
the practical effect of jointly unknown actions and shows that chronological
branching can lose useful global constraints. These are two development cases
with stronger knowledge, not recovery or ladder credit. The wrapper inherits a
hint-mask of 7, then explicitly releases the listed components; the receipt lists
the actual unknowns. [Release controls](../results/near_class_forward_solver_20261026/RELEASE_COMPONENT_CONTROLS.json).

## Two simple exact searches, without new propagation machinery

The compiled [implementation](../scripts/near_class_forward_solver_20261026.cpp)
has two modes, with deterministic identity-first value order and no learning,
restarts, symbolic tables, language scorer or supplied activity mask:

* **Eager forward simulation, for supplied S.** Maintain the actual card-to-slot
  permutation for every reset body, visit all bodies in chronological rounds,
  and force a newly encountered read from its output if it is unknown. On the
  first update using an unknown letter, apply the exact next-output equation.
  Branch over identity and all legal avoiding swaps when nonforcing, or over
  the unique forced swap otherwise. Every branch has a fully specified earlier
  deck. Final unused updates are skipped because they affect no output.
* **Lazy card trajectories, including unknown S.** For each output in chronological
  order, follow that card from reset to its read site, using known steps from
  either end. A T query can fix its position while only forbidding that position
  from the eventual swap; the alternatives fix one swap partner. Q entries and
  their inverse are filled only on a required path; the last unresolved step is
  forced whenever possible. Earlier successful paths remain valid under the
  stored assignments and fixed-point exclusions. Identical prefix/output
  observations share one check.

Two shared diagnostic field names need mode-specific interpretation. In eager
mode, `max_observations` counts raw chronological output events out of 1,027;
`observations` is the lazy constructor's 918 deduplicated checks and is not its
denominator. The eager `forced_q` counter records forced swaps, because Q is
already supplied; in lazy mode it records forced Q entries. These naming
clarifications do not alter outputs, timings, success rules or the frozen source.
[Field clarification](../results/near_class_forward_solver_20261026/FIELD_CLARIFICATION.json).

At a full-observation leaf, unqueried T actions take identity. Unknown reads
unused by the complete plaintext are searched only as necessary for the legal
read bank. Unqueried Q rows receive an exact bipartite perfect-matching
completion, preserving assigned rows and the read/action avoidance conditions.
The implementation does not enumerate all unused permutation entries. A final
full reset replay is mandatory; independent Python physical-deck encryption and
decoding validate every SAT output. The perfect matching is a leaf completion,
not a new global trajectory propagator.

This version deliberately **rejects partial-plaintext packets**. Arbitrarily
completing a prefix key and failing one latent suffix would not prove UNSAT;
support for searching all latent suffixes must be separately implemented and
validated if rung d becomes reliable.

## Correctness controls

The development lazy binary agrees with complete legal-key enumeration on 96
tiny full-plaintext tests, including planted and mutated messages under every
knowledge mask. The final binary repeats those 96 and adds 48 eager tests under
the supplied-S masks: **144/144** exact finite comparisons pass. Another **32/32**
short cases with unused letters and Q cells obtain legal complete witnesses,
exercising the leaf matching/read completion. Ten distinct full-size supplied-key
cases pass both modes, including the eight fresh benchmark cases; verification
times for the latter are **0.00104–0.00310s**.
[Finite enumeration](../results/near_class_forward_solver_20261026/TINY_FINITE.json),
[final controls](../results/near_class_forward_solver_20261026/FINAL_CONTROLS.json),
[fresh full-key witnesses](../results/near_class_forward_solver_20261026/WITNESSES.json).

The first development compilation was rejected by PowerShell argument parsing
for an unquoted linker flag; no compiler or solver launched in that command.
Quoting the flag fixes it. The initial UTC display also used a PowerShell
parameter unavailable in this version; the conservative start and subsequent
Windows unbiased-clock receipts cover that preparation. No installation or
system change is made. The frozen source adds an explicit full-plaintext guard
and alphabet bound before its final controls; no post-freeze source changes occur.

## Fresh full-size knowledge ladder

| Rung / supplied knowledge | Exact search | Legal keys / exact plaintexts | Awake seconds per case | Total seconds | Nodes |
| --- | --- | --- | --- | ---: | ---: |
| (a) S and reads | eager | 0/8 / 0/8 | 120.001–120.002 | 960.008 | 6,279,548,928 |
| (b) S only | eager | 0/8 / 0/8 | 120.000–120.002 | 960.005 | 6,427,045,888 |
| (c) reads only | lazy | 0/8 / 0/8 | 120.000–120.001 | 960.007 | 26,449,985,536 |
| (d) nothing | lazy | 0/8 / 0/8 | 120.000–120.002 | 960.009 | 22,506,655,744 |

The paired lazy S/read alternative also recovers **0/8**, all UNKNOWN at **30.000–30.015s** per case (**240.022s**, **4,022,194,176 nodes**). Every primary and paired run times out before a complete-key leaf; none is UNSAT. There is no planted-key equality requirement, so equivalent-key ambiguity does not turn a successful witness into a failure. Six of the eight cases use every letter; two leave one letter unused.

The rungs are paired across the same eight fresh draws. Eager/lazy node counts measure different operations and cannot support a numerical speedup claim. Faster exact replay and more visited branches do not establish successful recovery. [Rung a](../results/near_class_forward_solver_20261026/LADDER_a.json), [paired lazy](../results/near_class_forward_solver_20261026/LADDER_a_lazy.json), [rung b](../results/near_class_forward_solver_20261026/LADDER_b.json), [rung c](../results/near_class_forward_solver_20261026/LADDER_c.json), [rung d](../results/near_class_forward_solver_20261026/LADDER_d.json).


## Crib cost, viability and gate

**A crib attack on the eyes remains undemonstrated and operationally unready.** Rung d does not work, so shared-opening/32/64/96 partial cribs and plausible wrong-opening rejection are **not reached**, and no new false-crib rejection rate is measured. The present full-plaintext solver cannot be used as a complete latent-suffix attack. The millisecond complete-key checks do not estimate the unknown-key attack rate.

At the attempted 120-second complete-plaintext budget, 1,000 candidates cost **33.3 serial worker-hours**, and 100,000 cost **138.9 serial worker-days**, with no observed successful recovery at that budget. Those are charged-budget illustrations for fully supplied candidate texts, not estimates for opening-crib screening or time to a solution. The necessary crib length, language continuation cost and plausible-guess rejection yield remain unknown.

Reliable full known-plaintext recovery is a prerequisite for the requested attack-gate draft and fails here; **no runnable frozen crib-attack gate is drafted or launched**. The standing owner rule remains exact complete plaintext in at least 3/4 fresh plants, matched unreadable nulls, frozen model/framing/solver/budget/inputs/success rule before plant generation, all selected outputs sealed before answer reveal, and independent complete replay and reserved predictions. Equivalent decrypting keys count. Any later gate must test the actual partial-crib information and continuation task, rather than substitute supplied plaintext or supplied-key verification. Even a later pass would not override this run's express synthetic-only restriction.


## Preservation and closeout

All historical source/report/corpus pins remain unchanged. Only exact
allowlisted public corpora/implementations and this task's newly generated
answers are read. All writes, temporary files, compiler output and caches remain
repository-local; generated bulk is ignored and committed by size/hash manifest.
There is no Eye input read/hash/fit, private fixture or historical-answer access,
game process, saves, login, download, installation, contact, external research
post, unrelated-process intervention, persistent setting change or power/event-log
access. The owner exact-plaintext gate stays unchanged. There is no new cipher
SIGNAL or Tier 2 promotion; the retired suppression-counter task stays retired.

Research ends at **2026-10-26T20:52:34.297509+00:00**, after **5014.286 awake seconds**; closeout remains inside the same four-hour cap.

The research-map ledger remains unchanged for this Tier 1 diagnostic; its build
and eleven tests pass. Artifact-budget and whitespace checks, historical/frozen
pin verification and requested commit/push are recorded in closeout receipts.
[Reproduction](../results/near_class_forward_solver_20261026/REPRODUCE.md),
[summary](../results/near_class_forward_solver_20261026/SUMMARY.json),
[generated manifest](../results/near_class_forward_solver_20261026/GENERATED_MANIFEST.json),
[preservation](../results/near_class_forward_solver_20261026/PRESERVATION.json).

**NEXT:** Test identity-versus-swap activity branching in the existing propagator on fresh synthetic cases with S and read sites supplied. Requires new direction; do not start it in this run.
