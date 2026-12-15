"""Follow-up 3. Bound the raw position where transition consistency fails."""
import sys
from inputs import (IDS, L, cell, replay, prepare, save, digest)
from controls import fmt, invoke
from run import ROUTES, stamp
from last import pair
from project import read, subset

ENDS=(32,26,25)


def balance(route):
    used=0.
    for source,size in [('eyes',12),('prefix',12),('omit',108)]:
        records=read(source+'_'+route)
        assert len(records)==size
        used+=sum(r['sec'] for r in records)
    return 1799.-used


def verify(cases,route):
    tests=[]
    for c,trial,mult,pins,parts in cases:
        packet,_,first=pins[0]
        vals=list(map(int,packet.splitlines()[-1].split()))
        assert vals[0]==30
        pi=vals[2::2]
        for end in ENDS:
            ws=subset(parts[0][1],end=end)
            replay(c,ws,first,pi)
            data=fmt(f'p{c.cid}_c{end}',c,[L.trace(c,w) for w in ws],list(enumerate(pi)))
            tests.append((data,1,first))
    res=invoke(route,tests)
    assert len(res)==36 and all(r['status']=='YES' for r,w in res)


def decide(route,end,cap,problems):
    cost=0.
    records=[]
    for i,(tag,c,data,ws) in enumerate(problems):
        limit=(cap-cost)/(len(problems)-i)
        assert limit>0
        rec,answer=invoke(route,[(data,limit,-1)])[0]
        if answer:
            replay(c,ws,answer[0],answer[1:])
            rec['regenerated']=True
        cost+=rec['sec']
        rec.update(id=c.cid,sha=digest(data.partition(' ')[2].encode()))
        records.append(rec)
        save(f'fork{end}_'+route,records)
        print(stamp(),route,tag,rec['status'],rec['sec'],round(cost,3),flush=True)
    assert cost<=cap
    return records,cost


def main():
    prepare(real=True)
    # Either completed route can proceed without waiting on the other.
    # The 1790-second ceiling on preceding tests leaves at least 3s/depth.
    route=sys.argv[1]
    assert route in ROUTES
    left=balance(route)
    assert left>=8.99
    verify([pair(i) for i in IDS],route)
    for i,end in enumerate(ENDS):
        share=left/(len(ENDS)-i)
        assert share>=1.2
        ws=subset(L.eye_wires(),end=end)
        tasks=[]
        for cid in IDS:
            c=cell(cid)
            tag=f'{cid}_c{end}'
            data=fmt(tag,c,[L.trace(c,w) for w in ws])
            tasks.append((tag,c,data,ws))
        _,cost=decide(route,end,share,tasks)
        left-=cost
    save('fork_budget_'+route,dict(left=left,controls=36))


if __name__=='__main__':
    main()
