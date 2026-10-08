# CLI audit revision v2 execution

Status: `EXECUTION COMPLETE`; the frozen runner finished with exit code 0 on
2026-10-08. The exact C++ source, driver, input pins, and menus are recorded in
[STARTED.md](STARTED.md). The run used synthetic inputs only.

The C++ source SHA-256 was
`d99205664811b47c49fdf3de4f15bb0172c50a395613b68b854437427a21b5d9`;
the frozen driver SHA-256 was
`5dae11d3c50ac82271d74236103bd927bf725ea1c2c100bdc95b11be48056369`.
The run summary records the compiled executable and standard eight-body
synthetic scan input hashes. All five positive CSV input hashes were frozen
before execution and are repeated in `RUN_SUMMARY.json`.

## Planted positive gate checks

Every saved positive body stream was passed through the C++ gate at its own
planted `B` and requested cap. All five were retained by the necessary bound
(`bound <= m`) and independently decoded to the exact saved complete-block
plaintext vector.

| B | m | Bound | Output triples recovered | Gate result |
|---:|---:|---:|---:|---|
| 17 | 20 | 20 | 901 | unknown / not excluded; exact round trip |
| 101 | 26 | 26 | 909 | unknown / not excluded; exact round trip |
| 200 | 30 | 19 | 800 | unknown / not excluded; exact round trip |
| 457 | 30 | 15 | 914 | unknown / not excluded; exact round trip |
| 914 | 30 | 15 | 914 | unknown / not excluded; exact round trip |

The full per-positive group witnesses and vectors are in
`positive_gate_B*.witness.tsv`; source inputs and full plaintext/body vectors
are in `positive_B*.json`.

## Exhaustive small controls

The driver compares the factor bound to exact brute-force minima over all
`6^2` or `6^3` global axis assignments. It checks widths 2, 3, and 4 in both
two- and three-body cases. The streams contain outputs whose source digits
cross body boundaries, and each has an incomplete suffix of the complete
concatenation. The suffix is ignored globally; no body boundary resets a
block. Every comparison passed (`group_bound <= exact_global_min`), and every
saved C++ group witness vector was reconstructed independently from the
small input and its saved axis assignment. Results are in `RUN_SUMMARY.json`;
full per-group vectors are in `control_*.witness.tsv`.

## Separate fixed-formula full-width sweep

The unrelated deterministic formula stream of body lengths
`98,102,117,101,136,123,118,119` was scanned for every integer `B=1..914` at
cap 30. This stream is a bound-checking fixture, not a planted positive.
It produced 906 exclusions and eight `UNKNOWN_NOT_EXCLUDED` widths:
`3,9,15,24,27,30,39,45`. This sweep does not override the successful gate
checks on the five separate planted positive streams above.

Per-width summaries include the bound, every maximizing dependency group,
and that group's minimizing axis assignment. `fullsize_scan.witness.tsv`
contains each dependency group's exact support-minimizing witness, its
support symbol set, and full output vector. The bound is necessary only:
`bound > m` excludes the specified shared codebook size, while
`bound <= m` remains unknown unless a concrete round trip is independently
known.
