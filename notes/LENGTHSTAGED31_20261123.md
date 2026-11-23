# LENGTHSTAGED31 · November 23, 2026 · Step 1649

**Readable Finnish practice text appeared in the 29-card eager arm.** The selected ending recovered 1,027 of 1,027 letters and independently re-encrypted and decrypted all nine messages. One withheld fragment reads “taivaan aaria” in the normalized alphabet. Length staging reached its cap before its first candidate.

## Opened 29-card FI1 at 899 supplied letters

| Arm | Active letters | Initial clauses | Build s | Verified prefix s | Inclusive awake s | Worker CPU s | Peak RSS | Completed reading |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Eager | 899 | 6,801,543 | 31.367 | 224.631 | 228.237 | 217.334 | 3.17 GiB | C1 R2, 1,027/1,027, 9/9 exact, zero residuals |
| Length-staged | 216 | 999,479 | 4.430 | Unresolved | 300 cap, reaped at 300.124 | 290.635 | 0.59 GiB | Zero candidates |

The eager arm's sole completed SAT solve used all 899 supplied letters, with 64,667 conflicts. The length-staged arm's unfinished first solve stayed at 24 letters in each of the nine bodies. Its last snapshot recorded 510,724 conflicts and 2,114 bounded solver calls. The smaller initial formula used 85.3% fewer clauses. The 25% speed threshold was 168.473 seconds to a verified prefix. The staged arm had no verified prefix or selected reading. Both outputs were sealed before grading. [Eager](../results/lengthstaged31_1649_20261123/FI29_EAGER.json) · [Length staging](../results/lengthstaged31_1649_20261123/FI29_LENGTH.json) · [Seal](../results/lengthstaged31_1649_20261123/PAIR_SEAL.json) · [Grades](../results/lengthstaged31_1649_20261123/PAIRED.json)

## Method and exactness

At width four, each move row is a permutation that reads, advances the deck by one site, then displaces up to four slots. Both arms used the floor-reader positions, the stock ending solver and the pinned C1 selector. The nine crops supplied 86, 89, 103, 88, 119, 108, 103, 104 and 99 letters in body order E1, W1, E2, W2, E3, W3, E4, W4, E5. The eager arm installed all 899 letters. Length staging started with 24 per body, covering the longest shared opening, for 216 active letters. Each candidate was independently replayed on all nine full crops. Every failing frontier advanced through its first mismatch plus eight letters, bounded by its crop length. Active constraints and learned clauses stayed in one solver instance. [Freeze](../results/lengthstaged31_1649_20261123/FREEZE.json)

The same key and physical deck paths back every installed crop. A full-crop witness satisfies the active formula at every frontier. New observations narrow existing path domains by history, even when a longer earlier body changes the index of a later path. A key was accepted only after the full known crops encrypted and decrypted exactly. Active-formula refutations required a separate eager encoding and a Glucose proof checked by MiniSAT reverse unit propagation.

All four tiny cases matched the complete projected key sets from eager SAT and literal enumeration, covering 36,984 legal keys. The four full-crop sets held 2, 0, 30 and 2 keys. In the nine-message shared-opening case, a legal wrong key fit the first 24 letters of each message. It failed on letter 26 of body 1. Extending that frontier to 34 eliminated the wrong key and preserved the planted key. A separate check reindexed existing deck paths after growth and recovered the same key set. The incompatible late crop was detected after growth and independently refuted. [Exactness](../results/lengthstaged31_1649_20261123/EXACTNESS.json)

## Fresh 31-card English at 899 supplied letters

The established bilingual generator drew one English plant from the pinned *Corsairs of the cosmos* source with a fresh local seed. It verified all nine messages under the planted key. The worker received 27 floor readers, ciphertext and the 899-letter crop. The reset, move rows and 128 withheld letters stayed with the evaluator. The per-body shuffle changed 116 of the 128 withheld glyph positions and preserved all nine tail histograms and every supplied position. The plant and shuffle inputs were hashed before dispatch. [Generation](../results/lengthstaged31_1649_20261123/GENERATION.json)

