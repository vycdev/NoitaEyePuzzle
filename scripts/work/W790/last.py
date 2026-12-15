"""Follow-up 1. A changed last rank with a guaranteed legal alternate W2."""
import math
from concurrent.futures import ThreadPoolExecutor
from inputs import (IDS, L, cell, eyes, prepare, replay, rng, save, digest)
from controls import fmt, invoke
from run import ROUTES, stamp

LENGTHS=(98,102,117,101,136,123,118,119,113)


def pair(cid):
    c=cell(cid)
    r=rng('last',cid)
    for trial in range(1,10001):
        pi=r.sample(range(30),30)
        reset=r.randrange(31) if c.frame==3 else 30
        first,second=r.sample(range(30),2)
        normal=[i for i in range(30) if i not in (first,second)]
        texts=[[r.choice(normal if i==3 else range(30)) for _ in range(length+1-c.frame)]
               for i,length in enumerate(LENGTHS)]
        for col,groups in [(3,((0,1,2),(3,4,5,6,7,8))),(6,((3,),(4,6,7,8),(5,))),
                           (10,((4,),(6,7,8))),(21,((6,),(7,),(8,))),(25,((0,),(1,),(2,)))]:
            t=col-c.frame
            src=3 if col in (3,6) else groups[0][0]
            for group,x in zip(groups,r.sample(normal,len(groups))):
                for i in group:
                    texts[i][:t]=texts[src][:t]
                    texts[i][t]=x
        texts[3][-2]=first
        assert not {first,second}.intersection(texts[3][:-2]+texts[3][-1:])
        if not any({first,second}.issubset(seq[:-1]) for seq in texts):
            continue
        ys=[L.emit_y(c,reset,pi,c.tape,seq) for seq in texts]
        ok,events=eyes.split_check_table(c,ys)
        forks=[e for e in events if e['nvals']>1]
        assert ok and [e['t']+c.frame for e in forks]==[3,6,10,21,25]
        mult=math.prod(len(e['rows']) for e in forks)
        if mult>128:
            continue
        other=pi.copy()
        other[first],other[second]=pi[second],pi[first]
        altered=L.emit_y(c,reset,other,c.tape,texts[3])
        if altered[-1]==ys[3][-1]:
            continue
        assert altered[:-1]==ys[3][:-1]
        wires=[L.encode_wire(c,[L.base.C0[i],66,5][:c.frame],reset,pi,c.tape,seq)
               for i,seq in enumerate(texts)]
        replay(c,wires,reset,pi,texts)
        changed=wires.copy()
        changed[3]=L.encode_wire(c,wires[3][:c.frame],reset,other,c.tape,texts[3])
        replay(c,[changed[3]],reset,other,[texts[3]])
        assert changed[3][:-1]==wires[3][:-1] and changed[3][-1]!=wires[3][-1]
        assert [L.trace(c,w) for w in wires]==ys and L.trace(c,changed[3])==altered
        # Independently pin every true transition of the halves. Dropping
        # W2's last output restores the original order for the joint packet.
        half=ys[:3]+ys[4:]
        prefix=[v[:-1] if i==3 else v for i,v in enumerate(ys)]
        pins=[(fmt(f'base{cid}',c,ys,enumerated(pi)),1,reset),
              (fmt(f'prefix{cid}',c,prefix,enumerated(pi)),1,reset),
              (fmt(f'eight{cid}',c,half,enumerated(pi)),1,reset),
              (fmt(f'solo{cid}',c,[altered],enumerated(other)),1,reset)]
        tests=[]
        for suffix,packet in [('base',wires),('last',changed)]:
            data=fmt(f'{suffix}{cid}',c,[L.trace(c,w) for w in packet])
            tests.append((data,packet))
        return c,trial,mult,pins,tests
    raise AssertionError(cid)


def enumerated(pi):
    return list(enumerate(pi))


def decide(route,case):
    c,trial,mult,pins,tests=case
    evidence=invoke(route,pins)
    assert all(r['status']=='YES' for r,w in evidence)
    recs=[]
    for data,packet in tests:
        r,wit=invoke(route,[(data,20,-1)])[0]
        if wit:
            replay(c,packet,wit[0],wit[1:])
        r.update(draw=trial,fork_product=mult,packet_sha=digest(data.encode()),true_checks=len(evidence))
        recs.append(r)
    assert recs[0]['status']!='NO'
    return recs


def main():
    prepare()
    cases=[pair(cid) for cid in IDS]
    records={route:[] for route in ROUTES}
    with ThreadPoolExecutor(max_workers=2) as pool:
        def work(route):
            for case in cases:
                res=decide(route,case)
                print(stamp(),route,case[0].cid,[(r['status'],r['sec']) for r in res],flush=True)
                records[route].extend(res)
                save('last_'+route,records[route])
        jobs=[pool.submit(work,route) for route in ROUTES]
        for j in jobs:
            j.result()
    for a,b in zip(*records.values()):
        assert a['status']==b['status'] or 'CAP' in (a['status'],b['status'])


if __name__=='__main__':
    main()
