Step867 reproduction

All task files are under results/arc_solver_ladder_20261102. Use the absolute
owner Python, with -B, and the task-local generated/tmp and generated/cache.
common867 limits numerical libraries to one thread. The controller runs a
single serial C++ child; it starts no worker pool. Do not modify other lanes.

The input/source recipe is the SB3L_plan member of the hash-pinned
/Users/vycdev/code/NoitaEyePuzzle/results/arc_parity_20261101/generated/adapter_import_full.json.
The exact compact recipe is also preserved in SOURCE_RECIPE.json (class IDs,
constraints and metadata only; no ciphertext or plaintext). Bootstrap it with:

    mkdir -p results/arc_solver_ladder_20261102/generated/tmp results/arc_solver_ladder_20261102/generated/cache
    cp results/arc_solver_ladder_20261102/SOURCE_RECIPE.json results/arc_solver_ladder_20261102/generated/source_plan.json

Public normalized
books are read at the exact path in INPUTS.json. Those files contain source
recipes/public text, not Eye ciphertext. The generator imports only these and
the copied pure sample759 implementation. See PROTOCOL.md for the explicit FI
A27 and smaller-alphabet adapters. The historical read-only codec and decoder
are results/arc_parity_20261101/rebuild788.py and decoder788.py.

Compile, storing binaries only in ignored generated/:

    TMPDIR="$PWD/results/arc_solver_ladder_20261102/generated/tmp" clang++ -std=c++17 -O2 results/arc_solver_ladder_20261102/solver867.cpp -o results/arc_solver_ladder_20261102/generated/solver867
    TMPDIR="$PWD/results/arc_solver_ladder_20261102/generated/tmp" clang++ -std=c++17 -O2 -shared -fPIC results/arc_solver_ladder_20261102/source_sampler867.cpp -o results/arc_solver_ladder_20261102/generated/source_sampler867.dylib

Run serially, never alongside a second cohort:

    /Users/vycdev/eyeloop/venv/bin/python -B results/arc_solver_ladder_20261102/run867.py controls
    /Users/vycdev/eyeloop/venv/bin/python -B results/arc_solver_ladder_20261102/run867.py r0pilot
    /Users/vycdev/eyeloop/venv/bin/python -B results/arc_solver_ladder_20261102/run867.py r0fresh
    /Users/vycdev/eyeloop/venv/bin/python -B results/arc_solver_ladder_20261102/run867.py r1pilot

If R1 fails, stop the ladder and run r1null, scale23, scale41, diagnostics using
the same command prefix. If it passes, run r1fresh and build/freeze R2 before
drawing that rung's plants; do not silently invent an R2 success. There is no
R2+ search implementation or gate unless the actual receipts say it was built.
The report and pending handoff state which stages actually ran.

The original fixed START is preserved in common867. For a new timed study,
copy this task to a new task directory, change only the execution START and
record that clock-only adapter before running; preserve scientific seeds,
caps, solver, source, and success rules. A seed replay within the task can be
performed without resampling or rerunning searches:

    /Users/vycdev/eyeloop/venv/bin/python -B results/arc_solver_ladder_20261102/verify867.py --regenerate

This reconstructs all recorded source/key/ciphertext packets, verifies hashes,
and checks every completed witness with the separate physical encoder and the
historical inverse-location decoder. The code does not inspect Eye inputs.
All cohort outputs are hash-sealed before that cohort's plaintext grades are
read. Input/answer separation is procedural, not OS-enforced experimenter
blinding. R0/oracle probes explicitly supply their listed action components.

GENERATED_MANIFEST.json pins ignored bulk and binaries after processes exit.
FREEZE/REPAIRS receipts retain preplant model-building repairs and the
counters-only R1 progress addition. Historical results are never overwritten.
