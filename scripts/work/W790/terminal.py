"""Follow-up 4, synthetic only. Project away the final W2 letter and test its row."""
from concurrent.futures import ThreadPoolExecutor
from copy import copy
from inputs import (IDS, L, prepare, replay, save, digest)
from controls import fmt, invoke
from last import pair
from project import read
from run import ROUTES, stamp


def make(cid):
    c,_,_,pins,tests=pair(cid)
    _,_,first=pins[0]
    pi=list(map(int,pins[0][0].splitlines()[-1].split()))[2::2]
    packet=tests[0][1]
    ys=[L.trace(c,z) for z in packet]
    t=len(ys[3])-1
    assert t>0 and all(i==3 or y[:t]!=ys[3][:t] for i,y in enumerate(ys))
    letters,bad=L.decode_forward(c,packet[3],first,pi,c.tape)
    assert bad is None
    row=(pi[letters[-2]]+c.tape[t])%30
    sets=[frozenset(q[j] for j in c.C) for q in c.Q[:30]]
    assert len(set(sets))==30 and all(len(s)==30 for s in sets)
    # All legal completions for this setting by physical letter trials.
    w=packet[3]
    symbols={L.encode_wire(c,w[:c.frame],first,pi,c.tape,letters[:-1]+[x])[-1] for x in range(30)}
    deck=[v for v in c.B if v!=w[-2]]
    assert {rank for rank,v in enumerate(deck) if v in symbols}==sets[row]
    assert len(symbols)==30 and w[-1] in symbols
    # Fresh terminal value. Assign a harmless letter only on the allowed
    # rows. The last occurrence has no successor and reads no further digits.
    ys[3][-1]=82
    def trial(same,supplied):
        aux=copy(c)
        aux.D=[z+[0 if a<30 and ((a==row)==same) else -1] for a,z in enumerate(c.D)]
        data=fmt(f'end{cid}_{int(same)}_{int(supplied)}',aux,ys,
                 list(enumerate(pi)) if supplied else [])
        return data,1 if supplied else 20,first if supplied else -1
    return c,packet,row,sets,[trial(True,True),trial(False,True),trial(False,False)]


def replay_new(c,w,row,sets,wit):
    first,*pi=wit
    seq=w[3]
    js,bad=L.decode_forward(c,seq[:-1],first,pi,c.tape)
    assert bad is None
    other=(pi[js[-1]]+c.tape[len(js)])%30
    assert other!=row
    rank=min(sets[other]-sets[row])
    deck=list(c.B)
    deck.remove(seq[-2])
    amended=w.copy()
    amended[3]=seq[:-1]+[deck[rank]]
    assert amended[3]!=seq
    replay(c,amended,first,pi)
    return len(sets[row]|sets[other])


def decide(route,cases):
    records=[]
    for c,w,row,sets,tasks in cases:
        verified=invoke(route,tasks[:2])
        assert [r['status'] for r,answer in verified]==['YES','NO']
        r,wit=invoke(route,tasks[2:])[0]
        r.update(id=c.cid,pinned_checks=2,rank_lower_bound=30,sha=digest(tasks[2][0].encode()))
        if wit:
            r['rank_lower_bound']=replay_new(c,w,row,sets,wit)
        records.append(r)
        save('terminal_'+route,records)
        print(stamp(),route,c.cid,r['status'],r['sec'],flush=True)
    return records


def main():
    prepare()
    cases=[make(i) for i in IDS]
    with ThreadPoolExecutor(max_workers=2) as pool:
        a,b=[j.result() for j in [pool.submit(decide,r,cases) for r in ROUTES]]
    out=[]
    for x,y,chk in zip(a,b,read('projection_controls')):
        assert x['sha']==y['sha'] and x['id']==y['id']==chk['id']
        assert {x['status'],y['status']}!={'YES','NO'}
        fixed=x['status']==y['status']=='NO'
        out.append(dict(id=x['id'],forced=fixed,lower=max(x['rank_lower_bound'],y['rank_lower_bound']),
                        upper=30 if fixed else 82,original_admits_edit=chk['original_order']))
    save('terminal',out)


if __name__=='__main__':
    main()
