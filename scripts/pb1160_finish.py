"""PBANK2 seed replay, physical witnesses, manifest and side-lane closeout."""
from pb1160_common import *
def verify_null_certificate(cert):
    atoms=cert['parent_plaintext_exclusion']['atoms'];matrix=[]
    for a in atoms:
        row=[0]*77;row[a['source_rank']]=1;row[27+a['phase']]=-1;row[-1]=a['raw'];matrix.append([x%83 for x in row])
    rank=0
    for col in range(76):
        pivot=next((i for i in range(rank,len(matrix)) if matrix[i][col]),None)
        if pivot is None:continue
        matrix[rank],matrix[pivot]=matrix[pivot],matrix[rank];v=pow(matrix[rank][col],-1,83);matrix[rank]=[(x*v)%83 for x in matrix[rank]]
        for i in range(len(matrix)):
            if i==rank:continue
            v=matrix[i][col]
            if v:matrix[i]=[(x-v*y)%83 for x,y in zip(matrix[i],matrix[rank])]
        rank+=1
    assert any(not any(row[:-1]) and row[-1] for row in matrix)
    return dict(atoms=len(atoms),rank=rank,independent_mod 83_Gaussian_inconsistent=True)

def replay():
    from pb1160_source import source
    from pb1160_model import draw,literal,encode,DESIGNS,legal_key
    from pb1160_nulls import strict_null,parent_exclusion
    from pb1160_native import verify
    clock('stage5_replay_before');processes('stage5');books={b['book']:b for b in read(R/'SOURCES1160.json')['books']};rows=[];keys=[];resources=[]
    for stage in ['pilot','gate']:
        sp=R/f'{stage.upper()}_INPUT_SEAL1160.json'
        if not sp.exists():continue
        entries=read(sp)['entries']
        for ent in [e for e in entries if e['kind']=='plant']:
            d=next(d for d in DESIGNS if d['id']==ent['host']);rung=ent['bank_rung'];key=draw(d,rung,ent['seed'])
            if rung=='R2':
                c=key['bank'][0];key=dict(bank=[(x-c)%83 for x in key['bank']],dials=[(x+c)%83 for x in key['dials']])
            b=books[ent['book']];pt,prov=source(d,key,(ROOT/b['normalized']['path']).read_text(),ent['seed']);a=read(ROOT/ent['answer']['path']);ct=read(ROOT/ent['input']['path'])['ciphertext'];assert key==a['key'] and pt==a['plaintext'] and prov==a['provenance'];assert encode(d,key,pt)==ct==literal(d,key,pt);assert pin(ROOT/ent['input']['path'])==ent['input'];assert pin(ROOT/ent['answer']['path'])==ent['answer'];rows.append(dict(stage=stage,host=d['id'],bank_rung=rung,kind='plant',case=ent['case'],seed=ent['seed'],pass_replay=True))
            null=next(e for e in entries if e['host']==ent['host'] and e['bank_rung']==rung and e['kind']=='null' and e['case']==ent['case']);nct,cert=strict_null(d,ct,null['seed'],truth=pt);assert nct==read(ROOT/null['input']['path'])['ciphertext'];assert json.loads(json.dumps(cert))==read(ROOT/null['certificate']['path']);assert cert['parent_plaintext_exclusion']['all_banks_and_dials_excluded'];verify_null_certificate(cert);rows.append(dict(stage=stage,host=d['id'],bank_rung=rung,kind='null',case=ent['case'],seed=null['seed'],pass_replay=True))
        osp=R/f'{stage.upper()}_OUTPUT_SEAL1160.json'
        if osp.exists():
            for r in read(osp)['rows']:
                c=r['call']
                if 'output' not in c:continue
                assert pin(ROOT/c['output']['path'])==c['output']
                o=read(ROOT/c['output']['path']);resources.append(dict(stage=stage,host=r['host'],bank_rung=r['bank_rung'],ladder=r['ladder'],kind=r['kind'],case=r['case'],status=o['status'],peak_rss_bytes=o.get('peak_rss_bytes'),attempt_returncodes=[a.get('call',{}).get('returncode') for a in o.get('attempts',[])]))
                if o['status']!='SAT':continue
                ent=next(e for e in entries if all(e[k]==r[k] for k in ['host','bank_rung','kind','case']));ct=read(ROOT/ent['input']['path'])['ciphertext'];d=next(d for d in DESIGNS if d['id']==r['host']);verify(d,r['bank_rung'],ct,o);keys.append(dict(stage=stage,host=d['id'],bank_rung=r['bank_rung'],ladder=r['ladder'],kind=r['kind'],case=r['case'],output=c['output'],characters=sum(map(len,ct)),literal_reencrypts=True))
                # Intermediate CP outputs are physical puzzle keys too.
                for attempt in o.get('attempts',[]):
                    if attempt['status']!='SAT' or attempt['solver']!='CP-SAT completion':continue
                    tag=Path(c['output']['path']).stem;p=G/f'outputs/{tag}_cp.json'
                    if p.exists():oo=read(p);verify(d,r['bank_rung'],ct,oo);keys.append(dict(stage=stage,intermediate_CP=True,output=pin(p),characters=sum(map(len,ct)),literal_reencrypts=True))
    resources += [dict(stage='Eye',host=r['host'],kind=r['kind'],case=r['case'],status=r['status'],peak_rss_bytes=r.get('peak_rss_bytes'),attempt_returncodes=r.get('attempt_returncodes',[])) for r in read(R/'EYE_VERDICTS1160.json')['rows']]
    measured=[r['peak_rss_bytes'] for r in resources if r.get('peak_rss_bytes') is not None];write(R/'RESOURCES1160.json',dict(records=resources,maximum_reported_solver_child_rss_bytes=max(measured) if measured else None,cap_bytes=6*1024**3,memory_guard_exits=sum(code==71 for r in resources for code in r.get('attempt_returncodes',[])),qualification='Own-child self-RSS measurements; no other-process data. MacOS setrlimit/ps denied. Native finite state is bounded and checks self RSS; CP has5500MiBparameter plus self-RSSguard. Peak values come from each returned solver child; no late Eye payload read.'))
    write(R/'SEED_REPLAY1160.json',dict(status='PASS',rows=rows,Eye_payload_reads=0,Eye_replay_receipt=pin(R/'EYE_REENCRYPTION1160.json')))
    write(R/'REENCRYPTION1160.json',dict(status='PASS',synthetic_keys=keys,count=len(keys),characters=sum(x['characters'] for x in keys),reduced_controls='AllSATkeyscheckedinlineagainstbothproductionandliteralencoder.',full_key_controls=pin(R/'FULLKEY_CONTROLS1160.json'),Eye=read(R/'EYE_REENCRYPTION1160.json'),Eye_payload_reads=0))
    pins=read(R/'PINS1160.json');checks=[]
    for ep in pins['files']:
        now=pin(ROOT/ep['path']);assert now==ep,(now,ep);checks.append(ep)
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    for ep in read(R/'PROTOCOL1160.json')['files']:
        assert pin(ROOT/ep['path'])==ep,ep
    for ep in read(R/'FREEZE1160.json')['solver_files']:assert pin(ROOT/ep['path'])==ep,ep
    gp=read(R/'GATE_PROTOCOL1160.json')
    if 'gate_controller' in gp:assert pin(ROOT/gp['gate_controller']['path'])==gp['gate_controller']
    for ep in gp.get('runtime_pins',[])+read(R/'FREEZE1160.json').get('runtime_pins',[]):assert pin(ROOT/ep['path'])==ep,ep
    write(R/'PRESERVATION1160.json',dict(status='PASS',historical_pins=checks,owner_rule_sha256=pins['owner_rule_sha256'],protocol_solver_pins_unchanged=True,Eye_freeze_pins_unchanged=True,shared_ledger_files_edited=False,other_clone_writes=False,protected_private_fixture_or_historical_Eye_answer_access=False,reservation_audit_metadata_overbreadth=read(R/'IMPLEMENTATION_CORRECTIONS1160.json')['reservation_glob_overbreadth'],helpers='Owned numerical children timed,serial,waited/reaped. ps denial logged; no other-process enumeration or intervention.',system_power_or_event_access=False))
    clock('stage5_replay_complete',seed_rows=len(rows),synthetic_keys=len(keys));return rows

