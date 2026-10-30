#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,json,math,hashlib,datetime
from fractions import Fraction
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
s=json.load(open(D/'SUMMARY.json')); p=json.load(open(D/'PILOT.json')); m=json.load(open(D/'MAIN_CHECKPOINT.json'));h=json.load(open(D/'PRE_RERUN_HASHES.json'));assert all(hashlib.sha256(pathlib.Path(k).read_bytes()).hexdigest()==v for k,v in h.items())
setup=json.load(open(D/'SETUP_TIMING.json'));x=json.load(open(D/'INPUTS.json'));x['other_dependencies']='DEPENDENCIES.json: 239 checked against committed 661/644 authentication receipts';x['historical_commit_anchors']={'661':'99caea60','644':'5e91fa8c'};(D/'INPUTS.json').write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
start_stats=json.load(open(D/'ENDPOINT_CONTROLS.json'))['target'];target=[Fraction(*z) for z in start_stats]
def fmt(x):return f'{x:.4f}'
def band(z,sd=False):
 if z is None:return 'undefined'
 a=[float(Fraction(v)) for v in z]
 if sd:a=[math.sqrt(v) for v in a]
 return '['+', '.join(fmt(v) for v in a)+']'
def row(lang,arm):
 g=s['groups'][f'{lang}/{arm}/corner'];a,b,c,d=g['statistics'];
 def rank(z):return f"({z['strict_below']} + {z['equal']}/2) / {z['n']} = {fmt(z['midrank'])}" if z['n'] else 'undefined'
 return '| '+' | '.join((lang,arm,str(g['rows']),rank(a),band(a['band']),rank(b),band(b['band'],sd=True),fmt(c['midrank']) if c['midrank'] is not None else 'undefined',fmt(d['midrank']) if d['midrank'] is not None else 'undefined'))+' |'
table=['| Scope | Arm | Corners | Mean mid-rank (below + tied/2 / n) | Mean 95% band | Spread mid-rank | SD 95% band | Relative mean rank | Relative spread rank |','|---|---|---:|---|---|---|---|---:|---:|']
for lang in ('all','en','fi'):
 for arm in ('K0','R_6_3','R_8_0','R_6_2','R_4_3'):table.append(row(lang,arm))
overall=['| Scope | Arm | Overall rows | Defined | P=0 |','|---|---|---:|---:|---:|']
for lang in ('all','en','fi'):
 for arm in ('K0','R_6_3','R_8_0','R_6_2','R_4_3'):
  g=s['groups'][f'{lang}/{arm}/overall'];z=g['statistics'][0];overall.append(f"| {lang} | {arm} | {g['rows']} | {z['n']} | {z['missing']} |")
