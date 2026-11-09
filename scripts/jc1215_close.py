"""Compact research note, owned artifact budget and final checkpoint."""
from jc1215_common import *
def main():
    c=clock('closeout');watch(True);publication()
    s=read(job_path()/'PROGRESS.json');resources=[read(p) for p in R.glob('RESOURCE_*.json')]
    assert all(x['reaped'] for x in resources)
    generated=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='.gitignore' and '/cache/' not in str(p)]
    dump('GENERATED_MANIFEST1215',dict(utc=utc(),files=generated,regenerate=['python -B scripts/jc1215_stage0.py','python -B scripts/jc1215_root_build.py','python -B scripts/jc1215_roots.py','python -B scripts/jc1215_prepare.py','python -B scripts/jc1215_first_trace.py','python -B scripts/jc1215_campaign.py','python -B scripts/jc1215_tail.py'],python=PY,dependencies='Python3.12 standard library and clang++; frozen1206 decoder and independent detector; public Gutenberg text pins in RESERVATIONS1215',bulk_ignored=True))
    lines=['# JOBCONTRAST — step1215, lane3','','No readable Eye text appeared. This executor opened no Eye ciphertext packet and performed no Eye fit; it read the named frozen verdicts and permitted structural parents. Synthetic SAT returns are physical puzzle solutions, not new gate credit.','',f'Start **{START.isoformat()}**; hard deadline **{DEADLINE.isoformat()}**. UTC elapsed is charged as awake time on the owner-declared nonsleeping Mac. A 1200s closeout reserve is enforced before every numerical child. Final evidence checkpoint: {c["charged_awake_seconds"]:.3f}s charged; {c["remaining_seconds"]:.3f}s unused before closeout Git operations.','',f'One numerical worker and one native thread, 6GiB child memory cap; {len(resources)} owned children, all reaped. Peak monitored RSS {max((x["peak_rss_bytes"] for x in resources),default=0)/1024**2:.2f}MiB; peak threads {max((x["peak_threads"] for x in resources),default=0)}. Free disk is checked before each child and with ten-minute job watches; nothing launches below5GiB. All task bulk, temp and caches are under ignored generated/jc1215/.','', 'PINS1215 verifies LONG_DECODER_FREEZE1206, FREEZE_JOB1210, the frozen binaries and published BEATTY17 freeze. PINS_ADAPTERS1215 additionally verifies every runtime adapter pin. RESERVATIONS1215 audits1204–1214 active metadata and reserves four fresh English books and seeds1215000000–1215999999. This is an English diagnostic panel; no bilingual or globally unseen-source claim.','',f'Latest job state: **{Path("/Users/vycdev/eyeloop/longjob/state").read_text().strip()}**, phase **{s["phase"]}**, **{len(s["completed"])} completed calls**, **{s["Eye_imports"]} Eye imports**. Effective absolute deadline remains **{s.get("effective_deadline_utc")}**. The job clone was read only throughout.','', '|Design|Gate|Eye and parents|','|---|---|---|']
    for name in ['M1_BEATTY17','M1_STERN17','M1_COSTAS19']:
        d=s['designs'].get(name,{});g=d.get('gate',{});eye=d.get('Eye',{});rr=eye.get('rows',[])
        gate=str(g.get('status','PENDING'))+' '+str([x.get('correct') for x in g.get('plant_grades',[])])
        ee='; '.join(x['tag']+':'+x['status']+f' ({x.get("seconds",0):.3f}s)' for x in rr) or 'PENDING; no completed Eye result'
        lines.append(f'|{name}|{gate}|{ee}|')
    pub=read(R/'PUBLICATION1215.json') if (R/'PUBLICATION1215.json').exists() else dict(rows=[])
    lines+=['','Publication duty: '+json.dumps(pub['rows'],separators=(',',':'))+'. Every actual publication uses the unchanged m1r1210_publish.py sealed-output/resource verifier. Gate failure publishes nothing. Worker pickup requires a source Git object and a recorded Eye launch. No adopted request was needed unless an ADOPTION1215 receipt is present.','', '|Packet|Outer tuples|Prefilter rejected|Prefilter survivors|Offset nodes|Plaintext branches|','|---|---:|---:|---:|---:|---:|']
    for name in ['M1_BEATTY17','M1_STERN17']:
        p=R/f'ROOT_LOCATION1215_{name}.json'
        if not p.exists():continue
        f=read(p);packets=[('Eye '+name,f['Eye_existing_receipt'])]+[(f'parent{i} '+name,x['frozen']) for i,x in enumerate(f['parents']) if x.get('frozen')]
        for label,x in packets:lines.append('|'+label+'|'+ '|'.join(str(x.get(k)) for k in ['global_settings','prefilter_rejected','relaxation_survivors','nodes','branches'])+'|')
        lines+=['',f'{name}: same broad root/offset-pruning stage as parents = **{f["same_stage_as_parents"]}**; identical counts = **{f["same_counts_as_parents"]}**. Instrumented parent counters match frozen receipts in {sum(bool(x["exact_counter_agreement"]) for x in f["parents"])}/{len(f["parents"])} replays. Full first-empty-domain histograms and offset-domain/Hall rejection counts are in ROOT_LOCATION1215_{name}; scalar first-outer traces, if completed, are in FIRST_CONSTRAINT1215_{name}. Offset nodes are not plaintext branches or certified first-death cells. The exact Eye first-empty cell is unobserved: its frozen output omits that trace, and the task forbids replay on Eye bytes.','']
    lines+=['|Legal panel|Result|Physical re-encryption|','|---|---|---|']
    contrasts=[]
    for name in ['M1_BEATTY17','M1_STERN17']:
        p=R/f'EYE_CONTRAST1215_{name}.json'
        if not p.exists():continue
        f=read(p);contrasts.append((name,f));lines.append(f'|{name}|EYE_CONTRAST1215={f["EYE_CONTRAST1215"]}; '+str([x['status'] for x in f['rows']])+'|'+str([x.get('all_nine_reencrypted',False) for x in f['rows']])+'|')
    for name,f in contrasts:
        lines+=['',f'{name} frozen1800s panel:']
        for r in f['rows']:
            feat=r.get('features',{});lines.append(f'- {r["tag"]}: {r["status"]}, {r.get("seconds")}s, depth {r.get("depth")}; {feat.get("map_passages")}/18 Eye map passages, {feat.get("opening_equality_cells")}/{feat.get("opening_required_cells")} opening equality cells, {feat.get("opening_pairs_exact")}/36 exact opening forks, {feat.get("E1_W1_mask_matches")}/49 mask positions.')
    roots={}
    for p in sorted(R.glob('ROOT_LOCATION1215_M1_*.json')):
        a=read(p);roots[p.stem]=dict(receipt=pin(p),same_stage=a['same_stage_as_parents'],same_counts=a['same_counts_as_parents'],parent_replays=len(a['parents']),exact_counter_agreement=sum(bool(r['exact_counter_agreement']) for r in a['parents']))
    dump('ROOT_LOCATION1215',dict(utc=utc(),designs=roots,Eye_bytes_opened=0))
    feature_files=sorted(R.glob('FEATURE1215_*.json'))
    if feature_files:
        lines+=['','|Feature construction|Constructed|Decoder verdicts|','|---|---|---|']
        for p in feature_files:
            ff=read(p);rr=ff['rows'];built=[r for r in rr if r.get('physical_reencryption_cells')==1027];lines.append(f'|{p.stem}|{len(built)}/{len(rr)}; '+str([r.get('construction') for r in rr])+'|'+str([r.get('status','NOT_CONSTRUCTED') for r in rr])+'|')
        lines+=['','Feature construction uses fresh fixed legal naming/affine keys, constant tau1, retained fresh prose outside the public passage/mask cells and opening-equivalent cells. CP-SAT constructs only synthetic glyphs, with exact bijective equality patterns, at least3repeated glyph positions and at most25% literal agreement per passage. Any construction INFEASIBLE result is conditional on that key and retained prose, not proof of full-design illegality; construction UNKNOWN/CAPPED is not rejection. Every constructed packet is independently physically verified, sealed, and decoded with the unchanged1800s R binary.']
    if (R/'TAIL1215.json').exists():
        t=read(R/'TAIL1215.json');lines+=['','Feature additions: '+json.dumps(t,separators=(',',':'))+'. Clock alignment and literal-copy failure concern the specified sufficient construction, not all legal BEATTY17 ciphertext-isomorphism explanations.']
    elif not feature_files:lines+=['','Feature-addition tail: not yet reached or not admitted before closeout; see clock and per-call admission receipts.']
    else:lines+=['','The feature construction/decoder receipts above record each reached feature. No full-design illegality follows from a fixed-key construction failure or a capped search.']
    failed=(R/'FAILED_CONTROL1215.json').exists()
    lines+=['',f'FAILED_CONTROL = {failed}. A completed UNSAT on a certified legal positive stops Eye-meaning claims; no capped call is called rejection. Design-legal controls passing the root distinguish the exposed host behavior from an automatic ban on the Eye framing. They do not recover Eye plaintext, independently re-prove the original solver, or exclude a wider cipher family.','', 'No edits to shared ledger, README, AGENTS, research-map, other pending files or shared solver sources. No private fixture/scratch search, historical answer, game/Steam/account/login, external research post/contact, other-process intervention, system/power settings or event logs. Source publication Git housekeeping is the explicitly authorized exception to task-local output paths.','', 'Compact receipts: results/jobcontrast_1215_20261109/. Bulk hashes and exact regeneration commands: GENERATED_MANIFEST1215. Every stage was checkpointed and pushed; the artifact-budget checker runs on staged own changes.']
    readable=[(n,r) for n,d in s['designs'].items() for r in d.get('Eye',{}).get('rows',[]) if r.get('readable') and not '_null' in r.get('tag','')]
    if readable:
        lines[2]='Readable Eye text appeared in a separately gated long-job result. This foreground executor opened no Eye ciphertext packet and performed no Eye fit; it collected the authorized result receipt.'
        for n,r in readable:lines+=['',n+' selected legal plaintext (job independently re-encrypted all nine bodies):','```text',*r.get('plaintext',[]),'```']
    (ROOT/'notes/JOBCONTRAST_20261109.md').write_text('\n'.join(lines)+'\n')
    summary='; '.join(n+':'+f['EYE_CONTRAST1215']+' '+str([r['status'] for r in f['rows']]) for n,f in contrasts)
    pending='| Tier | Step | Direction | Result | Evidence |\n|---|---|---|---|---|\n'+f'|1|1215|BEATTY17 design-legal root contrasts|{summary}; no Eye bytes or fit, no readable Eye text; caps UNKNOWN|notes/JOBCONTRAST_20261109.md; results/jobcontrast_1215_20261109/|\n'+f'|1|1215|BASEPRE publication duty|{s["phase"]}, {len(s["completed"])} completed calls, {s["Eye_imports"]} Eye imports; publications and pickups in PUBLICATION1215|results/jobcontrast_1215_20261109/JOBWATCH1215.json|\n\n'+f'Design-legal synthetic controls tested the Eye framing within the frozen decoder; {summary}. The BASEPRE job remains under its original deadline, and every new passing gate is source-published before its corresponding Eye call; no readable Eye text appeared.\n'
    if readable:pending=pending.replace('no readable Eye text','readable Eye text collected in the gated job result').replace('no readable Eye text appeared','readable Eye text appeared')
    (ROOT/'notes/pending').mkdir(exist_ok=True);(ROOT/'notes/pending/step1215_IDEAS_ROWS.md').write_text(pending)
    dump('FINISH1215',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),charged_awake_seconds=c['charged_awake_seconds'],unused_seconds=c['remaining_seconds'],resources=len(resources),all_children_reaped=True,Eye_bytes_opened=0,readable_Eye=bool(readable),FAILED_CONTROL=failed,job_phase=s['phase'],job_completed=len(s['completed']),job_Eye_imports=s['Eye_imports']))
    checkpoint('final note pending Tier1 rows sealed artifacts and budget')
if __name__=='__main__':main()