def manifest():
    # Eye file hashes were finalized in the frozen Eye stage. Do not open/hash
    # those payloads here; use its committed pins and stat-only checks.
    eye=read(R/'EYE_GENERATED_PINS1160.json')['files'];eye_paths={str(ROOT/x['path']) for x in eye};files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        if str(p) in eye_paths:
            ep=next(x for x in eye if str(ROOT/x['path'])==str(p));assert p.stat().st_size==ep['bytes'];files.append(ep)
        elif p.is_relative_to(G/'eye') or p.name.startswith('eye_'):raise AssertionError(('UNRECORDED_EYE_FILE',str(p)))
        else:files.append(pin(p))
    import shlex
    ignore_cmd='/Users/vycdev/eyeloop/venv/bin/python -B -c '+shlex.quote("from pathlib import Path; p=Path('generated/pb1160'); p.mkdir(parents=True,exist_ok=True); (p/'.gitignore').write_text(chr(42)+chr(10))")
    write(R/'GENERATED_MANIFEST1160.json',dict(files=files,bytes=sum(p['bytes'] for p in files),Eye_hashes_reused_from_stage4=True,dependencies=dict(python=sys.version,numpy=__import__('importlib.metadata',fromlist=['version']).version('numpy'),ortools=__import__('importlib.metadata',fromlist=['version']).version('ortools'),compiler=read(R/'BUILD1160.json')['compiler']),seeds=read(R/'RESERVATIONS1160.json'),regeneration=[ignore_cmd,'python -B scripts/pb1160_admin.py compile','python -B scripts/pb1160_controls.py algebra; python -B scripts/pb1160_controls.py support_controls; python -B scripts/pb1160_controls.py full','python -B scripts/pb1160_count.py','Use committed SOURCES1160 URLs and exact hashes, then frozen PROTOCOL1160; fresh gate seeds must never be reused as fresh validation.','python -B scripts/pb1160_campaign.py generate pilot / run pilot / grade pilot','Gate and Eye require the recorded prospective freeze boundaries; original import must not be repeated as a new experiment.','/Users/vycdev/eyeloop/venv/bin/python -B scripts/pb1160_admin.py reproduce (timed historical input-only replay; usable after original run deadline; writes generated only)'],qualification='Retained local task-generated inputs,answers,solveroutputs andbuilds. No private fixture or historical puzzle answer; all new bulk stays ignored. Eye pins reused without later Eye payload hashing.'))

