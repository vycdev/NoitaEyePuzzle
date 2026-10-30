#!/Users/vycdev/eyeloop/venv/bin/python
import collections,json,pathlib,time
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows=[json.loads(x) for x in (G/'OWN_FULL_METRICS.jsonl').open()];first=json.loads((G/'FULL_CHECKPOINT.json').read_text());selection=json.loads((G/'SELECTION.json').read_text()); assert len(rows)==3584

def independent(records):
    tables={};checks=collections.Counter();exceptions=[];seen=set(); events=collections.defaultdict(list)
    for r in records:
        key=(r['cohort'],r['trial'],r['id']);assert key not in seen;seen.add(key);z=r['metrics']
        q=z['R']>=363 and z['J']>=111 and z['M']>=252
        floor=(z['passages']>=18 and z['extras']>=13 and z['closures']>=69 and z['noncommuting']>=119 and z['triangle_agreements']>=25 and z['triangle_failures']==0)
        h,o=z['lag_counts'],z['opportunities']; s=sum(h[:32]);co=floor and 45<=s<=95 and sum(o[:4])>0 and sum(o[4:8])>0 and sum(h[:4])*144<=6*sum(o[:4]) and sum(h[4:8])*144>=8*sum(o[4:8])
        assert (q,co,q and co)==(z['Q'],z['group_corner'],z['E']),key
        for f,passed in r['checks'].items():
            if passed:checks[f]+=1
            else:exceptions.append([*key,f])
        if z['E']:events[r['cohort']].append([r['trial'],r['id']])
        for scope in ('all',r['language']):
            k=(r['cohort'],scope,r['id']); c=tables.setdefault(k,collections.Counter());c['n']+=1;c['Q']+=q;c['corner']+=co;c['E']+=z['E'];c['E8low']+=bool(z['E'] and z['E8'] is not None and z['E8']<=.227)
    return {'tables':{'/'.join(k):dict(v) for k,v in sorted(tables.items())},'checks':dict(sorted(checks.items())),'exceptions':sorted(exceptions),'events':{k:sorted(v) for k,v in sorted(events.items())}}
a=independent(rows);b=independent(reversed(rows));assert a==b
for k,v in a['tables'].items():
    c,lang,arm=k.split('/');assert v==first['tables'][c+'/'+lang][arm],(k,v)
for c in ('661','680'):
    historical=sorted([x['trial'],role] for x in selection[c]['selected'] for role in x['positive_roles']);assert a['events'][c]==historical
assert not a['exceptions'] and all(n==3584 for n in a['checks'].values())
a['storage_permutation']='reverse order identical';a['scope']='exposed selected packets only';(G/'REPORT_REBUILD.json').write_text(json.dumps(a,indent=2,sort_keys=True)+'\n')
lines=['| Cohort | Language | Arm | Packets | Q | Corner | E | E and E8 ≤ .227 |','|---|---|---|---:|---:|---:|---:|---:|']
for k,v in a['tables'].items():
 c,l,arm=k.split('/');lines.append(f"| {c} | {l} | {arm} | {v['n']} | {v['Q']} | {v['corner']} | {v['E']} | {v['E8low']} |")
(D/'TABLES.md').write_text('\n'.join(lines)+'\n');print(json.dumps({'rows':len(rows),'fields':a['checks'],'exceptions':len(a['exceptions']),'selected_E_packets':{k:len(v) for k,v in a['events'].items()},'storage_permutation':a['storage_permutation']}))
