# W035 — Measure ragged-column recovery without wrap links (Codex worker, GPT-6.2 Sol, 09:01:05–09:06:00 UTC, 2026-12-03)

## Result

With every row-wrap training link withheld, the solver recovered the unique planted column order in all eight synthetic cases.
The recovered orders predicted all 104 held-out `+2` links, including 32 wraps, and all 40 signed cuts. Each negative control passed 0/8.
Keeping only the even-indexed non-wrap links left 2–24 competing predictions per case and gave 0/8 unanimous predictions.
This establishes transfer under the tested synthetic conditions. Whether the Eye messages supply the required correspondences and role information remains open.

## Test as fixed before running

[W020](WORK_W020.md) recovered 8/8 orders using all training links, including 16 row wraps. `notes/IDEAS.md` records I2147-3 and I2151-4 as gathered. The `adfgx-direction-stream` entry in `data/research-map.json` checks historical columnar packing and lengths. W035 reuses W020's coordinate solver and literal grid helpers to test what happens when the generator withholds known wrap links and then thins the rest. The search found no previous run of these disclosures.

- **Inputs.** Generate four cases at each width in `(5,5,5,5,7,7,7,7)`. As in W020, use lengths `4w+1`, `4w+2`, `4w+3`, a common suffix of `2w+1` unique tags, disjoint prefix tags drawn without replacement from `0..82`, and source roles alternating `+1,−1` from index zero. Emit each ragged column top to bottom in a single secret order shared by the three reads. For one-based case number `i`, use `random.Random(20261203103500+i)` for the plant order, `20261203103600+i` for the independent holdout order, and `20261203103700+i` for tags. Retain every draw, including any independently drawn order equal to the plant.
- **Disclosures.** The generator constructs the same `+1` training correspondences for three nested menus: all links, every link whose two source positions are in the same row, and the zero-based even entries `[::2]` of that non-wrap list in ascending first-source index order. Each training packet lists its pairs in emitted-offset order and supplies only case ID, width, the first two lengths, and the sparse pairs of emitted positions. The solver treats every supplied pair as a generic `+1` constraint. It gets no source indices, wrap flags, or omitted-pair constraints. Run each menu as a separate training invocation and exhaust all `5!` or `7!` orders per case, `20,640` per menu and `61,920` overall.
- **Prediction and controls.** For every surviving order, predict every `+2` suffix link from read one to read three and every internal cut at the third length, with its zero-based offset and the two roles straddling it. Compare each set of predictions with three versions of read three: shared order and roles, independently permuted columns with the same roles, and the shared order with every holdout role flipped. Generation commits to the full deterministic holdout packet by SHA-256 without persisting the held-out reads or targets. Each training process writes and hashes its full predictions before grading reconstructs the holdout from the frozen seeds. This seals the stage outputs of the specified code, with public reproducible seeds. Independently enumerate the entire menu again by rebuilding literal ragged rows of source indices and testing index differences. Replay every surviving order's links and signed cuts at the third length from literal columns. Audit disclosure membership against the planted indices after sealing.
- **Decision.** A case passes if at least one order survives and every survivor predicts all held-out links and every signed cut exactly. The all-link positive control must pass W020's threshold of at least 6/8 exact joint cases, with at most 1/8 joint passes in each of its negative arms. With that control and complete independent replay, the primary all-non-wrap menu earns `SIGNAL` at at least 6/8 exact joint positive cases and at most 1/8 in each matched negative arm. Fewer positive passes with both primary negatives in range gives `NOTHING` for this disclosure and draw. A failed full-link control, above-threshold primary negative, or replay discrepancy gives `UNCLEAR`. The even-index menu records coverage, survivors, distinct predictions and held-out scores as a diagnostic only. Cap each stage at 60 seconds in one process. A capped search leaves the affected result unknown. These are synthetic acceptance counts for a fixed menu. No text recovery, Eye inputs, or owner plaintext-recovery gate enters the test.

## What was run

[Ragged transfer script](../../scripts/work/W035/ragged_transfer.py) and [compact receipt](../../results/work/W035/result.json). Python 3.9.6 ran one process per stage. Generation took 0.020 seconds, the three training stages took 0.494, 0.496 and 0.531 seconds, and literal replay and grading took 2.775 seconds. Both sieves evaluated `20,640` orders per disclosure, or `61,920` each. All eight mask audits and all 24 survivor-set and prediction replays agreed. No stage hit its cap.

The first grade compared decoded prediction lists with in-memory holdout tuples, which caused the full-link control to fail the equality checks. The corrected grader reads the holdout from its verified JSON packet before scoring. The training packets, all three sealed prediction packets, the holdout commitment and the frozen test text had identical hashes across both passes. The correction changed the representation used for comparison.

To regenerate from the repository root in a fresh checkout:

```sh
mkdir -p generated/work_W035
printf '*\n' > generated/work_W035/.gitignore
python3 -B scripts/work/W035/ragged_transfer.py generate
python3 -B scripts/work/W035/ragged_transfer.py train all_links
python3 -B scripts/work/W035/ragged_transfer.py train non_wrap
python3 -B scripts/work/W035/ragged_transfer.py train even_non_wrap
python3 -B scripts/work/W035/ragged_transfer.py grade
```

## Results

| Training disclosure | Links supplied | Positive links exact | Positive cut offsets exact | Positive signed cuts exact | Joint positive | Joint independent order | Joint role flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All links | 104 | 8/8 | 8/8 | 8/8 | 8/8 | 0/8 | 0/8 |
| All non-wrap links | 88 | 8/8 | 8/8 | 8/8 | 8/8 | 0/8 | 0/8 |
| Even-indexed non-wrap links | 48 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 |

Both denser disclosures found one order per case, and the order matched the plant in every case. The independent holdout order differed from its plant in all eight draws. With either denser disclosure, the role-flip control matched the links and unsigned cut offsets in 8/8 cases, while the independent-order control matched the offsets in 1/8 and the full link sets in 0/8. The even-indexed survivor counts were `3, 3, 4, 2` at width 5 and `6, 8, 24, 8` at width 7. Every survivor had a distinct joint prediction within its case.

In case 1 at width 5, the non-wrap disclosure recovered order `(4, 0, 3, 2, 1)`. It predicted emitted link `(2, 21)` across the row boundary from first-read source index 14 to third-read source index 16. The literal holdout confirmed that link and the signed cut `(4, −1, +1)`. Under the even-indexed disclosure, order `(0, 3, 2, 1, 4)` also survived and predicted `(2, 11)` and first cut `(5, +1, −1)`, so the sparse predictions were not unanimous.

## Limits

The full non-wrap disclosure retains 9 of 11 links at width 5 and 13 of 15 at width 7. This result is conditional on a supplied width, noiseless occurrence-level correspondences, the fixed suffix geometry and the declared phase convention. Other widths, different mask locations, noisy correspondences and the applicability to Eye data remain unknown. No Eye data or plaintext-recovery gate was used.

## Next

Try a fixed mask that spreads the same five or seven non-wrap links across more source-column transitions and measure unanimity on fresh cases. About 20 minutes.

WORK_SUMMARY id=W035 verdict=SIGNAL readable=no gate=none eye_data=no minutes=4
