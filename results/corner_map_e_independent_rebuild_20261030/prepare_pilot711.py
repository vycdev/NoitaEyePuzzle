#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,time
D=pathlib.Path(__file__).resolve().parent/'generated';selection=json.loads((D/'SELECTION.json').read_text()); start=time.monotonic(); ids={}
for cohort in ('661','680'):
    records=selection[cohort]['selected'];chosen=[]
    for lang in ('en','fi'):
        pool=[r for r in records if r['language']==lang]
        positive=[r for r in pool if r['positive_roles']]; negative=[r for r in pool if not r['positive_roles']]
        # First two distinct-book positive blocks, then distinct-book negatives where possible.
        for candidates in (positive,negative):
            for r in candidates:
                if len([x for x in chosen if x['language']==lang])>= (2 if candidates is positive else 4):break
                if r['book'] not in {x['book'] for x in chosen if x['language']==lang}:chosen.append(r)
        for r in pool:
            if len([x for x in chosen if x['language']==lang])>=4:break
            if r not in chosen:chosen.append(r)
    ids[cohort]=[r['trial'] for r in chosen]; assert len(set(ids[cohort]))==8
    with (D/f'pilot_{cohort}_packets.jsonl').open('w') as out:
        for line in (D/f'{cohort}_packets.jsonl').open():
            p=json.loads(line)
            if p['trial'] in ids[cohort]:out.write(line)
(D/'PILOT_IDS.json').write_text(json.dumps({'ids':ids,'seconds':time.monotonic()-start},indent=2)+'\n');print(ids)
