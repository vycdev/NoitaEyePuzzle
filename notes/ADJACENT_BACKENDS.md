# Alternate exact adjacent-rotation backend calibration

cvc5 1.4.1 recovers the revised 11-card hidden-key calibration with wholly
withheld predictions. Its eager CaDiCaL mode recovers the exact relative
initial order and all 31 withheld positions in 4.074 seconds; its eager
internal MiniSat mode does the same in 25.108 seconds. Both modes return
unknown on the 83-card prefix-matched frozen-codebook positive at the
configured 120-second limit (120.753 and 120.014 seconds observed).
There is no Eye solver attempt or Eye plaintext in this artifact.

The source is `scripts/adjacent_rotation_bv.py`, owned separately. It was
not edited in this lane. The source exports its original exact QF_BV
constraints, with unknown `X0_0` through `X0_(N-1)` and a free initial
pointer `T0`. It fixes only the valid cyclic coordinate gauge `X0_0=0`.
The key permutation and actual plaintext ranks are absent from the
exported formulas. Registered plaintext comparisons use the revised
suffix policy: each comparison omits its first plaintext column.

## Formula transfer and exact syntax conversion

The [official Python documentation](https://cvc5.github.io/docs/latest/api/python/python.html)
describes the pip package and base API. The benchmark follows the official
[InputParser](https://cvc5.github.io/docs/latest/api/python/base/inputparser.html),
[Command](https://cvc5.github.io/docs/latest/api/python/base/command.html), and
[SymbolManager](https://cvc5.github.io/docs/latest/api/python/base/symbolmanager.html)
APIs to load declarations/assertions and extract their declared terms.
It sets QF_BV explicitly, invokes the assertion commands, and calls
`checkSat()` once. Time limits and bitblasting/SAT options follow the
[official options documentation](https://cvc5.github.io/docs/latest/options.html).

The official CPython 3.12 Windows x86-64 wheel was installed only in
`C:\Users\Vycto\AppData\Local\Temp\noita_cvc5_backend`:

```powershell
python -m pip install --only-binary=:all: --no-deps --target C:\Users\Vycto\AppData\Local\Temp\noita_cvc5_backend cvc5==1.4.1
```

The exact wheel name and its [PyPI release-file hash](https://pypi.org/project/cvc5/1.4.1/#files)
are recorded in the archived result.

No system installation, GUI, or source build was used. This wheel supports
CaDiCaL and internal MiniSat; trying to select Kissat reports that this
binary was not built with Kissat support. No standalone Bitwuzla or
Boolector executable was available on PATH.

The N11 export has a Z3-specific indexed `at-most` node for the 11
codebook Booleans. cvc5 does not parse that extension. The benchmark
replaces just this node with the conjunction, for every five-element
subset, of the clause that at least one selected Boolean is false.
All 2,048 valuations independently verify its equivalence to a support
bound of four. This adds 462 exact Boolean clauses and preserves QF_BV.
Both original and portable formula hashes are recorded. The frozen N83
export has no cardinality extension and undergoes no syntax conversion.

## Calibration fixtures and interpretation

The N11 fixture has seed 8304101, an unknown shuffled order and unknown
four-position codebook, 146 training events, four registered suffix
comparisons totaling 19 equal columns, and a wholly withheld 31-event
stream. Both successful cvc5 modes extract the complete coordinate key
and pointer before loading fixture truth. The resulting physical key is
checked by materialized-list decoding, re-encoding, flat decoding, and
an independent absolute card-to-slot simulator. All 177 events in the
five available streams replay exactly. The true key and withheld ranks
are used solely for this post-model calibration check.

The N83 fixture has seed 8305102. Its declared position set is frozen at
`{0,33,34,...,58}` before encryption, corresponding to space and A through
Z under an ASCII-minus-32 interpretation. These random planted position
sequences are calibration data, not recovered natural-language text.
The first eight streams provide 914 events, 825 distinct prefix-trie
edges and 29,973 retained future-live position variables. Their ten
registered suffix comparisons contribute 122 equal columns. The final
113-event stream (`east5`) is wholly withheld from the formula. The plant
also matches every pairwise literal ciphertext-prefix length of the Eye
source, by unifying plaintext classes at prefix-trie nodes and requiring
distinct codes for sibling branches. Neither that source-prefix
matching nor the frozen alphabet supplies the actual planted key.

The default lazy cvc5 mode times out on N11: 30 seconds with the optional
gap-3-to-12 strengthening, and 120 seconds with only the two-gap relation.
Eager bitblasting resolves that small positive. Both N83 modes are bounded
at a configured 120,000 milliseconds per query. A timeout is an unknown
solver outcome, not an impossibility certificate or an Eye exclusion.
Successful N11 recovery does not establish blind tractability at N83.

## Reproduction contract

`results/adjacent_backend_benchmark.json` is optional archived solver
telemetry: timing and solver version are preserved, not regenerated in
the deterministic default pipeline. The saved SAT coordinate models
can be replayed without either solver dependency:

```powershell
python scripts/adjacent_backend_benchmark.py --replay-result results/adjacent_backend_benchmark.json
```

To regenerate the source formulas with the separately owned exporter:

```powershell
python scripts/adjacent_rotation_bv.py --solver-case small --window-policy suffix --return-gap-max 0 --build-only --export-smt2 C:\Users\Vycto\AppData\Local\Temp\noita_adjacent_bv_small_g0.smt2
python scripts/adjacent_rotation_bv.py --solver-case plant --window-policy suffix --return-gap-max 0 --codebook-prior ascii32-upper-space --match-prefixes --build-only --export-smt2 C:\Users\Vycto\AppData\Local\Temp\noita_adjacent_bv_ascii_prefix83_g0.smt2
```

These exports require the separately isolated Z3 installation. Then an
optional cvc5 trial is:

```powershell
python scripts/adjacent_backend_benchmark.py --formula C:\Users\Vycto\AppData\Local\Temp\noita_adjacent_bv_small_g0.smt2 --case small --timeout-ms 120000 --option bitblast=eager --output C:\Users\Vycto\AppData\Local\Temp\noita_cvc5_small_g0_eager.json
python scripts/adjacent_backend_benchmark.py --formula C:\Users\Vycto\AppData\Local\Temp\noita_adjacent_bv_ascii_prefix83_g0.smt2 --case ascii-prefix83 --timeout-ms 120000 --option bitblast=eager --output C:\Users\Vycto\AppData\Local\Temp\noita_cvc5_ascii_prefix83_g0_eager.json
```

The second exact mode adds `--option bv-solver=bitblast-internal` and
`--option sat-solver=minisat` to these commands. All new saved output is
UTF-8 with LF line endings.
