"""Descriptive conditional rank of the free-choice menu maximum."""
import random
from common import *
from free import reach
th=C.CDLL(str(TMP/'threshold.so'))
th.threshold.argtypes=[I,V,V,I,V,V,V,V]
th.threshold.restype=I


def randomize(b,order):
    active=[j for j in order if j and b[j] not in (5,66)]
    d=list(b)
    for i,j in zip(sorted(active),active):d[i]=b[j]
    assert d[0]==b[0] and tuple(d[74:])==b[74:] and sorted(d)==list(range(83))
    for k in (5,66):assert d.index(k)==b.index(k)
    return tuple(d)


def main():
    before=time.process_time()
    wires,_=inputs()
    rng=random.Random(742)
    ref=json.loads((OUT/'free.json').read_text())['cells']
    packets=[]
    cells=[s for s in settings() if s.sel=='key']
    for rep in range(200):
        order=list(range(74))
        if rep:rng.shuffle(order)
        b={d:randomize(orig,order) for d,orig in W.decks().items()}
        hits=[];max_tests=0
        for st,r in zip(cells,ref):
            st.B=b[st.deck]
            assert label(st)==r['cell']
            l,rp=[packet(st,w[st.start:st.start+30]) for w in wires]
            src,idx,_=source(st.lang)
            counts=(I*3)()
            total=th.threshold(l.A,src,idx.buffer_info()[0],len(idx),l.k,l.y,rp.y,counts)
            assert total>=0
            max_tests=max(max_tests,counts[2])
            if rep==0:
                v=[u for u in r['tiers'] if u[0]==30]
                assert total==(v[0][-1] if v else 0)
                for q,num in zip((l,rp),counts):
                    assert num==reach(q,src,idx,1).count(30)
            hits.append(total)
            if time.process_time()-before>1500:raise TimeoutError
        packets.append(dict(vector=hits,individual=max_tests,order_sha=digest(bytes(order))))
        if rep%20==0:print(rep,time.process_time()-before,flush=True)
    assert len({r['order_sha'] for r in packets})==200
    count=sum(any(r['vector']) for r in packets[1:])
    save('null.json',dict(cpu=time.process_time()-before,at_least=count,rank=(1+count)/200,
          order=[label(st) for st in cells],packets=packets))
    print(count,(1+count)/200)


if __name__=='__main__':main()
