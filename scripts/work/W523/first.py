"""Palette exception certificates. Never select an assignment."""
from capacity import ARMS, step, product, permutations
from trial import MENU, OUT, inputs, json, time, ABC, direct, verse
from functools import lru_cache

def reduce_cost(mat):
    row = list(map(min,mat))
    return sum(row)+sum(min(x-y for x,y in zip(col,row)) for col in zip(*mat))

def certificate(mat):
    return max(reduce_cost(mat),reduce_cost(list(zip(*mat))))

def backward(a,n,palette,first,end,root):
    # Preimage of allowed emissions through an arbitrary sequence of other reads.
    good = sum(1<<p for p in palette)
    mask = (1<<n)-1
    w,b,m = a
    for i in range(end,first-1,-1):
        if i!=end and m:
            good = (good & ~1)|(good>>1)
        for op in reversed(w if b else w[i%4]):
            if op=='D': good = int(format(good,f'0{n}b')[::-1],2)
            elif op=='A':
                if good%4 in (1,2): good ^= 3
            elif op=='W': good = ((good<<1)&mask)|(good>>(n-1))
            else: good = (good>>1)|((good&1)<<(n-1))
    return good&root

@lru_cache(None)
def tables(a,n,palette,T,start,repeat):
    full = (1<<n)-1
    source = [1<<i for i in range(n)] if not repeat else [1]+[0]*(n-1)
    out = []
    for t in range(start,start+T):
        shifted = step(source,a,t)
        can = 0
        for p in palette: can |= shifted[p]
        assert can==backward(a,n,palette,start,t,1 if repeat else full)
        out.append(can)
        if a[2]:
            source = [0]+[shifted[i-1]|shifted[i] for i in range(1,n)]
        else:
            source = shifted
    return out

def costs(rows,a,n,pal):
    T = max(map(len,rows))
    first = tables(a,n,pal,T,0,False)
    reps = [tables(a,n,pal,T,i,True) for i in range(4)] if a[2] else None
    forced = 0
    mat = [[0]*n for _ in range(n)]
    for row in rows:
        last = {}
        for i,v in enumerate(row):
            if a[2] and v in last:
                j = last[v]+1
                forced += not reps[j%4][i-j]
            else:
                bad = ((1<<n)-1)^first[i]
                while bad:
                    bit = bad & -bad
                    mat[v][bit.bit_length()-1] += 1
                    bad -= bit
            last[v] = i
    return forced,mat

def tiny():
    count = 0
    for a in ARMS:
        for row in product(range(3),repeat=4):
            rows = [row,row[::-1]]
            forced,mat = costs(rows,a,3,(0,2))
            lb = certificate(mat)
            for d in permutations(range(3)):
                raw = sum(mat[v][i] for i,v in enumerate(d))
                violations = 0
                for seq in rows:
                    deck = list(d)
                    for i,x in enumerate(seq):
                        deck = step(deck,a,i)
                        p = deck.index(x)
                        violations += p==1
                        if a[2]: deck.insert(0,deck.pop(p))
                assert forced+lb<=forced+raw<=violations
                count += 1
    return count

def run():
    start = time.perf_counter()
    count = tiny()
    k = [list(map(ABC.index,verse(book,s))) for book,s in
         [('english_pg5186','In primeval times'),('finnish_pg7000','Mieleni minun')]]
    _,_,payload = inputs()
    ret = json.loads((OUT/'returns.json').read_text())['rows']
    out = []
    for a,prior in zip(ARMS,ret):
        assert tuple(prior['arm'])==a
        synth = [direct(row,a,True) for row in k]
        row = []
        for j,pal in enumerate((tuple(range(30)),tuple(range(30))+tuple(range(68,83)))):
            f0,m0 = costs(synth,a,83,pal)
            assert f0+certificate(m0)==0
            f,mat = costs(payload,a,83,pal)
            assert not a[2] or prior['shared'][j+1]==f
            c = certificate(mat)
            if a in MENU:
                assert f+c<=sum(p not in pal for r in payload for p in direct(r,a))
            row.append([f,c,f+c])
        out.append(dict(arm=a,bounds=row))
        if a in MENU: print(a,row,flush=True)
    for m in (True,False):
        for j in (0,1):
            values = [r['bounds'][j][-1] for r in out[:-1] if r['arm'][2]==m]
            print(m,j,min(values),max(values),values.count(0))
    data = dict(tiny=count,seconds=time.perf_counter()-start,rows=out)
    (OUT/'first.json').write_text(json.dumps(data)+'\n')
    print(count,data['seconds'])

if __name__=='__main__': run()
