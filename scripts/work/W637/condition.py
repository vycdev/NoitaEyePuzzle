from pathlib import Path
from words import *
from collections import Counter
import statistics
def fixed(keys,x):
    masks=[set(range(23)) for _ in x]
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    assert len(atlas['rows'])==18
    for part in atlas['rows']:
        for name,(a,b) in zip(part['bodies'],part['coordinates']):
            masks[NAMES.index(name)].update(range(a-1,b-1))
    for p,q,i,j in keys:
        masks[p].update(range(i,i+6));masks[q].update(range(j,j+6))
    return [sorted(set(range(len(r)))-h) for r,h in zip(x,masks)]

def surrogate(arm,i,x,words,free):
    if i==0:return words,x
    r=rng(arm,i)
    if arm=='scramble':
        d={}
        for w in sum(words,[]):
            if w not in d:
                s=list(w)
                if not w.startswith('SILM'):r.shuffle(s)
                d[w]=''.join(s)
        return [[d[w] for w in g] for g in words],x
    y=[]
    for row,idx in zip(x,free):
        z=row[:];pool=[row[j] for j in idx]
        while True:
            r.shuffle(pool)
            for k,v in zip(idx,pool):z[k]=v
            if all(a!=b for a,b in zip([66]+z,z)):break
        assert sorted(z)==sorted(row)
        y.append(z)
    return words,y

def engine(which,detail=False):
    def limit():resource.setrlimit(resource.RLIMIT_CPU,(1800,1800))
    return subprocess.Popen([bulk/'words',str(which)]+(['dump'] if detail else []),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,preexec_fn=limit)

def evaluate(proc,keys,words,x,detail=False):
    result=[];allpos=[]
    for m in range(2):
        t=groups(words,m)
        symbols={}
        seq=[[symbols.setdefault(c,len(symbols)) for c in w] for w in t]
        fields=[' '.join(map(str,[len(w)]+w))+'\n' for w in seq+x]
        text=''.join(fields[:12])
        for p,q,i,j in keys:
            f=proc.stdin
            f.write(f'0 {m} {p} {q} {i} {j} 0 0\n'+text+fields[12+p]+fields[12+q])
            f.flush()
            line=proc.stdout.readline()
            while line.startswith('@'):
                pos=tuple(map(int,line.split()[1:]))
                check(t,[x[p],x[q]],pos,False,0)
                allpos.append((m,p,q,pos))
                line=proc.stdout.readline()
            n,k,nodes,*pos=map(int,line.split())
            if k:check(t,[x[p],x[q]],pos,False,0)
            result.append(k)
    if detail:assert len(allpos)==sum(result)
    return result,sorted(allpos)

def main(arm):
    start=time.monotonic()
    keys=[key[2:] for key,_ in inputs(groups(sources()[1],0),0) if not key[0]]
    x=base.eyes();words=sources()[1]
    free=fixed(keys,x)
    procs=[engine(0),engine(1)]
    values=[]
    for i in range(1000):
        w,y=surrogate(arm,i,x,words,free)
        a,_=evaluate(procs[0],keys,w,y)
        if i<=24:assert a==evaluate(procs[1],keys,w,y)[0]
        if i==0:assert [sum(a[:30]),sum(a[30:])]==[2679,61]
        values.append(sum(a))
        if i%100==0:print(arm,i,time.monotonic()-start,flush=True)
    for p in procs:p.stdin.close();assert p.wait()==0
    z=values[1:];obs=values[0]
    report=dict(arm=arm,free=list(map(len,free)),obs=obs,zero=z.count(0),ties=z.count(obs),
                bounds=[min(z),statistics.median(z),max(z)],upper=(1+sum(v>=obs for v in z))/1000,
                seconds=time.monotonic()-start)
    print(report)
    report['values']=z
    (OUT/(arm+'.json')).write_text(json.dumps(report)+'\n')
if __name__=='__main__':main(sys.argv[1])