| Arm | Active letters | Initial clauses | Build s | Verified prefix s | Inclusive awake s | Worker CPU s | Peak RSS | Outcome |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Eager | 899 | 7,774,441 | 34.992 | Unresolved | 600 cap, reaped at 600.069 | 583.509 | 3.54 GiB | Zero candidates |
| Length-staged | — | — | — | — | 600 budget | — | — | Unattempted after the 29-card speed trigger missed |

The eager search stayed at 899 active letters and recorded 278,566 conflicts across 1,154 bounded calls. It yielded no readable English. The ending solver did not run, and the fresh answer stayed sealed. The 300-second matched shuffle was unattempted because the plant produced no qualifying reading. The cap leaves the 31-card crop unresolved. [Eager](../results/lengthstaged31_1649_20261123/EN31_EAGER.json) · [Seal](../results/lengthstaged31_1649_20261123/PILOT_SEAL.json) · [Decision](../results/lengthstaged31_1649_20261123/STAGE3.json)

## Tracked number

| Date | Step | Solver | Cards and width | Known letters | Reads / attempted arms | Inclusive budgets | Opened status |
| --- | ---: | --- | --- | ---: | ---: | --- | --- |
| 2026-11-23 | 1649 | Physical-route CaDiCaL 3.0.0, pinned stock ending solver and C1 | 29 cards, width four, floor readers | 899 | 1/2 | 300 s eager and 300 s staged | Previously opened FI1, graded after the paired seal |
| 2026-11-23 | 1649 | Same pinned solver and selector | 31 cards, width four, floor readers | 899 | 0/1 | 600 s eager | Fresh practice packet opened to the worker, answer sealed |

The single 29-card development reading earns zero owner recovery-gate credit. [Tracked row](../results/lengthstaged31_1649_20261123/TRACKED_ROW.json)

## Closeout and retention

The measured awake clock was conservatively anchored at 00:25:03 UTC. First observation was at 00:26:26 UTC. Start disk space was 127.03 GiB, and every worker launch cleared the 6 GiB floor. One worker ran at a time. Timed recovery used 1,128.24 seconds of dispatch budget, or 1,128.43 awake seconds including reaping, and 1,091.48 worker CPU seconds. The six metered children used 1,098.87 CPU seconds including exactness and generation, and all six were reaped. The earlier exactness smoke check was time-bounded and reaped separately. [Start](../results/lengthstaged31_1649_20261123/START.json) · [Closeout](../results/lengthstaged31_1649_20261123/CLOSEOUT.json)

Kept 238,205 bytes under `generated/lengthstaged1649/`. The `inputs/` directory has the 31-card plant and matched shuffle packets, worker inputs and copied FI1 inputs. The `answers/` directory has the sealed English evaluator answer and the 32-byte generator seed. The `outputs/` directory has the worker checkpoints and FI1 replay certificates. Removed 247,248,579 bytes of task-local scratch, primarily the copied scoring assets. Formula and learned-clause storage stayed in RAM, so the run produced less than 1 GiB of removable disk scratch. The 1645 message-staged arm was unattempted. Step 1609 and gp1581 sealed inputs stayed closed. [File manifest](../results/lengthstaged31_1649_20261123/RETENTION.json)

For regeneration in a copy with the retained seed, the frozen source and detector paths available, and the task directories present, use the pinned Python 3.12 environment and the command below. The generator derives the text, key and shuffle seeds from the retained master. Compare its output pins with the generation receipt. [Freeze and dependencies](../results/lengthstaged31_1649_20261123/FREEZE.json)

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export TMPDIR="$PWD/generated/lengthstaged1649/tmp"
export XDG_CACHE_HOME="$PWD/generated/lengthstaged1649/cache"
python -B scripts/ls1649_generate.py generated/lengthstaged1649/outputs/regenerated.json \
  "$(PYTHONPATH=scripts python -B -c 'from fm1577_common import awake; print(awake()+120)')" --regenerate
```

NEXT: Measure the retained 31-card English practice plant at 960 supplied letters with the pinned eager solver.
