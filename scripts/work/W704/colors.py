"""Direct two-table census for the primary menus."""
import subprocess
from collections import Counter
from time import perf_counter
from core import from_csv,packet,frame,decks,intervals,save
from recheck import feed,compile_local
from two import run,pairs
from relax import query


def two_tables(group,rows,p,skip=False):
    # Enumerate binary splits on the projected tables. Only contradictory
    # row pairs affect the test, so precompute them once.
    data=[]
    for row in rows:
        entries={}
        for i,x in enumerate(row):
            if x in group:
                last=row[i-1] if i else p
                if skip and last in group:
                    continue
                entries[len(entries),last if last in group else None]=x
        data.append(entries)
    edges=[]
    for i,a in enumerate(data):
        for j in range(i):
            b=data[j]
            if any(a[k]!=b[k] for k in a.keys() & b.keys()):
                edges.append((i,j))
    return any(all(((mask>>i)^(mask>>j))&1 for i,j in edges) for mask in range(256))


if __name__=='__main__':
    exe=compile_local('colors')
    filter_exe=compile_local('two')
    start=perf_counter()
    res={'cases':[]}
    lines=subprocess.check_output([exe],input=feed(packet()),text=True).splitlines()
    assert len(lines)==6
    for line in lines:
        c,stop,n,*counts=map(int,line.split())
        rows,p=frame(from_csv(),c)
        freq={k:v for k,v in enumerate(counts) if v}
        record=dict(c=c,stop=stop,checked=n,sizes=freq)
        if stop:
            deck=decks()[stop][0]
            direct=Counter(len(g) for g in intervals(83) if two_tables({deck[x] for x in g},rows,p))
            assert direct==freq and n==3486
            adjacent=list(zip(deck,deck[1:]))
            record['pairs']=pairs(rows,p,adjacent)
            assert record['pairs']['consume']==freq.get(2,0)
            assert record['pairs']['skip']==sum(two_tables(g,rows,p,True) for g in adjacent)
        else:
            assert n==1932987
            t=run([filter_exe,'small'],[query(83,rows,p)])[0]
            assert not t['capped'] and t['sizes']=={0:1,**freq}
            record['pairs']=pairs(rows,p)
            assert record['pairs']['consume']==freq.get(2,0)
        record['excess']=sum((k-2)*v for k,v in freq.items() if k>2)
        print(record,flush=True)
        res['cases'].append(record)
    res['seconds']=perf_counter()-start
    save('colors.json',res)
