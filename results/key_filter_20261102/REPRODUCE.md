# Reproduce step905

One worker and one-thread numerical libraries; no subagents. Working directory
is the repository. All temporary files and caches are under generated/ here.
Use `/Users/vycdev/eyeloop/venv/bin/python -B` (no shell python alias).

1. Make generated/tmp and generated/cache. Compile count905.cpp with
   `clang++ -O3 -std=c++17 -dynamiclib` to generated/count905.dylib, setting
   TMPDIR to this task's generated/tmp. No Boost dependency or package install.
2. `run905.py controls`, `run905.py pilot`, `run905.py main`, in that order.
   The script builds only the two exact named historical native sources into
   this task's generated/, uses committed native879 and independent decoder879,
   and never calls any historical actual-input loader. Full seeds are literal
   in the script and recorded per generated row. Control BUILD_ROUND=2 is final;
   round0 stopped at a K adapter missing-field error; round1 stopped on an
   uncaught expected wrong-origin mutant exception. BUILD_ROUND=2 is final,
   with fresh control seeds and both incomplete cohorts uncredited.
3. Check every required cell in CONTROLS.json is64/64 and all four final-label
   mutants are caught. Check PILOT exclusion_reachable before MAIN/Eye grading.
   Write FREEZE.json with hashes of the final prose, counter, null rule/runner,
   stage5 script and native counter binary, then commit before stage5.
4. `eye905.py` reads only committed data/derived/messages.json, once, and runs
   exactly one counter per machine/alphabet. It excludes c0, preserves named
   order east1,west1,east2,west2,east3,west3,east4,west4,east5, and emits counts
   only. It refuses to overwrite EYE_COUNT.json. It must not be rerun in this
   study; a later reproduction requires separate owner direction/destination.
5. `finish905.py` rebuilds report/ledger/map entry and the owned generated
   manifest. Rebuild/test the map, stage only this study plus authorized ledger,
   folded pending deletions and map, run check_artifact_budget.py, commit/push.

Dependencies: Python3.12 standard library, installed NumPy for unchanged public
759 source generation, clang++17, node only for repository map tests. No new
packages. Public normalized books come from the named copied books.json. REAL
synthetic equality plans come from the explicitly allowlisted lane2 directory
when absent locally. Other clones and all historical result directories are
read-only. The full REAL plan is used by the unchanged public-book 759 sampler,
not merely the opening equalities. Source seed convention remains historical885;
fresh key seeds and core RNG seeds are specified in run905.py. Key draws have
the committed uniform bank/deck/origin law and committed action sampler; the
adapter supplies a fresh independent uint32 core seed rather than reusing879's
trial-to-seed hash. No actual input is used to tune any choice.

The exact count concerns a proved necessary prefix-filter relaxation. It does
not enumerate all action schedules consistent with the entire ciphertext.
Free-framing bounds and conditional bank/label bit allocation are defined in
FILTER.md. Floating log2 values summarize exact integer counts or integer
bounds; zero is decided only by exact arithmetic and exact matching.
