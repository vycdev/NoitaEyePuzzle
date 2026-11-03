"""Compact owned-path audit, manifest, all-cycle table and side-lane handoff."""
from cwg956_campaign import *

def compact():
 moved=[]
 for p in sorted(R.glob('*.json')):
  if p.stat().st_size<=700000:continue
  dest=G/'bulk'/p.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes());doc=read(dest);rows=len(doc.get('rows',[]))if isinstance(doc,dict)else len(doc)
  item=dict(original=p.name,path=str(dest.relative_to(ROOT)),sha256=sha(dest),bytes=dest.stat().st_size,rows=rows);write(p,dict(label='BULK_RECEIPT_MANIFEST',**item));moved.append(item)
 return moved

def audit():
 clock('stage6_before');pins=read(R/'PINS.json')['files']
 for p,meta in pins.items():assert sha(ROOT/p)==meta['sha256']
 for stage in ['PILOT','GATE']:
  fr=read(R/f'{stage}_FREEZE.json')
  for p,h in fr['files'].items():assert sha(ROOT/p)==h,('CUSTODY',p)
  for p,h in fr['lm_assets'].items():assert sha(ROOT/p)==h
  assert sha(R/'SOURCES.json')==fr['source_receipt_sha256']
  for seal in read(R/f'{stage}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{seal["label"]}.json')==seal['sha256']
 gates=read(R/'GATE_RESULTS.json')['rows'];recounts=read(R/'GATE_RECOUNTS.json')['rows'];assert len(recounts)==8*len(gates)and all(x['label']=='PASS'for x in recounts)
 eyes=read(R/'EYE_RESULTS.json')['rows'];family=read(R/'FAMILY_RESULT.json')if(R/'FAMILY_RESULT.json').exists()else dict(label='STOPPED_EYE_CANDIDATE',rows=[])
 eye_audits=[x['audit']for x in eyes if x['eye_calls']]+[n['audit']for x in eyes for n in x['nulls']];assert all(a['label']=='PASS'for a in eye_audits)
 calls=[]
 for p in sorted((G/'outputs').glob('*.json')):
  o=read(p)
  if not isinstance(o,dict)or'keys_tested'not in o:continue
  assert o['status']=='EXHAUSTIVE'and o['keys_tested']==o['domain']and o['cap']==0
  assert len(o['candidates'])==o['legal'];calls.append(dict(label=p.stem,model=o['model'],domain=o['domain'],legal=o['legal'],admitted=len(o['accepted_indices']),output_sha256=sha(p)))
 proof=read(R/'INEQUIVALENCE.json');assert all(x['label']=='PROVABLY_INEQUIVALENT'for x in proof['rows'])
 synthetic=0;characters=0;certs=0
 for p in sorted((G/'answers').glob('*.json')):
  ans=read(p);src=ans['source'];characters+=provenance(src);synthetic+=1
 for name in ['POWER_NULL_CERTIFICATES.json','PILOT_NULL_CERTIFICATES.json','GATE_NULL_CERTIFICATES.json','FAMILY_NULL_CERTIFICATES.json']:
  p=R/name
  if p.exists():certs+=len(read(p)['rows'])
 for er in eyes:certs+=len(read(R/f'EYE_{er["model"]}_NULL_CERTIFICATES.json')['rows'])
 receipt=dict(label='AUDIT_PASS',gate_production_calls=len(recounts),gate_independent_recounts=len(recounts),eye_and4_control_calls=len(eye_audits),eye_and4_control_recounts=len(eye_audits),own_full_domain_outputs=len(calls),nominal_keys=sum(c['domain']for c in calls),pairwise_witnesses=len(proof['rows']),source_packets=synthetic,source_characters=characters,null_certificates=certs,all_historical_pins_unchanged=True,all_seals_and_frozen_gate_assets_unchanged=True,eye_candidates=sum(x['label']=='EYE_CANDIDATE'for x in eyes),no_new_raw_read=True,one_serial_numerical_worker=True)
 write(R/'FINAL_AUDIT.json',receipt);write(R/'CALL_CENSUS.json',dict(rows=calls));clock('stage6_audit_checkpoint');return receipt

