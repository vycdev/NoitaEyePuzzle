# EARLYCOPYLETTERS · November 22, 2026 · Step 1640

No readable practice text appeared. The early and baseline arms each had zero qualifying reads in the English and Finnish pilot. All four runs reached their 120-second caps. The confirmation pair and all four matched shuffles per arm stayed behind the pilot rule.

| Practice packet | Baseline status, awake time | Early status, awake time | Legal readings, baseline / early | Qualifying C1 picks, baseline / early |
| --- | --- | --- | ---: | ---: |
| EN0 | Unresolved, 120.00 s | Unresolved, 120.00 s | 0 / 0 | 0 / 0 |
| FI0 | Unresolved, 120.00 s | Unresolved, 119.93 s | 0 / 0 | 0 / 0 |
| EN1, FI1 | Gated off | Gated off | — | — |
| Four matched shuffles | Gated off | Gated off | — | — |

The early arm installed 12 guarded projections per pilot, yielding 108 SAT clauses per packet after simplification. Formula construction took 18.8–20.2 seconds. Both arms recorded zero complete SAT reader assignments, zero legal readings, and zero selections to grade. The baseline installed zero terminal clauses before its cap. Every cap remains unresolved and zero controls were attempted. The experiment yielded no solver handoff or recovery-gate credit. [Pilot seal](../results/earlycopyletters_1640_20261122/PILOT_SEAL.json), [paired grades](../results/earlycopyletters_1640_20261122/PILOT.json), [confirmation disposition](../results/earlycopyletters_1640_20261122/CONFIRM.json).

## Guarded terminal letters

Let `D` and `E` map sites to glyphs at the entrances to two equal-update runs. When both copies apply the same pull permutation `U`, their relative map stays `E D⁻¹` because `(E U)(D U)⁻¹ = E D⁻¹`. An observed pair at any copied clock therefore carries through the last common update. Equality of terminal letters requires one reader site and hence a mapped pair at the terminal clock. A matching image forces equality. A mismatched image or preimage forces inequality by bijectivity. Every projection carries the union of guards along all supporting source paths from its observation through the final update. Independent sufficient guard sets are retained. [Eye fact 4](EYE_FACTS.md), [previous exact terminal rule](RETURNLETTER83_20261122.md).

Both arms used the step 1603 whole-packet worker's CaDiCaL seed, phases, deck refinement, text blocking and first C1 pick from the top 20. No prefix key was generated or supplied. Both installed all 456 direct source ties under their guards. The baseline tested the projected relation at each complete SAT reader assignment and added violated clauses before continuing. The early arm installed the same clauses at construction. Both checked the signed relations and exact physical replay before scoring. The cap included startup, formula construction, validation and scoring. [Frozen protocol](../results/earlycopyletters_1640_20261122/PROTOCOL.md).

The independent physical enumerator tested 6,740 keys across 15 cases on 5–7 cards. Both SAT arms exhausted the same 57 legal keys and 32 distinct texts across the cases. Matching image, conflicting image and conflicting preimage all worked on a transitive run. Three same-key, one-letter edits inside a copy span made a supporting guard false. Disabling it restored each edited plant's key, removed conclusions that lost support and kept the independent copy relation. The baseline installed a violated projection on six complete assignments in the tiny full-key searches. [Exact checks](../results/earlycopyletters_1640_20261122/EXACT.json).

## Practice packets

Four new nine-body plants were generated from seeded passages in local public English and Finnish books. Each had a separate random width-four key and replayed all nine ciphertexts under independent encryption and decryption. All four accepted their first key draw. The published mask supplied 899 of 1,027 letters, and direct ties fixed three more. Each plant gave three terminal relations involving cells the direct ties left open, including two equalities bridging a known and an open cell. The matched shuffles preserved the crop, each asserted copy glyph and every complete per-body suffix glyph multiset. They changed 113, 111, 110 and 110 glyphs in packet order EN0, FI0, EN1 and FI1. [Freeze](../results/earlycopyletters_1640_20261122/FREEZE.json), [packet commitments and guarded proofs](../results/earlycopyletters_1640_20261122/PACK.json).

## Timing and retention

The measured-awake clock started at **22:26:09 UTC**. The exact checks checkpointed at 255.69 awake seconds, packing at 402.17 and the pilot decision at 890.29. The four serial pilot workers used 469.88 CPU seconds and peaked at 2.50 GiB resident. The exact checks and packet generation used another 6.05 CPU seconds. Actual Eye inputs and the sealed packets stayed closed. [Clock](../results/earlycopyletters_1640_20261122/START.json), [closeout](../results/earlycopyletters_1640_20261122/CLOSEOUT.json).

The retained files under `generated/earlycopyletters1640/` are the masked packets and copy geometry in `inputs/`, planted keys and withheld truth in `checker/`, and compact sealed worker snapshots in `outputs/`. These support replay of the paired practice comparison. Cleanup removed 235.8 MiB, chiefly duplicate score tables that can be restored from the pinned archive. The retained files total 237 KiB. [Retention manifest](../results/earlycopyletters_1640_20261122/RETENTION.json), [reproduction commands](../results/earlycopyletters_1640_20261122/REPRODUCE.md).

NEXT: Test whether adding guarded glyph-to-site constraints inside the supplied crop speeds the first complete SAT assignment on fresh 899-letter W4 practice packets.
