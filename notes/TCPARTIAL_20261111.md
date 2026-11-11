# TCPARTIAL — step 1305, lane 2

**The cold exact method fails even with all names supplied: 0/2 full-name controls. Partial-name sufficiency remains UNKNOWN.** Clean clock pins give 0/6 keys at 360 s/case. One-crossing equations give 0/6 oracle completions and 0/6 flags-free completions. Both the original blind estimator and completion with correct clean pins fail; no new readable text appeared because all 1,027 plaintext letters were supplied. No Eye ciphertext was read, hashed or fitted.

Partial arms use the pinned 1256 folded MatrixWords exact solver, adding only glyph→reset-position unit clauses after setup; other names stay free. This tests exact completion directly, without the suggested annealer/Hungarian guesses or a naming smoother. One 360 s round per arm; unchanged 1299 armA uses the same inclusive cap. All-nine legal re-encryption plus independent decode is required. Different names count only with a returned full legal equivalence witness.

|Plant|Oracle pins|Blind correct/wrong|Oracle pins recovered|O|B|RO|RB|3W|A|
|---|---:|---:|---:|---|---|---|---|---|---|
|59 archived EN|38|9/23|9|C|U|C|C|C|C|
|59 fresh EN|35|15/18|15|C|U|C|C|C|C|
|59 fresh FI|39|14/34|13|C|U|C|C|C|P|
|83 EN0|48|14/22|14|C|U|C|C|C|C|
|83 EN1|51|19/35|18|C|C|C|C|C|C|
|83 FI0|56|22/32|22|C|U|C|C|C|C|

Full-name power controls (first plant at each size, all moves unknown): **0/2** at the same 360 s. These are post-diagnosis controls, separate from primary results. A failure here limits what partial-name failure can establish about information sufficiency.

P=pass; U=proved contradiction under the supplied clamps; C=budget cap/UNKNOWN. O/B=oracle/blind. RO/RB clamp the same number of randomly chosen **true** names as O/B. 3W cycles three oracle values, preserving all-different but making exactly three wrong. Every arm’s six per-case outcomes are shown above; caps do not exclude L1249.

**Blind clocks:** deduplicate supplied-text reset prefixes; maximize satisfied clock equations under all-different by Hungarian assignment. Pin only edges forced in every optimum with ≥2 supporting nodes. No true dirty flags/key enter this rule. It gets 93 correct/164 wrong pins: consistent dirty clocks can dominate clean equations. These are exposed development plants, not technically isolated fresh tests.

**One-crossing equations:** if the sole physical crossing is after clock s and emission is at t, u=reader[a_t]+t−s−1 and position0[y]=T[a_s][u]+s+1 (mod p). CP-SAT enforces the remaining path rows as identity, all-different names and exact global L1249 actions; new pins require excluded-value UNSAT. Oracle flags supply only crossing locations. The sound blind version uses text prefixes containing ≤1 non-T0 action, and **replaces** the noisy clock guesses with an empty base. Each call has 300 s including build/proofs; one worker.

|Plant|New oracle pins / total|Sound blind total|Expanded O|Sound B|
|---|---:|---:|---|---|
|59 archived EN|12/50|2|C|C|
|59 fresh EN|15/50|1|C|C|
|59 fresh FI|12/51|2|C|C|
|83 EN0|9/57|1|C|C|
|83 EN1|8/59|1|C|C|
|83 FI0|9/65|1|C|C|

All added pins match truth. Counts are certified lower bounds; unqueried or timed-out names remain UNKNOWN. Unchanged oracle sets replay their sealed Stage1 result; changed sets receive the same 360 s completion. Complete namings use the existing fixed-q input, an adapter branch unreachable in all 36 original Stage1 inputs. This branch is frozen before Stage2 calls.

**Tracked number:** flags-free completion at 83 cards is 0/3, below the 2/3 fresh-run condition. No Stage3 validation plants/nulls were generated or run; “names unknown, whole text,83 cards” does not advance. Owner recovery-gate credit remains zero.

**Checks/resources:** 18 inherited file pins; six byte-exact source/seed restorations and 6,162 known-key characters; all 1,046 clean equations correct. Fresh known-move adapter controls at 59/83 pass, and two contradictory-pin controls prove UNSAT. Independent audit replays 12,324 characters and 881 one-crossing equations. All 67 monitored children are reaped; ≤2 numerical workers; minimum launch free disk 7.36 GiB, above 6 GiB. Start **2026-11-11T06:29:11+00:00**; checkpoint **2026-11-11T09:29:41.050555+00:00**, **10830.0 awake seconds** of 12,600. Closeout remains under the same cap. No installs, shared-ledger edits or prohibited actions.

Receipts: `results/tcpartial_1305_20261111/` (protocol, scope/environment, stages, grades/seals, PATHS proofs, controls, audit and manifest). Owned bulk: `generated/tp1305/`. Logical restore/replay: `~/eyeloop/venv/bin/python -B scripts/tp1305_restore.py`, then `~/eyeloop/venv/bin/python -B scripts/tp1305_replay.py`. Runtime traces/timings are hashed and are not claimed byte-restorable.

|Date|Step|Solver|Family|Known text / tracked result|Budget|
|---|---|---|---|---|---|
|2026-11-11|1305|Partial-name exact completion; clock/path pins; A control|Unchanged L1249/A27/nine resets, 59/83 cards|1,027 supplied; tracked result at 83 cards unchanged|360 s/arm;300 s/path;2 workers|

NEXT: Add partial-name clamps to the joint smoother and annealer, then use pinned exact naming and TCROUND on these six plants.
