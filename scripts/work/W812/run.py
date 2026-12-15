"""Word-start screen, indexed by supplied string and occurrence count."""
from collections import Counter
import ctypes as ct
from itertools import product
import json
import signal
import time
from common import S, IDS, STAGES, source, save, checks, OUT
from solve import Budget, singles
from pairindex import Fast, joined


def counters(text, offsets, n):
    return Counter(text[i:i+n] for i in offsets)


def trial(c, text, offsets, ys, wires, budget, observe=None):
    begin=budget.elapsed()
    budget.joins=0
    T=Fast(c,budget)
    scan=[singles(c,text,offsets,y,n) for y,n in zip(ys,STAGES[0])]
    out=dict(singles=[s[0] for s in scan], stages=[])
    prev=None
    for level,lens in enumerate(STAGES):
        view=[counters(text,s[1][level],n) for s,n in zip(scan,lens)]
        obs=[y[:n] for n,y in zip(lens,ys)]
        if prev is None:
            pool,why,weighted=joined(c,obs,view,2000000-budget.joins)
            budget.joins+=sum(why.values())
        else:
            pool=product(*view)
            why,weighted=Counter(),Counter()
        winners=set()
        # A longer string has exactly one prefix. No occurrence class
        # can merge two earlier pairs. Multiplicities can be rebuilt here.
        for a,b in pool:
            if prev is not None and (a[:before[0]],b[:before[1]]) not in prev:
                continue
            reason=T.decide([a,b],obs,wires)
            why[reason]+=1
            weighted[reason]+=view[0][a]*view[1][b]
            if reason=='ok':
                winners.add((a,b))
        if observe:
            observe(lens,winners,view)
        out['stages'].append(dict(n=lens,pairs=why,locations=weighted))
        before,prev=lens,winners
    out.update(steps=T.stats,joins=budget.joins,cpu=budget.elapsed()-begin)
    budget.check()
    return out


def timeout(*args):
    raise TimeoutError('CPU cap')


def menu(packets, text, offsets, budget):
    rows=[]
    seen=set()
    signal.signal(signal.SIGPROF,timeout)
    signal.setitimer(signal.ITIMER_PROF,budget.limit-budget.elapsed())
    try:
        for tag,w,decks in packets:
            for cid in IDS:
                c=S.cell(cid,decks)
                ys,events=S.traces(c,w)
                row=dict(packet=tag,cid=cid,events=events)
                if ys:
                    pair=[ys[i][:64] for i in (0,6)]
                    seen.add((c.Q,tuple(c.C),tuple(map(tuple,pair))))
                    wires=[w[i] for i in (0,6)]
                    row.update(trial(c,text,offsets,pair,wires,budget))
                rows.append(row)
                print(tag,cid,round(budget.elapsed(),3),
                      [r['pairs'] for r in row.get('stages',[])],flush=True)
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
    return dict(rows=rows,distinct=len(seen),cpu=budget.elapsed())


if __name__=='__main__':
    ctrl=json.loads((OUT/'controls.json').read_text())
    assert ctrl['Finnish']['counts']['pass_64']==48
    text,starts=source()
    off=(ct.c_int*len(starts))(*starts)
    pop={}
    for n in (20,24,40,64):
        counts=counters(text,starts,n)
        pop[n]=dict(unique=len(counts),duplicate_offsets=len(starts)-len(counts),
                    repeated=sum(v>1 for v in counts.values()),largest=max(counts.values()))
    initial=time.process_time()
    split=checks()
    packets=list(S.packets())
    assert packets[-1][0]=='eyes'
    save('inputs',dict(split=split,book_length=len(text),sha256=S.digest(text),
                       starts=len(starts),pop=pop,cpu=time.process_time()-initial))
    print(len(starts),pop)
    for name,pool,limit in [('comparisons',packets[:-1],430),('eyes',packets[-1:],1500)]:
        save(name,menu(pool,text,off,Budget(limit)))
