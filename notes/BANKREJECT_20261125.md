# BANKREJECT1794 · Exact reader-bank checks at 840 letters

**The bank rejector failed the 90% gate.** All 9,926 score-leading alternatives reached the CPU limit. It proved zero impossible and produced zero verified full-prefix keys. The archived English practice certificate replayed all nine messages. This run decoded no new text, and the fresh v4w walk and next panel stayed gated.

## What the 840 letters establish

The pilot included every development bank at or above the planted score within the archived 1e-8 tie tolerance. One archived English deck contributed 9,433 banks. Of all candidates, 9,733 found an exact opening-window model consistent with the short-path constraints. The median was 0.789 CPU seconds per bank, including cleanup. The 0.74-second solver allowance was checked between conflict batches. The slowest bank used 1.476 CPU seconds. [Power](../results/bankreject_1794_20261125/POWER.csv) · [Counts](../results/bankreject_1794_20261125/POWER_CHECK.json)

Two tied banks differ from the planted banks only at readers absent from the 840 letters. The same legal reset and move rows fit each tie because the prefix never queries the moved reader. No window drawn from the supplied letters can distinguish those two pairs. The other 9,924 banks change observed readers. For 406 of those, the first changed read is after clock eight. Across the pilot the latest first changed read is at clock 76, counting the first observation as one. [Development gate](../results/bankreject_1794_20261125/STAGE1.json)

All ten leading alternatives fit twelve opening positions per message. Five fit fourteen and one fit fifteen. An opening-only contradiction therefore needs at least 13 positions for each of the ten, at least 15 for five, and at least 16 for one. The checks at 16, 32, 64 and all 840 supplied letters capped on every leader. The ten separate 60-CPU-second retries also capped. The first sufficient length remains undetermined for banks that change observed readers. [Window probes](../results/bankreject_1794_20261125/WINDOWS.json) · [Shorter steps](../results/bankreject_1794_20261125/BRACKETS.json)

The 30 fresh known-key decks produced zero false rejections. All 30 full-prefix searches capped, with 10 intermediate window fits. The four- and six-card oracles agreed on all 12,303 cases, including 240 impossible four-card cases that passed the one-move test. Both development letter shuffles were keyless at the common reset. [Soundness](../results/bankreject_1794_20261125/SOUNDNESS.json) · [Oracles](../results/bankreject_1794_20261125/ORACLE.json) · [Controls](../results/bankreject_1794_20261125/CONTROLS.json)

## Exact test

At clock `t`, a card at site `r` has coordinate `(r + t) mod 83`. An advance preserves this coordinate. Each row can leave all sites fixed, cycle three, or swap two disjoint pairs anywhere on the deck. Row zero stays fixed under the 1789 law.

The solver traces each opening observation backward to the common reset. Equal glyphs must reach one position and different glyphs must reach different positions. The remaining positions can be filled bijectively. Across the full prefix, paths that disagree with pure advance require a move. When every move on either side of a hop preserves the traced coordinates, that hop must give the observed equality or inequality. Selected short paths encode the full composition.

The solver replays its proposed rows on all 840 letters and adds an exact path constraint for each batch of conflicts. An inconsistent subset proves the bank impossible. A full witness certifies a legal reset and re-encryption. A cap leaves feasibility unresolved. The circuit uses only the candidate sites, supplied letters and glyphs.

## Replay and scope

The run started at 21:19:03 UTC with 124.4 GiB free. Stage 0 passed after 1,261.2 awake seconds against the 1,500-second limit. All 25 ranked lists matched byte for byte, including all eight holdout seals. The archived English certificate and a new known-key deck each replayed all nine messages and 1,027 letters. A build retry corrected a missing linker option. The faster replay preserved the scores and rank order. Three brief trial compiles overlapped the replay and inherited the shell's temporary directory. [Replay](../results/bankreject_1794_20261125/REPLAYS.json) · [List hashes](../results/bankreject_1794_20261125/LISTS.json)

The work used synthetic data throughout. Retained about 120 MiB of local replay material, including all 25 regenerated lists and their public sources. The repository contains the rejector, the replay code and compact receipts. [Retention](../results/bankreject_1794_20261125/RETENTION.json)

NEXT: Build an incremental exact 840-letter solver that shares row constraints across neighboring archived English banks.
