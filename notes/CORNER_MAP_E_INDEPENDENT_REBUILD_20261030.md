# Corner and repeat-map E independent rebuild — step 711

**INCOMPLETE. No readable text appeared or was sought.** The independent scientific E rebuild, pilot and census were not completed; there is no agreement verdict and no weight change. The limiting issue is unfinished implementation of the required detector, five-floor instruments and full pre-pilot control harness. This is not an external-data blocker or a demonstrated runtime failure. The requested hard-cap runtime-release test was not reached.

Started 2026-10-30 12:54:49 UTC; UTC elapsed was conservatively treated as awake time. The work used one Python worker with numerical thread limits of one, no fresh draws and no Eye input. The owner gate was not invoked. The two requested cohort manifests match the committed 661 delivery at `99caea60` and 680 delivery at `c4bbdd39`; the 680 protocol matches science commit `af578177`. All six manifest-named main jobs, packets and rows files match their recorded SHA-256 and sizes. The three anchors resolve locally. This is a limited authentication, not the requested complete dependency-pin audit or verification of a third bulk manifest.

The 512 distinct selected trial IDs, roles, quota and reasons are in [SELECTION.json](../results/corner_map_e_independent_rebuild_20261030/SELECTION.json). Each cohort has 4,096 complete-support blocks; 256 were selected, 128 per language and all nine books. Per cohort the English book quotas are 43/43/42 and the Finnish quotas are 22/21/21/21/21/22, assigned in ascending book ID. Every historical positive on complete support was selected first, then remaining within-stratum blocks were sampled with Python's `random.Random(711760)`. The source selection is exposed and deliberately enriched for positives, so its counts are not rate estimates or a new test of the historical p value.

| Cohort | Selected blocks / packets | Historical E-positive selected blocks / packets | E-positive outside complete support, unaudited blocks / packets |
|---|---:|---:|---:|
| 661 | 256 / 1,280 | 24 / 25 | 18 / 18 |
| 680 | 256 / 2,304 | 38 / 56 | 85 / 106 |

Packet extraction verified identity, language and book, recomputed the saved source and key hashes, and checked shared source hashes within each trial and source law. The 680 S0, S3 and S3x laws were kept distinct. These checks concern saved metadata and do not independently replay the physical cipher or reconstruct any scientific result. See [EXTRACTION.json](../results/corner_map_e_independent_rebuild_20261030/EXTRACTION.json).

A preliminary independently written graph and post-fork lag module passes limited smoke controls for empty, edge, chain, duplicate and self edges, basic forks and the corner predicate. It is not the required full control suite: the canonical finder, five floors, physical replay, fault injections, allocation/report fixtures and slow checks remain missing. Therefore no retained pilot, full scoring, comparisons, regeneration or agreement tables were attempted. E-positive counts above are historical row flags, not independently audited events. The scripts and [ignored-bulk manifest](../results/corner_map_e_independent_rebuild_20261030/GENERATED_MANIFEST.json) preserve the partial work.

From the repository root, with the named lane-1 saved streams available, reproduce selection and packet metadata checks serially with:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/corner_map_e_independent_rebuild_20261030/generated"
/Users/vycdev/eyeloop/venv/bin/python -B results/corner_map_e_independent_rebuild_20261030/select711.py
/Users/vycdev/eyeloop/venv/bin/python -B results/corner_map_e_independent_rebuild_20261030/extract711.py
/Users/vycdev/eyeloop/venv/bin/python -B results/corner_map_e_independent_rebuild_20261030/instruments711.py
```

NEXT: Complete the independent passage and five-floor control harness, then run the frozen 16-block pilot before deciding whether to release the selected census.
