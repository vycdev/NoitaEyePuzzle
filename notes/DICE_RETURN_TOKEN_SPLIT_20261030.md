# DICE return token split — step 702, 30 October 2026

**Qualified descriptive census, 1,024/1,024 source blocks and 3,072/3,072 original packets.** This is synthetic supplied-plaintext accounting; no Eye input was read or fitted, and no readable Eye text appeared. There is no cipher signal, recovery credit, decoder, new gate or bits claim. See [complete tables](../results/dice_return_token_split_20261030/TABLES.md), [machine-readable report](../results/dice_return_token_split_20261030/REPORT.json), and [rate bootstrap](../results/dice_return_token_split_20261030/RATE_BOOTSTRAP.json).

The result is **qualified**: the initial pre-census join-fault tests altered fixture records rather than exercising faulty join implementations, contrary to the prescribed control protocol. Actual faulty join implementations and the other faulty paths were exercised successfully *after* the census ([receipt](../results/dice_return_token_split_20261030/FAULT_CONTROLS.json)); this does not retroactively make them pre-census controls. The pilot also did not include the later third independent recount or supplemental rate-bootstrap validation in its timed forecast. Both were completed subsequently. Finally, the archived packet contains plaintext, key, ciphertext, book and source hash, but not the entire intermediate source-factory object: eight seed regenerations match every saved source field and object, but cannot establish equality of an unsaved intermediate object. These limitations prohibit presenting this as a fully protocol-compliant measurement.

## Result

| Role | Mean S2 | Equal-token mean | Unequal-token mean | Median S2 |
|---|---:|---:|---:|---:|
| DICE24 | 62.864258 | 52.057617 | 10.806641 | 60 |
| DP24 | 35.903320 | 30.158203 | 5.745117 | 33 |
| K0 | 81.821289 | 72.865234 | 8.956055 | 78 |

| Paired contrast | Mean total (95% bootstrap) | Equal contribution (95%) | Unequal contribution (95%) |
|---|---:|---:|---:|
| DICE24 − DP24 | 26.960938 [25.284180, 28.546875] | 21.899414 [20.281250, 23.417969] | 5.061523 [4.590820, 5.556641] |
| DICE24 − K0 | −18.957031 [−20.980469, −16.957031] | −20.807617 [−22.826172, −18.801758] | 1.850586 [1.306641, 2.408203] |
| DP24 − K0 | −45.917969 [−47.833008, −43.880859] | −42.707031 [−44.649414, −40.738281] | −3.210938 [−3.677734, −2.750000] |

The DICE24–DP24 unequal-token contribution is positive, but accounts for **18.77%** of the gap, versus **81.23%** for equal tokens; the unequal category therefore does not carry most of this gap. The integer component totals 22,425 and 5,183 add exactly to 27,608 before dividing by 1,024. Signed shares can be negative or exceed 100% when components oppose each other: for DICE24–K0, equal and unequal shares are 109.76% and −9.76%, respectively. Component medians are descriptive only and were not subtracted as additive shares.

Equal-token hits do not prove equal machine states. Unequal-token hits are an operational collision category, not state-independent chance. DP24 changes both readers and update pools, so this comparison does not isolate a causal parity effect. The full tables show pooled and EN/FI group totals, rates and group distributions for five lag bins, plus book and language-local prototype strata with actual denominators. Opportunity classes matched in all 1,024 paired blocks, not merely in pooled totals.

## Event universe, inputs and provenance

For each of the 36 distinct body pairs, locate the first ciphertext mismatch f and independently verify that the plaintext first mismatch is identical. Exclude f=0 and f=min(lengths); count position f+k for k=1…64 only while in bounds. S2 is the sum at k=1…32. No body-wide maximum-opening mask or later mismatch restart is used. Each opportunity belongs to exactly one class according to equality of the supplied plaintext tokens at that position; a hit means equality of the two ciphertext symbols. A literal loop and separately structured NumPy event-table construction agree at each packet/pair/lag. Every event checks hit subset and total identities, and all original rows reproduce raw lag hit/opportunity arrays, S2 and E8.

The three bulk files match the original generated manifest; all 43 listed input pins and 23 named producer files match their pins or the committed producer at `e374598c` ([inventory](../results/dice_return_token_split_20261030/INPUT_INVENTORY.json)). The two 3,072-job maps are identical; there are 1,024 unique trial and source-trial values and 3,072 unique block/role identities. Packet objects, metadata, nine lengths, token and key domains, source/key hashes calculated from actual objects, and exact within-block plaintext agreement were checked. No DP24_NULL was assigned plaintext or measured. EN and FI each have 512 blocks; each language-local replica 0–3 has 128 blocks per role. DICE24 and DP24 each use their own eight language-local prototypes; K0's replica is allocation metadata. Books 1400/1342/5186 have 170/171/171 blocks and books 11940/13691/13920/36190/7000/45046 have 85/85/85/85/86/86. The source-trial residue-to-book mapping was checked across every block.

