"""Existence replay via concrete tuples of K offsets, without tuple counts."""
from itertools import product,combinations,groupby
import json
from time import perf_counter
from verse import BOOKS,runos,LENS,masks,valid,legal_starts,READ
from tree import starts,DEPTH
from audit import wires,lookup
from trial import A,OUT,LABEL,MENU,replay,stream,encode,decode,legal,score

def join(n,*children):
    # Keep one tuple per common stem if all next letters can differ.
    buckets=[]
    for child in children:
        bucket={}
        for prefix,locations in child.items():
            bucket.setdefault(prefix[:n],{})[prefix[n]]=locations
        buckets.append(bucket)
    result={}
    for stem in sorted(set.intersection(*(set(b) for b in buckets))):
        for letters in product(*(sorted(b[stem]) for b in buckets)):
            if len(set(letters))==len(children):
                result[stem]={i:v for b,ch in zip(buckets,letters) for i,v in b[stem][ch].items()}
                break
    return result


def build(leaves,e3):
    left=join(23,*leaves[:3])
    right=join(19,*leaves[6:])
    inner=join(8,e3,right)
    other=join(4,leaves[3],inner,leaves[5])
    return join(1,left,other)


def triads(texts,d):
    # Require three distinct followers even before checking wire legality.
    tokens=sorted(t[j:j+d+1] for t in texts for j in range(len(t)-96))
    return {s for s,g in groupby(tokens,lambda t:t[:d]) if len(set(g))>=3}


def check(w,texts,label,tied,actual):
    plain=[texts[w[i][0]][w[i][1]:w[i][1]+n] for i,n in enumerate(LENS)]
    key=replay(MENU[LABEL.index(label)],135)
    packet=[encode([50,66],s,key) for s in plain]
    assert all(legal(x[2:]) for x in packet)
    def common(a,b):
        return next(i for i,(u,v) in enumerate(zip(a,b)) if u!=v)
    for i,j in combinations(range(9),2):
        assert common(packet[i][2:],packet[j][2:])==common(actual[i],actual[j])
    winners=[]
    for name,m in zip(LABEL,MENU):
        k=stream(m,135)
        readings=[decode(x,k) for x in packet]
        lut=lookup(name)
        assert readings==[''.join(col[v] for col,v in zip(lut,x[2:])) for x in packet]
        if name==label:
            assert readings==plain
        if score(readings)[0]==135:
            winners.append(name)
    assert label in winners and (len(winners)>1)==tied
    return dict(starts=[[w[i][0]+1,w[i][1]] for i in range(9)],winners=winners)


def run():
    before=perf_counter()
    actual=wires()
    counts=json.loads((OUT/'tree.json').read_text())
    keys=[stream(m,135) for m in MENU]
    result={}
    for book in BOOKS:
        texts=list(runos(*book))
        possible={d:triads(texts,d) for d in (19,23)}
        by_label={}
        for label,k in zip(LABEL,keys):
            leaves=[{} for _ in DEPTH]
            ambiguous={}
            for r,t in enumerate(texts):
                chars,diff=masks(t)
                ok={n:valid(chars,n,len(t)) for n in LENS}
                for i,(n,d) in enumerate(zip(LENS,DEPTH)):
                    live=legal_starts(k,chars,diff,[n],ok[n])
                    if i==4:
                        tied=0
                        for h in keys:
                            if h==k:
                                continue
                            v=live
                            for q in range(135):
                                v&=sum(chars[x] for x in range(29) if A[(x+h[q]-k[q])%83] in READ)>>q
                                if not v:
                                    break
                            tied|=v
                        for j in starts(tied):
                            ambiguous[t[j:j+d+1]]={i:(r,j)}
                        live^=tied
                    for j in starts(live):
                        if d in possible and t[j:j+d] not in possible[d]:
                            continue
                        leaves[i][t[j:j+d+1]]={i:(r,j)}
            total,tie=counts[book[0]][label]
            examples=[]
            for status,sub,expected in [(False,leaves[4],total-tie),(True,ambiguous,tie)]:
                root=build(leaves,sub)
                assert bool(root)==bool(expected)
                if root:
                    examples.append(check(next(iter(root.values())),texts,label,status,actual))
            by_label[label]=examples
            print(book[0],label,len(examples),flush=True)
        result[book[0]]=by_label
    (OUT/'witness.json').write_text(json.dumps(result,indent=2)+'\n')
    print(perf_counter()-before)

if __name__=='__main__':
    run()
