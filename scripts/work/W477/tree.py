from screen import D, evaluate, read, trie, out, seed, mid
import json,time,numpy as np

def design(x):
    levels=[]
    for j in range(1,max(map(len,x))):
        edges={}
        for i,b in enumerate(x):
            if j<len(b): edges.setdefault(b[:j+1],[]).append(i)
        levels.append(list(edges.values()))
    return levels

def simulate(levels,alpha,rng,match):
    y=[[66] for _ in range(9)]
    for j,groups in enumerate(levels,1):
        used={}
        for g in groups:
            p=tuple(y[g[0]])
            exclude=used.setdefault(p,{p[-1]})
            choices=[z for z in alpha if z not in exclude and
                     (j not in match or mid(z)==mid(p[-1]))]
            z=int(rng.choice(choices))
            exclude.add(z)
            for i in g: y[i].append(z)
    return list(map(tuple,y))

if __name__=='__main__':
    start=time.perf_counter()
    x=read()
    levels=design(x)
    alpha=sorted(set().union(*x))
    rng=np.random.default_rng(seed+1)
    result={}
    for arm,match in [('positive',D),('unforced',())]:
        cases=[]
        for i in range(24):
            y=simulate(levels,alpha,rng,match)
            assert design(y)==levels
            cases.append(evaluate(y,rng))
        result[arm]=cases
        print(arm,[sum(all(z[k]['detected'] for k in ks) for z in cases) for ks in ('A','B','AB')])
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (out/'tree.json').write_text(json.dumps(result,indent=1)+'\n')
