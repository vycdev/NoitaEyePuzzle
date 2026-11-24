# Hidden-letter shuffle proofs and English row repair · Step 1710

**Readable English practice text appeared.** The English 0 repair recovered 1,026/1,027 letters and replayed all nine messages exactly. The shuffle prover ruled out 0/6 capped controls.

The step replayed all 16 archived English 0 proposals and rebuilt the winning start. It matched 938/960 supplied letters. All four archived planted keys passed the whole-message formula and independent round trips. The original sealed result remains 3/4. [Precheck and known-key replay](../results/shuffleproof43_1710_20261123/STAGE0.json)

| Archived shuffle | Full proof | Bounded exclusion, changed rows | Cap | Legal key | Awake seconds |
| --- | --- | ---: | --- | --- | ---: |
| 43-en0-960 | — | ≤0 | Yes | — | 479.41 |
| 43-en1-960 | — | ≤0 | Yes | — | 479.43 |
| 43-fi0-960 | — | ≤0 | Yes | — | 479.43 |
| 43-fi1-960 | — | ≤0 | Yes | — | 479.10 |
| LJ-EN | — | ≤0 | Yes | — | 479.16 |
| EN-76681 | — | ≤0 | Yes | — | 479.33 |

Among the six archived caps, 0 were completely proved keyless, 6 yielded bounded exclusions only, 6 reached the new cap, and 0 returned legal keys. A bounded exclusion counts every changed action row and permits any legal reset. The Finnish reference returned TIME_CAP in 479.09 s, PROVED_KEYLESS in 412.60 s. [Reference replay](../results/shuffleproof43_1710_20261123/CONTROL.json) · [Shuffle decisions](../results/shuffleproof43_1710_20261123/STAGE1.json)

The prover builds an exact supplied-prefix formula with a first hidden read per suffix. Every candidate is checked against all hidden reads. A failure adds the necessary transport and a clause justified by the observed glyph path. An unrestricted contradiction proves keylessness. The tiny audit compares all keys and distance bounds against literal deck walks. [Literal audit](../results/shuffleproof43_1710_20261123/TINY_FINAL_AUDIT.json)

## English 0 repair and freeze

The repair released rows 21 in 11.07 awake seconds. It changed 1 rows and recovered 66/67 hidden letters. Forward and backward replay certified ciphertext equivalence in all nine messages. The archived key and proposal were compared during precheck. The repair worker received only the packet, prefix domains and proposal. This post-unsealing result is feasibility evidence. [Repair and grading](../results/shuffleproof43_1710_20261123/STAGE2.json)

The frozen pipeline uses 16 starting guesses, the step 1699 whole-message engine, exact minimum row selection as fallback and an unrestricted shuffle prover. A passing panel requires at least three 1,007/1,027 equivalent readings and four keyless proofs. [Frozen inputs, budgets and acceptance](../results/shuffleproof43_1710_20261123/FREEZE.json)

The fresh panel reached 4/4 qualifying reads and its shuffles returned 4 time cap. The result was did not pass. [Input seal](../results/shuffleproof43_1710_20261123/SEALED_INPUTS.json) · [Decision seal](../results/shuffleproof43_1710_20261123/SEALED_DECISIONS.json) · [Grades](../results/shuffleproof43_1710_20261123/STAGE3.json)

The run started at 2026-11-23T21:31:48Z with 149.2 GiB free. Supervised children used 9,580.69 CPU seconds. Peak child memory was 3.61 GiB. All children were reaped. The run retained 403.99 MiB of ignored artifacts and removed 0 owned scratch files. All inputs were synthetic. [Resources](../results/shuffleproof43_1710_20261123/RESOURCES.json) · [Retention](../results/shuffleproof43_1710_20261123/RETENTION.json)

NEXT: Strengthen the unrestricted shuffle proof by pruning impossible routes from supplied reads into the hidden suffix.
