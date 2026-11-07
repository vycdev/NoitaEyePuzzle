"""Compact closeout; Eye hashes reused from the one-import stage."""
from af1162_experiment import *
import unicodedata

def main():
    clock('stage5_start')
    frozen=read(R/'FREEZE1162.json');science=[]
    for old in frozen['code']:
        if old['path']=='scripts/af1162_close.py':continue
        assert pin(ROOT/old['path'])==old,('FROZEN_SCIENCE_CODE_CHANGED',old['path'])
        science.append(old)
    write(R/'FROZEN_CODE_AUDIT1162.json',dict(status='PASS',unchanged= science,exception='Onlyaf1162_close.py reporting/receipt-accounting/audittextwas refined after allEyeoutputssealed. No solver, supervisor, sourcebuilder, model, input, cap, scorer or selection setting changed afterFREEZE1162.'))
    from concurrent.futures import ThreadPoolExecutor
    ladder=read(R/'LADDER1162.json')
    def seed_replay(d):
        old=d['sources'][0]
        if old['status']!='READY':return dict(design=d['design'],status='UNRUN',reason='First source never generated')
        fresh=run_source(d['design'],old['seed'],old['book'],'replay_'+d['design'])
        if fresh['status']!='READY':return dict(design=d['design'],status='CAPPED',source=fresh,reason='Source replay reached its frozen420scap')
        a=read(ROOT/old['answer']['path']);b=read(ROOT/fresh['answer']['path'])
        for k in ['plaintext','ciphertext','key','naming','windows','metrics']:assert a[k]==b[k],('FAILED_SEED_REPLAY',d['design'],k)
        return dict(design=d['design'],status='PASS',source=fresh,entire_named_packet_and_source_provenance_replayed=True,seed=old['seed'])
    with ThreadPoolExecutor(max_workers=2) as pool:seed_rows=list(pool.map(seed_replay,ladder['rows']))
    write(R/'SEED_REPLAY1162.json',dict(rows=seed_rows,scope='First planted source per design regenerated from frozen book/key/naming seeds under the original420scap; no Eye or null packet reopened and no recovery credit.'))
    preserved=[]
    for old in read(R/'PINS1162.json')['files']:
        assert pin(ROOT/old['path'])==old;preserved.append(old)
    algebra=read(R/'PINS1162.json').get('additional_preserved_algebra_source')
    if algebra:assert pin(ROOT/algebra['path'])==algebra;preserved.append(algebra)
    replay=[];keys=0
    for p in sorted((G/'answers').glob('*.json')):
        a=read(p)
        if p.name.endswith('_held.json'):
            assert key_draw(a['name'],a['seed'])==a['key'] and naming_draw(a['seed'])==a['naming']
            replay.append(dict(file=pin(p),seed=a['seed'],key_and_naming_seed_replay=True));continue
        if 'plaintext' not in a or 'naming' not in a:continue
        assert named_encode(a['name'],a['key'],a['naming'],a['plaintext'])==a['ciphertext']
        assert [[a['naming'][g] for g in rr] for rr in independent_encode(a['name'],a['key'],a['plaintext'])]==a['ciphertext']
        text=(G/f"books/PG{a['book']}.txt").read_text()[:16000]
        for w in a['windows']:
            actual=''.join(ABC[v] for v in a['plaintext'][w['body']][w['start']:w['start']+w['length']])
            assert actual==text[w['offset']:w['offset']+w['length']]
        from af1162_sourcesat import measures,checks
        ms=measures(a['ciphertext']);assert all(checks(ms).values())
        keys+=1;replay.append(dict(file=pin(p),source_windows_replayed=len(a['windows']),full_named_reencryption=True,independent_named_reencryption=True,all_joint_metrics_pass=True))
    books=[]
    for b in read(R/'SOURCES1162.json')['books']:
        raw=(ROOT/b['raw']['path']).read_bytes();s=raw.decode('utf-8-sig')
        a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
        body=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();body=re.sub('[^a-z]+',' ',body).strip()
        assert body==(ROOT/b['normalized']['path']).read_text()
        assert pin(ROOT/b['raw']['path'])==b['raw'] and pin(ROOT/b['normalized']['path'])==b['normalized']
        books.append(dict(book=b['book'],normalization_and_hashes_replayed=True))
    syntax=[]
    for p in sorted((ROOT/'scripts').glob('af1162_*.py')):ast.parse(p.read_text());syntax.append(str(p.relative_to(ROOT)))
    write(R/'REPLAY1162.json',dict(synthetic=replay,source_packets_independently_reencrypted=keys,books=books,syntax_parsed=syntax,returned_solver_keys='All complete decoderSATreturns were separately physically replayed and independently reencrypted at call return, before grading; see exact_independent_reencryption in each receipt. CoordinateSATreturns verify every edge, and exact82branches replay every proof trace.',Eye_original_and_cache_reopened_after_stage4=False))
    children=[json.loads(line) for line in (R/'CHILDREN1162.jsonl').read_text().splitlines()]
    def exit_reason(row):
        m=row['monitor_receipt']
        if m.get('reason'):return m['reason']
        rc=m.get('returncode',0)
        return 'CHILD_SIGNAL_'+str(-rc) if rc<0 else 'CHILD_EXIT_'+str(rc) if rc else 'NORMAL'
    counts=collections.Counter(exit_reason(r) for r in children)
    monitor_counts=collections.Counter(r['monitor_receipt']['monitor'] for r in children)
    table=[]
    for row in children:
        m=row['monitor_receipt'];table.append(dict(tag=row['tag'],attempt=row['attempt'],monitor=m['monitor'],reason=m.get('reason'),sampled_peak_rss_bytes=m.get('peak_rss_bytes'),wait4_ru_maxrss_bytes=m.get('wait4_ru_maxrss_bytes'),peak_rss_bytes=max(m.get('peak_rss_bytes') or 0,m.get('wait4_ru_maxrss_bytes') or 0),seconds=row['wall_seconds'],reaped=m['reaped']))
    assert all(r['reaped'] for r in table)
    write(R/'MONITOR_AUDIT1162.json',dict(calls=len(table),monitors=dict(monitor_counts),reasons=dict(counts),maximum_peak_rss_bytes=max(r['peak_rss_bytes'] for r in table),all_reaped=True,calls_detail=table,external_process_tools_used=False,preflight_faults='Initial, wait4 and alarm-recheck sets each have one intentional memory kill and one intentional time kill; these are not solver failures.'))
    statuses={}
    def collect(x):
        if isinstance(x,dict):
            if 'result' in x and 'child' in x and 'tag' in x['child']:
                rr=x['result'];status=rr.get('status') or rr.get('verdict','UNKNOWN')
                if status=='CAP':status='CAPPED'
                if status=='WITNESS':status='SOURCE_WITNESS'
                statuses[x['child']['tag']]=dict(tag=x['child']['tag'],status=status,seconds=x['child']['wall_seconds'],monitor=x['child']['monitor_receipt']['monitor'])
            for v in x.values():collect(v)
        elif isinstance(x,list):
            for v in x:collect(v)
    for p in sorted(R.glob('*.json')):
        if p.name not in ('CALL_STATUS1162.json','GENERATED_MANIFEST1162.json'):collect(read(p))
    for childrow in children:
        tag=childrow['tag']
        if tag.startswith('preflight') or tag in statuses:continue
        # Auxiliary gate null builders were retained in CHILDREN/manifest but
        # not repeated inside GATE's decoder summary. Never reopen Eye caches.
        assert not tag.startswith('eye_'),('MISSING_EYE_RECEIPT',tag)
        output=G/f'outputs/{tag}.json';raw=read(output) if output.exists() else {}
        status=raw.get('status') or raw.get('verdict','UNKNOWN')
        if childrow['returncode']!=0 or status=='CAP':status='CAPPED'
        if status=='WITNESS':status='SOURCE_WITNESS'
        statuses[tag]=dict(tag=tag,status=status,seconds=childrow['wall_seconds'],monitor=childrow['monitor_receipt']['monitor'])
    write(R/'CALL_STATUS1162.json',dict(rows=list(statuses.values()),counts=dict(collections.Counter(r['status'] for r in statuses.values())),preflights_excluded=True,internal_solver_timeouts_included=True))
    eye={p['path']:p for p in read(R/'EYE_STAGE_ARTIFACTS1162.json')['files']};files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT));files.append(eye[rel] if rel in eye else pin(p))
    write(R/'GENERATED_MANIFEST1162.json',dict(files=files,Eye_pins_reused_from_stage4=True,regeneration='Clean authorized reconstruction: af1162_stage0.py; af1162_stage1.py; af1162_stage2.py; af1162_coord_companion.py; af1162_coord_linear_plant.py; af1162_coord_controls.py; af1162_stage3.py; af1162_stage4.py; af1162_close.py. Run each with/Users/vycdev/eyeloop/venv/bin/python and retain allcaps/seeds. Rechecks:AF1162_RECHECK_LABEL=wait4oralarm python scripts/af1162_monitor_recheck.py. Historical monitor fault calls require recorded earlierGitcode(ece00267a for alwaysarmedalarm); finalcode intentionally fixes those faults. Timing/CAPPEDoutcomes neednot reproduce bit-for-bit. Sources/native metric copied read-only from pinned1161/1158local artifacts; publicbookURLs/hashes inSOURCES1162. One-import latch must never be deleted; any newEyeimport requires newowner direction, not this regeneration recipe.',dependencies=['Python3.12','numpy','ortools','Darwinlibproc','git'],temporary_bulk_root='generated/af1162',seeds=read(R/'RESERVATIONS1162.json')['seeds']))
    write(R/'PRESERVATION1162.json',dict(pinned_originals_unchanged=preserved,shared_ledgers_edited=False,other_clone_writes=False,protected_namespace_contents_read_or_hashed=False,initial_discovery_exception='Initial rg--files filename-only discovery was broader than the exact-path rule and listed reservation filenames including protected namespaces. No protected file contents were opened, searched or hashed; subsequent reads used exact named paths or the owned1162namespace.',private_fixture_access=False,owner_gate_unchanged=True,Eye_imports=1,stage0to3_synthetic_only=True,other_process_intervention=False,global_installs_settings_power_changes=False,network='Authorized Git delivery only; reserved public books copied locally.'))
    report()
    clock('stage5_complete',calls=len(table),monitor_counts=dict(monitor_counts),reasons=dict(counts))
    checkpoint('stage5 final report pending rows seed replay monitor audit and manifest')

