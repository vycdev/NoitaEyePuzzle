"""Count ordered tuples of verse starts by exact branching depths."""
from collections import Counter, defaultdict
from itertools import product,combinations
import json
from time import perf_counter
from verse import BOOKS,runos,LENS,masks,valid,legal_starts,READ
from trial import A,OUT,stream,MENU,LABEL,inputs

DEPTH=[23,23,23,4,8,4,19,19,19]
TREE=(1,(23,0,1,2),(4,3,5,(8,4,(19,6,7,8))))


def inject(rows):
    # Assign at most one child slot per next letter.
    n=len(rows)
    ways=[1]+[0]*((1<<n)-1)
    alphabet=set().union(*rows)
    if len(alphabet)<n:
        return 0
    for ch in alphabet:
        for mask in reversed(range(1<<n)):
            for j,r in enumerate(rows):
                if mask&(1<<j):
                    ways[mask]+=ways[mask^(1<<j)]*r[ch]
    # Exclude coincidences among 2 or 3 labeled children independently.
    total=1
    for r in rows:
        total*=sum(r.values())
    for i,j in combinations(range(n),2):
        bad=sum(rows[i][ch]*rows[j][ch] for ch in alphabet)
        if n==3:
            bad*=sum(rows[3-i-j].values())
        total-=bad
    if n==3:
        total+=2*sum(rows[0][ch]*rows[1][ch]*rows[2][ch] for ch in alphabet)
    assert total==ways[-1]
    return total


def combine(leaves,node=TREE,parent=0):
    if isinstance(node,int):
        return leaves[node]
    d,*children=node
    arms=[combine(leaves,c,d) for c in children]
    answer=Counter()
    for prefix in set.intersection(*(set(arm) for arm in arms)):
        n=inject([arm[prefix] for arm in arms])
        if n:
            answer[prefix[:parent+1]]+=n
    if parent==0:
        return sum(answer.values())
    return group(answer)


def group(counts):
    g=defaultdict(Counter)
    for token,n in counts.items():
        g[token[:-1]][token[-1]]+=n
    return g


def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))


def check():
    w=inputs()
    actual={(i,j):lcp(w[i][2:],w[j][2:]) for i,j in combinations(range(9),2)}
    tiny=[bytearray(24) for i in DEPTH]
    def branch(node):
        if isinstance(node,int):
            return [node]
        idx=[]
        for j,c in enumerate(node[1:]):
            for i in branch(c):
                tiny[i][node[0]]=j
                idx.append(i)
        return idx
    branch(TREE)
    for broken in (False,True):
        if broken:
            tiny[0][23]=tiny[1][23]
        options=[[bytes(v),bytes(v)] for v in tiny]
        brute=sum(all(lcp(t[i],t[j])==n for (i,j),n in actual.items()) for t in product(*options))
        assert brute==(0 if broken else 512)
        assert brute==combine([group(Counter(v[:d+1] for v in row)) for row,d in zip(options,DEPTH)])


def starts(mask):
    for i,b in enumerate(mask.to_bytes((mask.bit_length()+7)//8,'little')):
        while b:
            bit=b&-b
            yield 8*i+bit.bit_length()-1
            b-=bit


def run():
    before=perf_counter()
    check()
    prev=json.loads((OUT/'continuity.json').read_text())
    keys=[stream(m,135) for m in MENU]
    results={}
    for book in BOOKS:
        data=[]
        for text in runos(*book):
            chars,diff=masks(text)
            valid_n={n:valid(chars,n,len(text)) for n in LENS}
            good=[sum(chars[x] for x in range(29) if A[(x+d)%83] in READ) for d in range(83)]
            data.append((text,chars,diff,valid_n,good))
        by_arm={}
        for label,k in zip(LABEL,keys):
            leaves=[Counter() for _ in DEPTH]
            ambiguous=Counter()
            for text,chars,diff,ok,good in data:
                for i,(n,d) in enumerate(zip(LENS,DEPTH)):
                    live=legal_starts(k,chars,diff,[n],ok[n])
                    leaves[i].update(text[j:j+d+1] for j in starts(live))
                    if i==4:
                        tied=0
                        for h in keys:
                            if h==k:
                                continue
                            v=live
                            for t in range(n):
                                v&=good[(h[t]-k[t])%83]>>t
                                if not v:
                                    break
                            tied|=v
                        ambiguous.update(text[j:j+d+1] for j in starts(tied))
            ref=prev[book[0]][label]
            assert [sum(c.values()) for c in leaves]==ref['counts']
            assert sum(ambiguous.values())==sum(ref['rivals'].values())
            tables=list(map(group,leaves))
            del leaves
            count=combine(tables)
            tables[4]=group(ambiguous)
            tie=combine(tables)
            assert 0<=tie<=count<=ref['legal_product']
            by_arm[label]=[count,tie]
            print(book[0],label,count,tie,flush=True)
            del tables
        results[book[0]]=by_arm
    (OUT/'tree.json').write_text(json.dumps(results,indent=2)+'\n')
    print(perf_counter()-before)

if __name__=='__main__':
    run()