def report():
    p=ROOT/'notes/PBANK2_20261107.md';s=p.read_text().split('## Ladder and gate results')[0]
    ladder=read(R/'LADDER1160.json')['rows'];gate=read(R/'GATE1160.json') if (R/'GATE1160.json').exists() else dict(rows=[]);eye=read(R/'EYE_VERDICTS1160.json');gp=read(R/'GATE_PROTOCOL1160.json')
    lead='A complete legal Eye witness passed the report-only language score; inspect the retained witness before a readable-text claim.' if eye['readable_Eye_v3'] else '**No readable Eye text appeared.**'
    s=re.sub(r'UTC start[^\n]+\n',lead+'\n\nUTC start 2026-11-07T02:20:23Z; hard cap 12,600 conservative elapsed/awake seconds. All stages below are closed.\n',s,count=1)
    s+='\n## Ladder and gate results\n\n'
    s+='The pilot solver receives only ciphertext and the declared supplied dials/opening cribs. Inputs and outputs are pushed before the separate grading step opens answers. This is procedural separation in one executor, without a claim of OS secrecy or independent human blinding. CAPPED means UNKNOWN; unrun cases are explicit.\n\n|Host|Bank|Rung|Plant status / correct of 1027|Null status|Total call seconds|Verdict|\n|---|---|---|---|---|---:|---|\n'
    for r in sorted(ladder,key=lambda r:(LADDERSORT(r['ladder']),r['host'],r['bank_rung'])):
        plants=', '.join(f"{v['case']}:{v['status']}/{v['correct'] if v['correct'] is not None else 'unscored'}" for v in r['plants']);nulls=', '.join(v['status'] for v in r['nulls']);secs=sum(v.get('seconds') or 0 for v in r['plants']+r['nulls']);s+=f"|{r['host']}|{r['bank_rung']}|{r['ladder']}|{plants}|{nulls}|{secs:.3f}|{r['verdict']}|\n"
    s+='\nC49 supplies 441 named characters across 9 messages; C24 supplies 216 and C12 supplies 108, including repeated shared prefixes. These are supplied opening oracles, not ciphertext-only recovery.\n\n'
    s+='\nL* by host (most ciphertext-only powered opening rung): '+json.dumps(gp.get('Lstar_by_host',{}),sort_keys=True)+'. D supplies the canonical dial values and does not authorize a ciphertext-only or opening-crib gate.\n\n'
    if gate['rows']:
        for r in gate['rows']:s+=f"{r['host']} / {r['bank_rung']} / {r['ladder']}: **{r['verdict']}**, {r['successes']}/4 owner-rule successes; correct counts "+', '.join(str(p['correct']) for p in r['plants'])+'; nulls '+', '.join(n['status'] for n in r['nulls'])+'. '+('This is the weaker opening-crib gate.' if r['ladder']!='CO' else 'This is a ciphertext-only gate.')+'\n\n'
    else:s+='No FULL_POWERED opening/ciphertext rung: no gate cases were generated.\n\n'
    s+='## One frozen Eye legality run\n\nFREEZE1160 was pushed before the single original 933/959 framed input import. No Eye input was read, hashed or fitted in stages 0–3. An opening-crib gate only authorizes its frozen new1869 draft; no Eye crib menu is invented here. All full legality calls below have unknown R2 banks and dials.\n\n|Host|Eye|Copy-preserving parent nulls|iid random|Opening-conditioned random|\n|---|---|---|---|---|\n'
    def show(x):return 'SAT/UNSAT/CAPPED/unrun='+str(x['counts'].get('SAT',0))+'/'+str(x['counts'].get('UNSAT',0))+'/'+str(x['counts'].get('CAPPED',0))+'/'+str(x['unrun'])+f"; run={x['run']}/{x['expected']}"
    for r in eye['summary']:s+='|'+r['host']+'|'+'|'.join(show(r[k]) for k in ['Eye','Eye_parent_null','iid','opening_conditioned'])+'|\n'
    blocked_R1=[r for r in eye['rows'] if r['kind']=='Eye' and r['bank_rung']=='R2' and r['status']!='SAT']
    if blocked_R1:s+='R1 actual-input calls were not invoked for '+', '.join(r['host'] for r in blocked_R1)+' because the frozen R2-SAT prerequisite was not met. This is an eligibility rule, not an R1 solver rejection.\n\n'
    if not eye['first_death_brackets']:s+='No first-death bracket was scheduled under the frozen plan: neither full parent call supplied the proved UNSAT upper endpoint required by that routine. Capped parents do not provide such an endpoint, and no horizon or exclusion is inferred.\n\n'
    capped=sum(r['status']=='CAPPED' for r in eye['rows']);s+=f'\nEye-stage CAPPED calls: **{capped}**. '+('A complete Eye witness passed the frozen report-only language score; inspect EYE_VERDICTS1160 before any readable-text claim.\n\n' if eye['readable_Eye_v3'] else '**No readable Eye text appeared.**\n\n')
    for r in eye['first_death_brackets']:s+=f"{r['host']} first-death bracket: proved SAT lower {r['lower_SAT']}, proved UNSAT upper {r['upper_UNSAT']}, exact first death {r['exact_first_death']}.\n\n"
    s+='A settled UNSAT shared with random text excludes only this frozen key set and is not mechanism evidence. A capped actual-input call supplies no every-bank exclusion. The relaxation counts are not substituted for solver verdicts. No new cipher SIGNAL or Tier2 promotion follows from synthetic power, a weak crib gate, or these caps.\n\n## Replay, timing and delivery\n\n'
    replay=read(R/'SEED_REPLAY1160.json');keys=read(R/'REENCRYPTION1160.json');s+=f"Synthetic seed replay passes {len(replay['rows'])} plant/null records. Independent re-encryption passes {keys['count']} selected synthetic keys / {keys['characters']} characters, in addition to all reduced/full-key controls and every Eye-stage witness checked inside stage 4. Eye null/random seeds replay inside that same stage; closeout reuses their pins without another Eye payload read. GENERATED_MANIFEST1160 records retained ignored bulk, hashes, dependencies and regeneration boundaries.\n\n"
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();s+=f'UTC start **{START.isoformat()}**; report snapshot **{elapsed:.3f} conservative elapsed/awake seconds**, hard cap 12600. See CLOCK1160 for stage checkpoints. Each principal stage, prospective input/output boundary and FREEZE1160 is committed and pushed, with the staged artifact-budget check. Stage2 grading was timestamped at 7505.508 seconds, 5.508 seconds beyond its planned 2h05 target; scientific calls were capped/truncated at the stage limit, and Git/grading overhead crossed that target. All work remains inside the 12600-second hard cap. The sandbox-denied ps/setrlimit prechecks, corrected pre-freeze A27 normalization, one early task-bytecode cache outside generated (moved into generated/pb1160/cache), and reservation-glob overbreadth into preservation metadata receipts are retained in IMPLEMENTATION_CORRECTIONS1160. The reservation reader is narrowed; its original inventory remains preserved. No packet/key/truth/answer or working-script file was opened by that audit, and it supplied only book IDs/hashes to the freshness audit. Only task-owned files and this pending row file are changed; lane 1 owns shared ledgers/maps, so no map build is run. Historical pins and the 98% plus proven-equivalence owner rule remain unchanged.\n\n'
    principal={}
    for stage in ['pilot','gate']:
        sp=R/f'{stage.upper()}_OUTPUT_SEAL1160.json'
        principal[stage]=dict(collections.Counter(r['call']['status'] for r in read(sp)['rows'])) if sp.exists() else {'NO_ELIGIBLE_GATE':1}
    principal['Eye']=dict(collections.Counter(r['status'] for r in eye['rows']))
    budget_rows=[]
    for stage in ['pilot','gate']:
        sp=R/f'{stage.upper()}_OUTPUT_SEAL1160.json'
        if not sp.exists():continue
        for r in read(sp)['rows']:
            c=r['call']
            if 'input' not in c:continue
            x=read(ROOT/c['input']['path']);nominal=900 if stage=='pilot' and r['bank_rung']=='R2' and r['ladder']=='CO' and r['kind']=='plant' and r['case']==0 else 600
            budget_rows.append(dict(stage=stage,host=r['host'],bank_rung=r['bank_rung'],ladder=r['ladder'],kind=r['kind'],case=r['case'],status=c['status'],nominal_cap_seconds=nominal,requested_seconds=x['seconds'],elapsed_seconds=c['seconds'],stage_deadline_truncated=x['seconds']<nominal-.01))
    budget_rows += [dict(stage='Eye',host=r['host'],bank_rung=r['bank_rung'],kind=r['kind'],case=r['case'],status=r['status'],nominal_cap_seconds=r['declared_seconds'],requested_seconds=r.get('requested_seconds'),elapsed_seconds=r.get('seconds'),stage_deadline_truncated=r.get('requested_seconds',r['declared_seconds'])<r['declared_seconds']-.01) for r in eye['rows']]
    write(R/'CALL_BUDGETS1160.json',dict(rows=budget_rows,qualification='Stage deadlines may truncate a call below its declared per-call maximum. Such partial CAPPED calls are not full-budget benchmarks, and never exclusions. Unrun cases remain unrun.'))
    partial=[r for r in budget_rows if r['stage_deadline_truncated']]
    if partial:s+='Stage-deadline-truncated calls (not full-budget benchmarks): '+', '.join(f"{r['stage']}/{r['host']}/{r.get('ladder',r['kind'])}/{r['kind']}{r['case']}={r['requested_seconds']:.3f}s" for r in partial)+'; see CALL_BUDGETS1160.\n\n'
    total_capped=sum(x.get('CAPPED',0) for x in principal.values());write(R/'CALL_SUMMARY1160.json',dict(principal_statuses=principal,principal_CAPPED_calls=total_capped,definition='Counts complete frozen calls; native caps that continued to CP inside the same call are not double-counted. Development caps are separate in DEVELOPMENT1160/CP_DEVELOPMENT1160.'))
    s+=f'Principal CAPPED calls across ladder, gate and Eye stages: **{total_capped}**. Internal native caps followed by CP completion are not double-counted.\n\n'
    resource=read(R/'RESOURCES1160.json');s+=f"Maximum reported solver-child RSS: {resource['maximum_reported_solver_child_rss_bytes']/1024**2:.3f}MiB; memory-guard exits: {resource['memory_guard_exits']}.\n\n"
    s+='NEXT: Build a chronological solver for the unknown letter bank with dials supplied, using matching across messages, and validate it on fresh R2 plants.\n\n'
    s+='Receipts: [algebra](../results/pbank2_1160_20261107/ALGEBRA1160.json), [support controls](../results/pbank2_1160_20261107/SUPPORT_CONTROLS1160.json), [counting](../results/pbank2_1160_20261107/BANKFREE_COUNT1160.json), [ladder](../results/pbank2_1160_20261107/LADDER1160.json), [gate](../results/pbank2_1160_20261107/GATE1160.json), [freeze](../results/pbank2_1160_20261107/FREEZE1160.json), [Eye verdicts](../results/pbank2_1160_20261107/EYE_VERDICTS1160.json), [replay](../results/pbank2_1160_20261107/SEED_REPLAY1160.json).\n'
    p.write_text(s)
    pending=ROOT/'notes/pending/step1160_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
    statuses='; '.join(r['host']+': '+show(r['Eye']) for r in eye['summary']);lg=', '.join(r['host']+'/'+r['bank_rung']+'/'+r['ladder']+':'+r['verdict'] for r in gate['rows']) or 'no gate'
    pending_rows=[]
    for er in eye['summary']:
        host=er['host'];gr=next((g for g in gate['rows'] if g['host']==host),None);gtext=(gr['bank_rung']+'/'+gr['ladder']+' '+gr['verdict']+' '+str(gr['successes'])+'/4') if gr else 'no eligible gate'
        pending_rows.append('|2026-11-07|1|'+host+' paid unknown letter banks R1/R2|'+gtext+'; Eye '+show(er['Eye'])+'; parent nulls '+show(er['Eye_parent_null'])+'; iid '+show(er['iid'])+'; conditioned '+show(er['opening_conditioned'])+'. R1 fallback budgets were stage-limited. No readable Eye text.|[PBANK2](../PBANK2_20261107.md)|')
    pending.write_text('# Step1160 PBANK2 Tier1 rows\n\n|Date|Tier|Idea|Result|Evidence|\n|---|---|---|---|---|\n'+'\n'.join(pending_rows)+'\n\nBoth clocks recovered all four fresh planted texts exactly when given the first 49 characters of each message. The Eye legality tests and all controls are reported with capped and unrun calls kept explicit; no readable Eye text appeared.\n')


def LADDERSORT(s):return ['D','C49','C24','C12','CO'].index(s)
if __name__=='__main__':
    if sys.argv[1]=='close':
        clock('stage5_before');manifest();report();clock('stage5_complete');processes('stage5_finish');checkpoint('stage5 seed replays physical witnesses manifest report and pending rows')
    else:globals()[sys.argv[1]]()
