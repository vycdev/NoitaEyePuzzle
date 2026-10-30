#!/Users/vycdev/eyeloop/venv/bin/python
import collections, hashlib, json, pathlib, random, time
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
HERE=pathlib.Path(__file__).resolve().parent
OUT=HERE/'generated'; OUT.mkdir(exist_ok=True)
cohorts={'661':'repeat_map_delay_tension_20261030','680':'repeat_map_repair_frontier_20261030'}
allout={}; start=time.monotonic()
for cohort,name in cohorts.items():
    base=ROOT/'results'/name
    manifest=json.loads((HERE.parent/name/'GENERATED_MANIFEST.json').read_text())
    entries={pathlib.Path(x['path']).name:x for x in manifest['files'] if '/generated/main/' in x['path'] and pathlib.Path(x['path']).name in ('jobs.json','packets.jsonl','rows.jsonl')}
    assert len(entries)==3
    for filename,entry in entries.items():
        path=base/'generated/main'/filename; h=hashlib.sha256(); size=0
        with path.open('rb') as f:
            while chunk:=f.read(4*1024*1024): h.update(chunk); size+=len(chunk)
        assert (h.hexdigest(),size)==(entry['sha256'],entry['bytes']), (cohort,filename,h.hexdigest(),size)
    jobs=json.loads((base/'generated/main/jobs.json').read_text())
    byjob=collections.defaultdict(set)
    for j in jobs:
        assert j['id'] not in byjob[j['trial']]
        byjob[j['trial']].add(j['id'])
    expected=set(max(byjob.values(),key=len)); support={t for t,roles in byjob.items() if roles==expected}
    rows={}; positive=collections.defaultdict(list); meta={}
    for line in (base/'generated/main/rows.jsonl').open():
        row=json.loads(line); key=(row['trial'],row['id']); assert key not in rows and row['id'] in byjob[row['trial']]
        rows[key]=True
        m=(row['language'],row['book']['id']); assert row['trial'] not in meta or meta[row['trial']]==m
        meta[row['trial']]=m
        if row['E']:positive[row['trial']].append(row['id'])
    assert len(rows)==len(jobs)
    ins=set(positive)&support; outs=set(positive)-support
    # Stratum quotas: balanced language; divide 128 as evenly as possible across available books.
    rng=random.Random(711760); selected=set(ins); quotas={}; reasons={str(t):'historical E: '+','.join(sorted(positive[t])) for t in sorted(ins)}
    for lang in ('en','fi'):
        books=sorted({meta[t][1] for t in support if meta[t][0]==lang})
        q,r=divmod(128,len(books))
        for k,book in enumerate(books):
            candidates=sorted(t for t in support if meta[t]==(lang,book)); already=[t for t in candidates if t in selected]; target=max(q+(k<r),len(already)); quotas[f'{lang}/{book}']=target
            remaining=[t for t in candidates if t not in selected]; rng.shuffle(remaining)
            for t in remaining[:max(0,target-len(already))]:selected.add(t); reasons[str(t)]='seeded stratum fill'
    assert len(selected)==256,(cohort,len(selected),quotas)
    result={'common_support':len(support),'roles':sorted(expected),'total_jobs':len(jobs),'positive_common_blocks':len(ins),'positive_common_packets':sum(len(positive[t]) for t in ins),'positive_outside_blocks':len(outs),'positive_outside_packets':sum(len(positive[t]) for t in outs),'outside_events':{str(t):positive[t] for t in sorted(outs)},'quotas':quotas,'selected':[{'trial':t,'language':meta[t][0],'book':meta[t][1],'reason':reasons[str(t)],'positive_roles':positive.get(t,[])} for t in sorted(selected)]}
    allout[cohort]=result
    print(cohort, 'common',len(support),'selected',len(selected),'E blocks',len(ins),'outside',len(outs),flush=True)
(OUT/'SELECTION.json').write_text(json.dumps(allout,indent=2,sort_keys=True)+'\n')
print('seconds',time.monotonic()-start,flush=True)
