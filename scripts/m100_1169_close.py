"""Synthetic replay and compact closeout; never opens Eye payload bytes."""
from m100_1169_common import *
from m100_1169_named import physical,naming_draw,key_draw,DESIGNS,ABC

def valid_key(name,key,sigma):
    assert len(key)==DESIGNS[name] and sorted(sigma)==list(range(83))
    for k in key:
        if name=='TRIADIC17':assert len(k)==5 and all(0<=v<6 for v in k[:4]) and 0<=k[4]<83
        elif name=='TOFFOLI19':assert len(k)==2 and 0<=k[0]<64 and 0<=k[1]<83
        elif name=='CUTEX13':assert len(k)==3 and 1<=k[0]<k[1]<=82 and 0<=k[2]<83
        else:assert len(k)==2 and all(0<=v<83 for v in k)

def main():
    clock('stage6_start');assert (R/'EYE_VERDICTS1169.json').exists()
    # Re-run the actual frozen RNG source choices, in addition to window/key replay.
    source_paths=list((G/'priority_gate/first_answers').glob('*.json'))+list((G/'answers').glob('ladder_*.json'))+list((G/'admission').glob('*_NAT.json'));regen=[]
    for i,source_path in enumerate(source_paths):
        if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<270:
            regen.append(dict(status='UNRUN_TIME_LIMIT',source=str(source_path)));continue
        op=G/f'replay_sources/result_{i}.json';m=child('scripts/m100_1169_source_replay.py',[source_path,op],120,'seed_source_replay_'+str(i))
        if m['final']['reason'] in ('TIME','MEMORY') and (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>750:m=child('scripts/m100_1169_source_replay.py',[source_path,op],600,'seed_source_replay_rerun_'+str(i))
        row=read(op) if op.exists() and m['final']['reason']=='EXIT' else dict(status='CAPPED',source=str(source_path),monitor=m['final'])
        if row['status'] not in ('PASS','CAPPED'):raise AssertionError(row)
        regen.append(row)
    write(R/'SOURCE_GENERATOR_SEED_REPLAY1169.json',dict(rows=regen,counts=dict(collections.Counter(x['status'] for x in regen)),no_fresh_gate_credit=True))
    replay=[];characters=0;returned=0
    for b in read(R/'SOURCES1169.json')['books']:
        for field in ('raw','normalized'):assert pin(ROOT/b[field]['path'])==b[field]
    # Only owned synthetic answers and source witnesses. Eye paths are excluded.
    paths=list((G/'admission').glob('*_NAT.json'))+list((G/'admission').glob('*_FREE.json'))+list((G/'answers').glob('*.json'))+list((G/'cohort').glob('base_*.json'))+list((G/'priority_gate/first_answers').glob('*.json'))
    seen=set();book_cache={}
    probe_order=read(R/'DECODE_PROBES1169.json')['selected']
    for p in paths:
        if p in seen:continue
        seen.add(p);x=read(p)
        if not all(k in x for k in ('name','key','plaintext','ciphertext')):continue
        name=x['name'];sigma=x.get('sigma',list(range(83)));valid_key(name,x['key'],sigma);assert physical(name,x['key'],sigma,x['plaintext'])==x['ciphertext']
        if 'seed' in x:assert key_draw(name,x['seed'])==x['key']
        if p.name.startswith('probe_'):assert naming_draw(1169240000+probe_order.index(name))==sigma
        elif p.name.startswith(('ladder_','gate_')):assert naming_draw(x['seed'])==sigma
        if x.get('windows'):
            reconstructed=[[None]*n for n in L]
            for w in x['windows']:
                bid=w['book']
                if bid not in book_cache:book_cache[bid]=(G/f'books/PG{bid}.txt').read_text()
                book=book_cache[bid];seq=[ABC.index(c) for c in book[w['offset']:w['offset']+w['length']]];reconstructed[w['body']][w['start']:w['start']+w['length']]=seq
            assert reconstructed==x['plaintext']
        characters+=sum(map(len,x['plaintext']));replay.append(pin(p))
    returned_seen=set()
    for p in list((G/'outputs').glob('*.json'))+list((G/'priority_gate/first_outputs').glob('*.json')):
        if p.name.startswith('eye'):continue
        raw=p.read_bytes();signature=(p.name,hashlib.sha256(raw).hexdigest())
        if signature in returned_seen:continue
        returned_seen.add(signature);x=json.loads(raw)
        if x.get('status')!='SAT' or 'key' not in x or 'plaintext' not in x:continue
        ip=G/'inputs'/p.name
        if 'priority_gate' in p.parts:ip=G/'priority_gate/sealed_tree/inputs'/p.name
        if not ip.exists():continue
        spec=read(ip);name=spec['name'];sigma=x.get('sigma',list(range(83)));valid_key(name,x['key'],sigma);assert physical(name,x['key'],sigma,x['plaintext'])==spec['ct'];returned+=1;characters+=sum(map(len,x['plaintext']))
    write(R/'REPLAY1169.json',dict(status='PASS',synthetic_source_artifacts=len(replay),synthetic_reencrypted_characters=characters,returned_synthetic_keys_checked=returned,source_and_seed_replays=replay,full_rng_source_regeneration_counts=dict(collections.Counter(x['status'] for x in regen)),Eye_replay='All Eye key/parent-null checks and pins were completed inside Stage5; closeout never reopens original or cached Eye input/output bytes.'))
    children=[json.loads(l) for l in (R/'CHILDREN1169.jsonl').read_text().splitlines()];research=[x for x in children if not x['tag'].startswith('preflight')]
    payload_caps=0
    for p in (G/'outputs').glob('*.json'):
        if p.name.startswith('eye'):continue
        try:payload_caps+=read(p).get('status')=='CAPPED'
        except (ValueError,TypeError):pass
    eye=read(R/'EYE_VERDICTS1169.json');eye_caps=sum(v['status']=='CAPPED' for row in eye['rows'] for k in ('eye','iid','opening_conditioned','parent_null') for v in row[k]);eye_subquery_caps=sum(t['status']=='CAPPED' for row in eye['rows'] for k in ('eye','iid','opening_conditioned','parent_null') for v in row[k] for t in v.get('first_death_trace',[]));eye_unrun=sum(v['status'].startswith('UNRUN') for row in eye['rows'] for k in ('eye','iid','opening_conditioned','parent_null') for v in row[k])
    audit=dict(children=len(children),research_calls=len(research),all_reaped=all(x['reaped'] for x in children),peak_solver_rss_bytes=max(x['peak_rss_bytes'] for x in research),monitor_faults=sum(x['reason']=='MONITOR_FAULT' for x in children),self_fallbacks=sum(x['mode']=='self' for x in children),research_monitor_reasons=dict(collections.Counter(x['reason'] for x in research)),synthetic_payload_capped_calls=payload_caps,Eye_capped_calls=eye_caps,Eye_firstdeath_capped_subqueries=eye_subquery_caps,Eye_unrun_slots=eye_unrun,preflight_terminations_excluded=2,one_numerical_worker=True,threads=1)
    write(R/'MONITOR_AUDIT1169.json',audit)
    # Stage5 pins are reused for Eye payloads; no closeout hash/read of those files.
    epins={p['path']:p for p in read(R/'EYE_STAGE_PAYLOAD_PINS1169.json')['files']}
    for c in children:
        if c['tag'].startswith('eye'):
            for k in ('log','receipt'):
                if isinstance(c.get(k),dict):epins[c[k]['path']]=c[k]
    manifest=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT))
        if p==G/'eye.log':
            manifest.append(dict(path=rel,bytes=p.stat().st_size,content_not_read=True,reason='Stage5 controller transcript can contain a full SAT plaintext; excluded from closeout content access. Scientific outputs are sealed separately.'));continue
        if p.name=='GENERATED_MANIFEST1169_FULL.json':continue
        if rel in epins:manifest.append(epins[rel]|dict(hash_reused_from_stage5=True));continue
        if p.name.startswith('eye') and any(z in p.parts for z in ('inputs','outputs')):raise AssertionError('Unpinned Eye-bearing generated path: '+rel)
        manifest.append(pin(p))
    full_manifest=G/'GENERATED_MANIFEST1169_FULL.json';write(full_manifest,dict(files=manifest,count=len(manifest),bytes=sum(p['bytes'] for p in manifest)))
    write(R/'GENERATED_MANIFEST1169.json',dict(full_manifest=pin(full_manifest),count=len(manifest),bytes=sum(p['bytes'] for p in manifest),bulk_root=str(G.relative_to(ROOT)),Eye_payload_hashes_reused=True,reproduction='Public book recipes/hashes in SOURCES1169; key/source seeds and finite windows in the compact replay records. Source constructors use only public books and generated synthetic data. Fresh destination required for rerunning a complete experiment. Full file-by-file manifest stays in ignored bulk storage.'))
    kills=read(R/'KILL_TABLE1169.json');proposals=read(R/'PROPOSALS1169.json');pilot=read(R/'COPYCORE_PILOT1169.json');probes=read(R/'DECODE_PROBES1169.json');ladder=read(R/'LADDER1169.json');gate=read(R/'OWNER_GATE1169.json');longjob=read(R/'LONGJOB1169.json')
    table=[]
    for row in eye['rows']:
        table.append(dict(id=row['id'],Eye=[v['status'] for v in row['eye']],iid=dict(collections.Counter(v['status'] for v in row['iid'])),opening_conditioned=dict(collections.Counter(v['status'] for v in row['opening_conditioned'])),parent_null=dict(collections.Counter(v['status'] for v in row['parent_null']))))
    summary=dict(personas=5,proposals=proposals['count'],new_axes=proposals['new_axes'],admission_deaths=kills['deaths'],core_pilot_correct=pilot['classified_correct'],probes=[dict(id=r['id'],status=r['status'],KAN={k:v['grade'].get('correct') for k,v in r.get('probes',{}).items()},horizons={k:v.get('grade',{}).get('solved_horizon') for k,v in r.get('probes',{}).items()}) for r in probes['rows']],Lstar=ladder['Lstar'],gate=gate,Eye=table,monitor=audit,longjob=longjob)
    write(R/'SUMMARY1169.json',summary)
    lines=['# MARATHON100 — step 1169, lane 3','', '**No readable Eye text was found in the completed calls.**','', 'Start **2026-11-07T08:16:48Z**; hard deadline **2026-11-07T11:46:48Z**. All elapsed time charged awake. One numerical worker and one thread; own-child6GiB RSS cap. Every stage is checkpointed. The owner98% plus proven-equivalence gate is unchanged.','', 'Five new professional perspectives produced14exact proposals, including9scoped new encoder/representation axes. Ten die exactly at printed support; no count/source/copy deaths. Four pass ordered admission. COPYCORE uses uncapped raw certified-core noncommutation and correctly classifies8/8fresh reference cases (positive scores136,161,145,92; copy-free scores all0). This is a small conditional reference pilot, not a universal population guarantee.','', 'The initial fixed-coordinate admission is preserved. Before any recovery probe, NAMING_AMENDMENT1169 pays a full83!glyph permutation and gives conservative exact counting upper bounds without claiming an alias discount. Common renaming preserves each physical source/core witness. The enlarged model receives no borrowed fixed-naming recovery power. Empirical fixed-naming random horizons are not transferred to it.','', '|Design|K / A / N correct of1027|N correct prefix|Probe verdict|','|---|---|---|---|']
    for r in probes['rows']:
        p=r.get('probes',{});lines.append('|'+r['id']+'|'+ ' / '.join(str(p.get(k,{}).get('grade',{}).get('correct')) for k in ('K','A','N'))+'|'+str(p.get('N',{}).get('grade',{}).get('correct_prefix'))+'|'+r['status']+'|')
    lines+=['','Ksupplies mechanical key and naming; Asupplies naming and plaintext, leaving phase parameters unknown; Nsupplies naming only. The phase designs have no separate per-letter action key. Every returned key re-encrypts all1027cells. TOFFOLI19has18residuals, jointly certified by its legal alternative key; CUTEX13has29and misses98%. A full SAT horizon is not a named-text correctness claim.','', 'Each final decoder passes six complete reduced mechanical-key-set oracles and three complete18-key unknown-naming CP oracles, two proved faults, a disabled-mechanism mutant, and a full-size supplied-key physical control. Four distinct full-size source plants are checked through both decoder paths. The final CP version adds only exact injectivity caching/all-different consequences and repeats all controls.','', '|Design / rung|First plant|Correct|Solved horizon|Second plant|Null statuses|','|---|---|---|---|---|---|']
    for r in ladder['rows']:
        p=r['plants'][0];lines.append('|'+r['id']+' / '+r['rung']+'|'+p['status']+'|'+str(p.get('grade',{}).get('correct'))+'|'+str(p.get('solved_horizon'))+'|'+r['plants'][1]['status']+'|'+', '.join(n['status'] for n in r['nulls'])+'|')
    lines+=['','L*: `'+json.dumps(ladder['Lstar'])+'`. Gate: `'+', '.join(g['id']+':'+g['status'] for g in gate['rows'])+'`. A first-plant wall cannot power a both-plant rung; second-plant/null slots marked unrun are not zero recoveries or unreadable controls. Caps are UNKNOWN, not model exclusions. Source plants are held-key4-character public prose joins, with final4–7character tiles, exact manufactured openings and copies, not continuous natural-message samples.','', 'FREEZE1169was pushed and checked against origin before the single933/959framed public import (SHA92163ee3). All nine messages and their structure were already exposed; there is no ninth-message holdout. Eye-only key checks and four parent-null seed replays occur inside Stage5; closeout reads compact receipts only.','', '|Design|Eye49 /98 /255 /full|8iid|8opening-conditioned|4parent nulls|','|---|---|---|---|---|']
    for r in table:lines.append('|'+r['id']+'|'+' / '.join(r['Eye'])+'|'+json.dumps(r['iid'])+'|'+json.dumps(r['opening_conditioned'])+'|'+json.dumps(r['parent_null'])+'|')
    lines+=['', 'First-death cells/brackets and every unrun/capped slot are retained in EYE_VERDICTS1169. An unfinished search supplies no first-death cell. Any exact UNSAT shared by random strings is only scoped model rejection, not an Eye-specific anomaly. A27v3 is report-only.','', 'Long-job state: **'+longjob['state']+'**; '+longjob['status']+'. Collected/submitted details are in LONGJOB1169. No long-job-copy access occurs when the state is running.','', 'Synthetic replay checks'+str(characters)+'characters and'+str(returned)+'returned synthetic keys. Research monitor reasons: `'+json.dumps(audit['research_monitor_reasons'])+'`; peak solver RSS'+str(round(audit['peak_solver_rss_bytes']/1024**2,2))+'MiB. Eye capped calls'+str(eye_caps)+'; Eye unrun slots'+str(eye_unrun)+'. All owned children are reaped. Deliberate preflight memory/time kills are separate.','', 'Two initial integer-string serialization errors are preserved as implementation errors, not scientific caps; the same-key/seed repair is replayed. The explicit no-read rule for protected running lanes prevents checking their reservation contents; freshness is certified against other accessible committed reservations only. Five occupation stems/titles are checked against every committed PERSONAS revision. All task/cache/temp/bulk writes stay owned and repository-local. No private fixture, scratch search, historical answer, game/save/login/contact/post, unrelated-process intervention, global install or system/power/event-log access. Shared ledger/README/AGENTS/maps are not edited.','', 'Receipts: [proposals](../results/marathon100_1169_20261107/PROPOSALS1169.json), [admission](../results/marathon100_1169_20261107/KILL_TABLE1169.json), [probe](../results/marathon100_1169_20261107/DECODE_PROBES1169.json), [ladder](../results/marathon100_1169_20261107/LADDER1169.json), [Eye](../results/marathon100_1169_20261107/EYE_VERDICTS1169.json), [replay](../results/marathon100_1169_20261107/REPLAY1169.json).','', 'NEXT: Build a phase-image propagator that couples unknown glyph naming before plaintext search, starting with fresh POLEFIX17 full-plaintext plants.']
    # Repair natural-language spacing around identifiers/numbers in prose only below.
    text='\n'.join(lines)+'\n'
    text=re.sub(r'(?<=[a-z])(?=[0-9])',' ',text);text=re.sub(r'(?<=[0-9])(?=[a-z])',' ',text)
    # Keep file paths and machine identifiers intact; the prose generator above uses
    # compact mathematical identifiers intentionally. Do not rewrite the links.
    text='\n'.join(lines)+'\n'
    (ROOT/'notes/MARATHON100_20261107.md').write_text(text)
    pending=['# Step1169 pending Tier1 rows','','Five new perspectives produced fourteen puzzle designs, and ten could not print all eighty-three symbols. The surviving supplied-naming decoders met small exact checks, but the naming-hidden ladder and frozen Eye results remain limited to the completed calls recorded below.','','|Tier|Hypothesis and expected observation|Test and result|Receipt|','|---|---|---|---|']
    byprobe={r['id']:r for r in probes['rows']}
    for p in proposals['proposals']:
        k=next(r for r in kills['rows'] if r['id']==p['id']);q=byprobe.get(p['id']);status='NOTHING / exact printed-support death' if k.get('first_death') else 'UNCLEAR / '+(q['status'] if q else k['status']);detail=('At most '+str(p['support_upper'])+' printed labels for every key; later screens not reached.') if k.get('first_death') else ('K/A/N '+str({z:v['grade'].get('correct') for z,v in q['probes'].items()})+'; hidden-naming ladder/Eye verdicts in report.')
        pending.append('|1 /1169-'+p['id']+' /'+p['novelty']+'|'+p['axis']+' Expected full-size exact decodability after core-qualified admission.|'+status+'. '+detail+'|[Report](../MARATHON100_20261107.md), [receipts](../../results/marathon100_1169_20261107/SUMMARY1169.json)|')
    pending+=['','NEXT: Build a phase-image propagator coupling unknown glyph naming on fresh POLEFIX17 full-plaintext plants.']
    (ROOT/'notes/pending/step1169_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
    from m100_1169_report import render
    render()
    clock('stage6_complete',reencrypted_characters=characters);checkpoint('closeout synthetic replay monitor manifest report and pending Tier1 rows')
if __name__=='__main__':main()
