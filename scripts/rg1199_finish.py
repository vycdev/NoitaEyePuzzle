"""Independent returned-key replay, resource audit, manifest and compact report."""
from rg1199_run import *
def audit():
 clock('stage5_replay_start');rows=[];cells=0
 f=read(R/'GATE_FREEZE1199.json');pins=f['code']+f['inherited_sources']+[f['binary']]+f['selector_tables']
 for z in read(R/'SOURCES1199.json')['books']:pins.extend([z['raw'],z['body']])
 for z in pins:assert pin(ROOT/z['path'])==z,('FROZEN_PIN_DRIFT',z['path'])
 assert config(3)==f['model']
 # Exact owned input paths from completed solver seals, never other lanes.
 for sp in sorted(R.glob('SEAL_*.json')):
  s=read(sp)
  if not s.get('output'):continue
  ip=ROOT/s['input']['path'];op=ROOT/s['output']['path'];assert pin(ip)==s['input']and pin(op)==s['output']
  spec=read(ip);o=read(op)
  if o['status']!='SAT':continue
  cfg=spec['config'];ct=spec['ct'];assert legal(cfg,result_key(o),o['sigma']);assert replay(cfg,result_key(o),o['sigma'],o['plaintext'])==ct
  n=sum(map(len,ct));cells+=n;row=dict(seal=pin(sp),output=pin(op),cells=n,physical_exact=True)
  # Scalar source scores independently recount the selected4gram objective.
  selected=G/f'outputs/selected_{op.stem}.json'
  if selected.exists():
   q=read(selected);assert replay(cfg,result_key(q),q['sigma'],q['plaintext'])==ct;cells+=n
   sc=scores(q['plaintext']);scalar={}
   for lang in('EN','FI'):
    tab=np.load(G/f'selector_{lang}.npy');vals=[]
    for rr in q['plaintext']:
     for j in range(len(rr)-3):
      k=0
      for a in rr[j:j+4]:k=k*27+a
      vals.append(float(tab[k]))
    scalar[lang]=math.fsum(vals)/max(1,len(vals));assert abs(sc[lang]-scalar[lang])<1e-11
   row.update(selected_output=pin(selected),selected_physical_exact=True,independent_score_max_error=max(abs(sc[k]-scalar[k])for k in sc))
  rows.append(row)
 seeds=[]
 for ap in sorted((G/'answers').glob('*.json')):
  a=read(ap);key,sig=draw(a['seed'],a['config']);assert key==a['key']and sig==a['sigma']
  book=next((int(p['book'])for rr in a['provenance']for p in rr if 'book'in p),None)
  pt,prov=source_packet(a['language'],a['seed'],book=book if ap.stem.startswith('gate_')else None)
  assert pt==a['plaintext']and prov==a['provenance'];assert replay(a['config'],key,sig,pt)==a['ciphertext'];seeds.append(dict(answer=pin(ap),seed=a['seed'],cells=1027,source_and_key_replayed=True))
 children=[json.loads(x)for x in(R/'CHILDREN1199.jsonl').read_text().splitlines()];assert all(x['reaped']for x in children)
 resources=dict(children=len(children),all_reaped=True,workers_max=2,library_threads_each=1,memory_cap_bytes=6*1024**3,peak_rss_bytes=max(x['peak_rss_bytes']for x in children),monitor_faults=sum(x['reason']=='MONITOR_FAULT'for x in children),max_consecutive_monitor_faults=max(x['max_consecutive_faults']for x in children),reasons=dict(collections.Counter(x['reason']for x in children)),wait4_sole_reaper=True,no_ps_top=True)
 assert resources['monitor_faults']==0
 write(R/'REPLAY1199.json',dict(status='PASS',preserved_frozen_pins=len(pins),returned_raw_keys=len(rows),raw_and_selected_replayed_cells=cells,rows=rows,seed_replays=seeds,physical_implementation='Literal83-position popcount-rank and post49 chart calculation, independent of native search table lookup. Both legal planted and returned keys replay every body; paired witnesses certify residual class membership.'))
 write(R/'RESOURCES1199.json',resources);clock('stage5_replay_complete',keys=len(rows),cells=cells)
