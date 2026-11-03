# Static puzzle placement trace

Owner-authorized Windows executable inspection on macOS, without running the game.
The task driver keeps downloads, copied binaries, Ghidra projects, full local function
exports and caches under `results/eye_counter_trace_20261103/generated/`.
Only short relevant code excerpts belong in committed receipts.

The original pinned executables remain read-only. Analysis is limited to one worker.
No Eye ciphertext is extracted, no puzzle decoding is attempted, and no saves are read.
The pilot is a prerequisite for whole-program tracing; a second anchor failure ends
that trace and requires the Windows live-watch instructions instead.

Portable provisioning is `python scripts/eye_counter_trace_20261103/provision.py`
from the repository root, using the frozen official hashes in TOOLCHAIN.json.
The initial latest-release metadata is retained under ignored `generated/tools/`.
Ghidra 12.2 needs Java 25 and a local ARM native build; requested Java 21 is
also downloaded and verified. The native build command is in TOOLCHAIN.json.
Use `trace.py ghidra october`, then `audit.py pilot`, and manually inspect the
name-to-global binding before granting pilot PASS. Full tracing must not run
without that PASS. `trace.py capscan BUILD` runs the independent linear sweep.
`trace.py ghidra BUILD --mode process --script CounterFlow.java` exports SSA;
`reconcile.py BUILD` retains unknowns and writes any new function requests.
These commands are task-specific research controls, not an authorization to
repeat a retired investigation or inspect the Eye ciphertext.

## Actual run disposition

The 45-minute October pilot produced no anchor exports; its own process group
was terminated by the controller. The whole-program scanners and typed-flow
prototype were prepared and Java-compiled, but were **not run**. Their source
preserves unknowns and does not certify a complete census. Do not interpret
these prepared files as successful method validation. Both project locks were
released after shutdown.

Stage 5 used `controls.py`, then `fallback_receipts.py`, to check only already
known sites and the watch address arithmetic. `LIVE_WATCH.md` is the committed
owner-facing instruction artifact. The targeted checks earn no pilot or census
credit. A new analysis window requires new owner/orchestrator direction.
