import csv,json,hashlib,time
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated';ROOT=P.parents[1]
z=json.loads((P/'SUMMARY.json').read_text()); scores=[json.loads(x) for x in (G/'main_scores.jsonl').open()]
keys=['trial','language','id','S2','E8','early','late','slope','ratio','source_hash','base_key_hash']
with (P/'CASES.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader();w.writerows(scores)
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1048576),b''):h.update(b)
  files.append({'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(x['bytes'] for x in files),'source':'task-owned ignored generated/','note':'Replay and corruption fixtures retained; outputs are synthetic.'},indent=2)+'\n')
def f(x):
 if x is None:return 'missing'
 if isinstance(x,str):return x
 return f'{x:.6g}'
def dist(d):
 if not d['n']:return 'missing'
 s=f(d['median'])+' ['+', '.join(map(f,d['central95']))+']'
 if d['missing'] or d.get('infinite'):s+=f" (missing {d['missing']}, +∞ {d.get('infinite',0)})"
 return s
lines=[]
def put(x=''):lines.append(x)
put('# Fixed-arm late-return shape replication — October 29, 2026')
put('')
put('**Completed: 128 fresh matched groups, 384 packets. No readable Eye text appeared or was sought.** Both FA16 and RA12 have lower paired E8 than TB3 in the frozen directional test. These are synthetic fixed-arm shape results, not a recovered message, structure repair, family verdict or Eye likelihood.')
put('')
put('Started 20:04:21 UTC; elapsed UTC charged as awake under the never-sleep environment; cap 10,800 seconds. One active worker, numerical pools set to one. The early preflight-only commit was resumed at the owner’s direction; no fresh group was drawn during that incomplete segment. Stage checkpoints and the first failed audit-receipt attempt are retained in [CLOCK.jsonl](../results/fixed_arm_late_shape_replication_20261029/CLOCK.jsonl).')
put('')
put('## Freeze and exact inputs')
put('')
put('The authoritative 271 MECHANISMS, STUDY_SEAL, ACCESS, GENERATED_MANIFEST and INPUTS SHA-256 pins are respectively `bca13d649351e8475e1dd9250c146b10ea30444a03a55a232b3a741e78c89fa7`, `87003682e89305c74c3fc64b0ad4be1ddd4c1bc8b95786eea945373da54f598d`, `7a5359aa2b51ab1c06475f3a8c82f7cb214731d382d8b0c44742b47dfcf3315c`, `d5efb8b76ae8665417779c23e7a9fd603dbd0a73d80f04472e7178bab402a190`, and `87f4a5327fd6469e0cf31d35670c4efb12e78746bf3ce112948420fd5d6ab3ed`. All 55 listed study dependencies match their length and hash; the exact lane8 step234 completedV2 stream is 19,134,241 bytes, SHA-256 `2c1d154f1c4a9c69b5547f16e62ce9b3b977cffc3aeb6ac55b3d8a11b1a2a370`, and its producer seal also matches. See [preflight](../results/fixed_arm_late_shape_replication_20261029/PREFLIGHT.json) and 271’s pinned files in `/Users/vycdev/code/NoitaEyePuzzle/results/marathon18_late_resync_20261029/`.')
put('')
put('The complete source/key/encoder laws are the 271 pinned pure closure, accessed via the owned adapter rather than its driver. RA12 retains the persistent TC8 semantic actions, temporary independent within-reservoir charts and sentinel FIFO; FA16 retains its initially empty FIFO and oldest-first affine product over F83; both retain the 271 chart/key salt and ephemeral previous-output exclusion. TB3 uses the inherited full action bank. Every triplet shares the same realized arm-A+BE3 source and inherited base key, including rejection and last-write-wins edit behavior. BE3 uses `EDIT_NAMESPACE=287000000`; fixed internal encoder salt stays 271000000. [Identity/law seal](../results/fixed_arm_late_shape_replication_20261029/IDENTITIES_LAW_SEAL.json) records all trial IDs, selector, eight replay IDs and copied-law hashes. The selector takes 64 EN and 64 FI from 287100000 onward, and 8 each in the disjoint pilot from 287010000 onward, using trial % 9 < 3 for EN and excluding excess strata before any draw. No outcome replacement was allowed. Final [study seal](../results/fixed_arm_late_shape_replication_20261029/STUDY_SEAL.json) pins code and tolerances after the gates passed.')
put('')
put('## Capability, pipeline and pilot')
put('')
put('Two lag counters agree on 16,129 short binary word pairs and all 256 authenticated saved TB3 packets; 6,480 nonzero four-bin count/opportunity fixtures check finite rational ratios and independent weighted-slope formulas. In 512 independent balanced n=128 strong count-shift controls, 512 detected at the conservative two-arm Holm factor; one-sided exact 95% lower bound 0.994166. Achieved mean E8 shift 0.099454, range 0.029412–0.153846; 668/65,536 individual shifts clipped. All 512 replicates had 128 nonzero signs, floor 2⁻¹²⁷ ≈ 5.87747e−39; the unchanged all-tie control has 128 ties and floor 1. These fixtures certify response to this strong count-level plant, not power for a noisy physical effect.')
put('')
put('The actual 384-row exporter, physical/count validator, aggregator and finalizer were exercised on 128 authenticated saved-source fixtures: 384 independent decode/re-encodes and 394,368 characters. Rehashed missing, duplicate, truncated, switched-pair, changed-ciphertext and changed-score fixtures were detected; altered verdict, infinity and quantile claims failed the finalizer. [Rehearsal](../results/fixed_arm_late_shape_replication_20261029/REHEARSAL.json) records these controls. The 16 disjoint physical pilot groups yield 48/48 independent roundtrips and 49,296 characters, equal counters and paired sources/keys. Each arm had one tie and 15 nonzero signs, attainable Holm floor 0.0000610352 < 0.01; the gate applied no effect threshold. Twice the measured pilot generation and validation cost scaled to 128, plus the 1,500-second reserve, forecast 1,724.72 seconds against 10,250.55 remaining. [Pilot](../results/fixed_arm_late_shape_replication_20261029/PILOT.json).')
put('')
put('## Main distributions')
put('')
put('Values are per-group medians with empirical central 95% ranges in brackets, not confidence intervals. Ranges use sorted ranks ceil(.025n) and ceil(.975n), with missing values removed; +∞ is retained. S2 is the number of returns in lags 1–32; E8 is the exact count fraction through lag 8. The four step155 Eye scalar references are early 0.0606061, late 0.515152, weighted log-rate slope 0.0104731 and early/flat 0.495889. They were selected with Eye-profile knowledge; no closeness score or winning arm was chosen.')
put('')
put('| Arm / language | S2 | E8 | Early fraction | Late fraction | Log-rate slope | Early/flat |')
put('| --- | --- | --- | --- | --- | --- | --- |')
for a in ['TB3','FA16','RA12']:
 for l in ['all','en','fi']:
  c=z['cells'][a][l];put('| '+a+' / '+l.upper()+' | '+' | '.join(dist(c[k]) for k in ['S2','E8','early','late','slope','ratio'])+' |')
put('')
put('Five pooled opportunity-normalised occupancy rates (lags 1–4 / 5–8 / 9–16 / 17–32 / 33–64), with denominators and all 64 lag counts in [SUMMARY.json](../results/fixed_arm_late_shape_replication_20261029/SUMMARY.json):')
put('')
for a in ['TB3','FA16','RA12']:put('- '+a+': '+' / '.join(f(x) for x in z['cells'][a]['all']['pooled_rates']))
put('')
put('These are pooled occupancies, not distributions of packet ratios or first-return hazards. The [384-row case table](../results/fixed_arm_late_shape_replication_20261029/CASES.csv) contains each group’s six endpoints, identities and pairing hashes; ignored score exports retain all 64 per-packet lags and opportunities.')
put('')
put('## Paired differences and tests')
put('')
put('Differences are TB3 minus arm, taken within the same group. The bootstrap samples whole triplets within language, 4,096 replicates from namespace 287900000; intervals below are conditional resampling intervals for the median paired difference, not general-source confidence guarantees. The full total and EN/FI distributions are in SUMMARY.json. Missing ratios and infinity are retained in the packet summaries and omitted from a paired difference only when subtraction is undefined.')
put('')
put('| Arm | Endpoint | Median difference | Stratified bootstrap central 95% |')
put('| --- | --- | --- | --- |')
for a in ['FA16','RA12']:
 for k in ['S2','E8','early','late','slope','ratio']:
  d=z['paired_TB3_minus_arm'][a];put(f"| {a} | {k} | {f(d['all'][k]['median'])} | ["+', '.join(f(x) for x in d['bootstrap'][k]['central95'])+'] |')
put('')
for a in ['FA16','RA12']:
 t=z['directional'][a];put(f"- {a}: {t['positive']} positive, {t['negative']} negative, {t['ties']} ties; actual Holm floor {f(t['holm_floor'])}; exact one-sided raw p {f(t['p'])}, Holm p {f(t['holm_p'])}, {t['outcome']} at strict 0.01.")
put('')
put('The sign test assumes exchangeable independent group direction signs under its null; matching by itself does not establish that assumption. Holm corrects exactly these two arms. The descriptive 271 medians, FA16 .204, RA12 .216 and TB3 .431, came from a previously exposed 16-group study and are not pooled here. Its failed structure and S2 containment remain failed historical observations. Neither marginal containment nor lower E8 repairs those failures.')
put('')
put('## Physical validation and regeneration')
put('')
put('The full main stream was independently scatter-decoded and re-encrypted: 384/384 packets, 394,368 characters, no doubles, two lag implementations equal, and group source/key identities agree. The packet and measurement streams were closed and hashed before inference in [CLOSED_STREAM_SEAL.json](../results/fixed_arm_late_shape_replication_20261029/CLOSED_STREAM_SEAL.json). A clean owned destination regenerated all scores and every aggregate; the eight preselected triplets regenerated exactly. Independent rational signs, binomial tails, Holm, pooled denominators, quantile ranks, all four 155 marginals and 54 independent median/endpoint cells passed at absolute 1e−9 plus relative 1e−10, with zero mismatches. See [audit](../results/fixed_arm_late_shape_replication_20261029/AUDIT.json) and [quantile audit](../results/fixed_arm_late_shape_replication_20261029/QUANTILE_AUDIT.json).')
put('')
put('The first post-seal audit reached all assertions but failed to serialize its final receipt after a local variable was reused for a Fraction. The frozen scientific code and closed stream were unchanged; `audit_v2.py` corrects only that receipt variable and uses a new clean destination, then repeats the full audit successfully. This operational correction is not a regrading or rerun of the main sample.')
put('')
put('All synthetic bulk is ignored under generated/ and listed with byte counts and SHA-256 in [GENERATED_MANIFEST.json](../results/fixed_arm_late_shape_replication_20261029/GENERATED_MANIFEST.json). Commands, environment and replay details are in [REPRODUCE.md](../results/fixed_arm_late_shape_replication_20261029/REPRODUCE.md). No Eye arrays, actual key fitting, recovery gate or prohibited live outputs were accessed. The source law and finite nine-book conditioning limit generalisation; the shared triplet design makes arm results dependent.')
put('')
put('NEXT: Independently test whether the fixed-arm late-return shape differences persist under a newly frozen public-book source cohort, without Eye fitting or changes to the encoder laws.')
(ROOT/'notes/FIXED_ARM_LATE_SHAPE_REPLICATION_20261029.md').write_text('\n'.join(lines)+'\n')
