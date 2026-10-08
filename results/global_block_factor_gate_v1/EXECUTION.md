# Execution record

## Status

`EXECUTION COMPLETE` for the frozen synthetic-only model in
[STARTED.md](STARTED.md). The final controlled run completed with exit code 0
on 2026-10-08. It compiled the frozen C++ source with the system Clang and ran
the two-/three-body exhaustive controls, five synthetic round trips, and the
full 1..914 width sweep. No real screen or corpus material was read.

Frozen SHA-256 pins:

- C++ checker source: `78158a0fa8e133707fb2e54aa43938b96c32d9d38bfe93377cb277ed72f8d3d2`
- Control and fixture driver: `7936b69dd79cab39adfe80f202351a783029ed446ec4813c7c3517f5462a4287`
- Eight-body synthetic scan input: `8da63e2b5fe8be3cc6c77747bf96f2bedafbbe9bd5c8833b3c349c2052ae8871`
- Compiled checker: `8045c4cad81a87a5251fe48e7ba49fe0a47c354fe792b90c137c50c5b12ff29f`

## Bound and decision

For a fixed width `B`, let `G` range over the output positions whose three
source digits use the same set of body variables. Let `s_G(a)` be the number
of distinct output symbols at those positions under an assignment `a` of the
six slot permutations to variables in `G`, and let
`g_G = min_a s_G(a)`. The reported lower bound is `L(B)=max_G g_G`.

Every global assignment restricts to one of the enumerated assignments for
each `G`. Its whole output therefore contains at least `g_G` distinct values
for every group, and at least `L(B)` overall. Consequently `L(B)>m` excludes
a shared codebook of size at most `m`. `L(B)<=m` is reported as
`UNKNOWN_NOT_EXCLUDED`; the checker does not solve the coupled joint-axis
problem in that case. Minima are exact because each group has arity at most
three and the program enumerates all `6^arity` assignments.

The source digit stream uses fixed body order, transforms each source triple
with that body's one slot permutation, concatenates all transformed digits,
and extracts complete global blocks of `3B` digits. It ignores only the
incomplete suffix of the full concatenation. The tested scope is forward-only
and finite: this run covers exactly `B=1..914`. The result does not bound
larger `B`, another body order, another phase, or a different model.

## Small exact controls

The Python harness independently enumerated every `6^b` global axis
assignment (`b=2` or `3`) and compared the resulting exact minimum global
support to the C++ group bound. It also independently reconstructed every
saved group witness vector from its source bodies and axis assignment. All
comparisons passed. The selected widths cross body boundaries, and each case
has a trailing incomplete global block that is ignored as specified.

| Control | B | Group bound | Exact global minimum | Output triples | Ignored digits | Result |
|---|---:|---:|---:|---:|---:|---|
| two body | 2 | 2 | 3 | 4 | 3 | pass |
| two body | 3 | 3 | 3 | 3 | 6 | pass |
| two body | 4 | 4 | 4 | 4 | 3 | pass |
| three body | 2 | 2 | 3 | 4 | 3 | pass |
| three body | 3 | 2 | 2 | 3 | 6 | pass |
| three body | 4 | 2 | 4 | 4 | 3 | pass |

## Full-size synthetic scan

The fixed synthetic input has body triple lengths `98,102,117,101,136,123,118,119`
(914 triples / 2742 digits total). Its values follow the frozen deterministic
formula in `STARTED.md`. At cap 30, the exhaustive scan excluded 906 widths
and returned `UNKNOWN_NOT_EXCLUDED` for `B=3,9,15,24,27,30,39,45`. Those eight
survivors are only survivors of this necessary bound on this synthetic input;
they are not positive decodes.

| B | Group bound | Output triples | Dependency groups | Decision at cap 30 |
|---:|---:|---:|---:|---|
| 17 | 83 | 901 | 15 | excluded |
| 101 | 74 | 909 | 15 | excluded |
| 200 | 82 | 800 | 7 | excluded |
| 457 | 59 | 914 | 9 | excluded |
| 914 | 64 | 914 | 8 | excluded |

The summary for every width is in `fullsize_scan.summary.tsv`. Exact
minimizing group assignments, support symbol sets, and full group output
vectors are in `fullsize_scan.witness.tsv`.

The initial source-byte pin could not be reconstructed exactly after the
later summary-column edit; see [SOURCE_RECOVERY_NOTE.md](SOURCE_RECOVERY_NOTE.md).
Use the separately frozen and rerun checker under
[`cli_audit_revision_v2`](cli_audit_revision_v2/EXECUTION.md) for the verified
per-width maximizing-group columns and planted-positive gate checks.

## Synthetic positive round trips

For each selected `B`, the harness made a deterministic plaintext vector
whose symbols are in `0..m-1`, applied the global fractionation layout, split
the resulting digit stream at the fixed body boundaries, and inverse-applied
the selected per-body axes. Decoding those synthetic bodies recovered the
entire complete-block plaintext prefix exactly; no random resampling was used.

| B | m | Recovered output triples | Complete blocks | Ignored digits | Result |
|---:|---:|---:|---:|---:|---|
| 17 | 20 | 901 | 53 | 39 | pass |
| 101 | 26 | 909 | 9 | 15 | pass |
| 200 | 30 | 800 | 4 | 342 | pass |
| 457 | 30 | 914 | 2 | 0 | pass |
| 914 | 30 | 914 | 1 | 0 | pass |

Each complete input vector, plaintext output vector, axis selection, and
body values is saved in the corresponding `positive_B*.json` file. The
executable accepts a stable text input consisting of one comma-separated body
length line followed by one comma-separated `0..124` value line per body;
its arguments are `INPUT B_CSV CAP OUTPUT_PREFIX`.
