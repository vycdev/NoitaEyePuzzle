"""Generate the task report/current briefs only after all frozen stages finish."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import near_class_composed_solver_20261026 as c

NEXT='Test exact completion of partial action tables without guessing unused key entries, starting with fresh synthetic cases with the shuffle and reads supplied.'

def main():
    c.clock('Before report and current-brief updates')
    s=c.read(c.OUT/'SUMMARY.json');full=c.read(c.OUT/'BENCHMARK_FULL.json')['rows'];partial=c.read(c.OUT/'BENCHMARK_PARTIAL.json')['rows'];controls=c.read(c.OUT/'COMPONENT_CONTROLS_v2.json')['rows'];w=c.read(c.OUT/'WITNESSES.json')['rows'];wrong=c.read(c.OUT/'WRONG_CRIBS.json')['rows'];audit=c.read(c.OUT/'RESTART_EXHAUSTIVE_AUDIT.json')['rows']
    assert s['full_sat']==0 and all(r['sat']==0 for r in s['partial_grid'])
    fulltable='\n'.join(f"| {r['id']} | {r['status']} | {r['awake_seconds']:.3f} | {r['nodes']:,} | {r['conflicts']:,} | {r['restarts']} |" for r in full)
    partialtable='\n'.join(f"| {r['level']} | {151 if r['level']=='opening' else int(r['level'])*9} | {r['sat']}/8 | {r['exact']}/8 | {r['awake_seconds']:.3f} |" for r in s['partial_grid'])
    ct='\n'.join(f"| {r['language']} | { {7:'Q, reads, swaps',3:'Q and reads',1:'Q',2:'reads'}[r['supplied_mask']]} | {r['status']} | {r['awake_seconds']:.3f} |" for r in controls)
    runs=[r['longest_actual_inactive_run'] for r in w if r['kind']=='algebra_applicability'];opening=s['partial_grid'][0];nogood_literals=sum(r['learned_literals'] for r in full);orbit=sum(r['orbit_prunes'] for r in full+partial);pwrong=[r for r in wrong if r['kind']=='wrong'];fastwrong=sum(r['status']=='UNSAT' and r['isomorph_failures']>0 for r in pwrong)
    report=f'''# Near-class composed-action solver — October 26, 2026

**No operational crib recovery is demonstrated.** The composed solver recovers
**{s['full_sat']}/8 complete known-plaintext keys**, and **{s['full_exact']}/8 exact texts**,
at 240 awake seconds per case. The opening/32/64/96 grids each recover zero
complete keys and exact continuations at 120 seconds per case. Full-key checks
remain fast: **{s['fresh_supplied_key_cases']}/10 distinct full-size supplied-key controls**
pass in **{s['supplied_seconds_min']:.3f}–{s['supplied_seconds_max']:.3f} seconds**.
No Eye input is read, hashed or fitted; this synthetic diagnostic earns zero
exact-plaintext gate credit and makes no cipher-family exclusion.

## Scope, budget and frozen experiment

Conservative start **2026-10-26 17:16:50 UTC**, cap **14,400 measured awake
elapsed seconds including preparation and closeout**. UTC and Windows
QueryUnbiasedInterruptTime are sampled before/after each native case and at
stage checkpoints. The global timer includes the initial pre-clock preparation;
it is awake elapsed, not summed process CPU. The main full/partial/wrong suites
run serially; several short pre-freeze correctness audits overlap component
controls. SetThreadExecutionState requests reset on exit. No power/event logs
or persistent settings are used. Research completes at {s['clock']['utc']},
after {s['clock']['active_seconds']:.3f} awake seconds; UTC-minus-awake gap at that
checkpoint is {s['clock']['sleep_gap_seconds']:.6f} seconds. Final closeout is
recorded separately. [Scope](../results/near_class_composed_solver_20261026/SCOPE.json),
[clock](../results/near_class_composed_solver_20261026/CLOCK.jsonl).

After the prerequisite controls, the final solver source, binary, framing,
source law, seed, budgets and success rule are frozen **before generating eight
new cases**: four English and four Finnish, 83 cards, 27/30 letters, nine reset
bodies of lengths 98/102/117/101/136/123/118/119/113, totaling 1,027 symbols.
Output precedes update; c0 is excluded. These are declared geometry constants,
not reads from an Eye file. The all-template character/.12 Poisson substitution
law and public development books are unchanged. These are fresh draws, not
new-book validation. Solver processes receive only explicit packets and, in
the separate component controls, explicit hints. Newly generated answers stay
in task-owned evaluator storage. Each output is sealed before evaluation;
this is an exploratory supervised diagnostic, not an all-case-blind gate or
technical isolation of the agent. No post-answer tuning or regrading occurs.
[Protocol](../results/near_class_composed_solver_20261026/PROTOCOL.json),
[inputs](../results/near_class_composed_solver_20261026/INPUTS.json),
[seed replay](../results/near_class_composed_solver_20261026/INPUT_REGENERATION_AUDIT.json).

## Exact composed action and repeated-run matching

The absorbed initial deck is identity, spending the single slot gauge:

```
output = D[read[b]]
Dnext = D o S o T_b
Q = inverse(S)
F_b = T_b o Q = Q o U_b
U_b = inverse(Q) o T_b o Q
```

Conjugation preserves identity/single-transposition type, so each unknown F_b
is a full permutation equal to Q or obtained by swapping two Q rows. The
propagator enumerates supported identity/row-swap choices directly against
paired Q/F row domains; there is no intermediate symbolic T lookup on each
trajectory edge. Injective reads, Q(read bank) outside that bank, and
F_b(read_b) outside the bank enforce the unchanged no-adjacent-repeat model.
The half-active generation prior is not an exact activity-count constraint.

Repeated known words of length 2–12 share a single composed permutation
F_word = F_last o ... o F_first. A deterministic occurrence/length score selects
a bounded bank, with recursive prefix compositions; the stopping threshold is
40 new word tables and one insertion can overshoot it. Direct composed edges
are added alongside the original shared-prefix/card trajectories. All tables,
read banks and shared-state label groups receive allDifferent propagation.
When domains are informative, exact bipartite perfect matching plus alternating
strongly connected components removes unsupported correspondences. Rectangular
groups use full-domain dummy rows. Broad groups skip this expensive step,
which weakens pruning without deleting solutions.

A separate universal check compares output equality patterns for identical
known words of lengths 2–32. The same word from two starting decks produces
sequences related by one bijection of labels, hence unequal equality patterns
are impossible. This check is only a necessary condition, not recovery of a
deck-state map or plaintext.
[Model/source audit](../results/near_class_composed_solver_20261026/MODEL_AUDIT.json).

## Learning, branching and the algebraic shortcut

Domain updates carry conservative decision dependencies in a 64-bit mask;
depths share bits modulo 64, so collisions add irrelevant decisions and weaken
clauses rather than omit required premises. A conflict records the forbidden
conjunction of implicated current decision literals. Clauses unit-propagate,
survive chronological backtracking/restarts, and have a bounded retained bank.
This is nogood learning, not first-UIP learning or nonchronological backjumping.
Branching favors small domains with high constraint degree and conflict activity
among both key cells and state-label correspondences. Restart intervals cycle
through multiples of 64 conflicts with seeded value-order diversification.

Q powers through exponent 12 are permutation tables. A word table is equated
to Q^length only after **every** letter in that word is proved inactive. Fixed
orbit returns imply returns at multiples and at the gcd of known return
lengths; a fixed Q edge transfers return/nonreturn information within an orbit.
These are sound cycle constraints and do not assume the planted activity mask.
Actual longest inactive runs in these eight planted texts range from
{min(runs)} to {max(runs)} characters. The fixed-exponent implementation does not
materialize arbitrary-length power tables. Full/partial benchmarks record
{orbit:,} additional gcd/multiple pruning events; conditional power equalities
are separately counted. The shortcut does not establish recovery of Q cycles
early enough to solve any full-size unknown-key case.

Across the full benchmark, learning records {s['full_conflicts']:,} conflicts,
{nogood_literals:,} total learned literals and {s['full_restarts']:,} restarts;
{s['full_nogood_units']:,} nogood unit propagations and {s['full_matching_removed']:,}
matching removals show that the new mechanisms execute. Their activity is not
a recovery result. The larger composed model also increases work per node.

## Controls and correctness

Fresh pre-benchmark component controls, final source:

| Language | Supplied components | Status | Awake seconds |
| --- | --- | --- | --- |
{ct}

All six incomplete-component controls time out at 60 seconds; supplying just
the shuffle, just reads, or both does not remove the inference bottleneck.
The previous propagator's separate Q / Q+reads component probes also timed out
at 30 seconds. These small, differently budgeted component samples establish
no speedup. Eight additional planted complete-key witnesses pass after the
benchmark; all 10 distinct full-size controls undergo independent physical-deck
encryption and exact full decoding (10,270 characters). Supplied witnesses
and alphabet-renaming witnesses are not recovered unknown keys.
[Component controls](../results/near_class_composed_solver_20261026/COMPONENT_CONTROLS_v2.json),
[full witnesses](../results/near_class_composed_solver_20261026/WITNESSES.json).

The final solver matches independent exhaustive legal-key enumeration on 36
tiny controls and 24 further reset-consistent random/planted cases. Another
48 one/two-character-crib cases give 24 SAT and 24 UNSAT, matching all-key
enumeration while forcing the first restart at one conflict; they exercise
{sum(r['restarts'] for r in audit)} restarts and {sum(r['conflicts'] for r in audit):,}
conflicts, including complete-prefix keys rejected by their latent suffix.
Local-domain audits cover 256 exhaustive four-card near-action systems,
128 supplied-Q systems at 64/83 cards, 256 square/rectangular matching systems,
and 512 independently computed permutation-power witnesses. No unsupported
removal or false conflict is found. These controls validate implementation,
not extrapolated recovery power at 83 cards.
Three additional deterministic fixtures verify gcd pruning, orbit return and
nonreturn transfer, and contradictory returns after the search completes;
the frozen solver and benchmark outputs are unchanged. The local-domain/orbit
total is 1,155 checks including these fixtures.
[Tiny controls](../results/near_class_composed_solver_20261026/TINY_EXHAUSTIVE_v2.json),
[random finite oracle](../results/near_class_composed_solver_20261026/RANDOM_TINY_EXHAUSTIVE_AUDIT.json),
[restart oracle](../results/near_class_composed_solver_20261026/RESTART_EXHAUSTIVE_AUDIT.json),
[domain/orbit audit](../results/near_class_composed_solver_20261026/DOMAIN_AUDIT.json),
[deterministic confirmation](../results/near_class_composed_solver_20261026/DOMAIN_AUDIT_CONFIRMATION.json).

An initial Windows `near` macro compilation error is fixed before any native
control runs; its dependent launch found no executable and ran no solver.
A high-cardinality audit initially had a negative-index identity case in the
independent enumerator; correcting that audit makes all domain checks pass,
without changing production propagation. The v1 control outputs/source are
preserved. The isomorph/orbit additions receive final-source revalidation before
the freeze. Repeated controls are not counted as additional distinct cases.
[Development record](../results/near_class_composed_solver_20261026/DEVELOPMENT_LOG.json).
The v2 build metadata inherited the v1 clock when assembled; an additive
[clarification](../results/near_class_composed_solver_20261026/BUILD_v2_METADATA_CORRECTION.json)
records the actual candidate-source compile command and identical canonical
bytes. The inherited clock is not a v2 compilation timestamp.

## Eight complete-known-plaintext cases

| Case | Status | Awake seconds | Nodes | Conflicts | Restarts |
| --- | --- | --- | --- | --- | --- |
{fulltable}

Total **{s['full_awake_seconds']:.3f} awake seconds / {s['full_nodes']:,} nodes**,
{s['full_sat']}/8 full legal keys and {s['full_exact']}/8 exact plaintexts.
All existence witnesses pass with supplied keys. The prior direct propagator
also recovered 0/8 at 240 seconds each, totaling 1,920.017 seconds /121,659
nodes. The new cases have the same source law and caps but different fresh
draws, and the prior workloads partly overlapped; this is a descriptive
comparison, not a paired throughput or speedup claim. Fewer visited nodes
alone do not imply stronger successful inference.
[Full benchmark](../results/near_class_composed_solver_20261026/BENCHMARK_FULL.json).

## Partial cribs and wrong-crib discrimination

The opening widths are 24/24/24/5/9/5/20/20/20, totaling 151 known positions.
Uniform widths are total known characters per body, not additional letters.
Only known-prefix trajectories propagate; a complete-key leaf must then decode
**all** 1,027 ciphertext labels and satisfy every crib. No prefix-only key is
credited. There is no dynamic latent-suffix or language propagation before a
complete key, so actual language continuation is not reached on these timeouts.

| Width per body | Known positions | Full legal keys | Exact texts | Total awake seconds |
| --- | --- | --- | --- | --- |
{partialtable}

The previous direct solver also gave 0/8 keys/exact texts at all four widths,
with approximately 960 seconds per grid at the same 120-second/case cap.
These are search limits, not proofs of no consistent key. New constructive
full-ciphertext witnesses certify at least {opening['named_texts_at_least_min']}
to {opening['named_texts_at_least_max']} distinct named full texts per opening
case, by renaming unanchored letters and corresponding read/action entries.
Independent full-trace-compatible swap alternatives also preserve every output.
These are lower bounds, not exhaustive survivor counts or a claim about Eye
plaintext. A stronger language/source constraint is still needed for exact
continuation even if key consistency becomes practical.
[Partial benchmark](../results/near_class_composed_solver_20261026/BENCHMARK_PARTIAL.json),
[certified alternatives](../results/near_class_composed_solver_20261026/CONSISTENT_KEY_BOUNDS.json).

Deliberate reset conflicts are **{s['reset_unsat']}/8 UNSAT** in
**{s['reset_seconds_min']:.4f}–{s['reset_seconds_max']:.4f} seconds**. They assign
different letters to an identical reset output and are easy consistency checks.
The prior range was .0030–.4229 seconds. Eight plausible distinct natural-source
openings with the required prefix geometry give **{s['wrong_unsat']}/8 rejected,
{s['wrong_unknown']}/8 UNKNOWN** at 30 seconds each; {fastwrong} are rejected by
the repeated-word preflight. The prior solver rejected 0/8 and left all UNKNOWN
at 30 seconds. The one rejection takes 0.0098 seconds and has an independent
certificate: a repeated three-character guess has ciphertext equality patterns
ABA and ABC at its two occurrences, which no bijection can reconcile. None
of these eight plausible guesses is merely a global renaming of the planted
crib. No population rejection-rate estimate or paired speedup follows.
Eight global alphabet-renamings have independently verified legal complete
acceptance witnesses, demonstrating why arbitrary wrong names cannot always
be rejected by cipher consistency. This is witness credit, not key recovery.
[Wrong inputs](../results/near_class_composed_solver_20261026/WRONG_INPUTS.json),
[wrong results](../results/near_class_composed_solver_20261026/WRONG_CRIBS.json),
[independent certificates](../results/near_class_composed_solver_20261026/WRONG_CERTIFICATES.json).

## Crib-attack viability, cost and retained gate

**A crib attack on the eyes remains unproven and is not launched.** Complete
known-plaintext recovery still fails, as do all tested crib widths, while the
component controls expose unresolved inference even with the shuffle and reads
given. Matching/learning/composition have not converted verification speed into
recovery speed. Longer cribs leave fewer name ambiguities but have no observed
successful search cost. No new language recovery or matched-null gate is run.

At 30 seconds per unresolved plausible crib, 1,000 guesses cost 8.3 serial
worker-hours and 100,000 cost 34.7 worker-days. The observed one-of-eight quick
rejection does not establish a population rejection yield. Charging the
120-second continuation cap gives 33.3 worker-hours and
138.9 worker-days. These are budget arithmetic, not an optimized attack cost,
time-to-success prediction, sufficient crib length or arbitrary parallel scaling.

Reliable known-plaintext/partial-crib recovery is not demonstrated, so an actual
exact-plaintext gate is premature. Any later crib gate must freeze the model,
framing, complete crib/corpus bank, solver and language model, budgets, source
and matched-null laws, output selection and success rule before four fresh
plants are generated. Seal all selected plant/null outputs before revealing
answers; require at least 3/4 entire planted plaintexts exactly, independent
complete legal re-encryption and reserved predictions, and no valid readable
null output. Equivalent decrypting keys count. Only a pass can authorize the
one actual-input run under identical settings; this task forbids Eye access
even if its diagnostics improve. The owner's exact-plaintext amendment remains
unchanged and these controls earn no gate credit.

## Preservation and closeout

Only exact allowlisted public sources/implementations/aggregate receipts and
new task-owned synthetic answers are read. Historical source/receipt pins are
checked unchanged. All task/temp/cache/binary/output writes stay repository-local
under the ignored generated tree. No install/download, private fixture or
historical answer, game/save/login/contact/external research post, unrelated
process intervention, settings change or power/event-log access occurs.
Requested commit/push is repository closeout. No new cipher SIGNAL or Tier2
promotion follows; the native suppression-counter task stays retired.

[Manifest](../results/near_class_composed_solver_20261026/GENERATED_MANIFEST.json),
[reproduction](../results/near_class_composed_solver_20261026/REPRODUCE.md),
[final checks](../results/near_class_composed_solver_20261026/CLOSEOUT_CHECKS.json),
[summary](../results/near_class_composed_solver_20261026/SUMMARY.json).

**NEXT:** {NEXT} Requires new owner/orchestrator direction; do not start it here.
'''
    path=c.ROOT/'notes/NEAR_CLASS_COMPOSED_SOLVER_20261026.md';assert not path.exists();path.write_text(report,encoding='utf8',newline='\n')
    summary=f'''On October 26, we tested a solver that combines repeated letter moves and learns from failed guesses on fresh simulated English and Finnish messages.
It checked all ten message sets quickly when given complete keys, but recovered none of eight keys when only the full text was supplied.
None of the four partial-text grids recovered a complete message, and seven of eight plausible wrong openings stayed unresolved.
The new matching and learning checks passed small exhaustive tests, but they did not make an attack on the real puzzle practical.
No Eye input was read, and the next proposed task studies how to avoid guessing key entries that never affect the observed messages.
'''
    ledger=f'''
## Near-class composed-action solver — October 26

Owner/orchestrator Tier1; start17:16:50UTC; four-hour measured awake cap including preparation/closeout. [Report](NEAR_CLASS_COMPOSED_SOLVER_20261026.md), [protocol](../results/near_class_composed_solver_20261026/PROTOCOL.json), [summary](../results/near_class_composed_solver_20261026/SUMMARY.json). One agent, no subagents; synthetic data only; unchanged exact-plaintext gate, zero gate credit or Eye access. Main benchmark is serial.

| Tier1 hypothesis | Expected observation / bounded test | Verdict / numerical line |
| --- | --- | --- |
| Composed action tables preserve the exact model and support full-size verification. | F_b=T_b Q=Q U_b, identity/single row swap, repeated-word composition, exact matching; supplied-key controls before fresh unknown-key generation. | **CALIBRATION PASS:**10/10 distinct full-size witnesses /10,270 characters in {s['supplied_seconds_min']:.3f}–{s['supplied_seconds_max']:.3f}s;60 tiny exhaustive cases,48 forced-restart cases and1,155 local-domain/orbit checks pass. |
| Supplying shuffle/read components makes the remaining inference easy. | One fresh EN/FI case each; Q, reads, Q+reads supplied separately;60s/case. | **NOTHING for this solver:**0/6 incomplete-component recoveries; all UNKNOWN. Full-key witnesses are separate. Final-source revalidation repeats the development cases, earning no extra distinct-case credit. |
| Permutation matching, learned nogoods and constrained-label branching enable known-plaintext recovery. | Freeze before8fresh EN/FI full-size plants;240s/case, every plaintext letter supplied. | **NOTHING for recovery; UNKNOWN for family exclusion:**{s['full_sat']}/8 full keys /{s['full_exact']}/8 exact texts;{s['full_awake_seconds']:.3f}s /{s['full_nodes']:,}nodes /{s['full_conflicts']:,}conflicts /{s['full_restarts']}restarts. Previous direct solver0/8 at the same cap; different fresh draws, no paired speedup claim. |
| Longer cribs permit exact full-ciphertext continuation. | Opening/32/64/96 total known characters per body;8cases/grid,120s/case; latent suffix checked at full-key leaves. | **NOTHING for this solver:**0/8 keys/exact texts at every width; same recovery rates as the previous direct solver. No prefix-only fit or evaluator witness is counted as recovery. |
| Inactive runs reveal Q cycles early. | Conditional equality to Q powers, orbit return/gcd propagation, no supplied activity mask;512 independent orbit witnesses. | **UNCLEAR as an effective shortcut:**sound controls pass;actual longest inactive runs{min(runs)}–{max(runs)};{orbit}gcd/multiple prunes across full/partial runs, no full-size recovery. |
| Wrong natural openings can be cheaply rejected. |8geometry-matched distinct corpus guesses,8reset conflicts,8full alphabet-renaming witnesses. | **UNCLEAR practical discrimination:**{s['wrong_unsat']}/8 plausible rejections,{s['wrong_unknown']}/8 UNKNOWN at30s;reset conflicts8/8UNSAT in{s['reset_seconds_min']:.4f}–{s['reset_seconds_max']:.4f}s;8renamed full witnesses SAT. No population rejection estimate. |

Numerical line: **8full-plaintext /32partial cases;0unknown full-size keys or exact continuations;10distinct fast full-key cases;{s['wrong_unsat']}/8plausible wrong-crib rejections;0Eye reads/hashes/fits /0gate credit /0new cipher SIGNAL or Tier2 promotion.** The larger composed model executes matching/learning but still leaves unknown-key search unresolved. Full-trace alternative witnesses preserve opening name ambiguities; counts are lower bounds, not exhaustive survivors. At30–120s per unresolved guess,100,000 guesses consume34.7–138.9serial worker-days with no observed successful attack cost or population rejection yield. Research finishes at{s['clock']['utc']} /{s['clock']['active_seconds']:.3f}awake seconds; closeout remains inside the same4hcap. All historical pins/receipts preserved; all task/temp/cache writes repository-local; no install/download/private fixture/historical answers/game/saves/login/contact/external research post/other-process intervention/settings/power or event logs. **NEXT:** {NEXT} New direction required; do not start it here. Native suppression counter stays retired. Finish map/tests, staged artifact budget, commit/push.

## Previous daily summary: direct propagator

'''
    ideas=c.ROOT/'notes/IDEAS.md';old=ideas.read_text(encoding='utf8');ideas.write_text(summary+ledger+old,encoding='utf8',newline='\n')
    brief=f"**Unsolved; composed actions and conflict learning still do not recover unknown keys.** The [synthetic report](notes/NEAR_CLASS_COMPOSED_SOLVER_20261026.md) verifies ten full-size supplied-key cases in {s['supplied_seconds_min']:.2f}–{s['supplied_seconds_max']:.2f} seconds. Eight full-plaintext cases recover no key at four minutes each; opening/32/64/96-character grids each recover none at two minutes per case. All six shuffle/read component controls remain unresolved; one of eight plausible wrong cribs is rejected immediately and seven time out. Exhaustive tiny, matching, restart and orbit checks pass. No Eye input is read or hashed, and the exact-plaintext gate is unchanged. Next proposed task: complete partial action tables without guessing unused key entries, after new direction."
    p=c.ROOT/'README.md';old=p.read_text(encoding='utf8');parts=old.split('\n\n',2);assert parts[0]=='# Noita Eye Messages';p.write_text(parts[0]+'\n\n'+brief+'\n\n'+parts[2],encoding='utf8',newline='\n')
    entry=f'''# Completed: near-class composed-action solver, October 26, 2026.

Owner/orchestrator Tier1; start17:16:50UTC, four-hour measured awake cap.
Composed per-letter/repeated-word permutation tables, exact Hall matching,
dependency nogoods/restarts and constrained-label branching are implemented.
Q-power/orbit/gcd constraints are conditional on proved inactive runs.
10/10distinct full-size supplied-key controls pass in{s['supplied_seconds_min']:.3f}–{s['supplied_seconds_max']:.3f}s;
six supplied-Q/read incomplete-component controls all UNKNOWN at60s.
Eight fresh full-plaintext cases recover0keys at240s/case;
{s['full_awake_seconds']:.3f}native awake seconds /{s['full_nodes']:,}nodes.
Opening/32/64/96partial grids each recover0/8keys/exact texts at120s/case.
Plausible wrong openings1/8rejected in.0098s,7/8UNKNOWN at30s;
reset conflicts8/8UNSAT
in{s['reset_seconds_min']:.4f}–{s['reset_seconds_max']:.4f}s;8renamed-letter full witnesses pass.
60tiny finite cases,48forced-restart cases,1,155domain/orbit checks and
fresh input seed replay pass. Full latent suffixes are checked at complete-key
leaves; no early suffix propagation, uniqueness count or recovery-gate credit.
Research ends{s['clock']['utc']} at{s['clock']['active_seconds']:.3f}awake seconds;
closeout remains inside the same4hcap. No Eye input read/hash/fit, private
fixture/historical answer, game/saves/login/install/download/contact/external
research post, unrelated-process intervention, settings or power/event logs.
All task/temp/cache writes repository-local; historical sources/receipts and
the exact-plaintext gate stay unchanged. No SIGNAL or Tier2 promotion.
Report: notes/NEAR_CLASS_COMPOSED_SOLVER_20261026.md; compact receipts under
results/near_class_composed_solver_20261026/. Finish checks/artifact budget/commit/push.
Single proposed NEXT: {NEXT}
Requires new direction; do not start it. Suppression counter stays retired.

'''
    p=c.ROOT/'AGENTS.md';old=p.read_text(encoding='utf8');at=old.index('# Completed: near-class direct propagator, October 26, 2026.');p.write_text(old[:at]+entry+old[at:],encoding='utf8',newline='\n')
    c.put(c.OUT/'DOCUMENTATION_CHECKPOINT.json',dict(report=c.pin(path),next=NEXT,clock=c.clock('Report/brief/ledger checkpoint')))

if __name__=='__main__':main()
