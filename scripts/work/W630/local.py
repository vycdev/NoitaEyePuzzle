"""Enumerate all strict priority orders and read directions of cyclic height types."""
import hashlib,random,json,time,itertools
from collections import Counter,defaultdict
from trial import OUT,inputs,SIZE,audit_books,path

def pattern(s):
    # First occurrence address and explicit equality matrix.
    return (bytes(s.index(x) for x in s),
            bytes(s[i]==s[j] for i in range(len(s)) for j in range(i)))

def kinds(n):
    r=n%33
    return tuple(sum((int((j+d)%33<r)<<bit) for bit,d in enumerate((1,0,-1))) for j in range(33))

def inventory(book,n):
    m=defaultdict(list)
    other=Counter()
    for verse in book:
        last=-1
        for t in range(len(verse)-33):
            if verse[t]==verse[t+33]:
                last=t
            start=t+34-n
            if start>last:
                assert start>=0
                row=verse[start:start+n]
                a,b=zip(*(pattern(row[j::33]) for j in range(33)))
                m[a].append(row)
                other[b]+=1
    return m,other

def pairwise(groups,types):
    # Same column and type => same height class, but absolute heights may
    # differ. The auxiliary hypothesis keys only on index and type.
    for i,j in itertools.combinations(sorted(range(9),key=lambda p:len(groups[p])),2):
        common=[k for k in range(33) if types[i][k]==types[j][k]]
        if not common:
            continue
        def ok(a,b):
            return all(pattern(a[x::33]+b[x::33])[0]==pattern(c+d)[0]
                       for x,c,d in common_cells)
        common_cells=[(x,groups[i].wire[x],groups[j].wire[x]) for x in common]
        if not any(ok(a,b) for a in groups[i] for b in groups[j]):
            return False
    return True

class Windows(list):
    pass

def main():
    start=time.monotonic()
    verse=json.loads((OUT/'verse.json').read_text())['detail']
    rows=inputs()[1]
    types=list(map(kinds,SIZE))
    alphabet=sorted(set(itertools.chain(*types)))
    lookup={a:i for i,a in enumerate(alphabet)}
    book=audit_books()['EN']
    shuffle=[]
    for i,row in book.items():
        seed=int.from_bytes(hashlib.sha256(f'W630|EN-letters|{i}'.encode()).digest(),'big')
        z=list(row)
        random.Random(seed).shuffle(z)
        shuffle.append(bytes(z))
    patterns=[]
    # Enumerate masks for observed types; ignore absent types only in the cache.
    for j,row in enumerate(rows):
        tables=[inventory(b,len(row)) for b in (book.values(),shuffle)]
        for t,name in enumerate(('EN-letters','EN-letters-shuffle')):
            assert sum(tables[t][1].values())==verse[name]['33'][j][1]
        cache={}
        counts=[Counter(),Counter()]
        for order in itertools.permutations(sorted(set(types[j]))):
            cols=[z for typ in order for z in range(33) if types[j][z]==typ]
            for signs in itertools.product((0,1),repeat=len(order)):
                rev=dict(zip(order,signs))
                positions=[None]*33
                cursor=0
                for z in cols:
                    size=len(row[z::33])
                    frag=row[cursor:cursor+size]
                    positions[z]=frag[::-1] if rev[types[j][z]] else frag
                    cursor+=size
                a,b=zip(*(pattern(s) for s in positions))
                flags=0
                for u,(m,other) in enumerate(tables):
                    assert len(m.get(a,()))==other[b]
                    counts[u][other[b]]+=1
                    if other[b]:
                        flags|=1<<u
                cache[order,signs]=flags
        def fixed(i):
            k=(33,i//3,(1,-1,0)[i%3],0)
            p=bytearray(len(row))
            for y,(pos,_) in zip(row,path(len(row),k)):
                p[pos]=y
            return tuple(pattern(bytes(p[z::33]))[0] for z in range(33))
        for u,name in enumerate(('EN-letters','EN-letters-shuffle')):
            assert [len(tables[u][0].get(fixed(i),())) for i in range(6)]==verse[name]['33'][j][3:]
        patterns.append((tables,cache,counts))
        print(j,len(cache),[len(cache)-c[0] for c in counts],flush=True)

    hist=[Counter(),Counter()]
    pairs=[0,0]
    tests=0
    directions=list(itertools.product((0,1),repeat=len(alphabet)))
    for order in itertools.permutations(alphabet):
        # Encode on each panel by restricting the same order/direction map.
        rank={v:i for i,v in enumerate(order)}
        masks=[[],[]]
        for j,(_,cache,_) in enumerate(patterns):
            seq=tuple(sorted(set(types[j]),key=rank.get))
            indices=[lookup[x] for x in seq]
            scores=[0,0]
            for z,sign in enumerate(directions):
                flags=cache[seq,tuple(sign[i] for i in indices)]
                for u in (0,1):
                    if flags>>u&1:
                        scores[u]|=1<<z
            for u in (0,1):
                masks[u].append(scores[u])
        for z,sign in enumerate(directions):
            tests+=1
            for u in (0,1):
                hits=sum(v>>z&1 for v in masks[u])
                hist[u][hits]+=1
                if hits==9:
                    groups=[]
                    for j,row in enumerate(rows):
                        cols=sorted(range(33),key=lambda x:rank[types[j][x]])
                        cursor=0
                        out=[None]*33
                        for x in cols:
                            n=len(row[x::33])
                            part=row[cursor:cursor+n]
                            out[x]=part[::-1] if sign[lookup[types[j][x]]] else part
                            cursor+=n
                        g=Windows(patterns[j][0][u][0][tuple(pattern(s)[0] for s in out)])
                        g.wire=out
                        groups.append(g)
                    pairs[u]+=pairwise(groups,types)
    result=dict(seconds=time.monotonic()-start,alphabet=alphabet,tests=tests,hist=hist,pairs=pairs,
                local=[c for _,_,c in patterns])
    print(result['seconds'],tests,hist,pairs)
    (OUT/'local.json').write_text(json.dumps(result))
if __name__=='__main__':
    main()
