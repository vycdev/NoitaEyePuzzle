# Reproduce in a fresh repository-local isolated checkout, preserving all historical receipts.
# Use Python3.12 numpy/scipy, Node, clang++. No package install/download needed.
# PROTOCOL, CLOCK_BASE and freeze hash must exist with current replay clock metadata.
# All Python calls disable bytecode; public pins read from NOITA_DATA_ROOT (original repository).
# One compute worker at a time suffices. Production overlapped null with synthetic stages, <=6active workers/threads.
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export UV_THREADPOOL_SIZE=1
python -B scripts/repeat_map_redteam_rebuild_20261029.py
python -B scripts/repeat_map_redteam_null_analysis_20261029.py prepare
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_null_20261029.cjs pilot
python -B scripts/repeat_map_redteam_null_analysis_20261029.py pilot
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_null_20261029.cjs main
python -B scripts/repeat_map_redteam_null_analysis_20261029.py main
python -B scripts/repeat_map_redteam_null_audit_20261029.py target
python -B scripts/repeat_map_redteam_null_audit_20261029.py pilot
python -B scripts/repeat_map_redteam_null_audit_20261029.py main
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_synthetic_20261029.cjs packing
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_synthetic_20261029.cjs power
python -B scripts/repeat_map_redteam_precision_20261029.py power
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_synthetic_20261029.cjs main
python -B scripts/repeat_map_redteam_precision_20261029.py main
python -B scripts/repeat_map_redteam_precision_20261029.py verify
python -B scripts/repeat_map_redteam_control_audit_20261029.py
TMPDIR="$PWD/results/repeat_map_redteam_20261029/generated" clang++ -O3 -std=c++17 scripts/repetition_fingerprint_20261029.cpp -o results/repeat_map_redteam_20261029/generated/fingerprint
python -B scripts/repeat_map_redteam_mechanism_20261029.py
node --single-threaded --v8-pool-size=1 scripts/repeat_map_redteam_io_audit_20261029.cjs
python -B scripts/repeat_map_redteam_closeout_20261029.py
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
python -B scripts/check_artifact_budget.py

# Production Node also disabled concurrent recompilation, marking and sweeping.
# The interrupted production main used repeat_map_redteam_null_resume_20261029.cjs,
# then repeat_map_redteam_null_resume2_20261029.cjs after a second interruption.
# The original4000s stage allocation is exceeded; its separately hashed amendment
# preserves the owner10800s task cap and all statistical draw settings.
# It requires the preserved main_trace_interrupted.jsonl and INTERRUPTION_RECOVERY.json,
# replays the existing prefix under identical seeds, and appends only missing draws.
# See the recovery receipt for the original trace hash and exact checks.
# All interruption/replay time remains charged to the original task clock.
# Do not overwrite published frozen outputs; use fresh result storage for replay.
# Source/key seeds, fresh trial ranges, pilot/main chain settings and source pins are committed.
