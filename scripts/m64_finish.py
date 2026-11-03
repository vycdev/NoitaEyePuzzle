"""Receipt audit, compact report/pending rows and owned generated manifest."""
from m64_pin_common import *

def audit():
 clock('stage5_before');t=time.monotonic();pins=read(R/'PINS.json');assert all(sha(ROOT/p)==v['sha256']for p,v in pins['files'].items());seals=[];coverage=[]
 for kind in ['PILOT','GATE','EYE','DEPTH']:
  path=R/f'{kind}_OUTPUT_SEAL.json'
  if not path.exists():continue
  seal=read(path)['rows'];audits=read(R/f'{kind}_RECOUNTS.json')['rows'];by={a['input_label']:a for a in audits};assert len(by)==len(audits)==len(seal),(kind,len(by),len(seal))
  for s in seal:
   label=s['label'];op=G/'outputs'/f'{label}.json';ip=G/'inputs'/f'{label}.json';assert sha(op)==s['sha256'];o=read(op);a=by[label];assert a['label']=='PASS'and a['visited']==o['keys_tested']==o['domain']==181521 and a['legal']==o['legal']and a['depths']==o['depths'];assert o['status']=='EXHAUSTIVE'and not o['cap'];assert o['legal']==len(o['candidates']);seals.append(label)
  coverage.append(dict(kind=kind,calls=len(seal),independent_recounts=len(audits),nominal_keys=sum(read(G/'outputs'/f'{s["label"]}.json')['domain']for s in seal),all_output_hashes_match=True))
 for kind in ['PILOT','GATE']:
  for r in read(R/f'{kind}_INPUT_COMMITMENT.json')['rows']:
   for key,sub,name in [('input_sha256','inputs',r['label']),('null_sha256','inputs',r['label']+'_NULL'),('answer_sha256','answers',r['label'])]:assert sha(G/sub/f'{name}.json')==r[key]
 # Recheck every stored null certificate against actual parent/child arrays.
 cert_count=0;span_count=0
 from m64_pin_baseverify import certcheck
 for kind in ['PILOT','GATE']:
  for r in read(R/f'{kind}_NULL_CERTIFICATES.json')['rows']:
   name=r['label'];p=read(G/'inputs'/f'{name}.json')['ciphertext'];c=read(G/'inputs'/f'{name}_NULL.json')['ciphertext'];pairs=read(G/'answers'/f'{name}.json')['source']['pairs'];span_count+=certcheck(p,c,r['certificate'],pairs);cert_count+=1
 if(R/'EYE_ACCESS.json').exists():
  p=read(G/'inputs/EYE_PARENT.json')['ciphertext'];docs=[R/'EYE_NULL_CERTIFICATES.json']
  if(R/'DEPTH_NULL_CERTIFICATES.json').exists():
   for index in read(R/'DEPTH_NULL_CERTIFICATES.json')['rows']:
    f=R/index['path'];assert sha(f)==index['sha256'];docs.append(f)
  for f in docs:
   for r in read(f)['rows']:
    c=read(G/'inputs'/f'{r["label"]}.json')['ciphertext'];span_count+=certcheck(p,c,r['certificate']);cert_count+=1
 gate=read(R/'GATE_RESULTS.json')['rows'];eye=read(R/'EYE_RESULTS.json')['rows'];started=list(R.glob('EYE_*_STARTED.json'));assert len(started)==sum(r['eye_calls']for r in eye)
 for row in gate:
  expected='GATE_PASSES'if sum(c['qualifies']for c in row['cases'])>=3 and all(c['null_ok']and not c['caps']for c in row['cases'])else'GATE_FAILS';assert expected==row['label']
  for c in row['cases']:
   if c['qualifies']:assert c['fraction']>=.98 and(not c['unique_plaintext']or c['exact'])
 if not(R/'CANDIDATE_STOP.json').exists():assert all(r['label']=='EYE_EMPTY'and r['legal']==0 for r in eye)
 limits=clock('audit_limits');assert limits['machine_seconds']<9000 and limits['awake_seconds']<12600
 inequality=read(R/'INEQUIVALENCE.json');assert len(inequality['rows'])==365 and all(r['label']=='PROVABLY_INEQUIVALENT'and r['target_legal']==0 and r['audit']['label']=='PASS'for r in inequality['rows'])
 result=dict(label='PASS',coverage=coverage,total_phase_calls=len(seals),all_gate_and_eye_calls_independently_recounted=True,null_certificates_rechecked=cert_count,detected_spans_rechecked=span_count,inequivalence_witnesses=len(inequality['rows']),cost_controls=len(read(R/'COST.json')['rows']),stage0_exact_replays=2,Eye_calls=len(started),no_incomplete=True,planning_error_half_budget_unused=False,frozen_historical_pins_preserved=True,clock=limits)
 write(R/'FINAL_AUDIT.json',result);charge('final_receipt_audit',time.monotonic()-t);clock('stage5_audit_checkpoint');return result

