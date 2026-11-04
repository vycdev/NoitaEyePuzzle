# Step 1031 reproduction and ownership

Run from the lane 2 repository with `/Users/vycdev/eyeloop/venv/bin/python -B`.
Only new `scripts/cl1031_*`, `results/cl_ladder_1031_20261104/`,
`notes/CL_PORTFOLIO_LADDER_20261104.md` and
`notes/pending/step1031_IDEAS_ROWS.md` are writable task paths.
All temporary files, caches, sources, evaluator answers, binaries and streams
belong under the ignored task `generated/` directory.

These commands document the original stage ordering. Do not automatically
repeat a completed frozen call, generate another gate, or rerun Eye inputs.
Historical inputs are read only; source metadata are allowlisted in the scripts.
The four exposed 992 plants are in the pinned 981 generated inputs/answers;
the two 1030 pilot plants are in this clone's 1030 generated directory.
Public order-five models and the opening menu are read from lane 3.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_stage0.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_build.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_stage1.py controls
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_stage1.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_stage1.py run
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_ladder.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_ladder.py run
```

Stage 1 additionally runs `cl1031_calls.census` on each of its six frozen packets
and compares the full keyword-ID set to the portfolio's saved root records.
The same-seed single-root reference uses the unmodified 1030 ANNEAL binary;
it is counted as an additional primary native call at closeout.

Only if the ladder has a passing rung:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_eye.py freeze
# Checkpoint the deduplicated menu hash and CENSUS_PROTOCOL before Eye access.
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_eye.py run
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_gate.py refresh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_gate.py freeze
# Checkpoint the gate protocol and input/answer commitments before solving.
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_gate.py run
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_survivors.py
```

Gate books PG56400–56403 transfer only after the initial all-lane committed
reservation audit and the final clone/origin delta audit. PG56404, 56406,
56407 and 56408 are exposed. Fresh source generation preserves the pinned
1030 equality-chain/window law. All outputs are sealed before grading.
No Eye fitting occurs without the single fresh owner gate passing.

Closeout only replays completed streams and reconstructs their grades:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_anatomy.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_recount.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_finish.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/cl1031_checkpoint.py 'closeout independent recount and report'
```

`GENERATED_MANIFEST1031.json` authenticates the ignored full file inventory.
Each primary call records exact input/output hashes, native timing and status.
Compilation uses Apple clang++ `-O3 -std=c++17`; at most two single-thread
numerical children run. A conservative twice-elapsed-time charge includes
reasoning, orchestration, metadata, waits and Git; reserve 20 of 240 machine
minutes for closeout and keep measured awake time below four hours.
No research-map build or shared-ledger modification is performed by lane 2.