## Controls, timing and validation

The arithmetic fixtures cover excluded zero/no fork, both token classes and hits, no hits, single-class mass, unequal lengths, f versus f+1, and 32/33 and 64/65 boundaries; they are not legal-machine tests. The 1,024-block/three-role equal-only, unequal-only and zero-gap allocation plants recover their exact integer components, reversed storage order and serialization; ties, signed reversal and zero denominators are covered. The report renderer's full equal-only allocation plant was additionally parsed independently. Before census, one receipt failed JSON serialization on a NumPy boolean; conversion to a native boolean fixed formatting only, followed by a complete successful rerun. The join-control ordering defect is separately disclosed above. [Controls](../results/dice_return_token_split_20261030/CONTROLS.json), [consumer controls](../results/dice_return_token_split_20261030/CONSUMER_CONTROLS.json), [renderer control](../results/dice_return_token_split_20261030/RENDER_CONTROLS.json).

Start 12:25:32 UTC; pilot 12:29:14–12:29:32, 17.784 seconds including sequential input/setup, 48 physical round trips, both counters, report/bootstrap and regeneration of 24 originals in eight distinct language/prototype-balanced blocks. It covered all eight language-local indices and all three roles. Twice 64 times pilot duration plus 1,200 seconds is 3,476.4 seconds, below the approximately 10,578 seconds then remaining; the omitted later validation costs qualify that forecast as stated above. Census 12:29:36–12:32:10 took 153.99 seconds. Rebuild 12:32:41–12:33:10; supplemental rate validation 12:33:23–12:34:00. Clock checkpoints are in [CLOCK.jsonl](../results/dice_return_token_split_20261030/CLOCK.jsonl); the Mac is specified not to sleep. One numerical worker/thread was used.

Independent physical re-encryption and decoding matched all 3,072 keys and all **3,154,944 characters per direction**, with reset per body. Eight original seed blocks regenerated 24 original pt/key/S/book/source-hash objects exactly, not just packet hashes. The independent third recount matched every event in 16 distinct balanced blocks/48 originals. A separate route bucketed all 7,077,888 saved event records, rebuilt all group tables and 2,000 paired bootstrap contrasts from shared draw indices, and matched canonical JSON exactly; a separately expressed renderer matched Markdown byte for byte. Rate bootstrap independently compared 1,200,000 draw/cell integer numerators and denominators via block multiplicities versus explicit index expansion. See [rebuild](../results/dice_return_token_split_20261030/REBUILD_RECEIPT.json), [rate validation](../results/dice_return_token_split_20261030/RATE_VALIDATION.json) and the [generated manifest](../results/dice_return_token_split_20261030/GENERATED_MANIFEST.json).

Bootstrap seed 702662: sample complete paired blocks with replacement inside the nine actual language/book strata, keeping each stratum's original size and using the same draw indices for every role. Recompute component means, totals, conditional rates and signed shares per draw; record zero denominators as undefined. Intervals are nearest-rank 2.5% and 97.5%, rank `ceil(p*n)` on sorted defined draws, retaining ties. All share intervals here have zero undefined draws; individual rate undefined counts are in the rate file. These are conditional on this source law, nine books and finite prototypes, not independent-event evidence or population generalization.

Prior supplied-token attribution was documented in IDEAS line 4392 (O3 versus TC) and line 14215 (saved OR/AP); this is a new comparison of the completed 662 DICE24/DP24/K0 cohort, not a rerun of those or old K0/LF4 accounting.

## Reproduction

Requires Python 3.12, NumPy 2.5.4, Node v24.21.0, the exact pinned step-662 files and bulk in lane 3, and the pinned public corpora. All output destinations are in this task's ignored generated directory. Run from the repository root, one thread, with a fresh empty generated directory. The seed-replay copies are owned; their root points to the read-only lane-3 pinned dependencies and public sources. The producer entry point that writes its own directory is never run.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/dice_return_token_split_20261030/generated" XDG_CACHE_HOME="$PWD/results/dice_return_token_split_20261030/generated"
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/setup_replay702.py
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/split702.py
/Users/vycdev/eyeloop/venv/bin/python -c "import sys; sys.path.insert(0, 'results/dice_return_token_split_20261030'); import split702 as s; s.dump(s.P / 'CONSUMER_CONTROLS.json', s.consumer_controls())"
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/render_control702.py
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/faults702.py
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/run702.py 16
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/run702.py 1024
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/rebuild702.py
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/render_rebuild702.py
/Users/vycdev/eyeloop/venv/bin/python results/dice_return_token_split_20261030/rates702.py
```

The full consumer control function was run directly as recorded in the clock; `split702.py` runs the arithmetic controls. Output times are inherently non-reproducible. No new source campaign or Eye read is needed.
