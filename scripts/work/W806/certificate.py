"""Small public contradictions. Outputs event indices, never excerpts."""
from collections import Counter
import itertools
from functools import lru_cache
import time
from inputs806 import I, eyes, packets, slots, source, save
from screen import index_filter, signature
from practice import check


def requirements(w):
    return [(i,j) for i,v in enumerate(w) for j in range(i+1,len(w)) if v==w[j]]


def proof(w,data,starts):
    req = requirements(w)
    stop = len(data)-len(w)+1
    allowed = bytearray((stop+7)//8)
    for i in starts:
        allowed[i>>3] |= 1<<(i%8)
    active = int.from_bytes(allowed,'little')

    @lru_cache(None)
    def delta(k):
        hist = bytearray((len(data)+7)//8)
        for i in range(len(data)-k):
            if data[i]==data[i+k]:
                hist[i>>3] |= 1<<(i%8)
        return int.from_bytes(hist,'little')

    masks = [(delta(j-i)>>i)&active for i,j in req]
    overlap = active
    for m in masks:
        overlap &= m
    if overlap:
        return None
    tests = []
    for k in range(1,len(req)+1):
        best = None
        total = 0
        for indices in itertools.combinations(range(len(req)),k):
            common = masks[indices[0]]
            for j in indices[1:]:
                common &= masks[j]
                if not common:
                    break
            if not common:
                subset = tuple(req[z] for z in indices)
                key = max(y for _,y in subset), subset
                if best is None or key<best:
                    best=key
                total += 1
        tests.append(total)
        if best is not None:
            break
    subset = best[1]
    direct = [0]*k
    # Inverted computation: mark all (k-1)-sets witnessed by even one
    # actual start. If each is seen, every smaller subset also has support.
    small = set(itertools.combinations(range(len(req)),k-1))
    for a in starts:
        row = data[a:a+len(w)]
        for u,(i,j) in enumerate(subset):
            if row[i]!=row[j]:
                break
            direct[u]+=1
        else:
            raise AssertionError('unexpected witness')
        if small:
            ok = [h for h,(i,j) in enumerate(req) if row[i]==row[j]]
            small.difference_update(itertools.combinations(ok,k-1))
    assert not small and direct[-1]==0
    return dict(pairs=len(req),events=[(x+1,y+1) for x,y in subset],remain=direct,
                zero_subsets_by_size=tests,starts=len(starts))


def difference(n,m,events):
    # W742 capacity.py cap_ok, specialized to a fixed linear group and
    # root-to-slot counts. P(j) counts cards before j. Ask only whether
    # these particular ranks can coexist, ignoring all other owners.
    arcs = [(n,0,-m),(0,n,m)]
    for i in range(n):
        arcs.extend(((i,i+1,1),(i+1,i,0)))
    for v,q in events:
        arcs.extend(((0,v,q),(v,0,-q),(v+1,v,-1)))
    d = [0]*(n+1)
    for _ in range(n+1):
        change = False
        for a,b,w in arcs:
            if d[b]>d[a]+w:
                d[b]=d[a]+w
                change=True
        if not change:
            return True
    return False


def direct(n,m,events):
    # Independently partition the physical slots into consecutive gaps.
    if len(set(dict(events).items()))!=len(set(events)):
        return False
    rows = sorted(set(events))
    if len(rows)==1:
        v,q = rows[0]
        return any(x==q and 0<=m-1-x<=n-1-v for x in range(v+1))
    (v,q),(u,r) = rows
    return any(x==q and x+1+y==r and 0<=m-2-x-y<=n-1-u
               for x in range(v+1) for y in range(u-v))


def small_conflict(w,t,g,s,sizes):
    owners = dict(zip(w,t))
    assert g in owners
    demands = []
    prev = g
    for j,(v,x) in enumerate(zip(w,t)):
        d = owners[prev]==x
        k = sizes[x]-d
        assert k>0
        if k>1:
            s = I.step(s)
        demands.append((v,I.draw(k,s)+(d and prev<v)))
        prev=v
    for k in (1,2):
        for js in itertools.combinations(range(len(t)),k):
            if len({t[i] for i in js})!=1:
                continue
            events = [demands[i] for i in js]
            m = sizes[t[js[0]]]
            assert difference(83,m,events)==direct(83,m,events)
            if not direct(83,m,events):
                return dict(events=[i+1 for i in js],sizes=m,slot_and_zero_rank=events)
    return None


def e4(rows,decks,data,starts,sizes):
    group = Counter(data[i:i+20] for i in starts)
    result = []
    for d,(B,s) in decks.items():
        (_,w),g = slots(rows,B,3)
        ok = index_filter(w[:20],group,sizes,0)[0]
        hits = {t for t in ok if check(sizes,[(w[:20],t)],g,s,'pause')=='ok'}
        for i in starts:
            if data[i:i+20] in hits:
                t = data[i:i+21]
                assert check(sizes,[(w[:21],t)],g,s,'pause')!='ok'
                result.append([d,small_conflict(w[:21],t,g,s,sizes)])
    assert len(result)==3
    return result


def main():
    before = time.process_time()
    assert proof(b'abacb',b'mnmqn',[0]) is None
    assert proof(b'abacb',b'abcdefg',range(3))['remain']==[0]
    for m in range(1,7):
        possible = list(itertools.combinations(range(6),m))
        for events in itertools.combinations_with_replacement(itertools.product(range(6),range(m)),2):
            assert direct(6,m,events)==difference(6,m,events)==any(
                all(g[q]==v for v,q in events) for g in possible)
    data,starts,sizes,_ = source()
    rows,decks,_ = eyes()
    plain = data.replace(b'\x1d',b'')
    cards = {}
    for f in (1,3):
        wires,g = slots(rows,list(range(83)),f)
        for _,rr,dd in packets(rows,decks):
            for B,_ in dd.values():
                assert signature(*slots(rr,B,f))==signature(wires,g)
        for name,w in zip(('E1','E4'),wires):
            label = name+'.c'+str(f)
            cards[label] = [proof(w,data,starts),proof(w,data,range(len(data)-63)),
                            proof(w,plain,range(len(plain)-63))]
            print(label,cards[label],flush=True)
    short = e4(rows,decks,data,starts,sizes)
    print(short)
    save('certificate.json',dict(sets=cards,E4=short,cpu=time.process_time()-before))


if __name__ == '__main__':
    main()
