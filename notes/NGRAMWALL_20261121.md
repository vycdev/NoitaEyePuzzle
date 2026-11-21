# NGRAMWALL · Step 1569

**NGRAM-UNSAFE. No new readable puzzle text appeared.** The zero-count bigrams rejected natural prose above the 1% limit in both languages. They also rejected all five exact planted texts and conflicted with supplied letters on both Finnish 330-letter puzzles. The plan stopped the paired development, transfer, null and wall searches before launch. [Frozen plan](../results/ngramwall_1569_20261121/PLAN.md) · [Stage decisions](../results/ngramwall_1569_20261121/STAGES.json)

## Correctness and freeze

The frozen 1549 E+P and C1 pins verified. The untied 1560 EN0 and EN1 builds reproduced the ordered clause and phase hashes recorded in step 1566, and both planted keys replayed all nine messages. Ten seven-card puzzles matched brute force in all 60 checks, across 287 legal keys and 31 baseline texts. The checks exhausted the baseline and each filtered text set. [Stage 0](../results/ngramwall_1569_20261121/STAGE0.json)

| Language | Zero-count pairs / triples | Pair exclusion | Triple exclusion |
| --- | ---: | ---: | ---: |
| English | 160 / 14,545 | 5/200 (2.5%) | 173/200 (86.5%) |
| Finnish | 447 / 17,623 | 138/200 (69.0%) | 200/200 (100%) |

Each language used 50 disjoint 1,027-symbol passages from each of four alias-checked public works. The original training counts reproduced both frozen language tables byte for byte. No relevant plant source alias matched a training work. The corpus uses the frozen 27 symbols including space and has no start- or end-of-message counts. The combined pair-and-triple exclusion equaled the triple rate in both panels. [Corpus and sources](../results/ngramwall_1569_20261121/CORPUS.json) · [Zero-count lists](../results/ngramwall_1569_20261121/FORBIDDEN.json)

The EN0 build grew from 4,346,785 clauses to 4,456,874 with pairs and 14,337,214 with pairs and triples. Build-only peak RSS was 0.754 and 0.755 GiB. Both passed the 3 GiB build limit. Neither order passed the prose test. [Build measurements](../results/ngramwall_1569_20261121/SIZE.json)

## Archived power and planted survival

Either order rejected all 21 distinct wrong development texts, including all four from the original untied EN0 and EN1 pools. It also rejected the one exact text in the development archives. Across the 1558 and 1561 FI0 pools, which use the same planted puzzle, either order rejected 798 distinct wrong texts and the one exact text. The 1566 census covers all ten retained certificates. [Archived counts](../results/ngramwall_1569_20261121/POWER.json)

With their legal keys supplied, 1560 EN0, EN1, FI0 and FI1 and 1558 FI0 each became UNSAT under the pair clauses. The 1560 Finnish cribs already contained 11 and 6 forbidden pairs, so the clauses exclude every text that matches those cribs. The two historical Finnish C1 reads, at 1,024 and 1,027 correct, also failed the lists on replay. The English trigram lists conflicted with both supplied cribs. There are no new first-certificate, pool, best-correct, C1 or search CPU measurements. [Supplied-key checks](../results/ngramwall_1569_20261121/STAGE1.json) · [Witness audit](../results/ngramwall_1569_20261121/WITNESSES.json)

The clock started at 18:10:16 UTC with 116.0 GiB free. Research and retention took 1,153 awake seconds. The direct Gutenberg requests returned HTTP 503, and the mirror changed both English training body hashes. The frozen count replay used verified copies of those two public training bodies. The source audit replaced a catalogue-only alias flag with source-manifest checks before any passages were scored. Kept 241.2 MiB of local replay inputs, model assets, source captures and six representative certificates. Removed 14 copied pools after recording their hashes. This synthetic experiment earns zero recovery-gate credit. [Retention and replay commands](../results/ngramwall_1569_20261121/RETENTION.json)

NEXT: Test whether a soft n-gram penalty can rank planted texts above legal muddles on fresh copy-edited synthetic puzzles.