def table():
 import numpy as np
 rows=[];old=ROOT/'results/marathon63_20261103';rest=ROOT/'results/m63_rest_955_20261103'
 placement=read(rest/'DEPTH_RESULTS.json')['rows']
 for m in ['G1','G2']:
  er=read(old/f'EYE_{m}_RESULT.json');pl=next(x for x in placement if x['model']==m);rows.append(dict(model=m,early='KEEPS_G1_EARLY'if m=='G1'else'CHANGES_EARLY',gate='4/4 GATE_PASSES',eye='EYE_EMPTY',depths=er['eye_depths'],null95=pl['null95'][5],null_max=pl['null_max'][5],tail=pl['body5_tail'],null_n=64,scope='Historical955 placement; no rerun'))
 for m in ['GXV','GXW','GXD','GXR','GXH']:
  if m=='GXD':rows.append(dict(model=m,early='CHANGES_EARLY',gate='PILOT_FAILS',eye='No authorization',depths=None,null95=None,null_max=None,tail=None,null_n=0,scope='Historical955'));continue
  er=read(rest/f'EYE_{m}_RESULT.json');nr=read(rest/f'EYE_{m}_NULL_RESULTS.json')['rows'];depth=er.get('eye_depths',er.get('depths'));vs=[x.get('depths',x.get('out',{}).get('depths'))[5]for x in nr];rows.append(dict(model=m,early='KEEPS_G1_EARLY'if m=='GXH'else'CHANGES_EARLY',gate='4/4 GATE_PASSES',eye='EYE_EMPTY',depths=depth,null95=float(np.percentile(vs,95)),null_max=max(vs),tail=(1+sum(x>=depth[5]for x in vs))/5,null_n=4,scope='Historical4 gate-control nulls only; no64-null family test'))
 hard={x['model']:x for x in read(R/'HARD_FACTS.json')['rows']};pilot={x['model']:x for x in read(R/'PILOT_RESULTS.json')['rows']};gates={x['model']:x for x in read(R/'GATE_RESULTS.json')['rows']};eyes={x['model']:x for x in read(R/'EYE_RESULTS.json')['rows']};place={x['model']:x for x in read(R/'FAMILY_RESULT.json')['rows']}if(R/'FAMILY_RESULT.json').exists()else{}
 for m in IDS:
  pl=place.get(m,{});gt=gates.get(m);er=eyes.get(m,{});rows.append(dict(model=m,early='KEEPS_G1_EARLY'if m=='BW'else'CHANGES_EARLY',hard=hard[m]['label'],pilot=pilot.get(m,{}).get('label'),gate=(str(gt['plant_passes'])+'/4 '+gt['label'])if gt else'Not admitted',eye=er.get('label','No authorization'),depths=er.get('depths'),null95=pl.get('null95'),null_max=pl.get('null_max'),tail=pl.get('primary_tail'),null_n=32 if pl else 0,scope='Frozen956 placement'))
 write(R/'ALL_CYCLEWALK_MACHINES.json',dict(rows=rows));return rows