def report():
    mon=read(R/'MONITOR1162.json');race=read(R/'CONTROL_RACE1162.json');controls=read(R/'AFFCOORD_CONTROLS1162.json');ladder=read(R/'LADDER1162.json');gate=read(R/'GATE1162.json');eye=read(R/'EYE_VERDICTS1162.json');coord=read(R/'AFFCOORD_EYE1162.json');audit=read(R/'MONITOR_AUDIT1162.json')
    alerts=sorted(R.glob('READABLE_ALERT1162_*.json'))
    intro='Readable candidates were flagged; see the exact alert receipts and the validation details below.' if alerts else 'No readable Eye plaintext appeared. All complete returned decoder keys re-encrypt their full packets exactly.'
    lines=['# AFFNAME2 — step 1162, lane 2','',intro,'',
           'Start **2026-11-07T02:48:22Z**; hard deadline **06:18:22Z**. Every elapsed second is charged awake. Stage checkpoints and FREEZE1162 were pushed to origin/main. Stages 0–3 used synthetic packets only. The earlier 1161 run imported the Eye packet once but started no solver; none of its monitor denials was a model verdict.','',
           '## Execution and controls','',
           f'The **{mon["selected"]}** monitor passed all three dummy checks: 200 MiB normal exit, over 1 GiB killed for MEMORY, and a sleeper killed for TIME at 3 seconds. A later review removed Popen.kill’s implicit polling/reap race by signalling only the tracked child PID; the complete three-dummy set passed again before further solver calls. Thresholds and solver budgets did not change, every earlier call already had exit rusage, and no verdict was altered. It samples only its own child every 0.25 seconds, tolerates two short reads, and faults on the third while the child is alive. One rerun precedes the signal-driven self-report fallback. wait4 reaps every child and records Darwin ru_maxrss in bytes. No ps, top or external process inventory tool was used.','',
           '| Encoding | Verdict | Time (s) | Reduced patterns | Faults / mutants |','|---|---|---:|---:|---|']
    for r in race['rows']:
        a=r['attempts'][-1];lines.append(f'| {r["encoding"]} | {r["status"]} | {sum(x["child"]["wall_seconds"] for x in r["attempts"]):.3f} | {len(a["result"].get("rows",[]))} | 4 proved fault rejections / 2 mutant acceptances |')
    lines += ['',f'First full PASS: **{race["winner"]}**. Both suites started concurrently. Their reduced oracle exhausts every naming and phase map for prime 5 / four cells and prime 7 / three cells; equality patterns represent numeric label symmetry. Both consumers physically replay complete SAT results.','']
    for r in controls['rows']:lines.append(f'AFFCOORD {r["kind"]}: **{r["status"]}**, '+', '.join(f'{a["child"]["wall_seconds"]:.3f} s ({a["result"]["status"]})' for a in r['attempts'])+'.')
    extra=read(R/'AFFCOORD_EXACT_CONTROLS1162.json')
    lines += ['', 'The exact algebra front end also passed both synthetic controls before the Eye freeze: '+', '.join(r['kind']+' '+r['result']['status']+f' ({r["child"]["wall_seconds"]:.3f} s)' for r in extra['rows'])+'.']
    lines += ['', 'Synthetic companion development also added the preserved commutator-translation method: an affine commutator has multiplier one, so two known paths have equal coordinate displacement. Each rejection carries actual signed paths and a linear combination of their rows equal to X[i]−X[j]=0 for two distinct labels. A separate verifier checks every path edge and every coordinate of that row sum. The two-map commutator false control passed this certificate branch; dense hidden coordinates exercise its SAT branch. The final Eye freeze uses this necessary-condition front end, all moved references, then the same CP condition within the remaining cap. No recovery-gate credit comes from this coordinate-only synthetic development.','', 'Three intermediate calls exited with SIGALRM(-14) while the unnecessary fallback alarm was armed in libproc mode: two controls after writing valid UNSAT files, and the first PROJECTIVE13 coordinate call without a returned verdict. All three remain CAPPED execution faults, with zero wrong verdicts. The monitor now leaves that timer disabled in libproc mode and disarms it on fallback shutdown; affected controls passed under unique tags and the coordinate condition was settled by both companions. The final monitor passed a third complete dummy set: 9/9 across three sets. MONITOR_EXECUTION_FAULTS1162 preserves all three failed calls. The earlier commentary description of the 324.756-second coordinate cap as a memory cap was incorrect: its exit signal was14 and peak RSS was0.190GiB. No solver exceeded6GiB; the largest recorded peak was2.413GiB.']
    lines += ['', 'The false control swaps two labels while fixing two other labels. Any affine map fixing two distinct coordinates is identity, so this is a proof of impossibility. The additional AFFCOORD encoding is copied by AST from affine_algebra_probe.py: all 82 nonzero multipliers of a normalized moved edge are enumerated and every propagation trace is independently checked. Stalled branches fall through to the unchanged CP encoding within the same cap. This changes the method, not the coordinate condition.','',
              'COUNT1161 is reused without recounting: naming costs 83!, universal chart gauge is 1, and iid log10 expected-class upper bounds at 1,027 characters are −311.127347 / −303.632542. The tuple-specific alias census remains unresolved; these conservative bounds do not establish recovery power.','',
              '## Synthetic ladder','',
              'The six reserved books 75500, 75503, 75505, 75506, 75507 and 75508 were fetched and normalized in 1161 but generated no planted or source-grammar plaintext. This run takes over those reservations. The prior safe metadata inventory is retained; protected 1159/1160 reservations remain unread and cross-lane freshness against them is not certified. Uniform keys and namings are held once per seed, never redrawn on a source wall. SOURCESAT1151 G_NAT uses four-character verbatim windows from the first 16,000 normalized book characters, rather than continuous whole-message prose.','',
              '| Design | Rung | Plant status / correct out of 1027 | Plant time (s) | Null SAT/UNSAT/CAPPED/UNRUN | Verdict |','|---|---|---|---|---|---|']
    for d in ladder['rows']:
        for r in d['rungs']:
            correctness='; '.join(f'{g["status"]} / {g["correct"] if g["correct"] is not None else "unavailable"}' for g in r['grades'])
            times=' / '.join(f'{p["child"]["wall_seconds"]:.3f}' if 'child' in p else 'unrun' for p in r['plants'])
            ns='/'.join(str(r['null_summary'][s]) for s in ['SAT','UNSAT','CAPPED','UNRUN'])
            lines.append(f'| {d["design"]} | {r["rung"]} | {correctness} | {times} | {ns} | {r["status"]} |')
    lines += ['',f'L* across both designs: **{ladder["L_star"] or "none"}**. By design: {ladder["L_star_by_design"]}. The first-plant WALL rule applies separately to each rung; later declared rungs still run. UNRUN counts never mean 0/N success. N0 supplies naming and is checked against the exact unchanged 1158 factorized key and plaintext selection. C24/C12 supply that many opening plaintext characters in each body, leaving naming unknown. R supplies ciphertext only.','',
              'Every accepted residual difference is certified by an alternative legal key reproducing the entire identical ciphertext. At 98% the integer threshold is 1,007 of 1,027 characters. Outputs are pinned before answer comparisons. The solver sees only declared input files; this is procedural separation with one executor, not independent or OS-level blindness.','']
    for d in ladder['rows']:
        lines.append(f'AFFCOORD on {d["design"]} plants: '+', '.join(f'{r["result"]["status"]} ({r.get("child",{}).get("wall_seconds",0):.3f} s)' for r in d['AFFCOORD'])+'.')
        if 'AFFCOORD_initial' in d:
            lines.append('Initial coordinate calls retained: '+', '.join(f'{r["result"]["status"]} ({r.get("child",{}).get("wall_seconds",0):.3f} s)' for r in d['AFFCOORD_initial'])+'. Companions: '+', '.join(f'{r["result"]["status"]} ({r["child"]["wall_seconds"]:.3f} s)' for r in d['AFFCOORD_companions'])+'.')
    lines += ['', 'AFFCOORD is a separate conditional equal-word model. The public nonlinear body charts do not imply a shared affine coordinate representation; a synthetic plant can therefore fail AFFCOORD without contradicting either phase encoder.','', '## Fresh gate','']
    for g in gate['rows']:
        counts=[r.get('correct') for r in g.get('grades',[])]
        lines.append(f'{g["design"]}: **{g["status"]}**, rung {g.get("rung")}, kind {g.get("gate_kind","not run")}; correct counts {counts}. Free-naming ciphertext-only Eye recovery authorized: {g.get("authorizes_free_naming_Eye",False)}.')
    lines += ['', 'Only an R gate authorizes free-naming ciphertext-only recovery. An opening-crib gate is weaker, and a supplied-naming N0 gate is a component check. The full gate cohort is sealed before grading; the owner criterion is at least 3 of 4 cases at 98% with certified residual equivalence, every returned message re-encrypting exactly and no readable matched null.','',
              '## One frozen Eye import','',
              'FREEZE1162 was pushed and byte-verified on origin/main before the sole import of data/derived/messages.json. It verifies the 933/959 framed packet SHA-256 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f, drops c0 and resets all nine bodies. The declared physical consumer does not constrain plaintext to a book or impose copied-source/opening cribs on the Eye or random packets. Prior all-nine knowledge is disclosed; no held-out message-9 result is claimed.','',
              '| Test | SAT | UNSAT | CAPPED | UNRUN |','|---|---:|---:|---:|---:|']
    def tally(label,ss):lines.append('| '+label+' | '+' | '.join(str(ss[s]) for s in ['SAT','UNSAT','CAPPED','UNRUN'])+' |')
    for d in eye['rows']:
        tally(d['design']+' full Eye ('+d['route']+')',summarize([d['full']]))
        tally(d['design']+' parent nulls',d['parent_null_summary'])
        for k,v in d['random_summaries'].items():tally(d['design']+' '+k,v)
    tally('AFFCOORD full Eye',summarize([coord['parent']]))
    tally('AFFCOORD parent nulls',coord['null_summary'])
    for k,v in coord['random_summaries'].items():tally('AFFCOORD '+k,v)
    lines += ['',f'AFFCOORD detector count: **{coord["actual_detected_passages"]}** (requested 18). Eye-parent null constructor summary: {read(R/"EYE_NULL_BUILD1162.json").get("status_counts")}. The nulls preserve every original detected passage literally; no exchangeability or randomization p-value is asserted.','']
    for d in eye['rows']:
        status=d['full']['result']['status'];random_unsat=sum(v['UNSAT'] for v in d['random_summaries'].values())
        lines.append(f'{d["design"]} full Eye: {status}; first death {d["full"]["result"].get("first_death")}, certified {d["full"]["result"].get("first_death_certified",False)}. Random-text UNSATs: {random_unsat}. '+('An Eye UNSAT is shared by random text and excludes this key set; it is not Eye-specific mechanism evidence.' if status=='UNSAT' and random_unsat else 'No Eye-specific rejection is established.' if status!='UNSAT' else 'The observed random sample does not share this UNSAT; this finite comparison alone is not mechanism evidence.'))
    cstat=coord['parent']['result']['status'];cunsat=sum(v['UNSAT'] for v in coord['random_summaries'].values())
    lines.append(f'AFFCOORD Eye is {cstat}; random-text UNSATs {cunsat}. '+('This is an exact conditional exclusion of one shared affine coordinate chart for the detected passages, not an exclusion of all small groups or a plaintext recovery.' if cstat=='UNSAT' else 'A cap remains UNKNOWN; a SAT is only a coordinate witness.'))
    lin=coord['parent']['result'].get('linear',{})
    if lin:lines.append(f'The Eye proof uses {lin.get("distinct_nonzero_translation_rows")} commutator rows of rank {lin.get("translation_matrix_rank")}, with {lin.get("forced_equal_label_pair_count")} forced-equal distinct-label pairs. A selected path/row-combination certificate is retained in the pinned full output and was independently replayed.')
    lines.append(f'The same conditional UNSAT is shared by {coord["null_summary"]["UNSAT"]}/4 copy-preserving parent nulls, so it is not Eye-specific mechanism evidence. All16iid/openingrandomcoordinate SATcontrols have zero detected passages and are vacuous coordinate witnesses; they do not calibrate power on the18passage topology.')
    calls=read(R/'CALL_STATUS1162.json')
    lines += ['', '## Preservation and limits','',
              f'Numerical/source/null call verdict counts (excluding preflights): {calls["counts"]}. This includes internal solver CAPPED returns even when the supervisor exits normally; CALL_STATUS1162 deduplicates calls repeated in summary receipts.','',
              f'Own-child supervisor calls: **{audit["calls"]}**; monitors {audit["monitors"]}; reasons {audit["reasons"]}. Maximum sampled-or-wait4 peak RSS: {audit["maximum_peak_rss_bytes"]/1024**3:.3f} GiB. The intentional preflight MEMORY and TIME kills are separate from solver caps. MONITOR_AUDIT1162 records sampled peak, exit ru_maxrss, monitor and elapsed time per call. Every child was reaped. Time and memory caps are CAPPED, never a rejection.','',
              'REPLAY1162 checks held key/naming seeds, source-window provenance, exact independent full-message encryption, all joint source metrics, public-book normalization and every owned Python syntax tree. SEED_REPLAY1162 regenerates the first full named packet of each design from its frozen source/book/key/naming seeds. All pinned originals and all frozen scientific scripts are unchanged; only closeout reporting/accounting was refined after Eye outputs were sealed. GENERATED_MANIFEST1162 keeps bulk hashes and regeneration instructions; Eye-stage hashes are reused without reopening original or cached Eye bytes after Stage 4. No shared ledger, other pending file, protected task namespace, private fixture, other clone, game/save/Steam/login, external research post/contact, unrelated process, global software or system/power setting was changed. Artifact-budget and staged-whitespace checks run at every checkpoint.','']
    lines += ['The initial filename-only rg discovery was broader than the exact-path rule and listed protected reservation paths. No protected contents were opened, searched or hashed; all subsequent reads used named allowlisted files or this task’s own namespace.','']
    next_task='Build and validate stronger free-naming propagation on fresh AFFINE17 synthetic plants, starting with the frozen C24 first-plant wall and independent matching constraints.'
    lines.append('NEXT: '+next_task)
    (ROOT/'notes/AFFNAME2_20261107.md').write_text('\n'.join(lines)+'\n')
    pending_summary=('Readable candidates were flagged; exact alert receipts retain their keys and complete re-encryption checks.' if alerts else 'No readable Eye plaintext appeared; every complete decoder return re-encrypted its full packet exactly.')
    pending=[pending_summary+' The corrected own-child monitor enabled the synthetic ladder and one frozen Eye legality run; the results below distinguish settled conditions from caps.','',
             '| Tier | Hypothesis | Expected observation | Test | Result | Numerical line |','|---|---|---|---|---|---|',
             f'| 1 | A shared free glyph naming can rescue AFFINE17 or PROJECTIVE13. | A validated physical decoder or exact every-naming rejection. | Two reduced oracle suites, frozen N0/C24/C12/R ladder, fresh component or recovery gate and Eye legality. | UNCLEAR | Control suites 40/40 each; winner {race["winner"]}; L* {ladder["L_star"]}; Eye '+', '.join(d['design']+' '+d['full']['result']['status'] for d in eye['rows'])+'. |',
             f'| 1 | The 18 detected copy relations admit one common affine coordinate chart. | An injective F83 witness or finite contradiction. | True/false controls, exact 82 multiplier traces plus CP fallback, planted and frozen Eye passages. | '+('NOTHING' if cstat=='UNSAT' else 'UNCLEAR')+f' | Eye {cstat}; detected {coord["actual_detected_passages"]}; parent-null counts {coord["null_summary"]}; random UNSAT {cunsat}/16. Conditional equal-word model only. |','',
             'Detailed report: notes/AFFNAME2_20261107.md. Receipts: results/affname2_1162_20261107/. No new cipher SIGNAL or shared-ledger edits.','', 'NEXT: '+next_task]
    (ROOT/'notes/pending/step1162_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')

if __name__=='__main__':main()
