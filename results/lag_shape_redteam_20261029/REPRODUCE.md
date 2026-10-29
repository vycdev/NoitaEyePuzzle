# Step155 reproduction and provenance

Use the explicit interpreter `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12, numpy/scipy). Every analysis is serial; `run.py` sets numerical pools to1 before importing numpy. `nice -n10` was attempted for preparation, but the sandbox denied setpriority. No packages were installed.

The original commands were, sequentially from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py stage0
nice -n10 /Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py prepare
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py stage1
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py stage2
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py stage3
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/run.py runs
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/validate.py
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/deliver.py
```

Do not rerun these over historical receipts or repeat the raw Eye access. For deterministic regeneration into a fresh ignored directory, run:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/lag_shape_redteam_20261029/reproduce.py
```

This creates `generated/replay/` exclusively, uses a fresh three-hour clock, copies the exact frozen counter/runner, authenticates the same input packets, repeats the same saved-data selections and PCG64 seed15520261029 permutation pilot, and reuses the committed EYE_PAIR_TABLE.json for deletion statistics. It never rereads the published Eye file, changes the main report, or generates new plants. An existing replay directory must be preserved; supply another fresh path below this task's `generated/` as the first argument. Its CLOCK timestamps and paths differ; numerical rank tables and verdict components must agree.

The historical sources are read-only and exactly enumerated with sizes/SHA256 in PROTOCOL.json. Cohorts are step121 TB3/TB6, independent step141, step124 O3/O1, step101 UR, step119 Hb weight1.6, and step126 TC level3, each256. They are not pooled as independent evidence. The first16 TB3/O3 packets are the Stage0 checks; the first32 TB3/O3 are the power pilot; the first2 from each cohort form the independent post-analysis arithmetic audit. Stage0 O3 comparison is with step144's five-bin saved table, because O3's original scores omit64-lag arrays.

The sole original published input read was `data/derived/messages.json`, c1 bodies in engine order, after the protocol and pilot passed. Only lag equality/opportunity counts and mismatch indices were retained. The access guard and synthetic pair bulk are in ignored storage, pinned by GENERATED_MANIFEST.json. Input schema discovery accessed only synthetic record types/identifiers; initial filename-only data discovery also listed raw/generated names without opening their contents. No private fixture, historical answer, new source corpus or game input was accessed.

`deletion_rank_tables.csv` includes all45 deletions ×8 cohorts ×2 modes ×5 statistics. Its last statistic is fixed-template D66. The primary Stage2 Holm family has64 comparisons; deletion Holm3600 is diagnostic. Undefined ratios are dropped and denominators shown. PAIR-CARRIED is the formal inside-after-deletion rule; because the uncut four marginals already pass TB3 central95%, it does not establish pair influence.

`RUN13.json` is a fixed-window direct count on saved TB3 key/source pairs, with physical relative-deck checks. Its0/256 count must not be read as an exact probability of a shared-source13-run: only1 of256 saved plaintext windows is shared throughout, and the exact first-moment law is not a joint-run formula.
