# Exact reproduction — step789

Python3.12 standard library and Apple clang++ are sufficient. No package install,
network access, Node, Eye input or game data is needed. Run from the repository
root. The sole external data object is the read-only public export at
`/Users/vycdev/code/NoitaEyePuzzle-lane3/results/word_alphabet_20261031/generated/books.jsonl`.
It must be8,551,044 bytes with SHA256
`cb419cdf12d4d6508ec76def5f1083be8c815359911cf3258322bbc3f47d2ad3`,
as declared by786's committed GENERATED_MANIFEST.json. Missing/mismatched
input is INPUT_INCOMPLETE, not a zero result; do not fetch a replacement.

The public export contains already-normalized text; there is no new normalization
of original book files. Book-source paths/hashes inside the export are metadata,
not additional files read by this run. BOOK files record actual normalized text
SHA256, source-span SHA256 and codepoint/token offsets separately.

The frozen independent core is retained verbatim as INDEPENDENT_CORE.py; its
SHA256 exactly matches INDEPENDENT_FREEZE.json. The final independent789.py
extends it with input/census/validation/delivery routines without importing786
modules. PROOF.md and PROTOCOL.md also match their original freeze hashes.

For replay in fresh task-owned storage, first copy this task's scripts and
protocol/receipts to a new independently authorized destination and adjust its
root and start/deadline constants. The original audit run must not be overwritten.
The original commands, in order, were:

```sh
mkdir -p results/word_cap_redteam_20261101/generated/tmp results/word_cap_redteam_20261101/generated/cache
TMPDIR="$PWD/results/word_cap_redteam_20261101/generated/tmp" CLANG_MODULE_CACHE_PATH="$PWD/results/word_cap_redteam_20261101/generated/cache/clang" clang++ -O2 -std=c++17 results/word_cap_redteam_20261101/watch789.cpp -o results/word_cap_redteam_20261101/generated/watch789
results/word_cap_redteam_20261101/generated/watch789 controls 240
results/word_cap_redteam_20261101/generated/watch789 theorem 300
results/word_cap_redteam_20261101/generated/watch789 inspect 120
results/word_cap_redteam_20261101/generated/watch789 arithmetic 180
results/word_cap_redteam_20261101/generated/watch789 census 2400
results/word_cap_redteam_20261101/generated/watch789 validate 1500
results/word_cap_redteam_20261101/generated/watch789 reconcile 180
results/word_cap_redteam_20261101/generated/watch789 deliver 180
```

`validate` requires an initially absent generated/empty_rebuild directory and
checks canonical CENSUS equality rebuilt from saved per-book summaries. It
independently recounts every window using last-occurrence/range additions and
directly recounts32 evenly spaced windows plus every selected minimum/threshold
hit per book. No seeds are needed: all computations and selections are exact
and deterministic. Timing/log/binary bytes depend on the platform/run; result
tables, book/span hashes and the independent frozen core are deterministic.

The watcher launches exactly this isolated command through pipes, using its
selected mode as the last Python argument:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B -c "print('789_BOOT',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=['results/key_selected_return_20261031/boot754.py','results/word_cap_redteam_20261101/independent789.py','controls'];runpy.run_path(sys.argv[0],run_name='__main__')"
```

The unchanged754 boot sets import paths only; the task script resets temporary
and cache paths before doing work. Library thread environment variables are one.
watch789 clears inherited alarms before exec, checks only its own child's CPU
with765's Mach-timebase conversion, and collects the child with wait4. At90 wall
seconds, less than1 CPU second gives STARTUP_STALL; only after collection can
there be at most two relaunches. A missing output never counts as zero. A failed
collection prohibits later numerical stages. No children created grandchildren
during numerical stages.

After staging only task-owned files, run the required budget checker through
the same boot. The budget mode calls the unmodified script and sets per-command
Git configuration via GIT_CONFIG_COUNT: pack.threads=1, index.threads=1,
maintenance.auto=false, gc.auto=0.

```sh
results/word_cap_redteam_20261101/generated/watch789 budget 180
results/word_cap_redteam_20261101/generated/watch789 manifest 180
```

GENERATED_MANIFEST.json hashes all completed generated files except transient
tmp/cache entries and the current manifest launch log. It includes the full
normalized public texts, per-window distinct counts, empty-directory rebuilt
table, completed launch logs and the task-owned executable. The executable is
ignored and reproducible from watch789.cpp; it is never committed.

The first native compile did not explicitly set TMPDIR; transient compiler
placement for that initial compile is unverified. It was rebuilt using the
task-local TMPDIR/module cache command above. No explicit output path outside
the task was used. All Python writes, bulk and completed logs are task-local.

This run made no changes to shared ledgers/maps,786 outputs or historical inputs.
HISTORICAL_PINS.json and VALIDATION.json certify allowlisted input preservation.
The administrative CAP_SCOPE_CORRECTED label refers to BANK_PROOF's historical
first-output omission, already corrected in786; the final mathematical cap
verdict is CAP_CONFIRMED. No WORD_NONE regrade, source extrapolation or cipher
authorization follows from any label.