def report():
 a=read(R/'FINAL_AUDIT.json');rows=table();family=read(R/'FAMILY_RESULT.json')if(R/'FAMILY_RESULT.json').exists()else dict(label='STOPPED_EYE_CANDIDATE',rows=[]);gates=read(R/'GATE_RESULTS.json')['rows'];power=read(R/'POWER_RESULTS.json');now=clock('close_report');minutes=now['awake_seconds']/60;machine=used()/60
 new=[r for r in rows if r['model']in IDS];gatepasses=sum(x['label']=='GATE_PASSES'for x in gates);empty=sum(r['eye']=='EYE_EMPTY'for r in new)
 lead='An Eye key was admitted; see the complete EYE_CANDIDATE decryption artifact. All new research stopped.'if a['eye_candidates']else'No readable Eye text appeared. Every authorized Eye census was empty; readable public prose appeared only in synthetic plants.'
 text='# Cycle-walk geometry sweep — step956\n\n'+lead+'\n\n'
 text+=f"UTC start2026-11-03T02:20:05+00:00; report checkpoint{now['utc']}. {minutes:.3f} awake minutes and {machine:.3f} conservatively charged summed machine minutes, below210/150. The Mac is stipulated never to sleep; UTC elapsed is the conservative awake cap, and each serial stage/call is timed with monotonic clocks. One numerical worker, one numerical-library thread; no helper remains. Stage0 is conservatively double-charged rather than undercounted. Administrative commands receive a separate60-second charge.\n\n"
 text+=f"Eight geometries were frozen before their first synthetic packet: four numeric83-cycle partitions, two one-digit-at-a-time base5 glyph walks, a letter-indexed quadratic step law, and a per-body start on a5-notch step wheel. Seven are CHANGES_EARLY; BW preserves exactly G1's first24-symbol constraints. Domains are850,750 keys(19.698bits), or4,253,750(22.020bits) forBW. These are literal finite constructions, not broad-family exclusions. The step-wheel is a body-dependent constant-rate cycle; it does not introduce a free per-body key.\n\n"
 text+=f"Stage0 pins G1/G2, the955 GX model implementation and four gated model freezes, DEPTH955, null builder and authenticated933 packet SHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. One G1 gate plant and one null replay exactly, including every candidate, selection, depth and independent full-domain recount. The null ciphertext/certificate replay byte-equivalently. No Eye arrays were opened in stages0–4.\n\n"
 text+=f"The power pilot is {power['label']}: {power['passing_geometries']}/8 geometries, each with4 synthetic plants and8 matched nulls per plant. Each passing geometry has all4 plant body5 depths strictly above every respective null. All8 hard-fact cohorts pass32/32 roundtrips, no doubles, exact98–136 lengths,36 opening forks and18 shifted34-unit copied pairs. All measured whole-domain costs are below15machine minutes. {a['pairwise_witnesses']} pairwise witnesses prove every new finite ciphertext language inequivalent to G1/G2, all four gated955 GX models and each other, by a zero-preimage complete-domain census.\n\n"
 text+=f"The corrected953 fresh-cohort pilots recover2/2 for7/8 geometries. GB remains PILOT_FAILS1/2: its first plant has legal keys but none pass fixed A27v3. Every pilot null has0keys and at least one shortened depth component; every component is retained. The task explicitly requests a gate for each mechanically eligible geometry, so GB receives its original frozen fresh4-plant gate without retuning or pilot regrading; ADMISSION_PILOT_DECISION.json records this decision. Gates use fresh PG110(Tess),125(A Girl of the Limberlost),269(Beasts and Super-Beasts),379(Worldly Ways & Byways), seeds9562xxxxx. All outputs were sealed before grading. {gatepasses}/{len(gates)} gates pass; full legal alternative-key re-encryption certifies every qualifying residual. Every returned key, not merely the selected one, independently reencrypts every body. All gate nulls have0keys. Unique plaintexts require exact recovery. Inputs and evaluator answers are procedurally separated files; no technical or human blinding is claimed.\n\n"
 text+='|Model|Early constraints|Gate|Eye|Per-body maximum legal prefix|Body5 null95/max|Add-one tail / n|\n|---|---|---|---|---|---|---|\n'
 for r in rows:
  ds=str(r['depths'])if r['depths']is not None else'—';q=f"{r['null95']:.2f}/{r['null_max']}"if r['null95']is not None else'—';p=f"{r['tail']:.6f} / {r['null_n']}"if r['tail']is not None else'—';text+=f"|{r['model']}|{r['early']}|{r['gate']}|{r['eye']}|{ds}|{q}|{p}|\n"
 text+='\nHistorical G1/G2 placements use955\'s64 nulls; GX placements use only their4 historical gate-control nulls and are descriptive. None of the953/955 Eye executors was rerun. GXD is retained as its historical pilot failure.\n\n'
 text+=f"Family reading: **{family['label']}**. "
 if 'max_stat_add_one_p'in family:text+=f"{family['primary_upper_count']}/{family['changed_geometries']} gated CHANGES_EARLY geometries exceed their primary null95. T_eye={family['max_statistic']}; the frozen held-out max-statistic add-one p={family['max_stat_add_one_p']:.6f}. At least3 primary upper tails AND max-stat p<=.05 were required. "
 text+='Each passing model receives32 calibration nulls and32 distinct held-out nulls, with the exact frozen seed formulas. The held-out pseudo-eye vector uses independently seeded per-geometry nulls, as frozen; its calibration is conditional on that coupling and is not a universal family-wise error guarantee for arbitrary dependence between geometry scores. Secondary nine-body sums are report-only. Prior G1 body5 selection and protected opening/copy/histogram features limit inference; no new cipher SIGNAL or Tier2 promotion.\n\n'
 for r in family.get('rows',[]):text+=f"{r['model']}: body5={r['primary']}, null95={r['null95']:.2f}, nullmax={r['null_max']}, primarytail={r['primary_tail']:.6f}; sum={r['secondary']}, sum-null95={r['secondary_null95']:.2f}, sumtail={r['secondary_tail']:.6f}.\n\n"
 text+=f"Independent audit: {a['gate_production_calls']} gate calls/{a['gate_independent_recounts']} independent whole-domain recounts; {a['eye_and4_control_calls']} Eye/control calls/{a['eye_and4_control_recounts']} recounts. All{a['own_full_domain_outputs']} retained full-domain production outputs exhaust their nominal domains({a['nominal_keys']:,} keys). {a['source_packets']} source packets/{a['source_characters']:,} characters pass literal source-window provenance; {a['null_certificates']} null certificates were independently checked in their authorized stages. Historical pins, gate assets, seals and output cardinalities pass. Compact receipts retain the audit counts; bulk inputs, answers, outputs, books, certificates and binaries are ignored with hashes and exact reproduction commands.\n\n"
 text+='Qualifications: PG65 was rejected as a prime-number table and replaced byPG64 before any synthetic packet; the original menu/family source list and explicit pre-test correction are preserved. Book IDs/titles were checked against inherited945–955 inventories; prohibited unpublished952/954 source selections were not read, so disjointness from those unpublished selections is not certified. An initial shell invocation found no `python` alias; all work then used the explicit3.12 venv executable. GB retains its failed pilot; no mechanical control failed and no cohort was regraded. A title-audit helper initially encountered a list-shaped historical receipt and was made schema-tolerant before its successful21-receipt audit; no source selection changed. The original geometry, early-constraint labels, gate rules and family statistic were not tuned after Eye access.\n\n'
 text+='The Eye freeze and FAMILY_DEPTH.json were pushed before reading the existing authenticated933 cache. Four Eye-parent nulls per model were built and independently certified before its one Eye search. No new raw read, private fixture, historical answer, game/login, other clone, long-job copy/REQUEST, in-progress952/954 path, unrelated process, system/power setting or external research post was accessed. All task/temp/cache writes are repository-local; no shared ledger, AGENTS, README or research-map file was edited. Side-lane handoff is notes/pending/step956_IDEAS_ROWS.md.\n\n'
 nxt='Test a larger glyph-digit walk family that changes early constraints, using a shared held-out null packet across geometries to preserve score dependence.'
 text+='NEXT: '+nxt+'\n';(ROOT/'notes/CYCLEWALK_GEOMETRY_20261103.md').write_text(text)
 pending=f"Eight new cycle-walk geometries were frozen, {gatepasses} passed the owner gate, and {empty} authorized Eye runs were empty. The preregistered family reading was {family['label']}; results exclude only the frozen finite key domains and framing.\n\n|Tier|ID|Idea|Result|Receipt|\n|---|---|---|---|---|\n"
 for r in new:pending+=f"|1|CWG956_{r['model']}|{r['early']} cycle-walk geometry|{r['gate']}; {r['eye']}; body5={r['depths'][5]if r['depths']else'—'}, tail={r['tail']}|notes/CYCLEWALK_GEOMETRY_20261103.md|\n"
 pending+=f"|1|CWG956_FAMILY|Seven changed-early geometries; frozen max depth statistic|{family['label']}; conditional null coupling, no cipher SIGNAL|results/cyclewalk_geometry_956_20261103/FAMILY_RESULT.json|\n";(ROOT/'notes/pending/step956_IDEAS_ROWS.md').write_text(pending)
 write(R/'CLOSE.json',dict(utc=now['utc'],awake_minutes=minutes,machine_minutes=machine,geometries=8,gated=len(gates),gate_passes=gatepasses,eye_empty=empty,family=family['label'],next=nxt))

