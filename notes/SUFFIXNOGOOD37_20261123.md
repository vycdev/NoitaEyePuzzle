# Blocking failed 37-card endings · step 1674 · November 23, 2026

**The opened FI0 plant recovered readable synthetic text (1,027/1,027).** The opened English pilot stopped the sealed panel. [Tracked row](../results/suffixnogood37_1674_20261123/TRACKED_ROW.json)

The archived English pilot closed 34 of 36 roots in 1,498.48 seconds. Setup and partitioning took 30.06 seconds and the recorded search interval took 1,467.97 seconds. Zero prefix keys reached replay, so replay failures took zero seconds. A replay clause cannot help before the first key. [Diagnosis](../results/suffixnogood37_1674_20261123/STAGE0.json)

At a hidden position one glyph can occupy only one reader slot. The proof follows that glyph from a supplied emission or a previously certified hidden emission, recording its move cells. Agreement on those cells reproduces every earlier hidden read in the failed message and its first unreadable slot. All 40 clauses preserved the complete legal replay set across 16 tiny cases and 735,354 literal keys, including 6 cases with no legal replay. The 37-card key passed forward and reverse replay. A legal one-row change failed the supplied prefix with its arcs still in-domain. [Checks](../results/suffixnogood37_1674_20261123/STAGE1.json)

| Practice case | Outcome | Awake s | Root closed / total | Keys / s | Clauses | Mean / median cells |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| FI0 opened plant | 1,027/1,027 | 83.98 | 35 / 36 | 0.012 | 0 | — |
| FI0 shuffle | Exhausted | 83.39 | 36 / 36 | 0.012 | 1 | 89.00 / 89.0 |
| Opened English pilot | Time cap | 2,398.97 | 35 / 36 | 0.000 | 0 | — |
| FI1 shuffle | Exhausted | 106.79 | 36 / 36 | 0.009 | 1 | 107.00 / 107.0 |
| EN0 sealed plant | Gate closed | — | — | — | — | — |
| EN1 sealed plant | Gate closed | — | — | — | — | — |
| EN0 shuffle | Gate closed | — | — | — | — | — |
| EN1 shuffle | Gate closed | — | — | — | — | — |
| FI1 opened plant | Gate closed | — | — | — | — | — |

FI0 shuffle used one 89-literal clause versus 938 literals in the old block. It ruled out at least 250,047,000,000 prefix keys.
FI1 shuffle used one 107-literal clause versus 888 literals in the old block. It ruled out at least 2.36e+36 prefix keys.
The longer English run saw zero prefix keys and learned zero clauses. The sole open terminal piece was 0.1.

The counts vary wholly unused rows and give disjoint lower bounds. Exact removal counts are available for the tiny cases. The baseline visited 20,404 and 21,382 failed keys before the Finnish shuffles capped at about 1,799 seconds each. [Independent shuffle audit](../results/suffixnogood37_1674_20261123/SHUFFLE_AUDIT.json) · [First opened gate](../results/suffixnogood37_1674_20261123/STAGE2A_DECISIONS.json) · [Second opened gate](../results/suffixnogood37_1674_20261123/STAGE2B.json)

Started at 2026-11-23T07:24:58+00:00 on the Mac awake clock. Kept clause logs, snapshots, the inherited freeze and committed pins, and the unopened English packets in the 1668 archive. The Finnish cases were opened practice inputs. This run earned zero actual-puzzle recovery credit. [Retention](../results/suffixnogood37_1674_20261123/RETENTION.json)

NEXT: Benchmark a formula built from consecutive sightings of each glyph on the unresolved English pilot pieces to find its first key.
