# Cached one-row ending repair · November 22, 2026 · Step 1642

**Readable English and Finnish practice text appeared at 840 supplied
letters.** Stock C1 found a one-row repair at 1,023 of 1,027 letters on the
fresh English plant and all 1,027 on the fresh Finnish plant. The English
repair differs at four positions in body 7. The planted and selected legal
keys both re-encrypt all nine bodies exactly, certifying those differences.
Both exact-crop shuffles completed with C1 abstention. [Sealed pilot grades](../results/cachedrowrepair_1642_20261122/PILOT.json)

## Replay and scoring

The unchanged step 1638 native sweep tries 5,979,772 keys per packet and
checks the full text of eight fixed bodies, the known weak-body prefix,
and the readability of every weak-suffix glyph. It retains the first
legal key for each distinct text. The cached worker grades that entire
text set. It calculates the fixed-body score terms once and starts the
weak-body four- and five-gram lookups from the last three or four known
letters. It adds each hidden term in the stock order, including the terms
from fixed bodies after the weak body. This preserves floating-point
rounding. The stock five-gram rank and lexicographic text tie break feed
the unchanged C1 top-20 decision. An independent inverse-row codec
re-encrypts all nine bodies for each finalist and published key.
[Protocol](../results/cachedrowrepair_1642_20261122/PLAN.md)

The 128-text Finnish trace took 0.949 awake seconds for stock physical
replay and 0.289 for scoring. An independent literal oracle matched all
key and text sets on 27 tiny cases, with 11,479 candidate keys and 452
legal witnesses. The pinned stock comparison covered 276 historical
English plant readings and all 4,458 Finnish shuffle readings. Every
score matched bit for bit, including two five-gram ties on distinct
texts. All ranks, top-20 guards and finalist keys agreed. C1 reproduced
the historical English rank-6 R2 repair and the Finnish abstention.
[Trace](../results/cachedrowrepair_1642_20261122/TRACE.json) · [Tiny fixtures](../results/cachedrowrepair_1642_20261122/TOYS.json) · [Stock parity](../results/cachedrowrepair_1642_20261122/PARITY.json)

On 4,096 evenly spaced Finnish plant readings, replay, scoring and
selection took 40.807 seconds stock and 0.522 seconds cached. The scores,
ranks and decisions again matched. Grading rose from 100 to 7,840 texts
per second, a 78.1-fold gain. Extrapolating to 124,768 readings gave a
39.006-second inclusive estimate, with an 11.533-second measured native
sweep, 6.558 seconds for full-stream parsing and pin checks, and five
seconds allowed for startup and publication. The first parity command
stopped before scoring because it looked for a nested count in the trace
receipt. The corrected loader read the original pinned files.
[Equal-work benchmark](../results/cachedrowrepair_1642_20261122/BENCH.json)

## Fresh bilingual pilot

The first frozen source seed in each language supplied an eligible packet.
Each starting key read 1,009 letters correctly and C1 abstained. In both
plants the unique marker row was exercised at letter 97 of the weak
body. Its replacement changed 18 hidden letters and preserved the
840-letter crop and the other eight full bodies. Restoring that row
reaches the planted text. Each shuffle changed 19 glyph positions and
preserved the crop, eight fixed bodies, starting key and weak-suffix glyph
counts. The checker graded after all four outputs were sealed.
[Frozen settings and seeds](../results/cachedrowrepair_1642_20261122/FREEZE.json) · [Packet pins](../results/cachedrowrepair_1642_20261122/PILOT_INPUTS.json)

| Packet | Legal keys | Distinct readings | Sweep s | Grading s | Inclusive awake s | Worker CPU s | Stock C1 |
|---|---:|---:|---:|---:|---:|---:|---|
| English plant | 301,095 | 64,736 | 5.097 | 6.347 | 12.648 | 12.295 | R2, 1,023/1,027 |
| English shuffle | 126,142 | 64,939 | 5.054 | 6.365 | 12.447 | 12.148 | Abstained |
| Finnish plant | 1,737,016 | 93,528 | 12.449 | 8.599 | 22.233 | 21.225 | R2, 1,027/1,027 |
| Finnish shuffle | 103,142 | 35,775 | 8.866 | 3.639 | 13.470 | 13.212 | Abstained |

