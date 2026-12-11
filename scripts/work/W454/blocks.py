"""Blocked holdouts and the effect of cell selection."""
import csv
import json
from collections import Counter
from time import perf_counter
from screen import E, LABEL, OUT, PROBES, SPLITS, common, fixture, read
from replay import reconstruct

TRIPLES=[range(j,j+3) for j in (0,3,6)]
ALL=set(range(9))


def indicator(x,east):
    # A crossing is a value represented on both sides. A one-panel deletion
    # repairs at most one crossing, and only on a singleton side.
    a,b=Counter(x[i] for i in east),Counter(x[i] for i in ALL.difference(east))
    shared=a.keys() & b.keys()
    if len(shared)>1:
        return [0]*9,False
    own=[(a if i in east else b)[v] for i,v in enumerate(x)]
    if not shared:
        return [int(n>=2) for n in own],True
    return [-int(n==1 and v in shared) for n,v in zip(own,x)],False


def calc(cells,east):
    west=ALL.difference(east)
    scores=[0]*8
    clean=[0]*8
    last=[0]*8
    total=Counter()
    for p,x in cells.items():
        row=p[0]
        calls,ok=indicator(x,east)
        scores[row]+=sum(calls)
        clean[row]+=ok
        last[row]+=calls[8]==1
        total['E5']+=calls[8]
        total['drop']+=sum(calls) if p not in PROBES else 0
        for key,folds in [('pair',[(i,j) for i in east for j in west]),('triple',TRIPLES)]:
            for fold in folds:
                a={x[i] for i in east if i not in fold}
                b={x[i] for i in west if i not in fold}
                if a&b:
                    continue
                held=[(int(x[i] in a)-int(x[i] in b))*(1 if i in east else -1) for i in fold]
                if key=='pair':
                    total['pair_eligible']+=1
                    total['pair_correct']+=held==[1,1]
                    total['pair_reverse']+=held==[-1,-1]
                else:
                    total['triple_correct']+=held.count(1)
                    total['triple_reverse']+=held.count(-1)
                    total['triple_unseen']+=held.count(0)
    return dict(total,score=sum(scores),rows=scores,peak=max(scores),clean=sum(clean),E5_peak=max(last),
                pair=total['pair_correct']-total['pair_reverse'],
                triple=total['triple_correct']-total['triple_reverse'])


def verify(cells,east,d):
    # Express full selection and omitted sets as bit masks on panels.
    side=sum(1<<i for i in east)
    plus=minus=tright=twrong=unseen=eligible=0
    for p,x in cells.items():
        groups=[sum(1<<i for i,v in enumerate(x) if v==j) for j in range(5)]
        def sign(mask,k):
            left=side & ~mask
            right=(511^side) & ~mask
            if any(g&left and g&right for g in groups):
                return None
            g=groups[x[k]]
            return (bool(g&left)-bool(g&right))*(1 if side>>k&1 else -1)
        expected,clean=indicator(x,east)
        for k in range(9):
            s=sign(1<<k,k)
            assert expected[k]==(s or 0)
            assert (s in (0,1))==clean
            s=sign(7<<(3*(k//3)),k)
            tright+=s==1
            twrong+=s==-1
            unseen+=s==0
        for i in range(9):
            for j in range(i):
                if ((side>>i)^(side>>j))&1:
                    mask=(1<<i)|(1<<j)
                    a=sign(mask,i)
                    if a is not None:
                        eligible+=1
                        b=sign(mask,j)
                        plus+=a==b==1
                        minus+=a==b==-1
    assert (plus,minus,tright,twrong,unseen,eligible)==tuple(d.get(k,0) for k in
        ('pair_correct','pair_reverse','triple_correct','triple_reverse','triple_unseen','pair_eligible'))


def analyze(boards,alt):
    cells=common(boards)
    check=common(alt)
    data={s:calc(cells,s) for s in SPLITS}
    for s in SPLITS:
        verify(check,s,data[s])
    d=data[E]
    def tail(k,subset=SPLITS):
        return [sum(data[s][k]>=d[k] for s in subset),len(subset)]
    tails={k:tail(k) for k in ('score','drop','clean','E5_peak','peak','pair','triple')}
    tails['E5_fixed']=tail('E5',[s for s in SPLITS if 8 in s])
    tails['paired']=tail('score',[s for s in SPLITS if all((i in s)!=(i+1 in s) for i in range(0,8,2))])
    tails['blocks']=tail('score',[s for s in SPLITS if all(len(set(s)&set(g))==len(set(E)&set(g)) for g in TRIPLES)])
    adj={}
    for i,k in enumerate(sorted(('peak','pair','triple'),key=tails.get)):
        adj[k]=min(126,max([0,*adj.values(),(3-i)*tails[k][0]]))
    high=max(t['score'] for t in data.values())
    top=[[LABEL[i] for i in s] for s,t in data.items() if t['score']==high]
    return dict(physical=d,tails=tails,holm_over_126=adj,top=top,max_score=high),data


if __name__=='__main__':
    start=perf_counter()
    boards=read()
    report={}
    for tag,b in [('physical',boards),('shared',fixture(boards,False)),('separate',fixture(boards,True))]:
        report[tag],data=analyze(b,reconstruct() if tag=='physical' else b)
        print(tag,report[tag],flush=True)
        if tag=='physical':
            with (OUT/'partitions.csv').open() as f:
                assert [int(r['score']) for r in csv.DictReader(f)]==[d['score'] for d in data.values()]
            with (OUT/'blocks.csv').open('w',newline='') as f:
                cols=sorted(set().union(*data.values()))
                w=csv.writer(f)
                w.writerow(['east']+cols)
                for s,t in data.items():
                    w.writerow([' '.join(LABEL[i] for i in s)]+[t.get(k,0) for k in cols])
    report['elapsed']=perf_counter()-start
    print(report['elapsed'])
    (OUT/'blocks.json').write_text(json.dumps(report,indent=2)+'\n')
