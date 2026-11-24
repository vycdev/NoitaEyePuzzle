# Hidden-letter shuffle proofs and English row repair · Step 1710

**Readable English practice text appeared.** The English 0 repair recovered 1,026/1,027 letters and replayed all nine messages exactly. The six shuffle reruns reached their caps with no full proof or legal key.

The step replayed all 16 archived English 0 proposals and rebuilt the winning start. It matched 938/960 supplied letters. All four archived planted keys passed the whole-message formula and independent round trips. Step 1705's sealed score was 3/4. [Precheck and known-key replay](../results/shuffleproof43_1710_20261123/STAGE0.json)

| Archived shuffle | Full proof | Bounded exclusion, changed rows | Cap | Legal key | Awake seconds |
| --- | --- | ---: | --- | --- | ---: |
| 43-en0-960 | — | ≤0 | Yes | — | 479.41 |
| 43-en1-960 | — | ≤0 | Yes | — | 479.43 |
| 43-fi0-960 | — | ≤0 | Yes | — | 479.43 |
| 43-fi1-960 | — | ≤0 | Yes | — | 479.10 |
| LJ-EN | — | ≤0 | Yes | — | 479.16 |
| EN-76681 | — | ≤0 | Yes | — | 479.33 |

Each archived shuffle ruled out any key with zero action-row changes, allowing the reset deck to vary. The incremental run on the Finnish reference capped at 479.09 seconds. The eager solver reproduced its full proof in 412.60 seconds. [Reference replay](../results/shuffleproof43_1710_20261123/CONTROL.json) · [Shuffle decisions](../results/shuffleproof43_1710_20261123/STAGE1.json)

The prover builds an exact supplied-prefix formula with a first hidden read per suffix. Every candidate is checked against all hidden reads. A failure adds the necessary transport and a clause justified by the observed glyph path. An unrestricted contradiction proves keylessness. The tiny audit compares all keys and distance bounds against literal deck walks. [Literal audit](../results/shuffleproof43_1710_20261123/TINY_FINAL_AUDIT.json)

## English 0 repair and freeze

The exact selector proved that at least one row had to change. Freeing row 21 recovered 66/67 hidden letters in 11.07 awake seconds. Forward and backward replay certified ciphertext equivalence in all nine messages. The archived key and proposal were compared during precheck. The repair worker received only the packet, prefix domains and proposal. This post-unsealing result is feasibility evidence. [Repair and grading](../results/shuffleproof43_1710_20261123/STAGE2.json)

The frozen pipeline uses 16 starting guesses, the step 1699 whole-message engine, exact minimum row selection as fallback and an unrestricted shuffle prover. A passing panel requires at least three 1,007/1,027 equivalent readings and four keyless proofs. [Frozen inputs, budgets and acceptance](../results/shuffleproof43_1710_20261123/FREEZE.json)

All four fresh plants qualified. English 0 and Finnish 1 each recovered 1,025/1,027 letters, and English 1 and Finnish 0 recovered all 1,027. All four shuffles ruled out a key with zero row changes and remained unresolved at their caps. The awake-time limit shortened the final Finnish shuffle to 249.43 seconds. The panel fell short of the four-full-proof gate. Decisions were published before grading. [Input seal](../results/shuffleproof43_1710_20261123/SEALED_INPUTS.json) · [Decision seal](../results/shuffleproof43_1710_20261123/SEALED_DECISIONS.json) · [Grades](../results/shuffleproof43_1710_20261123/STAGE3.json) · [Seal and source audit](../results/shuffleproof43_1710_20261123/SEAL_AUDIT.json)

The run started at 2026-11-23T21:31:48Z with 149.2 GiB free. Supervised children used 9,580.69 CPU seconds. Peak child memory was 3.61 GiB. All 91 children were reaped. The run retained 403.99 MiB, including the sealed packets, selected proposals, proofs and repair receipts. All inputs were synthetic. [Resources](../results/shuffleproof43_1710_20261123/RESOURCES.json) · [Retention](../results/shuffleproof43_1710_20261123/RETENTION.json)

NEXT: Strengthen the unrestricted shuffle proof by pruning impossible routes from supplied reads into the hidden suffix.
