"""Cross-panel obstructions to every rank-one rectangular stream."""
from itertools import product
import json
import subprocess
import time
from bounds import PALETTES,OUT,rng,eyes,books,LENGTHS,transform,stream

def solve(jobs):
    data = []
    for w,h,obs,p in jobs:
        data.append(' '.join(map(str,[w,h,len(obs),len(p),*sorted(p)])))
        data.extend(f'{t} {d}' for t,d in obs)
    done = subprocess.run(['generated/work_W658/ratio'],input='\n'.join(data)+'\n',
                          text=True,stdout=subprocess.PIPE,check=True)
    results = []
    for s,(w,h,obs,p) in zip(done.stdout.splitlines(),jobs):
        independent,*values = map(int,s.split())
        assert len(values)==2*w
        rows,cols = values[::2],values[1::2]
        bounds = [max(independent,a,b) for a,b in zip(rows,cols)]
        results.append(dict(cell=independent,rows=rows,cols=cols,bound=min(bounds)))
    assert len(results)==len(jobs)
    return results

def observations(rows,trim):
    return [(t,(b-a)%83) for row in rows
            for t,(a,b) in enumerate(zip([66]+row,row)) if t>=trim]

def validate():
    g = rng('ratio',1)
    tiny = [(2,2,[(g.randrange(13),g.randrange(83)) for _ in range(25)],p)
            for p in PALETTES for i in range(5)]
    for (_,_,obs,p),result in zip(tiny,solve(tiny)):
        costs = [[sum((d-k)%83 not in p for t,d in obs if t%4==j)
                  for k in range(83)] for j in range(4)]
        for phase in range(2):
            a,b,c,d = [costs[i-phase] for i in range(4)]
            # Every 2x2 nonzero rank-one table has fourth cell bc/a.
            exact = min(a[i]+b[j]+c[k]+d[j*k*pow(i,-1,83)%83]
                        for i,j,k in product(range(1,83),repeat=3))
            assert exact==result['rows'][phase]==result['cols'][phase]
    plants = []
    for lang,book in books():
        for key in ['FU1-','RVa+']:
            h = g.randrange(144)
            schedule = stream(key)
            rows = [transform(r[:n-1],schedule[h:]+schedule[:h]) for r,n in zip(book,LENGTHS)]
            w = 8 if key[1]=='U' else 18
            plants.append((w,26-w,observations(rows,0),PALETTES[0]))
    assert all(x['bound']==0 for x in solve(plants))

def main():
    start=time.monotonic()
    validate()
    rows,h,_=eyes()
    assert h==66
    report={}
    for trim in [0,24]:
        obs=observations(rows,trim)
        for p in PALETTES:
            free=sum(min(sum((d-k)%83 not in p for d in col) for k in range(83))
                     for col in [[d for t,d in obs if t==j] for j in range(trim,135)])
            trials=solve([(w,26-w,obs,p) for w in range(1,26)])
            assert all(t['bound']>=t['cell']>=free for t in trials)
            summary=[free,min(t['cell'] for t in trials),min(t['bound'] for t in trials),
                     trials[7]['bound'],trials[17]['bound']]
            print(trim,len(p),len(obs),summary,flush=True)
            report[f'{trim}-{len(p)}']=dict(summary=summary,widths=trials)
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'ratio.json').write_text(json.dumps(dict(seconds=elapsed,report=report))+'\n')

if __name__=='__main__':
    main()
