"""Last sensitivity: separate necessary conditions on all arbitrary-space survivors."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import time
from inputs806 import I, OUT, eyes, packets, slots, source, save
from compare import native, cpu
from practice import check
from spacing import expand,recover


def disagreement(wires,options):
    a,b=wires
    shared=sorted(set(a)&set(b))
    left,right=options
    # Bit one at (i,j) iff this shared card has one owner in that pair.
    masks=[]
    n=len(right)
    z=n*len(left)
    assert z<2_000_000
    for v in shared:
        at=a.index(v)
        bt=b.index(v)
        posting=defaultdict(int)
        for j,t in enumerate(right):
            posting[t[bt]] |= 1<<j
        bit=0
        for t in reversed(left):
            bit=(bit<<n)|posting[t[at]]
        masks.append(bit)
    # Minimum mismatches by a threshold table. ge[k] retains all
    # pairs agreeing on at least k cards seen to date.
    ge=[(1<<z)-1]+[0]*len(shared)
    for i,mask in enumerate(masks):
        for k in range(i+1,0,-1):
            ge[k]|=ge[k-1]&mask
    top=max(k for k,m in enumerate(ge) if m)
    assert top<len(shared)
    witness=None
    for length in range(1,len(shared)+1):
        for js in combinations(range(len(shared)),length):
            candidate=masks[js[0]]
            for j in js[1:]:
                candidate &= masks[j]
                if not candidate:
                    break
            if not candidate:
                witness=js
                break
        if witness:
            break
    # Explicit enumeration. Compare the entire agreement distribution.
    A=[tuple(t[a.index(v)] for v in shared) for t in left]
    B=[tuple(t[b.index(v)] for v in shared) for t in right]
    hist=Counter()
    for x in A:
        for y in B:
            hist[sum(u==v for u,v in zip(x,y))]+=1
            assert any(x[j]!=y[j] for j in witness)
    tail=0
    for j in range(len(shared),-1,-1):
        tail+=hist[j]
        assert bin(ge[j]).count('1')==tail
    return dict(shared=len(shared),distinct_pairs=z,agree=hist,min_conflict=len(shared)-top,
                core_raw_c=[(a.index(shared[j])+3,b.index(shared[j])+3) for j in witness])


def main():
    before,wall=time.process_time(),time.monotonic()
    data,starts,sizes,_=source()
    stripped=data.replace(b'\x1d',b'')
    rows,decks,_=eyes()
    wires=tuple(bytes(rows[k][3:65]) for k in (0,6))
    result=json.loads((OUT/'spacing.json').read_text())
    options=[]
    recovery=[]
    cells=[]
    for k,w in enumerate(wires):
        matches,info=expand(stripped,w,sizes,0,1000)
        ref=result['receipts'][k]
        assert info['work']==ref['routes'][0]['work'] and len(matches)==ref['weighted']
        opts=Counter(recover(stripped,62,i,mask) for i,mask in sorted(matches))
        assert len(opts)==ref['distinct']
        recovery.append(dict(unique_starts=len({i for i,_ in matches}),cpu=info['cpu']))
        options.append(opts)
        print(k,recovery[-1],len(opts),flush=True)
        for packet,rr,dd in packets(rows,decks):
            for d,(B,s) in dd.items():
                streams=[]
                for delay in range(3):
                    streams.append((delay,s))
                    s=I.step(s)
                cards,g=slots(rr,B,3)
                wire=cards[k][:62]
                for delay,state in streams:
                    bits=native(sizes,[wire+bytes([g])],list(opts),state)
                    summary=[]
                    for j,mode in enumerate(('pause','always')):
                        hits=[t for t,flag in zip(opts,bits) if flag&(1<<j)]
                        for t in hits:
                            check(sizes,[(wire,t)],g,state,mode,True)
                        summary.append([len(hits),sum(opts[t] for t in hits)])
                    cells.append([k,packet,d,delay,summary])
                if time.process_time()-before>1460:
                    raise TimeoutError('CPU')
        print('checked timing',k,time.process_time()-before,flush=True)
    stats=disagreement(wires,options)
    print(stats,flush=True)
    save('spaced_draws.json',dict(coverage=recovery,cells=cells,agreement=stats,native_cpu=cpu,
                                  cpu=time.process_time()-before,wall=time.monotonic()-wall))


if __name__=='__main__':
    main()
