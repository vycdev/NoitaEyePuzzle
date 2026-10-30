#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,subprocess,time
from science711 import score
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';T=G/'regeneration';start=time.monotonic();summary={}
for cohort in ('661','680'):
    regen=T/f'{cohort}.jsonl';discovery=T/f'{cohort}_discovery.jsonl';t=time.monotonic()
    subprocess.run(['node',str(D/'discover711.cjs'),str(regen),str(discovery)],check=True)
    discsec=time.monotonic()-t
    saved={}
    for line in (G/f'pilot_{cohort}_packets.jsonl').open():
        p=json.loads(line);saved[p['trial'],p['id']]=p
    own={(r['trial'],r['id']):r for r in map(json.loads,(G/'FULL_ROWS.jsonl').open()) if r['cohort']==cohort}
    n=0;trials=set();tt=time.monotonic()
    for line,dl in zip(regen.open(),discovery.open()):
        p=json.loads(line);h=json.loads(dl);key=p['trial'],p['id'];assert key==(h['trial'],h['id']);p['H']=h['H'];old=saved[key]
        for field in sorted(set(p)|set(old)):
            if p.get(field)!=old.get(field):raise ValueError((cohort,key,field,p.get(field),old.get(field)))
        z=score(p['S'],p['H']);r=own[key]
        for f in ('Q','E','E8','R','J','M'):
            assert z[f]==r[f],(cohort,key,f,z[f],r[f])
        assert z['group_corner']==r['corner'];n+=1;trials.add(key[0])
    assert len(trials)==4 and n==(20 if cohort=='661' else 36)
    summary[cohort]={'blocks':sorted(trials),'packets':n,'all_saved_fields_equal':True,'own_metrics_equal':True,'discovery_seconds':discsec,'verification_seconds':time.monotonic()-tt}
    print(cohort,summary[cohort],flush=True)
summary['total_seconds']=time.monotonic()-start
(G/'REGENERATION.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
