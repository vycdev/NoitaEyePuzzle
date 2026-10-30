#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];p=json.loads((P/'PLACEMENTS.json').read_text());d=json.loads((P/'DECOMPOSITION.json').read_text());ref=json.loads((P/'REFERENCE_TABLES.json').read_text());v=json.loads((P/'TARGET_REBUILD.json').read_text());a=json.loads((P/'VALIDATION.json').read_text());s=v['reconstructed_scalar']
def fmt(x):return 'undefined' if x is None else f'{x:.4f}'
def show(x):
 z=x['bootstrap_midquantile_95'];return f"{x['band'][0]}–{x['band'][1]}; {x['below']}/{x['equal']}/{x['above']}; {fmt(x['midquantile'])} [{fmt(z[0])},{fmt(z[1])}]"
def sub(x):return f"{x['band'][0]}–{x['band'][1]}; {x['below']}/{x['equal']}/{x['above']}; {fmt(x['midquantile'])}"
lines=['| Cohort / role / language / scope | n | D: band; below/equal/above; mid [bootstrap 95%] | C: band; below/equal/above; mid [bootstrap 95%] | within C: band; below/equal/above; mid | cross C: band; below/equal/above; mid |','|---|---:|---|---|---|---|']
for key,x in p.items():lines.append(f"| {key} | {x['n']} | {show(x['D'])} | {show(x['C'])} | {sub(d[key]['within'])} | {sub(d[key]['cross'])} |")
table='\n'.join(lines)
text=f'''# Ordered adjacent-label coverage — step 714

**Completed descriptive screen; no readable text appeared or was sought.** The one authorized c1 reading gives T={s['T']}, D={s['D']}, C={s['C']} and X={s['X']}. Within-body collisions contribute {s['within']} and cross-body collisions {s['cross']}; {s['repeated']} directed types repeat, maximum multiplicity is {s['maximum']}, and the diagonal edge count is {s['diagonal']}. The large cross-body contribution includes effects of shared openings. It is not evidence of a recovered source or cipher.

Start 2026-10-30 13:04:28 UTC; three-hour awake cap and 20-minute delivery reserve. UTC elapsed is the stated never-sleeping Mac's awake proxy. One numerical worker/thread was used. Stage checkpoints are in [CLOCK](../results/ordered_digraph_coverage_screen_20261030/CLOCK.jsonl); some substage start times were not separately recorded. No model, source, null chain, decoder, key fit, weight change or recovery-gate credit was added.

## Measurement and scope

For each of nine separately reset c1 bodies, exclude the first marker and count ordered adjacent pairs only inside that body. With multiplicity n(u,v), T is the total edge count, D the number of nonzero types, C the sum of n(n−1)/2 and X=T−D. The within-body C values sum to {s['within']}; subtracting that from pooled C gives {s['cross']} cross-body collision pairs. D is the union of types across bodies, not a sum of body D values. Direction is preserved. The per-body D/C/X and sufficient directed tables are in [target receipt](../results/ordered_digraph_coverage_screen_20261030/TARGET_RECEIPT.json) and [count tables](../results/ordered_digraph_coverage_screen_20261030/TARGET_COUNTS.json).

The prior canonical-lzw-pair-exclusion node and [actual certificate](../results/lzw_pair_root_v1/ACTUAL_RESULT.json) exposed seven repeated pair types within four of eight bodies. Exact canonical names and lengths were reconciled individually: those eight bodies agree, including seven excess occurrences. The ninth body adds two within-body collisions. That historical result did not give pooled cross-body multiplicities; this screen is exposed and is not a new holdout or a reopening of LZW.

## Reference and target placements

Completed cohorts: 644 has 4,096 blocks each of R_6_3, R_6_3_NULL and K0; 662 has 1,024 blocks each of DP24, DP24_NULL and K0. Each role has equal EN/FI allocation. All 15,360 roles completed, with no missing roles: 10,240 original groups and 5,120 nulls. The two K0 ensembles are not pooled as independent source/key replications. The corner is the inherited five-floor, S2 and occupancy selection, recomputed from saved primitive fields and lag arrays; it is not an independent entire-cohort discovery.

Each cell below gives the empirical nearest-rank 2.5%–97.5% band, counts below/equal/above the target, and the mid-quantile. Brackets after D and C give 95% nearest-rank intervals from 2,000 deterministic whole-source-block resamples within each cohort's language/book strata, carrying roles and parents together. Empty draws are undefined and counted in [placements](../results/ordered_digraph_coverage_screen_20261030/PLACEMENTS.json); full reference band uncertainty, sums, conditional denominators and contextual distributions are in [reference tables](../results/ordered_digraph_coverage_screen_20261030/REFERENCE_TABLES.json). These are correlated descriptive predictive placements, not family probabilities, joint p values or independent evidence. Nulls are structure-matched randomized controls with their actual parent allocation and finite proposal/rejection limits, not asserted legal encryptions. The resampling does not infer a population of books, and the 662 prototype pool remains finite.

{table}

## Controls, authentication and closure

The hand fixture [0,1,0,1] / [0,1] gives T=4, D=2, C=3, X=2, one repeated type, within C=1 and cross C=2. Empty/unequal/singleton bodies, loops, reversed orientation, a forbidden boundary edge, unique and concentrated edges, and a shared edge without an internal duplicate were checked. Relabelling, whole-body reversal and body-order invariance pass. Dense 83×83 and independently structured literal dictionary routes agree on every role. [Controls](../results/ordered_digraph_coverage_screen_20261030/COUNTER_CONTROLS.json), [faults](../results/ordered_digraph_coverage_screen_20261030/FAULT_CONTROLS.json).

The actual 15,360-role consumer was rehearsed on tied, zero and strict-shift fixtures, unequal and empty corners, language reversal, missing parent, role swap and reversed storage. Faulty boundary insertion, undirected counting, summed body D, C-as-X, zero imputation and trial-only joins were detected. Independent placement and Markdown consumers matched exactly, as did all 2,000 paired-block bootstrap draws, with zero numerical tolerance. The 16-distinct-block pilot per cohort covered all nine books; 96 roles passed both counters, the third literal recount, 64 physical checks and 32 parent-null checks. Two-times projected completion plus the delivery reserve passed [the pilot gate](../results/ordered_digraph_coverage_screen_20261030/PILOT_GATE.json). The first census worker was voluntarily interrupted after a memory-retention issue was noticed; its incomplete rows are retained in ignored storage, and the complete streaming rerun is the only census used.

All 10,240 originals independently re-encrypt and decode under their supplied keys, and all 5,120 nulls pass parent histogram, protected-block, opening and no-double checks. Every packet's source/key hash, role, trial, language, book and body lengths were checked; 662 DP24 keys match their assigned prototype. Pinned input files and source/dependency closure are in [input pins](../results/ordered_digraph_coverage_screen_20261030/INPUT_PINS.json) and [dependency pins](../results/ordered_digraph_coverage_screen_20261030/DEPENDENCY_PINS.json). Sixteen balanced blocks in each cohort (96 roles) passed an independent interval-sweep passage discovery, separate literal floor/lag reduction, corner membership and third adjacency recount; exact IDs are in [validation](../results/ordered_digraph_coverage_screen_20261030/VALIDATION.json). Eight balanced blocks per cohort regenerated from the historical namespaces into empty owned storage and all 48 complete objects matched; [replay](../results/ordered_digraph_coverage_screen_20261030/REPLAY.json). These checks share the historical factory and independent discovery ancestry; they are reproducibility closure, not an independent new source replication.

All 36 reference tables and all 2,000 resample draws reconstruct from serialized sufficient rows through the separately structured consumer. The [reference seal](../results/ordered_digraph_coverage_screen_20261030/REFERENCE_SEAL.json) preceded an exclusive persisted [EYE_STARTED](../results/ordered_digraph_coverage_screen_20261030/EYE_STARTED.json) marker. One loader read `data/derived/messages.json` once, removed the first marker from each explicitly named c1 body and passed the in-memory bodies to both counters. No raw hash, raw array, second load or fitting occurred. A separate count-table reconstruction matches all target scalars, placements and draws, without raw access; [target rebuild](../results/ordered_digraph_coverage_screen_20261030/TARGET_REBUILD.json) and [decomposition](../results/ordered_digraph_coverage_screen_20261030/DECOMPOSITION_REBUILD.json).

The target's 662 DP24 full-scope D and C mid-quantiles are 0.9854 and 0.0186, respectively (n=1,024); the analogous 644 R_6_3 figures are 0.2178 and 0.6396 (n=4,096). The small DP24_NULL corner has only five groups. A tail position can reflect occupancy and duplicated edges, including shared openings, and does not establish a cipher-family exclusion or source cause.

## Reproduction

All new temporary, synthetic-packet, draw and replay data are ignored under this task's `generated/`; sizes and SHA-256 values are recorded in [bulk manifest](../results/ordered_digraph_coverage_screen_20261030/GENERATED_MANIFEST.json). Set `PYTHONDONTWRITEBYTECODE=1`, all numerical thread limits to 1, and invoke `/Users/vycdev/eyeloop/venv/bin/python`. Run the following from repository root, using fresh owned destinations for exclusive-output stages; the historical physical validators and source/key factories are shared dependencies. Never rerun the target loader after its marker exists.

```text
python results/ordered_digraph_coverage_screen_20261030/inventory714.py
python results/ordered_digraph_coverage_screen_20261030/instrument714.py
python results/ordered_digraph_coverage_screen_20261030/report_controls714.py
python results/ordered_digraph_coverage_screen_20261030/fault_controls714.py
python results/ordered_digraph_coverage_screen_20261030/pilot714.py
python results/ordered_digraph_coverage_screen_20261030/replay714.py
python results/ordered_digraph_coverage_screen_20261030/independent_controls714.py
python results/ordered_digraph_coverage_screen_20261030/pilot_report714.py
python results/ordered_digraph_coverage_screen_20261030/census714.py
python results/ordered_digraph_coverage_screen_20261030/audit_prepare714.py
node --single-threaded --v8-pool-size=1 /Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/discover646.cjs results/ordered_digraph_coverage_screen_20261030/generated/audit_input.json results/ordered_digraph_coverage_screen_20261030/generated/audit_discovery.json
python results/ordered_digraph_coverage_screen_20261030/audit714.py
python results/ordered_digraph_coverage_screen_20261030/dependencies714.py
python results/ordered_digraph_coverage_screen_20261030/reference714.py
python results/ordered_digraph_coverage_screen_20261030/reference_rebuild714.py
python results/ordered_digraph_coverage_screen_20261030/seal714.py
# target714.py was run exactly once after sealing; do not rerun it
python results/ordered_digraph_coverage_screen_20261030/place714.py
python results/ordered_digraph_coverage_screen_20261030/decomposition714.py
python results/ordered_digraph_coverage_screen_20261030/manifest714.py
```

`python` in this command list denotes the absolute interpreter above. The archived corpus and prototype pins were verified; their inventory was finalized after the first pilot rather than before every dependency read, a sequencing deviation from the requested pre-inventory. No Eye or private fixture was opened during that work. No unrelated process, game, save, login, external contact, system setting or power setting was touched.
'''
(ROOT/'notes/ORDERED_DIGRAPH_COVERAGE_SCREEN_20261030.md').write_text(text)
(ROOT/'notes/pending/step714_IDEAS_ROWS.md').write_text('''# Step 714 pending IDEAS rows\n\n| Tier | Topic | Result | Evidence |\n|---|---|---|---|\n| 1 | Ordered directed adjacent-pair coverage | Complete descriptive screen; Eye D=843, C=301, within=9, cross=292; 15,360 reference roles, no family exclusion or recovery credit. | notes/ORDERED_DIGRAPH_COVERAGE_SCREEN_20261030.md |\n\nThe nine messages use 843 distinct directed neighboring pairs, with most repeated-pair collisions occurring across bodies rather than within one body. The measurements sit near opposite ends of the selected DP24 reference distributions, but the references and metrics are correlated and do not identify the cipher or recover text.\n''')
