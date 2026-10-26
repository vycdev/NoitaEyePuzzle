# Reproduction and boundaries

This is a synthetic solver diagnostic, with zero recovery-gate credit. Do not
use Eye inputs. The only corpus prerequisites are the exact public EN/FI JSONs
listed in SCOPE.json. No historical evaluator answer is an input. Python 3.12,
the existing clang++ 21 compiler and the standard libraries suffice; no packages,
downloads or installation are needed.

Set repository-local temporary/cache paths before compiler/helper calls:

```powershell
$taskGen = Join-Path $PWD 'results/near_class_forward_solver_20261026/generated'
$env:TEMP = Join-Path $taskGen 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGen 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

All original destinations are exclusive and must be preserved. A later
reproduction needs separate authorization, a fresh OUT/GEN directory and a new
initial clock. START is the conservative 2026-10-26T19:29:00Z start, not an
automatic authorization to run this controller again.

The controller stages are setup, diagnosis, diagnosis_analysis, development,
tiny, build, final_controls, freeze, generate, witnesses, all_ladder. The first
development binary predates the eager method and final input guard; FINAL_CONTROLS
revalidates the final binary. BUILD.json and PROTOCOL.json pin the final source,
binary and controller before fresh case generation. The final source is not
changed or tuned after benchmark answers. Base seed is 20261026192900; diagnosis
uses +1, finite tiny cases +2, the six-card counterexample +3, unused-completion
controls +4, and the fresh eight-case ladder +100.

For a single separately authorized synthetic reproduction, compile to a **new**
ignored binary, then choose a **new** output destination:

```powershell
clang++ -O3 -std=c++17 -Wall -Wextra scripts/near_class_forward_solver_20261026.cpp '-Wl,/stack:33554432' -o "$taskGen/solver/forward_repro.exe"
& "$taskGen/solver/forward_repro.exe" "$taskGen/solver/en_01.txt" "$taskGen/solver/en_01_a_repro.out.json" 120 "$taskGen/solver/en_01_3.key" eager
```

Packet format: `n alphabet messages`, then per body `length known_length`, all
ciphertext labels, and the complete plaintext. This version requires
`known_length == length`; it deliberately rejects partial packets. All nine
bodies reset to identity. The optional hint format matches the older solvers:
mask bits 1=Q, 2=reads, 4=transpositions, followed by n Q cells, alphabet read
sites, and alphabet swap pairs. `-1 -1` is identity. In the fresh ladder,
unsupplied fields are replaced by dummy values; the solver does not receive
the corresponding true components. Modes are `eager` (requires supplied Q) and
`lazy` (supports all four rungs).

The ladder runs serially: a eager 120s/case, a paired lazy 30s/case, b eager
120s/case, c lazy 120s/case, d lazy 120s/case. Each completed rung receives a
characterization receipt before advancing. Per-run and global budgets use
Windows QueryUnbiasedInterruptTime, not CPU time or suspend-sensitive wall
timeouts. Each native process requests temporary system wakefulness and resets
the request on normal or exception exit. The controller's watchdog is restricted
to its own child. No system settings, power/event logs or other processes are
accessed or altered.

The release-component diagnostic is a separate wrapper. Compile
scripts/near_class_forward_component_audit_20261026.cpp with
`-DAUDIT_KIND=0`, `1` or `2` for direct, composed or eager-forward code, and the
same stack/link flags. It accepts `packet output seconds fullkey release_list`.
The comma-separated list unsets the listed transpositions after full-key
initialization. Consequently its inherited hint-mask field is 7 even though
those components are unknown. RELEASE_COMPONENT_CONTROLS.json records the
actual released components, build commands and interpretation; these stronger
controls earn no ladder credit. Historical sources remain unchanged.

The analysis script regenerates fresh sources/keys/packets/hints from the frozen
seed, summarizes completed rungs, verifies historical/frozen pins, and manifests
only this task's own generated tree. It never discovers old evaluator storage.

Individual seals/evaluations are preserved at their original local paths and
ignored by this task's .gitignore. RECEIPTS.jsonl commits their complete contents
with each original path/size/SHA-256; RECEIPT_BUNDLE.json describes restoration.
This keeps the tracked receipt set compact without moving or deleting originals.

Closeout commands:

```powershell
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/build_research_map.py --check
python scripts/check_artifact_budget.py
git diff --cached --check
```

No Tier 2 promotion or research-map node is added for a failed Tier 1 solver
calibration. The map build/tests are still run. Commit/push is the explicitly
requested repository closeout, with no external research post.