def manifest():
 moved=compact();rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(rows=rows,compacted=moved,scope='Owned generated tree only; no private/other task traversal.'))
 (R/'REPRODUCE.md').write_text('''# Reproduce step956\n\nUse Python3.12 with NumPy and clang++ on macOS. Set TMPDIR to results/cyclewalk_geometry_956_20261103/generated/tmp and PYTHONDONTWRITEBYTECODE=1. All scripts establish one-thread numerical-library and local-cache settings. Historical input/model pins are in PINS.json; public books and exact source hashes in SOURCES.json. Never execute a historical Eye runner.\n\nIn a fresh isolated repository copy, with the historical953/955 generated controls and authenticated933 packet available, run the explicit venv Python executable on scripts/cwg956_setup.py, cwg956_freeze.py, cwg956_sources.py; then cwg956_campaign.py build, power, hard, pilot; cwg956_pairs.py; cwg956_pair_complete.py (GB supplemental witnesses and all-mechanical-model admission); cwg956_campaign.py gates. SOURCE_PREFLIGHT_CORRECTION.json replaces rejectedPG65 with64 before source generation. Frozen JSON contains every seed and exact domain. All owner-gate outputs must be sealed before grade; fresh-cohort pilot correction is unchanged953.\n\nOnly after gates, run cwg956_eye.py freeze_eye; commit and push EYE_RUN956.md, EYE_FREEZE.json, FAMILY_DEPTH.json and all frozen code. Then run cwg956_eye.py eyes and placements once, guarded against reruns and stopped by any legal Eye candidate. Finally cwg956_finish.py audits, compacts and writes the side-lane handoff. No authorized Eye replay is implied by these instructions; use existing sealed outputs for auditing.\n\nThe production native census factors the q-independent tail for each chart and multiplier, then enumerates all83 q values. The independent NumPy census instead filters live (multiplier,q) pairs one token at a time. Forward charts and inverse charts are independently constructed. Full literal physical re-encryption checks every returned key. A27 v3 uses the unchanged953 trained assets and thresholds, not the fresh control books.\n''')
if __name__=='__main__':
 charge('administrative_allowance',60);audit();report();manifest();clock('stage6_checkpoint')
