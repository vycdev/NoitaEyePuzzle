# Reproduce step 869

Use `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12, NumPy, SciPy,
OR-Tools) and Apple clang++. No installation was needed. All numerical pools
are fixed to one thread; run at most two numerical processes at once.

Preserve the delivered run. For replay from seeds, copy the task into an empty
sibling results directory, set `common869.START` to the new execution UTC, and
retain the scientific seeds. Create `generated/tmp` and `generated/cache` first.
All bulk and caches belong there. Input paths and hashes are in INPUTS.json.
The public book file is read from the named lane-1 clone; never write there.
The synthetic prefix tree comes from committed step868 metadata. No raw Eye
file, private fixture or other-clone source packet is needed.

Build these task-local libraries with TMPDIR set to the new generated/tmp:

```
clang++ -std=c++17 -O2 -dynamiclib D/native869.cpp -o D/generated/native869.dylib
clang++ -std=c++17 -O2 -dynamiclib D/detector869.cpp D/independent869.cpp -o D/generated/observe869.dylib
clang++ -std=c++17 -O2 -dynamiclib D/source_native869.cpp -o D/generated/source869.dylib
```

The final native source contains all historical and finite-startup entry points.
Copy the first library to `native869_mass.dylib`, `native869_refine.dylib` and
`native869_finite.dylib` under the same generated directory. The original run
compiled those names as entry points were added; file bytes can differ while
the algorithms and seeded outputs agree.

For each entry below, launch the owner's absolute Python with:

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py D/ENTRY.py
```

Run in order:

1. `stage1_869.py`: 441 exhaustive stationary controls and the sole64-packet
   fixed-key source-correlation experiment. Final source draws are not repeated
   or retuned after the startup correction.
2. `stage2_869.py` and `mass869.py`, at most concurrently: original labelled
   stationary/redraw screening and exact stationary prior samples.
3. `bounds869.py`, then `extended869.py`: separate combinatorial bounds,
   expanded stationary low-depth search and fresh-key confirmations.
4. `controls869.py` and `recheck869.py`, at most concurrently: real final-label
   fault path; fresh stationary control keys; independent observer recount of16
   balanced existing source packets and every observed CMm5 corner.
5. `boundary869.py`: 1224 fresh exhaustive startup controls,32 native finite
   count checks,128 finite-bound checks, and the corrected exact kernel
   expectation for the same eight source-experiment keys.
6. `finite_mass869.py` and `finite_search869.py`, at most concurrently: fresh
   seed namespaces after the finite-reset correction. These final receipts,
   not the stationary screen, determine feasibility and the prior calculation.
7. `merge_candidates869.py`: recheck the24 earlier stationary finalists on64
   fresh keys each with exact finite reset counts; merge with the24 finite-pass
   confirmations. No earlier stronger candidate is discarded.
8. `close869.py`, then `deliver869.py`: rebuild the verdict from serialized
   finite search rows, write the report/pending rows, and refresh manifests.

The final search supplied no eligible sampler, so the prescribed stage2
NO_BANK_FOUND exit skips pilot and main. No I_BANK description, power result,
main-cohort p value or main-cohort percentile is substituted by calibration.
The finalizer retains all label branches, exercised in LABEL_FIXTURES.json.

`kernel869.py` computes exact finite-state iid probabilities and exact finite
reset expected counts, evaluated in Float64. `native869.cpp` independently
enumerates local plaintexts and implements the integer-residue gap2–4 kernels.
`decoder869.py` uses inverse card locations. Detector/recount sources are
task-local copies of868's separately written brute-force and previous-occurrence
observers. Raw and merged closure counts are uncapped. Detector capacity is
asserted, never silently truncated.

The four Eye receipts are the complete actual-input allowlist. Everything else
is public source text, declared synthetic geometry or synthetic controls.
Gap2, gap4, gap9 and all bank fitting are post hoc. All conclusions remain
conditional on the map/site equalities. See REPAIRS.json for every correction;
none authorizes an Eye recovery run or changes the owner's recovery gate.
