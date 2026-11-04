# Step 993 reproduction

Use the existing Python 3.12 venv at `/Users/vycdev/eyeloop/venv/bin/python`, clang++ with `-O3 -std=c++17`, and NumPy for the unchanged structural-null wrapper. All libraries use one thread. The shell login PATH did not expose `python`; every run used the explicit venv executable. No package was installed.

Exact order in a new isolated task-owned output directory (the original scientific paths reject overwrites):

1. Read A30PORT993.md and verify PINS993.json plus ADDITIONAL_PINS993.json. The port freeze was pushed as 4819fec91 before plants.
2. `python -B scripts/a30fn993_setup.py --sources` and `python -B scripts/a30fn993_setup.py` provision public Finnish text and build the task-owned engine/null library/tables. Source IDs, normalized text hashes and inventory receipts are in FRESHNESS993.json; catalog order was decreasing public Finnish Gutenberg ID. Metadata-only source lists use origin/main and exclude jl964/joint_long_964 paths.
3. `python -B scripts/a30fn993_controls.py`, then `python -B scripts/a30fn993_a27check.py`.
4. `python -B scripts/a30fn993_menu.py`, then `python -B scripts/a30fn993_ladder.py`.
5. `python -B scripts/a30fn993_setup.py --close`, `python -B scripts/a30fn993_freeze.py`. Push GATE993.md/EYE_RUN993.md/FREEZE993.json and write the authenticated FREEZE_PUSHED993.json receipt before generating gates.
6. `python -B scripts/a30fn993_campaign.py`; no retry of a failed gate. Close freshness again. Only gate-passing priors may use `python -B scripts/a30fn993_campaign.py --eye`, once, under the pushed freeze and owner budgets.
7. `python -B scripts/a30fn993_recount.py`, then `python -B scripts/a30fn993_finish.py`.

All seeds are fixed 993xxxxxx; the Eye-parent null seeds are 993900000+4j+i. Nulls use the pinned 981 kernel/detector without law changes. All blind outputs are sealed before evaluator answers are opened; this is procedural separation within one executor, not OS isolation. The complete call inputs, output lines and timing/overlap accounting remain in ignored generated storage, authenticated by GENERATED_MANIFEST993.json. No actual Eye value is supplied by these instructions, and reproduction does not authorize an additional Eye run.

After all search, recount and finish processes exit, run `python -B scripts/a30fn993_safety_recount.py` for the post-run full-reader action audit, then `python -B scripts/a30fn993_finalize.py` without redirecting its output into generated storage. The finalizer supersedes the finish helper's preliminary inventory, so every log is hashed after its writer exits and the inventory excludes its own file. These post-run helpers do not modify any frozen scientific script, setting, input, seal or verdict. The note's A1 accuracy paragraph and CL budget explanation summarize the already sealed JSON receipts.
