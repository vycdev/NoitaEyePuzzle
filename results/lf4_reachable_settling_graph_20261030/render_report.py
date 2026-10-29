"""Deterministic complete scientific report from newly reconstructed receipts."""
from collections import Counter
import json


def render(bundle, certificate, pilot):
    summary = certificate['summary']
    # This report is for the fixed N6 law. Generic verdict branches are exercised
    # by finalize.finish for all serialized controls before this report is built.
    assert not summary['uniform_C_entrance']
    assert summary['every_infinite_word_eventually_has_fixed_bijection']
    witness, oracle, barrier = bundle['witness'], bundle['oracle'], bundle['barrier']
    lasso = certificate['lasso']
    mapping_counts = Counter(tuple(m['bijection']) if m['bijection'] is not None else None
                             for m in certificate['cyclic_component_maps'])
    maps = '; '.join(f'{list(k) if k else None}: {v} SCCs' for k, v in sorted(mapping_counts.items(), key=str))
    return f'''# Reachable LF4 settling graph — October30,2026

No readable text appeared or was sought. The fixed N6/A2 graph is COMPLETE:
{summary['nodes']} literal pair states, {summary['edges']} independently checked edges,
and all16 ordered length-two prefix pairs. Uniform entrance into C is
{summary['uniform_C_entrance']}. Every infinite common word eventually has a fixed
realized-output bijection: {summary['every_infinite_word_eventually_has_fixed_bijection']}.
These are different statements; the latter has a word-dependent settling time.
No uniform realized-output burn-in is certified here.

## Scope, clock and exact law

Owner/orchestrator step356, lane4. Start2026-10-29T23:10:06Z (October30 locally),
12600 measured-awake seconds, with1200 seconds reserved for delivery. Every
stage has a UTC/monotonic checkpoint in CLOCK.jsonl. One serial computational
worker, numerical pools1; no subagents or background helpers. The runner's
own-process priority attempt and any sandbox denial are recorded in timings.
No system/power settings, event logs or other processes were accessed.

SCOPE.json was recorded before implementation and pins the five exact named
scientific inputs. Definitions and prior outcomes were exposed; this is not
an outcome-blind experiment. No historical machines, counters, graph traversal
or census implementations were imported. No Eye arrays/read/hash/fit,
historical answer artifacts, private fixture, natural-source keys/corpora,
game data, downloads, installs, logins or research contacts/posts were used.
The98%-plus-proven-equivalence recovery gate and all model/source weights
remain unchanged. There is no new cipher SIGNAL or recovery credit.

Quantifiers: fixed N6/A2 law; every ordered pair of binary length-two prefixes
from identity reset, empty history and absent previous face; arbitrary finite
or infinite binary common continuation. Readers0/1, spare2,
S=(0 2)(1 3), complete U0=(0 2), U1=(1 3). LF4 selects
(sum of previous at most3 inputs minus current input) mod2. Emission uses
the temporary exclusion; that swap is restored BEFORE D<-D U_a.
S is metadata and is not applied in addition to the complete actions.
This matches the named definitions with no action-convention discrepancy.

Both new physical representations preserve complete histories, their lengths,
the absent sentinel and previous faces. One uses site-to-face decks; the other
uses face-to-site coordinates and inverse actions. Its direct inverse decoder
undoes exclusion and the Latin reader. There is no face normalization or
quotient: every reported cycle is already a true physical loop, order1.

## Reachable graph and the two settling conclusions

C consists of equal histories and q=(E D^-1)(p), explicitly treating two absent
faces as compatible and exactly one absent as incompatible. It contains
{summary['C_nodes']} nodes; {summary['nonC_nodes']} nodes lie outside it. Complete
transition checks verify C closure, constant E D^-1, output covariance within
C, and entry into C after the next emission when synchronized guards are both
inactive. THEORY.md proves these statements without assuming commuting actions.

There are {summary['nonC_SCCs']} non-C SCCs, including
{summary['cyclic_nonC_SCCs']} cyclic SCCs. A reachable non-C lasso is certified
below, so there is no uniform finite entrance bound into C. The raw persistent
deck map fails on {summary['raw_map_violating_edges']} reachable input edges;
constant raw deck coordinates do not imply output covariance.

Every internal edge of every cyclic non-C SCC is checked against its actual
output equality kernel. {summary['conflicting_cyclic_SCCs']} cyclic SCCs contain
incompatible output arrows. Verified full-bijection extensions are: {maps}.
No repeated-conflict lasso exists in the complete graph: any such closed walk
would lie within one SCC, contradicting its verified internal-edge map (or C).

This supports a positive infinite-word statement, rather than an inference
from finite conflict-free samples. Every infinite path eventually remains in
one SCC of the finite condensation DAG, or enters C. A tail within a cyclic
non-C SCC uses its verified internal-edge bijection; a tail entering C uses
the fixed raw deck map. Thus EACH infinite word has SOME finite settling
time and a fixed realized-tail map. This proof supplies neither a common
uniform burn-in across words nor one common map across the continuation tree.
Whether a uniform realized-tail burn-in exists is left undecided here.

## Literal lasso and the original guard witness

Lasso seed index {lasso['seed']}: prefixes
{bundle['lasso_seed']['left']} / {bundle['lasso_seed']['right']}.
Common stem {lasso['stem']}; cycle {lasso['cycle']}.
Entry node {lasso['entry']}; cycle nodes {lasso['cycle_nodes']}.
Outputs on one lap: {lasso['outputs']}.
Both complete states return exactly after one lap, including histories and
previous faces, and a second lap repeats the same outputs. Every cycle node
avoids C. Its output arrows are compatible (conflict={lasso['conflict']}), so
this lasso refutes C entrance but does not refute realized-map settling.
The entry complete states are:

```json
{json.dumps(bundle['lasso_entry'], indent=2)}
```

Independent replay of prefixes00/01 and common000101 exactly matches EVERY
historical stored state, guard, bank, output, reader and persistent update.
Outputs are {witness['left']} / {witness['right']}. After burn3 the conflicting
arrows are {witness['post_burn3_conflict']['arrows']}, at common ticks3 and5.
Thus the earlier three-letter counterexample is confirmed, while arbitrary
finite word-dependent settling is not disproved by it.

## Pre-main controls, caps and independent reconstruction

The exhaustive-word oracle checks all words of lengths0..10 for all16 prefix
pairs: {oracle['paths']} paths and {oracle['paired_physical_ticks']} arm-ticks.
Both physical representations, including complete transitions, agree exactly;
incremental forward/reverse dictionaries agree with pairwise equality kernels
from burns0/3. Length10 conflicts are {oracle['length10_conflicts']}.
Short K0/guard-off LF4 and full-state controls cover
{bundle['physical_controls']['words']} words,
{bundle['physical_controls']['ticks']} ticks,
{bundle['physical_controls']['equivariance_ticks']} relabelled transition checks,
and absent/incompatible previous faces. Noncommuting actions are a separately
labelled N3 machinery control, never an alternative N6 encoder.

Before main, the actual serialized graph/state/edge/witness pipeline exercises
an absorbing physical graph (bound0), a guard-off absorbing graph (exact
bound4), a recurrent compatible N6 cycle, a recurrent conflicting N3 control,
and mixed history lengths. Both SCC/rank algorithms agree. Report rendering,
manifest checks and reload use the same path as main. The barrier rejects
{barrier['semantic_faults_rejected']} altered-and-rehashed semantic faults:
transitions, outputs, false reset reachability, map direction, missing/duplicate
nodes/edges, false lasso/conflicts, rank/SCC/map proofs, parent proofs,
an unreachable physical component, and a false loop formed by dropping a
previous face. The latter returns decks/histories after4 ticks but changes
the left previous face from3 to2; it is correctly rejected as a physical loop.

The pilot deliberately stops after32 processed states and claims no
completeness. Its conservative full literal bound is176400 states. A20x
construction forecast is {pilot['forecast_seconds_20x']:.3f} seconds;
the frozen caps are200000 states,1GiB graph storage and4500 measured seconds
for N6 construction. Main closes the entire reachable graph below all caps.
Full graph/traces/fault carriers are ignored and SHA/size-manifested;
compact receipts and newly written code are committed.

Scientific outputs are sealed before detailed historical comparison. A second
run reconstructs from reset in an EMPTY owned directory: both physical
engines, all graph transitions, reachability/SCC/rank/map certificates, every
positive/negative witness, summaries and this entire scientific report.
Scientific files must be byte-identical; timing/priority metadata is separate.
The final independent reconstruction receipt and manifest record the result.

Optional N7 is definition-blocked: the supplied343 TEMPLATES.json contains
counts and no N7 action arrays; neither allowed note/theory supplies those
arrays. No actions were invented, no extra historical implementation was
opened, and no key scan was performed. This external definition gap does not
weaken the complete N6 conclusion. Fixed-toy results are not universal LF4
theorems or probabilities under TC8/natural sources.

Exact regeneration commands and dependencies are in REPRODUCE.md and
DEPENDENCIES.json. CHECKS.json records artifact-budget/whitespace delivery
checks. The side-lane handoff is notes/pending/step356_IDEAS_ROWS.md; shared
ledgers, AGENTS.md and research-map files were not edited.

NEXT: Determine whether the fixed N6 realized-output tails admit a uniform
burn-in using an exact partial-bijection product graph.
'''