text=f'''# Published passage starts within synthetic corners — step 692

The published 18-window geometry has mean c1 start **{float(target[0]):.6f}** and population standard deviation **{math.sqrt(float(target[1])):.6f}** over 36 endpoint starts. In the pooled own-corner references its mean mid-rank ranges from **0.9349 to 0.9786**, and its spread mid-rank from **0.0587 to 0.1188**. No readable text appeared or was sought; this is descriptive placement, not a population goodness-of-fit test, cipher-family exclusion, or recovery-gate credit.

Start 2026-10-30T11:51:29Z; conservative UTC elapsed is charged as awake time on the owner-described never-sleeping Mac. One numerical worker/thread. The final 16-block exposed pilot passed: projected remaining {p['projected_remaining_seconds']:.3f}s, doubled plus 1,200s reserve {p['twice_plus_delivery_reserve']:.3f}s, below 5,400s and {p['limits']['hard_remaining']:.3f}s hard-cap time remaining. Authentication of the main stream took {json.load(open(D/'AUTHENTICATION.json'))['seconds']:.3f}s including alignment. The initial setup copy was not separately timed; a later repeat into empty owned storage took {setup['seconds']:.3f}s ([timing receipt](../results/repeat_passage_start_placement_20261030/SETUP_TIMING.json)). This timing omission is disclosed; setup had already completed before the pilot's forecast of remaining work.

## Inputs and endpoint definition

The [input inventory](../results/repeat_passage_start_placement_20261030/INPUTS.json) and [dependency receipt](../results/repeat_passage_start_placement_20261030/DEPENDENCIES.json) authenticate the named 661 main jobs, packets and rows and 239 named 661/644/632 dependencies. Committed anchor paths match 99caea60 and 5e91fa8c. All 45,056 unique arm/trial roles align with their jobs and rows; K0 and R_6_3 each have 16,384 carriers and the three smaller arms each have 4,096, all on common five-arm trial support. There are 16,384 source trials. Actual plaintext hashes match the saved source hashes and agree within blocks; language and book metadata align across each block. Book provenance is further checked on the seed-regenerated sample, not independently regenerated across the whole cohort.

Two independent transcriptions of the published A–E and thirteen additional table windows agree with each other, the 661 36-pair recount and the specified length histogram ([projection](../results/repeat_passage_start_placement_20261030/TARGET_PROJECTION.json), [transcription audit](../results/repeat_passage_start_placement_20261030/TARGET_AUDIT.json)). Starts and exclusive ends are converted from zero-based c0 by subtracting one. Both endpoint starts enter once per canonical window, including overlaps. Exact target mean and variance are **557/9** and **35125/162**; relative mean and variance are **{target[2]}** and **{target[3]}**, with relative SD {math.sqrt(float(target[3])):.6f}. P=0 is undefined. The endpoints and overlapping passages are not independent samples.

## Placements in each arm's own corners

Ranks are (strictly below + half tied) / defined n; all displayed target ties are zero. Bands are nearest-rank central 95% with equality included. SD bands are square roots of the exact variance bands. One full-rank increment is 1/n; a half-tie contributes 1/(2n). The reference is different for every arm and language. The target mean is above the central band for pooled R_8_0, English R_8_0, and Finnish K0; the other displayed primary bands include it. These are exposed, pointwise descriptions.

{chr(10).join(table)}

The [complete JSON summaries](../results/repeat_passage_start_placement_20261030/SUMMARY.json) contain pooled/EN/FI **overall and within-corner** exact-rational quantiles, strict/tied counts, all four metrics and 2,000 fixed-seed resamples. [All numerical tables](../results/repeat_passage_start_placement_20261030/TABLES.md) retain variance values; take square roots for SD. Resampling whole source trials within language/book strata preserves each trial's available arms and recomputes corner denominators, bands and ranks. These are pointwise finite-book uncertainties, not independent-window tests or a calibrated population p-value. No resample had an undefined denominator or a denominator at most ten in any reported cell. No paired arm contrast is asserted.

{chr(10).join(overall)}

All corner rows have at least one passage, so their endpoint statistics are defined. Relative positions use s/(body length − 1), eliminating orientation dependence, not dependence among endpoints.

## Controls, timing, and independent checks

[Endpoint controls](../results/repeat_passage_start_placement_20261030/ENDPOINT_CONTROLS.json), [serialized faults](../results/repeat_passage_start_placement_20261030/SERIALIZED_FAULTS.json), [faults](../results/repeat_passage_start_placement_20261030/FAULT_CONTROLS.json), [branch checks](../results/repeat_passage_start_placement_20261030/BRANCH_CONTROLS.json), [full-allocation fixtures](../results/repeat_passage_start_placement_20261030/FULL_FIXTURE_CONTROLS.json) and [independent consumer checks](../results/repeat_passage_start_placement_20261030/CONSUMER_CONTROLS.json) cover P=0, endpoints at boundaries, unequal lengths, overlaps, orientation reversal, ties, zero variance, malformed/duplicate rows, nonempty zero-corner strata, real serialized coordinate faults and reducer/corner/allocation mutations. The 45,056-role coherent fixture shifts mean 10 to 11, while an equal-mean fixture changes variance 0 to 4. These certify measurement sensitivity, not natural-family power.

The first copied-closure import lacked its protocol file and failed before pilot data access; it was copied and rerun. A storage-order dependence in the bootstrap, an omitted quantile/denominator report, and a missing pre-pilot serialized coordinate-fault path were each repaired and rerun; the final pilot and census follow all these controls. Earlier exposed pilots are preserved as [first](../results/repeat_passage_start_placement_20261030/PILOT_FIRST.json) and [second](../results/repeat_passage_start_placement_20261030/PILOT_SECOND.json) receipts. Final compact rows, summary and Markdown match the prior full run byte-for-byte. A report draft printed variance in the SD column; the formatter was corrected and an [independent presentation check](../results/repeat_passage_start_placement_20261030/PRESENTATION_CHECK.json) verified all 15 rows.

Both independent endpoint routes agree on every carrier and the target. The five-floor corner predicate reconstructed from stored raw floor/lag fields matches all saved flags; this is **not** a whole-cohort independent ciphertext reconstruction of floors. In the final 16 distinct complete blocks (eight EN, eight FI, nine books), an independent physical codec re-encrypts and decodes all **80 packets / 82,160 characters**; a slow detector/floor/lag recount matches every packet and corner. In empty owned storage, eight distinct balanced complete blocks regenerate **40 full packet objects**, including sources, keys, ciphertext and canonical windows, with own-row agreement. Trial IDs and timing are in the [pilot](../results/repeat_passage_start_placement_20261030/PILOT.json). Separately expressed consumers rebuild every point statistic, rank, bootstrap output and Markdown from serialized rows ([main checkpoint](../results/repeat_passage_start_placement_20261030/MAIN_CHECKPOINT.json)).

The detector and source/key factories remain shared; the target geometry was already exposed, the nine books are fixed, openings are manufactured, and many windows overlap. No causal source explanation or plaintext inference follows. No raw Eye input or hash, unknown-key fit, new source/arm/null, game/save/login, download, external post, or recovery work was used. Bulk artifacts and copied closure are repository-local and ignored; [manifest](../results/repeat_passage_start_placement_20261030/GENERATED_MANIFEST.json) and [reproduction](../results/repeat_passage_start_placement_20261030/REPRODUCE.md) document them.
'''
(ROOT/'notes/REPEAT_PASSAGE_START_PLACEMENT_20261030.md').write_text(text)
pending='''The published passage starts tend to be late in these synthetic corner references, while their spread tends to be near the lower end of those references. These are exposed, finite-book descriptive placements and do not identify a cipher or plaintext.

| Date / Tier / ID | Hypothesis, expected observation, and test | Result and limits |
|---|---|---|
| 2026-10-30 / Tier1 / 692-start-placement | Place both starts of each published window in each arm's own synthetic corners, using exact endpoint statistics and whole-source-block resampling. | 45,056 carriers; pooled corner n K0/R_6_3/R_8_0/R_6_2/R_4_3 = 477/3041/234/1027/671; mean ranks .975/.935/.979/.958/.957 and spread ranks .059/.117/.073/.119/.100. 80 independent physical/slow audits and 40 seed-regenerated packets agree. Exposed geometry and fixed books prevent a fresh population test; no recovery credit. [Report](../REPEAT_PASSAGE_START_PLACEMENT_20261030.md). |
'''
(ROOT/'notes/pending/step692_IDEAS_ROWS.md').write_text(pending)
