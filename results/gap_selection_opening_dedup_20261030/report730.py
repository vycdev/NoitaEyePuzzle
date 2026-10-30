import json, pathlib, datetime, hashlib
p=pathlib.Path(__file__).resolve().parent;root=p.parent.parent
t=json.loads((p/'TABLES.json').read_text()); keys=['644/R_6_3/all','644/R_6_3_NULL/all','644/K0/all','703/WF11/all','703/WF11_NULL/all','703/K0/all','703/K0_NULL/all']
names=['644 R','644 R null','644 K0','703 WF11','703 WF null','703 K0','703 K0 null'];E=[5,9,26,11,12,12,11,18,11,10,7]
lines=['| Gap | Eye count / opportunities | '+ ' | '.join(names)+' |','|---:|---:|'+ '|'.join(['---:']*7)+'|']
for i,g in enumerate(range(2,13)):
 lines.append('| '+str(g)+' | '+str(E[i])+'/'+str(1027-9*g)+' | '+' | '.join(f'{t[k]["gaps"][str(g)]["upper_rank"]:.4f}' for k in keys)+' |')
lines.append('| max | 26, gap 4 | '+' | '.join(f'{t[k]["max"]["upper_rank"]:.4f}' for k in keys)+' |')
report='''# Gap selection and duplicated openings — step 730

No readable unknown text appeared or was sought. This is a post hoc descriptive comparison of committed Eye summaries against saved synthetic packets, not a fresh Eye prediction or a key fit. The observed maximum across gaps 2–12 is 26 at gap 4; the eleven gaps are dependent.

## Raw full-body comparison

For each gap, count equal labels at positions separated by that gap within each body, sum over all nine bodies, and use `sum(max(0,length-g))` opportunities. The selection statistic is the maximum of the **aggregated** eleven counts, not a sum of per-body maxima. All gaps tied for a maximum are recorded. Each entry is `(1 + number of references at least as large as Eye)/(n+1)`; ties count in the upper tail. These are descriptive placements, not newly calibrated p-values. The same pooled Eye count is placed in each language/book stratum; it is not an Eye language/book split.

'''+ '\n'.join(lines)+'''

The reference sample sizes are 4,096 in each 644 column, 1,024 for 703 originals, and 256 for 703 nulls. Respective minimum ranks are 1/4097, 1/1025 and 1/257. 644 K0 has no allocated own null. The two factories and studies are separate: 644 K0/R are paired by source block, and 703 WF11/K0 form a different paired cohort. There is no cross-study pairing or exchangeable pooling. Every per-gap rate, rank, reference mean, tied-winner count, and language/book split is in [tables](../results/gap_selection_opening_dedup_20261030/TABLES.json). For each role, 2,000 seeded resamples keep each source block intact and preserve language/book strata; percentile intervals describe the reference fraction exceeding the exposed Eye count or maximum, not a calibrated Eye p-value ([resamples](../results/gap_selection_opening_dedup_20261030/BOOTSTRAP.json)).

## Shared opening copies

Two quantities are distinct. (1) Remove all equal pairs whose two endpoints lie on the same duplicated shared opening path; retain all other occurrences. (2) Count each ordered pair of opening-tree nodes once, preserving each private occurrence. The tree for each synthetic packet is reconstructed from its actual ciphertext prefixes; reference counts and opportunities for both rules appear in every table. Synthetic nulls use their own actual trees.

Committed `OPENING_ARITY.json` identifies shared prefix groups and divergence times, while `PASSAGE_POSITIONS.json` and its `MAPS.json` dependency give later passage spans and label mappings without per-position labels. The committed `EYE_GAPS.json` and its two authenticated feature/schema dependencies give pooled counts, not the specific equal-position pairs. None locates the equal pairs needed to adjust the shared openings. The receipt-based gap-4 removal bound is **0–26**, and its distinct-node count bound is **7–26**. For gap 9 they are **0–18** and **6–18**, respectively. Bounds for every gap are in [receipt inventory and bounds](../results/gap_selection_opening_dedup_20261030/EYE_OPENING_BOUNDS.json). They are certified conservative bounds from multiplicity and the raw count, with label-consistency and cross-gap constraints relaxed; no generic expectation is subtracted. Exact adjusted Eye counts and adjusted ranks are **UNAVAILABLE**. A second computation reconstructs the tree from pairwise divergence and enumerates joint subset states ([bound rebuild](../results/gap_selection_opening_dedup_20261030/BOUND_REBUILD.json)).

## Authentication and controls

The two committed generated manifests authenticate exact packet, scientific-row and job files by size and SHA-256 ([authentication](../results/gap_selection_opening_dedup_20261030/AUTHENTICATION.json)); IDs, roles and allocations are checked against every job ([job audit](../results/gap_selection_opening_dedup_20261030/JOB_AUDIT.json)). The 644 12,288 jobs imply 16,384 packets across six originals and 4,096 R nulls. The 703 1,024 jobs imply 2,048 originals and 512 allocated own nulls; all null statuses are OK. For each selected population all full lengths and adjacent inequalities pass. All 4,608 nulls pass parent histograms, full pairwise opening lengths, preserved divergence symbols, protected-passage permutation, proposal and cap receipts; the controls are feasibility-conditioned and are not proven well mixed ([null audit](../results/gap_selection_opening_dedup_20261030/NULL_AUDIT.json)).

Literal within-body pair counting and equality-position distance lists agree on every selected packet. Toy fixtures exercise private branches, shared nodes, repeated openings, unequal lengths, gap endpoints, overlapping equalities, ties, all-distinct sequences, off-by-one, cross-body and pre-aggregation maxima. Full-size nine-body periodic plants give the precomputed maxima 991 at gap 4 and 946 at gap 9, with rank 1/5 against four zero-count references; full reference allocations of 4,096, 1,024 and 256 give ranks 1/4097, 1/1025 and 1/257. Identical references give rank 1 and tied maxima. These exercise the actual ranking/report function and independent rebuild, not natural-source power. A hand-written toy expectation was wrong on the first run; it was corrected and all basic controls rerun ([repair](../results/gap_selection_opening_dedup_20261030/REPAIRS.json), [controls](../results/gap_selection_opening_dedup_20261030/CONTROLS.json), [full instruments](../results/gap_selection_opening_dedup_20261030/PLANTED_INSTRUMENTS.json)). The full-size planted instruments and explicit role/null mutations were run **after** the main census, so they do not establish prospective control ordering. The initial attempt to start the main recount before the explicit pilot was interrupted without output; the pilot then preceded the completed recount.

The 18-block pilot in each cohort spanned all nine books and every available selected role; its twice-total component forecast plus 1,200-second reserve was 2,241 seconds versus 10,713 seconds available ([pilot](../results/gap_selection_opening_dedup_20261030/PILOT.json)). On 16 distinct balanced complete source blocks per cohort, a third literal position-pair implementation checked all present roles, including all six 644 original roles: 112 packets in 644 and 64 in 703. Independent supplied-key physical replay checked 131,456 original characters; eight complete blocks per cohort regenerated in empty owned storage and matched full packet objects canonically ([validation](../results/gap_selection_opening_dedup_20261030/VALIDATION.json)). A separate aggregation and random-draw consumer reconstructed all 84 tables and seven resample summaries exactly ([rebuild](../results/gap_selection_opening_dedup_20261030/REBUILD.json)). Step 703's original control-order qualification remains in force and its historical labels are not repaired. The planted and mutation controls added here have the same timing qualification.

A high single-gap count gives no family odds, key bits, modulo-four mechanism, fixed-clock support, or independent-lag inference. Source priors, copied openings, finite null mixing and post hoc selection constrain interpretation. This uses saved synthetic data and committed Eye receipts only: no raw Eye read or hash, no unknown-key fit or recovery-gate credit, no game or external post. No new cipher SIGNAL.

Start 2026-10-30 13:57:46 UTC; one worker/thread and UTC elapsed charged as awake on the stated never-sleeping Mac. The explicit pilot completed at 13:59, full recount and resampling by 14:08, physical/seed validation by 14:11, independent summary rebuild by 14:16, and null audit by 14:20. All research and delivery remain under the three-hour cap and 20-minute reserve. Scripts, ignored data hashes and reproduction instructions are in the task directory; shared ledger and map are untouched.

NEXT: Design a receipt-only publication of aggregate within-opening equality-pair counts, if a separately authorized existing committed receipt can identify them without raw Eye access; otherwise leave adjusted ranks unavailable.
'''
(root/'notes/GAP_SELECTION_OPENING_DEDUP_20261030.md').write_text(report)
(root/'notes/pending/step730_IDEAS_ROWS.md').write_text('''# Step 730 pending Tier 1 rows

The Eye gap-4 count of 26 is not exceptional in these saved synthetic populations, and the largest count over gaps 2–12 is also common in most populations. The committed opening receipts do not locate the equal pairs needed to remove duplicated openings, so adjusted Eye ranks remain unavailable; conservative gap-4 bounds are 0–26 after removal and 7–26 after node-pair deduplication.

| Tier | Item | Outcome | Receipt |
|---|---|---|---|
| 1 | Gap-four excess after selection | Post hoc raw placements: gap 4 upper ranks .0893–.6449; maximum .3634–.9863 across seven separate populations. No new signal or family odds. | [report](../GAP_SELECTION_OPENING_DEDUP_20261030.md) |
| 1 | Shared-opening multiplicity | Synthetic opening reductions counted; Eye adjusted ranks unavailable from committed positional receipts. | [bounds](../../results/gap_selection_opening_dedup_20261030/EYE_OPENING_BOUNDS.json) |
''')
files=['own_rows.jsonl','replay644/jobs.json','replay644/packets.jsonl','replay703/jobs.json','replay703/packets.jsonl']
manifest=[]
for f in files:
 q=p/'generated'/f; manifest.append({'path':'generated/'+f,'bytes':q.stat().st_size,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
(p/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':manifest,'regeneration':'REPRODUCE.md','source_closures':'copied from authenticated predecessor directories into ignored generated; see REPRODUCE.md'},indent=2,sort_keys=True)+'\n')
