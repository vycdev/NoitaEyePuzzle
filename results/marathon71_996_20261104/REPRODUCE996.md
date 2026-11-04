# Reproducing the synthetic receipts

Use /Users/vycdev/eyeloop/venv/bin/python (Python3.12); numpy is needed only
by the unchanged null wrapper. clang++ with C++17 builds the two ignored
dynamic libraries. No installation was needed. Common.py forces numerical
libraries to one thread and directs temp/cache writes into the owned generated
directory. At most two workers may run; the census itself is serial.

Historical stage order is recorded in CLOCK.jsonl and commit markers. Never
rerun the consumed Eye searches. Markers deliberately reject a second actual
call. The freeze files are scientific commitments; do not regenerate them
over the saved receipts. Replaying exposed synthetic plants earns no fresh
gate credit.

All source books are public Gutenberg text, with exact URLs and raw/normalized
hashes in SCREEN_SOURCES996 and GATE_SOURCES996. Missing inputs can be fetched
from those exact URLs, normalized by the frozen m71_996_sources.fetch function
and authenticated before synthetic-only replay. Recreate the986-conditioned
source using m71_996_source.packet(alpha,book,recorded_source_seed), and the
frozen model with its recorded key; all actual source attempts are0. The
packet metadata stores every literal public-book window for separate replay.

Regenerate fixed C++ tables directly from the literal NAMES/STEPS constants in
m71_996_models.py, not from plaintext. The retained986 sweep loop is byte-
identical after the two name substitutions specified in FRAMEWORK_REUSE996.
Compile with the frozen files and owned temp/cache variables:

    clang++ -O3 -std=c++17 -dynamiclib scripts/m71_996_sweep.cpp -o results/marathon71_996_20261104/generated/sweep.dylib
    clang++ -O3 -std=c++17 -dynamiclib scripts/m71_996_null_kernel.cpp scripts/m71_996_null_detect.cpp -o results/marathon71_996_20261104/generated/null.dylib

The production binary SHA pins are platform/build specific. Compiler output
must not silently replace a frozen library before a current call. For
synthetic-only inspection, separate decode/re-encrypt methods in
m71_996_reference.py need no compiled library or production model import.
CONTROLS996 records every small exhaustive range and the final-symbol tests.
PILOT/GATE_GENERATED996 and CALLS996 record all full-domain input names;
PILOT/GATE_OUTPUT_SEAL996 authenticates their complete outputs before grading.

RECOUNT996 authenticates saved coverage rather than launching a new Eye
census. Its arithmetic replay checks all synthetic survivor keys and literal
source windows; its retained-null audit reads saved packets solely for
certificate validation. The audit command requires the ignored bulk from
GENERATED_MANIFEST996; missing bulk is not reconstructed from historical
plaintext answers. Source/public-key seed recipes and the standalone synthetic
generator are enough to regenerate exposed synthetic packets explicitly.
