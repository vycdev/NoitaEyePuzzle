"""Independent lag route, source identity checks, rediscovery and resampling."""
import collections,hashlib,json,pathlib,random,subprocess
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def check_identity(q):
    assert digest(q['pt'])==q['source_hash'] and digest(q['key'])==q['key_hash']
def raw_lag_again(bodies):
    counts=[[0,0] for _ in range(64)]
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            a,b=bodies[i],bodies[j];n=min(len(a),len(b));t=0
            while t<n and a[t]==b[t]:t+=1
            if t==0 or t==n:continue
            for p in range(t+1,min(n,t+65)):
                counts[p-t-1][1]+=1;counts[p-t-1][0]+=int(a[p]==b[p])
    return [x[0] for x in counts],[x[1] for x in counts]
def discover(packets,name):
    eligible=[q for q in packets if not q.get('FAIL')];inp=G/(name+'.input.json');out=G/(name+'.out.json');inp.write_text(json.dumps([{'S':q['S']} for q in eligible]));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'discover646.cjs'),str(inp),str(out)],check=True)
    results=json.loads(out.read_text());assert len(results)==len(eligible) and all(q['H']==r['H'] for q,r in zip(eligible,results));return len(eligible)
def bootstrap(rows,replicates=5000):
    d={(r['trial'],r['id']):r for r in rows}; groups=collections.defaultdict(list)
    for (trial,arm),r in d.items():
        if arm=='DICE24' and not d[trial,'DICE24_NULL'].get('FAIL'):groups[r['language'],r['book']['id']].append(trial)
    if not groups:return None
    rng=random.Random(646190001);out=[];n=sum(map(len,groups.values()))
    for _ in range(replicates):
        score=0
        for group in groups.values():
            for __ in group:
                t=rng.choice(group);score+=int(d[t,'DICE24']['C5'])-int(d[t,'DICE24_NULL']['C5'])
        out.append(score/n)
    out.sort();return {'replicates':replicates,'seed':646190001,'interval':[out[int(.025*replicates)],out[int(.975*replicates)-1]],'strata':{f'{l}:{b}':len(g) for (l,b),g in groups.items()}}
