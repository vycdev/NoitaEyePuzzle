"""Compact portfolio receipts, preserved seals, shared ledger and closeout."""
from pf1360_common import *
from pf1360_portfolio import verify_freeze

def remaining():
    """Serial supervision only; use the already-pinned wave implementation."""
    from pf1360_portfolio import wave
    while read(R/'STATE.json')['verdict']=='UNDECIDED':
        if clock('supervisor_before_wave')+1200>12900:break
        wave()
    handoff();audit()
    checkpoint('Stage 2 complete or timed close and continuation ready',extras=['scripts/pf1360_portfolio.py','scripts/pf1360_finish.py'])
    print(json.dumps(dict(event='portfolio_finished',state=read(R/'STATE.json'),stage3=read(R/'STAGE3.json'))),flush=True)

def handoff():
    clock('stage3_handoff_before');f=read(R/'FREEZE.json');state=read(R/'STATE.json');unresolved=[r for r in f['cases'] if 'answer' in r and r['tag'] not in state['accepted']]
    can_pass=len(state['grades'])+len(unresolved)>=3 and all(r['pass_rule'] for r in state['grades'].values()) and not any(r['accepted'] for r in state['null_results'])
    needed=state['verdict']=='UNDECIDED' and len(state['accepted'])<3 and can_pass
    if needed:
        assert len(state['null_results'])==3,'FINISH_THE_THREE_FROZEN_NULL_CALLS'
        rows=[]
        for row in unresolved:
            count=state['counts'][row['tag']]
            assert pin(ROOT/row['answer']['path'])==row['answer']
            rows.append(dict(**row,completed_restarts=count,next_restart=count+1,next_seeds=f['seeds'][row['tag']][count:],total_restart_cap=30,remaining_restart_cap=30-count))
        dump('LONGJOB_HANDOFF',dict(status='READY_FOR_LANE3_REQUEST_NOT_LAUNCHED',utc=utc(),step=1360,workers=2,threads_each=1,seconds_per_restart=1200,solver='unchanged1298',freeze=pin(R/'FREEZE.json'),rule_source=f['accept_rule_source'],portfolio_source=f['portfolio_source'],solver_pins=f['pins'],threshold=f['threshold'],allocation='Persistent round-robin over unresolved plants; remove on frozen input-only acceptance; no new null calls (exactly3 completed); endpoint only; seal+commit before accepted-answer evaluation.',cases=rows,already_accepted=state['grades'],null_completed=state['null_results'],cap_interpretation='30 total restarts per unresolved plant, including calls completed here; remaining seeds explicitly frozen before this first portfolio run.',preserve_unresolved_answers_sealed=True,launch_authorization='A lane3 long-job request is required after the current job ends; this file does not start it.',resume='Use pinned assess/solver functions and next seeds; unchanged frozen allocation,1200s inclusive cap,2workers; checkpoint seals before grading. Current driver wave() has this short-run14400s clock; long-job wrapper must use its own externally authorized clock without changing solver or acceptance.'))
    dump('STAGE3',dict(status='HANDOFF_READY' if needed else 'NO_HANDOFF_REQUIRED',unresolved=[r['tag'] for r in unresolved],unresolved_answers_remain_sealed=True,gate_verdict=state['verdict'],awake_seconds=clock('stage3_handoff_after')))

