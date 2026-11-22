# COMPACTTOUCH83 · Step 1616 · November 22, 2026

The single public evaluation certified **107 total card touches** under the common-reset model. That was below the English free-move range of 109–149 and tied the bottom of the Finnish range of 107–136. The frozen rule required a strictly out-of-range result on the same side for both languages, so the run supplies no numbered Eye fact or constraint handoff. No readable text appeared. [Public result](../results/compacttouch83_1616_20261122/EYE.json) · [Self-contained proof](../results/compacttouch83_1616_20261122/EYE_PROOF.json)

## What the proof measures

The calculation uses the nine step 1614 bodies after dropping their first values. A common reset, a deterministic shared update and fixed injective readers at `floor(83a/27)` give one state per ciphertext prefix. Each trie edge is numbered by its child prefix in first-encounter order. Pure +1 advance takes the glyph at site `s` to `s−1`, preserving its phase `s + depth (mod 83)`. When two sightings of a glyph have disjoint reader-phase domains, some edge on their connecting path must move that glyph differently. The calculation checks paths of at most 32 edges, including paths between bodies.

For glyph `g`, let `U_g` contain the edges of its retained paths and let `h_g` be their exact minimum hitting-set size. The necessary inequality is `Σ_g Σ_{e∈U_g} touch(e,g) ≥ Σ_g h_g`. Each term names one edge/glyph incidence. The public proof uses 147 raw sighting pairs and 1,971 contributing literals. Maximum move width and the number of distinct letter actions require separate evidence. [Step 1614 derivation](TOUCHBUDGET83_20261122.md) · [Frozen inputs and framing](../results/compacttouch83_1616_20261122/PROTOCOL.json)

## Proof and controls

The compact proof stores a feasible edge set and a refutation at one fewer touch for each glyph. The independent verifier rebuilds raw paths from prefix tuples and reader-phase sets, then removes duplicate paths and strict supersets. A branch covers every edge of an unhit path. A leaf exhibits more pairwise disjoint remaining paths than the budget allows. A reference to an earlier node is accepted only when its unhit path family and remaining budget both match.

All **32,768** toy path families agreed with exhaustive masks. The legal fork certified **3**, the mixed line **7**, and the pinned line and pure fork **0** each. Ten tamper tests rejected changes to planted and feasible masks, path indices, branch coverage, references or budgets. All **13** saved certificates matched at every glyph. Their combined proof payload fell from **106,083 to 11,744 bytes**. The first Finnish free-move packet from step 1614 replayed at seed **1614001000**, certified **119** touches, and shrank from **123,375 to 1,721 bytes**. Its independent verification took **0.033 s**. Byte counts compare uncompressed step 1614 JSON with uncompressed compact JSON. [Toy receipt](../results/compacttouch83_1616_20261122/TOYS.json) · [Re-encoding and stress receipts](../results/compacttouch83_1616_20261122/BUILD_PACKETS.jsonl)

## Fresh matched results

Free moves won **4/4 English and 4/4 Finnish** pilot pairs and **16/16 in each language** in confirmation. All **40/40** pure-advance packets certified zero. Both physical replays and true masks passed on **120/120** planted packets. All **152/152** fresh practice packets had exact certificates, including **32** opening-preserving suffix shuffles used for descriptive comparison. The matched design used the same source and reset in each trio and froze disjoint seeds before generation. [Pilot](../results/compacttouch83_1616_20261122/PILOT.json) · [Confirmation](../results/compacttouch83_1616_20261122/CONFIRM.json)

The table compares each 16-packet confirmation arm with the public bound of 107. Lower and upper ranks include ties and add one to the numerator and denominator.

| Language | Arm | Bound range | Below / tied / above | Lower rank | Upper rank |
| --- | --- | --- | --- | --- | --- |
| English | W4 | 42–82 | 16 / 0 / 0 | 17/17 | 1/17 |
| English | Free moves | 109–149 | 0 / 0 / 16 | 1/17 | 17/17 |
| English | Pure advance | 0–0 | 16 / 0 / 0 | 17/17 | 1/17 |
| English | Suffix shuffle | 89–113 | 10 / 0 / 6 | 11/17 | 7/17 |
| Finnish | W4 | 49–75 | 16 / 0 / 0 | 17/17 | 1/17 |
| Finnish | Free moves | 107–136 | 0 / 1 / 15 | 2/17 | 17/17 |
| Finnish | Pure advance | 0–0 | 16 / 0 / 0 | 17/17 | 1/17 |
| Finnish | Suffix shuffle | 89–128 | 11 / 2 / 3 | 14/17 | 6/17 |

The public proof payload was **1,411 bytes** versus **12,052** in the old format. With the framed glyphs it occupies **4,764 bytes**. It was checked in **0.023 s** during the one public stage. That stage used glyphs alone and gives no recovery-gate credit. [Public receipt](../results/compacttouch83_1616_20261122/EYE.json)

## Replay and runtime

The run started at **16:02:22.713153 UTC** with **127.03 GiB** free. The public stage ended at **432.858 awake seconds**, after **70.83 CPU seconds** across the four reaped workers and their supervisors. The peak worker RSS was **59.39 MiB**. The largest packet compute and verifier times were **0.821 s** and **0.038 s**, within their **10 s** and **5 s** limits. [Start](../results/compacttouch83_1616_20261122/START.json) · [Resource and replay closeout](../results/compacttouch83_1616_20261122/CLOSEOUT.json)

A separate serial replay reproduced all **166** synthetic packet manifests and compact proofs at **547.919 awake seconds** from the start, using **68.11 additional worker CPU seconds**. The temporary synthetic proofs were then removed. The tracked manifests carry per-glyph minima, proof sizes and hashes. Run `~/eyeloop/venv/bin/python -B scripts/ct1616_run.py replay-synthetic STAGE` with `BUILD`, `PILOT` or `CONFIRM` to reconstruct each retained synthetic packet and check its proof against the manifest. The protocol pins the four pre-existing public book bodies needed for replay. The same script's `replay-public` command checks the saved proof using its included glyphs. [Synthetic replay](../results/compacttouch83_1616_20261122/SYNTHETIC_REPLAY.json)

NEXT: Benchmark the short-path clauses as pruning constraints on fresh synthetic 83-card hidden-letter searches.
