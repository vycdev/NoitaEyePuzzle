#!/Users/vycdev/eyeloop/venv/bin/python
import collections, hashlib, json, pathlib, time, re
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results')
out=pathlib.Path(__file__).resolve().parent/'generated'
selection=json.loads((out/'SELECTION.json').read_text()); report={}; start=time.monotonic()
def sha(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
for cohort,name in [('661','repeat_map_delay_tension_20261030'),('680','repeat_map_repair_frontier_20261030')]:
    spec=selection[cohort]; chosen={x['trial']:x for x in spec['selected']}; seen=set(); bysource=collections.defaultdict(set); bybook=collections.Counter()
    with (out/f'{cohort}_packets.jsonl').open('w') as dst:
        for line in (root/name/'generated/main/packets.jsonl').open():
            match=re.search(r'"trial":(\d+)',line[:300]); assert match
            t=int(match.group(1))
            if t not in chosen: continue
            p=json.loads(line)
            k=(t,p['id']); assert k not in seen; seen.add(k)
            assert p['id'] in spec['roles'] and p['language']==chosen[t]['language'] and p['book']['id']==chosen[t]['book']
            assert sha(p['pt'])==p['source_hash'] and sha(p['key'])==p['key_hash'],k
            bysource[t,p.get('source','S0')].add(p['source_hash'])
            bybook[p['book']['id']]+=1; dst.write(line)
    assert len(seen)==len(chosen)*len(spec['roles'])
    assert all(len(v)==1 for v in bysource.values())
    report[cohort]={'blocks':len(chosen),'packets':len(seen),'source_groups':len(bysource),'source_within_law_consistent':True,'books':dict(bybook)}
    print(cohort,report[cohort],flush=True)
report['seconds']=time.monotonic()-start
(out/'EXTRACTION.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