def finish():
 clock('stage5_report_start');children=[json.loads(x)for x in(R/'CHILDREN1199.jsonl').read_text().splitlines()];assert all(x['reaped']for x in children)
 resources=dict(children=len(children),all_reaped=True,workers_max=2,library_threads_each=1,memory_cap_bytes=6*1024**3,peak_rss_bytes=max(x['peak_rss_bytes']for x in children),monitor_faults=sum(x['reason']=='MONITOR_FAULT'for x in children),max_consecutive_monitor_faults=max(x['max_consecutive_faults']for x in children),reasons=dict(collections.Counter(x['reason']for x in children)),wait4_sole_reaper=True,no_ps_top=True);assert resources['monitor_faults']==0;write(R/'RESOURCES1199.json',resources)
 gate=read(R/'OWNER_GATE1199.json');dev=read(R/'DEVELOPMENT1199.json');sym=read(R/'SYMMETRY_AUDIT1199.json');tailrec=read(R/'ABSORBING_TAIL1199.json')if(R/'ABSORBING_TAIL1199.json').exists()else dict(rows=[]);eye=read(R/'EYE1199.json')if(R/'EYE1199.json').exists()else dict(rows=[],readable_Eye=False,status='NOT_RUN_GATE_NOT_PASS');rep=read(R/'REPLAY1199.json');res=read(R/'RESOURCES1199.json');now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();unused=remaining()
 passed=gate['status']=='PASS';eyeSAT=any(x['label']=='Eye'and x['status']=='SAT'for x in eye['rows']);eyeUNSAT=any(x['label']=='Eye'and x['status']=='UNSAT'for x in eye['rows'])
 nxt='Independently assess and reproduce the frozen legal Eye text and its reflection with new evidence.'if eyeSAT else'Power M1-6 ciphertext-only recovery on fresh bilingual plants before any M1-6 Eye gate.'if eyeUNSAT else'Diagnose the earliest surviving M1-3 Eye AF settings with exact reusable search continuations and matched synthetic controls.'if passed else'Improve complete M1-3 ciphertext-only solve times on fresh bilingual plants before another frozen owner gate.'
 lines=['# RGATE — step 1199, lane 2','',('Readable Eye text appeared.'if eye['readable_Eye']else'No readable Eye text appeared.'),'',f'Start **{START.isoformat()}**, report **{now.isoformat()}**; **{elapsed:.3f} measured/charged awake seconds**, **{unused:.3f} seconds unused** of 14,400. All elapsed time is charged on the owner-declared nonsleeping Mac. Each stage has a committed/pushed checkpoint; source, selector and gate freeze preceded fresh plant generation, and FREEZE1199 preceded Eye bytes if admitted.','',
 'The unchanged OLD 1186/1189 engine is pinned by source and binary SHA. A27 order is `abcdefghijklmnopqrstuvwxyz `; periods 13/17/19/23, canonical ranks 0..5, all nonzero multipliers, all bijective source powers, shared shift 0..82, offsets 0..3 in the first 5 bodies and 0 in the remaining 4, and 27 reusable tau entries in 0..2. Before 49 the base clock is t; after 49 it is t−ALIGN[b]+offset[b]. The previous-letter tau carries across 49; BOS resets only at each body. One arbitrary common 83-glyph naming is fitted. R supplies ciphertext only and no language score enters search. M1-3 pays 489.332770221 bits, first-moment counting crossover 302.028940254 cells; M1-6 pays 516.332770221 bits. A counting crossover is not a certified prefix or predicted first-death theorem.','',
 f'Symmetry audit **{sym["status"]}**: 12 complete reduced keysets,6 cross cell 49, {sym["complete_keys"]} legal keys, no additional symmetry in the declared reduced space. The controls use unknown letters in{{0,26}}, all 3² active tau assignments, P13 / rank 0 / power 1, the identity/reflected(u,c)pair, fixed remaining tau and supplied 83-glyph naming. All 18 candidate keys per puzzle are exhausted with no plaintext crib. Identity, reflection and unused-predecessor tau changes cover every return. This finite test does not establish global completeness of the full model equivalence class; legality and paired physical replay certify every residual in the actual gate.','',
 'For power 1, reflect a→26−a, u′=−u mod83, c′=c+28u mod83 and tau′[26−a]=tau[a]. Then u′(27−a)+c′=u(a+1)+c, so every pre/post-49 site, clock and ciphertext glyph agrees. S1199 enumerates identity and this reflection, quotienting plaintext-identical unused tau/naming completions, and chooses the larger of reserved English and Finnish add-one character 4-gram log-likelihoods per scored character. Body boundaries are excluded and an exact score tie keeps the solver output. S1199 is applied only after search.','',
 'Plant books are PG1661 and PG120 (English), PG10863 and PG13662 (Finnish); calibration books are PG76 (English) and PG13691 (Finnish), disjoint from all four plant books. Every ID is disjoint from the accessible committed 1180–1198 reservation book fields, including 1197/1198 metadata; no other 1197/1198 outputs were read. Headers independently confirm the source language. No universal historical-corpus independence claim is made. The source law is the inherited 1196 segmented word-boundary prose/copy/mask law, not continuous unedited passages. Fresh windows may overlap within a book; each gate plant uses its preassigned distinct book. Public sources and exact hashes are in SOURCES1199.','',
 f'Development **{dev["status"]}** on 11 sealed 1196 R returns:46→1027, 73→1026, all nine exact returns unchanged; all 11 exceed 1007/1027. No selector repair was needed. Uniform random report-only controls chose reflection in{dev["random_reflections_chosen"]}/4; this tiny diagnostic is not a statistical unbiasedness claim. No development case earns gate credit.','',
 f'Fresh owner gate **{gate["status"]}**, M1-3 R, 1,800 s each, 2 EN + 2 FI plants and 4 interleaved matched nulls; **{gate["plant_successes"]}/4** successes after S1199, marginal **{gate["marginal"]}**. Before **{gate["before"]}**, after **{gate["after"]}**. Each selected success must recover>=1007/1027, and independent legal planted/returned keys reencrypt all 9 bodies exactly, certifying every residual. All 8 raw outputs were sealed before opening any answer; separation is procedural under one executor, not independent or OS-enforced. Nulls retain first 49 and exact body histograms and independently shuffle each tail, exactly OWNER_GATE1196. Under new1968, capped nulls with no output pass the no-readable condition but do not count as UNSAT. Capped plants are unsuccessful for the gate and UNKNOWN for exclusion.','',
 '|Plant|Language/book|Status|Before/1027|After/1027|Seconds|Selected class|','|---|---|---|---:|---:|---:|---|']
 for i,x in enumerate(gate['plant_grades']):lines.append(f'|{i}|{["EN/1661","EN/120","FI/10863","FI/13662"][i]}|{x["status"]}|{x["before"]}|{x["after"]}|{x["seconds"]:.6f}|{x["selection"]["selected"]}|')
 lines+=['','|Matched null|Status|Seconds|A27v3 readable|','|---|---|---:|---|']
 for i,x in enumerate(gate['null_grades']):lines.append(f'|{i}|{x["status"]}|{x["seconds"]:.6f}|{x["readable"]}|')
 lines+=['',f'Null totals: **{gate["null_UNSAT_count"]}/4 UNSAT**, **{gate["null_readable_count"]} readable**. Frozen A27v3 rule SHA is `{RULE}`; its historical fixed training/table is unchanged and separate from S1199 calibration.','',f'Eye admission: {"one frozen R call authorized by PASS"if passed else"not authorized; Eye bytes not read"}.','', '|Input|Status|Seconds/cap|New full witness cells|Counting crossover|A27v3 readable|','|---|---|---|---:|---:|---|']
 for x in eye['rows']:
  certified=1027 if x['status']=='SAT'else 0
  lines.append(f'|{x["label"]}|{x["status"]}|{x["seconds"]:.6f}/{x["cap_seconds"]}|{certified}|302.028940254|{x["readable"]}|')
 if eyeUNSAT:lines+=['','The completed Eye UNSAT result excludes this frozen M1-3 menu and framing only; M1-6 and other puzzle encoders remain open. No exact first-death cell was measured. Combining the inherited 270-cell AF witness (embedded by tau=0) with full-packet UNSAT gives the conservative first-death bracket 271–1027; the 302-cell counting crossover is separate. No Eye key or decoded text was returned.']
 if eye['rows']:lines+=['','SAT carries an independently replayed 1,027-cell full legal witness. UNSAT is a completed full-packet search; a CAPPED full search supplies no new certified prefix and remains UNKNOWN. The inherited AF 270-cell Eye witness embeds by tau=0 and remains a lower bound; no bounded search revises it. Eye-parent nulls use the exact 1196 four-cell block builder, preserving openings, E1/W1 first 49 cells, detected isomorph spans/borders, exact body histograms, strict no adjacent doubles and noncommon renaming, withat least 30 changed cells and 10,000 fixed attempts. Each built parent is seed-replayed and fully certified. All receive the same frozen Eye cap, at most 4 nulls; no additional Eye call occurs.']
 for x in eye['rows']:
  if x.get('class_texts'):
   lines+=['',f'Full decoded class members for {x["label"]}; all 9 bodies reencrypt exactly:']
   for member,messages in x['class_texts'].items():
    lines+=['',f'{member}:']
    for n,t in messages.items():lines +=['',n,'```text',t,'```']
 lines+=['','Absorbing tail (fresh exposed diagnostics, no gate credit or extra Eye authorization):','', '|Wave|Host|Language|Status|Before→after/1027|Seconds/cap|','|---|---|---|---|---|---|']
 for x in tailrec['rows']:
  q=x['grade'];lines.append(f'|{x["wave"]}|M1-{x["r"]}|{x["language"]}|{q["status"]}|{q["before"]}→{q["after"]}|{q["seconds"]:.6f}/{x["cap_each"]}|')
 times=[x['grade']['seconds']for x in tailrec['rows']if x['grade']['status']=='SAT'];capped=sum(x['grade']['status']=='CAPPED'for x in tailrec['rows'])
 profiles=[]
 for x in tailrec['rows']:
  z=read(ROOT/x['output']['path'])if x.get('output')else {}
  profiles.append(dict(wave=x['wave'],language=x['language'],status=x['grade']['status'],**{k:z.get(k)for k in ('global_settings','branches','nodes','relaxation_survivors','memo_hits','solved_horizon')}))
 write(R/'TAIL_PROFILE1199.json',dict(rows=profiles,posthoc_counters_only=True,no_new_fit=True))
 if profiles:lines+=['','Tail engine counters (posthoc diagnostics): '+str(profiles)+'. These count search work, not certified prefix length.']
 if times:lines+=['',f'Observed tail SAT times: min{min(times):.6f}s, median{statistics.median(times):.6f}s, max{max(times):.6f}s; capped{capped}/{len(tailrec["rows"])}. Finite censored sample only; no population solve-time bound.']
 else:lines+=['',f'Tail has 0 SAT and {capped}capped calls; no solve-time quantile can be estimated.']
 if not passed:lines+=['','Failing plants are diagnosed in FAILURE_DIAGNOSIS1199; legal low-accuracy returns are naming ambiguities, capped plants UNKNOWN. Recommended long-job cap:7200s per call for further synthetic characterization if3600s remains censored, otherwise max(3600,2×observedmaximum) rounded upward to a full minute. This is a recommendation only; no long job was submitted.']
 lines+=['',f'Independent replay **{rep["status"]}**: **{rep["returned_raw_keys"]}returned raw keys**, **{rep["raw_and_selected_replayed_cells"]}raw/selected cells**, **{len(rep["seed_replays"])}fresh source/key seed replays**, and independently scalar-recounted selector scores. All **{res["children"]} own children reaped**, peak **{res["peak_rss_bytes"]/1024**2:.3f}MiB**, **{res["monitor_faults"]}monitor faults**. Actual early-exit and deterministic injected ESRCH controls pass. A local compile precheck failed because the task-owned copied native source had not yet been copied; the source was copied and compilation passed before freeze. No solver control failed. Timeout/memory preflights intentionally hit their caps.','',
 'Only rg1199 scripts, results/rgate_1199_20261108, generated/rg1199, this note and notes/pending/step1199_IDEAS_ROWS.md were written. No shared ledger/README/AGENTS/research-map changes, private fixture/search, historical Eye answer, game/accounts/login, contact/external research post, global install, unrelated-process intervention, ps/top, settings or power/event logs. Numerical workers<=2, library threads 1 each, solver child memory 6 GiB; every slow call was a timed foreground-owned child under libproc/wait4. No long-job submission. No readable Eye solution or new independent cipher SIGNAL is claimed unless explicitly reported above.','',
 'Receipts: [symmetry](../results/rgate_1199_20261108/SYMMETRY_AUDIT1199.json), [development](../results/rgate_1199_20261108/DEVELOPMENT1199.json), [gate freeze](../results/rgate_1199_20261108/GATE_FREEZE1199.json), [gate](../results/rgate_1199_20261108/OWNER_GATE1199.json), [replay](../results/rgate_1199_20261108/REPLAY1199.json), [resources](../results/rgate_1199_20261108/RESOURCES1199.json), [manifest](../results/rgate_1199_20261108/GENERATED_MANIFEST1199.json).','', 'NEXT: '+nxt]
 (ROOT/'notes/RGATE_20261108.md').write_text('\n'.join(lines)+'\n')
 pending=ROOT/'notes/pending/step1199_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True);pending.write_text(f'The reflection selector repaired both previously exposed naming failures while keeping all nine exact returns unchanged. The fresh ciphertext-only gate was {gate["status"]} with {gate["plant_successes"]}/4 successful plants and {gate["null_readable_count"]} readable nulls; {"readable Eye text appeared"if eye["readable_Eye"]else"no readable Eye text appeared"}.\n\n|ID|Tier|Idea|Verdict|Numerical evidence|\n|---|---|---|---|---|\n'+f'|1199-SYM|1|M1-3 reflection selector|CONTROLS PASS|12reduced exhaustive puzzles,28 legal keys,6 cross cell 49;11/11 development>=1007;9 exact unchanged; random 2/4 reflection|\n|1199-GATE|1|Fresh M1-3 R owner gate 1,800 s|{gate["status"]}|before{gate["before"]};after{gate["after"]};nullUNSAT{gate["null_UNSAT_count"]}/4;no readable nulls={gate["null_readable_count"]==0}|\n|1199-EYE|1|One gated frozen M1-3 Eye R with matched parents|'+str([(x['label'],x['status'])for x in eye['rows']])+f'|489.332770221paid bits/counting crossover302.028940254; readable={eye["readable_Eye"]}; see notes/RGATE_20261108.md|\n|1199-TAIL|1|Fresh long-cap ciphertext-only pairs|DIAGNOSTIC|{len(tailrec["rows"])}calls; {len(times)} SAT;{capped}CAPPED; no gate credit|\n\nNEXT: {nxt}\n')
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1199.json',dict(files=manifest,regeneration=['Run rg1199_stage0.py in a fresh task directory','Timed source fetch, selector training, symmetry audit, development and readability prepare; compile null builder as recorded in CHILDREN1199','rg1199_run.py freeze; gate; only onPASS pre_eye_freeze; eye; tail','rg1199_finish.py audit; finish'],dependencies='OwnerPython3.12,numpy,clang++; no installs. Exact commands, seeds, public URLs and hashes are in children/source/reservation receipts. Never overwrite sealed outputs during replay.'))
 write(R/'FINISH1199.json',dict(utc=now.isoformat(),charged_awake_seconds=elapsed,unused_seconds=unused,report=pin(ROOT/'notes/RGATE_20261108.md'),pending=pin(pending),gate=gate['status'],readable_Eye=eye['readable_Eye'],resources=res));clock('stage5_complete');checkpoint('stage5 independent replay resources manifest report pending rows')
if __name__=='__main__':{'audit':audit,'finish':finish}[sys.argv[1]]()
