"""Full, distinct within-word permutations, without constructing all products."""
import json
from collections import Counter
from itertools import permutations, product
from math import factorial, prod
from time import monotonic
from weave import OUT, WORDS, ARMS, panels, windows, rng, weave, tokens, pattern, check_hit, route

BANK=sum(WORDS,())
TOTAL=prod(factorial(len(w))//prod(factorial(v) for v in Counter(w).values()) for w in BANK)


def layout(arm):
    sizes=tuple(tuple(str(i+3*l)*len(w) for i,w in enumerate(row)) for l,row in enumerate(WORDS))
    return [int(x) for l,x in weave(sizes,*arm[:2])]


def by_letter(bank,order,tag,w):
    # Enumerate permutations of repeated letters only once. If a prefix
    # fails at its next cell, every suffix of the remaining words fails.
    inventory=[Counter(x) for x in bank]
    choices=[sorted(c) for c in inventory]
    row=[]
    ans=[]
    def visit(i,mass):
        if i==len(w):
            assert mass==1
            ans.append(''.join(x[0] for x in row))
            return 1
        k=order[i]
        total=sum(inventory[k].values())
        checked=0
        for c in choices[k]:
            if not inventory[k][c]:
                continue
            portion=mass*inventory[k][c]//total
            bit=1-row[-1][1] if i and row[-1][0]==c else 0
            x=(c,bit,k//3 if tag else 0)
            if any((w[i]==w[j])!=(x==y) for j,y in enumerate(row)):
                checked+=portion
            else:
                inventory[k][c]-=1
                row.append(x)
                checked+=visit(i+1,portion)
                row.pop()
                inventory[k][c]+=1
        assert checked==mass
        return checked
    mass=prod(factorial(len(x))//prod(factorial(v) for v in c.values()) for x,c in zip(bank,inventory))
    assert visit(0,mass)==mass
    return sorted(ans)


def by_word(bank,order,tag,w):
    # Test each word as a unit. A flag is determined as soon as its
    # maximal equal-letter suffix has a known left boundary.
    seq=[None]*len(order)
    idx=[[j for j,k in enumerate(order) if k==i] for i in range(len(bank))]
    ans=[]
    def viable():
        flags={}
        for i,c in enumerate(seq):
            if c is None:
                continue
            j=i
            while j and seq[j-1]==c:
                j-=1
            if j==0 or seq[j-1] is not None:
                flags[i]=(order[i]//3 if tag else 0,c,(i-j)%2)
            for h in range(i):
                if w[h]==w[i] and seq[h] is not None and c!=seq[h]:
                    return False
                if i in flags and h in flags and (flags[h]==flags[i])!=(w[h]==w[i]):
                    return False
        return True
    def visit(todo):
        if not todo:
            ans.append(''.join(seq))
            return
        def score(k):
            constrained=sum(any(seq[j] is not None and w[j]==w[i] for j in range(len(w))) for i in idx[k])
            return len(bank[k])-constrained,k
        k=min(todo,key=score)
        def candidates():
            if len(bank[k])<8:
                yield from sorted(set(permutations(bank[k])))
                return
            assert len(set(bank[k]))==len(bank[k])
            forced={w[j]:x for j,x in enumerate(seq) if x is not None}
            slots=[forced.get(w[j]) for j in idx[k]]
            free=sorted(set(bank[k])-set(slots))
            if len(free)==slots.count(None):
                for rest in permutations(free):
                    stream=iter(rest)
                    yield tuple(c or next(stream) for c in slots)
        for word in candidates():
            for i,c in zip(idx[k],word):
                seq[i]=c
            if viable():
                visit(todo-{k})
            for i in idx[k]:
                seq[i]=None
    visit(set(range(len(bank))))
    return sorted(ans)


def possible(bank,order,tag,w):
    # Necessary per-rank word intersection, and the strongest possible
    # class ceiling if each repeated base name can supply a second flag.
    names=Counter((k//3 if tag else 0,c) for k,x in enumerate(bank) for c in x)
    if len(set(w))>sum(min(2,v) for v in names.values()):
        return 'capacity'
    for r in set(w):
        ids=[k for k,x in zip(order,w) if x==r]
        if tag and len({k//3 for k in ids})>1:
            return 'language'
        if not any(all(bank[k].count(c)>=ids.count(k) for k in ids) for c in bank[ids[0]]):
            return 'letter'
    return 'possible'


def independent_filter(bank,order,tag,w):
    # Per-word letter slots must accommodate each rank group as a whole.
    places=Counter((k//3*tag,c) for k,word in enumerate(bank) for c in word)
    if len(set(w))>len(places)+sum(x>=2 for x in places.values()):
        return False
    for i,x in enumerate(w):
        if x in w[:i]:
            continue
        need=Counter(order[j] for j in range(len(w)) if w[j]==x)
        if not any(all(l==k//3*tag and n<=bank[k].count(c) for k,n in need.items()) for l,c in places):
            return False
    return True


def controls():
    for trial in range(32):
        r=rng('toy',trial)
        bank=('AAB','ABA','C','AB','AC','B')
        order=[k for k,x in enumerate(bank) for c in x]
        r.shuffle(order)
        tag=trial%2
        lines=[]
        for variant in product(*(set(permutations(x)) for x in bank)):
            stream=list(map(iter,variant))
            events=[(k//3,next(stream[k])) for k in order]
            lines.append((pattern(tokens(events,tag)),''.join(x for l,x in events)))
        w=r.choice(lines)[0] if trial%3 else tuple(r.randrange(4) for _ in order)
        ans=sorted(x for q,x in lines if q==w)
        assert not ans or possible(bank,order,tag,w)=='possible'
        assert by_word(bank,order,tag,w)==by_letter(bank,order,tag,w)==ans


def main():
    start=monotonic()
    controls()
    out=dict(total=TOTAL,arms=[])
    rows=list(windows(panels()))
    for arm in ARMS:
        order=layout(arm)
        tag=arm[-1]
        h=Counter()
        hits=[]
        for n,s,w in rows:
            key=possible(BANK,order,tag,w)
            h[key]+=1
            assert independent_filter(BANK,order,tag,w)==(key=='possible')
            if key=='possible':
                lines=by_letter(BANK,order,tag,w)
                assert lines==by_word(BANK,order,tag,w)
                for line in lines:
                    words=[''.join(c for k,c in zip(order,line) if k==i) for i in range(6)]
                    tracks=tuple(tuple(words[i:i+3]) for i in (0,3))
                    t=tokens(weave(tracks,*arm[:2]),tag)
                    check_hit(w,t,route(*arm[:2]),tracks)
                    hits.append((n,s,words))
        print(arm,h,len(hits),monotonic()-start,flush=True)
        out['arms'].append(dict(arm=arm,filter=h,hits=hits))
    out['seconds']=monotonic()-start
    (OUT/'words.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