Each worker swept all 5,979,772 keys within its 300-second inclusive cap.
The shuffles contained legal alternatives and C1 selected none. The Finnish
repair's hidden ending includes “on pohjolan venehen”. The English
repair's hidden ending includes “relied on”.
[English seals](../results/cachedrowrepair_1642_20261122/SEAL_en_plant.json) · [English shuffle](../results/cachedrowrepair_1642_20261122/SEAL_en_control.json) · [Finnish seal](../results/cachedrowrepair_1642_20261122/SEAL_fi_plant.json) · [Finnish shuffle](../results/cachedrowrepair_1642_20261122/SEAL_fi_control.json)

## Archived FI1 at 840 supplied letters

The passing bilingual pilot triggered one FI1 plant run and one matched
weak-suffix shuffle. The seed was the step 1628 prefix key and sole
retained legal ending. The step 1631 replay corroborated its provenance.
The three ignored input pins matched at their exact locations in lane 1.
The seed independently replayed all nine ciphertexts at 1,007 of 1,027
letters and C1 abstained. Step 1628 had spent 437.026 seconds of a
900-second prefix budget, with a separate 90-second ending budget and
90.252 seconds measured through reaping. This step used a separate
300-second inclusive repair cap for each packet.
[Step 1628](PREFIX840LONG_20261122.md) · [Step 1631](ROBUSTENDING840_20261122.md) · [Pin checks](../results/cachedrowrepair_1642_20261122/FI1_PREFLIGHT.json) · [Seed receipt](../results/cachedrowrepair_1642_20261122/FI1_INPUTS.json)

| Packet | Legal keys | Distinct readings | Sweep s | Grading s | Inclusive awake s | Worker CPU s | Stock C1 |
|---|---:|---:|---:|---:|---:|---:|---|
| FI1 plant | 1,271,575 | 24,322 | 8.236 | 2.502 | 11.729 | 11.411 | Abstained |
| FI1 shuffle | 337 | 272 | 6.428 | 0.381 | 7.675 | 7.548 | Abstained |

The checker compared the completed FI1 pool with the answer after both
outputs were sealed. The exact 1,027-letter text was unique in the pool
and ranked first by five-grams. An independent replay verified the
one-row witness on all nine bodies. Its five-gram lead was 0.375757 and
its weakest body cleared the Finnish guard. Its pooled four-gram score
of −2.473244 missed C1's −2.460 floor, as did every other finalist.
The recorded C1 decision was abstention. The planned trigger for testing
independently found starting keys remains unmet.
[FI1 outcome](../results/cachedrowrepair_1642_20261122/FI1.json) · [Plant seal](../results/cachedrowrepair_1642_20261122/SEAL_FI1_plant.json) · [Shuffle seal](../results/cachedrowrepair_1642_20261122/SEAL_FI1_control.json) · [Post-seal audit and exact witness](../results/cachedrowrepair_1642_20261122/CLOSEOUT.json)

The tracked result is **opened 840-letter repair feasibility** on two
fresh reachable plants and the archived prefix key. The sealed frontier
remains 899. The 1609 and both gp1581 packets stayed closed. This
synthetic experiment provides zero owner-gate credit and used no Eye
input.

## Timing and retention

The awake clock started at 23:12:01 UTC. Research reached its checkpoint
after 537.719 awake seconds. The six sequential search workers finished
and were reaped in 80.202 awake seconds and 77.839 CPU seconds total.
The trace and parity benchmark used 129.837 CPU seconds separately.
Every launch checked free disk and every stage recorded its awake clock.
The compact receipts retain input and native-stream hashes, selected
keys, and the retrospective FI1 witness. Cleanup removed all 46 owned
generated files, totaling 148,804,412 bytes. The named lane 1 inputs remain
available at their original locations for reproduction.
[Timing](../results/cachedrowrepair_1642_20261122/TIMING.json) · [Stages](../results/cachedrowrepair_1642_20261122/STAGES.json) · [Cleanup](../results/cachedrowrepair_1642_20261122/RETENTION.json) · [Reproduction](../results/cachedrowrepair_1642_20261122/REPRODUCE.md)

NEXT: Test a revised Finnish C1 four-gram guard on fresh complete one-row pools with matched weak-suffix shuffles.
