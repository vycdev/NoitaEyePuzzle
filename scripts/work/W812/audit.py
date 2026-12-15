"""Cross-check indexed counts and pass every successful short column
choice to both original W782 free-clock routines. No witness leaves memory."""
import json
from collections import Counter
import signal
from common import S, W, OUT, save, IDS, source, physical
from solve import Budget, singles
from pairindex import Fast, joined
from run import counters, timeout
from frontier import extend


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def verify():
    eyes=load('eyes')['rows']
    assert [r['cid']for r in eyes]==list(IDS)
    original=load('comparisons')['rows']
    assert len(original)==192 and len(load('matched')['rows'])==192
    extras={(r['packet'],r['cid']):r for r in load('extension')['rows']}
    for row in eyes+original:
        if not row['events']:
            assert (row['packet'],row['cid']) in [('R2',6),('R2',12)]
            continue
        assert row['joins']==sum(sum(t['pairs'].values())for t in row['stages'])<=2000000
        for single in row['singles']:
            assert sum(single['stop'])==71536 and single['stop'][64]==0
            for stage in single['stages']:
                assert sum(single['stop'][stage['n']:])==stage['nonempty']
                assert stage['nonempty']==sum(stage['deficient'].values())+stage['count']
        extra=extras[row['packet'],row['cid']]
        assert row['stages'][0]['pairs'].get('ok',0)==extra['short']
        assert row['stages'][0]['locations'].get('ok',0)==extra['multiplicity']
        assert not extra['path'] or extra['path'][-1][3:]==[0,0]
        assert all(not stage['pairs'].get('ok') for stage in row['stages'][1:])
    for row in load('matched')['rows']:
        assert not any(h.get('ok',0)for h in row['pairs'][1:])
        assert all(e[2] for e in row['events'])
    for row in load('frequency')['rows']:
        assert row['book'][-1]['strings']==1
    assert all(not row['pass64']for row in load('windows')['rows'])
    assert all(not row['pass_any']for row in load('letters')['rows'])
    assert all(not row[-1] for row in load('shared_block')['rows'])
    assert all(not row['hits'] for row in load('erasures')['rows'])
    assert {row['cid']for row in load('erasures')['rows']}=={
        row['cid'] for row in load('joint')['rows']if row['assignment']<=24}
    return eyes,extras


def main():
    eye,extended=verify()
    text,starts=source()
    w=S.L.eye_wires()
    budget=Budget(240)
    signal.signal(signal.SIGPROF,timeout)
    signal.setitimer(signal.ITIMER_PROF,budget.limit)
    rows=[]
    for row in eye:
        c=S.cell(row['cid'])
        budget.joins=0
        wires=[w[0],w[6]]
        obs=[S.L.trace(c,z)[:64]for z in wires]
        M=W.masks(c)
        table=W.forward_table(c)
        counts=Counter()
        def recheck(xs,ys,frames,sig):
            renamed=[[sig[j]for j in x]for x in xs]
            first,why=W.join(c,M,renamed,ys,'F')
            assert why=='ok'
            second=W.forward(c,table,renamed,ys,'F')
            assert second
            for sol in (first,second):
                physical(c,xs,ys,frames,(sig,sol))
            counts['x'.join(str(len(x))for x in xs)]+=1
        fast=Fast(c,budget)
        fast.on_columns=recheck
        initial=[singles(c,text,starts,y,n)[1][0]for y,n in zip(obs,(24,20))]
        short=[obs[0][:24],obs[1][:20]]
        view=[counters(text,st,n)for st,n in zip(initial,(24,20))]
        pool,why,weights=joined(c,short,view,2000000)
        winners=set()
        for a,b in pool:
            result=fast.decide([a,b],short,wires)
            why[result]+=1
            weights[result]+=view[0][a]*view[1][b]
            if result=='ok':
                winners.add((a,b))
        assert why==row['stages'][0]['pairs'] and weights==row['stages'][0]['locations']
        # Rebuild at every original offset before restricting to winners.
        whole=[counters(text,starts,64)]*2
        path=extend(fast,obs,wires,whole,winners)
        assert path==extended['eyes',c.cid]['path']
        assert counts['24x20']==len(winners)
        assert sum(counts.values())==len(winners)+sum(v[3]for v in path)
        print(c.cid,counts,budget.elapsed(),flush=True)
        rows.append(dict(cid=c.cid,verified=counts))
    signal.setitimer(signal.ITIMER_PROF,0)
    save('audit',dict(rows=rows,cpu=budget.elapsed()))


if __name__=='__main__':
    main()