def audit():
    clock('stage3_audit_before');f=read(R/'FREEZE.json');verify_freeze(f);state=read(R/'STATE.json');rows=[]
    for run in state['runs']:
        assert pin(ROOT/run['output']['path'])==run['output']
        p=read(ROOT/run['input']['path']);out=read(ROOT/run['output']['path']);assessment=assess(p,out,f['threshold'])
        assert all(run[k]==v for k,v in assessment.items())
        pr=projection(p,out['key']);assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
        assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
        rows.append(dict(tag=run['tag'],restart=run['restart'],key_text_score_and_input_only_decision_replayed=True,accepted=assessment['accepted'],certified=assessment['certified']))
    dev=read(R/'DEV_SEPARATION.json');assert not dev['errors'] and dev['margin']['raw_lm_separation']>0
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()];active=set();maximum=0
    for row in children:
        if row['event']=='launch':assert row['pid'] not in active;active.add(row['pid']);maximum=max(maximum,len(active))
        else:assert row['pid'] in active;active.remove(row['pid'])
    assert not active and maximum<=2
    assert sum(state['counts'].values())==len(state['runs'])
    fresh=[]
    for spec in f['cases']:
        for field in ('input','answer'):
            if field in spec:assert pin(ROOT/spec[field]['path'])==spec[field]
        fresh.append(dict(tag=spec['tag'],seal_intact=True,answer_content_opened=spec['tag'] in state['grades']))
    opens=[json.loads(s) for s in (R/'ANSWER_OPEN.jsonl').read_text().splitlines()] if (R/'ANSWER_OPEN.jsonl').exists() else []
    assert {r['tag'] for r in opens}==set(state['grades'])
    commit_proofs=[]
    for opened in opens:
        assert pin(ROOT/opened['seal']['path'])==opened['seal']
        subprocess.run(['git','ls-files','--error-unmatch',opened['seal']['path']],check=True,stdout=subprocess.DEVNULL)
        line=subprocess.check_output(['git','log','--diff-filter=A','--format=%H%x09%cI','--',opened['seal']['path']],text=True).splitlines()[-1]
        commit,committed=line.split('\t');assert dt.datetime.fromisoformat(committed)<=dt.datetime.fromisoformat(opened['utc'])
        raw=subprocess.check_output(['git','show',commit+':'+opened['seal']['path']])
        assert hashlib.sha256(raw).hexdigest()==opened['seal']['sha256']
        commit_proofs.append(dict(tag=opened['tag'],seal_commit=commit,committed_utc=committed,answer_opened_utc=opened['utc'],committed_bytes_match=True))
    frozen_path=str((R/'FREEZE.json').relative_to(ROOT))
    frozen_line=subprocess.check_output(['git','log','-1','--format=%H%x09%cI','--',frozen_path],text=True).strip()
    frozen_commit,frozen_time=frozen_line.split('\t')
    assert hashlib.sha256(subprocess.check_output(['git','show',frozen_commit+':'+frozen_path])).hexdigest()==pin(R/'FREEZE.json')['sha256']
    first_launch=min(dt.datetime.fromisoformat(row['utc']) for row in children if row['event']=='launch' and 'wave' in row)
    assert dt.datetime.fromisoformat(frozen_time)<=first_launch
    dump('AUDIT',dict(status='PASS',rows=rows,development_endpoint_rows=len(dev['rows']),development_good=dev['good'],development_bad=dev['bad'],development_nulls=dev['null_states'],fresh=fresh,children_reaped=True,children=len(children)//2,maximum_workers=maximum,unchanged_solver_and_freeze_pins=True,freeze_commit=frozen_commit,freeze_committed_before_first_launch=True,seal_commit_proofs=commit_proofs,answer_access='Accepted plants only after committed output seals; unresolved answers integrity-hashed only; procedural separation, no OS isolation claim.',no_eye_read_hash_or_fit=True,awake_seconds=clock('stage3_audit_after')))

def replay():
    """Offline replay without changing historical audit or clock receipts."""
    expected=read(R/'AUDIT.json');captured={}
    globals()['clock']=lambda *args,**kwargs:expected['awake_seconds']
    globals()['dump']=lambda name,value:captured.update({name:value})
    audit()
    assert captured['AUDIT']==expected,'AUDIT_RECEIPT_MISMATCH'
    print(json.dumps(dict(status='PASS',fresh_endpoints=len(expected['rows']),all_frozen_scores_decisions_and_seals_replayed=True,historical_receipts_unchanged=True)))

def document():
    clock('stage3_document_before');f=read(R/'FREEZE.json');state=read(R/'STATE.json');dev=read(R/'DEV_SEPARATION.json');s0=read(R/'STAGE0.json');accepted=len(state['grades']);passes=sum(r['pass_rule'] for r in state['grades'].values());null_good=not any(r['accepted'] or r['readable'] for r in state['null_results']);verdict='UNDECIDED_TIME_LIMIT' if state['verdict']=='UNDECIDED' else state['verdict'];handoff=(R/'LONGJOB_HANDOFF.json').exists();new_readable=bool(accepted)
    next_task=('Run the frozen PORTFOLIO1360 long-job handoff on the still-sealed unresolved plants, up to30 total restarts each at2workers.' if handoff else 'Replicate the frozen unchanged1298 restart portfolio on four new29-card practice plants and matched shuffled-suffix nulls.' if verdict=='PASS_PRACTICE_SCOPE' else 'Test a new development-only accept rule that distinguishes the observed falsely accepted practice outputs before another sealed portfolio.')
    counts=', '.join(f'{r["tag"]} {state["counts"][r["tag"]]}' for r in f['cases'])
    result=f'{verdict}: {passes}/4 fresh plants meet the frozen gate; {accepted}/4 accepted; null {len(state["null_results"])} calls, '+('unaccepted/unreadable' if null_good else 'FAILED')
    headline=('**Readable synthetic text appeared. ' if new_readable else '**No new readable text appeared. ')+result+'.**'
    report=['# PORTFOLIO — step 1360, November 17, 2026','',headline+' This is a 29-card practice result; the Eye input was untouched.','',
      'Family L1249: 29 cards, 27 letters including space, supplied readers floor(29x/27), reset per message, names and moves unknown, **449/1027 characters supplied (7/16)**. Calls use the byte-identical 1298 binary `a90c4657…4540fba`, original preparation and search, independent initialization and a 1,200-second inclusive budget. Only final endpoints enter selection.','',
      '**Pilot GO:** all 75 saved endpoint rows separate: 28 recover at least 1007 characters, and 47 are lower-accuracy outputs or controls, including four null outputs. These rows include reused and duplicate witnesses, and are not independent trials. `DEV_STATES.tsv` gives every score and accuracy; `DEV_SEPARATION.json` adds pins. Accept a legal key only when all nine messages decode and re-encrypt exactly and the frozen conditional four-character language score over the 578 unknown characters has mean **≥−2.46**. Good minimum: −2.37748663; bad maximum: −2.55095055; gap: **0.17346392**; minimum cutoff margin: **0.08251337 nats/character**. The initial −3.5 candidate accepted two 986-character outputs; its premature STOP label is preserved and corrected within development, before fresh calls.','',
      'The allocation and all seeds were committed before fresh search: round-robin over unresolved plants, at most two numerical workers with one thread each, stopping accepted plants. The null gets exactly three calls, in waves 1, 3 and 5. Each wave’s outputs and input-only decisions are committed before accepted answers are opened. Unresolved answers stay sealed at an undecided close.','',
      '|Fresh case|Restarts|Allocated worker-seconds|Accepted accuracy / status|','|---|---:|---:|---|']
    for spec in f['cases']:
        tag=spec['tag'];n=state['counts'][tag]
        g=state['grades'].get(tag)
        status=f'{g["correct"]}/1027 ({100*g["accuracy"]:.3f}%); equivalent={g["all_residuals_ciphertext_equivalent"]}' if g else ('unaccepted/unreadable' if 'answer' not in spec and null_good else 'unresolved; answer sealed')
        report.append(f'|{tag}|{n}|{1200*n}|{status}|')
    measured=sum(r['seconds'] for r in state['runs']);residuals=sum(r['residual_characters'] for r in state['grades'].values())
    report.extend(['',f'Accepted outputs re-encrypt every message under legal keys. Their **{residuals} residual differences** are certified ciphertext-equivalent by independent replay of the planted and recovered witnesses. Fresh calls: **{len(state["runs"])}**; allocated **{1200*len(state["runs"])} worker-seconds**, measured **{measured:.2f}**. Capped heuristic searches do not exclude the family.','',
      f'Correctness PASS: saved 1027/1027 certificate and native zero-search replay; seven-card, three-letter known-key round trip over 13 characters; all five input and four answer seals intact; development scores and every fresh endpoint replayed; all children timed and reaped; maximum two workers. Disk was checked before each wave, starting at {s0["free_bytes"]/1024**3:.2f} GiB free. Only accepted answers were opened. Frozen solver, rule, preparation and language-table pins match.','',
      ('**Continuation ready:** `LONGJOB_HANDOFF.json` preserves next seeds and a cap of 30 total restarts per unresolved plant at two workers. It launches nothing. Another full 1,200-second wave cannot fit before the 25-minute close reserve; unresolved answers remain sealed.' if handoff else '**Continuation:** no long-job handoff is needed for this verdict.'),'',
      '|Date|Step|Solver|Version|Known|Result|Budget/case|','|---|---|---|---|---|---|---|',
      f'|2026-11-17|1360|unchanged 1298 restart portfolio plus frozen accept rule|names unknown, 29|7/16(449/1027)|{result}|1200×restarts worker-seconds;per-case counts above|','',
      f'Start **2026-11-17T07:15:33Z**; report checkpoint **{clock("report_checkpoint"):.1f}/14400 awake seconds**. Bulk, temporary files and cache: `generated/pf1360/`; compact receipts: `results/portfolio_1360_20261117/`. Historical artifacts, AGENTS and the owner’s 98% plus equivalence gate are preserved. No Eye read, hash or fit, private fixture, protected lane data, other clone write, external post, contact, game or system change.','', 'NEXT: '+next_task])
    (ROOT/'notes/PORTFOLIO_20261117.md').write_text('\n'.join(report)+'\n')
    summary=['<!-- BEGIN_DAILY_STEP1360 -->','## Daily summary — November 17, 2026, step 1360','',
      'We tested whether repeated ordinary searches can solve practice messages when their output is accepted by a fixed language and re-encryption check.',
      'The development rule separated all seventy-five saved endpoint rows, with a smallest score margin of about eight hundredths of a language-score unit per unknown character.',
      f'The fresh test accepted {accepted} of four practice plants, and {passes} met the required accuracy and exact re-encryption checks.',
      f'The shuffled control received {len(state["null_results"])} searches and '+('remained unaccepted and unreadable.' if null_good else 'failed the frozen control rule.'),
      ('The result remains undecided, the unresolved answers remain sealed, and a frozen continuation is ready.' if handoff else 'The practice verdict is recorded, and the real puzzle was never read or fitted.'),
      '<!-- END_DAILY_STEP1360 -->','','<!-- BEGIN_PORTFOLIO1360 -->','## Step1360 — PORTFOLIO','',
      '|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|','|---|---|---|',
      '|2026-11-17 /1360-CORRECT|Pinned1298 solver and independent physical replay preserve the practice family and sealed inputs.|PASS:exact1027certificate/native replay;7-card13-character round trip;5input+4answer seals;all fresh endpoints replay;max2workers,reaped. [Report](PORTFOLIO_20261117.md).|',
      '|2026-11-17 /1360-ACCEPT|An input-only language threshold plus physical certificate distinguishes every saved≥98%endpoint from stuck outputs and nulls.|GO:75rows,28good/47other,4nulls;threshold−2.46;gap0.17346392,min margin0.08251337. Initial−3.5candidate failed on two986/1027states;corrected within development before fresh. Reused/duplicate endpoints are not independent validation.|',
      f'|2026-11-17 /1360-PORTFOLIO|Frozen independent1200s restarts stopped by this accept rule recover≥3/4fresh plants.|{result};{counts};{1200*len(state["runs"])}allocated worker-seconds,{measured:.2f}measured. Unknown capped searches supply no family exclusion or Eye credit.|',
      f'|2026-11-17 /1360-CONTINUE|A resumable frozen portfolio can carry unresolved sealed plants into a separate long job.|'+('READY_FOR_REQUEST:30total restarts/unresolved plant,2workers,next seeds sealed;not launched.' if handoff else 'NO_HANDOFF_REQUIRED:current gate verdict recorded.')+'|','',
      '|Date|Step|Solver|Version|Known|Result|Worker-seconds/case|','|---|---|---|---|---|---|---|',f'|2026-11-17|1360|unchanged 1298 restart portfolio plus frozen accept rule|names unknown, 29|7/16|{verdict};{passes}/4|'+ ';'.join(f'{s["tag"]}:{1200*state["counts"][s["tag"]]}' for s in f['cases'])+'|','',
      'NEXT: '+next_task,'<!-- END_PORTFOLIO1360 -->','']
    ledger=ROOT/'notes/IDEAS.md';fold=[];content=[]
    for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        text=path.read_text();fold.append(dict(source=pin(path),characters=len(text),relative_links_rebased_from_pending_to_notes='](../' in text));content.append(text.replace('](../','](').rstrip());path.unlink()
    ledger.write_text('\n'.join(summary)+'\n'+ ('\n\n'.join(content)+'\n\n' if content else '')+ledger.read_text())
    dump('LEDGER_FOLD',dict(utc=utc(),rows=fold,count=len(fold),lane=1))
    readme=ROOT/'README.md';old=readme.read_text();table=old[old.index('|Date/step|'):old.index('\n\nIndependent searches')] if '\n\nIndependent searches' in old else ''
    extra=f'|2026-11-17/1360|unchanged 1298 restart portfolio plus frozen accept rule; names unknown, 29|7/16(449/1027);{verdict};{passes}/4|'+ ';'.join(f'{r["tag"]}:{1200*state["counts"][r["tag"]]}ws' for r in f['cases'])+'|'
    readme.write_text('# Noita Eye Messages\n\n'+headline+f' [PORTFOLIO](notes/PORTFOLIO_20261117.md) froze an input-only acceptance rule from75saved practice endpoints,then ran independent1200second1298restarts on four sealed plants and a shuffled-suffix null. Development separation margin0.08251nats/character;fresh result{passes}/4;'+('unresolved answers remain sealed with a long-job handoff.' if handoff else 'the practice verdict is recorded.')+' No Eye input was read or fitted.\n\n[Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\n'+table+'\n'+extra+'\n\nNEXT: '+next_task+'\n')
    dump('REPORT',dict(verdict=verdict,accepted=accepted,passes=passes,total_plants=4,counts=state['counts'],null_calls=len(state['null_results']),null_pass=null_good,dev_margin=dev['margin'],allocated_worker_seconds=1200*len(state['runs']),measured_worker_seconds=measured,new_readable_synthetic_text=new_readable,Eye_input_untouched=True,handoff_written=handoff,next=next_task,awake_seconds=clock('stage3_document_after')))
    mp=ROOT/'data/research-map.json';data=read(mp)
    observation=(f' Step1360 PORTFOLIO: unchanged1298,p29,unknown names/moves,7/16(449/1027)known;75saved development endpoints(duplicates included) separate with legal all-nine certificate and suffixLMmean>=-2.46;28good/47other,4nulls,min margin0.08251337. Fresh{passes}/4qualify,{accepted}/4accepted;{counts};null{len(state["null_results"])}calls '+('unaccepted/unreadable.' if null_good else 'FAILED.')+f' Verdict{verdict};{1200*len(state["runs"])}allocated worker-seconds. '+('Unresolved answers remain sealed;30total-restart-per-plant long-job handoff ready,not launched.' if handoff else 'No continuation needed.'))
    for node in data['nodes']:
        if node['id'] in ('deck-shuffles','tc-k0-unpowered-1234'):
            node['observed']+=observation
            node['limits']+=' Step1360 is a synthetic29-card supplied-reader/supplied-prefix practice portfolio;development duplicates are not independent validation;no Eye input access or actual-input authorization. Acceptance frozen before fresh solver calls;only accepted answers opened after committed seals.'
            node['next']=next_task+' Do not restart the failed exact-refill selection line without a new qualifying coverage premise.'
            node['evidence'].append(dict(path='notes/PORTFOLIO_20261117.md',label='Step1360 frozen restart portfolio and accept rule'))
    mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def finish():
    handoff();audit();document()
    subprocess.run([PY,'scripts/build_research_map.py'],check=True)
    subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    dump('MAP_CHECK',dict(status='PASS',commands=[PY+' scripts/build_research_map.py','node tests/test_research_map.cjs']))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,files_count=len(files),bytes=sum(p['bytes'] for p in files)))
    dump('REGENERATION',dict(python=PY,original_session_commands=['scripts/pf1360_run.py start','scripts/pf1360_run.py stage0','scripts/pf1360_run.py pilot','scripts/pf1360_portfolio.py finalize_freeze','scripts/pf1360_portfolio.py wave (repeat until verdict/time close)','scripts/pf1360_finish.py finish'],offline_readonly_replay=PY+' -B scripts/pf1360_finish.py replay',independent_restart_regeneration=PY+' -B scripts/pf1360_reproduce.py CASE RESTART',regeneration_example=PY+' -B scripts/pf1360_reproduce.py fresh0_en 1',regeneration_output='New ignored generated/pf1360/reproductions/CASE_rNN only;never overwrite original outputs,answers,START or receipts. Use frozen case IDs and restart numbers1..30;1200inclusive seconds,one numerical worker;not launched by closeout.',dependencies='Pinned1298binary+EN/FILM copied fromgenerated/da1359;four1356sealedplants+null;exact development state paths inDEV_SEPARATION;Python3.12,numpy,scipy;single numerical thread.',selection='Wall-budgeted unchanged search is not proposal-count deterministic;all seeds,binary/source pins,output hashes and physical audit retained.',historical_data_preserved=True))
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('close'),cap=14400,all_children_reaped=True,verdict=read(R/'STATE.json')['verdict']))
    extras=['scripts/pf1360_portfolio.py','scripts/pf1360_finish.py','scripts/pf1360_reproduce.py','notes/PORTFOLIO_20261117.md','notes/IDEAS.md','notes/pending','README.md','data/research-map.json','research-map.html']
    # Stage only existing generated map paths; discover their tracked names by
    # the explicit map builder's status, not by scanning research input folders.
    extras=[p for p in extras if (ROOT/p).exists() or p=='notes/pending']
    checkpoint('close portfolio report ledger map and continuation',extras=extras)

if __name__=='__main__':globals()[sys.argv[1]]()
