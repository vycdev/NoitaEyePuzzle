# Inspect the step 1875 catalog

The [amended freeze](ts1875_method_v2.json) pins the scanner, source adapter, controls and score rules. The [source manifest](ts1875_sources_v2.json) lists every public asset, download location, byte hash and parsed unit count. The two Kalevala texts are tracked. For other assets, restore the listed bytes under the exact repository-local paths. Each downloaded Project Gutenberg text also has an ignored sibling `.url` with the URL in the manifest. The HELFI archive is pinned to a Git revision and only the 66 Finnish text files are parsed. The Python venv uses Python 3.12 and Beautiful Soup 4.15.0.

Each catalog cell in [Stage 3](ts1875_stage3.json) lists an edition, segmentation, normalization and exact number of labelled assignments. The zero-based ranks cover that cell without omissions. Each rank fixes nine distinct source unit identifiers in Eye slot order and returns their exact full-window, trimmed-window and tie scores. Prefix matching only needs the published 36 pairwise forks. The code assigns distinct next letters to siblings and counts the products of the remaining choices.

With assets restored, expand a row using its `pool`, `normalization` and any integer from zero through `rank_count - 1` in the catalog. For example, replace the three arguments after `lookup` with values from a nonempty cell.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/ts1875_run.py lookup 0 letters 0
```

The rank lookup uses the recorded public geometry and existing catalog. The main comparison has a separate one-use marker and this lookup leaves it untouched. The two compressed sample receipts per shape use canonical ranks, deterministic seeds in the freeze and source ordinals. The catalog acknowledges each normalization and segmentation separately. Two cells can refer to some of the same underlying source passages.

The exact candidate search only needs rows with at least one literal full-window match. For each window the scanner indexes its copied string, common prefix and distinct next letters. The search exhausts the completions of every hit pair and prunes a partial assignment only when it already exceeds an allowed mismatch count. The same argument with zero misses certifies the count of assignments satisfying all 18 full windows. The shifted-window and shuffled-pair score distributions use fixed uniform rank samples, crossed with every null draw, with weighting specified in the amended freeze. The finite samples measure score distributions. The rank counts and sparse qualification are exhaustive.
