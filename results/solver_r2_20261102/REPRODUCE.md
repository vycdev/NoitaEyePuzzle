Step874, synthetic only. Start 2026-11-02T02:40:19Z; four-hour cap.
All commands run from this clone. Use the absolute owner Python. No command
imports Eye data or the historical wrapper chains which load Eye receipts.
All new binaries, model tables, inputs, answers and outputs are ignored bulk.

Prepare (the generated source plan is an exact copy, not an Eye read):

    mkdir -p results/solver_r2_20261102/generated/tmp results/solver_r2_20261102/generated/cache
    cp results/arc_solver_ladder_20261102/SOURCE_RECIPE.json results/solver_r2_20261102/generated/source_plan.json
    TMPDIR="$PWD/results/solver_r2_20261102/generated/tmp" clang++ -std=c++17 -O2 results/arc_solver_ladder_20261102/solver867.cpp -o results/solver_r2_20261102/generated/base
    TMPDIR="$PWD/results/solver_r2_20261102/generated/tmp" clang++ -std=c++17 -O2 results/solver_r2_20261102/solver874.cpp -o results/solver_r2_20261102/generated/solver874
    TMPDIR="$PWD/results/solver_r2_20261102/generated/tmp" clang++ -std=c++17 -O2 -shared -fPIC results/arc_solver_ladder_20261102/source_sampler867.cpp -o results/solver_r2_20261102/generated/source_sampler867.dylib
    TMPDIR="$PWD/results/solver_r2_20261102/generated/tmp" clang++ -std=c++17 -O2 -shared -fPIC results/flat_arm_redteam_20261030/core751.cpp -o results/solver_r2_20261102/generated/core751.dylib

Run serially, with this prefix:

    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/key_selected_return_20261031/boot754.py

Append these scripts/arguments in order:

    results/solver_r2_20261102/study874.py anchor
    results/solver_r2_20261102/tiny874.py
    results/solver_r2_20261102/information874.py
    results/solver_r2_20261102/controls874.py
    results/solver_r2_20261102/campaign874.py pilot
    results/solver_r2_20261102/campaign874.py curve
    results/solver_r2_20261102/campaign874.py rung
    results/solver_r2_20261102/control_supplement874.py
    results/solver_r2_20261102/finish874.py

Do not rerun a timed study under the old START: a newly authorized reproduction
must write its new clock start explicitly and preserve this study's receipts.
The two anchor packets are regenerated from867's recipe/seeds and compared
read-only against lane2's exact r1pilot input packets. No historical answers
are opened; our regenerated synthetic answers are stored separately.
Source books are at the exact public normalized books.json path in source874.
The K0 control reads the exact pinned bridge rehearsal packet path in controls874.
Public sources are local; no install/download or network research is needed.

The detector is core751.cpp's discover routine unchanged. Only the pure merge
function is extracted unchanged by AST from kernel768.py. This avoids running
its module's imports. Models use all same-language public books except the
plant's source book; every model's split and binary hash is recorded. Finnish
folding and source Gibbs sampler are unchanged from867. The source is an
order-three Gibbs construction with imposed classes, not untouched prose.

Production P stores reciprocal action-image masks, walks every observed card
forward/backward across complete bodies, applies bank observations and hard
class information where authorized, and shrinks images only at forced sites.
Unknown commit letters use the union of all legal action-image domains. No
reusable outside-bank nogood cache or separate sparse edge solver was built.
PE/PEL detected classes are soft because the calibration precision is below1.
PO is explicitly an oracle and cannot supply realistic rung/recovery credit.

Sealing is output-file hashing before the grading functions receive plaintext
answers. This is procedural input separation, not OS-enforced agent blinding.
Supplied actions are explicitly opened by the packet serializer. No Eye is
read, hashed, fitted or decoded at any rung, and no owner gate is run.

The retained solver source includes the first/second-witness timing counters
added after the curve and before the fresh rung. `rung_timing874.py` was the
one-time adapter in this run; it also ran a supplied-key real-path check.
For a new reproduction the retained source already has those counters, so do
not run that one-time adapter again. The exact pre-rung curve source can be
reconstructed without changing tracked files by reversing `RUNG_TIMING_PATCH.diff`
into generated/curve_solver874.cpp and compiling that file for the curve.
The patch only records times and serializes the two extra numbers; it changes
no domain, branch order, completion rule or selected witness. Fresh rung grades
use first-witness time, while whole-case time includes continued second search.

`TINY_PRE_COUNTER_FIX.json` preserves the initial six-catalogue independent
recount (key seeds874920000+j, text seeds874921000+j). The primary fresh
catalogues use874930000+j and874931000+j and additionally validate the raw
distinct-plaintext counter. The independent counts, retention and SAT/UNSAT
values were correct before the counter fix; its mislabeled raw field was not.
