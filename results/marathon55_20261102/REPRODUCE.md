# Reproduce Marathon55 (step908, lane3)

Use the repository root and `/Users/vycdev/eyeloop/venv/bin/python -B`.
Every script sets numerical library pools to1. Run one scientific worker at a
time; no subagents. A 300-second administration provision is charged in addition
to measured worker CPU/wall. The hard limits are12600 awake seconds and3600
numerical machine seconds. The Mac is assumed never to sleep; elapsed UTC is
charged in full. Clock assertions and checkpoint JSON accompany each stage.

The files PROPOSALS.md, PROPOSALS.json, NOVELTY_REVIEW.json and ADMISSION.md
were written before any new count. They are part of the original design;
forecasts do not enter grading. DERIVATION.md gives the proved relaxations and
signed128 bound. The input and plan pins are compact receipts, not data dumps.
No actual Eye input is needed or opened by any command below.

1. Create `results/marathon55_20261102/generated/{tmp,cache}`. This directory is
   ignored. The runner compiles count905_908.cpp and count908.cpp plus the two
   explicitly named historical native encoder/source files into that directory.
   TMPDIR and all caches are task-local. A public9-book normalized corpus is
   read-only in lane1's named books.json; REAL_0..127 plans are read-only in the
   named lane2 k0_redteam_dose directory. A missing public book may be rebuilt
   from its public source, but no other clone may be written.
2. `python -B results/marathon55_20261102/run908.py controls`
3. `python -B results/marathon55_20261102/run908.py pilot`
4. `python -B results/marathon55_20261102/run908.py main`
5. `python -B results/marathon55_20261102/recount908.py`
6. `python -B results/marathon55_20261102/pilot_recount908.py`, then
   `python -B results/marathon55_20261102/deliver908.py`
7. Stage only this result directory, notes/MARATHON55_20261102.md and
   notes/pending/step908_IDEAS_ROWS.md; run
   `python -B scripts/check_artifact_budget.py`, commit and push origin main.
   Rebase and retry a concurrent push rejection. Do not build the research map
   or edit lane1's ledger, README, AGENTS or map.

In these commands replace `python` with the absolute venv path above if the
shell alias is unavailable. The runner's historical absolute start applies to
this run. A later reproduction must set a fresh declared start in its own copy,
new output destination and seeds; never overwrite this evidence casually.

Stage seeds: trial=908000000+stage_offset+(A-27)*1000+i, where offsets are
100000(control),200000(pilot),300000(main). K_N1 key trial adds10000. Key
sampling uses the unchanged905 adapter and historical905 key hash namespace;
source sampling retains the historical885 namespace and759 public-book
sampler. These are fresh trials, not reseeded old ciphertexts. Null seeds are
SHA256(canonical JSON [908,"null",stage,i]), first16 hex digits as an integer.
Rows save every trial, source plan/book/attempt, key, plaintext, ciphertext,
exact integer count or certified integer bounds and selected position receipt.
All bulk is ignored and pinned by GENERATED_MANIFEST.json.

The byte-identical copies base905_908.py, counter905_908.py and count905_908.cpp
preserve the905 positive-control counter and plan-builder behavior. Only
run908.py is the CLI for this task: never invoke the historical copied CLI,
whose uncalled administrative helper belongs to lane1. Runtime modules are
relocated into this task's directory so old native libraries/caches are not
written. Read-only public books use the existing lane1 path. No historical
actual-input or answer loader is invoked.

Controls enumerate all3^5 positive/negative one-face masks on N7/A2,12 extra
multiface cases on N7/A2,N9/A3,24 late-bound cases, and10,321,920 region-law
cross-fork pairs on N5/A2. The cross-fork filter's tuple-count factor is exactly
0 or1; combine its exhaustive word/state test with the exhaustive N7/N9 prefix
label/bank/origin counts. The latter counts are shared validated primitives,
not a separate full-action enumeration at N9. Full-size controls are64/cell,
including the32 fresh A27 positive-control plants per machine. Every required
fault reaches the production final-label wrapper.

The separate recount uses a positive site-type subset DP, sharing only905's
exhaustively checked bank histogram. It reconstructs masks/selection directly
from saved ciphertext, audits16 plants/cell, separately decodes and re-encrypts
those synthetic plants, also audits16 pilot plants/cell across all320 constraint intervals, then rebuilds admission and final labels from all saved
numeric rows. Same author and shared serialization/bank histogram are disclosed;
this is algorithmic independence, not blind authorship.

Nulls are a sequential proper coloring of the complete saved537-class REAL
quotient, not a uniform draw from all matching strings. This stronger
conditioning preserves literal copied passages (therefore isomorphisms) rather
than arbitrary nonidentity block charts. Reported zero rates are conditional on
this exact frozen null; they are paired across all cells. No readable-text
statistic, language rank, weight or unknown-key recovery is computed.

If main is not CONSTRAINT_PAYS, stage5 is a mandatory rule stop. EYE_STATUS.json
then records zero reads/hashes. No Eye count is hidden or inferred. No optional
Eye helper is implemented or executed unless the permitted stage is reached.