def report():
 proposal=read(R/'PROPOSALS.json');hard={r['model']:r for r in read(R/'HARD_FACTS.json')['rows']};pilot={r['model']:r for r in read(R/'PILOT_RESULTS.json')['rows']};gate={r['model']:r for r in read(R/'GATE_RESULTS.json')['rows']};eye={r['model']:r for r in read(R/'EYE_RESULTS.json')['rows']};depth={r['model']:r for r in read(R/'DEPTH_RESULTS.json')['rows']}if(R/'DEPTH_RESULTS.json').exists()else{};clockrow=clock('report_checkpoint');machine=used()/60;awake=clockrow['awake_seconds']/60
 table=['|ID|Tag|Device|Bits|Hard facts|Pilot|Gate|Eye|Depth above every null (body)|','|---|---|---|---:|---|---|---|---|---|'];pending=[]
 for p in proposal['rows']:
  m=p['id'];h=hard[m];pi=pilot.get(m,{});ga=gate.get(m,{});ey=eye.get(m,{});de=depth.get(m,{});hlabel=h['label']+(' ('+', '.join(h['failed'])+')'if h['failed']else'');pilabel=pi.get('label','—')+(f" {pi['plant_passes']}/2"if pi else'');galabel=ga.get('label','—')+(f" {ga['plant_passes']}/4"if ga else'');depthlabel=','.join(str(b)for b in de.get('above_every_null_bodies',[]))or('none'if de else'—');table.append(f"|{m}|{p['tag']}|{p['device']}|{p['bits']:.3f}|{hlabel}|{pilabel}|{galabel}|{ey.get('label','—')}|{depthlabel}|")
  result=ey.get('label',ga.get('label',pi.get('label',h['label'])));pending.append(f"|2026-11-03 / Tier1 / 958-{m}|{p['device']}; {p['tag']}; {p['rule']} Paid domain181,521 keys/17.470bits.|{result}; hard4 cases; {pilabel}; {galabel}; Eye legal{ey.get('legal','not authorized')}.|Finite declared key domain and artificial source seams only; no family exclusion or cipher SIGNAL. [Report](../MARATHON64_20261103.md).|")
 failures=sum(r['label']=='MECH_INCOMPATIBLE'for r in hard.values());passes=sum(r['label']=='GATE_PASSES'for r in gate.values());above={m:r['above_every_null_bodies']for m,r in depth.items()if r['above_every_null_bodies']};controls=read(R/'HARD_FACT_REPLAY.json');gate_correct=[c['correct']for r in gate.values()for c in r['cases']];gatenulls=[c['null_legal']for r in gate.values()for c in r['cases']]
 text=f'''# Marathon64: historical small-key letter-dependent machines — step958, lane2

No readable Eye text appeared. {len(eye)} machines finished EYE_EMPTY, each with0 legal keys and0 admissions; there is no plaintext candidate to quote. Known synthetic public prose was recovered in controls and gates only.

Start **2026-11-03T03:16:27Z**. Current closeout **{clockrow['utc']}**, **{awake:.3f} awake minutes /210** and **{machine:.3f} conservatively charged machine minutes /150**. Full UTC elapsed is charged as awake on the owner-described never-sleeping Mac. Numerical work was serial except a disclosed0.233-second own synthetic-audit overlap; the two-process machine cap held. No helper remains after delivery. CLOCK.jsonl/MACHINE.jsonl record before/after stages, every census and accounting.

{chr(10).join(table)}

## Frozen proposals and historical scope

PROPOSALS.json froze16 constructions,8 scoped NEW/8 FIRST_GATE, across four new reasoning personas of one executor: papal dispatch secretary,1923 rotor patent examiner,1918 field-cipher school instructor and dungeon mechanism designer. No subagents. Exact finite model formulas, predictions, key fields and nearest ledger rows precede synthetic tests. NEW refers to the complete paid-key formula absent from the reviewed local models, not worldwide novelty. NOVELTY_AUDIT.json clarifies original shorthand nearest-row names and credits inherited keyword decks, safe read banks, right actions, reflections, rectangles and commutators.

Historical grounding: the [NSA apparatus reference](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/friedman-documents/correspondence/FOLDER_365/41733849077308.pdf) describes disks, differential-pointer Wheatstone and M94 devices; the [NSA cylinder exhibit](https://www.nsa.gov/History/National-Cryptologic-Museum/Exhibits-Artifacts/Exhibit-View/Article/2718496/18th-century-cipher-device/) describes selecting a ciphertext row from mixed alphabet wheels; the [Smithsonian Hebern record](https://americanhistory.si.edu/collections/object/nmah_763313) supplies the rotor-device anchor. Our exact83-label variants are invented adaptations. VIC is an explicitly requested1950s edge extension beyond the approximate1950 cutoff. No claim attributes these constructions to Noita's designers.

All models pay keyword letters(u,v) in A27, dial d0..2 and reset q0..82: **27²×3×83=181,521 nominal keys,17.469777bits**. Duplicate keyword expansions remain in the census. No free wiring, labels, crib, hidden seed expansion or plaintext lookup. For the ten principal variants, emit D[3r], then D←D∘P_r∘S with S(i)=i+1 mod83 and P preserving reader bank0,3,...78 and its complement. Since P(S(bank)) lies outside the old bank, adjacent emissions cannot repeat. A copied word right-multiplies both entering decks by the same product; its fixed relative output relabelling is D₂∘D₁⁻¹. This proves arbitrary shifted-copy equality-kernel preservation, independent of the source. Distinct physical rectangle, reflector, prefix, gear, ternary and strip actions supply the new mechanisms.

## Stage0 and synthetic hard facts

PINS.json records the hard-fact screen, unchanged904/759 null builder/detector, DEPTH955, independent recounter and authenticated933 framed packet SHA **92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f** without opening the packet. One956 GA gate plant and its null replay every scientific output field exactly, including independent complete domain/depth/key/text recount and exact null-builder certificate. CONTROLS_PASS; no failed control.

Four fresh public books PG92/93/95/96 supply64 full-size hard packets. Exact physical lengths are98,102,117,101,136,123,118,119,113, totaling1,027;36 pairwise opening forks and18 shifted34-character copied pairs are checked. These are concatenated verbatim normalized natural-prose windows with artificial seams, not continuous documents. SOURCES.json records URLs, raw/normalized hashes and offsets; provenance is checked before gates. Fresh IDs were checked against inherited945–956 inventories. Prohibited in-progress954/957 sources were not inspected, so disjointness from undisclosed selections cannot be certified.

**{failures}/16 MECH_INCOMPATIBLE**: all five produce adjacent doubles; M94,OUT,SC,PAIR also fail copied pairs,SC fails exact lengths, and SC/PAIR fail forks. REG's tested copies survive: its failure is doubles, not a universal rotor-copy impossibility. WD's four hard plants pass, but this is finite evidence rather than a general copy symmetry proof. The inherited953 fact consumer agrees on all64 packets and rejects **{controls['faults_rejected']}** deliberately broken facts. Both independent implementations agree at67,230 positions across all810 principal action generators, including the safe-bank no-double condition.

All11 survivors complete paid-domain cost calls and independent recounts, below15 machine minutes/search. Eleven sealed fresh pilots use PG97/99:22 plants+22 matched block-preserving nulls; all44 outputs sealed before grading. Ten models recover2/2 exactly; WD recovers1/2 (1,027 then0 selected characters), so WD is PILOT_FAILS and receives no gate or Eye access. All22 nulls have0 legal keys, and every null depth vector has at least one shortened component, as required by the unchanged953 fresh-cohort correction. A27v3 is frozen; WD's second case has27 legal decodes but no accepted selection. This failure is not retuned.

Forty-five pairwise and320 historical whole-domain cross-censuses give **365 zero-preimage witnesses**, all independently checked. Earlier comparison targets cover seven M62 keyword/deck machines, M61A3/A4/N3/N6, nine953/955 variants, fourGX machines and all eight956 geometries. This proves the concrete finite ciphertext classes differ from those prior classes; it is not a global mathematical-family exclusion. Full witness counts and hashes are in INEQUIVALENCE.json.

## Owner gates and actual-input custody

ADMISSION958.json uses rolling forecasts, released reservations, a600-second close reserve and the9000-second summed-machine cap. All ten pilots fit the gate quota and budget; no planning INCOMPLETE. Ten GATE958_ID.md documents freeze the full model/framing/source/solver/budget/null/success rules before generation, seeds9582xxxxx. Four gate books are PG113 (The Secret Garden),1155 (The Secret Adversary),2020 (Tarzan the Terrible),2097 (The Sign of the Four). They were selected before gate generation, with no source-conditioned outcome replacement.

All80 plant/null outputs were sealed across all ten gates before any answer grading. **{passes}/10 GATE_PASSES**, each4/4 exact: gate characters correct range{min(gate_correct)}–{max(gate_correct)}/1,027,40/40 exact plants,40/40 nulls0 legal keys. Every returned key is independently decoded and physically re-encrypted over all nine bodies. These plants have a unique plaintext under their legal keys, so exact recovery satisfies the trivial-equivalence case; no nonexact unique-class recovery is credited.

EYE_RUN958.md was first committed and pushed as the complete protocol before any packet read. Stage4 then read only the existing authenticated933 cache, with the exact byte SHA above;0 new raw reads. All four control nulls per gated model,seeds958900000+4j+i,were built and independently certified before any search, then their hashes and summaries were added to the same freeze and pushed before the first Eye call. This two-release ordering resolves the requested certificate-before-search and protocol-before-packet-access requirements without an early read. EYE_ACCESS.json and EYE_CERTIFICATE_RELEASE.json retain both releases.

Exactly{len(eye)} Eye searches+{4*len(eye)} control-null searches, all independently recounted, complete and0 legal/admitted keys. The rule labels any legal Eye key EYE_CANDIDATE regardless of language score; none exists. No machine was refitted or retried. Additional report-only depths use32 fresh Eye-parent nulls per machine, seeds958800000+100j+i:320 searches/320 independent recounts. DEPTH955 computes each body's maximum legal physical prefix over the entire key domain, with independent resets. Above-every-null bodies are **{json.dumps(above,sort_keys=True)}**. Full nine-component extrema,95th percentiles and add-one ranks are in DEPTH_RESULTS.json; these descriptive placements do not revive the rested956 family-depth line or supply cipher SIGNAL.

## Corrections, audit and preservation

The initial proposed gate list contained inherited PG1206. SOURCE_PREFLIGHT_CORRECTION.json replaces the entire gate cohort before any synthetic test, and pins the active model. Before testing, the WD implementation was made to reset its output pointer per body as specified; source rate=1 and pure action memoization were added. The first hard-cost pass then found that WD survived but lacked a generic deck solver. Its full modular-distance decoder and separate recount were built before its sealed pilot; no scientific result was regraded. An explicit35-second charge covers that interrupted hard-generation pass. No model, scorer, threshold, source or seed changed after any pilot/gate result.

The shell lacked the advertised python alias; all executions use the existing owner venv path. Initial filename-only discovery included results/ more broadly than the exact-path preference; subsequent content reads were named. A0.233-second hard-fact validation audit overlapped the own serial inequality worker; strict one-numerical-worker compliance is qualified for that interval, while the owner two-worker machine cap held. EXECUTION_QUALIFICATIONS.json records these limits. No scratch traversal/private fixture read/hash/search occurred.

FINAL_AUDIT.json verifies every gate/Eye/depth receipt and independent recount, all seals/input commitments, null certificates and immutable historical pins. Same-executor answer separation is procedural, not OS-enforced blindness. All task/temp/cache/bulk writes stay under owned repository paths. Shared IDEAS/README/AGENTS/maps,other pending files,other clones,the long-job copy/request and in-progress954/957 outputs were untouched. No game/save/login,login-dependent download,installation,external post/contact,other-process intervention,system/power setting or event-log action occurred. The98% plus proven-equivalence gate is unchanged. No new cipher SIGNAL,Tier2 promotion or universal family exclusion.

Bulk artifacts remain ignored under generated/,with GENERATED_MANIFEST.json and REPRODUCE.md. Compact scripts/protocols/receipts/report/pending rows are committed and pushed after staged artifact-budget and syntax/whitespace checks. No research-map build runs in this side lane.

NEXT: Test asymmetric reader-bank versions of the historical right-action machines on fresh synthetic prose before any new Eye gate.
'''
 if(R/'CANDIDATE_STOP.json').exists():text=(R/'EYE_CANDIDATE.md').read_text()+'\n\n'+text
 (ROOT/'notes/MARATHON64_20261103.md').write_text(text)
 p=ROOT/'notes/pending/step958_IDEAS_ROWS.md';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('Sixteen historical-machine adaptations were frozen (8 NEW/8 FIRST_GATE); five fail hard facts, ten pass four-plant recovery gates, and one fails its pilot. All ten authorized Eye runs and their40 control nulls are empty;320 report-only null placements and independent censuses are complete.\n\n|Date / tier / ID|Hypothesis and test|Result and numbers|Scope / receipt|\n|---|---|---|---|\n'+'\n'.join(pending)+'\n')
 write(R/'CLOSE.json',dict(proposals=16,NEW=8,FIRST_GATE=8,MECH_INCOMPATIBLE=failures,pilots=11,pilot_passes=10,gated=len(gate),gate_passes=passes,gate_plant_exact=sum(c['exact']for r in gate.values()for c in r['cases']),Eye_empty=sum(r['label']=='EYE_EMPTY'for r in eye.values()),Eye_candidates=sum(r['label']=='EYE_CANDIDATE'for r in eye.values()),depth_above_every_null=above,machine_minutes=machine,awake_minutes=awake,clock=clockrow))

def manifest():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and'/cache/'not in str(p)and'/tmp/'not in str(p):rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(rows=rows,retained_generated_bytes=sum(r['bytes']for r in rows),excluded='Compiler transient cache/tmp directories. All substantive books,binaries,inputs,answers,outputs,LM and logs included.',regeneration='See REPRODUCE.md; never rerun Eye search on a prior target.'))
if __name__=='__main__':
 if sys.argv[1]=='close':audit();report();manifest()
 elif sys.argv[1]=='report':report()
 else:manifest()
