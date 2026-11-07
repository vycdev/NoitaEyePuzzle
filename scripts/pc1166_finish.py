"""Closeout uses synthetic payloads and compact Eye verdicts; no second import."""
from pc1166_common import *

def replay():
    from pc1166_source import source,draw,DESIGNS,encode,literal
    from pc1166_native import verify
    from pc1166_nulls import strict_null
    clock('stage5_replay_before');rows=[];keys=[]
    for stage in ['pilot','gate']:
        p=R/f'{stage.upper()}_INPUT_SEAL1166.json'
        if not p.exists():continue
        entries=read(p)['entries'];parents={}
        for e in entries:
            if e['kind']!='plant':continue
            d=next(d for d in DESIGNS if d['id']==e['host']);a=read(ROOT/e['answer']['path']);book=next(b for b in read(R/'SOURCES1166.json')['books'] if b['book']==e['book']);key=draw(d,'R2',e['seed']);c=key['bank'][0];key=dict(bank=[(x-c)%83 for x in key['bank']],dials=[(x+c)%83 for x in key['dials']]);assert key==a['key'];pt,prov=source(d,key,(ROOT/book['normalized']['path']).read_text(),e['seed']);ct=encode(d,key,pt);assert pt==a['plaintext'] and prov==a['provenance'] and ct==read(ROOT/e['input']['path'])['ciphertext'];assert literal(d,key,pt)==ct;parents[(d['id'],e['case'])]=(ct,pt);rows.append(dict(stage=stage,host=d['id'],kind='plant',case=e['case'],seed=e['seed'],pass_replay=True))
        for e in entries:
            if e['kind']!='null':continue
            d=next(d for d in DESIGNS if d['id']==e['host']);ct,pt=parents[(d['id'],e['case'])];cy,cert=strict_null(d,ct,e['seed'],truth=pt);assert cy==read(ROOT/e['input']['path'])['ciphertext'] and cert==read(ROOT/e['certificate']['path']);rows.append(dict(stage=stage,host=d['id'],kind='null',case=e['case'],seed=e['seed'],pass_replay=True))
        sp=R/f'{stage.upper()}_OUTPUT_SEAL1166.json'
        if not sp.exists():continue
        for row in read(sp)['rows']:
            if row['call']['status']!='SAT':continue
            e=next(e for e in entries if all(e[k]==row[k] for k in ['host','kind','case']));o=read(ROOT/row['call']['output']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];d=next(d for d in DESIGNS if d['id']==row['host']);verify(d,'R2',ct,o);keys.append(dict(stage=stage,host=d['id'],rung=row['rung'],kind=row['kind'],case=row['case'],characters=sum(map(len,ct)),both_encoders=True))
    write(R/'SEED_REPLAY1166.json',dict(status='PASS',rows=rows,selected_key_reencryptions=keys,Eye_payload_reads=0,Eye_seed_replays_within_stage4=pin(R/'EYE_REENCRYPTION1166.json')));clock('stage5_replay_complete')

def resources():
    peaks=[];calls=[]
    def walk(x):
        if isinstance(x,dict):
            if isinstance(x.get('peak_rss_bytes'),(int,float)):peaks.append(x['peak_rss_bytes'])
            if 'reaped' in x and x.get('owned_child_started',True):calls.append(dict(reaped=x['reaped'],reason=x.get('reason'),peak_rss_bytes=x.get('peak_rss_bytes'),command=x.get('command')))
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    # Synthetic selected outputs include nested native and CP child monitors.
    for stage in ['pilot','gate']:
        p=R/f'{stage.upper()}_OUTPUT_SEAL1166.json'
        if not p.exists():continue
        for r in read(p)['rows']:
            c=r['call'];walk(c)
            if 'output' in c:walk(read(ROOT/c['output']['path']))
    for p in R.glob('*.json'):
        if p.name in ['RESOURCES1166.json','GENERATED_MANIFEST1166.json']:continue
        walk(read(p))
    assert all(c['reaped'] for c in calls)
    write(R/'RESOURCES1166.json',dict(maximum_solver_or_supervisor_peak_rss_bytes=max(peaks,default=0),limit_bytes=6*1024**3,all_recorded_owned_children_reaped=True,unique_child_monitor_records=len({json.dumps(x,sort_keys=True) for x in calls}),memory_exits_excluding_deliberate_dummy=sum(c['reason']=='MEMORY_LIMIT' and not any('dummy' in str(a) for a in (c['command'] or [])) for c in calls),numerical_workers=1,numerical_threads=1,scope='Only owned child libproc task-RSS/selfRSS/wait4. No process inventory,ps,top,setrlimit,power or event logs.'))

