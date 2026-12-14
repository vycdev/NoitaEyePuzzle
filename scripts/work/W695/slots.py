"""Follow-up 1. Treat the slot held by the previous output as a convention."""
import hashlib
from functools import lru_cache
import itertools
import random
import time
from collections import Counter

import physical as ph
from rewind import S,P,G,sc,NAMES,BOOKS,inputs,suffixes,save,sha

@lru_cache(maxsize=16384)
def action(q):
    return sc.inverse(q)+bytes(256-len(q))


def test(bank,h,d,wire):
    lookup = {q[h]: (k, action(q)) for k,q in enumerate(bank)}
    assert len(lookup)==len(bank) and h not in lookup
    pos = sc.inverse(d)
    token = bytearray()
    for c in wire:
        k = pos[c]
        choice = lookup.get(k)
        if not choice:
            break
        a,perm = choice
        token.append(a)
        pos = pos.translate(perm)
    else:
        k=None
    # Compare every event to direct post-gather emission. No position map.
    for i,c in enumerate(wire):
        possible = [j for j,q in enumerate(bank) if d[q[h]]==c]
        if i==len(token):
            assert not possible and d.index(c)==k
            break
        assert possible==[token[i]]
        d = bytes(d[s] for s in bank[possible[0]])
        assert d[h]==c
    return bytes(token),k


def controls():
    checks = Counter()
    for n in [3,4]:
        allq = list(map(bytes,itertools.permutations(range(n))))
        for h in range(n):
            choices = [[q for q in allq if q[h]==a] for a in range(n) if a!=h]
            for bank in itertools.product(*choices):
                for pt in itertools.product(range(n-1),repeat=2):
                    d=bytes(range(n))
                    body=sc.emit(bytes(r[h] for r in bank),bank,d,pt)
                    assert test(bank,h,d,body)==(bytes(pt),None)
                    checks['tiny']+=1
    rng=random.Random(695)
    for h in range(83):
        for size in (1,27,30,37,82):
            rows=[]
            for a in rng.sample([i for i in range(83) if i!=h],size):
                q=rng.sample(range(83),83)
                b=q.index(a)
                q[h],q[b]=q[b],q[h]
                rows.append(bytes(q))
            d=bytes(rng.sample(range(83),83))
            pt=bytes(rng.randrange(size) for _ in range(100))
            body=sc.emit(bytes(r[h] for r in rows),rows,d,pt)
            assert test(rows,h,d,body)==(pt,None)
            assert test(rows,h,d,body+body[-1:])==(pt,h)
            checks['plants']+=1
    return checks


def menu(stride):
    # All slots share one chronological raw tape. Use a growing prefix.
    back = pow(G,-stride,P)
    x = S
    seq = [[],[]]
    borders = []
    for h,inv in itertools.product(range(83),range(2)):
        sizes = range(1,38 if h else 83)
        def tops():
            nonlocal x
            for i in range(10000):
                if i==len(seq[0]):
                    x = x*back%P
                    q,_ = sc.fy(x)
                    seq[0].append(q)
                    seq[1].append(sc.inverse(q))
                yield (seq[inv][i][h]-h)%83
        edges,n,stop=suffixes(tops(),sizes)
        assert stop!='cap'
        borders.append((h,inv,n,stop,edges))
    starts,q,invq = ph.history(S,stride,len(seq[0]))
    assert [q[::-1],invq[::-1]]==seq and starts[0]==x
    for h,inv,n,stop,edges in borders:
        a=(q,invq)[inv][-n:]
        # Swap names 0 and h only in the forward top tape.
        tt=[0 if r[h]==h else (h if r[h]==0 else r[h]) for r in a]
        assert ph.all_starts(tt,edges)==edges
        for size,vals in edges.items():
            for dist in vals:
                # A reverse pass must retain the oldest row using each site.
                found={r[h]:r for r in seq[inv][:dist] if r[h]!=h}
                seen={h}
                bank=[]
                for i,row in enumerate(a[-dist:],1):
                    if row[h] not in seen:
                        seen.add(row[h])
                        bank.append(row)
                        if len(bank)==size:
                            break
                assert len(bank)==size and i==dist and bank[-1]==a[-1]
                assert all(found[r[h]]==r for r in bank)
                yield (stride,inv,h,size,dist,starts[-dist]),bank
    return borders


def run():
    t=time.perf_counter()
    ctrl=controls()
    decks,data=inputs()
    stats,groups,proof,complete,witnesses = Counter(),{},[],[],{}
    signatures=set()
    digest=hashlib.sha256()
    for stride in [82,83]:
        gen = menu(stride)
        while True:
            try:
                key,bank=next(gen)
            except StopIteration as e:
                for h,inv,n,stop,edges in e.value:
                    proof.append([stride,inv,h,n,stop,[[k,l[0],l[-1]] for k,l in edges.items() if l]])
                break
            _,inv,h,a,dist,seed=key
            tag = 'zero' if h==0 else 'other'
            signatures.add((h,sha(b''.join(sorted(bank)))))
            if not h and a in [27,30,74,82]:
                stats['overlap']+=1
            g=groups.setdefault(tag,Counter())
            g['banks']+=1
            g['max_size']=max(g['max_size'],a)
            for deck,f in itertools.product(decks,[1,3]):
                packet=[]
                for name,msg in zip(NAMES,data):
                    pt,fail=test(bank,h,decks[deck],msg[f:])
                    packet.append(len(pt))
                    details=[*key,deck,f,name,list(pt),fail,None if fail is None else msg[f+len(pt)]]
                    digest.update(bytes([len(pt),fail if fail!=None else 255])+pt)
                    g['panels']+=1
                    g['depth_'+str(len(pt))]+=1
                    if fail is None:
                        complete.append([details,{k:''.join(b[i] for i in pt)
                                                  for k,b in BOOKS.items() if len(b)==a}])
                    if tag not in witnesses or len(pt)>len(witnesses[tag][9]):
                        witnesses[tag]=details
                g['joint_'+str(min(packet))]+=1
                g['packets']+=1
    stats['distinct_unnamed']=len(signatures)
    stats['max_checked']=max(r[3] for r in proof)
    info=dict(controls=ctrl,groups=groups,stats=stats,
              digest=digest.hexdigest(),deepest=witnesses,complete=complete,
              bounds=proof,seconds=time.perf_counter()-t)
    for tag,group in groups.items():
        assert len(witnesses[tag][9])==max(int(k[6:]) for k in group if k.startswith('depth_'))
    assert info['digest']=='3ae26a0f343d55197ebfb741d333f3b52fcd4acdcb1f77b05a6468badccf5f7a'
    print({k:v for k,v in info.items() if k!='bounds'})
    save('slots',info)


if __name__=='__main__':
    run()
