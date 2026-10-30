# Step 485 reproduction

Run from the repository root on Python 3.12 with existing PySAT 1.9.dev17,
CaDiCaL195, and no additional package. The original interpreter was
`/Users/vycdev/eyeloop/venv/bin/python`. No network, game data, corpus or Eye input
is used. All generated data is ignored and belongs to this result tree.

The byte-identical `baseline_274.py` is a source library ONLY. Do not execute its
historical command-line driver: it contains unrelated old paths and settings.
`experiment.py` instruments its `_solve` function equally in both arms and
replaces only the proved forward fanout in the variant. No other completed or
ongoing task products are inputs. `PROTOCOL.json` pins every scientific source,
the emitted instrumented sources, preparation and barrier. Post-freeze delivery
helpers are separate from those sources.

Original scientific commands, in order, were:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_sparse_trajectory_factorization_20261030/experiment.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_sparse_trajectory_factorization_20261030/experiment.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_sparse_trajectory_factorization_20261030/experiment.py main
```

Preparation was corrected before freeze; `PREPARATION_DEFECTS.json` and ignored
`generated/preparation_attempt1/` preserve the first attempt. Scientific sources
have not changed since the final freeze. Original UTC start and hard deadline
remain in the frozen harness: these commands are historical execution commands,
not a request to repeat searches after the deadline. Timing cannot be reproduced
exactly on a shared computer. Each arm used one scientific child, one numerical
thread, seed485, first complete witness and a 300s whole-arm cap. Both arms were
serial and order alternated. Every child was joined or terminated.

`TIMING_RECEIPTS.json` preserves the original output metadata, keys, all phase
times/counters and persistence receipts compactly. It omits only full Boolean
models and semantic auxiliary tables, which are reconstructed exactly from the
sealed complete keys: assign every physical semantic literal, then propagate
binary clauses to extend all retained sequential exactly-one chains. The
archive procedure checked byte-for-byte equality with all original assignments
and output hashes. This uses no SAT solve or replacement timing.

To regenerate all eight packets, all sixteen original CNFs and all complete
outputs from committed compact receipts into NEW empty owned directories, and
verify sizes, raw DIMACS certificates, numerical tables and the report:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_sparse_trajectory_factorization_20261030/delivery_verify.py results/cycle3_sparse_trajectory_factorization_20261030/generated/replay_from_receipts_1 --from-receipts --check-note --offline
```

The destination AND its sibling ending `_receipt_source` must not exist. Choose
a new destination name for another reconstruction. `--offline` records a new
deterministic-reconstruction clock and removes only the expired historical
research-clock check; the command has no solve call. The frozen protocol and
original timing/output hashes remain unchanged. The helper writes fresh delivery
audit summaries and a deterministic metrics table; keep original tracked receipt
versions when comparing an archived checkout. It requires several hundred MB
for two sets of CNFs and witnesses and may take about a minute.

For a direct reconstruction from still-present ignored main outputs, omit
`--from-receipts`. No file outside this task tree is needed beyond the named
report and installed Python/PySAT. An original timing is immutable evidence,
whereas packet/CNF/certificate reconstruction is deterministic evidence.

`GENERATED_MANIFEST.json` records SHA-256 and byte size for every retained ignored
bulk file, including original CNFs/outputs, preparation faults, pilot, main and
empty reconstructions. Native binaries and native compiler outputs are not
needed; pre-freeze Python syntax-check bytecode is retained under ignored storage.
Report persistence is separately recorded in `.persistence.json` files and the
all-metrics table, outside each arm's whole boundary. The boundary includes
packet read, formula build, DIMACS write, solver load/search, extraction, raw
Boolean/physical/semantic audit, CNF hash and child return/join overhead.

The independent closed counts use K=sum of complete legal action counts, L=sum
of each observed face's last tick index in each body, M=144, N=20 and A=6:

```text
B variables = 2K-A + AN(2N-1) + 3N²-2N + L(2N-1)
B clauses   = 3K-3A + AN(3N-3) + NK + 2N(3N-3) + M + L(N²+3N-3)
V-B vars    = 3A(2N+1) + 3L
B-V clauses = (N²-10N-3)L - 9AN - 3K
```

These are independently compared with the DIMACS headers AND literal counts,
then every sealed full model is tested against the serialized clauses. There
are no uniqueness, language, recovery-gate, Eye-bit or family-exclusion claims.
