# Step 436 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12), numpy, clang++ and
node. No package was installed. Every numerical pool is limited to one thread
by the copied common.py, and the stage controller attempts niceness +10 for its
own process and children. It never changes another process.

Run from the repository root with `PYTHONDONTWRITEBYTECODE=1`,
`PYTHONPATH=results/language_prior_rung_c_n9_20261030`, and
`TMPDIR=$PWD/results/language_prior_rung_c_n9_20261030/generated/tmp`.

1. Initialize START.json with the current UTC and monotonic clock and a
   14,400-second cap. Copy the frozen 349 files listed in V4_PINS.json into the
   new task directory, without editing them. Check all hashes against
   results/ciphertext_only_n9_v4_20261030/V4_FREEZE.json. Its ignored binary
   and packet349200000.input.json/dev349200000.output.json are read only from
   the corresponding lane-5 directory if absent locally; archive those two
   products as generated/solver/historical_*.json. Other 349 products are not
   needed. Use a fresh isolated checkout to reproduce the recorded input seeds
   without overwriting this historical run. New validation needs a new seed
   namespace; replaying this run does not supply fresh validation credit.
2. Run `python -B results/language_prior_rung_c_n9_20261030/stage0436.py`.
   It authenticates the nine book files against the pinned round-5
   protocol and writes LM_ENTROPY, FRAMING, BUILD and PRECHECK. Sources are
   entirely local public book copies. SOURCE_DESIGN is saved before training.
3. Run `python -B results/language_prior_rung_c_n9_20261030/experiment436.py freeze`.
   It exercises verdicts, rendering, exact/98%-residual/below-98% physical
   certificates, empty output and crib pass/fail. FREEZE hashes all research
   implementation, the model and native binary before any pilot generation.
4. Run `python -B results/language_prior_rung_c_n9_20261030/campaign436.py`.
   It enforces the oracle power stop, doubled-pilot forecast, development pass
   gate and fresh-rung gate. Every stage seals all A/B outputs before reading
   answers. The pilot oracle receives plant n-grams only after A/B seals.
5. Run `node results/language_prior_rung_c_n9_20261030/audit436.cjs` and
   `python -B results/language_prior_rung_c_n9_20261030/report436.py`.
   The JS certificate verifier independently scatters inverse positions.
6. Run `python -B results/language_prior_rung_c_n9_20261030/closeout436.py` for
   the exact whole-body leakage/preservation audit and generated manifest.
   PILOT_DIAGNOSIS.json is a post-seal comparison of the O selected/planted
   class posteriors and 98% neighbourhood sums from its archived class rows.
   Run `python -B results/language_prior_rung_c_n9_20261030/finish436.py` to
   render the final factual supplement and lane-1 pending handoff. The frozen
   report renderer is left unchanged.

The original UTC baseline was 2026-10-30T02:21:43Z, conservatively including
setup. Stage 0 completed at 335.494 charged seconds. Source/solver settings
were fixed before fresh generation. The final pre-pilot seal supersedes an
earlier pre-pilot seal after correcting the report's factor count (two, not one)
and adding explicit residual/below-98% certificate rehearsals. No pilot input
existed at either revision; the source, model, arms, budgets and success rule
were unchanged. CLOCK records both freezes. Only the final seal is operative.

The timed native catalogue is load-dependent; regenerated inputs and language
models are deterministic, while class masses/discovery counts can differ with
machine load. All bulk originals have SHA-256 hashes and byte counts in
GENERATED_MANIFEST.json. Never describe a sampled N9 posterior as complete.
