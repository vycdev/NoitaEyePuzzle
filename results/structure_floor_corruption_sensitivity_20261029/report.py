import json,hashlib,datetime,collections
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';tables=json.loads((G/'main_tables.json').read_text());obs=[json.loads(x) for x in (G/'main_observations.jsonl').open()];(O/'TABLES.json').write_text(json.dumps(tables,indent=2,sort_keys=True)+'\n')
# Derived overlap log preserves event order and exact coordinates without altering sealed rows.
with (G/'overlaps.jsonl').open('w') as f:
 for v in obs:
  seen={};over=[]
  for e in v['log']:
   for body,t,old,new in e['edits']:
    key=(body,t)
    if key in seen:over.append({'body':body,'offset':t,'previous_passage_id':seen[key],'passage_id':e['id']})
    seen[key]=e['id']
  f.write(json.dumps({'trial':v['trial'],'quota':v['quota'],'overlap_edits':over,'protected_conflicts':v['counts'].get('protected_conflicts',0),'broken_original':v['broken_original']},separators=(',',':'))+'\n')
qnames=['0/1','1/10','1/4','1/2','3/4'];names=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','joint']
lines=[]
for lang in ['pooled','en','fi']:
 lines+=['',f'### {lang.upper()}','', '| Quota | Passage | Extras | Offsets | Closures | Noncommuting | Triangle | All six | Median original broken | Median edits |','|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for q in qnames:
  v=tables[lang][q];h=[str(v['items'][k]['hit']) for k in names];lines.append('| '+ ' | '.join([q]+h+[f"{100*v['original_fraction_broken']['median']:.1f}%",str(v['edits']['median'])])+' |')
lines += ['', 'Every cell has 64 valid packet indicators in pooled tables and 32 per language; no UNKNOWN cells. Item counts and all-six count are packet indicators. Exact conditional iid 95% binomial intervals and paired baseline gains/losses are in [TABLES.json](../results/structure_floor_corruption_sensitivity_20261029/TABLES.json). Shared books, source dependence and reuse across quotas prevent treating these as guaranteed population bounds.']
text='''# Structure-floor corruption sensitivity — step 282

No readable text appeared or was sought. All 320 planned synthetic observations completed; the pooled all-six count changes from 43/64 at quota 0 to 35, 21, 18 and 13/64 at quotas .10, .25, .50 and .75. The measurement is qualified by preparation-order omissions described below. It measures damage to saved observations, not a physical encoder or a cipher-family comparison.

## Selection and protocol

At 2026-10-29T19:54:44Z the three-hour awake window began; this Mac is owner-described as non-sleeping. The first 32 English and first 32 Finnish completed V2 TB3 originals by trial were pinned in [SELECTOR](../results/structure_floor_corruption_sensitivity_20261029/SELECTOR.json), excluding T0, pilots and interrupted output. All 84 closure and seal entries matched size and SHA-256; independent physical decode and separately coded forward re-encryption passed for 64 packets / 65,728 characters. No Eye data or fresh sources or keys were used.

[PROTOCOL](../results/structure_floor_corruption_sensitivity_20261029/PROTOCOL.json) and [FREEZE](../results/structure_floor_corruption_sensitivity_20261029/FREEZE.json) define the detector, graph rules, original catalogue identities, random order, quotas, edit selection and node cap. Each quota starts from the original. Shared-opening protection covers the maximum original common prefix of each body with any other; edits prefer no new adjacent doubles. A selected witness is checked by a separate exhaustive equality-kernel test; lexicographic single-site candidates precede exhaustive two-site candidates. Already-broken witnesses get no gratuitous edit. Subsequent overlaps can restore a witness, so action status and final status are both recorded. No scores choose edits. Whole-passage relabelling is a negative control.

## Results
'''+'\n'.join(lines)+'''

At quotas 0, .10, .25, .50, .75, pooled median final fraction of *original* witnesses broken is 0%, 42.0%, 68.5%, 87.0%, 96.6%; these are distinct from the fractions selected. Selected-witness final broken fraction has median 100% at each nonzero quota, but minima are 100%, 75%, 88.9%, 88.9% respectively, because later edits can restore witnesses. Selected fractions are undefined when zero are selected. At the nonzero quotas, 0/207, 3/561, 8/1,157 and 22/1,738 selected witnesses previously broken were restored by later edits; no unbreakable target was recorded. There were no adjacent doubles in any observation. Original witness tracking and complete redetection are separate: new redetected passage counts total 831, 1,321, 1,540 and 1,581 respectively, with medians 12.5, 20, 24 and 24. Thus no monotonicity is assumed.

Closure enumeration at the five quotas returned EXACT/AT_LEAST/UNKNOWN counts 5/59/0, 7/57/0, 8/56/0, 11/53/0 and 15/49/0. UNKNOWN is never treated as zero or as a hit. The fixed thresholds are 18/13/4/69/119/25; the triangle hit additionally requires zero triangle conflicts. Independent exact 95% intervals, realized-damage and edit ranges, and paired gains/losses are retained for each group and quota.

## Checks and qualification

Tiny repeated, distinct, one-class, protected, overlapping, empty and impossible cases checked the equality kernel and negative relabelling; an abundant synthetic packet showed 45 to 20 detected passages at half-selection, while a common global label permutation preserved all six graph outputs. The actual packet/export/finalizer rejected missing, duplicate, truncated, semantic and selected graph-value corruptions. The eight balanced saved-packet pilot yielded 40 observations and passed independent detector/graph audits and certificate generation. Conservative forecast 1,440 seconds plus 1,200 closeout seconds fit the 10,800-second cap.

All 320 rows were rebuilt from logged edits, original witnesses and detected witnesses checked, and graph scores recomputed. An independent exhaustive-start detector plus separately written graph implementation checked every quota on the eight pilot and eight further balanced packets (80 comparisons); the separate graph closure checker had its own 10-second cap. Closure path, noncommuting and triangle certificates were generated for all 320 observations; a subsequent independent certificate audit checked the exported witnesses. A clean owned-directory regeneration exactly matched all observations and tables. The [output seal](../results/structure_floor_corruption_sensitivity_20261029/OUTPUT_SEAL.json) preceded comparison with 234's saved packet scores: 64 p0 packets, all raw structure values, statuses and hits, zero differences. p0 was ciphertext-identical and had zero edits.

**Preparation-order limitation:** the pre-main rehearsal did not separately exercise clipping, a deliberately wrong graph certificate, or the actual report writer. Certificate verification was added and passed after the main run; this does not retroactively satisfy the requested pre-main control order. The semantic mutation rehearsal exercised the validator after mutation rather than a separate recomputed-hash envelope. The result is a completed descriptive measurement with an incomplete pre-main control protocol, not a fully qualified controlling replication.

Inputs and outputs are synthetic and book-dependent. Damaged ciphertext need not be legal under the original plaintext/key, and no damaged re-encryption is claimed. There is no Eye fit, readable Eye text, causal cipher robustness claim, family exclusion, source rescue, actual-bit estimate, weight or recovery-gate credit. No other clone was written. The owner recovery gate is unchanged.

[Compact tables](../results/structure_floor_corruption_sensitivity_20261029/TABLES.json), [controls](../results/structure_floor_corruption_sensitivity_20261029/CONTROLS.json), [pilot](../results/structure_floor_corruption_sensitivity_20261029/PILOT.json), [p0 comparison](../results/structure_floor_corruption_sensitivity_20261029/P0_COMPARISON.json), [certificate audit](../results/structure_floor_corruption_sensitivity_20261029/CERTIFICATE_AUDIT.json), [regeneration](../results/structure_floor_corruption_sensitivity_20261029/REGENERATION.json), and [bulk manifest](../results/structure_floor_corruption_sensitivity_20261029/GENERATED_MANIFEST.json) preserve receipts. Exact commands are in [REPRODUCE](../results/structure_floor_corruption_sensitivity_20261029/REPRODUCE.md).

NEXT: Repeat the same saved-packet corruption measurement only after freezing and passing explicit clipping, report-export and deliberately corrupted graph-certificate controls.
'''
Path('notes/STRUCTURE_FLOOR_CORRUPTION_SENSITIVITY_20261029.md').write_text(text)
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():manifest.append({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(O/'GENERATED_MANIFEST.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':manifest},indent=2)+'\n')
print('report',len(obs),'bulk files',len(manifest))
