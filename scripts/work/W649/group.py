"""Generate the switch group and cross-check every restriction before counting."""
from capacity import PALETTES,columns,rng_for
import screen as sc
from screen import R,KEYS,NAMES,LENGTHS,books,eyes,it,json,time,OUT
import subprocess


def generate():
    identity=tuple(range(7))
    closure={identity}
    todo=[identity]
    while todo:
        p=todo.pop()
        for j in range(5):
            q=list(p)
            q[j],q[j+2]=q[j+2],q[j]
            if tuple(q) not in closure:
                closure.add(tuple(q))
                todo.append(tuple(q))
    expected={(a,b,c,d,e,f,g) for a,c,e,g in it.permutations([0,2,4,6])
              for b,d,f in it.permutations([1,3,5])}
    assert closure==expected and len(closure)==144
    maps=[]
    for p in sorted(closure):
        perm=[sum(((x>>k)&1)<<i for i,k in enumerate(p)) for x in range(128)]
        f=[]
        for x in range(83):
            y=perm[x]
            while y>=83:
                y=perm[y]
            f.append(y)
        inv=[p.index(i) for i in range(7)]
        for x in R:
            y=x
            while True:
                digits=f'{y:07b}'[::-1]
                y=int(''.join(digits[i] for i in inv)[::-1],2)
                if y<83:
                    break
            assert f[y]==x
        maps.append(f)
    assert len(set(map(tuple,maps)))==144
    wires=set()
    for m in range(32):
        for rank in 'ML':
            f=sc.cycles(m,rank)[0]
            for g in [f,[f.index(x) for x in R]]:
                for a in [m,int(f'{m:05b}'[::-1],2)]:
                    wires.add((a,maps.index(g)))
    return maps,sorted(wires)


def main():
    start=time.perf_counter()
    maps,wires=generate()
    print('maps, wires',len(maps),len(wires),flush=True)
    data=[len(maps),*it.chain.from_iterable(maps),len(wires),*it.chain.from_iterable(wires)]
    for p in PALETTES:
        data.extend([len(p),*p])
    tests=[]
    rng=rng_for('group')
    empty=[set() for _ in NAMES]
    for _ in range(24):
        tests.append(([[ (rng.randrange(13),rng.randrange(83)) for j in range(40)]
                       for i in range(2)],1,'tiny'))
    for lang,poems in books():
        sample=[poem[:n-1] for n,poem in zip(LENGTHS,poems)]
        for k in KEYS:
            packet=sc.apply(sample,sc.tables(k)[0])
            tests.append((columns(packet,empty),1,k[-1]))
    for _ in range(24):
        d=rng.randrange(83)
        phases=[]
        for cells in columns([[rng.randrange(30) for _ in range(n-1)] for n in LENGTHS],empty):
            f=rng.choice(maps)
            b=rng.randrange(83)
            phases.append([(q,(f[x]+b+q*d)%83) for q,x in cells])
        tests.append((phases,1,'group'))
    packet,_,_=eyes()
    for k in [1,3,9]:
        for ids in it.combinations(range(9),k):
            tests.append((columns(packet,empty,ids),4,','.join(NAMES[i] for i in ids)))
    data.append(len(tests))
    for phases,n,name in tests:
        data.append(len(phases))
        for cells in phases:
            data.extend([len(cells),*it.chain.from_iterable(cells)])
        data.append(n)
    out=subprocess.run(['generated/work_W649/group'],text=True,check=True,
                       input=' '.join(map(str,data)),stdout=subprocess.PIPE)
    lines=iter(out.stdout.splitlines())
    read=lambda:list(map(int,next(lines).split()))
    sizes=[read() for _ in PALETTES]
    print(sizes)
    results={}
    for phases,n,name in tests:
        row=read()
        assert len(row)==6*n
        if n==1:
            if name!='tiny':
                assert row[{'C':0,'S':1,'group':4}[name]]==0
        else:
            results[name]=[row[j:j+6] for j in range(0,len(row),6)]
    assert next(lines,None) is None
    basic=json.loads((OUT/'capacity.json').read_text())['all']['bounds']
    for i,row in enumerate(list(results.values())[-1]):
        assert row[4]>=basic[1][9+i] and row[5]>=basic[2][9+i]
    for number in [1,3,9]:
        group=[v for k,v in results.items() if k.count(',')==number-1]
        print(number)
        for cols in zip(*group):
            print([(min(x),sum(y==0 for y in x)) for x in zip(*cols)])
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'group.json').write_text(json.dumps(dict(sizes=sizes,bounds=results,seconds=elapsed),
                                            indent=1)+'\n')

if __name__=='__main__':
    main()
