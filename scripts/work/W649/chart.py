"""Anonymous lower bounds under arbitrary renaming of cipher labels."""
from capacity import PALETTES,group,rng_for
from group import generate
from screen import R, WORD, LENGTHS, OUT, books, eyes, it, json, time


def deficit(matrix,h):
    n=len(matrix)
    edges=[sum(1<<j for j,x in enumerate(row) if x<h) for row in matrix]
    owner=[-1]*n
    free=(1<<n)-1

    def augment(i):
        nonlocal seen,free
        options=edges[i] & ~seen
        if options&free:
            options &= free
        while options:
            bit=options&-options
            seen |= bit
            j=bit.bit_length()-1
            if owner[j]<0 or augment(owner[j]):
                owner[j]=i
                free &= ~bit
                return True
            options &= ~seen
        return False

    roots=set()
    for i in range(n):
        seen=0
        if not augment(i):
            roots.add(i)
    used=[i for i in owner if i>=0]
    assert len(set(used))==len(used)==n-len(roots)
    assert set(used).isdisjoint(roots)
    assert all(matrix[i][j]<h for j,i in enumerate(owner) if i>=0)
    # Construct and verify the deficiency certificate by alternating reachability.
    left=roots.copy()
    while True:
        right=set(j for i in left for j,v in enumerate(matrix[i]) if v<h)
        grow={owner[j] for j in right}-left
        if not grow:
            break
        assert -1 not in grow
        left.update(grow)
    assert len(left)-len(right)==len(roots)
    return len(roots)


def bound(mat):
    def reduction(m):
        low=list(map(min,m))
        return sum(low)+sum(min(x-y for x,y in zip(col,low)) for col in zip(*m))
    a=reduction(mat)
    b=reduction(list(zip(*mat)))
    profile=[]
    for h in range(1,2+max(map(max,mat))):
        x=deficit(mat,h)
        if not x:
            break
        profile.append(x)
    return [max(a,b,sum(profile)),a,b,profile]


def schedules():
    for order,rev,kind,start in it.product('FB','PV','CS',range(10)):
        letters=WORD if order=='F' else WORD[::-1]
        adds=[ord(c)-64 for c in letters]
        if rev=='V':
            adds=[int(f'{m:05b}'[::-1],2) for m in adds]
        shifts=[]
        for t in range(max(LENGTHS)-1):
            value=adds[(start+t)%10]
            if shifts and kind=='S':
                value+=shifts[-1]
            shifts.append(value%83)
        yield order+rev+kind+str(start),shifts


def costs(packet,shifts,skip,allowed):
    seen=[[] for _ in R]
    for row in packet:
        for t in range(skip,len(row)):
            seen[row[t]].append(shifts[t])
    # Second path counts occurrence multiplicities at each t using disjoint panel bits.
    bits=[0]*83
    for i,row in enumerate(packet):
        for t in range(skip,len(row)):
            bits[row[t]] |= 1<<(135*i+t)
    forbidden=[]
    for rank in R:
        bad=sum(1<<t for t,s in enumerate(shifts) if (rank-s)%83 not in allowed)
        forbidden.append(bad*sum(1<<(135*i) for i in range(9)))
    counts=[[sum((y-a)%83 not in allowed for a in row) for y in R] for row in seen]
    assert counts==[[bin(v&mask).count('1') for mask in forbidden] for v in bits]
    return counts


def main():
    start=time.perf_counter()
    rng=rng_for('chart')
    for i in range(120):
        n=2+i%6
        m=[[rng.randrange(8) for j in range(n)] for _ in range(n)]
        optimum=min(sum(row[j] for j,row in zip(p,m)) for p in it.permutations(range(n)))
        best,_,_,profile=bound(m)
        assert best<=optimum and bool(profile)==bool(optimum)
    maps,_=generate()
    unions=[]
    for pal in PALETTES:
        parity={f[x] for f in maps for x in pal}
        assert parity=={x for x in R if group(x) in set(map(group,pal))}
        weight={x for x in R if sum(group(x)) in {sum(group(y)) for y in pal}}
        # Enumerate any direct coordinate permutation taking a permitted rank below 83.
        possible=set()
        for x in pal:
            for p in it.permutations(f'{x:07b}'):
                y=int(''.join(p),2)
                if y<83:
                    possible.add(y)
        assert weight==possible
        unions.extend([parity,weight])
    samples=[parts for lang,parts in books()]
    for idx,(key,shifts) in enumerate(schedules()):
        chart=rng.sample(R,83)
        packet=[[chart[(rng.choice(maps)[x]+shifts[t])%83]
                 for t,x in enumerate(row[:n-1])]
                for n,row in zip(LENGTHS,samples[idx%2])]
        m=costs(packet,shifts,0,unions[0])
        assert all(m[chart[x]][x]==0 for x in R) and bound(m)[0]==0
    packet,_,_=eyes()
    out={}
    for skip in [0,23]:
        result={}
        for key,shifts in schedules():
            row=[]
            for allowed in unions:
                mat=costs(packet,shifts,skip,allowed)
                row.append([sum(mat[x][x] for x in R),*bound(mat)])
            result[key]=row
        out[skip]=result
        print(skip,flush=True)
        for series in zip(*result.values()):
            print([(min(v),max(v),v.count(0)) for v in list(zip(*series))[:2]])
    elapsed=time.perf_counter()-start
    print([len(x) for x in unions],elapsed)
    (OUT/'chart.json').write_text(json.dumps(dict(bounds=out,sizes=list(map(len,unions)),
                                               seconds=elapsed),separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
