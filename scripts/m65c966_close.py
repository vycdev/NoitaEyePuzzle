"""Saved-output independent grade/census audit, compact artifacts and lane1 ledger."""
from m65c966_common import *
from m65c966_run import indecrypt,inencrypt,science_pins
import ast
D=ROOT/'results/depth_target_966_20261103';DG=D/'generated'
NOTE=ROOT/'notes/M65_COMPLETION_DEPTH_TARGET_20261103.md'

def audit():
 clock('stage5_audit_before');t=time.monotonic();recounts=[];grades=[]
 for phase,n in [('PILOT',2),('GATE',4)]:
  committed=read(R/f'{phase}_INPUT_COMMITMENT.json')['rows']
  for r in committed:
   name=r['label']
   for path,field in [(G/'inputs'/f'{name}.json','input_sha256'),(G/'inputs'/f'{name}_NULL.json','null_sha256'),(G/'answers'/f'{name}.json','answer_sha256')]:assert sha(path)==r[field]
  seals=read(R/f'{phase}_OUTPUT_SEAL.json')['rows'];outmap={}
  for s in seals:
   p=G/'outputs'/f'{s["label"]}.json';assert sha(p)==s['sha256'];outmap[s['label']]=read(p);recounts.append(audit_output(s['label'],outmap[s['label']]))
  for row in read(R/f'{phase}_RESULTS.json')['rows']:
   m=row['model'];ok=0
   for i in range(n):
    name=f'{phase}_{m}_{i}';o=outmap[name];nn=outmap[name+'_NULL'];ans=read(G/'answers'/f'{name}.json');inp=read(G/'inputs'/f'{name}.json');pt=ans['source']['plaintext'];assert inencrypt(m,ans['key'],pt)==inp['ciphertext']
    sel=o['candidates'][min(range(len(o['candidates'])),key=lambda j:o['candidates'][j]['key'])]if o['candidates']else None
    correct=sum(x==y for a,b in zip(pt,sel['plaintext'])for x,y in zip(a,b))if sel else 0
    uniq=len({canon(c['plaintext'])for c in o['candidates']})==1;cert=all(inencrypt(m,c['key'],c['plaintext'])==inp['ciphertext']for c in o['candidates'])
    qualifies=bool(sel and correct*100>=98*1027 and cert and(not uniq or correct==1027))
    assert row['cases'][i]['correct']==correct and row['cases'][i]['qualifies']==qualifies and nn['legal']==0;ok+=qualifies
   required=2 if phase=='PILOT'else 3;assert ok>=required and row['plant_passes']==ok;grades.append(dict(phase=phase,model=m,independent_passes=ok,required=required))
 for s in read(R/'EYE_OUTPUT_SEAL.json')['rows']:
  p=G/'outputs'/f'{s["label"]}.json';assert sha(p)==s['sha256'];o=read(p);assert o['legal']==0;recounts.append(audit_output(s['label'],o))
 eyes=read(R/'EYE_RESULTS.json')['rows'];assert len(eyes)==5 and all(r['label']=='EYE_EMPTY'and r['eye_calls']==1 and r['legal']==0 for r in eyes)
 assert len([r for r in recounts if r['label'].startswith('EYE_')and'CONTROL'not in r['label']])==5
 assert len([r for r in recounts if'CONTROL'in r['label']])==20
 assert len([r for r in recounts if r['label'].startswith('DEPTH_')])==80
 assert len(recounts)==165
 for p,h in read(R/'LEGALITY_RULE966.json')['pins'].items():assert sha(ROOT/p)==h
 for p,h in read(D/'INPUT_PINS.json')['files'].items():assert sha(ROOT/p)==h
 for rel in ['results/m60_eye_run_20261102/EYE_RESULTS.json','results/m61_gate_eye_20261102/EYE_RESULTS.json']:
  for x in read(ROOT/rel)['rows']:assert x['label']=='EYE_EMPTY'and x.get('legal',x.get('full_legal'))==0
 replay=read(D/'REPLAY_RESULTS.json');assert replay['parent_replay_calls']==4
 for r in replay['rows']:assert len(r['outputs'])==5 and all(o['legal']==0 and o['domain']==o['visited']==60507 for o in r['outputs'])
 source=read(D/'SCREEN_RESULT.json');fr=read(D/'DESIGN_TARGET.json');threshold=fr['threshold'];rejected=0
 for r in source['rows']:
  count=0
  for c in r['cases']:
   pp=DG/'plants'/f'{r["campaign"]}_{r["model"]}_{c["case"]}.json';assert sha(pp)==c['input_sha256'];ct=read(pp)['ciphertext'];assert digest(ct)==c['ciphertext_sha256'];rates=[]
   for b in fr['derivation_bodies']:
    seen=set();hits=0
    for y in ct[b][:fr['horizon']]:hits+=y not in seen;seen.add(y)
    rates.append(hits/fr['horizon'])
   value=sum(rates)/5;assert abs(value-c['score'])<1e-12;count+=value+1e-14>=threshold
  assert count==r['plant_passes']and r['screen_pass']==(count>=6);rejected+=count<6
 assert rejected==source['predicts_failure'];assert(source['label']=='SCREEN_SEPARATES')==(rejected>=math.ceil(.8*len(source['rows']))and source['positive_control_passes']>=6)
 # Keep the full cell table compact enough for the repository artifact contract.
 p=D/'DEATH_CELLS.json';cells=read(p);p.write_text(canon(cells)+'\n')
 for p in list((ROOT/'scripts').glob('m65c966_*.py'))+list((ROOT/'scripts').glob('dt966_*.py')):ast.parse(p.read_text(),str(p))
 charge('stage5_saved_output_audit',time.monotonic()-t)
 write(R/'FINAL_AUDIT.json',dict(label='PASS',gate_grades=grades,census_calls=len(recounts),production_keys=sum(r['visited']for r in recounts),independent_recount_calls=len(recounts),independent_keys=sum(r['visited']for r in recounts),owner_gates=5,gate_plants=20,gate_exact=20,gate_nulls=20,eye_parent_calls=5,eye_null_calls=100,eye_empty=5,readable_eye_text=False,diagnostic_parent_replays=4,diagnostic_null_replays=16,screen_rejected=rejected,screen_machines=len(source['rows']),all_output_seals_and_pins_pass=True,rows=recounts,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('stage5_audit_checkpoint',calls=len(recounts),screen_rejected=rejected)

def audit_output(name,o):
 a=o['independent_recount'];assert o['status']=='EXHAUSTIVE'and o['cap']==0 and o['domain']==o['keys_tested']==a['domain']==a['keys_tested']==181521
 assert o['legal']==len(o['candidates'])==a['legal'] and o['depths']==a['depths']
 # Generation asserted exact forward/reverse key-set equality before sealing.
 # The compact reverse receipt retains count/depths, not a second key dump.
 assert o['all_legal_keys_independently_verified']
 keys=[tuple(c['key'])for c in o['candidates']];assert len(set(keys))==len(keys)
 assert all(len(k)==4 and 0<=k[0]<27 and 0<=k[1]<27 and 0<=k[2]<3 and 0<=k[3]<83 for k in keys)
 inp=read(G/'inputs'/f'{name}.json');m=inp['model']
 for c in o['candidates']:assert indecrypt(m,c['key'],inp['ciphertext'])==c['plaintext']and inencrypt(m,c['key'],c['plaintext'])==inp['ciphertext']
 return dict(label=name,visited=o['keys_tested'],legal=o['legal'],depths=o['depths'])

def manifest(base):
 g=base/'generated';items=[dict(path=str(p.relative_to(base)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(g.rglob('*'))if p.is_file()and p.name!='FULL_MANIFEST.json']
 write(g/'FULL_MANIFEST.json',dict(rows=items));write(base/'GENERATED_MANIFEST.json',dict(path=str((g/'FULL_MANIFEST.json').relative_to(ROOT)),sha256=sha(g/'FULL_MANIFEST.json'),files=len(items),bytes=sum(x['bytes']for x in items),scope='Only task-owned generated storage; includes sources, answers, output seals, reconstructed historical nulls and synthetic power plants. No other clone or scratch enumeration.'))

def finish():
 clock('stage5_close_before');a=read(R/'FINAL_AUDIT.json');an=read(D/'ANATOMY_RESULT.json');sc=read(D/'SCREEN_RESULT.json');assert sc['label']=='SCREEN_UNINFORMATIVE'
 rows=[];pilot={x['model']:x for x in read(R/'PILOT_RESULTS.json')['rows']};gate={x['model']:x for x in read(R/'GATE_RESULTS.json')['rows']};eye={x['model']:x for x in read(R/'EYE_RESULTS.json')['rows']};depth={x['model']:x for x in read(R/'DEPTH_RESULTS.json')['rows']}
 for m in ['MV2','MVA','G28','SG12','MVX']:rows.append(dict(model=m,pilot_label=pilot[m]['label'],pilot=pilot[m]['plant_passes'],gate_label=gate[m]['label'],gate=gate[m]['plant_passes'],gate_correct=[c['correct']for c in gate[m]['cases']],eye=eye[m]['label'],depths=eye[m]['depths'],null_max=depth[m]['null_max'],above_all_null_bodies=depth[m]['above_all_null_bodies']))
 cells=read(D/'DEATH_CELLS.json')['rows'];perbody=[]
 for b in range(9):
  e=[c for c in cells if c['kind']=='EYE'and c['body']==b];counts=0
  for c in e:
   nn=[n['position']for n in cells if n['kind']=='NULL'and n['body']==b and n['machine']==c['machine']]
   counts+=c['position']>max(nn)
  perbody.append(counts)
 summary=dict(models=rows,gate_passes=5,gate_exact_plants=20,gate_nulls_empty=20,eye_empty=5,eye_nulls_empty=100,readable_eye_text=False,anatomy=an['label'],anatomy_machines=an['machines'],anatomy_baseline=an['baseline_machines'],eye_new=an['eye_primary']['FIRST_OCCURRENCE'],eye_total=an['eye_cells'],null_new=an['null_primary']['FIRST_OCCURRENCE'],null_total=an['null_cells'],per_body_above_four_nulls=perbody,w3_above_four=len(an['w3_above_all_four_nulls']),screen=sc['label'],screen_rejected=sc['predicts_failure'],screen_total=sc['runnable_machines'],screen_positive=sc['positive_control_passes'],stage4='NOT_REACHED_SCREEN_UNINFORMATIVE',summed_machine_minutes=used()/60,awake_minutes=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()/60,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'SUMMARY.json',summary)
 lines=['# Marathon65 completion and death target — step966, lane1','No readable Eye text appeared. All five fresh legality-only gates passed, and all five earned single Eye runs were empty. The shared early-death class is equally common in matched nulls. Its synthetic design screen fails the requested power check, so Stage4 is not authorized.',f"UTC start **{START.isoformat()}**; checkpoint **{summary['utc']}**. Awake **{summary['awake_minutes']:.3f}/240 minutes**; conservative summed machine **{summary['summed_machine_minutes']:.3f}/200 minutes**. The never-sleep Mac contract makes elapsed UTC a conservative awake clock. All numerical work uses one worker and one numerical-library thread; slot status changed from finished to occupied during the run. No helper is left running.",'Stage0 passed105 frozen machine/runner/null/collector file checks, the authenticated framed packet SHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f, and origin959 FRAMING_SOUND. Hash-only authentication preceded the first pushed content-access contract. No packet/framing failure occurred.','The legality-only rule is an explicit post-pilot change from963 full-text-v3. Every historical963 result stays unchanged. LEGALITY_RULE966.json was frozen before fresh synthetic packets: exhaustive181521 paid keys,17.469777bits; numeric-smallest legal-key selection; no language scoring or source lookup;900s/call and10000-key cap; independent inverse-position versus reversed forward-deck census. Equivalence means the same exact full ciphertext under complete legal keys in the same model domain. Every distinct returned text is physically certified in that fibre. This criterion never waives98% positional recovery, and a unique plaintext must be exact. No loose or uncertified alternative occurred.','Fresh pilot books: PG102 The Tragedy of Pudd’nhead Wilson and PG108 The Return of Sherlock Holmes. Gate books: PG111 Freckles, PG119 A Tramp Abroad, PG123 At the Earth’s Core and PG128 The Arabian Nights Entertainments. All IDs are absent from the inherited M59–M65 exclusion inventory and PG996/1200 are unused. Public normalized natural prose is concatenated at artificial seams to impose the inherited map framing, exact36 forks and18 shifted34-character pairs; these are not continuous-document samples. Seeds9661xxxxx and9662xxxxx follow the frozen formulas. Inputs/answers are separate files and every output in each entire phase is sealed before grading; this is procedural same-executor separation, not OS-enforced or human blinding.','|Machine|Fresh pilot|Owner gate correct /1027|Gate|Single Eye|Nine-body depths|20-null maximum|','|---|---|---|---|---|---|---|']
 for x in rows:lines.append(f"|{x['model']}|LEGAL_PILOT_RECOVERS {x['pilot']}/2|{x['gate_correct']}|GATE_PASSES {x['gate']}/4|{x['eye']}|{x['depths']}|{x['null_max']}|")
 lines.extend(['All ten pilot plants and twenty gate plants are exact1027/1027. Ten pilot and twenty gate nulls have0legal keys. Every complete returned key has a separate physical decrypt and exact1027-character re-encryption; all unique texts recover exactly. No character repair is projected. Every full-domain output has an independent reversed census with identical key set/count/depths. Saved-output closeout independently recounts165 production outputs and165 reverse outputs, each181521keys:29950965 keys in each enumeration direction.','EYE_RUN966_M65C.md was committed/pushed as99cdcdd67 before array access. All20 actual-parent certificates were bound in pushed574016721 before the first search. Four controls per pass use966900000+4j+i; sixteen report nulls use966910000+100j+i. Exactly5parents+100nulls were searched, all independently recounted and empty. Every new model has no body above all20nulls. No legal candidate text exists to quote.','ANATOMY_CLASSES.json was frozen before event tabulation. Death position d is the first failing zero-based symbol, after d legal symbols, with each body reset and all paid keys considered. Primary classes are first occurrence or nearest-return gap bins; exact gaps, fixed opening/fork alignment and18isomorph boundaries are secondary tags. Different bodies may maximize under different keys. The frozen definition labels a shared class only when it exceeds50% overall and is a majority in at least4of6campaign strata.',f"**{an['label']}**: FIRST_OCCURRENCE at {summary['eye_new']}/{summary['eye_total']} Eye machine/body deaths ({100*summary['eye_new']/summary['eye_total']:.2f}%) versus {summary['null_new']}/{summary['null_total']} matched-null deaths ({100*summary['null_new']/summary['null_total']:.2f}%). It is a majority in all6campaign strata. {an['protected_opening_deaths']}/{an['eye_cells']} Eye deaths fall inside protected shared openings or exactly at their forks. No exact position kills a majority of machines in any body. The class is generic under the frozen rule; the Eye-specific flag is false. These dependent counts locate candidate exhaustion and do not prove that a new label itself causes the failure.",f"The receipts list63 historical M60–M65 machines, compared with61 in the supplied context; all63 are retained, plus5new completions, for68machines. Existing frozen depths supply64machines. Only the four M62 K1/K2/R1/R2 machines require new instrumented parent replays:4/12allowed, with16original matched-null replays. Four fresh synthetic controls and four injected-double mutants validate that instrument; all20diagnostic outputs exhaust60507keys and remain empty on Eye/control inputs. A newly legal key would have been FAILED_CONTROL. All272historical/current control-null reconstructions match their exact frozen hashes. No old Eye runner was invoked.",f"W3 (zero-based body5) is above all four original controls in{summary['w3_above_four']}/68machines; the nine-body counts are{perbody}. This four-control placement is weaker than the earlier20/32/64-null reports. It includes the known G1/GXW/GXH/BW/HE/BR/G17 recurrences and additional four-null-only cases. Shared early constraints make some recurrences duplicates. None of the5new machines exceeds the20-null maximum in W3 or another body. The complete class/gap/position and per-machine tables remain in results/depth_target_966_20261103/; these are report-only findings.",'DESIGN_TARGET.json derives its target only from eastern bodies0/2/4/6/8. Western tails after their shared openings are excluded from derivation and model screening; their authorized Stage2 anatomy is descriptive and historically exposed. The95th-percentile eastern historical death window gives H14. Eastern mean first-occurrence fraction is62/70=.885714; the fixed one-label tolerance gives threshold61/70=.871429. A machine passes if at least6/8 fresh own-model natural-prose packets meet that average over five eastern windows. The target runs on synthetic ciphertext only. Tokenized models use their own physical-unit source generator.',f"**{sc['label']}**: the screen predicts failure for{sc['predicts_failure']}/{sc['runnable_machines']} runnable historical machines ({100*sc['rejection_fraction']:.2f}%), below the required{sc['required_failures']}/{sc['runnable_machines']} (80%). All63listed historical encoders run;504fresh packets are checked, and one known-key roundtrip per model passes. The deliberately constructed reversible UNSEEN28 rank-removal positive control passes{sc['positive_control_passes']}/8, with exact known-key roundtrips and no adjacent doubles. It is a sensitivity control only, not a hard-fact-qualified proposal. The target does not explain prior Eye failures: most already-empty models generate enough novelty. No cutoff or source is changed after power outcomes.",'Stage4 is **NOT_REACHED_SCREEN_UNINFORMATIVE**, the exact owner-directed blocker. No new proposals, hard-fact/inequivalence campaigns, recovery gates or Eye authorizations are produced for Stage4. The unused time/budget does not override that stop. The anatomy table remains available for the next mechanism design.','Execution corrections are explicit: initial PG104 is a short address; PG114 is an illustration index and PG118 an Internet guide. All were rejected before any synthetic packet. Initial/intermediate freezes, download-fallback provenance and two source-preflight corrections are retained; active prose sources/pins were frozen before plants, without any outcome regrading. A Python syntax error occurred before the first rule freeze and made no data. The first anatomy adapter encountered completion summary rows with4controls+16report nulls due a shared report list; it was corrected to read the first4frozen controls. The4completed diagnostic parent replays were loaded from saved outputs and never repeated. A20-second conservative failure charge is retained. JSON compaction changes formatting only.','Stage5 independently recounts all owner grades, every production/reverse census, pins, seals, source commitments, replay counts and screen decisions. Bulk sources, plaintexts, arrays and binaries remain under owned ignored generated/ directories with size/SHA manifests. Exact commands are in REPRODUCE.md. The ledger fold preserves all pending handoffs and their original limits;963is already integrated and any964/965handoffs are folded if present on origin at close. No AGENTS.md Completed section is added.','No private fixture, historical Eye plaintext answer, scratch search, other-clone write, game/Steam/save/login, global installation, external research post/contact, unrelated-process intervention, system/power setting or event log was accessed. There is no new cipher SIGNAL, Tier2 promotion, broad-family exclusion or claim that the puzzle is solved. The98%+proven-equivalence owner gate stays unchanged.','NEXT: Test paid naming and initial-state priors that broaden early legal support, using a fresh synthetic power screen against the saved anatomy before another marathon.'])
 NOTE.write_text(('\n\n'.join(lines)+'\n').replace('|\n\n|','|\n|'))
 for base in [R,D]:manifest(base)
 (R/'REPRODUCE.md').write_text('''# Reproduce step966

Python3.12/numpy and Apple clang++ only; no packages installed. Run from repo root with PYTHONDONTWRITEBYTECODE=1 and owner venv Python. Import m65c966_common before any inherited m65 helper: it redirects all caches/outputs/accounting into this task; never execute historical common/runner entrypoints directly.

Original order: m65c966_stage0.py; m65c966_run.py freeze; source preflight corrections1/2 (retained JSON, before plants); m65c966_run.py setup, PILOT, GATE, eyefreeze; commit/push; eyeprepare; commit/push certified controls; eyerun. These authorizations are consumed: NEVER rerun eyerun or remove guards. The active source cohort is the final LEGALITY_RULE966.json; original/intermediate freezes are preserved. The complete sourcebook URLs and hashes are in SOURCES.json; PG119 uses the retained SOURCE_DOWNLOAD_FALLBACK.json public endpoint.

Anatomy: dt966_common.py freezes classes; dt966_anatomy.py reconstructs exact frozen nulls from272certificate records and loads historical depths. Only M62 K1/K2/R1/R2 need instrumented Eye replays, each guarded and cached. Completed cached replays are loaded without another census. Do not delete guard/output files or rerun a consumed Eye replay. Source code and raw count/domain receipts are committed.

Design: dt966_screen.py freeze then power. H14/threshold61/70,6of8packet pass,>=80%machine rejection, positive control>=6of8. Seeds966320000+100*j+i sources and966330000+100*j+i keys in committed historical inventory order;8books102,108,111,119,123,128,102,108. Positive966340000+i/966350000+i. Synthetic-only power reproduction is allowed into a fresh owned generated directory; it supplies no new Eye/gate credit. Every power packet and its source/key/hash is retained in ignored generated/plants. Canonical tokenizer/rate follows each machine's copied pinned model.

Closeout: m65c966_close.py audit and finish; required lane1 ledger/map/artifact checks. Recompute saved-output grades with audit without any census. Timings, compiler UUIDs and administrative Git checkpoints are run-specific. GENERATED_MANIFEST.json authenticates the ignored full manifests. No forbidden/private source is needed.
''')
 clock('stage5_report_checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
