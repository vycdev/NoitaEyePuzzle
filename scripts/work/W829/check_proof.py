"""Standalone proof check. Needs Python 3.9+, public trigrams, two books and W829 JSON.
No native code, imports from other work items, secret settings or language scores.
"""
import csv
import json
import math
import time
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W829'
FULL=(1<<82)-1

def books():
    literal=json.loads((OUT/'literal.json').read_text())
    assert literal['keys']==['NOITA','SAMPO','LUMIKKI','SALAKIELI','KIRJOKANSI','TAIVAANNUPPI',
                             'KORTITRIIMUJA','EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE']
    known={}
    for lang,alpha,source in (
        ('EN27','ABCDEFGHIJKLMNOPQRSTUVWXYZ ','english_pg5186'),
        ('FI30','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ','finnish_pg7000')):
        text=(ROOT/f'data/reference_texts/kalevala_{source}.txt').read_text().upper()
        freq=Counter(text)
        total=sum(freq[c] for c in alpha)
        quotas={c:(82-len(alpha))*freq[c] for c in alpha}
        weighted={c:1+quotas[c]//total for c in alpha}
        for c in sorted(alpha,key=lambda c:-(quotas[c]%total))[:82-sum(weighted.values())]:
            weighted[c]+=1
        for layout in ('group','layers','cycle'):
            counts=Counter((alpha*4)[:82]) if layout=='cycle' else weighted
            for i,key in enumerate(['']+literal['keys']):
                if key:order=sorted(alpha,key=(key+alpha).index)
                elif layout=='cycle':order=alpha
                else:order=sorted(alpha,key=lambda c:-freq[c])
                if layout=='group':book=''.join(c*counts[c] for c in order)
                else:book=''.join(c for k in range(10) for c in order if counts[c]>k)
                label=f'{lang}/{layout}/{i}'
                assert book==literal['books'][label] and len(book)==82
                # Equality pattern by first position.
                known.setdefault(tuple(map(book.index,book)),(label,book))
    assert len(literal['books'])==54 and len(known)==43
    return dict(known.values())

def constraints():
    panels=defaultdict(list)
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            w=panels[r['message']]
            assert len(w)==int(r['index'])
            w.append(int(r['digits_base5'],5))
    assert len(panels)==9 and sum(map(len,panels.values()))==1036
    slots=list(range(83));data={}
    for k in range(1,83):
        s=pow(16807,k,2147483647)*234899046%2147483647
        a=83-k
        b=(2*a*s+2147483647)//4294967294
        slots[a],slots[b]=slots[b],slots[a]
        if k not in (9,82):continue
        visits=defaultdict(set)
        for w in panels.values():
            assert w[1:3]==[66,5] and slots[0]!=66
            for c in range(3,len(w)):
                g=w[c-1];y=[x for x in slots if x!=g].index(w[c])
                visits[c].add((g,y))
        # Tuples at the same clock impose a pair condition, including loops.
        edges=defaultdict(set)
        for group in visits.values():
            for g,y in group:
                for h,z in group:
                    if g!=h or y!=z:edges[g,h].add((y,z))
        data['D9' if k==9 else 'D']=edges
    return data

def supports(word):
    # For rank y, collect the mask of turns demanding any given (m,o).
    demands=[[] for y in range(82)]
    mask=[defaultdict(int) for y in range(82)]
    sizes=Counter(word)
    for a in range(82):
        row=word[a:]+word[:a]
        for y,c in enumerate(row):
            q=(sizes[c],row[:y].count(c))
            demands[y].append(q)
            mask[y][q]|=1<<a
    kinds=set().union(*(set(d) for d in demands))
    allowed={}
    for m,j in kinds:
        # Reduce to the common factor of the two periods.
        accepted=[q for q in kinds if (q[1]-j)%math.gcd(q[0],m)==0]
        allowed[m,j]=[sum(d.get(q,0) for q in accepted) for d in mask]
    return [[allowed[q] for q in row] for row in demands]

def graph(table,edges):
    adj=[[] for g in range(83)]
    domains=[FULL]*83
    for (g,h),pairs in edges.items():
        valid=[FULL]*82
        for y,z in pairs:
            valid=[old & constraint[z] for old,constraint in zip(valid,table[y])]
        if g==h:
            domains[g]=sum(v&(1<<i) for i,v in enumerate(valid))
        else:
            adj[g].append((h,valid))
    return domains,adj

def verify(tree,domains,adj):
    index=0
    def prove(d,pending):
        nonlocal index
        marker=tree[index]
        index+=1
        if 0 in d:
            assert marker==-1
            return
        while pending:
            low=pending & -pending
            g=low.bit_length()-1
            pending-=low
            for h,support in adj[g]:
                target=d[h];avail=d[g];missing=target
                while avail and missing:
                    bit=avail&-avail
                    missing&=~support[bit.bit_length()-1]
                    avail-=bit
                if missing:
                    if missing==target:
                        assert marker==-1
                        return
                    d[h]^=missing
                    pending|=1<<h
        # The certificate has no authority to remove a turn.
        assert 0<=marker<83
        remaining=d[marker]
        assert remaining&(remaining-1)
        while remaining:
            bit=remaining&-remaining
            child=d.copy();child[marker]=bit
            prove(child,1<<marker)
            remaining-=bit
    prove(domains.copy(),(1<<83)-1)
    assert index==len(tree)

def main():
    start=time.monotonic();cpu=time.process_time()
    source=json.loads((OUT/'proof.json').read_text())['rows']
    trees={(deck,label):tree for deck,label,tree in source}
    words=books();net=constraints()
    assert len(trees)==len(source)==86
    assert set(trees)=={(deck,label) for deck in net for label in words}
    check=nodes=leaves=damaged=0
    for label,word in words.items():
        table=supports(word)
        for deck,edges in net.items():
            d,adj=graph(table,edges)
            tree=trees[deck,label]
            verify(tree,d,adj)
            check+=1;nodes+=len(tree);leaves+=tree.count(-1)
            if not damaged and len(tree)>1:
                for wrong in (tree[:-1],[-1],tree+[0]):
                    try:verify(wrong,d,adj)
                    except (AssertionError,IndexError):damaged+=1
                    else:raise AssertionError('accepted damaged proof')
        if check%10==0:print(check,nodes,time.process_time()-cpu,flush=True)
    assert damaged==3
    print(json.dumps(dict(trees=check,nodes=nodes,leaves=leaves,damaged_rejected=damaged,
                          cpu=time.process_time()-cpu,elapsed=time.monotonic()-start)))
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    main()
