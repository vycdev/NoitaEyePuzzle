# W4REPAIR reproduction

Run from the repository root using the pinned macOS environment. Start with an
empty task-local generated directory. The controller records CLOCK_UPTIME_RAW,
UTC, and free disk. Every solver worker runs under a 4 GiB RSS watchdog with a
6 GiB disk launch floor. The two supervised children each use one worker.

    /Users/vycdev/eyeloop/venv/bin/python -B scripts/w4r1482_run.py stage0
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/w4r1482_run.py stage1
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/w4r1482_panel.py stage2
    /Users/vycdev/eyeloop/venv/bin/python -B scripts/w4r1482_panel.py stage3

The Stage 3 command records a rule-based skip if the pilot fails. If the last
queued Finnish control finishes with enough time for a full omitted Finnish
P-only run, use scripts/w4r1482_close.py restore-finnish-p after that child is
reaped. When the panel
fails or is skipped, record the gate decision with
scripts/w4r1482_close.py skip-gate. Use scripts/w4r1482_close.py close to
render the report and bulk manifest. Invoke both with the same Python interpreter.

The exact allowlist of local opened packet, root, grading and archive inputs is
in [STAGE0.json](STAGE0.json). C1 uses the frozen English and Finnish five-gram
and four-gram tables in generated/cg1426/assets and the 1473-pinned thresholds.
Only synthetic puzzle inputs enter the solver. The local seven-card oracle uses
Python random.Random(14820007), NumPy and PySAT CaDiCaL 3.0.0. The search seed
is 1409, with the pilot variance control at 1482.

P uses the known prefix, its corresponding glyphs and the verified native root
masks. Removing an arc requires a necessary forward/inverse path domain
condition. Each added glyph clause follows card transport in the original
formula. For a glyph observed again two steps later, the first arc and the
second inverse arc imply one another at any viable middle slot. Prefix-domain
closure and SAT strengthening are measured separately.

R keeps every hidden emission outside one within-message window under
assumption. Whenever a candidate models an unmaterialized emission incorrectly,
the controller expands that part of the exact SAT model and binds the held
assumption to its emission. Every output is re-encrypted independently across
all nine messages. Blocked exact texts stay blocked across windows, and an
unsuccessful window never promotes a score-lowering candidate. The A_en pilot
starts with the pinned 909-character record and only runs local repair. The
panel starts without an archive seed. Archived controls may lack raw-model
timing. Runtime fields, cap-sensitive results and whole-capture hashes can vary
with scheduling.

Run scripts/check_artifact_budget.py after staging only this step's files.
