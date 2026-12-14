"""Count maximum whole-row support without identifying any clocks or charts."""
import subprocess
from capacity import rng_for
from copycheck import geometry,planted
from literalchart import schedule
from screen import R,KEYS,OUT,eyes,tables,it,json,time


def main():
    start=time.perf_counter()
    rng=rng_for('subsets')
    tests=120
    data=[tests]
    for rep in range(tests):
        n=1+rep%8
        rows=[rng.randrange(1,1<<10) for i in range(n)]
        forbidden=[rng.randrange(1,1<<10) for i in range(rep%6)]
        best=length=0
        for k in range(n+1):
            for subset in it.combinations(rows,k):
                mask=0
                for m in subset:
                    mask|=m
                if all(m&mask!=m for m in forbidden):
                    best=max(best,bin(mask).count('1'))
                    length=k
        data.extend([n,*rows,len(forbidden),*forbidden,best,length])
    packet,_,_=eyes()
    for row in packet:
        data.extend([len(row),*row])
    rows=list(geometry().values())
    for group in [rows[:5],rows[5:]]:
        pairs=sorted(set(it.chain.from_iterable(group)))
        data.extend([len(group),len(pairs)])
        for (i,t),(j,u) in pairs:
            data.extend([i,t,j,u])
        for row in group:
            assert len({(i,j) for (i,t),(j,u) in row})==1
            data.extend([len(row),*[pairs.index(pair) for pair in row]])
        panels=sorted({i for pair in pairs for i,t in pair})
        data.extend([len(panels),*panels])
    for key in KEYS:
        base=tables(key)[0]
        enc=[schedule(key,p,base)[0] for p in range(10)]
        for maps in enc:
            data.extend(it.chain.from_iterable(maps))
        phases=[rng.randrange(10) for i in packet]
        plain=planted(packet,sum(rows,[]),rng)
        chart=rng.sample(R,83)
        for i,row in enumerate(plain):
            data.extend([len(row),*[chart[enc[phases[i]][t][x]] for t,x in enumerate(row)]])
        data.extend(phases)
    answer=subprocess.run(['generated/work_W649/subsets'],text=True,check=True,timeout=900,
                          input=' '.join(map(str,data)),stdout=subprocess.PIPE)
    receipts=iter(answer.stdout.splitlines())
    previous=json.loads((OUT/'starts.json').read_text())['bounds']
    result={}
    for key in KEYS:
        first=list(map(int,next(receipts).split()))
        last=list(map(int,next(receipts).split()))
        assert first[:-5]+last[:-5]==previous[key][0]
        result[key]=[first[-5:],last[-5:]]
    assert next(receipts,None) is None
    for shift in 'CS':
        print(shift)
        for group in zip(*(v for k,v in result.items() if k[-1]==shift)):
            print(list(map(max,zip(*group))),sum(v[-1] for v in group))
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'subsets.json').write_text(json.dumps(dict(bounds=result,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