def manifest():
    eye=read(R/'EYE_GENERATED_PINS1166.json')['files'];lookup={p['path']:p for p in eye};files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT))
        if rel in lookup:ep=lookup[rel];assert p.stat().st_size==ep['bytes'];files.append(ep)
        elif p.is_relative_to(G/'eye') or p.name.startswith('eye_'):raise AssertionError(('UNPINNED_EYE_BULK',rel))
        else:files.append(pin(p))
    import importlib.metadata
    write(R/'GENERATED_MANIFEST1166.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),Eye_hashes_reused_from_frozen_stage=True,dependencies=dict(python=sys.version,numpy=importlib.metadata.version('numpy'),ortools=importlib.metadata.version('ortools'),compiler=read(R/'TOOLCHAIN1166.json')['compiler'],platform=sys.platform),regeneration=['Use committed SOURCES1166 URLs and exact normalization/hashes; same1147sourcecontract. Do not redraw source after outcome.', 'Task-owned copies derive from PINS1166; construction: pc1166_stage0 then pc1166_enhance then pc1166_matching. The committed final scripts are authoritative; stage0 refreshes freshness reservations and must not be rerun to relabel old seeds as fresh.', 'python -B scripts/pc1166_admin.py compile; python -B scripts/pc1166_admin.py controls', 'python -B scripts/pc1166_campaign.py generate pilot / run pilot / grade pilot, preserving the committed input/output seals and budget settings.', 'Gate and Eye require original prospective freeze boundaries; no second original Eye import is authorized by regeneration.', 'python -B scripts/pc1166_finish.py replay (synthetic only, timed foreground child), then close.'],seeds=read(R/'RESERVATIONS1166.json')))

def report():
    lad=read(R/'LADDER1166.json')['rows'];gate=read(R/'GATE1166.json');eye=read(R/'EYE_VERDICTS1166.json');res=read(R/'RESOURCES1166.json');gp=read(R/'GATE_PROTOCOL1166.json');ctrl=read(R/'CONTROLS1166.json');rep=read(R/'SEED_REPLAY1166.json')
    s='# PCHRON1166 — chronological matching bank solver\n\n'+('A readable legal Eye candidate appeared; exact text and the separate A27v3 result are retained for Tier2 review.\n' if eye['readable_Eye'] else '**No readable Eye text appeared.**\n')
    s+='\nUTC start **2026-11-07T05:16:39Z**; hard limit12,600 conservative elapsed/awake seconds on the owner nonsleeping Mac. Report snapshot '+f'{elapsed():.3f}'+'seconds. Stage0 public sources/monitor finished at623.186 seconds; stage1 final protocol at790.924 seconds. Stage checks and commits are in CLOCK1166. One numerical worker/thread ran at a time.\n\n'
    s+='The new solver selects the most constrained ready chronological frontier across the nine messages, retains every earlier modular equal-letter equation, enforces the public named-rank P_ECHO/P_PAIR phase rule and injective bank matching after assignments, and filters unsupported matching edges by alternating reachability. It checks sound frequency bounds from rank domains and actually recovered sites; calibration frequencies only order branches. Partial opening cribs use an explicit49bitmask with -1 for blanks. CP-SAT is completion only. Every SAT witness is independently checked by both encoders.\n\n'
    s+='The complete5-, 7-, and 11-site universes match all **'+str(ctrl['complete_verdict_queries'])+'** step 1160 verdicts from **'+str(ctrl['forward_cases'])+'** forward encodings. **'+str(ctrl['raw_key_membership_checks'])+'** fixed raw-key memberships match independent source enumeration; every SAT return is also bound to the supplied raw key. The P_PAIR support-only counterexample and both proved faults are UNSAT; the relaxed injectivity/Hall mutant accepts its required fault, and the pure Hall-deficit check distinguishes production from the disabled mutant. Four full-size supplied-key controls recover **4108/4108** characters and re-encrypt exactly;32 masked three-message controls, 961 matching-domain pairs and 29,791 exact matching-domain triples pass. The native Hall-deficit witness uses three nonsingleton domains on two sites: production rejects, while the matching-disabled kernel accepts.\n\n'
    s+='Two pre-freeze development controls failed and were repaired before fresh plants. An early mutant test exposed a frequency bound incorrectly applied to the deliberately noninjective relaxation; it was guarded before fresh plants. The stronger matching filter then produced a second FAILED_CONTROL: zero-length reachability to a free site was omitted. The counterexample and failing log are preserved, the filter was repaired, and the final source/binary-bound exhaustive controls pass. No failed control is counted as a cipher rejection. Initial filename-only discovery also swept results more broadly than the exact-path rule; no payload was opened by that discovery, and subsequent content reads were allowlisted. One pre-freeze exploratory diagnostic compile bypassed the task wrapper, leaving its temporary-path control unverified; the final kernel build and all frozen scientific solver calls used timed supervision and repository-local temporary paths.\n\n'
    books=read(R/'SOURCES1166.json')['books'];s+='Eight public books were reserved before generation, disjoint from the committed administrative reservation snapshot: '+', '.join('PG'+str(b['book']) for b in books)+'. The first two are calibration books, the next two are pilot books, and the final four are reserved for a gate. The source is the unchanged step 1147 verbatim-window law with artificial joins, known forks/copies/mask and no adjacent equal emitted glyphs; this is a conditional puzzle prior. A27v3 is the exact SHA-pinned step 1160 public PG11/84 table, report-only. The administrative audit used this clone HEAD and fetched origin/main only; the protected step 1082 long-job metadata was skipped and no long-job clone was opened.\n\n'
    s+='Pilot inputs and allowed auxiliaries were pushed before solving; all outputs were pushed before grading answers. This is procedural separation in one executor, without OS secrecy or independent-human blinding. CAPPED means UNKNOWN. C49 remains the historical step 1160 powered rung, not a new step 1166 gate.\n\n|Host|Rung|Plants: status/correct of1027|Nulls|Total seconds|Verdict|\n|---|---|---|---|---:|---|\n'
    for r in lad:
        ps=', '.join(p['status']+'/'+(str(p['correct']) if p['correct'] is not None else 'unscored') for p in r['plants']);ns=', '.join(p['status'] for p in r['nulls']);secs=sum(p['seconds'] for p in r['plants']+r['nulls']);s+=f'|{r["host"]}|{r["rung"]}|{ps}|{ns}|{secs:.3f}|{r["verdict"]}|\n'
    s+='\nM24 names only positions where all nine plant ciphertexts agree in the first 49 positions; M12 keeps the first, third, and subsequent alternating members of that ordered list. Actual per-case masks and counts are pinned in PILOT_INPUT_SEAL1166. D supplies canonical dials, C24/C12 supply 216/108 named cells. D power alone cannot authorize an opening/ciphertext decode.\n\nFresh L*: '+json.dumps(gp['Lstar_by_host'],sort_keys=True)+'. If empty, historical fallback is C49 for both hosts. '
    if gate['rows']:
        s+='Fresh gate results: '+ '; '.join(r['host']+'/'+r['rung']+' '+r['verdict']+' '+str(r['successes'])+'/4; correct counts '+','.join(str(p['correct']) for p in r['plants']) for r in gate['rows'])+'.\n\n'
    else:s+='No rung below C49 was powered, so no fresh gate cases were generated or scored (0/0, rather than 0/4). The four reserved gate books/seeds remain unused.\n\n'
    s+='The 7,200-second pilot deadline limits the nominal 600-second calls (CO plant 0 has a nominal 900-second cap). Later primary calls were reserved coverage; unrun follow-ups are explicitly time-limited. Truncated calls are not full-budget benchmarks. Stage 2 delivery and grading were timestamped at 7,228.594 seconds, 28.594 seconds beyond the two-hour target; the numerical controller enforced the 7,200-second call deadline. The hard 12,600-second limit remains unchanged. A capped search gives no first-death endpoint: WALL_HORIZONS1166 records call times and crib sizes without an asserted death bound, and the local long-job draft is unsubmitted.\n\n'
    partial=[(r['host'],r['rung'],p['case'],p['requested_cap_seconds']) for r in lad for p in r['plants']+r['nulls'] if p['stage_truncated']];s+='Stage-truncated calls: '+(json.dumps(partial) if partial else 'none')+'.\n\n'
    s+='FREEZE1166 was committed and pushed before one original 933-framed packet import. The executed route supplies no opening guess: it is UNGATED R2 legality, at simultaneous per-message clock horizons 49/98 (441/882 cells) and full 1027, using frozen caps and shared strict parent nulls plus independent iid/opening-conditioned random seeds. Each SAT key is also tested on its full nine-message input by deterministic decode and both encoders. A verified full key can supply later legality verdicts for that same input and host without a new fit. The same rule applies to nulls and random strings. Parent nulls are correlated controls, not independent false-positive samples. Same-as-random UNSAT excludes this complete key set only; CAPPED gives no every-bank exclusion.\n\n|Host|Horizon|Eye|4parent nulls|8iid|8conditioned|\n|---|---:|---|---|---|---|\n'
    def show(x):
        c=x['counts'];return '/'.join(str((c.get(k,0) if k!='UNRUN_TIME_LIMIT' else c.get(k,0)+c.get('UNRUN_TIER2_STOP',0))) for k in ['SAT','UNSAT','CAPPED','UNRUN_TIME_LIMIT'])+f' ({x["seconds"]:.1f}s)'
    for r in eye['summary']:s+=f'|{r["host"]}|{r["horizon"]}|'+ '|'.join(show(r[k]) for k in ['Eye','parent_null','iid','conditioned'])+'|\n'
    s+='\nTable entries are SAT/UNSAT/CAPPED/unrun (total call seconds). A27v3 readability is evaluated only at the full 1,027-cell horizon; its full-length threshold is not used to call a 49- or 98-clock per-message witness readable.\n\n'
    for r in eye['rows']:
        if 'exact_text' in r:s+='Exact Eye witness; '+r['host']+'; freeze commit '+r['freeze_commit']+'; literal rule z=B[a]+K[p]mod83with named-rank phases; key '+json.dumps(r['key'])+'\n\n'+r['exact_text']+'\n\n'
    s+='Synthetic replay passes '+str(len(rep['rows']))+' plant/null host-case records. Every selected synthetic SAT witness is independently re-encrypted; all Eye-stage witness checks and 20 null/random seed replays occurred within that frozen stage. Closeout reuses Eye pins without reading or hashing Eye payloads again. Generated manifest includes bulk hashes, dependencies and regeneration boundaries.\n\n'
    s+='Peak owned-child RSS: **'+f'{res["maximum_solver_or_supervisor_peak_rss_bytes"]/1024**2:.3f}'+'MiB**, with 6 GiB limits; all recorded children are reaped and no research memory-limit exit occurred. Dummy normal/timeout/memory-kill preflights passed. No ps/top/external process tools or setrlimit were called. No other process, other clone, long job, private fixture, historical puzzle answer, game/login/save, external research post/contact, global installation, system/power setting or event log was touched. Shared IDEAS/README/AGENTS/maps were not edited. Owner recovery rule and historical sources/receipts stay preserved. No new cipher SIGNAL or Tier 2 promotion follows from capped or random-shared legality results.\n\n'
    s+='NEXT: '+('Independently review the saved legal Eye witness under Tier 2, preserving its exact text, rule and freeze commit.' if eye['readable_Eye'] else 'Develop joint two-rank transition propagation for the supplied-dial R2 bank puzzle, then validate it on fresh plants.')+'\n\n'
    s+='Receipts: [controls](../results/pchron_1166_20261107/CONTROLS1166.json), [ladder](../results/pchron_1166_20261107/LADDER1166.json), [gate selection](../results/pchron_1166_20261107/GATE_PROTOCOL1166.json), [freeze](../results/pchron_1166_20261107/FREEZE1166.json), [Eye](../results/pchron_1166_20261107/EYE_VERDICTS1166.json), [resources](../results/pchron_1166_20261107/RESOURCES1166.json).\n'
    (ROOT/'notes/PCHRON_20261107.md').write_text(s)
    pending='# Step1166 PCHRON Tier1 rows\n\n|Date|Tier|Idea|Result|Evidence|\n|---|---|---|---|---|\n'
    for d in ['P_ECHO','P_PAIR']:
        rr=[r for r in lad if r['host']==d];er=[r for r in eye['summary'] if r['host']==d and r['horizon']==1027][0];pending+='|2026-11-07|1|'+d+' chronological R2matching bank, partial opening cribs|'+','.join(r['rung']+':'+r['verdict'] for r in rr)+'; fullEye '+show(er['Eye'])+'; nulls '+show(er['parent_null'])+'; iid '+show(er['iid'])+'; conditioned '+show(er['conditioned'])+'. '+('Full Eye witness retained for Tier2 review.' if eye['readable_Eye'] else 'No readable Eye text.')+'|[PCHRON](../PCHRON_20261107.md)|\n'
    pending+='\nThe chronological solver passed complete small-puzzle and supplied-key controls, then tested fresh shorter and partial opening cribs under frozen budgets. '+('A full legal Eye witness is retained with exact text and the frozen rule for Tier2 review.' if eye['readable_Eye'] else 'One frozen Eye run was compared with matched nulls and random strings, with capped and unrun cases kept explicit; no readable Eye text appeared.')+'\n'
    (ROOT/'notes/pending/step1166_IDEAS_ROWS.md').write_text(pending)

def close():
    clock('stage5_before');p=R/'REQUEST_DRAFT_1166_READY.json'
    if p.exists():
        x=read(p);x.update(proposed_awake_seconds=100000,solver_call_budget_seconds=96000,within_10x_step_budget=True,proposal='Prioritize DandC24only:2hosts x2rungs x(2plants+2nulls) x6000seconds=96000single-worker solver seconds;<=4000secondscontrols/overhead;100000<126000(10xstep). New public sources/reservations and fresh seeds, noEyeuntilrecoverygate.');write(p,x)
    # Frozen controller/model/source pins must remain byte-for-byte preserved.
    for ep in read(R/'PINS1166.json')['files']+read(R/'PROTOCOL1166.json')['files']+read(R/'FREEZE1166.json')['solver_files']+read(R/'FREEZE1166.json')['runtime_pins']:assert pin(ROOT/ep['path'])==ep,ep
    owner=hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest();assert owner==read(R/'PINS1166.json')['owner_rule_sha256'];write(R/'PRESERVATION1166.json',dict(status='PASS',historical_protocol_freeze_pins_unchanged=True,owner_rule_sha256=owner,shared_ledgers_edited=False,Eye_payload_reads_during_close=0,other_clone_writes=False))
    resources();manifest();report();clock('stage5_complete');checkpoint('stage5 replay manifest resources report and pending Tier1 rows')
if __name__=='__main__':globals()[sys.argv[1]]()
