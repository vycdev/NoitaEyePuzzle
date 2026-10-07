# Offset-rotor source-window gate

The frozen conservative GF(83) checker is `source_gate_v4.py` (SHA256 `725aab07be3089c69332c43b9190dd5d29dfb2422e7df7eed9f9ffcd66fdfba4`). The execution menu is pinned in `STARTED_V4.json`. Synthetic controls passed; see `SYNTHETIC_RESULT_V4.json`.

The checker enforces all equations `X_c - Q_p = i (mod 83)` and rejects contradictions and same-component forced collisions. It ignores unresolved offsets between graph components, so acceptance means only compatibility with this necessary condition. Public-source scanning was not run and no public book content was read, per root instruction.

Earlier attempts are retained: v1 failed because its oracle compared modulo 5 while the checker compared modulo 83; v2 failed with an indentation error; v3 was interrupted after the exhaustive length-6 control exceeded the bounded runtime. All stopped before corpus access. See `ATTEMPT_V1_FAILURE.json`, `ATTEMPT_V2_FAILURE.json`, and `ATTEMPT_V3_FAILURE.json`.
